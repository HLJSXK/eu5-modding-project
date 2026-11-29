"""Build and load bound regional foreign-merchant archives from an observer world."""
from __future__ import annotations

import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from .graph import load_json
from .worlds import canonical_hash, month_of, read_timeline

FORMAT_VERSION = "obsession.regional-merchant-archive/1"
_ARCHIVE_CACHE: dict[tuple[str, str], dict] = {}


def _read_json(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _wrapped_dist2(coords: np.ndarray, u: int, v: int, map_width: float, wrap_x: bool) -> float:
    dx = abs(float(coords[u, 0]) - float(coords[v, 0]))
    if wrap_x and map_width > 0.0:
        dx = min(dx, map_width - dx)
    dy = float(coords[u, 1]) - float(coords[v, 1])
    return dx * dx + dy * dy


def _mkt_sort_key(market_id: str) -> tuple[int, int | str]:
    return (0, int(market_id)) if market_id.isdigit() else (1, market_id)


def build_regional_merchant_archive(
    graph_path: Path | str,
    r_base_path: Path | str,
    observer_timeline_path: Path | str,
    *,
    max_month: int = 6000,
) -> tuple[dict, dict]:
    """Extract O's foreign-merchant observations mapped onto R's graph and 128 markets."""
    graph_file = Path(graph_path)
    r_base_file = Path(r_base_path)
    timeline_file = Path(observer_timeline_path)

    graph = load_json(graph_file)
    name_to_idx = {name: i for i, name in enumerate(graph.names)}
    coords = np.asarray(graph.coords, dtype=float)
    wrap_x = bool(graph.meta.get("wrap_x", True))
    map_width = float(graph.meta.get("map_width", 16384.0))

    r_base_raw = _read_json(r_base_file)
    snap_r = r_base_raw.get("snapshot", r_base_raw)
    missing_r = set(name_to_idx) - snap_r["locations"].keys()
    if missing_r:
        raise ValueError(f"R_base snapshot misses {len(missing_r)} graph locations")
    market_names = sorted(snap_r["markets"])
    market_index = {m: i for i, m in enumerate(market_names)}
    r_market = np.array(
        [market_index.get(snap_r["locations"][n].get("market"), -1) for n in graph.names],
        dtype=int,
    )

    manifest, sequence = read_timeline(timeline_file, lazy=True)
    if manifest.get("role") != "prior_source_and_validation" or manifest.get("role") == "independent_validation":
        raise ValueError(
            f"Refusing observer timeline {timeline_file}: role={manifest.get('role')!r} "
            "(must be 'prior_source_and_validation' and never 'independent_validation')"
        )

    snapshots_out: list[dict] = []
    total_positive_records = 0
    total_foreign_passed = 0
    total_cross_r_entries = 0
    total_intra_r_filtered = 0
    total_unmapped_market_center = 0
    intra_r_north_germany_examples: list[dict] = []
    north_germany_audit: dict[str, dict] = {}
    splinter_r_markets_peak = 0

    for idx in range(len(sequence)):
        entry_meta = sequence.manifest["snapshots"][idx]
        snap_month = month_of(entry_meta["date"])
        if snap_month >= max_month:
            continue
        snap = sequence[idx]
        snap_date = snap["metadata"]["date"]

        o_market_pop: defaultdict[str, float] = defaultdict(float)
        o_market_territorial_owners: defaultdict[str, set[str]] = defaultdict(set)
        o_country_owned: defaultdict[str, list[tuple[int, float]]] = defaultdict(list)

        for loc_name, lrec in snap["locations"].items():
            # Observer snapshots include lakes/seazones outside the land graph.
            if loc_name not in name_to_idx:
                continue
            pop = float(lrec.get("population", 0.0))
            if pop <= 0.0:
                continue
            u = name_to_idx[loc_name]
            m_o = lrec.get("market")
            if m_o is not None:
                m_o_str = str(m_o)
                o_market_pop[m_o_str] += pop
                owner_o = lrec.get("owner")
                if owner_o:
                    o_market_territorial_owners[m_o_str].add(owner_o)
            owner_o = lrec.get("owner")
            if owner_o:
                o_country_owned[owner_o].append((u, pop))

        # Map every O market with a valid land center onto its R market, and group
        # colliding/splinter O markets within the same R market by O population weight.
        r_to_o_markets: defaultdict[int, list[str]] = defaultdict(list)
        o_to_r_info: dict[str, tuple[int, int, str]] = {}
        for m_o, mrec in snap["markets"].items():
            m_o_str = str(m_o)
            center_name = mrec.get("center")
            v_act = name_to_idx.get(center_name, -1)
            if v_act < 0:
                total_unmapped_market_center += len(mrec.get("merchants", {}))
                continue
            m_act = int(r_market[v_act])
            if m_act < 0:
                total_unmapped_market_center += len(mrec.get("merchants", {}))
                continue
            r_to_o_markets[m_act].append(m_o_str)
            o_to_r_info[m_o_str] = (m_act, v_act, center_name)

        splinter_r_markets_peak = max(
            splinter_r_markets_peak,
            sum(1 for ms in r_to_o_markets.values() if len(ms) > 1),
        )

        w_mkt: dict[str, float] = {}
        for m_act, ms in r_to_o_markets.items():
            pops = [o_market_pop.get(m_o, 0.0) for m_o in ms]
            total_pop = sum(pops)
            if total_pop > 0.0:
                for m_o, p in zip(ms, pops):
                    w_mkt[m_o] = p / total_pop
            else:
                inv = 1.0 / len(ms)
                for m_o in ms:
                    w_mkt[m_o] = inv

        entries: list[dict] = []
        eligible_countries: set[str] = set()
        nearest_cache: dict[tuple[str, int], int] = {}

        for m_o, mrec in sorted(snap["markets"].items(), key=lambda kv: _mkt_sort_key(str(kv[0]))):
            m_o_str = str(m_o)
            if m_o_str not in o_to_r_info:
                continue
            m_act, v_act, center_name = o_to_r_info[m_o_str]
            center_owner_o = snap["locations"].get(center_name, {}).get("owner")
            territorial = o_market_territorial_owners.get(m_o_str, set())
            weight_m = w_mkt[m_o_str]
            if weight_m <= 0.0:
                continue

            for c_o, raw_share_val in sorted(mrec.get("merchants", {}).items()):
                raw_share = float(raw_share_val)
                if raw_share <= 0.0:
                    continue
                total_positive_records += 1
                crec_o = snap["countries"].get(c_o)
                if not crec_o:
                    continue
                cap_name = crec_o.get("capital")
                if cap_name not in name_to_idx:
                    continue
                if c_o == center_owner_o or c_o in territorial:
                    continue
                total_foreign_passed += 1

                v_home = name_to_idx[cap_name]
                m_home = int(r_market[v_home])
                if m_home < 0:
                    continue
                w_share = raw_share * weight_m
                if m_home == m_act:
                    total_intra_r_filtered += 1
                    if snap_date in ("1690.4.1", "1700.4.1") and market_names[m_act] in ("0", "15", "32"):
                        intra_r_north_germany_examples.append(
                            dict(
                                date=snap_date,
                                o_market=m_o_str,
                                r_market_id=market_names[m_act],
                                center=center_name,
                                c_o=c_o,
                                capital=cap_name,
                                raw_share=raw_share,
                                w_mkt=weight_m,
                                reason="capital belongs to same R market in static 1338 partition",
                            )
                        )
                    continue

                cache_key = (c_o, v_act)
                if cache_key not in nearest_cache:
                    owned = o_country_owned.get(c_o, [])
                    if owned:
                        proj_loc = min(
                            (u for u, _ in owned),
                            key=lambda u: (_wrapped_dist2(coords, u, v_act, map_width, wrap_x), u),
                        )
                    else:
                        proj_loc = v_home
                    nearest_cache[cache_key] = proj_loc
                else:
                    proj_loc = nearest_cache[cache_key]

                eligible_countries.add(c_o)
                total_cross_r_entries += 1
                record_id = f"O_arch:{snap_date}:{m_o_str}:{center_name}:{c_o}@{cap_name}"
                entries.append(
                    dict(
                        id=record_id,
                        m_act=m_act,
                        v_act=v_act,
                        c_o=c_o,
                        v_home=v_home,
                        m_home=m_home,
                        proj_loc=int(proj_loc),
                        raw_share=raw_share,
                        w_mkt=weight_m,
                        w_share=w_share,
                    )
                )

        entries.sort(key=lambda e: (e["m_act"], e["v_home"], e["c_o"], e["id"]))

        countries_out: dict[str, dict] = {}
        for c_o in sorted(eligible_countries):
            owned = sorted(o_country_owned.get(c_o, []), key=lambda item: item[0])
            if owned:
                total_pop = sum(p for _, p in owned)
                countries_out[c_o] = dict(
                    nodes=[u for u, _ in owned],
                    pop_shares=[p / total_pop for _, p in owned],
                )
            else:
                countries_out[c_o] = dict(nodes=[], pop_shares=[])

        if snap_date in ("1690.4.1", "1700.4.1"):
            def _common(ma: str, mb: str) -> tuple[int, int]:
                pos_a = {
                    c: float(s)
                    for c, s in snap["markets"].get(ma, {}).get("merchants", {}).items()
                    if float(s) > 0.0
                }
                pos_b = {
                    c: float(s)
                    for c, s in snap["markets"].get(mb, {}).get("merchants", {}).items()
                    if float(s) > 0.0
                }
                both_pos = pos_a.keys() & pos_b.keys()
                for_a = {
                    c
                    for c in pos_a
                    if c != snap["locations"].get(snap["markets"][ma]["center"], {}).get("owner")
                    and c not in o_market_territorial_owners.get(ma, set())
                }
                for_b = {
                    c
                    for c in pos_b
                    if c != snap["locations"].get(snap["markets"][mb]["center"], {}).get("owner")
                    and c not in o_market_territorial_owners.get(mb, set())
                }
                return len(both_pos), len(for_a & for_b)

            lub_col_pos, lub_col_for = _common("0", "15")
            lub_nur_pos, lub_nur_for = _common("0", "32")
            north_germany_audit[snap_date] = dict(
                lubeck_cologne_positive_common=lub_col_pos,
                lubeck_cologne_foreign_common=lub_col_for,
                lubeck_nuremberg_positive_common=lub_nur_pos,
                lubeck_nuremberg_foreign_common=lub_nur_for,
                r_lubeck_cross_entries=sum(1 for e in entries if e["m_act"] == market_index["0"]),
                r_cologne_cross_entries=sum(1 for e in entries if e["m_act"] == market_index["15"]),
                r_nuremberg_cross_entries=sum(1 for e in entries if e["m_act"] == market_index["32"]),
            )

        snapshots_out.append(
            dict(
                date=snap_date,
                month=int(snap_month),
                snapshot_sha256=entry_meta["sha256"],
                countries=countries_out,
                entries=entries,
            )
        )

    core_payload = dict(
        format=FORMAT_VERSION,
        source_world_id=manifest["id"],
        source_world_role=manifest["role"],
        graph_sha256=_file_sha256(graph_file),
        r_base_sha256=_file_sha256(r_base_file),
        observer_timeline_sha256=_file_sha256(timeline_file),
        max_month=int(max_month),
        market_names=market_names,
        snapshots=snapshots_out,
    )
    archive_content_hash = canonical_hash(core_payload)
    archive = {**core_payload, "archive_content_hash": archive_content_hash}

    summary = dict(
        format="obsession.regional-merchant-archive-summary/1",
        source_world_id=manifest["id"],
        source_world_role=manifest["role"],
        archive_content_hash=archive_content_hash,
        snapshot_count=len(snapshots_out),
        first_snapshot=snapshots_out[0]["date"] if snapshots_out else None,
        last_snapshot=snapshots_out[-1]["date"] if snapshots_out else None,
        total_positive_records=total_positive_records,
        total_foreign_passed=total_foreign_passed,
        total_cross_r_entries=total_cross_r_entries,
        total_intra_r_filtered=total_intra_r_filtered,
        total_unmapped_market_center=total_unmapped_market_center,
        splinter_r_markets_peak=splinter_r_markets_peak,
        intra_r_north_germany_examples=intra_r_north_germany_examples,
        north_germany_audit=north_germany_audit,
    )
    return archive, summary


def write_regional_merchant_archive(
    archive: dict,
    summary: dict,
    archive_path: Path | str,
    summary_path: Path | str | None = None,
) -> dict:
    """Write deterministic gzipped JSON archive and optional summary JSON."""
    out_file = Path(archive_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    raw_json = json.dumps(
        archive, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    compressed = gzip.compress(raw_json, mtime=0)
    staged = out_file.with_name(out_file.name + ".next")
    staged.write_bytes(compressed)
    staged.replace(out_file)
    file_sha256 = hashlib.sha256(compressed).hexdigest()
    summary_out = {
        **summary,
        "archive_file": out_file.name,
        "archive_file_sha256": file_sha256,
        "compressed_bytes": len(compressed),
        "uncompressed_bytes": len(raw_json),
    }
    if summary_path is not None:
        s_file = Path(summary_path)
        s_file.parent.mkdir(parents=True, exist_ok=True)
        s_staged = s_file.with_name(s_file.name + ".next")
        s_staged.write_text(
            json.dumps(summary_out, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        s_staged.replace(s_file)
    return summary_out


def load_regional_merchant_archive(
    path: Path | str,
    expected_sha256: str | None = None,
) -> dict:
    """Load, hash-verify, and cache regional merchant archive with read-only numpy arrays."""
    archive_file = Path(path).resolve()
    raw = archive_file.read_bytes()
    file_sha256 = hashlib.sha256(raw).hexdigest()
    if expected_sha256 is not None and file_sha256 != expected_sha256:
        raise ValueError(
            f"Regional merchant archive SHA-256 mismatch for {archive_file}: "
            f"expected {expected_sha256}, got {file_sha256}"
        )
    cache_key = (str(archive_file), file_sha256)
    if cache_key in _ARCHIVE_CACHE:
        return _ARCHIVE_CACHE[cache_key]

    payload = json.loads(gzip.decompress(raw).decode("utf-8"))
    if payload.get("format") != FORMAT_VERSION:
        raise ValueError(f"Unsupported regional merchant archive format: {payload.get('format')!r}")
    if payload.get("source_world_role") == "independent_validation":
        raise ValueError("Refusing regional merchant archive built from independent_validation world")
    expected_content = payload.get("archive_content_hash")
    core = {k: v for k, v in payload.items() if k != "archive_content_hash"}
    actual_content = canonical_hash(core)
    if actual_content != expected_content:
        raise ValueError(
            f"Regional merchant archive content hash mismatch: "
            f"expected {expected_content}, got {actual_content}"
        )

    for snap in payload["snapshots"]:
        countries = snap["countries"]
        for c_o, crec in countries.items():
            nodes = np.asarray(crec["nodes"], dtype=np.int32)
            pop_shares = np.asarray(crec["pop_shares"], dtype=np.float64)
            nodes.setflags(write=False)
            pop_shares.setflags(write=False)
            countries[c_o] = {"nodes": nodes, "pop_shares": pop_shares}
    payload["file_sha256"] = file_sha256
    _ARCHIVE_CACHE[cache_key] = payload
    return payload


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--graph",
        default="tmp/market_low_heat_fatigue_full_20261118/inputs/graph/eu5_1337.json",
    )
    parser.add_argument(
        "--r-base",
        default="tmp/market_low_heat_fatigue_full_20261118/inputs/R_base.json",
    )
    parser.add_argument(
        "--observer",
        default="tmp/obsession_worlds_round2/c681faf6-91c6-45a9-bde4-9d8c22cd321e/timeline.json",
    )
    parser.add_argument(
        "--out",
        default="docs/design/obsession/experiments/regional_merchant_network_20261119/regional_merchant_archive.json.gz",
    )
    parser.add_argument(
        "--summary",
        default="docs/design/obsession/experiments/regional_merchant_network_20261119/archive_extraction_summary.json",
    )
    parser.add_argument("--max-month", type=int, default=6000)
    args = parser.parse_args()

    def _res(p: str) -> Path:
        path = Path(p)
        return path if path.is_absolute() else root / path

    archive, summary = build_regional_merchant_archive(
        _res(args.graph), _res(args.r_base), _res(args.observer), max_month=args.max_month
    )
    written = write_regional_merchant_archive(
        archive, summary, _res(args.out), _res(args.summary)
    )
    print(json.dumps(written, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
