#!/usr/bin/env python3
"""
Run the active SOL code-generation chain for one or more deploy targets.

Update mode stamps selected metadata versions and stable's migration marker from one date.

Usage:
  $env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/gen_sol_chain.py
  $env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/gen_sol_chain.py --target stable
  $env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/gen_sol_chain.py --target sol_standalone
  $env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/gen_sol_chain.py --target sol_pp_compatibility_submod
  $env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/gen_sol_chain.py --target sol_mnt_compatibility_submod
  $env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/gen_sol_chain.py --target sol_jtg_compatibility_submod
  $env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/gen_sol_chain.py --check
"""

import argparse
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = Path(__file__).resolve().parent.parent
BASE_TARGET_NAMES = ("stable", "sol_standalone")
COMPAT_TARGET_NAMES = (
    "sol_pp_compatibility_submod",
    "sol_mnt_compatibility_submod",
    "sol_jtg_compatibility_submod",
)
TARGET_NAMES = (*BASE_TARGET_NAMES, *COMPAT_TARGET_NAMES)


def _resolve_targets(target: str) -> list[str]:
    if target == "all":
        return list(TARGET_NAMES)
    if target in TARGET_NAMES:
        return [target]
    raise ValueError(f"Unknown target: {target}")


def _run(args: list[str]) -> None:
    result = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", *args],
        cwd=REPO_ROOT,
    )
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the active SOL generation chain."
    )
    parser.add_argument(
        "--target",
        choices=[*TARGET_NAMES, "all"],
        default="all",
        help="Deploy target to update/check (default: all).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check generated outputs without writing files.",
    )
    parser.add_argument("--skip-version", action="store_true", help="Regenerate without stamping a release version.")
    args = parser.parse_args()

    targets = _resolve_targets(args.target)
    mode_args = ["--check"] if args.check else []

    _run(["scripts/gen_whole_group_baskets.py", "--check"])
    if not args.check and not args.skip_version:
        _run(["scripts/update_mod_version.py", "--target", args.target])

    base_targets = [target for target in targets if target in BASE_TARGET_NAMES]
    if base_targets:
        target_arg = "all" if len(base_targets) == len(BASE_TARGET_NAMES) else base_targets[0]
        _run(["scripts/gen_pop_goods.py", "--target", target_arg, *mode_args])
        _run(["scripts/gen_demand_csv.py", *mode_args])
        _run(["scripts/gen_market_unit_consumption.py", "--target", target_arg, *mode_args])
        _run(["scripts/gen_sol_substitution.py", "--target", target_arg, *mode_args])
        _run(["scripts/gen_sol_economy_effects.py", "--target", target_arg, *mode_args])
        # The local economy UI (including L2 goods tables), HUD and goods tooltip override. They build from
        # SOL_living_standard_kit.gui and data/goods_weights.csv, and must run before
        # the compatibility generators, which rebuild the goods block inside their output.
        _run(["scripts/gen_sol_ls_gui.py", "--target", target_arg, *mode_args])
        _run(["scripts/gen_sol_lshud.py", "--target", target_arg, *mode_args])
        _run(["scripts/sol_obsession_art.py", "--check" if args.check else "--render"])
        for target in base_targets:
            _run(["scripts/gen_sol_obsession_trial.py", "--target", target, *mode_args])
        _run(["scripts/gen_sol_obsession_situations.py", "--target", target_arg, *mode_args])
        if "stable" in base_targets:
            _run(["scripts/export_obsession_events_site.py", *mode_args])
        _run(["scripts/gen_sol_goods_tooltip.py", "--target", target_arg, *mode_args])

    if "sol_standalone" in base_targets:
        location_args = ["--check"] if args.check else []
        _run(["scripts/generate_sol_location_window.py", *location_args])

    if "stable" in base_targets:
        location_args = ["--check"] if args.check else []
        _run(["scripts/sync_location_window.py", *location_args])

    if "sol_pp_compatibility_submod" in targets:
        _run(["scripts/gen_sol_pp_compat.py", *mode_args])

    if "sol_mnt_compatibility_submod" in targets:
        _run(["scripts/gen_sol_mnt_compat.py", *mode_args])

    if "sol_jtg_compatibility_submod" in targets:
        _run(["scripts/gen_sol_jtg_compat.py", *mode_args])

    _run(["scripts/gen_sol_state_gc.py", "--target", args.target, *mode_args])
    # Mirror English only after every target has finished generating its localization.
    _run(["scripts/gen_sol_loc_fallbacks.py", "--target", args.target, *mode_args])


if __name__ == "__main__":
    main()
