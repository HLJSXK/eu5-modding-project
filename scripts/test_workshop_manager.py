#!/usr/bin/env python3
"""Offline tests for the workspace scripts/workshop_manager.py wrapper."""

from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
SHARED_TESTS = ROOT / ".eu5-base" / "scripts" / "test_workshop_manager.py"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import workshop_manager as launcher  # noqa: E402


class WorkspaceWorkshopManagerTests(unittest.TestCase):
    def test_shared_import_isolated_from_cached_workspace_launchers(self) -> None:
        cached = {name: object() for name in ("fetch_workshop_item", "update_workshop_tags")}
        original_path = sys.path.copy()
        with mock.patch.dict(sys.modules, cached):
            manager = launcher._load_shared_module(launcher.DEFAULT_SHARED_SCRIPT)
            for name, module in cached.items():
                self.assertIs(sys.modules[name], module)
            for module in (manager.fwi, manager.uwt):
                self.assertEqual(Path(module.__file__).resolve().parent, SHARED_TESTS.resolve().parent)
            self.assertEqual(sys.path, original_path)

    def test_all_five_manifest_targets_load_with_descriptions(self) -> None:
        default_name, records = launcher.load_workspace_targets(ROOT)
        self.assertEqual(default_name, "sol")
        names = [rec["name"] for rec in records]
        self.assertEqual(names, ["sol", "sol-standalone", "sol-pp", "sol-mnt", "sol-jtg"])
        for rec in records:
            with self.subTest(target=rec["name"]):
                self.assertIn("english", rec["descriptions"])
                self.assertIn("schinese", rec["descriptions"])
                self.assertTrue(rec["descriptions"]["english"].is_file())
                self.assertTrue(rec["descriptions"]["schinese"].is_file())
                self.assertTrue(rec["metadata"].is_file())

    def test_sync_desc_shorthand_single_and_all_languages(self) -> None:
        captured: list[list[str]] = []

        def fake_runner(args: list[str]) -> int:
            captured.append(args)
            return 0

        rc = launcher.main(
            ["sync-desc", "--target", "sol-pp", "--lang", "zh", "--check"],
            root=ROOT,
            shared_runner=fake_runner,
        )
        self.assertEqual(rc, 0)
        self.assertEqual(len(captured), 1)
        args = captured[0]
        self.assertEqual(args[:3], ["update", "--item-id", "3769565170"])
        self.assertIn("--check", args)
        self.assertEqual(
            [a for a in args if a.startswith("schinese=") or a.startswith("english=")],
            [f"schinese={(ROOT / 'docs/workshop_description_sol_pp_zh.txt').resolve()}"],
        )
        self.assertNotIn("--metadata", args)
        self.assertNotIn("--thumbnail", args)
        self.assertNotIn("--content", args)

        captured.clear()
        rc2 = launcher.main(["sync-desc"], root=ROOT, shared_runner=fake_runner)
        self.assertEqual(rc2, 0)
        self.assertEqual(captured[0][:3], ["update", "--item-id", "3698931463"])
        desc_vals = [captured[0][i + 1] for i, v in enumerate(captured[0]) if v == "--desc"]
        self.assertEqual(len(desc_vals), 2)

    def test_sync_tags_shorthand_forwards_metadata_only(self) -> None:
        captured: list[list[str]] = []
        rc = launcher.main(
            ["sync-tags", "--target", "sol-mnt"],
            root=ROOT,
            shared_runner=lambda args: (captured.append(args), 0)[1],
        )
        self.assertEqual(rc, 0)
        ws_dll = (ROOT / ".workshop/bin/steam_api64.dll").resolve()
        expected = [
            "update",
            "--item-id",
            "3769566166",
            *(["--steam-dll", str(ws_dll)] if ws_dll.is_file() else []),
            "--metadata",
            str((ROOT / "src/sol_mnt_compatibility_submod/.metadata/metadata.json").resolve()),
        ]
        self.assertEqual(captured[0], expected)

    def test_all_targets_aggregation_and_exclusions(self) -> None:
        captured: list[list[str]] = []

        def batch_runner(args: list[str]) -> int:
            captured.append(args)
            # Simulate one validation error on sol only
            return 1 if "3698931463" in args else 0

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = launcher.main(
                ["validate", "--all-targets", "--lang", "en"],
                root=ROOT,
                shared_runner=batch_runner,
            )
        self.assertEqual(rc, 1)
        self.assertEqual(len(captured), 5)
        self.assertIn("=== Target: sol (item_id=3698931463) ===", out.getvalue())
        self.assertIn("=== Target: sol-jtg (item_id=3769566303) ===", out.getvalue())

        # Mutual exclusions
        for bad_argv in (
            ["update", "--target", "sol", "--item-id", "123", "--sync-desc"],
            ["update", "--all-targets", "--sync-desc"],
            ["sync-desc", "--metadata", "foo.json"],
            ["pull", "--sync-docs", "--out-dir", "out"],
        ):
            with self.subTest(bad_argv=bad_argv), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(
                    launcher.main(bad_argv, root=ROOT, shared_runner=lambda _a: 0),
                    2,
                )

    def test_pull_sync_docs_and_all_targets_json_with_temp_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            (troot / "workshop-targets.json").write_text(
                json.dumps(
                    {
                        "default": "alpha",
                        "targets": [
                            {
                                "name": "alpha",
                                "directory": "src/alpha",
                                "mod_id": "t.alpha",
                                "descriptions": {
                                    "english": "docs/a_en.txt",
                                    "schinese": "docs/a_zh.txt",
                                },
                            },
                            {
                                "name": "beta",
                                "directory": "src/beta",
                                "mod_id": "t.beta",
                                "descriptions": {"english": "docs/b_en.txt"},
                            },
                        ],
                    }
                ),
                encoding="utf-8",
            )
            ws = troot / ".workshop"
            ws.mkdir()
            (ws / "alpha.json").write_text(json.dumps({"game": 3450310, "mods": [{"id": 111}]}), encoding="utf-8")
            (ws / "beta.json").write_text(json.dumps({"game": 3450310, "mods": [{"id": 222}]}), encoding="utf-8")
            for sub in ("alpha", "beta"):
                meta = troot / "src" / sub / ".metadata"
                meta.mkdir(parents=True)
                (meta / "metadata.json").write_text(
                    json.dumps({"game_id": "eu5", "name": sub, "version": "1", "tags": ["Balance"]}),
                    encoding="utf-8",
                )

            captured_pull: list[list[str]] = []
            rc_pull = launcher.main(
                ["pull", "--target", "alpha", "--sync-docs", "--lang", "zh"],
                root=troot,
                shared_runner=lambda args: (captured_pull.append(args), 0)[1],
            )
            self.assertEqual(rc_pull, 0)
            self.assertEqual(
                captured_pull[0],
                [
                    "pull",
                    "--item-id",
                    "111",
                    "--desc-out",
                    f"schinese={(troot / 'docs/a_zh.txt').resolve()}",
                ],
            )

            def fake_json_runner(args: list[str]) -> int:
                idx = args.index("--item-id")
                print(json.dumps({"item_id": int(args[idx + 1]), "ok": True}))
                return 0

            out_json = io.StringIO()
            with contextlib.redirect_stdout(out_json):
                rc_json = launcher.main(
                    ["status", "--all-targets", "--json"],
                    root=troot,
                    shared_runner=fake_json_runner,
                )
            self.assertEqual(rc_json, 0)
            parsed = json.loads(out_json.getvalue())
            self.assertEqual([r["target"] for r in parsed], ["alpha", "beta"])
            self.assertEqual([r["item_id"] for r in parsed], [111, 222])


if __name__ == "__main__":
    print(f"Running shared suite: {SHARED_TESTS}")
    shared_proc = subprocess.run([sys.executable, "-B", str(SHARED_TESTS)], check=False)
    if shared_proc.returncode != 0:
        raise SystemExit(shared_proc.returncode)
    unittest.main()
