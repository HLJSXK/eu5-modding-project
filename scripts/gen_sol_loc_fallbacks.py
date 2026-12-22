#!/usr/bin/env python3
"""Mirror SOL English localization into the nine generated EU5 languages."""

import argparse
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from gen_sol_chain import REPO_ROOT, TARGET_NAMES

LANGUAGES = (
    "braz_por", "french", "german", "japanese", "korean",
    "polish", "russian", "spanish", "turkish",
)
SUFFIX = "_l_english.yml"
HEADER = "l_english:"


def read_sources(english: Path) -> dict[str, tuple[str, str]]:
    """Validate before writing. A flat destination requires unique basenames."""
    if not english.is_dir():
        raise ValueError(f"Missing source directory: {english}")
    sources = {}
    names = set()
    for path in sorted(english.rglob(f"*{SUFFIX}")):
        stem = path.name[:-len(SUFFIX)]
        if stem.casefold() in names:
            raise ValueError(f"Conflicting English basenames: {path.name}")
        names.add(stem.casefold())
        # Decode bytes directly so even mixed newlines survive the round trip.
        text = path.read_bytes().decode("utf-8-sig")
        offset = 0
        for line in text.splitlines(keepends=True):
            if line.strip() and not line.lstrip().startswith("#"):
                if line.strip() != HEADER:
                    raise ValueError(f"Expected {HEADER} in {path}")
                start = offset + line.index(HEADER)
                sources[stem] = text[:start], text[start + len(HEADER):]
                break
            offset += len(line)
        else:
            raise ValueError(f"Missing {HEADER} in {path}")
    return sources


def sync_target(root: Path, check: bool) -> bool:
    sources = read_sources(root / "english")
    ok = True
    for lang in LANGUAGES:
        directory = root / lang
        if directory.resolve() != root.resolve() / lang:
            raise ValueError(f"Refusing redirected fallback directory: {directory}")
        stale = {p for p in directory.rglob("*.yml") if p.is_file()}
        for stem, (before, after) in sources.items():
            path = directory / f"{stem}_l_{lang}.yml"
            stale.discard(path)
            expected = f"{before}l_{lang}:{after}".encode("utf-8-sig")
            if path.is_symlink() or (path.exists() and path.stat().st_nlink > 1):
                raise ValueError(f"Refusing linked fallback file: {path}")
            if path.is_file() and path.read_bytes() == expected:
                continue
            if check:
                print(f"[FAIL] {'Out of date' if path.exists() else 'Missing'}: {path}")
                ok = False
            else:
                directory.mkdir(parents=True, exist_ok=True)
                path.write_bytes(expected)
        for path in sorted(stale):
            if check:
                print(f"[FAIL] Stale: {path}")
                ok = False
            else:
                if not path.resolve().is_relative_to(directory.resolve()):
                    raise ValueError(f"Refusing redirected stale file: {path}")
                path.unlink()
                print(f"[REMOVE] {path}")
    if ok:
        print(f"[OK] {root.parents[1].name}: {len(sources)} files x {len(LANGUAGES)} fallback languages")
    return ok


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=(*TARGET_NAMES, "all"), default="all")
    parser.add_argument("--check", action="store_true", help="Report differences without writing.")
    args = parser.parse_args(argv)
    targets = TARGET_NAMES if args.target == "all" else (args.target,)
    ok = True
    for target in targets:
        root = REPO_ROOT / "src" / target / "main_menu" / "localization"
        try:
            if not sync_target(root, args.check):
                ok = False
        except (OSError, ValueError) as exc:
            print(f"[FAIL] {target}: {exc}", file=sys.stderr)
            ok = False
    return int(not ok)


if __name__ == "__main__":
    sys.exit(main())
