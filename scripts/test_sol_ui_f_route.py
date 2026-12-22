#!/usr/bin/env python3
"""Regression checks for sheet C balances and the preserved F goods tiers.

This source/AST check prevents retired dials and population charts returning,
protects the three balance values and signed scale, and preserves all goods
memberships without requiring a running game. The legacy filename is kept for
existing tooling; the current spec is sheet C balances with F goods tiers.
"""
from __future__ import annotations

import csv
import os
import re
import sys
import unittest
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

try:
    import yaml
except ImportError as exc:  # pragma: no cover - environment diagnostic
    raise SystemExit("PyYAML is required to run test_sol_ui_f_route.py") from exc

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ai_gui_assessment" / "renderer"))
from pdx import Node, parse  # noqa: E402
sys.path.insert(0, str(ROOT / "scripts"))
from sol_goods_order import GROUP_ORDER  # noqa: E402


def load_spec() -> dict:
    with (ROOT / "data" / "sol_ui_f_spec.yaml").open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def walk(nodes: list[Node]):
    for node in nodes:
        yield node
        if node.is_block():
            yield from walk(node.value)


def node_name(node: Node) -> str:
    """Return a source node's type name, including barslice variants."""
    return node.key.split(":", 1)[-1]


def node_size(text: str, size: list[int]) -> bool:
    width, height = size
    return re.search(rf"size\s*=\s*\{{\s*{width}\s+{height}\s*\}}", text) is not None


def goods_memberships(path: Path) -> list[tuple[str, str]]:
    """Read grouped goods from the parsed GUI, preserving source order."""
    memberships: list[tuple[str, str]] = []

    def visit(nodes: list[Node], group: str | None = None) -> None:
        current = group
        for node in nodes:
            name = node_name(node)
            if name == "sol_group_label" and isinstance(node.value, list):
                text_nodes = [child for child in node.value if node_name(child) == "text"]
                if text_nodes and isinstance(text_nodes[0].value, str):
                    label = text_nodes[0].value
                    current = label.removeprefix("SOL_SUBGROUP_").lower()
            elif name == "using" and isinstance(node.value, str) and node.value.startswith("sol_l2_header_"):
                if current:
                    memberships.append((current, node.value.removeprefix("sol_l2_header_")))
            if node.is_block():
                visit(node.value, current)

    visit(parse(path.read_text(encoding="utf-8-sig"), str(path)))
    return memberships


def expected_memberships(path: Path) -> list[tuple[str, str]]:
    # The CSV is the membership source, while sol_goods_order.py owns the UI
    # group order.  This preserves every overlapping membership without making
    # the test depend on incidental CSV group interleaving.
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = [(row["group"].strip(), row["good"].strip()) for row in csv.DictReader(handle)]
    members = {group: [good for g, good in rows if g == group] for group in GROUP_ORDER}
    return [(group, good) for group in GROUP_ORDER for good in members[group]]


class SOLFRoute(unittest.TestCase):
    def test_obsession_panels_inherit_vanilla_slots(self):
        panels = Path("in_game/gui/panels/situation")
        base = ROOT / ".eu5-base/reference_game_files/game" / panels / "common.gui"
        slots = {node_name(node) for node in walk(parse(base.read_text(encoding="utf-8-sig"), str(base)))
                 if node.key.startswith("block:")}
        for target in ("stable", "sol_standalone"):
            folder = ROOT / "src" / target / panels
            self.assertFalse((folder / "common.gui").exists())
            for good in ("coffee", "tea", "tobacco"):
                path = folder / f"sol_obs_{good}.gui"
                panel, = parse(path.read_text(encoding="utf-8-sig"), str(path))
                overrides = {node_name(n) for n in panel.value if n.key.startswith("blockoverride:")}
                self.assertEqual(len(overrides), 6, path)
                self.assertLessEqual(overrides, slots, path)

    def test_gui_consumption_is_raw_only(self):
        forbidden = ("SOL_F_APPLIED_COEF", "local_sol_pop_demand_modifier_size",
                     "local_sol_pop_demand_scale", "gls_country_final_demand_scale",
                     "sol_location_final_demand_scale", "sol_country_class_coefficient")
        for target in ('stable', 'sol_standalone', 'sol_pp_compatibility_submod', 'sol_jtg_compatibility_submod'):
            for path in (ROOT / 'src' / target / 'in_game/gui').rglob('*.gui'):
                source = path.read_text(encoding='utf-8-sig')
                for binding in forbidden:
                    self.assertNotIn(binding, source, str(path))
        from gen_sol_ls_gui import render_tooltip, _goods_names, f_coef, LOC
        for source, scope in ((render_tooltip(_goods_names()), LOC),
                              ((ROOT / 'src/stable/in_game/gui/SOL_lshud.gui').read_text(encoding='utf-8-sig'),
                               'Player.MakeScope')):
            balance = f_coef(scope, 'sol_pp_total_funds_display', 'sol_pp_total_basket_display')
            self.assertIn(f'[{balance}|+=1%]', source)

    @classmethod
    def setUpClass(cls):
        cls.spec = load_spec()
        cls.surface_spec = cls.spec["surfaces"]

    def _surface_paths(self, kind: str) -> list[Path]:
        config = self.surface_spec[kind]
        return [ROOT / config["gui"], ROOT / config["standalone_gui"]]

    def test_design_reference_exists(self):
        self.assertTrue((ROOT / self.spec["evidence"]["balance_reference"]).exists())
        self.assertEqual(self.spec["consumption_display"], "raw_location_alpha_only")

    def test_l2_scale(self):
        spec = self.spec["l2"]
        gui = ROOT / "src/stable/in_game/gui"
        headers = (gui / "SOL_l2_headers.gui").read_text("utf-8-sig")
        self.assertIn(f"size = {{ -1 {spec['subtitle_height']} }}", headers)
        self.assertIn(f"fontsize = {spec['subtitle']}", headers)
        for family in ("substitution", "engel", "formula"):
            card = spec[family]
            source = (gui / f"SOL_{family}_tooltips.gui").read_text("utf-8-sig")
            self.assertIn(f"minimumsize = {{ {card['width']} -1 }}", source)
            self.assertIn(f"maximumsize = {{ -1 {card['row']} }}", source)
            self.assertIn(f"icon = {{ size = {{ {spec['title_icon']} {spec['title_icon']} }}", source)
            if family != "formula":
                self.assertIn(f"icon = {{ size = {{ {spec['icon']} {spec['icon']} }}", source)
            if family == "engel":
                self.assertIn(f"piechart = {{ size = {{ {card['pie']} {card['pie']} }}", source)
                self.assertIn(f"maximumsize = {{ -1 {card['row'] * card['visible_goods']} }}", source)
                self.assertIn(f"progressbar = {{ size = {{ {card['bar']} 8 }} position = {{ 0 7 }}", source)
            # Check role-specific sizes without counting the native title as body text.
            for line in source.splitlines():
                if 'blockoverride "title_text"' in line or "fontsize =" not in line:
                    continue
                for run in re.split(r'(?=text_single = \{)', line):
                    size = re.search(r'fontsize = (\d+)', run)
                    if not size:
                        continue
                    expected = spec["body"]
                    if "SOL_L2_CURRENT" in run:
                        expected = card["badge"]
                    elif "sol_substitute_" in run and "|2]×" in run:
                        expected = card["multiplier"]
                    elif "[Goods.GetIcon]" in run:
                        expected = 10
                    elif "size = { 68 68 }" in run:
                        expected = 18
                    elif any(key in run for key in ("#weak", "SOL_CALC_MATH", "SOL_ENGEL_SHARE",
                                                    "SOL_ENGEL_REFERENCE", "SOL_L2_WEIGHT\"", "SOL_L2_DEMAND",
                                                    "SOL_L2_WAIT", "SOL_L2_PENDING")):
                        expected = spec["note"]
                    elif '#color_gray' in run and 'raw_text = "—"' in run:
                        self.assertIn(int(size[1]), (spec["note"], spec["body"]))
                        continue
                    self.assertEqual(int(size[1]), expected, run)

    @pytest.mark.slow
    def test_balance_surface_structure_and_order(self):
        markers = self.surface_spec["markers"]
        banned = set(self.surface_spec["banned_nodes"])
        kind = "location"
        config = self.surface_spec[kind]
        for path in self._surface_paths(kind):
            with self.subTest(surface=kind, path=path):
                text = path.read_text(encoding="utf-8-sig")
                nodes = list(walk(parse(text, str(path))))
                names = [node_name(node) for node in nodes]
                self.assertFalse(banned.intersection(names), sorted(banned.intersection(names)))
                self.assertNotIn("dial.dds", text)
                self.assertNotIn("bar_steel.dds", text)
                positions = [text.find(markers["overall_balance"]),
                             text.find(markers["estate_balances"]),
                             text.find(config["goods_marker"])]
                self.assertTrue(all(position >= 0 for position in positions))
                self.assertEqual(positions, sorted(positions))
                for key in ("overall_row", "estate_row", "overall_bar", "estate_bar"):
                    self.assertTrue(node_size(text, config[key]), f"missing {key}")
                for name in ("sol_balance_value", "sol_balance_funds_baseline", "sol_balance_zero_tick",
                             "sol_balance_negative", "sol_balance_positive"):
                    count = sum(1 for node in nodes if node_name(node) == "name" and node.value == name)
                    self.assertEqual(count, self.surface_spec["balance_rows"], name)
                for label in self.surface_spec["scale_labels"]:
                    self.assertEqual(text.count(f'raw_text = "{label}"'), self.surface_spec["scale_repetitions"][kind])
                self.assertEqual(text.count('name = "sol_balance_scale"'), self.surface_spec["scale_repetitions"][kind])
                width, height = self.spec["goods"]["card_size"][kind]
                columns = self.spec["goods"]["columns"]
                self.assertEqual(columns, 4)
                self.assertEqual(columns * width + (columns - 1) * 4, config["content_width"])
                self.assertNotIn("scrollbox =", text)
                cards = re.findall(r'sol_group_row = \{\s+size = \{ (\d+) (\d+) \}', text)
                self.assertEqual(cards, [(str(width), str(height))] * len(GROUP_ORDER))
                self.assertNotIn("SOL_C_FUNDS_BASELINE_TOOLTIP", text)
                self.assertEqual(text.count("using = sol_budget_header_"), 6)
                for retired in ('name = "sol_balance_funds"', 'name = "sol_balance_baseline"',
                                'raw_text = "+50%"', 'raw_text = "+150%"'):
                    self.assertNotIn(retired, text)
                for estate in ("NOBLES","CLERGY","BURGHERS","COMMONERS","TRIBESMEN"):
                    self.assertEqual(text.count(f'text = "SOL_ESTATE_{estate}"'), 1)

    @pytest.mark.slow
    def test_goods_membership_and_group_order(self):
        expected = expected_memberships(ROOT / self.spec["goods"]["source"])
        self.assertEqual(len(expected), self.spec["goods"]["membership_rows"])
        self.assertEqual(len({good for _, good in expected}), self.spec["goods"]["unique_goods"])
        expected_groups = list(GROUP_ORDER)
        kind = "location"
        for path in self._surface_paths(kind):
            with self.subTest(surface=kind, path=path):
                actual = goods_memberships(path)
                self.assertEqual(len(actual), len(expected), "goods membership count changed")
                self.assertEqual(actual, expected, "goods membership/group order changed")
                labels = [group for group, _ in actual]
                self.assertEqual(list(dict.fromkeys(labels)), expected_groups)

    def test_generic_goods_tooltip_has_no_market_or_country_scope(self):
        forbidden = self.spec["generic_goods_tooltip"]["forbidden_scope_expressions"]
        for configured in self.spec["generic_goods_tooltip"]["files"]:
            path = ROOT / configured
            with self.subTest(path=path):
                text = path.read_text(encoding="utf-8-sig")
                for expression in forbidden:
                    self.assertNotIn(expression, text)


if __name__ == "__main__":
    unittest.main()
