"""Offline regressions for overlapping profiler rows and year comparisons."""
import io
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import parse_sol_profiler as profiler


def sample(year=1342, pulse="0.5", vanilla="0.8"):
    file = "common/SOL_obs_effects.txt"
    labels = {"1": "sol_obs_monthly_pulse", "2": "sol_obs_month_step", "3": "sol_obs_tobacco.visible"}
    manifest = {"year": year, "source_index": {file: {"labels": labels, "sha256": "fixture"}}}

    def rows(*body):
        return profiler.read_rows(("\n".join([";".join(profiler.HEADER), *body])).encode())

    visible = f"trigger @ {file}:3;0.02;100;0.1;0;0.6;0.9;0;0"
    root = f"on_actions (effect) @ {file}:1;0.5;2;0.3;0;0;0.5;0;0"
    economy = "effect @ common/A_SOL_economy.txt:6;0.6;2;0.7;0;0.2;1;0;0"
    base = [] if vanilla is None else [f"trigger @ common/other.txt:7;{vanilla};1;1;1;1;1;1;1"]
    entry = rows(visible, root.replace(";0.5;2;", f";{pulse};2;"), economy, *base)
    detail = rows(visible, root, f"effect @ {file}:2;0.5;2;0.3;0;0.1;0.5;0;0", economy,
                  "effect @ common/A_SOL_economy.txt:8;0.7;2;0.7;0;0.1;1;0;0", *base)
    return profiler.summarize(dict(zip(profiler.NAMES, [entry, detail])), manifest)


class ProfilerTests(unittest.TestCase):
    def test_world_monthly_entry_is_labeled_without_changing_obsession_totals(self):
        file = profiler.ECONOMY_ACTIONS
        index = profiler.source_index([file])
        label = "sol_economy_global_monthly_pulse"
        line, = [n for n, name in index[file]["labels"].items() if name == label]
        header = ";".join(profiler.HEADER)
        entry = f"on_actions (effect) @ {file}:{line};0.1;12;0.1;0;0;0.1;0;0"
        views = {k: profiler.read_rows((header + "\n" + entry).encode()) for k in profiler.NAMES}
        data = profiler.summarize(views, {"year": 1400, "source_index": index})
        self.assertEqual(data["views"]["profiling.csv"][0]["label"], label)
        self.assertEqual(profiler.bucket(file), "sol_other")

    def test_overlapping_rows_never_inflate_bottleneck_leaders(self):
        data = sample()
        groups = data["metrics"]["scopes"]
        for key, bn, own in [("all", 800, 2000), ("sol", 700, 1000), ("obsession", 500, 700)]:
            self.assertEqual(groups[key]["largest_bottleneck_row"]["bottleneck_mU"], bn)
            self.assertEqual(groups[key]["self_mU"], own)
        self.assertEqual(groups["obsession"]["self_pct_sol"], 70)
        self.assertEqual(groups["sol"]["largest_bottleneck_row"]["bottleneck_pct_total"], 70)
        self.assertEqual(data["metrics"]["month"]["mean_bottleneck_uU"], 250000)
        self.assertEqual(list(data["files_by_bottleneck"])[0], "common/other.txt")
        self.assertEqual(groups["sol"]["entry_bn_mU"], 600)
        self.assertEqual(groups["sol"]["overlapping_entry_index_mU"], 1120)
        self.assertEqual(groups["all"]["grouped_entry_bn_mU"], 1920)
        self.assertEqual(groups["sol"]["grouped_entry_bn_mU"], 1120)
        self.assertEqual(groups["sol"]["entry_bn_pct_vanilla"], 140)
        self.assertAlmostEqual(groups["sol"]["entry_bn_pct_all"], 100 * 1120 / 1920)
        self.assertEqual(groups["sol"]["vs_vanilla"]["entry_bn_mU"], 0.75)
        self.assertEqual(groups["sol_other"]["self_mU"], 300)
        self.assertEqual(groups["vanilla"]["self_mU"], 1000)
        self.assertEqual(groups["obsession"]["vs_vanilla"]["self_mU"], 0.7)
        self.assertEqual(profiler.bucket("common/SOL_fashion_test.txt"), "obsession")
        self.assertEqual(profiler.bucket("common/console.txt"), "vanilla")

    def test_single_run_leads_with_grouped_bn_and_both_denominators(self):
        md = profiler.report(sample())
        first = md.split("\n\n")[2]
        self.assertLess(first.index("Grouped Entry BN Sum"), first.index("Peak single-entry BN"))
        self.assertLess(first.index("Peak single-entry BN"), first.index("Multithreaded Σ Self"))
        self.assertIn("% vs Vanilla | % of All Entries", first)
        for row in ("Vanilla (原版) | 0.800 | 100.0000% | 41.6667% | 1 | 0.800 (1.0000×)",
                    "SOL（不含痴迷） | 0.600 | 75.0000% | 31.2500% | 1 | 0.600 (0.7500×)",
                    "SOL（总计） | 1.120 | 140.0000% | 58.3333% | 3 | 0.600 (0.7500×)",
                    "Obsession / Fashion（痴迷） | 0.520 | 65.0000% | 27.0833% | 2 | 0.500 (0.6250×)"):
            self.assertIn(row, first)
        self.assertIn("`sol_obs_monthly_pulse L1` · on_actions (effect) #3 | 0.700 (0.7000×)", first)
        self.assertIn("入口表 BN 汇总（含少量嵌套重叠，用于横向对比各模块总瓶颈体量，不可直接等同精确帧时间占比）", md)
        self.assertIn("**0.800** `other.txt L7`", md)
        self.assertIn("0.6250× vs largest Vanilla entry", md)

    def test_zero_and_absent_vanilla_are_not_fake_ratios(self):
        for value in ("0", None):
            data = sample(vanilla=value)
            groups = data["metrics"]["scopes"]
            self.assertIsNone(groups["sol"]["vs_vanilla"]["entry_bn_mU"])
            self.assertIn("SOL（总计） | 1.120 | — | 100.0000% | 3 | 0.600 (—)", profiler.report(data))
            self.assertIsNone(groups["sol"]["entry_bn_pct_vanilla"])
            if value is None:
                self.assertIsNone(groups["obsession"]["vs_vanilla"]["self_mU"])

    def test_secondary_hotspot_and_entry_order(self):
        data = sample()
        hot = data["obsession_hotspots"]
        self.assertEqual(hot["by_self"][0]["line"], 3)
        self.assertEqual(hot["by_bottleneck"][0]["line"], 1)
        self.assertEqual(hot["entries_by_bottleneck"][0]["line"], 1)
        md = profiler.report(data)
        self.assertIn("Bottleneck U | Total U | Self U", md)
        self.assertIn("0.020 | 0.900 | 0.600 | 2.2222%", md)
        self.assertLess(md.index("hotspots by Bottleneck"), md.index("hotspots by multithreaded Self"))

    def test_mixed_pulse_rejected_even_with_matching_total(self):
        with self.assertRaisesRegex(ValueError, "Monthly pulse"):
            sample(pulse="0.4")

    def test_two_years_and_unknown_denominators(self):
        with tempfile.TemporaryDirectory() as tmp:
            for year in (1343, 1342):
                folder = Path(tmp) / f"prof_{year}"
                folder.mkdir()
                data = sample(year, vanilla="0.4" if year == 1343 else "0.8")
                if year == 1343:
                    data["metrics"]["months"] = None
                else:
                    data["metrics"]["passes"]["tea"] = 4
                    data["metrics"]["goods"]["tea"]["service_node"].update(calls=5252, bottleneck_mU=116)
                profiler.write_json(folder / "parsed.json", data)
            out = io.StringIO()
            with redirect_stdout(out):
                profiler.compare(Path(tmp))
        md = out.getvalue()
        self.assertLess(md.index("prof_1342"), md.index("prof_1343"))
        first = md.split("\n\n")[1]
        for label in profiler.SCOPES.values():
            self.assertEqual(first.count(label), 2)
        self.assertIn("Grouped Entry BN Sum U | % vs Vanilla | % of All Entries", first)
        self.assertIn("prof_1342 | 2 | SOL（总计） | 1.120 | 140.0000% | 58.3333% | 3 | 0.600 (0.7500×)", first)
        self.assertIn("prof_1343 | — | SOL（总计） | 1.120 | 280.0000% | 73.6842% | 3 | 0.600 (1.5000×)", first)
        self.assertEqual(first.count("`sol_obs_monthly_pulse L1` · on_actions (effect) #3 | 0.700 (0.7000×)"), 2)
        self.assertEqual(md.count("Top 12 entries"), 2)
        self.assertEqual(md.count("| Rank | Vanilla (原版) | SOL（不含痴迷） | Obsession / Fashion（痴迷） |"), 2)
        self.assertIn(profiler.ACCOUNTING, md)
        self.assertIn("prof_1342 | tea | 4", md)
        self.assertIn("5,252 (1,313.00) | 0.116", md)
        self.assertIn("250.000 / 250.000 / 50.000 · Obs Σ Self 350.000", md)
        self.assertIn("— / — / — · Obs Σ Self —", md)
        self.assertIsNone(profiler.percent(0, 0))

    def test_index_existing_pair_once_and_reparse_with_frozen_sources(self):
        raw = (";".join(profiler.HEADER) + "\neffect @ common/SOL_obs_effects.txt:2;1;12;1;0;1;1;0;0\n").encode()
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            folder = Path(tmp) / "prof_run2"
            folder.mkdir()
            for name in profiler.NAMES:
                (folder / name).write_bytes(raw)
            index = {"common/SOL_obs_effects.txt": {"labels": {"2": "sol_obs_month_step"}, "sha256": "fixture"}}
            with patch.object(profiler, "source_index", return_value=index), \
                    patch.object(subprocess, "check_output", side_effect=["head", "dirty"]):
                profiler.parse(folder, init_label="run2")
            path = folder / "manifest.json"
            original = path.read_bytes()
            manifest = json.loads(original)
            self.assertIsNone(manifest["year"])
            self.assertEqual(manifest["label"], "run2")
            self.assertEqual(manifest["observed_counts"]["months"], 12)
            self.assertEqual(manifest["source_index"], index)
            self.assertTrue(manifest["git_dirty"])
            for name in profiler.NAMES:
                self.assertEqual((folder / name).read_bytes(), raw)
                self.assertEqual(manifest["files"][name]["sha256"], profiler.sha(raw))
            with self.assertRaises(FileExistsError):
                profiler.parse(folder, init_label="replacement")
            with patch.object(profiler, "source_index", side_effect=AssertionError):
                profiler.parse(folder)
            self.assertEqual(path.read_bytes(), original)
            self.assertIn("run2 (year TBD)", (folder / "summary.md").read_text(encoding="utf-8"))
            (folder / profiler.NAMES[1]).write_bytes(raw.replace(b";12;", b";24;"))
            with self.assertRaisesRegex(ValueError, "integrity"):
                profiler.parse(folder)

    def test_old_archive_must_be_reparsed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "prof_old"
            path.mkdir()
            profiler.write_json(path / "parsed.json", {"metrics": {"scopes": {"sol": {}}}})
            with self.assertRaisesRegex(ValueError, "Reparse .*Vanilla"):
                profiler.compare(Path(tmp))

    def test_required_profiler_route(self):
        for args in [("--task", "新开一个 profile 和原版对比"), ("--task", "分析卡顿和瓶颈"),
                     ("--files", "scripts/parse_sol_profiler.py"), ("--files", "data/perf_logs/new/profiling.csv"),
                     ("--task", "Fashion profiler", "--files", "data/perf_logs/"),
                     ("--task", "修改事件标题文字")]:
            with self.subTest(args=args):
                result = subprocess.run([sys.executable, "-X", "utf8", "scripts/ai_context.py", *args, "--json"],
                                        cwd=profiler.ROOT, check=True, capture_output=True, encoding="utf-8")
                context = json.loads(result.stdout)
                alerts = [a for a in context["alerts"] if a["id"] == "eu5_script_profiler_vanilla_bottleneck"]
                cards = [c for c in context["cards"] if c["path"].endswith("/eu5_script_profiler.md")]
                expected = int(args[-1] != "修改事件标题文字")
                self.assertEqual((len(alerts), len(cards)), (expected, expected))
                if expected:
                    self.assertEqual(alerts[0]["severity"], "required")
                    self.assertEqual(alerts[0]["card"], cards[0]["path"])
                    for term in ("Bottleneck Time first", "Vanilla", "--compare", "Σ Self",
                                 "Grouped Entry BN Sum", "% vs Vanilla", "% of All Entries", "single-entry"):
                        self.assertIn(term, alerts[0]["message"])


if __name__ == "__main__":
    unittest.main()
