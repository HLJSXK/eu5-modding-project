"""Render the shipped SOL left-panel row and its tooltip in both languages and targets.

Uses installed game assets and invented data; does not simulate engine hover.
Set SOL_LSHUD_PREVIEW_OUT to retain the badge and tooltip review images.
"""
import importlib.util
import os
import re
import sys
import unittest
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "ai_gui_assessment/renderer")]

from PIL import Image
import data as binding
import gui
import textures
from data import Evaluator, Formats, Loc, TextIcons
from engine import Engine
from gui import Expander, GuiDB, collect_files
from gen_sol_lshud import LOC, LOC_ENGLISH, PANEL_W, ROW_H, ROW_Y, outputs

# Reuse the adopted prototype's invented country/estate fixtures, never its GUI.
spec = importlib.util.spec_from_file_location(
    "lshud_fixtures", ROOT / "ai_gui_assessment/prototypes/living_standard_hud/build.py"
)
fixtures = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixtures)
row_spec = importlib.util.spec_from_file_location(
    "lshud_leftrow_design", ROOT / "ai_gui_assessment/prototypes/living_standard_leftrow/build.py"
)
row_design = importlib.util.module_from_spec(row_spec)
row_spec.loader.exec_module(row_design)
four_spec = importlib.util.spec_from_file_location(
    "lshud_four_section_design", ROOT / "ai_gui_assessment/prototypes/living_standard_4sections/build.py"
)
four_design = importlib.util.module_from_spec(four_spec)
four_spec.loader.exec_module(four_design)
from eu5_gui_renderer import hud


def visible_walk(engine, element):
    pushed = engine.push(element)
    try:
        if engine.visible(element):
            yield element
            for child in element.children:
                yield from visible_walk(engine, child)
    finally:
        engine.pop(pushed)


def rank_stress_mocks():
    """Screenshot values with Country objects for each independently bound ladder row."""
    estates = {
        'nobles': (75.2, 452, 923, '丽江', 1401.7),
        'clergy': (6.8, 603, 971, '镇雄', 1171.0),
        'burghers': (6.8, 345, 652, '莱格尼察', 139.3),
        'commoners': (.1, 320, 971, '东川', 20.6),
    }
    player = "Player.MakeScope.GetVariable"
    values = {
        "GetGlobalVariable('sol_ls_top_1').GetCountry": fixtures.country("TOP", "文多", 1, 21.5, 0, 1),
        "GetGlobalVariable('sol_ls_top_sol').GetValue": 21.5,
        "Player": fixtures.country("ME", "卡斯蒂利亚", 405, .5, 0, 1),
        f"{player}('sol_ls_rank').GetValue": 405,
        f"{player}('sol_ls_sol').GetValue": .5,
        f"{player}('sol_ls_above_1').GetCountry": fixtures.country("UP", "帕绍", 404, .5, 0, 1),
        f"{player}('sol_ls_below_1').GetCountry": fixtures.country("DN", "彬牙", 406, .5, 0, 1),
    }
    for estate, (sol, rank, count, name, best) in estates.items():
        for key, value in (("sol", sol), ("rank", rank), ("percentile", (count-rank)/(count-1))):
            values[f"{player}('sol_ls_{key}_{estate}').GetValue"] = value
        values[f"GetGlobalVariable('sol_ls_rank_count_{estate}').GetValue"] = count
        values[f"GetGlobalVariable('sol_ls_top_sol_{estate}').GetValue"] = best
        leader = f"GetGlobalVariable('sol_ls_top_1_{estate}').GetCountry"
        values[leader] = fixtures.country(estate, name, 1, best, 0, 1)
        values[leader + ".GetName"] = name
    return [(re.escape(key), value) for key, value in values.items()]


def goods_hover(engine, cell):
    tip = engine.ex.build_lazy(cell.tooltipwidget)
    width, height = engine.measure(tip, None)["hint"]
    engine.place(tip, 0, 0, width, height)
    return " ".join(engine.text_of(e) or "" for e in visible_walk(engine, tip) if e.kind == "textbox")


class LivingStandardHUD(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original_language = binding.LANG
        cls.original_search = list(textures.SEARCH)
        cls.databases = {
            target: GuiDB(collect_files(mod_root=ROOT / "src" / target))
            for target in ("stable", "sol_standalone")
        }
        cls.out = Path(os.environ["SOL_LSHUD_PREVIEW_OUT"]) if os.environ.get("SOL_LSHUD_PREVIEW_OUT") else None
        if cls.out:
            cls.out.mkdir(parents=True, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        binding.LANG = cls.original_language
        textures.SEARCH[:] = cls.original_search
        textures.TEXTURES.load.cache_clear()

    def context(self, target, language, state, enabled=1, left_shown=False, left_attached=False, extra_mocks=()):
        binding.LANG = language
        target_root = ROOT / "src" / target
        textures.SEARCH[:] = [target_root / stage for stage in ("loading_screen", "main_menu", "in_game")]
        textures.SEARCH += [p for p in self.original_search if ROOT / "src" not in p.parents]
        textures.TEXTURES.load.cache_clear()
        textures.TEXTURES.missing.clear()
        loc = Loc()
        for path in (target_root / "main_menu/localization" / language).glob("*.yml"):
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                match = Loc.LINE_RE.match(line)
                if match:
                    loc.d[match[1]] = match[2].replace('\\"', '"').replace('\\n', '\n')
        rank_pending = state in ("_rank_pending", "_rank_yoy_pending")
        overrides, rank, ready = fixtures.STATES.get(state, fixtures.STATES[""])
        yoy_ready = ready and state not in ("_yoy_pending", "_rank_yoy_pending")

        def annual_value(match):
            if not yoy_ready:
                raise AssertionError("Unavailable annual comparison was read: " + match[0])
            return dict(fixtures.PLAYER_VARS, **overrides)[match[1]]

        four_state = {"_rank2": "", "_yoy_pending": "", "_rank_yoy_pending": "_rank_pending"}.get(state, state)
        # Per-test visibility switches must precede the design's default values.
        mocks = list(extra_mocks) + [
            (r"Player\.MakeScope\.ScriptValue\('sol_ls_hud_enabled'\)", enabled),
            (r"LeftView\.IsShown", left_shown),
            (r"LeftView\.IsSideAttached", left_attached),
        ] + four_design.mocks(four_state) + [
            (r"ExtraTooltipInfo.GetUIAction", {"__type__": "UIAction"}),
            (r"Player\.MakeScope\.GetVariable\('sol_ls_(rank|tier)'\)\.IsSet", ready and not rank_pending),
            (r"Player\.MakeScope\.GetVariable\('sol_ls_sol_yoy'\)\.IsSet", yoy_ready),
            (r"Player\.MakeScope\.GetVariable\('(sol_ls_sol_(?:prev|yoy)\w*)'\)\.GetValue", annual_value),
            (r"GetGlobalVariable\('sol_ls_rank_count'\)\.IsSet", not rank_pending),
        ] + fixtures.state_mocks(overrides, rank, ready) + hud.mocks()
        log = []
        ex = Expander(self.databases[target], log)
        formats = Formats()
        tf_path = target_root / "main_menu/gui/SOL_textformatting.gui"
        if tf_path.is_file():
            tf_text = tf_path.read_text(encoding="utf-8-sig")
            for match in re.finditer(r'name\s*=\s*"?([A-Za-z0-9_]+)"?\s*format\s*=\s*"([^"]*)"', tf_text):
                formats.raw[match.group(1)] = match.group(2)
        eng = Engine(ex, Evaluator(mocks, loc, log), loc, formats, TextIcons(), 1)
        path = target_root / "in_game/gui/SOL_lshud.gui"
        node = next(n for n in ex.db.roots[str(path)] if n.is_block() and n.key == "widget")
        root = ex.build(node.key, node.value, {}, str(path), node.line)
        eng.place(root, 0, 0, 1920, 1080)
        row = next(e for e in hud.walk(root) if e.props.get("name") == "sol_lshud4_row")
        owner = row
        tip = ex.build_lazy(next(e for e in hud.walk(owner) if e.props.get("name") == "sol_lshud4_section_1").tooltipwidget)
        width, height = eng.measure(tip, None)["hint"]
        eng.place(tip, 12, 12, width, height)
        return eng, ex, root, row, tip, (width, height), log

    @pytest.mark.slow
    def test_formula_hover_scope_and_missing_samples(self):
        import scenarios
        for language in ("simp_chinese", "english"):
            eng, ex, _, row, national, *_ = self.context("stable", language, "")
            totals = [c for c in hud.walk(national) if c.tooltipwidget and c.tooltipwidget[0] == "sol_calc_nation"]
            self.assertEqual(len(totals), 2)
            hud_rank = ex.build_lazy(next(c for c in hud.walk(row) if c.get("name") == "sol_lshud4_section_4").tooltipwidget)
            node = next(n for n in ex.db.templates["SOL_MAP_tooltip_4"] if n.is_block())
            map_rank = ex.build(node.key, node.value, {})

            def hover(element, mocks):
                local = Engine(ex, Evaluator(mocks + [
                    (r"Localize\('([^']+)'\)", lambda m: eng.loc.get(m[1])),
                    (r"PdxGuiWidget.GetIndexInParent", 0),
                    (r"ExtraTooltipInfo.GetUIAction", {"__type__": "UIAction"}),
                    (r"UIAction.HasAnyClickModifierAvailable", False),
                ] + scenarios.COMMON, eng.loc, []), eng.loc, Formats(), TextIcons(), 1)
                card = ex.build_lazy(element.tooltipwidget)
                w, h = local.measure(card, None)["hint"]
                local.place(card, 0, 0, w, h)
                self.assertEqual(w, 420)
                result = [local.text_of(e) for e in hud.walk(card) if e.kind == "textbox" and e.w and e.h]
                self.assertFalse(local.ev.log)
                return " ".join(filter(None, result))

            for name, tip, country, rank in (("hud", hud_rank, "Player", 2), ("map", map_rank, "Scope.GetCountry", 4)):
                cells = [c for c in hud.walk(tip) if c.tooltipwidget and c.tooltipwidget[0] == f"sol_calc_{name}_rank_nobles"]
                self.assertEqual(len(cells), 2)
                for n, element in zip((5, 1), cells):
                    r = rank if n > 1 else 1
                    text = hover(element, [
                        (country + r".GetNameWithNoTooltip", "Austria" if name == "hud" else "France"),
                        (country + r".MakeScope.GetVariable\('sol_ls_(?:rank|percentile)_nobles'\).IsSet", True),
                        (country + r".MakeScope.GetVariable\('sol_ls_rank_nobles'\).GetValue", r),
                        (country + r".MakeScope.GetVariable\('sol_ls_percentile_nobles'\).GetValue", (n-r)/4),
                        (r"GetGlobalVariable\('sol_ls_rank_count_nobles'\).GetValue", n),
                        (r"GetGlobalVariable\('sol_ls_rank_count_nobles'\).IsSet", True),
                    ])
                    self.assertIn(f"{r} / {n}", text)
                    self.assertIn(eng.loc.get("SOL_CALC_SINGLE") if n == 1 else f"{(n-r)*25:.2f}%", text)

            for available, element in enumerate(totals):
                text = hover(element, [
                    (r"Player.GetNameWithNoTooltip", "Austria"),
                    (r"Player.MakeScope.GetVariable\('sol_ls_sol_(prev|yoy)'\).IsSet", bool(available)),
                    (r"Player.MakeScope.GetVariable\('sol_ls_sol_\w+'\).IsSet", False),
                    (r"Player.MakeScope.GetVariable\('sol_ls_sol_total_\w+'\).GetValue", 0),
                    (r"Player.MakeScope.GetVariable\('sol_ls_sol'\).GetValue", 11),
                    (r"Player.MakeScope.GetVariable\('sol_ls_sol_prev'\).GetValue", 10),
                    (r"Player.MakeScope.GetVariable\('sol_ls_sol_yoy'\).GetValue", .1),
                    (r"Player.MakeScope.ScriptValue\('sol_calc_points_all'\)", 11),
                ])
                self.assertIn(eng.loc.get("SOL_CALC_FIRST") if not available else "+10.00%", text)
                self.assertEqual(eng.loc.get("SOL_CALC_LAST") in text, bool(available))

    def test_generated_outputs_and_localization_encoding(self):
        for path, expected in outputs().items():
            self.assertEqual(path.read_bytes(), expected, str(path))
            if path.suffix == ".yml":
                self.assertTrue(expected.startswith(b"\xef\xbb\xbf"), str(path))
            if path.suffix == ".gui":
                self.assertFalse(expected.startswith(b"\xef\xbb\xbf"), str(path))
        self.assertEqual(LOC.keys(), LOC_ENGLISH.keys())

    def test_disabled_sol_hides_the_row(self):
        eng, _ex, root, *_ = self.context("stable", "simp_chinese", "", enabled=0)
        self.assertFalse(any(visible_walk(eng, root)))

    @pytest.mark.slow
    def test_discounted_goods_icons_follow_country_weights(self):
        from gen_market_unit_consumption import _load_good_rows
        from test_sol_substitution import Runtime, Scope

        goods = four_design.GOODS
        runtime = Runtime(_load_good_rows())
        boundaries = dict(zip(goods[:6], (1.00001, 1.25, 1.25001, 1.5, 1.50001, 2)))
        mixed = {good: (1.2 if i % 3 else .8) for i, good in enumerate(goods)}
        late = {good: 1.5 for good in goods[-8:]}
        cases = (
            ("none", 2, {goods[0]: .75, goods[1]: 1}, []),
            ("few", 2, {goods[2]: 1.00001, goods[-1]: 1.25}, [goods[2], goods[-1]]),
            ("boundaries", 2, boundaries, goods[:6]),
            ("many", 2, mixed, [good for good in goods if mixed[good] > 1][:6]),
            ("late", 2, late, goods[-8:-2]),
            ("disabled", 0, boundaries, []),
            ("pending", 1, boundaries, []),
        )
        for target in self.databases:
            for language in ("simp_chinese", "english"):
                labels = {}
                path = ROOT / "src" / target / "main_menu/localization" / language / f"SOL_substitution_modifiers_l_{language}.yml"
                for line in path.read_text(encoding="utf-8-sig").splitlines():
                    match = Loc.LINE_RE.match(line)
                    if match:
                        labels[match[1]] = match[2]
                self.assertEqual(sum(labels[f"SOL_LSHUD_GOOD_SLOT_{n}"].count(".GetFlagName")
                                     for n in range(1, 7)), 6)
                for label, status, weights, expected in cases:
                    with self.subTest(target=target, language=language, state=label):
                        country = Scope("country", variables={f"sol_sub_multiplier_{g}": v for g, v in weights.items()})
                        if status == 2:
                            country.variables["sol_substitute_initialized"] = 1
                        runtime.enabled = status > 0
                        runtime.run("sol_refresh_substitution_hud_goods", country)

                        def unexpected_multiplier_read(match):
                            raise AssertionError("HUD tick evaluated a goods multiplier: " + match[0])

                        mocks = [
                            (r"Player\.MakeScope\.GetVariable\('(sol_sub_hud_good_\d)'\)\.IsSet",
                             lambda m: m[1] in country.variables),
                            (r"Player\.MakeScope\.GetVariable\('(sol_sub_hud_good_\d)'\)\.GetFlagName",
                             lambda m: labels[country.variables[m[1]]]),
                            (r"Player\.MakeScope\.ScriptValue\('sol_substitute_status_display'\)", status),
                            (r"Player\.MakeScope\.ScriptValue\('sol_substitute_(\w+)_display'\)",
                             unexpected_multiplier_read),
                        ]
                        eng, ex, root, row, *_ = self.context(target, language, "", extra_mocks=mocks)
                        section = next(e for e in hud.walk(row) if e.props.get("name") == "sol_lshud4_section_3")
                        icons = [e for e in visible_walk(eng, section)
                                 if e.props.get("name", "").startswith("sol_lshud4_cheap_")]
                        self.assertEqual([eng.text_of(e) for e in icons], [f"@{good}!" for good in expected])
                        self.assertEqual(sum(e.props.get("name", "").startswith("sol_lshud4_cheap_")
                                             for e in hud.walk(section)), 6)
                        self.assertFalse(any(e.props.get("text") == "SOL_LSHUD_PENDING_SHORT"
                                             for e in hud.walk(section)))
                        for icon in icons:
                            self.assertGreaterEqual(icon.x, section.x)
                            self.assertLessEqual(icon.x + icon.w, section.x + section.w)
                        for left, right in zip(icons, icons[1:]):
                            self.assertLessEqual(left.x + left.w, right.x)
                        self.assertIsNotNone(section.tooltipwidget)
                        image = Image.new("RGBA", (PANEL_W, ROW_Y + ROW_H + 5), (29, 35, 42, 255))
                        eng.render(root, image)
                        self.assertFalse(eng.unresolved_contexts, eng.unresolved_contexts)
                        self.assertFalse(textures.TEXTURES.missing, textures.TEXTURES.missing)
                        if self.out:
                            image.crop((0, ROW_Y - 5, PANEL_W, ROW_Y + ROW_H + 5)).save(
                                self.out / f"{target}_{language}_cheap_goods_{label}.png")

        # The persistent row has one status check, six existence checks and six
        # cached labels. No per-good script values or prefix-count expressions.
        source = four_design.discounted_goods_row()
        self.assertEqual(source.count(".ScriptValue("), 1)
        self.assertEqual(source.count(".IsSet"), 6)
        self.assertEqual(source.count('text = "SOL_LSHUD_GOOD_SLOT_'), 6)
        self.assertNotIn("Add_int32", source)
        self.assertNotIn("Select_int32", source)

    @pytest.mark.slow
    def test_each_section_previews_and_selects_its_map_mode(self):
        from sol_map_modes_source import MAP_MODES
        for target in self.databases:
            _eng, _ex, _root, row, *_ = self.context(target, "english", "")
            for idx, mode in enumerate(MAP_MODES, 1):
                section = next(e for e in hud.walk(row) if e.props.get("name") == f"sol_lshud4_section_{idx}")
                self.assertEqual(section.props["onmousehierarchyenter"], f"[PdxGuiWidget.PushMapModeOverride('{mode}')]")
                source = (ROOT / "src" / target / "in_game/gui/SOL_lshud.gui").read_text(encoding="utf-8")
                self.assertIn(f"[GetMapMode('{mode}').SetMapMode]", source)
                self.assertIsNotNone(section.tooltipwidget)

    def assert_estate_hovers(self, eng, ex, tip, country, row_prefix):
        keys = {'nobles': 'nobles_estate', 'clergy': 'clergy_estate',
                'burghers': 'burghers_estate', 'commoners': 'peasants_estate',
                'tribesmen': 'tribes_estate'}
        for estate, key in keys.items():
            row = next(e for e in hud.walk(tip) if e.props.get('name') == row_prefix + estate)
            label = next(e for e in hud.walk(row) if e.props.get('text') == 'SOL_ESTATE_' + estate.upper())
            self.assertEqual(label.props['datacontexts'], [f"[{country}.GetGovernment.GetEstateFromKey('{key}')]"])
            self.assertEqual(label.props['alwaystransparent'], 'no')
            native = ex.build_lazy(label.tooltipwidget)
            self.assertTrue(any(e.props.get('text') == '[Estate.GetLongNameWithNoTooltip]' for e in hud.walk(native)))
            # A missing estate with population is hidden; an existing zero-pop estate stays visible.
            eng.ev.mocks.insert(0, (re.compile(re.escape(f"{country}.GetGovernment.GetEstateFromKey('{key}').ExistsForCountry")), estate == 'tribesmen'))
            self.assertEqual(eng.visible(row), estate == 'tribesmen')

    @pytest.mark.slow
    def test_estate_hovers_and_existence_ignore_cached_population(self):
        for target in self.databases:
            for language in ('english', 'simp_chinese'):
                with self.subTest(target=target, language=language):
                    eng, ex, _root, row, *_ = self.context(target, language, '')
                    for idx, prefix in ((1, 'sol_lshud4_sol_'), (4, 'sol_lshud4_rank_')):
                        section = next(e for e in hud.walk(row) if e.props.get('name') == f'sol_lshud4_section_{idx}')
                        tip = ex.build_lazy(section.tooltipwidget)
                        self.assert_estate_hovers(eng, ex, tip, 'Player', prefix)

    @pytest.mark.slow
    def test_foreign_country_map_tooltips_keep_the_primary_country(self):
        for target in self.databases:
            for language in ("english", "simp_chinese"):
                for mode, idx in (("sol_substitution", 3), ("sol_ranking", 4)):
                    with self.subTest(target=target, language=language, mode=mode):
                        base, ex, *_ = self.context(target, language, "")
                        # Deliberately distinct from every country in the HUD fixtures.
                        country_name = "Foreign test country" if language == "english" else "异国测试"
                        mocks = [(r"GetGlobalVariable\('sol_ls_top_1_(nobles|clergy|burghers|commoners)'\)\.GetCountry",
                                  lambda m: {"__type__": "Country", "GetName": four_design.ESTATE_BEST[m[1]][0]}),
                                 (r"Country.IsValid", True), (r"Country.MakeScope", {"__type__": "Scope"}),
                                 (r"Scope.GetCountry", fixtures.country("FOREIGN", country_name, 12, 18.0, .045, 1)),
                                 (r"Scope.GetCountry.GetNameWithNoTooltip", country_name),
                                 (r"Scope.GetCountry.MakeScope.ScriptValue\('sol_substitute_(\w+)_display'\)",
                                  lambda m: {"status": 2, "year": 1338, "goods_count": 56, "max_size": .4}.get(m[1], 1.5))]
                        mocks += [(rx.pattern.replace("Player", r"Scope\.GetCountry"), value) for rx, value in base.ev.mocks]
                        log = []
                        eng = Engine(ex, Evaluator(mocks, base.loc, log), base.loc, Formats(), TextIcons(), 1)
                        path = ROOT / "src" / target / "in_game/gui/SOL_map_tooltips.gui"
                        node = next(n for n in ex.db.roots[str(path)] if n.is_block() and any(
                            child.key == "name" and child.value == f"CountryMapTooltip_{mode}" for child in n.value))
                        tip = ex.build(node.key, node.value, {}, str(path), node.line)
                        width, height = eng.measure(tip, None)["hint"]
                        eng.place(tip, 12, 12, width, height)
                        texts = [eng.text_of(e) or "" for e in visible_walk(eng, tip) if e.kind == "textbox"]
                        self.assertIn(country_name, " ".join(texts))
                        if idx == 4:
                            self.assertEqual(sum(country_name in text for text in texts), 2)  # title + highlighted self row
                        if idx == 3:
                            cards = [e for e in hud.walk(tip) if e.typename == "sol_group_row"]
                            self.assertEqual(len(cards), 20)
                            self.assertEqual({(c.w, c.h) for c in cards}, {(122, 59)})
                            self.assertFalse(any(e.kind == "progressbar" for c in cards for e in hud.walk(c)))
                            # The year summary was retired. Verify the actual foreign
                            # multiplier and the country binding on every displayed cell.
                            cells = [e for e in hud.walk(tip) if e.tooltipwidget and e.tooltipwidget[0].startswith("sol_l2_map_")]
                            self.assertEqual(len(cells), 67)
                            self.assertEqual(texts.count("@price_stable!"), len(cells))
                            for cell in cells:
                                self.assertTrue(cell.tooltipwidget[0].startswith("sol_l2_map_"))
                            self.assertIn("1.50×", goods_hover(eng, cells[0]))
                            self.assertEqual((width, height), (520, 529))
                            self.assertEqual([eng.text_of(e) for e in visible_walk(eng, tip)
                                              if str(e.props.get("text", "")).startswith("SOL_SUBTIER_")],
                                             ["Required", "Daily", "Luxury"] if language == "english"
                                             else ["必需", "日用", "奢侈"])
                        else:
                            self.assertEqual(width, 540)
                        self.assertLessEqual(height, 1080)
                        self.assertFalse(eng.unresolved_contexts, eng.unresolved_contexts)
                        self.assertEqual(log, [], log[:10])
                        image = Image.new("RGBA", (int(width + 24), int(height + 24)), (40, 52, 46, 255))
                        eng.render(tip, image)
                        self.assertEqual(log, [], log[:10])
                        self.assertFalse(textures.TEXTURES.missing, textures.TEXTURES.missing)
                        if self.out:
                            image.save(self.out / f"{target}_{language}_{mode}.png")
                        if idx == 4:
                            self.assert_estate_hovers(eng, ex, tip, 'Scope.GetCountry', 'sol_lshud4_rank_')

    @pytest.mark.slow
    def test_leftrow_hides_when_left_panel_is_open_or_ui_is_disabled(self):
        for shown, attached, enabled in ((True, False, 1), (False, True, 1), (False, False, 0)):
            with self.subTest(shown=shown, attached=attached, enabled=enabled):
                eng, _ex, root, *_ = self.context("stable", "simp_chinese", "", enabled, shown, attached)
                self.assertFalse(any(visible_walk(eng, root)))

    @pytest.mark.slow
    def test_purchasing_power_tooltip_axis(self):
        for target in self.databases:
            for language in ("simp_chinese", "english"):
                with self.subTest(target=target, language=language):
                    eng, ex, _root, row, *_ = self.context(target, language, "")
                    section = next(e for e in hud.walk(row)
                                   if e.props.get("name") == "sol_lshud4_section_2")
                    tip = ex.build_lazy(section.tooltipwidget)
                    width, height = eng.measure(tip, None)["hint"]
                    eng.place(tip, 12, 12, width, height)
                    elements = list(visible_walk(eng, tip))
                    ruler = next(e for e in elements if e.props.get("name") == "sol_balance_scale")
                    tracks = [e for e in elements if e.props.get("name") == "sol_balance_track"]
                    self.assertEqual(len(tracks), 5)  # total plus four existing estates
                    for track in tracks:
                        self.assertEqual((track.x, track.w), (ruler.x + 20, ruler.w - 40))
                    for label, fraction in zip(ruler.children, (0, .25, .5, .75, 1)):
                        self.assertAlmostEqual(label.x + label.w / 2,
                                               tracks[0].x + fraction * tracks[0].w, delta=.5)
                    image = Image.new("RGBA", (int(width + 24), int(height + 24)), (40, 52, 46, 255))
                    eng.render(tip, image)
                    self.assertFalse(textures.TEXTURES.missing, textures.TEXTURES.missing)
                    self.assertFalse([entry for entry in eng.ev.log if "sol_substitute_" not in entry], eng.ev.log)
                    if self.out:
                        image.save(self.out / f"{target}_{language}_power.png")

    @pytest.mark.slow
    def test_unified_power_and_engel_actual_hud_attachments(self):
        import json
        from test_sol_engel_runtime import EngelTests
        runtime,country,location,market=EngelTests().fixture(y=1.37)
        runtime.run('sol_solve_country_pop_demand',country)
        values={key:runtime.value(key,country) for key in runtime.script_values
                if key.startswith(('sol_pp_','sol_engel_')) and key.endswith('_display')}
        snapshot={field:values[f'sol_pp_commoners_{field}_display'] for field in ('funds','basket','y')}
        self.assertAlmostEqual(snapshot['y'],1.37)
        self.assertAlmostEqual(snapshot['y'],values['sol_engel_commoners_y_display'])
        for language in ('simp_chinese','english'):
            overrides=[(r"Player\.MakeScope\.ScriptValue\('((?:sol_pp_|sol_engel_)\w+)'\)",lambda m:values[m[1]])]
            eng,ex,_root,row,*_=self.context('stable',language,'',extra_mocks=overrides)
            from test_sol_engel_ui import bind_sorted_goods
            bind_sorted_goods(eng.ev, runtime, country, eng.loc)
            section=next(e for e in hud.walk(row) if e.props.get('name')=='sol_lshud4_section_2')
            purchasing=ex.build_lazy(section.tooltipwidget)
            w,h=eng.measure(purchasing,None)['hint'];eng.place(purchasing,12,12,w,h)
            commoner=next(e for e in hud.walk(purchasing) if e.props.get('name')=='sol_balance_estate_row_commoners')
            value=next(e for e in hud.walk(commoner) if e.props.get('name')=='sol_balance_value')
            self.assertIn('37',eng.text_of(value))
            engel=ex.build_lazy(commoner.tooltipwidget)
            ew,eh=eng.measure(engel,None)['hint'];eng.place(engel,12,12,ew,eh)
            self.assertEqual(ew, 440)
            expected_sum=f"{values['sol_engel_commoners_sum_display']:.2f}"
            visible_els=list(visible_walk(eng,engel))
            self.assertTrue(any(expected_sum in (eng.text_of(e) or '') for e in visible_els))
            self.assertTrue(any(e.kind=='progressbar' for e in visible_els))
            if self.out:
                image=Image.new('RGBA',(int(w+24),int(h+24)),(40,52,46,255));eng.render(purchasing,image)
                image.save(self.out/f'unified_power_{language}.png')
                image=Image.new('RGBA',(int(ew+24),int(eh+24)),(40,52,46,255));eng.render(engel,image)
                image.save(self.out/f'unified_engel_commoners_{language}.png')
                rw,rh=row.w,row.h;eng.place(row,12,12,rw,rh)
                image=Image.new('RGBA',(int(rw+24),int(rh+24)),(40,52,46,255));eng.render(row,image)
                image.save(self.out/f'unified_hud_{language}.png')
        if self.out:
            (self.out/'unified_statistics.json').write_text(json.dumps(snapshot,indent=2)+'\n',encoding='utf-8')

    def test_combined_multiplier_local_player_foreign_and_compat_goods(self):
        # The shipped beta chain uses the combined T/B getter for both the
        # cached HUD selection and all seven visual bands.
        from test_sol_substitution import Runtime, Scope, parse
        from gen_market_unit_consumption import _load_good_rows
        runtime = Runtime(_load_good_rows())
        scopes = {}
        for name, factor in {'Location.GetOwner.MakeScope': .9, 'Player.MakeScope': 2.4,
                             'Scope.GetCountry.MakeScope': .6}.items():
            scopes[name] = Scope('country', variables={'sol_substitute_initialized': 1,
                                                       'sol_sub_multiplier_cloth': factor})
        player = scopes['Player.MakeScope']
        runtime.run('sol_refresh_substitution_hud_goods', player)
        self.assertEqual(player.variables['sol_sub_hud_good_1'], 'SOL_LSHUD_GOOD_ICON_cloth')
        mocks=[(re.escape(scope)+r"\.ScriptValue\('(sol_substitute_\w+)'\)",lambda m,c=c:runtime.value(m[1],c)) for scope,c in scopes.items()]
        mocks += [(r"Player\.MakeScope\.GetVariable\('(sol_sub_hud_good_\d)'\)\.IsSet",lambda m:m[1] in player.variables),
                  (r"Player\.MakeScope\.GetVariable\('(sol_sub_hud_good_\d)'\)\.GetFlagName",lambda m:'@'+player.variables.get(m[1],'').removeprefix('SOL_LSHUD_GOOD_ICON_')+'!'),
                  (r"GetVariableFromGlobalVariableMap\('(?:gls_country_consumes|sol_market_consumes)_\w+',.*\)\.IsSet",True),
                  (r"GetVariableFromGlobalVariableMap\('(?:gls_country_consumes|sol_market_consumes)_\w+',.*\)\.GetValue",1),
                  (r"Country.IsValid",True),(r"Country.MakeScope",{'__type__':'Scope'}),
                  (r"Scope.GetCountry",fixtures.country('FOREIGN','Foreign country',12,18,.045,1)),
                  (r"Scope.GetCountry.GetNameWithNoTooltip",'Foreign country')]
        def load_localization(engine,target,language):
            for path in (ROOT/'src'/target/'main_menu/localization'/language).glob('*.yml'):
                for line in path.read_text(encoding='utf-8-sig').splitlines():
                    match=Loc.LINE_RE.match(line)
                    if match:engine.loc.d[match[1]]=match[2].replace('\\"', '"').replace('\\n', '\n')
        def cell(root,good):
            return next(e for e in hud.walk(root) if e.tooltipwidget and e.tooltipwidget[0].endswith('_'+good))
        def preview(engine,expander,element,name):
            tip = expander.build_lazy(element.tooltipwidget)
            w,h=engine.measure(tip,None)['hint'];engine.place(tip,12,12,w,h)
            if self.out:
                image=Image.new('RGBA',(int(w+24),int(h+24)),(40,52,46,255));engine.render(tip,image);image.save(self.out/(name+'.png'))
        def arrow(engine,element,expected):
            w,h=engine.measure(element,None)['hint'];engine.place(element,0,0,w,h)
            self.assertIn('@'+expected+'!',[engine.text_of(e) for e in visible_walk(engine,element) if e.kind=='textbox'])
        def find_node(nodes,good):
            for n in nodes:
                if not isinstance(n.value,list):continue
                if n.key=='widget' and any(c.key=='tooltipwidget' and c.value[0].key.endswith('_'+good) for c in n.value):return n
                result=find_node(n.value,good)
                if result:return result
        for language in ('simp_chinese','english'):
            eng,ex,_root,row,*_=self.context('stable',language,'',extra_mocks=mocks)
            section=next(e for e in hud.walk(row) if e.props.get('name')=='sol_lshud4_section_3')
            icons=[eng.text_of(e) for e in visible_walk(eng,section) if e.props.get('name','').startswith('sol_lshud4_cheap_')]
            self.assertEqual(icons,['@cloth!'])
            if self.out:
                w,h=row.w,row.h;eng.place(row,12,12,w,h)
                image=Image.new('RGBA',(int(w+24),int(h+24)),(40,52,46,255));eng.render(row,image);image.save(self.out/('components_hud_'+language+'.png'))
            country_tip=ex.build_lazy(section.tooltipwidget)
            country_cell=cell(country_tip,'cloth');text=goods_hover(eng, country_cell)
            self.assertIn('2.40', text)
            self.assertIn(eng.loc.get('SOL_L2_FACTOR'), text)
            arrow(eng,country_cell,'arrow_bonus_tier_1')
            preview(eng,ex,country_cell,'components_player_'+language)
            location_path=ROOT/'src/stable/in_game/gui/SOL_economy_local.gui'
            local_node=find_node(parse(location_path.read_text(encoding='utf-8-sig')),'cloth')
            local_cell=ex.build(local_node.key,local_node.value,{},str(location_path),local_node.line)
            text=goods_hover(eng, local_cell)
            self.assertIn('0.90', text)
            self.assertNotIn('2.40', text)
            arrow(eng,local_cell,'price_stable')
            preview(eng,ex,local_cell,'components_local_'+language)
            map_path=ROOT/'src/stable/in_game/gui/SOL_map_tooltips.gui'
            map_node=next(n for n in ex.db.roots[str(map_path)] if isinstance(n.value,list) and any(c.key=='name' and c.value=='CountryMapTooltip_sol_substitution' for c in n.value))
            foreign=ex.build(map_node.key,map_node.value,{},str(map_path),map_node.line);foreign_cell=cell(foreign,'cloth')
            self.assertTrue(foreign_cell.tooltipwidget[0].startswith('sol_l2_map_'))
            text = goods_hover(eng, foreign_cell)
            self.assertIn('0.60', text)
            self.assertNotIn('2.40', text)
            arrow(eng,foreign_cell,'price_stable')
            preview(eng,ex,foreign_cell,'components_foreign_map_'+language)
            for target,good,factor in [('sol_pp_compatibility_submod','silk',2.4),('sol_jtg_compatibility_submod','soap',.6)]:
                for path in (ROOT/'src'/target/'in_game/common/script_values').glob('*.txt'):
                    runtime.script_values.update({n.key.removeprefix('REPLACE:'):n.value for n in parse(path.read_text(encoding='utf-8-sig'))})
                player.variables[f'sol_sub_multiplier_{good}'] = factor
                load_localization(eng,target,language)
                path=ROOT/'src'/target/'in_game/gui/SOL_lshud.gui'
                n=find_node(parse(path.read_text(encoding='utf-8-sig')),good);self.assertIsNotNone(n)
                from copy import copy
                overlay = copy(ex.db)
                overlay.types, overlay.templates = dict(ex.db.types), dict(ex.db.templates)
                overlay.type_base = dict(ex.db.type_base)
                for name in ("SOL_l2_headers.gui", "SOL_substitution_tooltips.gui"):
                    src = path.with_name(name)
                    overlay._register(parse(src.read_text("utf-8-sig"), str(src), dict(overlay.consts)))
                eng.ex = Expander(overlay, [])
                element = eng.ex.build(n.key, n.value, {}, str(path), n.line)
                text = goods_hover(eng, element)
                self.assertIn(f'{factor:.2f}', text)
                arrow(eng, element, 'arrow_bonus_tier_1' if factor > 2 else 'price_stable')
                preview(eng, element=element, expander=eng.ex, name='multiplier_'+good+'_'+language)
            player.variables.pop('sol_substitute_initialized')
            pending, ex, _, row, *_ = self.context('stable', language, '', extra_mocks=mocks)
            section = next(e for e in hud.walk(row) if e.props.get('name') == 'sol_lshud4_section_3')
            self.assertFalse([e for e in visible_walk(pending, section) if e.props.get('name','').startswith('sol_lshud4_cheap_')])
            old_cell = cell(ex.build_lazy(section.tooltipwidget), 'cloth')
            self.assertIn(pending.loc.get('SOL_L2_WAIT'), goods_hover(pending, old_cell))
            self.assertFalse(any(c.kind in ('widget', 'textbox') and pending.visible(c) for c in old_cell.children))
            player.variables['sol_substitute_initialized'] = 1

    @pytest.mark.slow
    def test_rank_stress_fixed_columns(self):
        for target in self.databases:
            for is_map in (False, True):
                with self.subTest(target=target, is_map=is_map):
                    eng, ex, _, row, *_ = self.context(target, "simp_chinese", "", extra_mocks=rank_stress_mocks())
                    if is_map:
                        mocks = [(rx.pattern.replace("Player", r"Scope\.GetCountry"), value)
                                 for rx, value in eng.ev.mocks]
                        mocks.insert(0, (r"Scope\.GetCountry\.GetNameWithNoTooltip", "卡斯蒂利亚"))
                        eng.ev = Evaluator(mocks, eng.loc, [])
                        node = next(n for n in ex.db.templates["SOL_MAP_tooltip_4"] if n.is_block())
                        tip = ex.build(node.key, node.value, {}, "SOL_MAP_tooltip_4", node.line)
                    else:
                        section = next(c for c in hud.walk(row) if c.props.get("name") == "sol_lshud4_section_4")
                        tip = ex.build_lazy(section.tooltipwidget)
                    w, h = eng.measure(tip, None)["hint"]
                    eng.place(tip, 12, 12, w, h)
                    elements = list(visible_walk(eng, tip))
                    named = {v.props.get("name"): v for v in elements}
                    shown = [eng.text_of(v) or "" for v in visible_walk(eng, tip) if v.kind == "textbox"]
                    for sample in ("文多", "帕绍", "卡斯蒂利亚", "彬牙", "404", "405", "406",
                                   "丽江", "镇雄", "莱格尼察", "东川", "75.2", "0.1", "1401.7", "1171.0", "139.3", "20.6"):
                        self.assertTrue(any(sample in x for x in shown), (sample, shown))

                    def check(cells, expected):
                        self.assertEqual([(c.x, c.w) for c in cells], expected)
                        for c in cells:
                            self.assertEqual(c.props["layoutpolicy_horizontal"], "fixed")
                            if c.kind == "textbox":
                                self.assertEqual(c.props["autoresize"], "no")

                    ladder = [(22, 42), (70, 30), (106, 148), (260, 188), (454, 88)]
                    estate = [(22, 76), (102, 82), (188, 80), (272, 90), (366, 176)]
                    self.assertEqual(w, 540)
                    for key in ("top_1", "above_1", "self", "below_1"):
                        line = named["sol_lshud4_" + key]
                        check(eng.layout_children(line), ladder)
                    for key in ("header", "nobles", "clergy", "burghers", "commoners"):
                        line = named["sol_lshud4_rank_" + key]
                        cells = eng.layout_children(line)
                        check(cells, estate)
                        if key != "header":
                            check(eng.layout_children(cells[-1].children[0]), [(366, 22), (391, 82), (476, 66)])
                            bar = next(c for c in hud.walk(cells[3]) if c.kind == "progressbar")
                            self.assertEqual((bar.x, bar.w), (276, 82))
                    dots = named["sol_lshud4_ellipsis"]
                    self.assertEqual((dots.x, dots.w, dots.props["layoutpolicy_horizontal"]), (22, 520, "expanding"))
                    check(dots.children[:1], ladder[:1])
                    self.assertEqual(dots.children[0].props["align"], "right|nobaseline")
                    self.assertLess(named["sol_lshud4_top_1"].y, dots.y)
                    self.assertLess(dots.y, named["sol_lshud4_above_1"].y)
                    for key in ("SOL_LSHUD4_T4_NATION", "SOL_LSHUD4_T4_ESTATES"):
                        title = next(c for c in elements if c.props.get("text") == key)
                        wrapper = next(c for c in elements if title in c.children)
                        self.assertEqual(wrapper.props["layoutpolicy_horizontal"], "expanding")
                        self.assertEqual((title.x, title.w, title.props["align"]), (22, 520, "left|nobaseline"))

    @pytest.mark.slow
    def test_sol_table_fills_content_and_stays_inside_frame(self):
        for target in self.databases:
            for language in ("simp_chinese", "english"):
                for annual, large_sol in ((True, False), (False, False), (True, True)):
                    with self.subTest(target=target, language=language, annual=annual, large_sol=large_sol):
                        eng, ex, _root, row, *_ = self.context(target, language, "")
                        eng.ev.mocks.insert(0, (re.compile(
                            r"Player\.MakeScope\.GetVariable\('sol_ls_sol_yoy(?:_\w+)?'\)\.IsSet"
                        ), annual))
                        if large_sol:
                            values = {'sol_ls_sol': 99999.9}
                            for estate in ('nobles', 'clergy', 'burghers', 'commoners', 'tribesmen'):
                                values[f'sol_ls_sol_{estate}'] = 99999.9
                            eng.ev.mocks[:0] = [
                                (re.compile(re.escape(f"Player.MakeScope.GetVariable('{key}').GetValue")), value)
                                for key, value in values.items()
                            ]
                        section = next(e for e in hud.walk(row)
                                       if e.props.get("name") == "sol_lshud4_section_1")
                        tip = ex.build_lazy(section.tooltipwidget)
                        width, height = eng.measure(tip, None)["hint"]
                        eng.place(tip, 12, 12, width, height)
                        elements = list(visible_walk(eng, tip))
                        header = next(e for e in elements
                                      if e.props.get("name") == "sol_lshud4_sol_header")
                        rows = [e for e in elements if e.kind == 'hbox'
                                and str(e.props.get("name", "")).startswith("sol_lshud4_sol_")
                                and e.props.get("name") in {"sol_lshud4_sol_" + key for key in ["nation", *four_design.ESTATES]}]
                        self.assertEqual(len(rows), 5)  # nation and four visible estates
                        title = next(c for c in elements if c.props.get("text") == "SOL_LSHUD4_T1_TABLE")
                        self.assertEqual((title.x, title.w, title.props["align"]), (22, 460, "left|nobaseline"))
                        header_cells = [c for c in eng.layout_children(header) if c.kind == 'textbox']
                        for table_row in [header, *rows]:
                            # A fixed parent rectangle hid this 418-vs-460 mismatch
                            # in the old preview. Check the in-flow width as well.
                            children = eng.layout_children(table_row)
                            intrinsic_width = sum(eng.measure(c, None)['hint'][0] for c in children)
                            intrinsic_width += float(table_row.props.get('spacing', 0)) * (len(children) - 1)
                            self.assertAlmostEqual(intrinsic_width, table_row.w)
                            self.assertAlmostEqual(table_row.x, header.x)
                            self.assertGreaterEqual(table_row.x, tip.x + 10)
                            self.assertLessEqual(table_row.x + table_row.w, tip.x + tip.w - 10)
                            cells = [c for c in children if c.kind == 'textbox']
                            self.assertEqual(len(cells), 4)
                            for cell, label in zip(cells, header_cells):
                                self.assertEqual(cell.props["layoutpolicy_horizontal"], "fixed")
                                self.assertEqual(cell.props["autoresize"], "no")
                                self.assertEqual((cell.x, cell.w), (label.x, label.w))
                            if table_row is not header:
                                # Large SOL amounts must remain legible with their unit
                                # icons and leave a gutter before the adjacent column.
                                for cell in cells[2:3]:
                                    left, _, right, _ = eng.margins(cell)
                                    self.assertGreaterEqual(left, 6)
                                    ink = eng.richtext(cell, size_override=11)
                                    self.assertLessEqual(ink.width, cell.w - left - right)
                            for child in visible_walk(eng, table_row):
                                if child.w > 0:
                                    self.assertGreaterEqual(child.x, table_row.x)
                                    self.assertLessEqual(child.x + child.w, table_row.x + table_row.w)
                        image = Image.new("RGBA", (int(width + 24), int(height + 24)), (40, 52, 46, 255))
                        eng.render(tip, image)
                        self.assertFalse(textures.TEXTURES.missing, textures.TEXTURES.missing)
                        if self.out:
                            suffix = 'large_sol' if large_sol else ('annual' if annual else 'no_annual')
                            image.save(self.out / f"{target}_{language}_sol_{suffix}.png")

    @pytest.mark.slow
    def test_four_section_row_and_tooltip_states(self):
        for target in self.databases:
            for language in ("simp_chinese", "english"):
                for state in (*fixtures.STATES, "_rank_pending", "_yoy_pending", "_rank_yoy_pending"):
                    with self.subTest(target=target, language=language, state=state):
                        eng, ex, root, row, tip, (width, height), log = self.context(target, language, state)
                        self.assertEqual((row.x, row.y, row.w, row.h), (0, ROW_Y, PANEL_W, ROW_H))
                        self.assertEqual((row.x, row.y, row.w, row.h), (0, ROW_Y, PANEL_W, ROW_H))
                        elements = []
                        texts = []
                        for element in visible_walk(eng, tip):
                            elements.append(element)
                            if element.kind == "textbox":
                                texts.append(eng.text_of(element) or "")
                        names = {e.props.get("name") for e in elements}
                        self.assertTrue(any(name == "sol_lshud4_sol_body" for name in names) or state == "_pending")
                        self.assertIn("sol_lshud4_sol_pending" if state == "_pending" else "sol_lshud4_sol_body", names)
                        self.assertTrue(any("18.0" in text or "54.0" in text for text in texts) or state == "_pending")
                        sections = [next(e for e in hud.walk(row) if e.props.get("name") == f"sol_lshud4_section_{i}") for i in range(1, 5)]
                        self.assertEqual(len(sections), 4)
                        for section in sections:
                            self.assertTrue(section.tooltipwidget)
                        if state == "":
                            goods = ex.build_lazy(sections[2].tooltipwidget)
                            w, h = eng.measure(goods, None)["hint"]
                            self.assertEqual((w + 24, h + 24), (544, 553))
                        image = Image.new("RGBA", (int(width + 24), int(height + 24)), (40, 52, 46, 255))
                        eng.render(tip, image)
                        bar = Image.new("RGBA", (1920, ROW_Y + ROW_H + 8), (29, 35, 42, 255))
                        eng.render(root, bar)
                        self.assertFalse(textures.TEXTURES.missing, textures.TEXTURES.missing)
                        self.assertFalse([entry for entry in log if "sol_substitute_" not in entry], log)
                        self.assertFalse([item for item in eng.unresolved_contexts if "sol_substitute_" not in item], eng.unresolved_contexts)
                        if self.out:
                            stem = f"{target}_{language}{state or '_normal'}"
                            image.save(self.out / f"{stem}_tooltip.png")
                            bar.crop((0, ROW_Y - 5, PANEL_W, ROW_Y + ROW_H + 5)).save(self.out / f"{stem}_row.png")

    @pytest.mark.slow
    def test_living_standard_title_and_ranking_render_amounts(self):
        for target in self.databases:
            for language in ("simp_chinese", "english"):
                eng, ex, _root, row, tip, (width, height), log = self.context(target, language, "")
                titles = [eng.text_of(e) for e in visible_walk(eng, tip) if e.kind == "textbox"]
                self.assertTrue(any("18.0" in (t or "") for t in titles), titles)
                if self.out:
                    image = Image.new("RGBA", (round(width + 24), round(height + 24)), (40, 52, 46, 255))
                    eng.render(tip, image)
                    image.save(self.out / f"{target}_{language}_sol_amount.png")
                section = next(e for e in hud.walk(row) if e.props.get("name") == "sol_lshud4_section_4")
                ranking = ex.build_lazy(section.tooltipwidget)
                width, height = eng.measure(ranking, None)["hint"]
                eng.place(ranking, 12, 12, width, height)
                for element in visible_walk(eng, ranking):
                    if element.kind == "textbox":
                        self.assertGreaterEqual(element.x, 12 - .5, element.props)
                        self.assertLessEqual(element.x + element.w, 12 + width + .5, element.props)
                amounts = [eng.text_of(e) or "" for e in visible_walk(eng, ranking) if e.kind == "textbox"]
                for value in ("192.0", "284.0"):
                    matching = [text for text in amounts if value in text]
                    self.assertTrue(matching, (value, amounts))
                    self.assertTrue(all("%" not in text for text in matching), matching)
                if self.out:
                    image = Image.new("RGBA", (round(width + 24), round(height + 24)), (40, 52, 46, 255))
                    eng.render(ranking, image)
                    image.save(self.out / f"{target}_{language}_sol_ranking_amount.png")
                self.assertFalse([entry for entry in log if "sol_ls_sol" in entry], log)

    @pytest.mark.slow
    def test_actual_glorp_ui_composition_pushes_its_bar_below_the_row(self):
        target_root = ROOT / "src/stable"
        row_path = target_root / "in_game/gui/SOL_lshud.gui"
        compat_path = target_root / "in_game/gui/SOL_lshud_glorp_compat.gui"
        textures.SEARCH[:] = [target_root / stage for stage in ("loading_screen", "main_menu", "in_game")]
        glorp = ROOT / ".eu5-base/reference_mods/3601047146"
        textures.SEARCH += [glorp / stage for stage in ("loading_screen", "main_menu", "in_game")]
        textures.SEARCH += [path for path in self.original_search if ROOT / "src" not in path.parents]
        textures.TEXTURES.load.cache_clear()
        textures.TEXTURES.missing.clear()
        original_row, original_compat = row_design.ROW_GUI, row_design.COMPAT_GUI
        row_design.ROW_GUI, row_design.COMPAT_GUI = row_path, compat_path
        try:
            db = GuiDB(row_design.gui_files(with_glorp=True, compat=True, with_row=True))
            log = []
            ex = Expander(db, log)
            root = hud.build(db, ex, 1920, 1080)
            nodes = db.roots[str(row_path)]
            node = next(n for n in nodes if n.is_block() and n.key == "widget")
            row_root = ex.build(node.key, node.value, {}, str(row_path), node.line)
            root.children.append(row_root)
            row = next(e for e in hud.walk(row_root) if e.props.get("name") == "sol_lshud4_row")
            loc = row_design.load_loc(with_glorp=True)
            for path in (target_root / "main_menu/localization/simp_chinese").glob("*.yml"):
                for line in path.read_text(encoding="utf-8-sig").splitlines():
                    match = Loc.LINE_RE.match(line)
                    if match:
                        loc.d[match[1]] = match[2].replace('\\"', '"').replace('\\n', '\n')
            mocks = row_design.glorp_mocks(bar_shown=True) + four_design.mocks("") + hud.mocks()
            eng = Engine(ex, Evaluator(mocks, loc, log), loc, Formats(), TextIcons(), 1)
            eng.place(root, 0, 0, 1920, 1080)
            bar = next(e for e in hud.walk(root) if e.typename == "left_panel_info_bar")
            bar_body = next(child for child in bar.children if child.kind == "widget")
            legislative_stat = next(e for e in hud.walk(bar_body)
                                    if e.typename == "stat_item" and any(
                                        child.props.get("texture") == "gfx/interface/icons/flat_icons/legislative_efficiency.dds"
                                        for child in e.children))
            self.assertIsNotNone(legislative_stat.tooltipwidget)
            legislative_tip = ex.build_lazy(legislative_stat.tooltipwidget)
            self.assertEqual(legislative_tip.typename, "ContextualTooltipType")
            self.assertTrue(any(e.props.get("textcontext") == "[Country.GetDescriptionFor('legislative_efficiency')]"
                                for e in hud.walk(legislative_tip)))
            self.assertNotIn("missing template legislative_efficiency_tooltip", log)
            self.assertEqual((row.x, row.y, row.w, row.h), (0, ROW_Y, PANEL_W, ROW_H))
            self.assertEqual(round(bar_body.y), ROW_Y + ROW_H)
            image = Image.new("RGBA", (1920, 800), (29, 35, 42, 255))
            eng.render(root, image)
            tip = ex.build_lazy(next(e for e in hud.walk(row) if e.props.get("name") == "sol_lshud4_section_1").tooltipwidget)
            tip_w, tip_h = eng.measure(tip, None)["hint"]
            eng.place(tip, 8, ROW_Y + ROW_H + 6, tip_w, tip_h)
            eng.render(tip, image)
            self.assertFalse(textures.TEXTURES.missing, textures.TEXTURES.missing)
            self.assertFalse(any("SOL_LSHUD" in message or "sol_ls" in message for message in log), log)
            sol_unresolved = {item for item in eng.unresolved_contexts if "SOL_LSHUD" in item or "sol_ls" in item}
            self.assertFalse(sol_unresolved, sol_unresolved)

            hidden_mocks = row_design.glorp_mocks(bar_shown=False) + row_design.sol_mocks("") + hud.mocks()
            hidden_engine = Engine(ex, Evaluator(hidden_mocks, loc, log), loc, Formats(), TextIcons(), 1)
            hidden_engine.place(root, 0, 0, 1920, 1080)
            visible = list(visible_walk(hidden_engine, root))
            self.assertFalse(any(e.typename == "left_panel_info_bar" and e.h > 0 for e in visible))
            toggle = [e for e in visible if e.kind == "icon" and
                      e.props.get("texture") == "gfx/interface/component_tiles/bottom_menu_ribbon.dds"]
            self.assertTrue(toggle, "the collapsed Glorp stats-bar toggle must remain available")
            self.assertGreaterEqual(round(toggle[0].y), ROW_Y + ROW_H)
            hidden_sol_unresolved = {item for item in hidden_engine.unresolved_contexts if "SOL_LSHUD" in item or "sol_ls" in item}
            self.assertFalse(hidden_sol_unresolved, hidden_sol_unresolved)
            if self.out:
                image.crop((0, 0, 900, min(800, ROW_Y + ROW_H + 10 + int(tip_h)))).save(
                    self.out / "stable_glorp_ui_leftrow_hover.png"
                )
        finally:
            row_design.ROW_GUI, row_design.COMPAT_GUI = original_row, original_compat
            textures.SEARCH[:] = self.original_search
            textures.TEXTURES.load.cache_clear()

    def test_glorp_compatibility_types_are_emitted_for_both_targets(self):
        from gen_sol_lshud import GLORP_ROOT, _extract_widget_type

        for target in self.databases:
            path = ROOT / "src" / target / "in_game/gui/SOL_lshud_glorp_compat.gui"
            text = path.read_text(encoding="utf-8")
            nodes = gui.parse(text, str(path))
            self.assertEqual([node.key for node in nodes],
                             ["template:SOL_lshud_legislative_efficiency_tooltip", "types"])
            self.assertEqual([node.key for node in nodes[1].value],
                             ["type:left_panel_info_bar", "type:left_panel_info_toggle"])
            self.assertIn("position = { 0 36 }", text)
            original = GLORP_ROOT.read_text(encoding="utf-8-sig")
            for type_name in ("left_panel_info_bar", "left_panel_info_toggle"):
                source_body = _extract_widget_type(original, type_name)
                expected = source_body.replace("using = legislative_efficiency_tooltip",
                                               "using = SOL_lshud_legislative_efficiency_tooltip")
                self.assertIn(expected, text)
            self.assertIn("template SOL_lshud_legislative_efficiency_tooltip", text)
            self.assertNotRegex(text, r"using\s*=\s*legislative_efficiency_tooltip\b")
        registration = (ROOT / "src/stable/in_game/gui/scripted_widgets/SOL_lshud_scripted_widgets.txt").read_text(encoding="utf-8")
        self.assertIn("gui/SOL_lshud.gui = sol_lshud4_root", registration)


if __name__ == "__main__":
    unittest.main()
