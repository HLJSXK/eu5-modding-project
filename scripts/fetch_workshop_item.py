#!/usr/bin/env python3
"""SOL workspace launcher for .eu5-base/scripts/fetch_workshop_item.py."""

from __future__ import annotations

import argparse
import json
import runpy
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]
SHARED_SCRIPT = ROOT / ".eu5-base" / "scripts" / "fetch_workshop_item.py"
TARGETS_FILE = ROOT / "workshop-targets.json"
WORKSHOP_DIR = ROOT / ".workshop"


class LauncherError(RuntimeError):
    """Raised when workspace target configuration or CLI flags are invalid."""


def load_targets_manifest(root: Path = ROOT) -> dict[str, Any]:
    """Load `workshop-targets.json` from `root`."""
    manifest_path = root / "workshop-targets.json"
    if not manifest_path.is_file():
        raise LauncherError(f"Workshop target manifest not found: {manifest_path}")
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise LauncherError(f"Failed to read {manifest_path}: {exc}") from None
    if not isinstance(data, dict):
        raise LauncherError(f"Invalid workshop-targets.json object in {manifest_path}")
    return data


def resolve_target_item_id(
    target_name: str | None = None,
    root: Path = ROOT,
) -> tuple[str, int]:
    """Resolve `target_name` (or manifest default) to `(target_name, workshop_item_id)`."""
    manifest = load_targets_manifest(root)
    raw_targets = manifest.get("targets")
    if not isinstance(raw_targets, list) or not raw_targets:
        raise LauncherError("workshop-targets.json defines no targets.")

    valid_names = [
        str(entry["name"])
        for entry in raw_targets
        if isinstance(entry, dict) and isinstance(entry.get("name"), str)
    ]
    resolved_name = target_name or manifest.get("default")
    if not isinstance(resolved_name, str) or not resolved_name.strip():
        raise LauncherError("No --target provided and workshop-targets.json has no default.")
    resolved_name = resolved_name.strip()

    if resolved_name not in valid_names:
        choices = ", ".join(valid_names)
        raise LauncherError(
            f"Unknown workshop target {resolved_name!r}. Valid targets: {choices}"
        )

    config_path = root / ".workshop" / f"{resolved_name}.json"
    if not config_path.is_file():
        raise LauncherError(f"Workshop target config not found: {config_path}")

    try:
        cfg = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise LauncherError(f"Failed to read {config_path}: {exc}") from None

    mods = cfg.get("mods") if isinstance(cfg, dict) else None
    if not isinstance(mods, list) or not mods or not isinstance(mods[0], dict):
        raise LauncherError(f"Missing mods[0] entry in {config_path}")

    item_id = mods[0].get("id")
    if isinstance(item_id, bool) or not isinstance(item_id, int) or item_id <= 0:
        raise LauncherError(f"Invalid positive mods[0].id in {config_path}: {item_id!r}")

    return resolved_name, item_id


def prepare_arguments(
    argv: list[str] | None = None,
    *,
    root: Path = ROOT,
) -> tuple[list[str], bool]:
    """Build forwarded argument list for shared `fetch_workshop_item.py`.

    Returns `(forwarded_args, is_help)`.
    """
    raw_args = list(sys.argv[1:] if argv is None else argv)
    pre_parser = argparse.ArgumentParser(add_help=False)
    pre_parser.add_argument("--target", default=None)
    pre_parser.add_argument("--item-id", dest="item_id", default=None)

    try:
        known, rest = pre_parser.parse_known_args(raw_args)
    except SystemExit as exc:
        raise LauncherError("Invalid --target or --item-id syntax.") from None

    if known.target is not None and known.item_id is not None:
        raise LauncherError("Pass either --target or --item-id, not both.")

    if "-h" in rest or "--help" in rest:
        return ["--help"], True

    if known.item_id is not None:
        return ["--item-id", str(known.item_id), *rest], False

    _, item_id = resolve_target_item_id(known.target, root=root)
    return ["--item-id", str(item_id), *rest], False


def _invoke_shared(shared_script: Path, forwarded_args: list[str]) -> int:
    """Invoke shared `.eu5-base/scripts/fetch_workshop_item.py` entrypoint."""
    if not shared_script.is_file():
        raise LauncherError(
            f"Shared script not found: {shared_script}. Run scripts/bootstrap_base.py first."
        )
    namespace = runpy.run_path(str(shared_script))
    return int(namespace["main"](forwarded_args))


def main(
    argv: list[str] | None = None,
    *,
    root: Path = ROOT,
    shared_script: Path | None = None,
) -> int:
    """Launcher CLI entrypoint."""
    target_shared = (
        shared_script
        if shared_script is not None
        else root / ".eu5-base" / "scripts" / "fetch_workshop_item.py"
    )
    try:
        forwarded, is_help = prepare_arguments(argv, root=root)
        if is_help:
            print(
                "Workspace wrapper options:\n"
                "  --target TARGET       Target name from workshop-targets.json "
                "(default: sol; mutually exclusive with --item-id)\n"
            )
            try:
                return _invoke_shared(target_shared, forwarded)
            except SystemExit as exc:
                return int(exc.code) if isinstance(exc.code, int) else 0
        return _invoke_shared(target_shared, forwarded)
    except LauncherError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
