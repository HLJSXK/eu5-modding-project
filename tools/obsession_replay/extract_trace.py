"""Extract decadal world inputs and an independent truth series from plaintext saves."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
import mmap
from pathlib import Path
import re
from time import perf_counter

from scripts.extract_obsession_save import (
    VARIABLE, block_bounds, country_tags, market_records, metadata, numeric_variables, records,
)
from tools.eu5_save_parser.parser import SaveFormatError, _parse_identity_definitions
from tools.obsession_sim.eu5_map import _field, _game_root, _pairs, _parse, import_eu5

from . import ARCHIVE_ID, GOODS, MAJOR_TAGS, OUTCOMES, ROOT, TRACE, TRACE_SCHEMA, TRUTH, TRUTH_SCHEMA, VALUES, write_json

ARCHIVE = ROOT / "data/data/saves/observer_archive" / ARCHIVE_ID
GOOD_BITS = {good: 1 << idx for idx, good in enumerate(GOODS)}
LOCATION_START = re.compile(rb"\n\t\t(\d+)=\{\r?\n")
LOCATION_FIELDS = re.compile(rb"\n\t\t\t(owner|market|religion|culture|raw_material)=([^\s{}]+)")
COUNTRY_FIELDS = re.compile(rb'\n\t(capital|primary_culture|primary_religion|definition)="?([^\s{}"]+)')
VALUE_FIELDS = re.compile(rb"\n\t\t\t(" + "|".join(VALUES).encode() + rb")=(-?[\d.]+)")
POLITICAL = re.compile(rb"\n\t\tpolitical_influence=(-?[\d.]+)")
GOODS_BLOCK = re.compile(rb"\n\t\t(coffee|tea|tobacco)=\{")
MARKET_FIELDS = re.compile(rb"\n\t\t\t(supply|demand)=(-?[\d.]+)")
PRODUCTION = re.compile(rb"\n\t\t\t\t(?:RawMaterials|Buildings)=(-?[\d.]+)")
PATH_FIELDS = re.compile(rb"\n\t(from|to)=(\d+)")
TRADE_FIELDS = re.compile(rb"\n\t(which|size|capacity|happened|trade_path)=([^\s{}]+)")
LOC_ORIGIN = re.compile(rb"flag=sol_obs_coffee_origin_loc\s+data=\{\s*type=loc\s+location=(\d+)")
AGE = re.compile(rb"\ncurrent_age=age_(\d+)_\w+")
MARKET_MEMBERS = re.compile(rb"\n\tmembers=\{([^{}]*)\}")
NULL_ID = 4294967295


def save_id(value):
    return int(value) if value is not None and int(value) != NULL_ID else -1


def open_save(path):
    """Return a read-only mapping, with already packed saves rejected."""
    with path.open("rb") as stream:
        if not stream.read(32).startswith(b"EU5txt"):
            # Native autosaves use the versioned 'SAV...'+ metadata preamble.
            stream.seek(0)
            header = stream.read(512)
            if not header.startswith(b"SAV") or b"metadata={" not in header:
                raise SaveFormatError(f"{path.name} requires a plaintext EU5 save")
        return mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)


def build_static(game, first):
    root = _game_root(game)
    graph = import_eu5(root, include_straits=True, raster_width=0)
    with open_save(first) as view:
        _, compatibility = metadata(view)
    ids = {name: key for key, name in compatibility.items()}
    missing = set(graph.names) - ids.keys()
    if missing:
        raise SaveFormatError(f"{len(missing)} game land locations are absent from save compatibility")
    groups = {}
    for path in sorted((root / "in_game/common/cultures").glob("*.txt")):
        for name, body in _pairs(_parse(path)):
            if isinstance(body, list):
                groups[name] = [g for g in _field(body, "culture_groups", []) if isinstance(g, str)]
    return dict(names=list(graph.names), location_ids=[ids[name] for name in graph.names],
                neighbors=[list(row) for row in graph.outgoing],
                **{level: graph.attrs[level] for level in ("continent", "subcontinent", "region", "area")},
                culture_groups=groups, start_date=graph.meta["source_date"] or "1337.4.1",
                adjacency="Full-resolution shared land boundaries, world wrap, and explicit sea straits")


def fields(pattern, view, start, end):
    return {match[1].decode(): match[2].decode() for match in pattern.finditer(view, start, end)}


def trade_network(view):
    paths = {}
    for key, start, end, _ in records(view, b"trade_path_manager", b"database"):
        data = fields(PATH_FIELDS, view, start, end)
        if "from" in data and "to" in data:
            paths[key] = [int(data["from"]), int(data["to"])]
    trades = []
    for key, start, end, _ in records(view, b"trade_manager", b"database"):
        data = fields(TRADE_FIELDS, view, start, end)
        if "trade_path" not in data:
            continue
        trades.append([key, int(data["trade_path"]), data.get("which"),
                       float(data.get("size", 0)), float(data.get("capacity", 0)), data.get("happened") == "yes"])
    return paths, trades


def market_snapshot(view):
    result = {}
    for mid, center, start, end, indent in market_records(view):
        if center is None:
            continue
        bounds = block_bounds(view, b"goods", start, end, indent, required=False)
        supply, demand = [0.0] * 3, [0.0] * 3
        produced = 0
        if bounds:
            for good in GOODS_BLOCK.finditer(view, *bounds):
                gi = GOODS.index(good[1].decode())
                stop = view.find(b"\n\t\t}", good.end(), bounds[1])
                stop = bounds[1] if stop < 0 else stop
                money = fields(MARKET_FIELDS, view, good.end(), stop)
                supply[gi], demand[gi] = float(money.get("supply", 0)), float(money.get("demand", 0))
                local = block_bounds(view, b"production_supplied", good.end(), stop, b"\t\t\t", required=False)
                if local and any(float(m[1]) > 0 for m in PRODUCTION.finditer(view, *local)):
                    produced |= 1 << gi
        members = MARKET_MEMBERS.search(view, start, end)
        result[mid] = dict(center_loc=center, produced_mask=produced, supply=supply, demand=demand,
                           location_count=len(members[1].split()) if members else 0)
    return result


def country_snapshot(view, cultures, religions, religion_groups, culture_groups, include_bootstrap):
    countries, outcomes, incumbent = {}, {}, {}
    tags = country_tags(view)
    for cid, start, end, indent in records(view, b"countries", b"database"):
        data = fields(COUNTRY_FIELDS, view, start, end)
        culture = cultures.get(data.get("primary_culture"))
        values = {key: float(value) for key, value in fields(VALUE_FIELDS, view, start, end).items()}
        political = POLITICAL.search(view, start, end)
        countries[cid] = dict(tag=tags.get(cid, data.get("definition")), capital_loc=save_id(data.get("capital")),
                              religion_group=religion_groups.get(religions.get(data.get("primary_religion"))),
                              culture=culture, culture_group=culture_groups.get(culture, []),
                              societal_values={key: values.get(key, 0) if values.get(key, 0) != -999 else 0
                                               for key in VALUES},
                              political_influence=float(political[1]) if political else 0)
        bounds = block_bounds(view, b"variables", start, end, indent + b"\t", required=False)
        obs = numeric_variables(view, *bounds) if bounds else {}
        outcomes[cid] = {good: obs.get("sol_obs_outcome_" + good) for good in GOODS}
        if include_bootstrap and obs.get("sol_obs_incumbent"):
            incumbent[cid] = int(obs["sol_obs_incumbent"])
    return countries, outcomes, incumbent


def location_snapshot(view, land_ids, cultures, religions, groups, include_bootstrap):
    keys = ("owner_cid", "market_id", "religion_group", "culture", "raw_good")
    locations = {key: [default] * len(land_ids) for key, default in zip(keys, (-1, -1, None, None, 0))}
    heat = [[0.0] * len(land_ids) for _ in GOODS]
    fatigue = [[0.0] * len(land_ids) for _ in GOODS]
    origin_centers = [[], [], []]
    start, end = block_bounds(view, b"locations", 0, len(view))
    starts = list(LOCATION_START.finditer(view, start, end))
    seen = 0
    for match, following in pairwise([*starts, None]):
        loc_id = int(match[1])
        idx = land_ids.get(loc_id)
        if idx is None:
            continue
        seen += 1
        stop = following.start() if following else end
        data = fields(LOCATION_FIELDS, view, match.end() - 1, stop)
        values = (save_id(data.get("owner")), save_id(data.get("market")), groups.get(religions.get(data.get("religion"))),
                  cultures.get(data.get("culture")), GOOD_BITS.get(data.get("raw_material"), 0))
        for key, value in zip(keys, values):
            locations[key][idx] = value
        bounds = block_bounds(view, b"variables", match.end(), stop, b"\t\t\t", required=False)
        if bounds and view.find(b"flag=sol_obs_", *bounds) >= 0:
            obs = numeric_variables(view, *bounds)
            for gi, good in enumerate(GOODS):
                heat[gi][idx] = obs.get("sol_obs_x_" + good, 0)
                fatigue[gi][idx] = obs.get("sol_obs_f_" + good, 0)
                if include_bootstrap and obs.get("sol_obs_mkt_origin_" + good):
                    origin_centers[gi].append(loc_id)
    if seen != len(land_ids):
        raise SaveFormatError(f"Location database covers {seen} of {len(land_ids)} land IDs")
    return locations, heat, fatigue, origin_centers


def summarize(date, static, locations, countries, outcomes, heat, fatigue, globals_, origin_loc):
    regions = sorted(set(static["subcontinent"]) - {None})
    landed = set(locations["owner_cid"]) - {-1}
    tags = {c["tag"]: cid for cid, c in countries.items() if cid in landed}
    subcontinent, world, majors = {}, {}, {}
    for gi, good in enumerate(GOODS):
        counts = {name: {"hot20": 0, "f_gt0": 0} for name in regions}
        for name, x, f in zip(static["subcontinent"], heat[gi], fatigue[gi]):
            if name is not None:
                counts[name]["hot20"] += x >= 20
                counts[name]["f_gt0"] += f > 0
        subcontinent[good] = counts
        counts = {str(code): sum(outcomes[cid][good] == code for cid in landed if cid in outcomes)
                  for code in OUTCOMES}
        world[good] = dict(hot20=sum(x >= 20 for x in heat[gi]), f_gt0=sum(f > 0 for f in fatigue[gi]),
                           runtime_hot20=globals_.get("sol_obs_world_hot20_" + good),
                           resolved=counts)
        majors[good] = {tag: outcomes[tags[tag]][good] for tag in MAJOR_TAGS if tag in tags}
    return dict(date=date, subcontinent=subcontinent, world=world, major_tags=majors,
                coffee_origin_month=globals_.get("sol_obs_coffee_origin_month"),
                coffee_origin_loc=origin_loc, tea_pivot_total=int(globals_.get("sol_obs_tea_pivot_total", 0)),
                coffee_pivot_total=int(globals_.get("sol_obs_coffee_pivot_total", 0)))


def extract_frame(path, static, include_bootstrap=False):
    signature = path.stat()
    with open_save(path) as view:
        date, names = metadata(view)
        if any(names.get(key) != name for key, name in zip(static["location_ids"], static["names"])):
            raise SaveFormatError(f"Save location table changed in {path.name}")
        bounds = block_bounds(view, b"variables", 0, len(view))
        globals_ = numeric_variables(view, *bounds, VARIABLE)
        origin = LOC_ORIGIN.search(view, *bounds)
        age = AGE.search(view, 0, bounds[0])
        origin_loc = int(origin[1]) if origin else None
        age_number = int(age[1]) if age else None
        cultures, _ = _parse_identity_definitions(view, "culture_manager", "culture_definition")
        religions, religion_groups = _parse_identity_definitions(view, "religion_manager", "definition")
        land_ids = {key: idx for idx, key in enumerate(static["location_ids"])}
        locations, heat, fatigue, origins = location_snapshot(
            view, land_ids, cultures, religions, religion_groups, include_bootstrap)
        countries, outcomes, incumbent = country_snapshot(
            view, cultures, religions, religion_groups, static["culture_groups"], include_bootstrap)
        markets = market_snapshot(view)
        paths, trades = trade_network(view)
    after = path.stat()
    if (signature.st_size, signature.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise SaveFormatError(f"{path.name} changed during extraction")
    year, month, day = map(int, date.split("."))
    start_year, start_month, _ = map(int, static["start_date"].split("."))
    date = f"{year:04d}-{month:02d}-{day:02d}"
    frame = dict(date=date, month=int(globals_.get("sol_obs_month", (year-start_year)*12 + month-start_month)),
                 is_age_3_plus=age_number >= 3 if age_number is not None else year >= 1437,
                 locations=locations, countries=countries, markets=markets, trade_paths=paths, trades=trades)
    if include_bootstrap:
        frame["bootstrap"] = dict(origin_centers=origins, incumbent=incumbent,
                                  fatigue100=[[i for i, f in enumerate(col) if f == 100] for col in fatigue])
    return frame, summarize(date, static, locations, countries, outcomes, heat, fatigue, globals_,
                            origin_loc)


def extraction_job(args):
    path, static, first = args
    started = perf_counter()
    result = extract_frame(path, static, first)
    print(f"{result[0]['date']} extracted in {perf_counter() - started:.1f}s", flush=True)
    return result


def extract(archive, game, workers, limit=None):
    files = sorted(Path(archive).glob("*.eu5"))
    if limit is not None:
        files = files[:limit]
    if not files:
        raise FileNotFoundError(f"No .eu5 frames under {archive}")
    if Path(archive).name == ARCHIVE_ID and limit is None and len(files) != 47:
        raise SaveFormatError(f"Expected 47 archive frames, found {len(files)}")
    static = build_static(game, files[0])
    jobs = ((path, static, index == 0) for index, path in enumerate(files))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(extraction_job, jobs))
    frames, truth = zip(*sorted(results, key=lambda pair: pair[0]["date"]))
    for a, b in pairwise(frames):
        if b["month"] - a["month"] != 120:
            raise SaveFormatError(f"Unexpected decade gap between {a['date']} and {b['date']}")
    recorded_origin = next((f for f in truth if f["coffee_origin_loc"] is not None), None)
    origin = (dict(month=int(recorded_origin["coffee_origin_month"]), location=recorded_origin["coffee_origin_loc"])
              if recorded_origin else None)
    trace = dict(schema=TRACE_SCHEMA, archive=Path(archive).name, static=static, frames=frames,
                 pin_origin=origin, trade_columns=["id", "trade_path", "which", "size", "capacity", "happened"])
    return trace, dict(schema=TRUTH_SCHEMA, archive=Path(archive).name, frames=truth, coffee_origin=origin)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    parser.add_argument("--game", type=Path)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--limit", type=int, help="Extract only the first N frames for a smoke test")
    parser.add_argument("--out", type=Path, default=TRACE)
    parser.add_argument("--ground-truth", type=Path, default=TRUTH)
    args = parser.parse_args(argv)
    if args.workers < 1 or args.limit is not None and args.limit < 1:
        parser.error("--workers and --limit must be positive")
    if args.out.resolve() == args.ground_truth.resolve():
        parser.error("trace and ground truth must have different output paths")
    trace, truth = extract(args.archive, args.game, args.workers, args.limit)
    write_json(args.out, trace)
    write_json(args.ground_truth, truth)
    print(f"Wrote {len(trace['frames'])} frames to {args.out} and {args.ground_truth}")


if __name__ == "__main__":
    main()
