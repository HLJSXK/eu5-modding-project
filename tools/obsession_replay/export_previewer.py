"""Register a replay using the real Observer Run Previewer assets as its carrier."""

import argparse
from contextlib import contextmanager
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
from tempfile import NamedTemporaryFile
from time import monotonic, sleep

from . import GOODS, OUTCOMES, PREVIEWER, REPLAY_SCHEMA, read_json

CARRIER = "sol-261210-1342-1802"


def asset_path(directory, relative):
    path = PurePosixPath(relative)
    if path.is_absolute() or any(part in (".", "..") or ":" in part or "\\" in part for part in path.parts):
        raise ValueError(f"Invalid asset path {relative}")
    return directory.joinpath(*path.parts)


def read_asset(directory, descriptor):
    data = asset_path(directory, descriptor["path"]).read_bytes()
    if len(data) != descriptor["bytes"] or hashlib.sha256(data).hexdigest() != descriptor["sha256"]:
        raise ValueError(f"Carrier asset checksum mismatch for {descriptor['path']}")
    return json.loads(gzip.decompress(data))


def encoded(payload):
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")


def atomic_bytes(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        temp.write_bytes(data)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


@contextmanager
def manifest_lock(directory):
    """Use the same lock as the Previewer run builder."""
    with (directory / ".manifest.lock").open("a+b") as stream:
        if os.name == "nt":
            import msvcrt

            deadline = monotonic() + 60
            while True:
                stream.seek(0)
                try:
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if monotonic() >= deadline:
                        raise
                    sleep(.1)
        else:
            import fcntl

            fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        yield


def replace_map(payload, sim, atlas_order):
    columns = payload["columns"]
    for good in GOODS:
        field = "fashion_" + good
        scale = payload["scales"][field]
        heat = sim["heat"][good]
        null = payload["null"]
        columns[field] = [round(heat[index] * scale) if heat[index] > 0 else null for index in atlas_order]
    for country in payload["countries"]:
        country["fashion_outcomes"] = sim["country_outcomes"].get(str(country["country_id"]), [None] * 3)
    return payload


def replace_fashion(world, sim):
    world["fashion"] = {}
    for good in GOODS:
        data = sim["world"][good]
        outcomes = {label: data["resolved"][str(code)] for code, label in OUTCOMES.items()}
        world["fashion"][good] = dict(
            active_heat_locations=data["active_heat_locations"] or None, heat_coverage=data["heat_coverage"],
            reach=data["hot20"], land_fraction_with_heat=data["land_fraction_with_heat"] or None,
            hot_countries=data["hot_countries"], resolved_countries=data["resolved_countries"],
            outcome_coverage=sum(outcomes.values()), outcomes=outcomes if any(outcomes.values()) else None,
        )


def export(replay, directory=PREVIEWER, carrier_id=CARRIER, run_id=None, label=None, carrier_dir=None):
    if replay["schema"] != REPLAY_SCHEMA:
        raise ValueError("Unsupported replay schema")
    directory = Path(directory)
    source = Path(carrier_dir) if carrier_dir else directory
    manifest_path = directory / "manifest.json"
    manifest = read_json(manifest_path)
    if manifest["schema"] != "observer.manifest/1":
        raise ValueError("Unsupported Previewer manifest schema")
    carrier = manifest["runs"][carrier_id]
    if not run_id:
        parameters = hashlib.sha256(encoded([replay["archive"], replay["parameters"], replay["pinned_origin"]]))
        run_id = f"obsession-replay-{replay['ruleset']}-{replay['seed']}-{parameters.hexdigest()[:10]}"
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", run_id) or not run_id.startswith("obsession-replay-"):
        raise ValueError("Replay run IDs must start with obsession-replay- and contain only ASCII filename characters")
    if run_id == carrier_id:
        raise ValueError("The replay needs its own run ID")
    label = label or f"Obsession Replay {replay['ruleset']} (seed {replay['seed']})"
    sims = {f["date"]: f for f in replay["frames"]}
    dates = [entry["date"] for entry in carrier["frames"]]
    if not dates or len(sims) != len(replay["frames"]) or dates != list(sims):
        raise ValueError("Replay must contain exactly the carrier's dates, in order")
    geometry = read_asset(source, carrier["atlas"]["geometry"])
    replay_index = {name: index for index, name in enumerate(replay["location_names"])}
    atlas = geometry["names"][:geometry["land_count"]]
    if set(atlas) != replay_index.keys() or len(replay_index) != len(replay["location_names"]):
        raise ValueError("Replay and carrier land location sets differ")
    atlas_order = [replay_index[name] for name in atlas]
    summary = read_asset(source, carrier["summary"])
    if summary["dates"] != dates or len(summary["world"]) != len(dates):
        raise ValueError("Carrier summary and manifest dates do not align")
    assets = {}

    def stage(name, payload):
        data = gzip.compress(encoded(payload), compresslevel=5, mtime=0)
        sha = hashlib.sha256(data).hexdigest()
        relative = f"runs/{run_id}/{name}.{sha[:20]}.json.gz"
        assets[relative] = data
        return dict(path=relative, bytes=len(data), sha256=sha)

    output_frames = []
    for row, world in zip(carrier["frames"], summary["world"]):
        date = row["date"]
        sim = sims[date]
        payload = read_asset(source, row["map"])
        if payload["date"] != date or len(payload["columns"]["owner_idx"]) != len(atlas):
            raise ValueError(f"Carrier map dimensions or date mismatch for {date}")
        if any(len(sim["heat"][good]) != len(atlas) for good in GOODS):
            raise ValueError(f"Replay map dimensions mismatch for {date}")
        output_frames.append({**row, "map": stage(f"frames/{date}/map", replace_map(payload, sim, atlas_order))})
        replace_fashion(world, sim)
    run = {**carrier, "label_en": label, "label_zh": label, "summary": stage("summary", summary), "frames": output_frames}

    with manifest_lock(directory):
        latest = read_json(manifest_path)
        if latest["schema"] != manifest["schema"] or latest["runs"].get(carrier_id) != carrier:
            raise ValueError("Carrier changed during export. Retry against the new manifest.")
        previous = latest["runs"].get(run_id)
        if previous is not None and previous != run:
            raise ValueError(f"Run ID {run_id} already exists with different data")
        for relative, data in assets.items():
            dest = asset_path(directory, relative)
            if not dest.is_file() or dest.read_bytes() != data:
                atomic_bytes(dest, data)
        if previous is None:
            latest["runs"][run_id] = run
            atomic_bytes(manifest_path, encoded(latest) + b"\n")
    return run_id


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replay", type=Path)
    parser.add_argument("--data-dir", type=Path, default=PREVIEWER)
    parser.add_argument("--carrier", default=CARRIER)
    parser.add_argument("--carrier-assets", type=Path, help="Alternate directory with identical checksummed carrier assets")
    parser.add_argument("--run-id")
    parser.add_argument("--label")
    args = parser.parse_args(argv)
    run_id = export(read_json(args.replay), args.data_dir, args.carrier, args.run_id, args.label, args.carrier_assets)
    print(f"Registered {run_id} in {args.data_dir / 'manifest.json'}")


if __name__ == "__main__":
    main()
