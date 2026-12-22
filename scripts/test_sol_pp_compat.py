#!/usr/bin/env python3
"""Regression tests for the PP 0.10 compatibility boundary."""

from __future__ import annotations

import sys
import re
import unittest
import tempfile
import os
from unittest.mock import patch
from decimal import Decimal
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

import gen_sol_pp_compat as pp


ROOT = Path(__file__).resolve().parents[1]
RENDERER_ROOT = ROOT / ".eu5-base" / "ai_gui_assessment" / "renderer"
if str(RENDERER_ROOT) not in sys.path:
    sys.path.insert(0, str(RENDERER_ROOT))
from eu5_gui_renderer.pdx import parse_file


DATABASE_OPERATIONS = (
    "TRY_INJECT:", "TRY_REPLACE:", "INJECT:", "REPLACE:",
    "REPLACE_OR_CREATE:", "INJECT_OR_CREATE:",
)


class PPPathTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.repo = self.root / "projects" / "sol"
        self.repo.mkdir(parents=True)
        self.env = patch.dict(os.environ, {"SOL_PP_ROOT": ""})
        self.env.start()
        self.addCleanup(self.env.stop)

    def upstream(self, parent):
        path = parent / pp.PP_RELATIVE_ROOT
        (path / ".metadata").mkdir(parents=True)
        (path / ".metadata/metadata.json").write_text('{}', encoding='utf-8')
        return path

    def worktree(self, relative=False):
        tree = self.root / "isolated" / "engel" / "sol"
        tree.mkdir(parents=True)
        gitdir = self.repo / ".git" / "worktrees" / "engel"
        gitdir.mkdir(parents=True)
        (gitdir / "commondir").write_text('../..', encoding='utf-8')
        target = os.path.relpath(gitdir, tree) if relative else str(gitdir)
        (tree / ".git").write_text('gitdir: ' + target, encoding='utf-8')
        return tree

    def test_regular_checkout_and_export(self):
        expected = self.upstream(self.repo.parent)
        self.assertEqual(pp._resolve_pp_root(self.repo), expected)
        (self.repo / '.git').mkdir()
        self.assertEqual(pp._resolve_pp_root(self.repo), expected)

    def test_worktree_absolute_link(self):
        expected = self.upstream(self.repo.parent)
        self.assertEqual(pp._resolve_pp_root(self.worktree()), expected)

    def test_worktree_relative_link(self):
        expected = self.upstream(self.repo.parent)
        self.assertEqual(pp._resolve_pp_root(self.worktree(relative=True)), expected)

    def test_local_upstream_has_priority(self):
        self.upstream(self.repo.parent)
        tree = self.worktree()
        expected = self.upstream(tree.parent)
        self.assertEqual(pp._resolve_pp_root(tree), expected)

    def test_explicit_missing_override_is_not_ignored(self):
        self.upstream(self.repo.parent)
        explicit = self.root / 'custom missing mod'
        with patch.dict(os.environ, {'SOL_PP_ROOT': str(explicit)}):
            self.assertEqual(pp._resolve_pp_root(self.repo), explicit)

    def test_missing_and_malformed_git_links(self):
        (self.repo / '.git').write_text('malformed', encoding='utf-8')
        self.assertEqual(pp._resolve_pp_root(self.repo), self.repo.parent / pp.PP_RELATIVE_ROOT)
        with patch.object(pp, 'PP_METADATA', self.root / 'missing/metadata.json'):
            with self.assertRaisesRegex(ValueError, 'Set SOL_PP_ROOT'):
                pp._validate_pp_version()


class PPCompatibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pp._validate_pp_version()

    @pytest.mark.slow
    def test_silk_is_compat_only_luxury_member(self) -> None:
        outputs = pp._render_outputs()
        effects = outputs[pp.EFFECTS_OUTPUT]
        self.assertIn("potential_trigger = { has_variable = sol_sub_size_silk }", outputs[pp.AUTO_MODIFIERS_OUTPUT])
        self.assertIn("limit = { has_variable = sol_sub_size_silk } value = var:sol_sub_size_silk", outputs[pp.VALUES_OUTPUT])
        self.assertIn("subtract = sol_substitute_silk_scale", effects)
        for effect in ("sol_refresh_country_substitution", "sol_clear_country_substitution"):
            body = pp._find_named_block_in_text(effects, "REPLACE:" + effect, str(pp.EFFECTS_OUTPUT))
            self.assertIn("remove_variable = sol_sub_size_lumber", body)
        for effect in ("sol_refresh_full_country_substitution", "sol_clear_country_substitution"):
            body = pp._find_named_block_in_text(effects, "REPLACE:" + effect, str(pp.EFFECTS_OUTPUT))
            self.assertIn("remove_variable = sol_sub_size_silk", body)
        self.assertNotIn("silk", (ROOT / "data/goods_weights.csv").read_text(encoding="utf-8"))
        for target in ("stable", "sol_standalone"):
            for path in (ROOT / "src" / target).rglob("*.txt"):
                self.assertNotIn("sol_substitute_silk", path.read_text(encoding="utf-8-sig"))

    def test_packaged_engel_weights_override_each_target_coefficient(self):
        from sol_engel_runtime import ACTIVE_POOLS, CLASSES
        text = pp.VALUES_OUTPUT.read_text(encoding='utf-8-sig')
        weights = re.findall(r'^REPLACE:sol_engel_(weight|fallback)_(\w+)_(need|daily|luxury) = (.*)$',
                             text, re.MULTILINE)
        expected = {(mode, estate, tier) for mode in ('weight', 'fallback')
                    for estate in ACTIVE_POOLS for tier in CLASSES}
        self.assertEqual({(mode, estate, tier) for mode, estate, tier, _ in weights}, expected)
        self.assertEqual(len(weights), len(expected))
        for _, _, _, formula in weights:
            self.assertIn('var:sol_engel_snapshot_', formula)
            self.assertNotIn('num_pop_type:', formula)

    def test_luxury_budget_is_preserved_when_silk_is_added(self) -> None:
        base_rows = {good: (price, quantities) for good, price, quantities in pp._load_compatibility_good_rows()}
        compat_rows = {good: (price, quantities) for good, price, quantities in pp._compat_good_rows()}
        for pop_type in pp.POP_TYPES:
            old_budget = sum(
                base_rows[good][0] * base_rows[good][1][pop_type]
                for good in pp.LUXURY_BASELINE_MEMBERS
            )
            new_budget = sum(
                compat_rows[good][0] * compat_rows[good][1][pop_type]
                for good in (*pp.LUXURY_BASELINE_MEMBERS, "silk")
            )
            target_budget = old_budget * pp.PP_BASKET_MULTIPLIERS[pop_type]
            if target_budget > 0:
                self.assertLessEqual(abs(new_budget / target_budget - 1), 0.05)

    def test_pp_baskets_use_save_medians_and_two_significant_digits(self) -> None:
        base = {good: quantities for good, _price, quantities in pp._load_compatibility_good_rows()}
        calibrated = {good: quantities for good, _price, quantities in pp._compat_good_rows()}
        self.assertEqual(pp.PP_BASKET_MULTIPLIERS["nobles"], 2.0)
        self.assertEqual(pp.PP_BASKET_MULTIPLIERS["clergy"], 2.0)
        self.assertAlmostEqual(pp.PP_BASKET_MULTIPLIERS["burghers"], 1.5373831775700935)
        self.assertAlmostEqual(pp.PP_BASKET_MULTIPLIERS["laborers"], 1.706803704957381)
        self.assertAlmostEqual(pp.PP_BASKET_MULTIPLIERS["peasants"], 1.706803704957381)
        self.assertAlmostEqual(pp.PP_BASKET_MULTIPLIERS["soldiers"], 1.706803704957381)
        self.assertEqual(pp.PP_BASKET_MULTIPLIERS["tribesmen"], 1.0)
        for good, quantities in calibrated.items():
            for pop_type, quantity in quantities.items():
                if good != "lumber" and base.get(good, {}).get(pop_type, 0.0) > 0:
                    self.assertGreater(quantity, 0, (good, pop_type))
                if quantity > 0:
                    self.assertLessEqual(
                        pp._significant_digits(Decimal(str(quantity))),
                        2,
                        (good, pop_type, quantity),
                    )

    @pytest.mark.slow
    def test_compatch_emits_target_scoped_basket_deltas(self) -> None:
        outputs = pp._render_outputs()
        output = outputs[pp.LUMBER_OUTPUT]
        self.assertIn("# PP compatch basket calibration: coal.", output)
        self.assertIn("INJECT:coal = {", output)
        self.assertIn("INJECT:cloves = {", output)
        self.assertIn("INJECT:silk = {", output)
        self.assertIn("sol_unit_consumption_nobles_fine_cloth", outputs[pp.VALUES_OUTPUT])

    @pytest.mark.slow
    def test_victuals_and_lumber_final_demand_are_zero(self) -> None:
        fur_output = pp._render_outputs()[pp.LUMBER_OUTPUT]
        self.assertIn("TRY_INJECT:fur = {", fur_output)
        for expected in pp.PP_FUR_EXPECTED_LINES:
            self.assertIn(expected, fur_output)
        victuals = pp._parse_vanilla_goods_file(pp.PP_VICTUALS_FILE)["victuals"]
        correction = pp._parse_injected_demand_add(pp.LUMBER_OUTPUT, "victuals")
        for pop_type in pp.POP_TYPES:
            self.assertAlmostEqual(
                correction[pop_type],
                -(victuals["add"][pop_type] * victuals["mult"][pop_type]),
                places=5,
            )
        vanilla = pp.load_vanilla_goods()["lumber"]
        stable = pp._parse_inject_file(pp.STABLE_POP_GOODS)["lumber"]["inject_add"]
        upstream = pp._parse_injected_demand_add(pp.PP_LUMBER_FILE, "lumber")
        compat = pp._parse_injected_demand_add(pp.LUMBER_OUTPUT, "lumber")
        for pop_type in pp.POP_TYPES:
            self.assertAlmostEqual(
                vanilla["add"][pop_type] * vanilla["mult"][pop_type]
                + stable[pop_type]
                + upstream[pop_type]
                + compat[pop_type],
                0.0,
                places=5,
            )

    @pytest.mark.slow
    def test_victuals_never_enters_sol_accounting(self) -> None:
        outputs = pp._render_outputs()
        accounting = outputs[pp.EFFECTS_OUTPUT]
        values = outputs[pp.VALUES_OUTPUT]
        for text in (accounting, values):
            self.assertNotIn("sol_market_consumes_victuals", text)
            self.assertNotIn("sol_unit_consumption_nobles_victuals", text)
            self.assertNotIn("sol_substitute_victuals", text)

    @pytest.mark.slow
    def test_lumber_never_enters_compat_solver_or_ui(self) -> None:
        outputs = pp._render_outputs()
        detail = pp.TARGET_ROOT / "in_game/gui/SOL_location_detail_goods.gui"
        self.assertIn("margin = { 10 0 }", outputs[detail])
        self.assertNotIn("scrollbox =", outputs[detail])
        self.assertEqual(outputs[detail].count("size = { 122 96 }"), 4)
        for path in (pp.EFFECTS_OUTPUT, pp.LOCATION_GUI_OUTPUT, detail,
                     pp.TARGET_ROOT / "in_game/gui/SOL_lshud.gui", pp.TARGET_ROOT / "in_game/gui/SOL_map_tooltips.gui"):
            text = outputs[path]
            if path == pp.EFFECTS_OUTPUT:
                # The retired good is referenced once to clear old save data.
                cleanup = pp._find_named_block_in_text(text, "REPLACE:sol_clear_country_substitution", str(path))
                removal = "remove_variable = sol_good_effective_lumber"
                self.assertEqual(cleanup.count(removal), 1)
                text = text.replace(cleanup, cleanup.replace(removal, ""), 1)
            self.assertNotIn("sol_substitute_lumber", text)
            self.assertNotIn("sol_good_effective_lumber", text)
        self.assertNotIn("@lumber!", outputs[pp.LOCATION_GUI_OUTPUT])

    @pytest.mark.slow
    def test_location_window_is_based_on_pp_and_injects_sol_button(self) -> None:
        outputs = pp._render_outputs()
        window = outputs[pp.LOCATION_WINDOW_OUTPUT]
        self.assertIn("[Location.GetPopulationCapacity]  ([Location.GetCapacityPercentage|0]%)", window)
        self.assertIn("size = { 600 100% } # PP: wider than the vanilla left panel", window)
        from test_sol_location_window import assert_core_bar
        assert_core_bar(self, window)

    def test_performance_settings_inherit_stable_gui(self):
        from test_sol_substitution import assert_performance_registration
        gui = (pp.STABLE_ROOT / 'in_game/common/scripted_guis/SOL_cmm_scripted_gui.txt').read_text(encoding='utf-8-sig')
        assert_performance_registration(self, pp.CMM_EFFECTS_OUTPUT.read_text(encoding='utf-8-sig'), gui)
        for setting in ('ai_microstate_substitution', 'solver_ai_full_sweep'):
            self.assertIn(setting, pp.VISIBLE_CMM_SETTINGS)
            self.assertNotIn(f'sol__{setting}_on_changed', pp.CMM_SCRIPTED_GUI_OUTPUT.read_text(encoding='utf-8-sig'))

    @pytest.mark.slow
    def test_economic_balance_is_cmf_opt_in_and_default_off(self) -> None:
        outputs = pp._render_outputs()
        cmm = outputs[pp.CMM_EFFECTS_OUTPUT]
        disabled = outputs[pp.CMM_TRIGGERS_OUTPUT]
        auto = outputs[pp.AUTO_MODIFIERS_OUTPUT]
        scripted_gui = outputs[pp.CMM_SCRIPTED_GUI_OUTPUT]
        self.assertIn("setting_id = pp_as_on", cmm)
        self.assertIn("default_value = 0", cmm)
        for setting_id in ("bte", "ae", "cts", "ds", "difficulty", "gdp_dev", "ai_pr"):
            self.assertIn(f"setting_id = {setting_id}", cmm)
            self.assertIn(f"flag:sol__{setting_id}", cmm)
        self.assertNotIn("setting_id = as_on", cmm)
        self.assertNotIn("flag:sol__as_on", cmm)
        self.assertIn("has_global_variable_map = cmm", disabled)
        self.assertIn("has_global_variable = sol_as_enabled", disabled)
        for trigger in ("sol_as_is_on", "sol_ae_is_on", "sol_difficulty_is_on", "sol_gdp_dev_is_on"):
            self.assertIn(f"REPLACE:{trigger} = {{", disabled)
        self.assertNotIn("potential_trigger = { always = no }", auto)
        self.assertIn("sol_substitute_silk", auto)
        for setting_id in (
            "sol_map", "ai_reduced_freq", "bte", "ae", "cts", "ds",
            "difficulty", "gdp_dev", "ai_pr", "iwe", "hwe", "rwe",
        ):
            self.assertNotIn(f"sol__{setting_id}_on_changed =", scripted_gui)

    @pytest.mark.slow
    def test_pp_silk_hover_and_unique_localization(self) -> None:
        outputs = pp._render_outputs()
        for path in (pp.LOCATION_GUI_OUTPUT,
                     pp.TARGET_ROOT / "in_game/gui/SOL_lshud.gui", pp.TARGET_ROOT / "in_game/gui/SOL_map_tooltips.gui"):
            text = outputs[path]
            self.assertEqual(text.count("size = { 122 96 }"), 4)
            self.assertNotIn("scrollbox =", text)
            self.assertNotRegex(text, r'tooltip = "(@|SOL_SUBGROUP_)')
            self.assertNotIn("sol_l2_header_lumber", text)
            self.assertEqual(text.count("using = sol_l2_header_silk "), 1)
            self.assertIn("_luxury_goods_silk =", text)
        cards = outputs[pp.TARGET_ROOT / "in_game/gui/SOL_substitution_tooltips.gui"]
        self.assertIn("sol_l2_local_row_silk = {}", cards)
        self.assertIn('size = { 18 18 }', cards)
        self.assertIn('minimumsize = { 380 -1 }', cards)
        self.assertIn('maximumsize = { -1 207 }', outputs[pp.TARGET_ROOT / "in_game/gui/SOL_engel_tooltips.gui"])
        self.assertNotIn("_lumber", cards)
        for language in ("english", "simp_chinese"):
            text = outputs[pp.ENGLISH_SUB_LOC_OUTPUT if language == "english" else pp.CHINESE_SUB_LOC_OUTPUT]
            self.assertNotRegex(text, "SOL_PP_(GOOD_SUB|SUB_PRICE)_")
            pp_keys = set(re.findall(r"(?m)^\s+([A-Za-z0-9_.-]+):", text))
            upstream_keys = set()
            upstream_roots = (
                ROOT / "src/stable/main_menu/localization" / language,
                pp.PP_ROOT / "main_menu/localization" / language,
            )
            for loc_root in upstream_roots:
                if not loc_root.exists():
                    continue
                for loc_file in loc_root.glob("*.yml"):
                    upstream_keys.update(re.findall(
                        r"(?m)^\s+([A-Za-z0-9_.-]+):",
                        loc_file.read_text(encoding="utf-8-sig"),
                    ))
            self.assertFalse(pp_keys & upstream_keys, sorted(pp_keys & upstream_keys))

    @pytest.mark.slow
    def test_loaded_sol_pp_stack_has_no_plain_key_collisions(self) -> None:
        roots = {
            "SOL": ROOT / "src/stable",
            "PP": pp.PP_ROOT,
            "COMPATCH": ROOT / "src/sol_pp_compatibility_submod",
        }
        objects = {}
        for owner, root in roots.items():
            for path in root.rglob("*.txt"):
                relative = path.relative_to(root)
                database = (relative.parts[0], *relative.parts[1:-1])
                for node in parse_file(path):
                    if not node.is_block():
                        continue
                    operation = "="
                    key = node.key
                    for prefix in DATABASE_OPERATIONS:
                        if key.startswith(prefix):
                            operation = prefix[:-1]
                            key = key[len(prefix):]
                            break
                    objects.setdefault((database, key), []).append((owner, operation, path))

        collisions = []
        for (database, key), entries in objects.items():
            compatch = [entry for entry in entries if entry[0] == "COMPATCH" and entry[1] == "="]
            upstream = [entry for entry in entries if entry[0] in {"SOL", "PP"}]
            if database[-1] == "on_action":
                continue
            if compatch and upstream:
                collisions.append((database, key, compatch, upstream))
            if len(compatch) > 1:
                collisions.append((database, key, compatch, []))
        self.assertEqual([], collisions)


if __name__ == "__main__":
    unittest.main()
