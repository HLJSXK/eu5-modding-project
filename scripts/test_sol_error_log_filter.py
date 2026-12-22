"""Protect mod diagnostics even when a vanilla rule matches their engine prefix."""
from pathlib import Path
import re
import runpy
import sys
import unittest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]
FILTER = runpy.run_path(str(ROOT / ".eu5-base/error_log_filter.py"))


def settings():
    args = FILTER["build_parser"]().parse_args(["--config", str(ROOT / "error_log_filter_config.json")])
    return FILTER["load_settings"](args)


class ProtectedDiagnosticTests(unittest.TestCase):
    def test_project_markers_override_broad_rules_only(self):
        config = settings()
        prefix = "[jomini_script_system.cpp:256]:"
        rule = FILTER["FilterRule"]
        rules = [rule("contains", prefix, 1), rule("regex", "error", 2, re.compile("error"))]
        entries = [f"[05:24:42]{prefix} Script system error!\n  {name}\n" for name in (
            "common/scripted_effects/C_SOL_substitution.txt:3897",
            "var:SoL_ls_rank", "global_variable_map(gls_country_consumes_wheat|this)",
            "sol_obs_coffee_obsession_mod", "SOL_OBS_TEA_PIVOT", "SOL_obs_effects.txt",
            "global_living_standard", "obsession_trial", "fashion_tobacco",
            "gui/vanilla/cmfg_location_window_vanilla_types.gui", "gui/location_window.gui",
            r"gui\shared\goods_details.gui", "gui/shared/market_tooltips.gui",
        )]
        vanilla = f"[05:24:42]{prefix} Script system error!\n  events/vanilla.txt:1\n"
        self.assertEqual(FILTER["filter_entries"](entries + [vanilla], rules, config.protected_markers),
                         (entries, 0, 1))
        self.assertEqual(FILTER["filter_entries"](entries, rules)[0], [])
        exact = rule("exact", FILTER["match_key"](entries[0]), 3)
        self.assertEqual(FILTER["filter_entries"](entries[:1], [exact], config.protected_markers)[0], [])

    def test_recorded_market_chain_survives_real_rules_when_available(self):
        import shutil
        from tempfile import TemporaryDirectory

        path = ROOT / "data/saves/obsession_decade_capture/logs/c441e32e-c3b4-4731-b3b4-613e6b77c290/game.log"
        if not path.is_file():
            self.skipTest("local observer archive unavailable")
        config = settings()
        with TemporaryDirectory() as work:
            # Loading rules may canonicalize the file. Keep the shared source read-only.
            rules = FILTER["load_filter_rules"](Path(shutil.copyfile(config.vanilla_filters, Path(work) / "rules.txt")))
        rows = [e for e in FILTER["split_log_entries"](FILTER["read_text"](path))
                if "C_SOL_substitution.txt" in e and "4294967295" in e]
        self.assertEqual(len(rows), 85)
        self.assertEqual(FILTER["filter_entries"](rows, rules)[0], [])
        self.assertEqual(FILTER["filter_entries"](rows, rules, config.protected_markers), (rows, 0, 0))

    def test_all_shipped_script_and_gui_paths_are_covered(self):
        markers = settings().protected_markers
        for path in (ROOT / "src").glob("*/**/*"):
            if path.suffix not in (".gui", ".yml", ".txt") or path.name.lower() == "readme.txt":
                continue
            relative = "/".join(path.parts[len(ROOT.parts)+3:]).casefold()
            self.assertTrue(any(m in relative for m in markers), relative)
