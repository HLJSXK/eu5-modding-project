"""Offline replay of the SOL Obsession runtime on archived EU5 worlds."""

from gzip import open as gzip_open
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE_ID = "0761c49e-c9b4-4280-be95-4848fd1dbabb"
OUTPUT = ROOT / "tmp/obsession_replay"
TRACE = OUTPUT / "world_trace_0761c49e.json.gz"
TRUTH = OUTPUT / "ground_truth_0761c49e.json.gz"
PREVIEWER = Path("C:/Users/Hades/.codex/worktrees/observer-previewer/"
                 "eu5-modding-project/sites/observer-previewer/data")
GOODS = ("coffee", "tea", "tobacco")
MAJOR_TAGS = ("TUR", "ENG", "GBR", "FRA", "SPA", "HAB", "MAM", "PER", "KOR", "ASK", "MNG", "QNG")
VALUES = ("traditionalist_vs_innovative", "outward_vs_inward", "spiritualist_vs_humanist")
OUTCOMES = {1: "obsession", 0: "tradition", -1: "rejection"}
TRACE_SCHEMA = "obsession.replay.trace/1"
TRUTH_SCHEMA = "obsession.replay.truth/1"
REPLAY_SCHEMA = "obsession.replay/1"


def read_json(path):
    path = Path(path)
    opener = gzip_open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as stream:
        return json.load(stream)


def write_json(path, payload):
    """Write large JSON outputs incrementally and publish complete files only."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        if path.suffix == ".gz":
            stream = gzip_open(temp, "wt", encoding="utf-8", compresslevel=3, newline="\n")
        else:
            stream = temp.open("w", encoding="utf-8", newline="\n")
        with stream:
            json.dump(payload, stream, separators=(",", ":"), allow_nan=False)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
