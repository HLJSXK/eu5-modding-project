#!/usr/bin/env python3
"""Build the standalone CM location window with SOL local income."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from sync_location_window import (
    REPO_ROOT, SOURCE_PATH, generate_location_window, generate_vanilla_location_types,
)

TARGET_PATH = REPO_ROOT / "src/sol_standalone/in_game/gui/location_window.gui"
TARGET_VANILLA_TYPES_PATH = TARGET_PATH.parent / "vanilla/cmfg_location_window_vanilla_types.gui"

VANILLA_INCOME = 'raw_text = "[Location.GetTotalIncome|g2]@income!"'
SOL_INCOME = 'raw_text = "[Location.MakeScope.ScriptValue(\'local_sol_total_income\')|g2]@income!"'


def generate() -> str:
    text = generate_location_window(Path(__file__).name)
    text = text.replace("# Its templates come from CMF's vanilla copies.",
                        "# Standalone supplies the vanilla templates alongside this window.")
    income_count = text.count(VANILLA_INCOME)
    if income_count != 1:
        raise RuntimeError(
            f"Expected exactly one vanilla income anchor, found {income_count}: {VANILLA_INCOME}"
        )
    return text.replace(VANILLA_INCOME, SOL_INCOME, 1)


def generate_outputs() -> dict[Path, str]:
    return {
        TARGET_PATH: generate(),
        TARGET_VANILLA_TYPES_PATH: generate_vanilla_location_types(Path(__file__).name),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check",
        action="store_true",
        help="Return non-zero if the target does not match the generated output.",
    )
    args = parser.parse_args()

    generated_outputs = generate_outputs()

    if args.check:
        failed = False
        for path, generated in generated_outputs.items():
            if not path.exists():
                print(f"[FAIL] Missing generated target: {path.relative_to(REPO_ROOT)}")
                failed = True
                continue
            current = path.read_text(encoding="utf-8-sig")
            if current != generated:
                print(f"[FAIL] Out of date: {path.relative_to(REPO_ROOT)}")
                failed = True
            else:
                print(f"[OK] Up to date: {path.relative_to(REPO_ROOT)}")
        if failed:
            print("       Run: $env:PYTHONUTF8='1'; & $env:EU5_PYTHON scripts/generate_sol_location_window.py")
            return 1
        return 0

    for path, generated in generated_outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(generated, encoding="utf-8")
        print(f"[OK] Generated {path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
