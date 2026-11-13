"""Validate and publish user-authorized full-location playback, without holdout scoring."""
from pathlib import Path
import argparse
import base64
import difflib
import gzip
import hashlib
import json
import shutil
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
GOODS = ("coffee", "tea", "tobacco")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    parser.add_argument("--original", default="tmp/obsession_epsilon00175_full_20261112")
    parser.add_argument("--replay", default="docs/design/obsession/experiments/epsilon_slowdown/replay")
    parser.add_argument("--publish", action="store_true", help="Publish only after all comparisons pass")
    args = parser.parse_args()
    run, original, replay = (ROOT / name for name in (args.run, args.original, args.replay))
    completed, old_completed = read(run / "completed.json"), read(original / "completed.json")
    assert completed["months"] == old_completed["months"] == 6000
    assert completed["service_complete"] and old_completed["service_complete"]
    for key in ("config", "world_hash", "graph_hash", "seed", "months"):
        assert completed["manifest"][key] == old_completed["manifest"][key], key
    result, old_result = read(run / "result.json"), read(original / "result.json")
    assert result["fit_only"] and old_result["fit_only"]
    # Every identity component except source-derived hashes must still agree.
    ignored = ("elapsed_seconds", "identity", "frozen_hash", "cache_file", "code_snapshot")
    scientific = lambda row: {key: value for key, value in row.items() if key not in ignored}
    assert scientific(result) == scientific(old_result), "scientific result mismatch"
    identity = lambda row: {key: value for key, value in row["identity"].items() if key not in ("frozen", "code")}
    assert identity(result) == identity(old_result), "non-source identity mismatch"
    validation = dict(
        mode="all locations visible; user authorized", scoring="fit-only; no holdout scores computed",
        run=args.run, original_run=args.original, months=6000, service_complete=True,
        scientific_result_exact=True, ignored_result_metadata=list(ignored), non_source_identity_exact=True,
        original_runtime_hash=old_completed["manifest"]["runtime_hash"],
        runtime_hash=completed["manifest"]["runtime_hash"],
        result_sha256=sha(run / "result.json"), original_result_sha256=sha(original / "result.json"),
        original_source_bundle_sha256=sha(original / "source_bundle.json"),
        source_bundle_sha256=sha(run / "source_bundle.json"), goods={},
    )
    old_bundle, bundle = read(original / "source_bundle.json"), read(run / "source_bundle.json")
    changed = [name for name, entry in bundle["files"].items() if entry["sha256"] != old_bundle["files"][name]["sha256"]]
    validation["runtime_source_files_changed"] = changed
    diffs = []
    for name in changed:
        before = old_bundle["files"][name]["source"].replace("\r", "")
        after = bundle["files"][name]["source"].replace("\r", "")
        diffs.extend(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile="original/" + name, tofile="replay/" + name))
    (run / "runtime_source_diff.patch").write_text("".join(diffs), encoding="utf-8")
    validation["observer_sha256"] = bundle["observer_source"]["epsilon_experiment.py"]["sha256"]
    for good in GOODS:
        old = json.loads(gzip.decompress((original / f"annual_{good}.json.gz").read_bytes()))
        data = json.loads(gzip.decompress((run / f"annual_{good}.json.gz").read_bytes()))
        assert data["masked_nodes"] == []
        assert data["custom_nodes"] == old["custom_nodes"]
        assert data["custom_values"] == old["custom_values"]
        visible = np.ones(data["nodes"], dtype=bool)
        visible[old["masked_nodes"]] = False
        restored_samples = {}
        for key, dtype in (("frames", "uint8"), ("x_frames", "<u2"), ("fatigue_frames", "uint8"), ("owner_frames", "<i4")):
            assert len(data[key]) == len(old[key]) == 501
            assert data[key][0]["month"] == 0 and data[key][-1]["month"] == 5999
            for before, after in zip(old[key], data[key]):
                assert before["month"] == after["month"]
                decode = (lambda row: np.frombuffer(row["stages"].encode("ascii"), dtype=dtype)) if key == "frames" else (lambda row: np.frombuffer(base64.b64decode(row["values_b64"]), dtype=dtype))
                old_values, values = decode(before), decode(after)
                assert len(values) == len(old_values) == data["nodes"]
                assert np.array_equal(values[visible], old_values[visible]), (good, key, before["month"])
                restored = np.flatnonzero((values != old_values) & ~visible)
                if len(restored) and key not in restored_samples:
                    node = int(restored[0])
                    restored_samples[key] = dict(month=after["month"], node=node, old_encoded_value=int(old_values[node]), restored_encoded_value=int(values[node]))
        assert not old["masked_nodes"] or "owner_frames" in restored_samples, "formerly masked owner values not restored"
        validation["goods"][good] = dict(frames=501, first_month=0, last_month=5999, nodes=data["nodes"], masked_nodes=0, previously_masked_nodes=len(old["masked_nodes"]), original_visible_x_f_owner_stage_exact=True, custom_nodes_unchanged=True, restored_samples=restored_samples)
    yemen, old_yemen = read(run / "yemen_monthly.json"), read(original / "yemen_monthly.json")
    assert yemen == old_yemen and len(yemen["nodes"]) == 114
    validation["yemen_114_nodes_monthly_exact"] = True
    staging = run / "replay"
    staging.mkdir(exist_ok=True)
    backup = run / "original_replay"
    if not backup.exists():
        shutil.copytree(replay, backup)
    for good in GOODS:
        shutil.copyfile(run / f"annual_{good}.json.gz", staging / f"{good}.json.gz")
    shutil.copyfile(backup / "map.json.gz", staging / "map.json.gz")
    html = (backup / "index.html").read_text(encoding="utf-8")
    html = html.replace("灰色留出范围不显示结果；", "全部地点强度均可查看；")
    html = html.replace("无主地：两模式均不传播（区别灰色留出）", "无主地：不传播")
    html = html.replace('<span class="key"><i class="chip" style="background:#b8bec6"></i>留出屏蔽</span>', "")
    html = html.replace("index=0,mask=new Set(),custom=", "index=0,custom=")
    html = html.replace("mask.has(v)?[184,190,198]:", "")
    html = html.replace("v>=0&&!mask.has(v)&&custom.has(v)", "v>=0&&custom.has(v)")
    html = html.replace("mask=new Set(data.masked_nodes);", "")
    html = html.replace(" if(mask.has(v)){$('info').textContent=shared.names[v]+' · 留出范围已屏蔽，强度与疲劳不展示';return;}\n", "")
    html = html.replace("无主地：两模式均隔断", "无主地：不传播")
    version = validation["result_sha256"][:16] + "-full"
    html = html.replace("fetch(name+'.json.gz')", "fetch(name+'.json.gz?v=" + version + "',{cache:'no-store'})")
    html = html.replace("501帧；原有疲劳f保留。", "501帧；全部地点可见，保留真实疲劳f与owner。")
    assert "mask.has" not in html and "留出屏蔽" not in html
    (staging / "index.html").write_text(html, encoding="utf-8")
    validation["cache_version"] = version
    validation["files"] = {path.name: dict(sha256=sha(path), bytes=path.stat().st_size) for path in staging.iterdir() if path.is_file() and path.name != "validation.json"}
    write(staging / "validation.json", validation)
    write(run / "display_validation.json", validation)
    if args.publish:
        # The refreshed index uses versioned requests with no-store for each payload.
        # An already-open page must be refreshed; original files are backed up above.
        for name in ("map.json.gz", "coffee.json.gz", "tea.json.gz", "tobacco.json.gz", "validation.json"):
            temporary = replay / (name + ".new")
            shutil.copyfile(staging / name, temporary)
            temporary.replace(replay / name)
        temporary = replay / "index.html.new"
        shutil.copyfile(staging / "index.html", temporary)
        temporary.replace(replay / "index.html")
    print(json.dumps(dict(validated=True, published=args.publish, run=args.run, replay=args.replay, cache_version=version), ensure_ascii=False))


if __name__ == "__main__":
    main()
