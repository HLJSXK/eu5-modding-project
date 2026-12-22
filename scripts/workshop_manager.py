#!/usr/bin/env python3
"""SOL workspace CLI wrapper for .eu5-base/scripts/workshop_manager.py."""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import sys
from pathlib import Path
from typing import Any, Callable

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SHARED_SCRIPT = ROOT / ".eu5-base" / "scripts" / "workshop_manager.py"


class LauncherError(RuntimeError):
    """Raised when workspace target configuration or CLI options are invalid."""


def _load_shared_module(shared_script: Path) -> Any:
    """Import the shared `.eu5-base/scripts/workshop_manager.py` module."""
    if not shared_script.is_file():
        raise LauncherError(
            f"Shared Workshop manager missing: {shared_script}. "
            "Run scripts/bootstrap_base.py first."
        )
    spec = importlib.util.spec_from_file_location("_eu5_shared_workshop_manager", shared_script)
    if spec is None or spec.loader is None:
        raise LauncherError(f"Cannot load shared script spec: {shared_script}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    # The shared manager imports its siblings by bare name. A workspace
    # launcher of the same name may already be cached in this interpreter.
    siblings = ("fetch_workshop_item", "update_workshop_tags")
    previous = {name: sys.modules.pop(name) for name in siblings if name in sys.modules}
    sys.path.insert(0, str(shared_script.resolve().parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
        for name in siblings:
            sys.modules.pop(name, None)
        sys.modules.update(previous)
    return module


def load_workspace_targets(root: Path = ROOT) -> tuple[str, list[dict[str, Any]]]:
    """Load `workshop-targets.json` and `.workshop/<name>.json` IDs."""
    manifest_path = root / "workshop-targets.json"
    if not manifest_path.is_file():
        raise LauncherError(f"Manifest not found: {manifest_path}")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise LauncherError(f"Failed to read {manifest_path}: {exc}") from None

    default_name = str(manifest.get("default") or "sol").strip()
    raw_targets = manifest.get("targets")
    if not isinstance(raw_targets, list) or not raw_targets:
        raise LauncherError(f"No targets listed in {manifest_path}")

    records: list[dict[str, Any]] = []
    for entry in raw_targets:
        if not isinstance(entry, dict) or not entry.get("name"):
            raise LauncherError(f"Invalid target entry in {manifest_path}: {entry!r}")
        name = str(entry["name"]).strip()
        directory = (root / str(entry["directory"])).resolve()
        profile_path = root / ".workshop" / f"{name}.json"
        if not profile_path.is_file():
            raise LauncherError(f"Missing workshop profile for target '{name}': {profile_path}")
        try:
            cfg = json.loads(profile_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise LauncherError(f"Failed to read {profile_path}: {exc}") from None
        mods = cfg.get("mods") if isinstance(cfg, dict) else None
        if not isinstance(mods, list) or not mods or not isinstance(mods[0], dict):
            raise LauncherError(f"Missing mods[0] in {profile_path}")
        item_id = mods[0].get("id")
        if isinstance(item_id, bool) or not isinstance(item_id, int) or item_id <= 0:
            raise LauncherError(f"Invalid mods[0].id in {profile_path}: {item_id!r}")

        raw_descs = entry.get("descriptions") or {}
        if not isinstance(raw_descs, dict):
            raise LauncherError(f"Target '{name}' descriptions must be an object.")
        descriptions = {
            str(lang).strip().lower(): (root / str(rel_path)).resolve()
            for lang, rel_path in raw_descs.items()
        }
        thumb_rel = str(mods[0].get("thumbnail") or ".metadata/thumbnail.png")
        records.append(
            {
                "name": name,
                "item_id": item_id,
                "directory": directory,
                "mod_id": str(entry.get("mod_id") or ""),
                "metadata": (directory / ".metadata" / "metadata.json").resolve(),
                "thumbnail": (directory / thumb_rel).resolve(),
                "descriptions": descriptions,
            }
        )
    return default_name, records


def select_targets(
    *,
    root: Path,
    target_name: str | None,
    all_targets: bool,
    item_id: str | None,
    allow_all: bool,
) -> tuple[bool, list[dict[str, Any]]]:
    """Resolve target list vs explicit `--item-id`, enforcing mutual exclusions.

    Returns `(using_raw_item_id, target_records)`.
    """
    if all_targets and not allow_all:
        raise LauncherError("--all-targets is only supported for validate, status, diff, and pull.")
    if item_id is not None and (target_name is not None or all_targets):
        raise LauncherError("Pass --item-id OR --target/--all-targets, not both.")
    if all_targets and target_name is not None:
        raise LauncherError("Pass either --target or --all-targets, not both.")

    if item_id is not None:
        return True, [{"name": f"item:{item_id}", "item_id": item_id}]

    default_name, records = load_workspace_targets(root)
    if all_targets:
        return False, records

    chosen_name = (target_name or default_name).strip()
    by_name = {rec["name"]: rec for rec in records}
    if chosen_name not in by_name:
        valid = ", ".join(by_name)
        raise LauncherError(f"Unknown workshop target {chosen_name!r}. Valid targets: {valid}")
    return False, [by_name[chosen_name]]


def _parse_lang_filter(raw: str | None, resolve_fn: Callable[[str], tuple[str, int]]) -> list[str] | None:
    if raw is None:
        return None
    langs: list[str] = []
    for part in raw.split(","):
        cleaned = part.strip()
        if not cleaned:
            continue
        canonical, _ = resolve_fn(cleaned)
        if canonical not in langs:
            langs.append(canonical)
    if not langs:
        raise LauncherError("--lang cannot be empty.")
    return langs


def _has_flag(rest: list[str], *flags: str) -> bool:
    for token in rest:
        if token in flags or any(token.startswith(f"{flag}=") for flag in flags):
            return True
    return False


def _filter_target_descriptions(
    target: dict[str, Any],
    lang_filter: list[str] | None,
) -> dict[str, Path]:
    descs: dict[str, Path] = target["descriptions"]
    if not descs:
        raise LauncherError(f"Target '{target['name']}' has no descriptions configured in workshop-targets.json.")
    if lang_filter is None:
        return dict(descs)
    selected: dict[str, Path] = {}
    for lang in lang_filter:
        if lang not in descs:
            available = ", ".join(descs)
            raise LauncherError(
                f"Target '{target['name']}' has no mapped description for '{lang}' (available: {available})."
            )
        selected[lang] = descs[lang]
    return selected


def build_parser() -> argparse.ArgumentParser:
    """Build workspace CLI parser wrapping shared subcommands + `sync-desc` / `sync-tags`."""
    parser = argparse.ArgumentParser(
        description=(
            "SOL Steam Workshop manager (targets from workshop-targets.json + .workshop/*.json; "
            "delegates to .eu5-base/scripts/workshop_manager.py)."
        )
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def add_target_flags(p: argparse.ArgumentParser, *, allow_all: bool) -> None:
        p.add_argument("--target", default=None, help="Target name in workshop-targets.json (default: sol).")
        if allow_all:
            p.add_argument("--all-targets", action="store_true", help="Run across every target in workshop-targets.json.")
        p.add_argument("--item-id", default=None, help="Override with a raw Workshop ID (cannot combine with --target).")
        p.add_argument("--lang", default=None, help="Comma-separated language filter (e.g. zh or en,zh).")

    p_val = sub.add_parser("validate", help="Offline validation for one target or --all-targets.")
    add_target_flags(p_val, allow_all=True)
    p_val.add_argument("--no-tags", action="store_true", help="Skip metadata.json tag checks during validation.")

    p_status = sub.add_parser("status", help="Inspect live Workshop status for one target or --all-targets.")
    add_target_flags(p_status, allow_all=True)

    p_diff = sub.add_parser("diff", help="Diff local mapped descriptions & tags against Steam.")
    add_target_flags(p_diff, allow_all=True)
    p_diff.add_argument("--include-tags", action="store_true", help="Include metadata.json tags in diff (default).")
    p_diff.add_argument("--no-tags", action="store_true", help="Diff descriptions only, skipping metadata tags.")

    p_pull = sub.add_parser("pull", help="Pull live Workshop descriptions to files or mapped docs/ files.")
    add_target_flags(p_pull, allow_all=True)
    p_pull.add_argument("--sync-docs", action="store_true", help="Write directly to target's mapped docs/workshop_description_*.txt files.")
    p_pull.add_argument("--out-dir", type=Path, default=None, help="Output directory when not using --sync-docs.")

    p_upd = sub.add_parser("update", help="Granularly update selected fields for a single target or --item-id.")
    add_target_flags(p_upd, allow_all=False)
    p_upd.add_argument("--sync-desc", action="store_true", help="Attach mapped descriptions for target.")
    p_upd.add_argument("--sync-tags", action="store_true", help="Attach target .metadata/metadata.json tags.")
    p_upd.add_argument("--sync-thumbnail", action="store_true", help="Attach target thumbnail.")
    p_upd.add_argument("--sync-content", action="store_true", help="Attach target build directory.")

    p_sdesc = sub.add_parser("sync-desc", help="Shorthand for `update --sync-desc` (description-only update).")
    add_target_flags(p_sdesc, allow_all=False)

    p_stags = sub.add_parser("sync-tags", help="Shorthand for `update --sync-tags` (tags-only update).")
    add_target_flags(p_stags, allow_all=False)

    return parser


def _build_forwarded_args(
    *,
    command: str,
    using_raw_id: bool,
    target: dict[str, Any],
    rest: list[str],
    args: argparse.Namespace,
    lang_filter: list[str] | None,
    root: Path = ROOT,
) -> list[str]:
    item_id = str(target["item_id"])
    workspace_steam_dll = (root / ".workshop" / "bin" / "steam_api64.dll").resolve()
    auto_dll_args = (
        ["--steam-dll", str(workspace_steam_dll)]
        if workspace_steam_dll.is_file() and not _has_flag(rest, "--steam-dll", "--game-dir")
        else []
    )

    if command == "status":
        forwarded = ["status", "--item-id", item_id, *rest]
        if args.lang is not None:
            forwarded.extend(["--lang", args.lang])
        if _has_flag(rest, "--check-owner"):
            forwarded.extend(auto_dll_args)
        return forwarded

    if command == "validate":
        forwarded = ["validate", "--item-id", item_id, *rest]
        if not using_raw_id:
            if not _has_flag(rest, "--desc") and target["descriptions"]:
                for lang, path in _filter_target_descriptions(target, lang_filter).items():
                    forwarded.extend(["--desc", f"{lang}={path}"])
            if not getattr(args, "no_tags", False) and not _has_flag(rest, "--metadata", "--tags") and target["metadata"].is_file():
                forwarded.extend(["--metadata", str(target["metadata"])])
            if not _has_flag(rest, "--thumbnail") and target["thumbnail"].is_file():
                forwarded.extend(["--thumbnail", str(target["thumbnail"])])
        return forwarded

    if command == "diff":
        forwarded = ["diff", "--item-id", item_id, *rest]
        if not using_raw_id:
            if not _has_flag(rest, "--desc") and target["descriptions"]:
                for lang, path in _filter_target_descriptions(target, lang_filter).items():
                    forwarded.extend(["--desc", f"{lang}={path}"])
            if not args.no_tags and not _has_flag(rest, "--metadata", "--tags") and target["metadata"].is_file():
                forwarded.extend(["--metadata", str(target["metadata"])])
        return forwarded

    if command == "pull":
        if args.sync_docs and (args.out_dir is not None or _has_flag(rest, "--desc-out")):
            raise LauncherError("--sync-docs cannot be combined with --out-dir or --desc-out.")
        forwarded = ["pull", "--item-id", item_id, *rest]
        if args.sync_docs:
            if using_raw_id:
                raise LauncherError("--sync-docs requires a named --target or --all-targets, not --item-id.")
            for lang, path in _filter_target_descriptions(target, lang_filter).items():
                forwarded.extend(["--desc-out", f"{lang}={path}"])
            return forwarded
        if args.out_dir is not None:
            target_dir = args.out_dir / target["name"] if args.all_targets else args.out_dir
            forwarded.extend(["--out-dir", str(target_dir)])
        if args.lang is not None:
            forwarded.extend(["--lang", args.lang])
        return forwarded

    # update / sync-desc / sync-tags
    sync_desc = command == "sync-desc" or getattr(args, "sync_desc", False)
    sync_tags = command == "sync-tags" or getattr(args, "sync_tags", False)
    sync_thumb = getattr(args, "sync_thumbnail", False)
    sync_content = getattr(args, "sync_content", False)

    if using_raw_id and any((sync_desc, sync_tags, sync_thumb, sync_content)):
        raise LauncherError("--sync-* options require --target (cannot combine with raw --item-id).")

    if command == "sync-desc" and _has_flag(rest, "--metadata", "--tags", "--thumbnail", "--content", "--visibility"):
        raise LauncherError("sync-desc only updates descriptions; use `update` for other fields.")

    forwarded = ["update", "--item-id", item_id, *rest, *auto_dll_args]
    if sync_desc and not _has_flag(rest, "--desc"):
        for lang, path in _filter_target_descriptions(target, lang_filter).items():
            forwarded.extend(["--desc", f"{lang}={path}"])
    if sync_tags and not _has_flag(rest, "--metadata", "--tags"):
        forwarded.extend(["--metadata", str(target["metadata"])])
    if sync_thumb and not _has_flag(rest, "--thumbnail"):
        forwarded.extend(["--thumbnail", str(target["thumbnail"])])
    if sync_content and not _has_flag(rest, "--content"):
        forwarded.extend(["--content", str(target["directory"])])
    return forwarded


def main(
    argv: list[str] | None = None,
    *,
    root: Path = ROOT,
    shared_script: Path | None = None,
    shared_runner: Callable[[list[str]], int] | None = None,
) -> int:
    """Workspace launcher entrypoint."""
    raw_args = list(sys.argv[1:] if argv is None else argv)
    parser = build_parser()

    try:
        args, rest = parser.parse_known_args(raw_args)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 2

    target_shared = shared_script if shared_script is not None else root / ".eu5-base" / "scripts" / "workshop_manager.py"

    try:
        if shared_runner is None:
            shared_mod = _load_shared_module(target_shared)
            run_shared = shared_mod.main
            resolve_lang_fn = shared_mod.fwi.resolve_language
        else:
            run_shared = shared_runner
            # Resolve aliases via shared module if available, else minimal identity.
            if target_shared.is_file():
                resolve_lang_fn = _load_shared_module(target_shared).fwi.resolve_language
            else:
                aliases = {"en": "english", "zh": "schinese", "zh-cn": "schinese", "zh_cn": "schinese"}
                resolve_lang_fn = lambda s: (aliases.get(s.strip().lower(), s.strip().lower()), 0)

        allow_all = args.command in ("validate", "status", "diff", "pull")
        all_targets = bool(getattr(args, "all_targets", False)) or _has_flag(rest, "--all-targets")
        lang_filter = _parse_lang_filter(getattr(args, "lang", None), resolve_lang_fn)
        using_raw_id, targets = select_targets(
            root=root,
            target_name=args.target,
            all_targets=all_targets,
            item_id=args.item_id,
            allow_all=allow_all,
        )

        json_mode = _has_flag(rest, "--json")
        batch_json_rows: list[dict[str, Any]] = []
        worst_exit = 0

        for idx, target in enumerate(targets):
            forwarded = _build_forwarded_args(
                command=args.command,
                using_raw_id=using_raw_id,
                target=target,
                rest=rest,
                args=args,
                lang_filter=lang_filter,
                root=root,
            )

            if len(targets) > 1 and json_mode:
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc = int(run_shared(forwarded))
                raw_out = buf.getvalue().strip()
                parsed_row: dict[str, Any] = {"target": target["name"], "item_id": target["item_id"]}
                if raw_out:
                    parsed_row.update(json.loads(raw_out))
                batch_json_rows.append(parsed_row)
            else:
                if len(targets) > 1:
                    if idx > 0:
                        print()
                    print(f"=== Target: {target['name']} (item_id={target['item_id']}) ===")
                rc = int(run_shared(forwarded))

            if rc != 0:
                if len(targets) > 1 and args.command in ("validate", "status", "diff"):
                    worst_exit = max(worst_exit, rc)
                else:
                    return rc

        if len(targets) > 1 and json_mode:
            print(json.dumps(batch_json_rows, ensure_ascii=False, indent=2))
        return worst_exit
    except LauncherError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
