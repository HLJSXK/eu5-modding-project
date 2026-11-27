#!/usr/bin/env python3
"""Offline tests for the workspace fetch_workshop_item.py launcher."""

from __future__ import annotations

import contextlib
import io
import json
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
SHARED_TESTS = ROOT / ".eu5-base" / "scripts" / "test_fetch_workshop_item.py"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import fetch_workshop_item as launcher  # noqa: E402


class FetchWorkshopLauncherTests(unittest.TestCase):
    def test_default_sol_target_resolves_to_3698931463(self) -> None:
        forwarded, is_help = launcher.prepare_arguments(["--lang", "zh"], root=ROOT)
        self.assertFalse(is_help)
        self.assertEqual(forwarded, ["--item-id", "3698931463", "--lang", "zh"])

    def test_all_manifest_targets_and_equals_syntax(self) -> None:
        manifest = json.loads((ROOT / "workshop-targets.json").read_text(encoding="utf-8"))
        targets = [entry["name"] for entry in manifest["targets"]]
        self.assertEqual(manifest.get("default"), "sol")
        self.assertEqual(
            targets,
            ["sol", "sol-standalone", "sol-pp", "sol-mnt", "sol-jtg"],
        )

        for name in targets:
            cfg = json.loads((ROOT / ".workshop" / f"{name}.json").read_text(encoding="utf-8"))
            expected_id = str(cfg["mods"][0]["id"])
            for argv in (["--target", name, "--json"], [f"--target={name}", "--json"]):
                with self.subTest(argv=argv):
                    captured: list[list[str]] = []

                    def fake_shared(_shared: Path, args: list[str]) -> int:
                        captured.append(args)
                        return 0

                    with mock.patch.object(launcher, "_invoke_shared", side_effect=fake_shared):
                        rc = launcher.main(argv, root=ROOT)
                    self.assertEqual(rc, 0)
                    self.assertEqual(captured, [["--item-id", expected_id, "--json"]])

    def test_explicit_item_id_passthrough(self) -> None:
        for argv in (
            ["--item-id", "123456789", "--lang", "en"],
            ["--item-id=123456789", "--lang", "en"],
        ):
            with self.subTest(argv=argv):
                captured: list[list[str]] = []

                def fake_shared(_shared: Path, args: list[str]) -> int:
                    captured.append(args)
                    return 0

                with mock.patch.object(launcher, "_invoke_shared", side_effect=fake_shared):
                    rc = launcher.main(argv, root=ROOT)
                self.assertEqual(rc, 0)
                self.assertEqual(captured, [["--item-id", "123456789", "--lang", "en"]])

    def test_rejects_both_target_and_item_id(self) -> None:
        for argv in (
            ["--target", "sol", "--item-id", "123"],
            ["--target=sol-pp", "--item-id=123"],
        ):
            with self.subTest(argv=argv):
                stderr = io.StringIO()
                with (
                    mock.patch.object(launcher, "_invoke_shared") as invoke_mock,
                    contextlib.redirect_stderr(stderr),
                ):
                    rc = launcher.main(argv, root=ROOT)
                self.assertEqual(rc, 2)
                invoke_mock.assert_not_called()
                self.assertIn("not both", stderr.getvalue())

    def test_rejects_unknown_target(self) -> None:
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            rc = launcher.main(["--target", "nonexistent-target"], root=ROOT)
        self.assertEqual(rc, 2)
        self.assertIn("Unknown workshop target", stderr.getvalue())

    def test_end_to_end_runpy_dispatch_with_temp_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            (tmp_root / "workshop-targets.json").write_text(
                json.dumps({"default": "demo", "targets": [{"name": "demo"}]}),
                encoding="utf-8",
            )
            workshop_dir = tmp_root / ".workshop"
            workshop_dir.mkdir()
            (workshop_dir / "demo.json").write_text(
                json.dumps({"game": 3450310, "mods": [{"id": 987654321}]}),
                encoding="utf-8",
            )
            recorded_file = tmp_root / "recorded.json"
            shared_stub = tmp_root / ".eu5-base" / "scripts" / "fetch_workshop_item.py"
            shared_stub.parent.mkdir(parents=True)
            shared_stub.write_text(
                "import json\n"
                "from pathlib import Path\n"
                f"OUT = Path({str(recorded_file)!r})\n"
                "def main(argv=None):\n"
                "    OUT.write_text(json.dumps(argv), encoding='utf-8')\n"
                "    return 0\n",
                encoding="utf-8",
            )

            rc = launcher.main(["--lang", "zh"], root=tmp_root, shared_script=shared_stub)
            self.assertEqual(rc, 0)
            self.assertEqual(
                json.loads(recorded_file.read_text(encoding="utf-8")),
                ["--item-id", "987654321", "--lang", "zh"],
            )


if __name__ == "__main__":
    import subprocess

    print(f"Running shared suite: {SHARED_TESTS}")
    shared_proc = subprocess.run([sys.executable, "-B", str(SHARED_TESTS)], check=False)
    if shared_proc.returncode != 0:
        raise SystemExit(shared_proc.returncode)
    unittest.main()
