"""Check shipped SOL substitution UI layouts and hover text with the GUI renderer.

Requires the installed game assets. Set SOL_UI_PREVIEW_OUT to write review images.
This checks mock data, source scopes and layout; it does not simulate engine hover.
"""
import csv
import os
import operator
import re
import sys
import unittest
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "ai_gui_assessment/renderer")]

from PIL import Image, ImageStat
import data as binding
import gui
import scenarios
import textures
from data import Evaluator, Formats, Loc, TextIcons
from engine import Engine
from gui import Expander, GuiDB
from pdx import parse
from sol_goods_ui import (_consumed_expr, _good_cell, render_goods_vbox, replace_goods_vbox,
                          COUNTRY_GOODS_MARKER, GOODS_CONTENT_W,
                          COMPACT, DETAIL, SUBSTITUTION_LEVEL_ICONS)
from sol_substitution import CORE
from test_sol_engel_ui import assert_l2_layout
from gen_sol_goods_tooltip import inject, inject_market, price_template, VANILLA_GUI, VANILLA_MARKET_GUI, PRICE_TIERS


def walk(element):
    yield element
    for child in element.children:
        yield from walk(child)


def visible_walk(engine, element):
    if engine.visible(element):
        yield element
        for child in element.children:
            yield from visible_walk(engine, child)


class GoodsHoverBindings(unittest.TestCase):
    def test_all_shipped_grids_and_localizations(self):
        from sol_goods_order import GROUP_MEMBERS, GROUP_ORDER
        from sol_substitution_profile import load_jtg_profile
        pp = {k: [g for g in members if g != 'lumber'] for k, members in GROUP_MEMBERS.items()}
        pp['luxury_goods'].append('silk')
        base = ROOT / 'src/stable'
        for target, groups in (
            ('stable', GROUP_MEMBERS), ('sol_standalone', GROUP_MEMBERS),
            ('sol_mnt_compatibility_submod', GROUP_MEMBERS),
            ('sol_pp_compatibility_submod', pp),
            ('sol_jtg_compatibility_submod', load_jtg_profile().groups),
        ):
            root = ROOT / 'src' / target
            gui_dir = root / 'in_game/gui'
            if target == 'sol_mnt_compatibility_submod':
                self.assertFalse(list(gui_dir.glob('*SOL_substitution_tooltips.gui')))
                self.assertFalse(list(gui_dir.glob('*SOL_l2_headers.gui')))
                gui_dir = base / 'in_game/gui'
            cards = (gui_dir / 'SOL_substitution_tooltips.gui').read_text('utf8')
            headers = (gui_dir / 'SOL_l2_headers.gui').read_text('utf8')
            self.assertNotRegex(cards + headers, r'\.Execute|GetScriptedGui|[\u4e00-\u9fff]')
            goods = {g for members in groups.values() for g in members}
            self.assertCountEqual(re.findall(r'template sol_l2_header_(\w+) ', headers), goods)
            types = re.findall(r'^type (\w+) =', cards, re.M)
            self.assertEqual(len(types), len(set(types)))
            blocks = {m[1]: m[2] for m in re.finditer(r'^type (\w+) = (.*?)(?=^type |\Z)', cards, re.M | re.S)}
            self.assertNotIn('SOL_L2_NO', cards)
            self.assertIn('text = "SOL_L2_CURRENT"', blocks['sol_l2_current'])
            self.assertIn('default_format = "#color_yellow"', blocks['sol_l2_current'])
            for layer in ('sol_l2_current', 'sol_l2_unused'):
                self.assertIn('ignore_layout = yes', blocks[layer])
                self.assertIn('alwaystransparent = yes', blocks[layer])
            self.assertIn('color_white_texture alpha = 0.52', blocks['sol_l2_unused'])
            self.assertIn('color_tool_blue_texture alpha = 0.58', blocks['sol_l2_unused'])
            local, = gui_dir.glob('*SOL_economy_local.gui')
            for path, context in ((gui_dir / 'SOL_lshud.gui', 'hud'), (gui_dir / 'SOL_map_tooltips.gui', 'map'),
                                  (gui_dir / 'SOL_location_detail_goods.gui', 'local'), (local, 'local')):
                with self.subTest(target=target, file=path.name):
                    source = path.read_text('utf-8-sig')
                    self.assertNotRegex(source, r'tooltip\s*=\s*"(@|SOL_SUBGROUP_)|\.Execute')
                    sections = source.split('blockoverride "sol_group_label"')[1:]
                    self.assertEqual(len(sections), 20)
                    prefix = f'sol_l2_{context}_'
                    for group, section in zip(GROUP_ORDER, sections):
                        self.assertIn(f'text = "SOL_SUBGROUP_{group.upper()}"', section.splitlines()[0])
                        members = list(groups[group])
                        hooks = re.findall(r'tooltipwidget = \{ (\w+) = \{ using = sol_l2_header_(\w+) \} \}', section)
                        self.assertEqual(hooks, [(prefix + group + '_' + g, g) for g in members])
                        self.assertEqual(section.count('alpha = "0.3" visible = "[Not(GreaterThan_CFixedPoint('), len(members))
                        table = prefix + 'table_' + group
                        self.assertEqual(re.findall(prefix + r'row_(\w+) =', blocks[table]), members)
                        for name, good in hooks:
                            self.assertIn(f'text = "SOL_L2_CAPTION_{group.upper()}"', blocks[name])
                            self.assertIn(f'{table} = {{ blockoverride "l2_focus_{good}"', blocks[name])
                            self.assertIn('sol_l2_current = {}', blocks[name])
                            row = blocks[prefix + 'row_' + good]
                            inactive = re.search(r'visible = "(\[Not\(.*?\)\])" alpha = 0\.33', row)[1]
                            overlay = row.index(f'sol_l2_unused = {{ visible = "{inactive}" }}')
                            self.assertLess(row.index(prefix + 'value_' + good), overlay)
                            self.assertLess(overlay, row.index(f'block "l2_focus_{good}"'))
                            state = 'SOL_L2_MOFF' if context == 'local' else 'SOL_L2_OFF'
                            self.assertIn(state, blocks[prefix + 'item_' + good])
                            country = {'hud': 'Player', 'map': 'Scope.GetCountry', 'local': 'Location.GetOwner'}[context]
                            self.assertIn(f"{country}.MakeScope.ScriptValue('sol_substitute_{good}_display')",
                                          blocks[prefix + 'value_' + good])
                            self.assertEqual(prefix + 'price_' + good in blocks, context == 'local')
            required = set(re.findall(r'\bSOL_(?:L2|SUBTIER|SUBGROUP|GOOD_SHORT)_\w+', cards))
            for lang in ('english', 'simp_chinese'):
                keys = set()
                for mod in (base, root) if 'compatibility' in target else (root,):
                    for path in (mod / 'main_menu/localization' / lang).glob('*.yml'):
                        keys.update(re.findall(r'^\s*([\w.]+):\d*\s*"[^"]+', path.read_text('utf-8-sig'), re.M))
                self.assertFalse(required - keys, (target, lang, required - keys))
                self.assertEqual({k for k in keys if k.startswith('SOL_L2_')},
                                 {k for k in required if k.startswith('SOL_L2_')})
                self.assertFalse(any(re.match(r'SOL_(?:PP_)?(?:GOOD_SUB_|SUB_(?:PRICE_|COMPONENT_|FACTOR_))', k)
                                     for k in keys))


@pytest.mark.slow
class SubstitutionUI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = GuiDB()
        cls.formats, cls.icons = Formats(), TextIcons()
        cls.localizations = {}
        cls.old_language = binding.LANG
        cls.old_texture_search = list(textures.SEARCH)
        textures.SEARCH[:0] = [ROOT / '.eu5-base/reference_mods/3613232232/main_menu',
                              ROOT / '.eu5-base/reference_mods/3785316314/main_menu']
        cls.out = Path(os.environ['SOL_UI_PREVIEW_OUT']) if os.environ.get('SOL_UI_PREVIEW_OUT') else None
        if cls.out:
            cls.out.mkdir(parents=True, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        binding.LANG = cls.old_language
        textures.SEARCH[:] = cls.old_texture_search

    def engine(self, mocks, language='simp_chinese'):
        # Legacy scenarios explicitly isolate allocation with Engel=1. Real split tests
        # supply the new getters themselves and take precedence over these stand-ins.
        original=list(mocks)
        component=[(p,v) for p,v in original if any(s in str(p) for s in ('_allocation_display','_engel_display','_components_ready'))]
        component += [(str(p).replace('_display','_allocation_display'),v) for p,v in original
                      if 'sol_substitute_' in str(p) and '_display' in str(p) and not any(s in str(p) for s in ('_allocation_','_engel_','_components_'))]
        def component_ready(m):
            expression=m[1]+".ScriptValue('sol_substitute_status_display')"
            for pattern,value in original:
                match=re.fullmatch(pattern,expression)
                if match:
                    result=value(match) if callable(value) else value
                    return int(isinstance(result,(int,float)) and result>1)
            return 1
        component += [(r"(?:Location\.GetOwner|Player|Scope\.GetCountry)\.MakeScope\.ScriptValue\('sol_substitute_\w+_engel_display'\)",1),
                      (r"((?:Location\.GetOwner|Player|Scope\.GetCountry)\.MakeScope)\.ScriptValue\('sol_substitute_\w+_components_ready'\)",component_ready)]
        mocks=component+original
        from gen_sol_lshud import four_section_module
        pp=four_section_module().purchasing_power_preview_values()
        mocks=[(r"(?:Location|Player)\.MakeScope\.ScriptValue\('(sol_pp_\w+)'\)",lambda m:pp.get(m[1],0))]+list(mocks)
        binding.LANG = language
        log = []
        if language not in self.localizations:
            self.localizations[language] = Loc()
        ev = Evaluator(mocks, self.localizations[language], log)
        return Engine(Expander(self.db, log), ev, ev.loc, self.formats, self.icons, 1), log

    def goods_engine(self, good='wine', ratio=None, language='simp_chinese', overrides=()):
        eng, _ = self.engine([], language)
        return self.engine(list(overrides) + scenarios.goods_tooltip(good, ratio, eng.loc), language)

    def cell(self, eng, good='cloth', scope='Location.GetMarket.MakeScope'):
        variable_map = 'sol_market_consumes' if scope.startswith('Location.') else 'gls_country_consumes'
        source = '\n'.join(_good_cell('', good, _consumed_expr(variable_map, good, scope), scope,
                                      group='basic_clothing' if good == 'cloth' else None))
        node = parse(source)[0]
        return eng.ex.build(node.key, node.value, {}, '<goods cell>', 0)

    def test_gui_lexer_rejects_invalid_escapes(self):
        for escape in ('\\n', '\\t', '\\q'):
            with self.subTest(escape=escape):
                with self.assertRaisesRegex(ValueError, 'invalid quoted-string escape'):
                    parse(f'widget = {{ tooltip = "first{escape}second" }}', 'bad.gui')
        parse(r'widget = { tooltip = "escaped quote: \"; escaped slash: \\" }')
        parse('# comment with "ignored\\n"\nwidget = { tooltip = "valid" }')

    def test_all_memberships_and_compat_extras(self):
        expected = []
        with (ROOT / 'data/goods_weights.csv').open(encoding='utf-8-sig', newline='') as handle:
            expected = [(r['group'], r['good']) for r in csv.DictReader(handle)]
        source = render_goods_vbox(CORE + ['victuals', 'aromatics'], 'sol_market_consumes',
                                   'Location.GetMarket.MakeScope', '')
        nodes = parse(source)
        actual = []

        def visit(items, group=None):
            for node in items:
                if not node.is_block():
                    continue
                current = group
                if node.key == 'sol_group_row':
                    label = next(n for n in node.value if n.key == 'blockoverride:sol_group_label')
                    current = next(n.value for n in label.value if n.key == 'text').removeprefix('SOL_SUBGROUP_').lower()
                for child in node.value:
                    if child.key == 'tooltipwidget' and current:
                        prefix = f'sol_l2_local_{current}_'
                        self.assertTrue(child.value[0].key.startswith(prefix))
                        actual.append((current, child.value[0].key.removeprefix(prefix)))
                    elif child.key == 'tooltip' and current == 'ungrouped':
                        actual.append((current, child.value))
                visit(node.value, current)

        visit(nodes)
        self.assertCountEqual(actual, expected + [('ungrouped', 'victuals'), ('ungrouped', 'aromatics')])

    def test_l2_bilingual_geometry(self):
        """Expand each distinct shipped hook, including both compatibility catalogs."""
        from copy import copy
        from test_sol_ui_f_route import load_spec

        scale = load_spec()["l2"]
        base = ROOT / 'src/stable/in_game/gui'
        for filename in ('SOL_l2_headers.gui', 'SOL_substitution_tooltips.gui', 'SOL_engel_tooltips.gui',
                         'SOL_formula_tooltips.gui'):
            expected = (base / filename).read_bytes()
            self.assertEqual((ROOT/'src/sol_standalone/in_game/gui'/filename).read_bytes(), expected)
            self.assertFalse((ROOT/'src/sol_mnt_compatibility_submod/in_game/gui'/filename).exists())
        for target, workshop in (('stable', None), ('sol_pp_compatibility_submod', '3613232232'),
                                 ('sol_jtg_compatibility_submod', '3785316314')):
            directory = ROOT / 'src' / target / 'in_game/gui'
            db = copy(self.db)
            db.types, db.type_base, db.templates = db.types.copy(), db.type_base.copy(), db.templates.copy()
            for filename in ('SOL_l2_headers.gui', 'SOL_substitution_tooltips.gui', 'SOL_engel_tooltips.gui'):
                path = directory / filename
                db._register(parse(path.read_text('utf-8-sig'), str(path), dict(db.consts)))
            hooks = {}
            for filename in ('SOL_lshud.gui', 'SOL_map_tooltips.gui', 'SOL_location_detail.gui',
                             'SOL_location_detail_goods.gui', 'zz_SOL_economy_local.gui' if workshop else 'SOL_economy_local.gui'):
                path = directory / filename
                source = (path if path.exists() else base / filename).read_text('utf-8-sig')
                hooks.update(re.findall(r'tooltipwidget = \{ (sol_(?:l2|calc|engel)_\w+) = \{ using = (\w+)', source))
            self.assertEqual(sum(k.startswith('sol_calc_') for k in hooks), 19)
            self.assertEqual(sum(k.startswith('sol_engel_') for k in hooks), 12)
            self.assertEqual(sum(k.startswith('sol_l2_') for k in hooks),
                             3 * {None: 67, '3613232232': 66, '3785316314': 105}[workshop])
            goods = sorted({v.removeprefix('sol_l2_header_') for v in hooks.values() if v.startswith('sol_l2_header_')})
            self.assertGreaterEqual(len(goods), 56)
            for language in ('english', 'simp_chinese'):
                en = language == 'english'
                original, _ = self.engine([], language)
                loc = copy(original.loc)
                loc.d = loc.d.copy()
                if workshop:
                    # Use the English fallback where the upstream mod has no Chinese name.
                    for root, lang in ((ROOT/'.eu5-base/reference_mods'/workshop, 'english'),
                                       (ROOT/'.eu5-base/reference_mods'/workshop, language),
                                       (ROOT/'src'/target, language)):
                        for path in (root/'main_menu/localization'/lang).rglob('*.yml'):
                            for line in path.read_text('utf-8-sig').splitlines():
                                match = Loc.LINE_RE.match(line)
                                if match:
                                    loc.d[match[1]] = match[2]
                rows = [{'__type__': 'Scope', 'GetGoods': {
                    '__type__': 'Goods', 'MakeScope': g, 'GetIcon': f'@{g}!', 'GetNameWithNoTooltip': loc.d[g],
                }} for g in goods]
                mocks = [
                    (r'Location.GetMarket.GetNameWithNoTooltip', 'Vienna Market' if en else '维也纳市场'),
                    (r'Location.GetNameWithNoTooltip', 'Vienna' if en else '维也纳'),
                    (r'(?:Player|Scope.GetCountry).GetNameWithNoTooltip', 'Austria' if en else '奥地利'),
                    (r'Player.MakeScope.GetList\(.*\)', rows),
                    (r".*GetVariableFromVariableMap\('sol_engel_\w+_shares',.*", 1),
                    (r".*GetVariableFromVariableMap\(.*\).GetValue", 1234567.89),
                    (r"GetVariableFromGlobalVariableMap\('sol_market_substitute_weight_.*GetValue", 1.25),
                    (r"GetVariableFromGlobalVariableMap\(.*GetValue", 1),
                    (r'.*\.IsSet', True),
                    (r"GetGlobalVariable\('sol_ls_rank_count.*GetValue", 971),
                    (r".*GetVariable\('sol_ls_rank.*GetValue", 12),
                    (r".*GetVariable\('sol_ls_percentile.*GetValue", .9887),
                    (r'.*GetVariable\(.*\).GetValue', 1.125),
                    (r".*ScriptValue\('sol_substitute_status_display'\)", 2),
                    (r".*ScriptValue\('sol_substitute_\w+_display'\)", 12.35),
                    (r".*ScriptValue\('.*_share_display'\)", 1),
                    (r".*ScriptValue\('.*_liquid_display'\)", 38.5),
                    (r".*ScriptValue\('.*'\)", 1.125),
                    (r"Localize\('([^']+)'\)", lambda m: loc.d[m[1]]),
                    (r'PdxGuiWidget.GetIndexInParent', 0),
                    (r'ExtraTooltipInfo.GetUIAction', {'__type__': 'UIAction'}),
                    (r'UIAction.HasAnyClickModifierAvailable', False),
                ] + scenarios.COMMON
                log = []
                eng = Engine(Expander(db, log), Evaluator(mocks, loc, log), loc, self.formats, self.icons, 1)
                for name, header in hooks.items():
                    family = {'l2': 'substitution', 'calc': 'formula', 'engel': 'engel'}[name.split('_')[1]]
                    spec, = parse(f'{name} = {{ using = {header} }}')
                    card = eng.ex.build(name, spec.value, {})
                    w, h = eng.measure(card, None)['hint']
                    eng.place(card, 0, 0, w, h)
                    try:
                        assert_l2_layout(self, eng, card, scale[family]['width'])
                        if name == 'sol_calc_local_nobles':
                            self.assertTrue(any('38.50 × 12 = 462.00' in (eng.text_of(e) or '')
                                                for e in visible_walk(eng, card) if e.kind == 'textbox'))
                        if name == 'sol_calc_hud_rank_total':
                            self.assertIn('(971 − 12) / (971 − 1) = 98.87%',
                                          [eng.text_of(e) for e in visible_walk(eng, card) if e.kind == 'textbox'])
                        self.assertFalse(log, log[:3])
                        self.assertFalse(eng.missing_localizations, eng.missing_localizations)
                    except AssertionError as exc:
                        self.fail(f'{target} {language} {name}: {exc}')

    def test_seven_market_price_intervals_are_summary_only(self):
        intervals = ("p < 0.4×", "0.4 ≤ p < 0.65×", "0.65 ≤ p < 0.85×", "0.85 ≤ p ≤ 1.3×",
                     "1.3 < p ≤ 1.7×", "1.7 < p ≤ 2.3×", "p > 2.3×")
        for lang, price in (("english", "price"), ("simp_chinese", "现价")):
            for weight, band in zip((2, 1.5, 1.25, 1, .75, .5, .25), intervals):
                with self.subTest(language=lang, weight=weight):
                    eng, log = self.engine([
                        (r"Location.GetMarket.GetNameWithNoTooltip", "Vienna Market" if lang == "english" else "维也纳市场"),
                        (r"GetVariableFromGlobalVariableMap\('sol_market_substitute_weight_\w+',.*\)\.IsSet", True),
                        (r"GetVariableFromGlobalVariableMap\('sol_market_substitute_weight_\w+',.*\)\.GetValue", weight),
                        (r"PdxGuiWidget.GetIndexInParent", 0),
                        (r"ExtraTooltipInfo.GetUIAction", {"__type__": "UIAction"}),
                        (r"UIAction.HasAnyClickModifierAvailable", False),
                    ] + scenarios.substitution_mocks("Location.GetOwner.MakeScope", 2) + scenarios.tooltip(), lang)
                    tip = eng.ex.build_lazy(self.cell(eng, scope="Location.GetMarket.MakeScope").tooltipwidget)
                    w, h = eng.measure(tip, None)["hint"]
                    eng.place(tip, 0, 0, w, h)
                    self.assertEqual(w, 380)
                    assert_l2_layout(self, eng, tip, 380)
                    text = [eng.text_of(e) for e in walk(tip) if e.kind == "textbox" and e.w and e.h]
                    self.assertEqual([s for s in text if s and s.startswith("(")], ["(" + band.replace("p", price) + ")"])
                    # Market weights still use 1 as their only neutral value.
                    prices = [e for e in visible_walk(eng, tip) if e.kind == 'textbox'
                              and 'sol_market_substitute_weight_cloth' in str(e.get('raw_text'))
                              and eng.text_of(e) == f'{weight:.2f}']
                    color = '#color_red' if weight < 1 else '#color_green' if weight > 1 else '#high'
                    self.assertEqual([e.get('default_format') for e in prices], [color, color])
                    self.assertFalse(log, log)

    def test_hover_context_and_missing_market(self):
        for language in ('simp_chinese', 'english'):
            for scope in ('Player.MakeScope', 'Location.GetMarket.MakeScope'):
                local = scope.startswith('Location')
                for status, priced in ((2, True), (2, False), (1, True), (0, True)):
                    with self.subTest(language=language, scope=scope, status=status, priced=priced):
                        country = 'Location.GetOwner.MakeScope' if local else scope
                        eng, log = self.engine([
                            (r"Location.GetMarket.GetNameWithNoTooltip",
                             "Vienna Market" if language == "english" else "维也纳市场"),
                            (r"GetVariableFromGlobalVariableMap\('sol_market_substitute_weight_\w+',.*\)\.IsSet", priced),
                            (r"GetVariableFromGlobalVariableMap\('sol_market_substitute_weight_\w+',.*\)\.GetValue", .5),
                            (r"PdxGuiWidget.GetIndexInParent", 0),
                            (r"ExtraTooltipInfo.GetUIAction", {"__type__": "UIAction"}),
                            (r"UIAction.HasAnyClickModifierAvailable", False),
                        ] + scenarios.substitution_mocks(country, status)
                          + (scenarios.tooltip() if local else scenarios.country_economy()), language)
                        tip = eng.ex.build_lazy(self.cell(eng, scope=scope).tooltipwidget)
                        w, h = eng.measure(tip, None)['hint']
                        eng.place(tip, 0, 0, w, h)
                        self.assertEqual(w, 380)
                        assert_l2_layout(self, eng, tip, 380)
                        rows = [e for e in walk(tip) if e.kind == 'textbox' and e.w and e.h and eng.text_of(e)]
                        text = [eng.text_of(e) for e in rows]
                        self.assertEqual(text.count(eng.loc.get('SOL_L2_CURRENT')), 1)
                        self.assertEqual(eng.loc.get('SOL_L2_WEIGHT') in text, local)
                        self.assertIn("Required (Clothing)" if language == "english" else "必需（基本衣物）", text)
                        market = "Vienna Market Price Weight" if language == "english" else "维也纳市场 价格权重"
                        self.assertEqual(market in text, local)
                        self.assertEqual('0.50' in text, local and priced)
                        self.assertEqual(text.count(eng.loc.get('SOL_L2_BAND_5')), int(local and priced))
                        if local and not priced:
                            self.assertIn(eng.loc.get('SOL_L2_PENDING'), text)
                        if status == 2:
                            self.assertIn('0.88×', ' '.join(text))
                        else:
                            self.assertFalse(any(t.endswith('×') for t in text))
                            self.assertIn(eng.loc.get('SOL_L2_HINT' if status else 'SOL_L2_STOP'), text)
                        for row in rows:
                            left, _, right, _ = eng.margins(row)
                            rich = eng.richtext(row, row.w-left-right if row.get('multiline') == 'yes' else None)
                            self.assertLessEqual(rich.width, row.w-left-right+1, eng.text_of(row))
                        self.assertFalse(log, log)

    def test_unused_comparison_row_pixels(self):
        # Render the same neutral local row in both states. The gold label
        # must stay intact even at the exact height of the strike.
        for consumed in (True, False):
            eng, log = self.engine([
                (r"GetVariableFromGlobalVariableMap\('sol_market_consumes_cloth',.*\)\.GetValue", int(consumed)),
                (r"GetVariableFromGlobalVariableMap\('sol_market_substitute_weight_cloth',.*\)\.IsSet", True),
                (r"GetVariableFromGlobalVariableMap\('sol_market_substitute_weight_cloth',.*\)\.GetValue", 1),
                (r"Location.GetOwner.MakeScope.ScriptValue\('sol_substitute_cloth_display'\)", 1),
                (r"PdxGuiWidget.GetIndexInParent", 0),
            ] + scenarios.substitution_mocks('Location.GetOwner.MakeScope') + scenarios.tooltip(), 'english')
            spec = parse('sol_l2_local_row_cloth = { blockoverride "l2_focus_cloth" { sol_l2_current = {} } }')[0]
            row = eng.ex.build(spec.key, spec.value, {})
            eng.measure(row, None)
            eng.place(row, 0, 0, 358, 22)
            im = Image.new('RGBA', (358, 22), (24, 27, 27, 255))
            eng.render(row, im)
            self.assertFalse(log, log)
            if consumed:
                bright = im
                continue
            tag = next(c for c in row.children if c.typename == 'sol_l2_current')
            left, right = round(tag.x), round(tag.x + tag.w)
            backing = tag.children[0]
            label = (left, round(backing.y), right, round(backing.y + backing.h))
            self.assertEqual(im.crop(label), bright.crop(label))
            for x in (*range(6, left), *range(right, 352)):
                self.assertGreater(min(im.getpixel((x, 10))[:3]), 120)
            # Compare peak brightness outside the strike for icon, name,
            # price and multiplier (including the inline equal sign).
            for start, end in ((10, 28), (31, 161), (221, 265), (268, 348)):
                box = (start, 0, end, 10)
                peak = bright.crop(box).convert('L').getextrema()[1]
                self.assertGreater(peak, 100)
                self.assertLess(im.crop(box).convert('L').getextrema()[1], peak * .6)

    def test_supply_dimming_and_substitution_markers(self):
        for consumed in (True, False):
            eng, log = self.engine([
                (r"GetVariableFromGlobalVariableMap\('sol_market_consumes_cloth',.*\)\.GetValue", int(consumed))
            ] + scenarios.tooltip())
            cell = self.cell(eng)
            icons = [e for e in cell.children if e.kind == 'icon' and eng.visible(e)]
            self.assertEqual(len(icons), 1)
            self.assertEqual(float(icons[0].props.get('alpha', 1)), 1 if consumed else .3)
            eng.measure(cell, None)
            eng.place(cell, 0, 0, COMPACT.icon, COMPACT.cell_h)
            img = Image.new('RGBA', (COMPACT.icon, COMPACT.cell_h), (0, 0, 0, 255))
            eng.render(cell, img)
            brightness = sum(ImageStat.Stat(img.crop((0, 0, COMPACT.icon, COMPACT.icon)).convert('RGB')).mean)
            if consumed:
                bright = brightness
            else:
                self.assertLess(brightness, bright * .6)
            markers = [eng.text_of(e) for e in cell.children if e.kind == 'textbox' and eng.visible(e)]
            self.assertEqual(markers, ['@price_stable!'])
            self.assertFalse(log)
        # Compatibility-only goods remain neutral and have no substitution marker.
        eng, log = self.engine(scenarios.tooltip())
        extra = self.cell(eng, 'victuals')
        self.assertFalse([e for e in extra.children if e.kind == 'textbox'])
        self.assertEqual(extra.props['tooltip'], 'victuals')
        self.assertFalse(log)

    def test_marker_ink_stays_inside_both_cell_sizes(self):
        from dataclasses import replace
        self.assertEqual(DETAIL, replace(COMPACT, detail=True))
        # Draw on a larger canvas so a cropped cell cannot hide overhanging ink.
        for layout in (COMPACT, DETAIL):
            for icon in SUBSTITUTION_LEVEL_ICONS:
                with self.subTest(width=layout.icon, icon=icon):
                    eng, log = self.engine(scenarios.tooltip())
                    source = _good_cell('', 'cloth', 'yes', 'Location.GetMarket.MakeScope',
                                        group='basic_clothing', layout=layout)
                    node = parse('\n'.join(source))[0]
                    cell = eng.ex.build(node.key, node.value, {}, '<marker>', 0)
                    marker = next(c for c in cell.children if c.get('raw_text') == f'@{icon}!')
                    marker.props.pop('visible')
                    eng.measure(marker, None)
                    w, h = layout.icon, layout.arrow_h
                    eng.place(marker, 6, 6, w, h)
                    image = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 255))
                    eng.render(marker, image)
                    ink = image.convert('RGB').getbbox()
                    self.assertIsNotNone(ink)
                    left, top, right, bottom = ink
                    self.assertGreaterEqual(right - left, 8)
                    self.assertGreaterEqual(min(left, top, w + 12 - right, h + 12 - bottom), 6)
                    self.assertFalse(log, log)

    def test_seven_substitution_levels_in_grid_and_hover(self):
        cases = (
            (0, 'arrow_malus_tier_3'), (.12499, 'arrow_malus_tier_3'),
            (.125, 'arrow_malus_tier_2'), (.24999, 'arrow_malus_tier_2'),
            (.25, 'arrow_malus_tier_1'), (.49999, 'arrow_malus_tier_1'),
            (.5, 'price_stable'), (.75, 'price_stable'), (1, 'price_stable'),
            (1.35, 'price_stable'), (1.5, 'price_stable'), (2, 'price_stable'),
            (2.00001, 'arrow_bonus_tier_1'), (4, 'arrow_bonus_tier_1'),
            (4.00001, 'arrow_bonus_tier_2'), (8, 'arrow_bonus_tier_2'),
            (8.00001, 'arrow_bonus_tier_3'), (10, 'arrow_bonus_tier_3'),
        )
        seen = set()
        for context, scope, country, scenario in (
            ('local', 'Location.GetMarket.MakeScope', 'Location.GetOwner.MakeScope', scenarios.tooltip),
            ('hud', 'Player.MakeScope', 'Player.MakeScope', scenarios.country_economy),
            ('map', 'Scope.GetCountry.MakeScope', 'Scope.GetCountry.MakeScope', scenarios.country_economy),
        ):
            mocks = [
                (r"Location.GetMarket.GetNameWithNoTooltip", "Vienna Market"),
                (r"GetVariableFromGlobalVariableMap\('sol_market_substitute_weight_\w+',.*\)\.IsSet", True),
                (r"GetVariableFromGlobalVariableMap\('sol_market_substitute_weight_\w+',.*\)\.GetValue", .75),
                (r"GetVariableFromGlobalVariableMap\('gls_country_consumes_\w+',.*\)\.IsSet", True),
                (r"GetVariableFromGlobalVariableMap\('gls_country_consumes_\w+',.*\)\.GetValue", 1),
                (r"PdxGuiWidget.GetIndexInParent", 0),
                (r"ExtraTooltipInfo.GetUIAction", {"__type__": "UIAction"}),
                (r"UIAction.HasAnyClickModifierAvailable", False),
            ] + scenarios.substitution_mocks(country) + scenario()
            for value, expected in cases:
                with self.subTest(scope=scope, value=value):
                    eng, log = self.engine([
                        (re.escape(country) + r"\.ScriptValue\('sol_substitute_cloth_display'\)", value),
                    ] + mocks)
                    cell = self.cell(eng, scope=scope)
                    eng.measure(cell, None)
                    eng.place(cell, 0, 0, COMPACT.icon, COMPACT.cell_h)
                    markers = [e for e in cell.children if e.kind == 'textbox' and eng.visible(e)]
                    self.assertEqual([eng.text_of(e) for e in markers], [f'@{expected}!'])
                    marker = markers[0]
                    good = next(e for e in cell.children if e.kind == 'icon' and eng.visible(e))
                    self.assertGreaterEqual(marker.y, good.y + good.h)
                    self.assertEqual(marker.x + marker.w / 2, good.x + good.w / 2)
                    self.assertLessEqual(marker.y + marker.h, cell.h)
                    neutral = expected == 'price_stable'
                    self.assertEqual(int(marker.props["fontsize"]), 12 if neutral else 16)
                    self.assertEqual(float(marker.props["alpha"]), .28 if neutral else 1)
                    tints = [e for e in cell.children if e.kind == 'widget' and eng.visible(e)]
                    if neutral:
                        self.assertEqual(tints, [])
                        expected_format = '#high'
                    else:
                        self.assertEqual(len(tints), 1)
                        color = 'red' if value < .5 else 'light_green'
                        expected_format = '#color_red' if value < .5 else '#color_green'
                        self.assertTrue(tints[0].backgrounds[0]['texture'].endswith('/' + color + '.dds'))
                        self.assertEqual(float(tints[0].backgrounds[0]['alpha']), .18)
                    preview = Image.new('RGBA', (COMPACT.icon, COMPACT.cell_h), (0, 0, 0, 255))
                    eng.render(marker, preview)
                    ink = preview.crop((0, COMPACT.icon, COMPACT.icon, COMPACT.cell_h)).convert('RGB').getbbox()
                    self.assertIsNotNone(ink)
                    self.assertGreaterEqual(ink[2] - ink[0], 8)
                    # Both the summary and the comparison row must use the unrounded
                    # multiplier, even when the printed value rounds to a boundary.
                    tip = eng.ex.build_lazy(cell.tooltipwidget)
                    w, h = eng.measure(tip, None)['hint']
                    eng.place(tip, 0, 0, w, h)
                    values = [e for e in visible_walk(eng, tip) if e.typename == f'sol_l2_{context}_value_cloth']
                    self.assertEqual(len(values), 2)
                    for field in values:
                        labels = [(eng.text_of(e).split()[0], e.get('default_format'))
                                  for e in visible_walk(eng, field) if e.kind == 'textbox']
                        self.assertEqual(labels, [(f'@{expected}!', expected_format)])
                    seen.add(expected)
                    self.assertFalse(log, log)
            for status in (0, 1):
                eng, log = self.engine([
                    (re.escape(country) + r"\.ScriptValue\('sol_substitute_status_display'\)", status),
                ] + mocks)
                cell = self.cell(eng, scope=scope)
                self.assertFalse([e for e in cell.children if e.kind in ("textbox", "widget") and eng.visible(e)])
                self.assertFalse(log, log)
        self.assertEqual(seen, set(SUBSTITUTION_LEVEL_ICONS))

    def test_no_explanatory_text_in_goods_block(self):
        # Player-facing rule: no summary/legend lines above the groups and no
        # explanatory notes in each good's hover, on every surface.
        for scope in ('Player.MakeScope', 'Location.GetMarket.MakeScope'):
            source = render_goods_vbox(['cloth'], 'gls_country_consumes', scope, '')
            for key in ('SOL_SUB_SUMMARY', 'SOL_SUB_LEGEND', 'SOL_SUB_SCOPE_NOTE'):
                self.assertNotIn(key, source)

    def test_snapshot_bindings_are_read_only_and_country_rows_are_player_scoped(self):
        files = ('SOL_economy_local.gui', 'SOL_engel_tooltips.gui', 'SOL_lshud.gui',
                 'SOL_map_tooltips.gui')
        targets = ('stable', 'sol_standalone', 'sol_pp_compatibility_submod',
                   'sol_mnt_compatibility_submod', 'sol_jtg_compatibility_submod')
        for target in targets:
            root = ROOT / 'src' / target / 'in_game/gui'
            for name in files:
                candidates = (root / ('zz_' + name), root / name, ROOT / 'src/stable/in_game/gui' / name)
                text = next(p for p in candidates if p.exists()).read_text(encoding='utf-8-sig')
                self.assertNotRegex(text, r'GetScriptedGui|\.Execute\(|ShowScriptedEffect')
                scopes = re.findall(r"([\w.]+)\.ScriptValue\('sol_(?:pp|engel)_", text)
                expected = {'Player.MakeScope', 'Location.MakeScope'}
                self.assertLessEqual(set(scopes), expected, (target, name))
                if name == 'SOL_map_tooltips.gui':
                    self.assertFalse(scopes)
                else:
                    self.assertTrue(scopes, (target, name))

    def test_country_goods_marker_must_be_unique(self):
        for count in (0, 2):
            with self.subTest(count=count), self.assertRaisesRegex(ValueError, "one goods section marker"):
                replace_goods_vbox((COUNTRY_GOODS_MARKER + '\nvbox = {}\n') * count,
                                   COUNTRY_GOODS_MARKER, [], 'gls_country_consumes', 'Player.MakeScope')

    def test_tier_banners_and_section_titles(self):
        for target in ('stable', 'sol_standalone', 'sol_pp_compatibility_submod', 'sol_jtg_compatibility_submod'):
            root = ROOT / 'src' / target / 'in_game/gui'
            local, = root.glob('*SOL_economy_local.gui')
            for path in (local, root / 'SOL_lshud.gui', root / 'SOL_map_tooltips.gui'):
                with self.subTest(path=path):
                    source = path.read_text(encoding='utf-8-sig')
                    self.assertNotIn('SOL_GUI_SECTION_COUNTRY_GOODS', source)
                    self.assertEqual(source.count('SOL_GUI_SECTION_LOCAL_GOODS'), int(path == local))
                    self.assertEqual(source.count(COUNTRY_GOODS_MARKER), int(path != local))
                    if path != local:
                        self.assertRegex(source, re.escape(COUNTRY_GOODS_MARKER) + r'\s+vbox = \{')
                    labels = re.findall(r'text_single = \{ position = \{ 32 0 \} size = \{ 460 24 \} autoresize = no '
                                        r'using = Font_Type_Headers fontsize = 15 .*?'
                                        r'default_format = "#sol_tier_(\w+)" text = "SOL_SUBTIER_(\w+)"', source)
                    self.assertEqual(labels, [('need', 'REQUIRED'), ('daily', 'DAILY'), ('luxury', 'LUXURY')])
                    bands = re.findall(r'widget = \{ name = "sol_tier_(\w+)" size = \{ 500 24 \}[^\n]*\s+'
                                       r'background = \{ using = tooltip_table_field_texture alpha = 0\.5 \}', source)
                    self.assertEqual(bands, ['required', 'daily', 'luxury'])
                    self.assertNotRegex(source, r'size = \{ 4 22 \} texture = "gfx/interface/sol_proto/bar_engel_')
                    self.assertEqual(re.findall(r'position = \{ 0 23 \} size = \{ 500 1 \} '
                                                r'texture = "gfx/interface/sol_proto/bar_engel_(\w+)\.dds" alpha = 0\.45', source),
                                     ['need', 'daily', 'luxury'])
                    self.assertEqual(re.findall(r'position = \{ 8 3 \} size = \{ 18 18 \} '
                                                r'texture = "gfx/interface/sol_proto/tier_(\w+)\.dds" texture_density = 2', source),
                                     ['need', 'daily', 'lux'])

    def test_supply_is_shown_by_icons_only(self):
        for target in ('stable', 'sol_standalone', 'sol_pp_compatibility_submod', 'sol_jtg_compatibility_submod'):
            root = ROOT / 'src' / target / 'in_game/gui'
            local, = root.glob('*SOL_economy_local.gui')
            for path in (local, root / 'SOL_lshud.gui', root / 'SOL_map_tooltips.gui'):
                with self.subTest(path=path):
                    source = path.read_text(encoding='utf-8-sig')
                    self.assertNotRegex(source, r'sol_group_(count|progress)|Add_int32\(|Select_int32\(')
                    self.assertNotIn('SOL_F_GOODS_SUPPLY_NOTE', source)
                    size = '114 18'
                    self.assertEqual(source.count(f'blockoverride "sol_group_label" {{ size = {{ {size} }}'), 20)
                    self.assertEqual(source.count('alpha = "0.3" visible = "[Not(GreaterThan_CFixedPoint('),
                                     source.count('tooltipwidget = { sol_l2_'))

    def test_tooltip_text_block_outside_tooltip_is_flagged(self):
        # Prove that the original misuse is caught by the renderer, while a real
        # location tooltip continues to supply the tint context.
        bad = parse('textbox = { using = tooltip_text_block_template max_width = 500 text = "SOL_L2_FACTOR" }')[0]
        eng, log = self.engine([])
        eng.measure(eng.ex.build(bad.key, bad.value, {}, '<bad panel note>', 0), 500)
        self.assertIn('ExtraTooltipInfo.GetTintColor', log)
        eng, log = self.engine(scenarios.tooltip())
        eng.measure(eng.ex.build(bad.key, bad.value, {}, '<tooltip note>', 0), 500)
        self.assertFalse(log, log)

    def test_shipped_tooltip_layouts(self):
        for target in ('stable', 'sol_standalone', 'sol_pp_compatibility_submod', 'sol_jtg_compatibility_submod'):
            compat = 'compatibility' in target
            path = ROOT / 'src' / target / 'in_game/gui' / ('zz_SOL_economy_local.gui' if compat else 'SOL_economy_local.gui')
            from copy import copy
            # Load both same-path overrides before expanding the parent grid.
            self.db = copy(type(self).db)
            self.db.types = self.db.types.copy()
            self.db.type_base = self.db.type_base.copy()
            self.db.templates = self.db.templates.copy()
            for src in (path.with_name("SOL_l2_headers.gui"), path.with_name("SOL_substitution_tooltips.gui"), path):
                self.db._register(parse(src.read_text(encoding='utf-8-sig'), str(src), dict(self.db.consts)))
            for language in ('simp_chinese', 'english'):
                with self.subTest(target=target, language=language):
                    eng, log = self.engine(scenarios.tooltip(), language)
                    node = next(n for n in self.db.templates['StandardofLiving_tooltip'] if n.is_block())
                    element = eng.ex.build(node.key, node.value, {}, str(path), 0)
                    width, height = eng.measure(element, None)['hint']
                    eng.place(element, 0, 0, width, height)
                    self.assertAlmostEqual(width, GOODS_CONTENT_W + 20, delta=1)
                    self.assertLessEqual(height, 1000)
                    for child in walk(element):
                        if child.w > 0 and eng.visible(child):
                            self.assertGreaterEqual(child.x, -1, child.kind)
                            self.assertLessEqual(child.x + child.w, width + 1, child.kind)
                    # Every group keeps all memberships, wrapping at six cells.
                    row_heights = {}
                    for card in (c for c in walk(element) if c.typename == 'sol_group_row'):
                        self.assertEqual(card.h, row_heights.setdefault(card.y, card.h))
                        self.assertFalse(any(c.kind == 'progressbar' for c in walk(card)))
                        header = card.children[0]
                        self.assertEqual([label.w for label in header.children], [114])
                        cells = [c for c in walk(card) if c.tooltipwidget and c.tooltipwidget[0].startswith('sol_l2_')]
                        self.assertEqual(min(c.y for c in cells), card.y + 21)
                        self.assertEqual((card.y + card.h - max(c.y + c.h for c in cells)) % 37, 2)
                        for cell in cells:
                            self.assertEqual((cell.w, cell.h), (18, 36))
                            self.assertGreaterEqual(cell.x, card.x + 4)
                            self.assertLessEqual(cell.x + cell.w, card.x + 118)
                        for a, b in zip(cells, cells[1:]):
                            self.assertTrue(a.x + a.w < b.x or a.y + a.h < b.y)
                    self.assertEqual(len(row_heights), 6)
                    left = next(c.x for c in walk(element) if c.typename == 'sol_group_row')
                    for y, count in zip(row_heights, (4, 1, 4, 3, 4, 4)):
                        starts = [c.x for c in walk(element) if c.typename == 'sol_group_row' and c.y == y]
                        self.assertEqual(starts, [left + i * 126 for i in range(count)])
                    if compat:
                        from sol_goods_order import GROUP_MEMBERS
                        from sol_substitution_profile import load_jtg_profile
                        if target == 'sol_jtg_compatibility_submod':
                            expected_groups = load_jtg_profile().groups
                        else:
                            expected_groups = {g: [v for v in members if v != 'lumber'] for g, members in GROUP_MEMBERS.items()}
                            expected_groups['luxury_goods'].append('silk')
                        cards = [c for c in walk(element) if c.kind == 'vbox' and c.props.get('size', [None])[0] == str(COMPACT.card_w)
                                 and any(e.tooltipwidget and e.tooltipwidget[0].startswith('sol_l2_') for e in walk(c))]
                        self.assertEqual(len(cards), 20)
                        seen = set()
                        for card in cards:
                            cells = [c for c in walk(card) if c.tooltipwidget and c.tooltipwidget[0].startswith('sol_l2_')]
                            names = [c.tooltipwidget[1][0].value.removeprefix("sol_l2_header_") for c in cells]
                            seen.update(names)
                            label = card.children[0].children[0].props['text']
                            expected = expected_groups[label.removeprefix('SOL_SUBGROUP_').lower()]
                            self.assertEqual(names, list(expected))
                            rows = {}
                            for cell in cells:
                                rows.setdefault(round(cell.y, 1), []).append(cell)
                            self.assertEqual(len(rows), (len(expected) + 5) // 6)
                            self.assertTrue(all(len(row) <= 6 for row in rows.values()))
                            for cell in cells:
                                self.assertLessEqual(cell.y + cell.h, card.y + card.h + 1)
                        self.assertEqual(seen, {g for members in expected_groups.values() for g in members})
                        continue
                    cards = [c for c in walk(element) if c.kind == 'vbox' and c.props.get('size') == [str(COMPACT.card_w), str(COMPACT.card_h)]]
                    self.assertGreaterEqual(len(cards), 20)
                    for card in cards:
                        cells = [c for c in walk(card) if c.tooltipwidget and c.tooltipwidget[0].startswith('sol_l2_')]
                        self.assertLessEqual(len(cells), 6)
                        self.assertEqual(len({round(c.y, 1) for c in cells}), 1)
                    image = Image.new('RGBA', (int(width), int(height)), (40, 52, 46, 255))
                    eng.render(element, image)
                    if self.out:
                        image.save(self.out / f'{target}_{language}.png')
                    self.assertFalse(log, log)

    def test_single_estate_column_and_scroll_bounds(self):
        for target in ('stable', 'sol_standalone', 'sol_pp_compatibility_submod', 'sol_jtg_compatibility_submod'):
            gui_root = ROOT / 'src' / target / 'in_game/gui'
            path, = gui_root.glob('*economy_local.gui')
            template = parse(path.read_text(encoding='utf-8-sig'))[0]
            for tribes in (False, True):
                with self.subTest(target=target, tribes=tribes):
                    eng, log = self.engine([
                        (r"Location\.GetOwner\.GetGovernment\.GetEstateFromKey\('tribes_estate'\)\.ExistsForCountry", tribes)
                    ] + scenarios.tooltip())
                    node = next(n for n in template.value if n.is_block())
                    root = eng.ex.build(node.key, node.value, {}, str(path), node.line)
                    w, h = eng.measure(root, None)['hint']
                    limit = 1000
                    self.assertLessEqual(h + 24, limit)
                    eng.place(root, 0, 0, w, h)
                    items = list(visible_walk(eng, root))
                    bands = [x for x in items if x.props.get('name') in
                             ('sol_tier_required', 'sol_tier_daily', 'sol_tier_luxury')]
                    self.assertEqual([(b.w, b.h) for b in bands], [(500, 24)] * 3)
                    for band in bands[1:]:
                        bottom = max(c.y + c.h for c in items if c.typename == 'sol_group_row' and c.y < band.y)
                        self.assertEqual(band.y - bottom, 4)
                    scales = [x for x in items if x.props.get('name') == 'sol_balance_scale']
                    self.assertEqual(len(scales), 1)
                    rows = [x for x in items if str(x.props.get('name', '')).startswith('sol_balance_estate_row_')]
                    self.assertEqual(len(rows), 4 + tribes)
                    self.assertEqual({(r.x, r.w, r.h) for r in rows}, {(rows[0].x, 500, 32)})
                    self.assertTrue(all(a.y + a.h <= b.y for a, b in zip(rows, rows[1:])))
                    self.assertEqual(sum(x.kind == 'scrollarea' for x in items), int(target == 'sol_jtg_compatibility_submod'))
                    total = next(x for x in items if x.props.get('name') == 'sol_balance_total_row')
                    self.assertEqual((total.w, total.h), (500, 52))
                    self.assertEqual(total.x, bands[0].x)
                    self.assertEqual(rows[0].x, total.x)
                    for row in [total, *rows]:
                        track = next(c for c in walk(row) if c.props.get('name') == 'sol_balance_track')
                        ruler = scales[0]
                        for i, label in enumerate(ruler.children):
                            self.assertAlmostEqual(label.x + label.w / 2, track.x + track.w * i / 4, delta=.5)
                    for viewport in (x for x in items if x.kind == 'scrollarea'):
                        self.assertEqual((viewport.w, viewport.h), (516, 529))
                        cards = [c for c in walk(viewport) if c.typename == 'sol_group_row']
                        bottom = viewport.y + viewport.h
                        self.assertTrue(any(c.y >= bottom for c in cards))
                        self.assertFalse(any(c.y < bottom < c.y + c.h for c in cards))
                        self.assertTrue(all(c.x + c.w <= viewport.x + viewport.w - 16
                                            for c in walk(viewport) if c.typename == 'sol_group_row'))

    def test_detail_tabs_and_national_balance_geometry(self):
        from gen_sol_ui_infographic import vienna
        from gen_sol_ls_gui import balance_sections
        from gen_sol_lshud import four_section_module
        design = four_section_module()
        national = '\n'.join(balance_sections(0, design.POWER, 'gls_sol', design.W_POWER))
        node = next(n for n in parse(national) if n.is_block())

        def geometry(root):
            rows = [c for c in walk(root) if c.w and str(c.get('name', '')).startswith('sol_balance_')]
            total = rows[0]
            return [(c.get('name'), c.x - total.x, c.y - total.y, c.w, c.h) for c in rows
                    if c.get('name') in ('sol_balance_scale', 'sol_balance_track', 'sol_balance_total_row')
                    or c.get('name').startswith('sol_balance_estate_row_')]

        for lang, language in [('zh', 'simp_chinese'), ('en', 'english')]:
            for tab, height in [('living_standard', 459), ('purchasing_power', 396), ('substitution', 568)]:
                with self.subTest(language=language, tab=tab):
                    # The Vienna fixture supplies consumption values. The grid also
                    # checks whether each market entry exists before reading it.
                    mocks = vienna(scenarios, tab, lang) + [
                        (r"GetVariableFromGlobalVariableMap\('sol_market_consumes_\w+',Location\.GetMarket\.MakeScope\)\.IsSet", True),
                    ]
                    eng, log = self.engine(mocks, language)
                    panel = eng.ex.build('sol_location_detail_panel', [], {})
                    self.assertEqual(eng.measure(panel, None)['hint'], (520, height))
                    eng.place(panel, 0, 0, 520, height)
                    buttons = [c for c in walk(panel) if str(c.get('name', '')).startswith('detail_tab_')]
                    self.assertEqual(len(buttons), 3)
                    self.assertEqual((buttons[0].x, buttons[-1].x + buttons[-1].w), (10, 510))
                    for a, b in zip(buttons, buttons[1:]):
                        self.assertEqual(a.x + a.w + 1, b.x)
                    for button in buttons:
                        label, = [c for c in walk(button) if c.kind == 'textbox' and c.w]
                        self.assertLessEqual(eng.richtext(label).width, label.w)
                        self.assertLessEqual(label.x + label.w, button.x + button.w)
                    for parent in walk(panel):
                        for c in parent.children:
                            if c.w and c.h:
                                self.assertGreaterEqual(min(c.x - parent.x, c.y - parent.y,
                                                            parent.x + parent.w - c.x - c.w,
                                                            parent.y + parent.h - c.y - c.h), 0, c.typename)
                    if tab == 'purchasing_power':
                        hud, _ = self.engine(scenarios.country_economy(), language)
                        root = hud.ex.build(node.key, node.value, {}, '<national balances>', 0)
                        hud.place(root, 0, 0, *hud.measure(root, None)['hint'])
                        self.assertEqual(geometry(panel), geometry(root))
                    self.assertFalse(log, log[:3])

    def test_detail_goods_panel_bounds(self):
        from copy import copy
        for target, height in (('stable', 568), ('sol_standalone', 568),
                               ('sol_mnt_compatibility_submod', 568),
                               ('sol_pp_compatibility_submod', 591), ('sol_jtg_compatibility_submod', 654)):
            source = 'stable' if target == 'sol_mnt_compatibility_submod' else target
            path = ROOT / 'src' / source / 'in_game/gui/SOL_location_detail_goods.gui'
            self.db = copy(type(self).db)
            self.db.templates = self.db.templates.copy()
            self.db._register(parse(path.read_text(encoding='utf-8-sig'), str(path), dict(self.db.consts)))
            for language in ('simp_chinese', 'english'):
                with self.subTest(target=target, language=language):
                    eng, log = self.engine([
                        (r'LocationView\.GetLocation', {'__type__': 'Location'}),
                        (r'Location\.(?:HasOwner|IsValid)', True),
                        (r"LocationView\.Vars\.Exists\('sol_detail_open'\)", True),
                        (r"LocationView\.Vars\.Exists\('tv_location_wonders_open'\)", False),
                        (r"Location\.MakeScope\.GetVariable\('sol_location_sol'\)\.IsSet", True),
                        (r"GetGlobalVariable\('sol_ls_world_sol'\)\.IsSet", True),
                        (r"Location\.MakeScope\.ScriptValue\('sol_detail_tier'\)", 1),
                        (r"LocationView\.Vars\.(?:NotExistOrHasValue|HasValue)\('sol_detail_tab','(\w+)'\)",
                         lambda m: m[1] == 'substitution'),
                        (r"Location\.GetOwner\.MakeScope\.ScriptValue\('sol_substitute_(\w+)_display'\)",
                         lambda m: 2 if m[1] == 'status' else 1),
                    ] + scenarios.tooltip(), language)
                    panel = eng.ex.build('sol_location_detail_panel', [], {})
                    w, h = eng.measure(panel, None)['hint']
                    self.assertEqual((w, h), (520, height))
                    eng.place(panel, 0, 0, w, h)
                    cards = [c for c in walk(panel) if c.typename == 'sol_group_row']
                    self.assertEqual(len(cards), 20)
                    left = 2 if target == 'sol_jtg_compatibility_submod' else 10
                    self.assertEqual({(c.x, c.w) for c in cards}, {(left + i * 126, 122) for i in range(4)})
                    rows = [[c for c in cards if c.y == y] for y in sorted({c.y for c in cards})]
                    self.assertEqual(list(map(len, rows)), [4, 1, 4, 3, 4, 4])
                    for row in rows:
                        self.assertEqual([c.x for c in row], [left + i * 126 for i in range(len(row))])
                    self.assertTrue(all(a[0].y + a[0].h <= b[0].y for a, b in zip(rows, rows[1:])))
                    tight = target == 'sol_pp_compatibility_submod'
                    self.assertEqual(min(c.y for c in cards), 125 if tight else 128)
                    views = [c for c in walk(panel) if c.kind == 'scrollarea' and c.w]
                    if target == 'sol_jtg_compatibility_submod':
                        viewport, = views
                        self.assertEqual((viewport.x, viewport.y, viewport.w, viewport.h), (2, 100, 516, 540))
                        edge = viewport.y + viewport.h
                        self.assertFalse(any(c.y < edge < c.y + c.h for c in cards))
                        self.assertEqual(sum(r[0].y + r[0].h <= edge for r in rows), 5)
                        self.assertLessEqual(viewport.x + viewport.w, w)
                        self.assertGreater(cards[-1].y, edge)
                        # Place the scroll content at its lower limit and check the final row.
                        content, = viewport.children
                        eng.place(content, viewport.x, edge - content.h, content.w, content.h)
                        self.assertGreaterEqual(cards[-1].y, viewport.y)
                        self.assertEqual(cards[-1].y + cards[-1].h, edge - 2)
                    else:
                        self.assertFalse(views)
                        self.assertEqual(cards[-1].y + cards[-1].h, height - (14 if tight else 16))
                    self.assertFalse(log, log[:3])

    def test_duplicate_named_siblings_are_reported(self):
        eng, log = self.engine([])
        node = parse('vbox = { widget = { name = "row" } widget = { name = "row" } }')[0]
        eng.ex.build(node.key, node.value, {}, '<duplicate rows>', 0)
        self.assertTrue(any('DUPLICATE NAMED CHILD: row' in entry for entry in log))
        eng, log = self.engine([])
        node = parse('vbox = { widget = { name = "row_a" widget = { name = "value" } } widget = { name = "row_b" widget = { name = "value" } } }')[0]
        eng.ex.build(node.key, node.value, {}, '<separate row scopes>', 0)
        self.assertFalse(log, log)

    def test_balance_sources_have_unique_sibling_names(self):
        def check(nodes, path):
            seen = set()
            for node in nodes:
                if not node.is_block():
                    continue
                names = [n.value for n in node.value if n.key == 'name' and isinstance(n.value, str)]
                for name in names:
                    self.assertNotIn(name, seen, f'{path}:{node.line}: duplicate sibling {name}')
                    seen.add(name)
                check(node.value, path)
        for target in ('stable', 'sol_standalone', 'sol_pp_compatibility_submod', 'sol_jtg_compatibility_submod'):
            for path in (ROOT / 'src' / target / 'in_game/gui').rglob('*.gui'):
                if path.name in ('SOL_economy_local.gui', 'zz_SOL_economy_local.gui', 'SOL_lshud.gui'):
                    check(parse(path.read_text(encoding='utf-8-sig'), str(path)), path)

    def test_compact_balance_rows_and_shared_scale(self):
        from gen_sol_ls_gui import balance_sections
        from gen_sol_lshud import four_section_module
        four_design = four_section_module()
        for language in ('simp_chinese', 'english'):
            with self.subTest(language=language):
                eng, log = self.engine(scenarios.country_economy(), language)
                source = '\n'.join(balance_sections(0, four_design.POWER, 'gls_sol', four_design.W_POWER))
                node = next(n for n in parse(source) if n.is_block())
                root = eng.ex.build(node.key, node.value, {}, '<compact balances>', 0)
                w, h = eng.measure(root, None)['hint']
                eng.place(root, 0, 0, w, h)
                elements = list(visible_walk(eng, root))
                ruler = [e for e in elements if e.props.get('name') == 'sol_balance_scale']
                self.assertEqual(len(ruler), 1)
                labels = ruler[0].children
                self.assertEqual([e.props['raw_text'] for e in labels],
                                 ['-100%', '-50%', '0%', '+100%', '+200%'])
                # Each half is linear: -50% and +100% bisect their halves.
                for label, fraction in zip(labels, (0, .25, .5, .75, 1)):
                    self.assertAlmostEqual(label.x + label.w / 2,
                                           ruler[0].x + 20 + fraction * (ruler[0].w - 40), delta=.5)
                for left, right in zip(labels, labels[1:]):
                    self.assertLessEqual(left.x + left.w, right.x)
                rows = [e for e in elements if e.props.get('name') == 'sol_balance_total_row'
                        or str(e.props.get('name', '')).startswith('sol_balance_estate_row_')]
                self.assertEqual(len(rows), 5)  # no tribal estate in this government
                self.assertEqual([e.h for e in rows], [64, 42, 42, 42, 42])
                right_edges = []
                for index, row in enumerate(rows):
                    descendants = list(walk(row))
                    named = {e.props.get('name'): e for e in descendants}
                    value = named['sol_balance_value']
                    pair = named['sol_balance_funds_baseline']
                    track = named['sol_balance_track']
                    zero = named['sol_balance_zero_tick']
                    for element in (value, pair):
                        self.assertEqual(element.props['align'], 'right|nobaseline')
                        if element.w > 0:
                            right_edges.append(element.x + element.w)
                    self.assertNotIn('tooltip', pair.props)
                    self.assertEqual(pair.props['alwaystransparent'], 'yes')
                    self.assertIn(' / ', eng.text_of(pair))
                    self.assertIn('#color_gray ', pair.props['raw_text'])
                    self.assertEqual(int(value.props['fontsize']), 24 if index == 0 else 18)
                    self.assertAlmostEqual(zero.x + zero.w / 2, track.x + track.w / 2)
                    self.assertEqual(zero.w, 2)
                    minors = [e for e in descendants if str(e.props.get('name', '')).startswith('sol_balance_minor_tick_')]
                    self.assertEqual(len(minors), 2)
                    self.assertTrue(all(e.w == 1 for e in minors))
                    for tick, label in zip(minors, (labels[1], labels[3])):
                        self.assertAlmostEqual(tick.x + tick.w / 2,
                                               label.x + label.w / 2, delta=.5)
                    self.assertAlmostEqual(track.x, ruler[0].x + 20)
                    self.assertAlmostEqual(track.w, ruler[0].w - 40)
                    self.assertAlmostEqual(labels[2].x + labels[2].w / 2, zero.x + zero.w / 2)
                    self.assertTrue(all('raw_text' not in e.props or e.props['raw_text'] not in
                                        ('-100%', '-50%', '0%', '+100%', '+200%') for e in descendants))
                    bars = [e for e in descendants if e.kind == 'progressbar']
                    self.assertEqual([e.h for e in bars], [12, 12] if index == 0 else [8, 8])
                    for tick in minors + [zero]:
                        self.assertAlmostEqual(tick.y + tick.h / 2, bars[0].y + bars[0].h / 2)
                    for child in descendants:
                        if eng.visible(child) and child.w > 0:
                            self.assertGreaterEqual(child.x, row.x)
                            self.assertLessEqual(child.x + child.w, row.x + row.w)
                            self.assertGreaterEqual(child.y, row.y)
                            self.assertLessEqual(child.y + child.h, row.y + row.h)
                self.assertEqual(len(set(right_edges)), 1)
                self.assertGreater(len(rows[0].backgrounds), len(rows[1].backgrounds))
                preview = Image.new('RGBA', (int(w), int(h)), (32, 40, 39, 255))
                eng.render(root, preview)
                if self.out:
                    preview.save(self.out / f'balances_hud_{language}.png')
                self.assertFalse(log, log)

    def test_estate_hover_and_government_visibility_on_shipped_surfaces(self):
        estate_keys = {'nobles': 'nobles_estate', 'clergy': 'clergy_estate',
                       'burghers': 'burghers_estate', 'commoners': 'peasants_estate',
                       'tribesmen': 'tribes_estate'}
        for target in ('stable', 'sol_standalone', 'sol_pp_compatibility_submod', 'sol_jtg_compatibility_submod'):
            for surface, country in (('location', 'Location.GetOwner'), ('country', 'Player')):
                root_path = ROOT / 'src' / target / 'in_game/gui'
                path = (root_path / ('SOL_economy_local.gui' if target in ('stable', 'sol_standalone') else 'zz_SOL_economy_local.gui')
                        if surface == 'location' else root_path / 'SOL_lshud.gui')
                for exists in (False, True):
                    with self.subTest(target=target, surface=surface, exists=exists):
                        eng, log = self.engine([
                            (re.escape(country) + r"\.GetGovernment\.GetEstateFromKey\('[^']+'\)\.ExistsForCountry", exists),
                            # All sample population is zero: existence still controls the row.
                            (r"(?:Player|Location)\.MakeScope\.ScriptValue\('[^']*pop[^']*'\)", 0),
                        ] + (scenarios.tooltip() if surface == 'location' else scenarios.country_economy()))
                        nodes = parse(path.read_text(encoding='utf-8-sig'), str(path))
                        if surface == 'country':
                            self.db._register(nodes)
                            nodes = self.db.templates['SOL_LSHUD4_tooltip_2']
                        node = next(n for n in nodes if n.is_block())
                        root = eng.ex.build(node.key, node.value, {}, str(path), node.line)
                        elements = list(walk(root))
                        total = next(e for e in elements if e.props.get('name') == 'sol_balance_total_row')
                        self.assertTrue(eng.visible(total))
                        total_label = next(e for e in walk(total) if e.props.get('name') == 'sol_balance_label')
                        self.assertEqual(total_label.props['alwaystransparent'], 'yes')
                        self.assertNotIn('tooltip', total_label.props)
                        scope = 'local' if surface == 'location' else 'country'
                        self.assertEqual(total.tooltipwidget[0], f'sol_engel_{scope}_total_tooltip')
                        for estate, key in estate_keys.items():
                            row = next(e for e in elements if e.props.get('name') == f'sol_balance_estate_row_{estate}')
                            self.assertEqual(eng.visible(row), exists)
                            label = next(e for e in walk(row) if e.props.get('name') == 'sol_balance_label')
                            self.assertEqual(label.props['alwaystransparent'], 'yes')
                            self.assertIsNone(label.tooltipwidget)
                            self.assertNotIn('tooltip', label.props)
                            self.assertEqual(row.tooltipwidget[0], f'sol_engel_{scope}_{estate}_tooltip')
                            self.assertIn(key, row.props['visible'])
                        self.assertFalse(eng.unresolved_contexts, eng.unresolved_contexts)
                        self.assertFalse(log, log)

    def test_unowned_locations_hide_sol_button_in_all_windows(self):
        for target in ('stable', 'sol_standalone', 'sol_pp_compatibility_submod', 'sol_mnt_compatibility_submod'):
            with self.subTest(target=target):
                path = ROOT / 'src' / target / 'in_game/gui/location_window.gui'
                invocation, = re.findall(r'\bsol_location_living_standard_button\s*=\s*\{[^{}]*\}', path.read_text(encoding='utf-8-sig'))
                node = parse(invocation)[0]
                self.assertEqual(node.key, 'sol_location_living_standard_button')
                self.assertEqual(node.value, [])
                for has_owner, ready in ((False, False), (True, False), (True, True)):
                    eng, log = self.engine([
                        (r'Location.HasOwner', has_owner),
                        (r"Location.MakeScope.GetVariable\('sol_location_sol'\).IsSet", ready),
                    ])
                    button = eng.ex.build(node.key, node.value, {}, str(path), node.line)
                    self.assertEqual(eng.visible(button), has_owner)
                    self.assertFalse(button.props.get('datacontexts'))
                    self.assertEqual(button.props['size'], ['82', '30'])
                    icon = next(e for e in walk(button) if e.props.get('name') == 'stat_sol_living_standard')
                    self.assertEqual(icon.props['texture'], 'gfx/interface/icons/sol/sol_living_standard.dds')
                    self.assertEqual(button.get('layoutpolicy_horizontal'), 'fixed')
                    self.assertEqual(button.get('visible'), '[Location.HasOwner]')
                    self.assertEqual(icon.get('size'), ['22', '22'])
                    self.assertEqual(icon.get('texture_density'), '2')
                    self.assertEqual(icon.get('alwaystransparent'), 'yes')
                    value, fallback = [e for e in walk(button) if e.typename == 'text_single']
                    for label in (value, fallback):
                        self.assertEqual(label.get('size'), ['48', '24'])
                        self.assertEqual(label.get('layoutpolicy_horizontal'), 'fixed')
                        self.assertEqual(label.get('autoresize'), 'no')
                        self.assertEqual(label.get('alwaystransparent'), 'yes')
                    self.assertEqual(eng.visible(value), ready)
                    self.assertEqual(eng.visible(fallback), not ready)
                    self.assertEqual(value.get('fontsize'), '14')
                    self.assertEqual(value.get('fontsize_min'), '8')
                    self.assertEqual(value.get('elide'), 'right')
                    self.assertEqual(value.get('raw_text'), "[Location.MakeScope.GetVariable('sol_location_sol').GetValue|1]")
                    self.assertEqual(fallback.get('raw_text'), '—')
                    self.assertEqual(fallback.get('default_format'), '#weak')
                    tip = eng.ex.build_lazy(button.tooltipwidget)
                    self.assertTrue(any(e.get('text') == 'SOL_D_TITLE' for e in walk(tip)))
                    sections = [e for e in walk(tip) if e.typename == 'TooltipListRowContent']
                    self.assertEqual([sum(c.typename == 'TooltipManualTableField' for c in e.children)
                                      for e in sections], [4, 2])
                    self.assertTrue(any(e.typename == 'TooltipUIActionBlock' for e in walk(tip)))
                    self.assertFalse(log, log)

    def test_location_detail_visibility_and_native_action_footer(self):
        from sol_location_detail import localization
        button = 'sol_location_living_standard_button'
        action, = [n for n in self.db.types[button] if n.key == 'action_tooltip']
        title, = [n.value for n in action.value if n.key == 'title']
        for owned, opened, wonders in ((False, True, False), (True, True, True),
                                       (True, False, False), (True, True, False)):
            state = [(r'Location\.HasOwner', owned), (r'Location\.IsValid|IsPlayerValid', True),
                     (r"LocationView\.Vars\.Exists\('sol_detail_open'\)", opened),
                     (r"LocationView\.Vars\.Exists\('tv_location_wonders_open'\)", wonders)]
            eng, log = self.engine(state)
            panel = eng.ex.build('sol_location_detail_panel', [], {}, 'location', 0)
            self.assertEqual(eng.visible(panel), owned and opened and not wonders)
            self.assertFalse(log, log)
            if not owned or wonders:
                continue
            for lang in ('simp_chinese', 'english'):
                with self.subTest(lang=lang, opened=opened):
                    expected = localization(lang)['SOL_D_CLOSE' if opened else 'SOL_D_OPEN']
                    mocks = state + [
                        (r'UIAction\.IsRightClickVisible|UIAction\.HasAnyClickModifierAvailable', False),
                        (r'ExtraTooltipInfo\.GetUIAction', {'__type__': 'UIAction'}),
                        (r"GetMapMode\('sol_living_standard'\)", {'__type__': 'MapMode'}),
                        (r'CanChangeMapMode|MapMode\.IsNotRoadBuilder', True),
                        (r'MapMode\.IsSet', False), (r'MapMode\.GetMapModeCategory', 'Economy'),
                        (r'MapMode\.GetIcon', 'gfx/interface/icons/map_modes/sol_living_standard.dds'),
                        (r'StringToConditionListOnlyFailAndWarningCollapseRequirement\(UIAction\.'
                         r'Get(?:Left|Right)Click(?:AndConfirm)?Tooltip\)', {'__type__': 'ConditionList'}),
                    ]
                    mocks += [(rx, value) for rx, value in scenarios.ui_library()
                              if rx.startswith(('UIAction', 'ExtraTooltipInfo', 'StringTo',
                                                'IsAction', r'PdxGuiWidget\.GetIndex'))]
                    mocks += [
                        (r"Location\.MakeScope\.GetVariable\('sol_location_sol'\)\.IsSet", True),
                        (r"Location\.MakeScope\.GetVariable\('sol_location_sol'\)\.GetValue", 12.4),
                        (r"Location\.GetOwner\.MakeScope\.GetVariable\('sol_ls_sol'\)\.IsSet", True),
                        (r"Location\.GetOwner\.MakeScope\.GetVariable\('sol_ls_sol'\)\.GetValue", 10.8),
                        (r"GetGlobalVariable\('sol_ls_world_sol'\)\.IsSet", True),
                        (r"GetGlobalVariable\('sol_ls_world_sol'\)\.GetValue", 6.5),
                        (r"Location\.MakeScope\.ScriptValue\('sol_detail_(tier|migration|growth)'\)",
                         lambda m: {'tier': 2, 'migration': .248, 'growth': 1}[m[1]]),
                    ] + scenarios.tooltip()
                    seed, _ = self.engine(state, lang)
                    name = seed.ev.eval_str(title)
                    self.assertEqual(name, expected)
                    eng, log = self.engine([(r'UIAction\.GetLeftClickName', name)] + mocks, lang)
                    tip = eng.ex.build_lazy(eng.ex.build(button, [], {}, 'button', 0).tooltipwidget)
                    width, height = eng.measure(tip, None)['hint']
                    eng.place(tip, 0, 0, width, height)
                    eng.render(tip, Image.new('RGBA', (round(width), round(height))))
                    footer, = [e for e in walk(tip) if e.typename == 'TooltipUIActionBlock']
                    self.assertGreater(footer.h, 0)
                    # A long localized subtitle can widen the whole header past the tooltip.
                    for child in walk(tip):
                        if child.w and child.typename in ('TooltipManualTableField', 'TooltipUIActionBlock',
                                                         'mapmode_tooltip_button'):
                            self.assertLessEqual(child.x + child.w, width, child.typename)
                    self.assertTrue(any(e.kind == 'icon' and e.w > 0 for e in walk(footer)))
                    self.assertTrue(any(e.w and eng.text_of(e) == expected for e in walk(footer)))
                    self.assertFalse(eng.missing_localizations or eng.unresolved_contexts or log,
                                     (eng.missing_localizations, eng.unresolved_contexts, log))

    def test_great_projects_references_keep_native_context_and_queue_actions(self):
        import sync_location_window as stable
        import generate_sol_location_window as standalone
        import gen_sol_mnt_compat as mnt
        import gen_sol_pp_compat as pp

        def descendants(nodes, parents=()):
            for node in nodes:
                yield node, parents
                if node.is_block():
                    yield from descendants(node.value, parents + (node,))

        for target, source, queue_count in (
            ('stable', stable.SOURCE_PATH, 6),
            ('sol_standalone', standalone.SOURCE_PATH, 6),
            ('sol_mnt_compatibility_submod', mnt.MNT_LOCATION_GUI, 6),
            ('sol_pp_compatibility_submod', pp.PP_LOCATION_GUI, 6),
        ):
            with self.subTest(target=target):
                path = ROOT / 'src' / target / 'in_game/gui/location_window.gui'
                nodes = list(descendants(parse(path.read_text(encoding='utf-8-sig'))))
                sol, ancestors = next((n, p) for n, p in nodes if n.key == 'sol_location_living_standard_button')
                self.assertEqual(ancestors[0].key, 'lateralview')
                card, override = ancestors[-2:]
                self.assertEqual(card.key, 'pp_location_card' if target == 'sol_pp_compatibility_submod' else 'location_card')
                self.assertEqual(override.key, 'blockoverride:location_card_population_button')
                self.assertEqual([c.key for c in override.value], [sol.key, 'header_button_left'])
                self.assertFalse(any("HasValue( 'tab', 'demography' )" in str(c.value)
                                     for parent in ancestors for c in parent.value if c.key == 'visible'))
                button, parents = next((n, p) for n, p in nodes if n.key == 'tv_location_wonders_button')
                self.assertEqual(button.value, [])
                scene = parents[-1]
                self.assertEqual(scene.key, 'widget')
                self.assertTrue(any(n.key == 'scene' and n.value == '[LocationView.GenerateSceneDesc]'
                                    for n, _ in descendants(scene.value)))
                panel, parents = next((n, p) for n, p in nodes if n.key == 'tv_location_wonders_panel')
                self.assertEqual(panel.value, [])
                self.assertEqual(len(parents), 1)
                self.assertEqual(parents[0].key, 'lateralview')
                detail, chain = next((n, p) for n, p in nodes if n.key == 'sol_location_detail_panel')
                self.assertEqual(detail.value, [])
                self.assertEqual(chain, parents)
                for key in ('tv_location_wonders_button', 'tv_location_wonders_panel', 'sol_location_detail_panel',
                            'sol_location_living_standard_button'):
                    self.assertEqual(sum(n.key == key for n, _ in nodes), 1)

                def queues(items):
                    return [(n, p) for n, p in items if n.key == 'on_action'
                            and str(n.value).startswith('[LocationView.OpenConstructionQueue(')]

                actions = queues(nodes)
                self.assertEqual(len(actions), queue_count)
                original = queues(descendants(parse(source.read_text(encoding='utf-8-sig'))))
                self.assertEqual([n.value for n, _ in actions], [n.value for n, _ in original])
                for action, parents in actions:
                    parent = parents[-1]
                    self.assertEqual(parent.key, 'action_tooltip')
                    index = parent.value.index(action)
                    self.assertEqual([(n.key, n.value) for n in parent.value[index - 2:index]],
                                     [('using', 'tv_location_wonders_close_on_queue'),
                                      ('using', 'sol_location_detail_close_on_queue')])

    def test_location_button_is_shipped_by_both_base_targets(self):
        from gen_sol_ls_gui import render_location_widgets
        for target in ('stable', 'sol_standalone'):
            path = ROOT / 'src' / target / 'in_game/gui/SOL_location_widgets.gui'
            with self.subTest(target=target):
                widget = path.read_text(encoding='utf-8-sig')
                self.assertEqual(widget, render_location_widgets())
                self.assertIn('blockoverride "header_button_full_content" {}', widget)
                self.assertIn('tooltipwidget = { using = sol_compact_hover }', widget)
                for forbidden in ('Player', '.Execute', 'navigational_button_alt', '@leftclick!',
                                  'tooltip_ui_action_block', 'StandardofLiving_tooltip'):
                    self.assertNotIn(forbidden, widget)
                db = GuiDB([path])
                self.assertEqual(db.type_base['sol_location_living_standard_button'], 'header_button_left')

    def test_linear_capacity_bar_and_cursor(self):
        from gen_sol_ls_gui import capacity_bar, f_capacity_components
        negative, positive, position = f_capacity_components('Test', 'sol_pp_total_funds_display', 'sol_pp_total_basket_display')
        # The refresh publishes both integral stretch weights. Render the actual
        # cached interface at each endpoint and in both halves of the ruler.
        for left in (0, 1667, 3333, 5000, 6667, 8333, 10000):
            share = left / 10000
            cached = {'negative': max(0, 1-2*share), 'positive': max(0, 2*share-1),
                      'cursor_left': left, 'cursor_right': 10000-left}
            eng, log = self.engine([(r"Test\.ScriptValue\('sol_pp_total_(\w+)_display'\)", lambda m: cached[m[1]]), (r'Test.IsValid', True)])
            node = parse('\n'.join(capacity_bar(0, 220, negative, positive, position, available='Test.IsValid')))[0]
            bar = eng.ex.build(node.key, node.value, {}, '<bidirectional bar>', 0)
            eng.measure(bar, None)
            eng.place(bar, 0, 0, 220, 12)
            cursor = next(e for e in bar.children if e.kind == 'hbox' and any(c.backgrounds for c in e.children))
            marker = next(c for c in cursor.children if c.backgrounds)
            self.assertAlmostEqual(marker.x, share * 218, delta=.1)
            progresses = [c for c in walk(bar) if c.kind == 'progressbar']
            self.assertEqual([float(eng.resolve(c.props['value'])) for c in progresses], [cached['negative'], cached['positive']])
            self.assertFalse(log, log)

    def test_goods_tooltip_preserves_vanilla_and_packages_both_targets(self):
        vanilla = VANILLA_GUI.read_text(encoding='utf-8-sig')
        market = VANILLA_MARKET_GUI.read_text(encoding='utf-8-sig')
        for target in ('stable', 'sol_standalone'):
            with self.subTest(target=target):
                base = ROOT / 'src' / target
                self.assertEqual((base / 'main_menu/gui/shared/goods_details.gui').read_text(encoding='utf-8'),
                                 inject(vanilla))
                self.assertEqual((base / 'in_game/gui/shared/market_tooltips.gui').read_text(encoding='utf-8'),
                                 inject_market(market) + price_template(market=True))
                # A generic tooltip must be usable without any market/country data.
                source = (base / 'main_menu/gui/shared/goods_details.gui').read_text(encoding='utf-8')
                for scope in ('Market.', 'Player.', 'Location.'):
                    self.assertNotIn(scope, source)

    def test_tier_icons_are_available_when_main_menu_goods_tooltips_load(self):
        # goods_details loads before in_game assets. Searching both roots in
        # offline previews otherwise conceals this startup packaging failure.
        for target in ('stable', 'sol_standalone'):
            base = ROOT / 'src' / target
            source = (base / 'main_menu/gui/shared/goods_details.gui').read_text(encoding='utf-8')
            for name in ('tier_need.dds', 'tier_daily.dds', 'tier_lux.dds'):
                relative = Path('gfx/interface/sol_proto') / name
                with self.subTest(target=target, texture=name):
                    self.assertIn(relative.as_posix(), source)
                    path = base / 'main_menu' / relative
                    self.assertTrue(path.is_file(), f'Missing main_menu texture: {path}')
                    with Image.open(path) as icon:
                        self.assertEqual(icon.size, (64, 64))
                        self.assertGreater(icon.convert('RGBA').getchannel('A').getextrema()[1], 0)

    def test_goods_tooltip_all_memberships_and_unknown_good(self):
        from sol_goods_order import GROUP_MEMBERS
        for language in ('simp_chinese', 'english'):
            for good in CORE + ['iron', 'third_party_good']:
                with self.subTest(language=language, good=good):
                    eng, log = self.goods_engine(good, language=language)
                    node = parse('vbox = { using = goods_details }')[0]
                    root = eng.ex.build(node.key, node.value, {}, '<goods details>', 0)
                    width, height = eng.measure(root, None)['hint']
                    eng.place(root, 0, 0, width, height)
                    elements = list(visible_walk(eng, root))
                    groups = [e.props['text'].removeprefix('SOL_GOOD_GROUP_') for e in elements
                              if str(e.props.get('text', '')).startswith('SOL_GOOD_GROUP_')]
                    expected = [group for group, members in GROUP_MEMBERS.items() if good in members]
                    self.assertCountEqual(groups, expected)
                    chips = [e.props['raw_text'][1:].split('!', 1)[0] for e in elements
                             if str(e.props.get('raw_text', '')).startswith('@')]
                    self.assertCountEqual(chips, [g for group in expected for g in GROUP_MEMBERS[group]])
                    texts = [eng.text_of(e) for e in elements if e.kind == 'textbox']
                    if not expected:
                        self.assertIsNone(eng.loc.get('SOL_GOOD_SUB_NONE'))
                        self.assertNotIn(eng.loc.get('SOL_GOOD_SUBSTITUTES_HEADER'), texts)
                        self.assertNotIn(eng.loc.get('SOL_GOOD_PRICE_TIERS'), texts)
                    for element in elements:
                        if element.w > 0:
                            self.assertLessEqual(element.x + element.w, width + 1, element.typename)
                    self.assertLessEqual(width, 422)
                    self.assertFalse(log, log)

    def test_ungrouped_goods_hide_entire_substitution_section(self):
        for language in ('simp_chinese', 'english'):
            for good in ('iron', 'third_party_good', 'default', ''):
                for template in ('Goods_tooltip', 'Goods_Cards_tooltip', 'SpecificGoodsMarket_tooltip'):
                    with self.subTest(language=language, good=good, template=template):
                        market = template == 'SpecificGoodsMarket_tooltip'
                        eng, log = self.goods_engine(good, 1.42 if market else None, language)
                        if good != 'iron':
                            # Unknown/default keys have no generated membership
                            # localization. Their section must still disappear.
                            self.assertIsNone(eng.loc.get('SOL_GOOD_SUB_' + good))
                        node = next(n for n in self.db.templates[template] if n.is_block())
                        root = eng.ex.build(node.key, node.value, {}, '<ungrouped goods tooltip>', 0)
                        width, height = eng.measure(root, None)['hint']
                        eng.place(root, 0, 0, width, height)
                        elements = list(visible_walk(eng, root))
                        self.assertFalse(any(e.typename == 'divider_center_gold' for e in elements))
                        for element in elements:
                            self.assertNotIn('SOL_GOOD_', str(element.props.get('text', '')))
                            self.assertNotIn('SOL_GOOD_', str(element.props.get('raw_text', '')))
                        self.assertTrue(any(e.typename == 'TooltipStatsBar' for e in elements))
                        self.assertFalse(log, log)
                        if self.out and good == 'iron':
                            image = Image.new('RGBA', (int(width + 40), int(height + 40)), (40, 52, 46, 255))
                            eng.place(root, 20, 20, width, height)
                            eng.render(root, image)
                            image.save(self.out / f'ungrouped_{template}_{language}.png')

    def test_market_goods_tooltip_price_ratio_and_bilingual_bounds(self):
        for language in ('simp_chinese', 'english'):
            for template in ('Goods_tooltip', 'Goods_Cards_tooltip', 'SpecificGoodsMarket_tooltip'):
                with self.subTest(language=language, template=template):
                    market = template == 'SpecificGoodsMarket_tooltip'
                    eng, log = self.goods_engine('wine', 1.42 if market else None, language)
                    node = next(n for n in self.db.templates[template] if n.is_block())
                    root = eng.ex.build(node.key, node.value, {}, '<goods tooltip>', 0)
                    width, height = eng.measure(root, None)['hint']
                    eng.place(root, 0, 0, width, height)
                    texts = [eng.text_of(e) or '' for e in visible_walk(eng, root) if e.kind == 'textbox']
                    self.assertEqual(sum('1.42' in text for text in texts), int(market))
                    highlights = [e.props['name'] for e in visible_walk(eng, root)
                                  if str(e.props.get('name', '')).startswith('sol_price_tier_active_')]
                    self.assertEqual(highlights, ['sol_price_tier_active_4'] if market else [])
                    # The hovered good is framed in every substitute group it belongs to.
                    chips = [e.props['name'] for e in visible_walk(eng, root)
                             if str(e.props.get('name', '')).startswith('sol_sub_chip_current_')]
                    self.assertEqual(chips, ['sol_sub_chip_current_wine'] * 2)
                    if market:
                        ratio_line = next(e for e in visible_walk(eng, root)
                                          if 'SOL_GOOD_MARKET_RATIO_PREFIX' in str(e.props.get('raw_text', '')))
                        self.assertGreaterEqual(ratio_line.w, 400)
                        self.assertLessEqual(ratio_line.h, 50)
                    weights = [text for text in texts if '×' in text]
                    # No market, no tier table: a table without a current tier is not shown.
                    self.assertEqual(len(weights), 7 if market else 0)
                    if not market:
                        self.assertNotIn(eng.loc.get('SOL_GOOD_PRICE_TIERS'), texts)
                    self.assertLessEqual(width, 444)
                    self.assertLessEqual(height, 1080)
                    self.assertFalse(log, log)
                    self.assertFalse(eng.unresolved_contexts, eng.unresolved_contexts)
                    if self.out:
                        image = Image.new('RGBA', (int(width + 40), int(height + 40)), (40, 52, 46, 255))
                        eng.place(root, 20, 20, width, height)
                        eng.render(root, image)
                        image.save(self.out / f'goods_{template}_{language}.png')
        # Zero-base-price and invalid-market goods must never fabricate a ratio.
        for mock in ((r'Goods.GetDefaultMarketPrice', 0), (r'Market.IsValid', False)):
            eng, log = self.goods_engine('wine', 1.42, overrides=[mock])
            node = next(n for n in self.db.templates['SpecificGoodsMarket_tooltip'] if n.is_block())
            root = eng.ex.build(node.key, node.value, {}, '<invalid market tooltip>', 0)
            eng.measure(root, None)
            texts = [eng.text_of(e) or '' for e in visible_walk(eng, root) if e.kind == 'textbox']
            self.assertFalse(any('1.42' in text for text in texts))
            self.assertFalse(any(str(e.props.get('name', '')).startswith('sol_price_tier_active_')
                                 for e in visible_walk(eng, root)))
            self.assertFalse(log, log)

    def test_current_price_tier_highlight_boundaries_and_pixels(self):
        from sol_substitution import price_weight
        ratios = [.2, .5, .75, 1, 1.42, 2, 3]
        for boundary in (.4, .65, .85, 1.3, 1.7, 2.3):
            ratios += [boundary - .0001, boundary, boundary + .0001]
        for ratio in ratios:
            with self.subTest(ratio=ratio):
                eng, log = self.goods_engine('wine', ratio)
                node = parse('vbox = { using = SOL_goods_market_price_tiers }')[0]
                root = eng.ex.build(node.key, node.value, {}, '<current price tier>', 0)
                width, height = eng.measure(root, None)['hint']
                eng.place(root, 0, 0, width, height)
                active = [e for e in visible_walk(eng, root)
                          if str(e.props.get('name', '')).startswith('sol_price_tier_active_')]
                expected = next(i for i, tier in enumerate(PRICE_TIERS) if float(tier[0]) == price_weight(ratio))
                self.assertEqual([e.props['name'] for e in active], [f'sol_price_tier_active_{expected}'])
                self.assertEqual((active[0].w, active[0].h), (58, 40))
                self.assertFalse(log, log)
        # Verify that selecting a tier really changes its pixels, while the
        # unselected columns retain the generic legend's appearance.
        images = []
        for ratio in (1.0, 1.42):
            eng, log = self.goods_engine('wine', ratio)
            node = parse('vbox = { using = SOL_goods_market_price_tiers }')[0]
            root = eng.ex.build(node.key, node.value, {}, '<price tier pixels>', 0)
            width, height = eng.measure(root, None)['hint']
            eng.place(root, 0, 0, width, height)
            image = Image.new('RGBA', (int(width), int(height)), (20, 20, 20, 255))
            eng.render(root, image)
            row = next(e for e in visible_walk(eng, root) if e.kind == 'hbox')
            images.append((image, row.children))
            self.assertFalse(log, log)
        # Moving from tier 3 (x1) to tier 4 (x0.75) changes exactly those two columns.
        plain, columns = images[0]
        selected = images[1][0]
        for index, column in enumerate(columns):
            rect = (int(column.x), int(column.y), int(column.x + column.w), int(column.y + column.h))
            self.assertEqual(plain.crop(rect).tobytes() == selected.crop(rect).tobytes(), index not in (3, 4))

    def test_goods_price_legend_intervals_match_runtime(self):
        from sol_substitution import price_weight
        comparisons = {'<': operator.lt, '<=': operator.le, '>': operator.gt}
        for threshold in (.4, .65, .85, 1.3, 1.7, 2.3):
            for ratio in (threshold - .0001, threshold, threshold + .0001):
                matches = []
                for weight, _, interval, _ in PRICE_TIERS:
                    tokens = interval.split()
                    values = [ratio if token == 'r' else float(token) for token in tokens[::2]]
                    if all(comparisons[op](left, right) for op, left, right
                           in zip(tokens[1::2], values, values[1:])):
                        matches.append(float(weight))
                self.assertEqual(matches, [price_weight(ratio)], ratio)

    def test_group_card_bounds_and_labels(self):
        for language in ('simp_chinese', 'english'):
            eng, log = self.engine(scenarios.tooltip(), language)
            source = render_goods_vbox(CORE + ['victuals'], 'sol_market_consumes', 'Location.GetMarket.MakeScope', '')
            node = parse(source)[0]
            root = eng.ex.build(node.key, node.value, {}, '<goods>', 0)
            width, height = eng.measure(root, GOODS_CONTENT_W)['hint']
            eng.place(root, 0, 0, GOODS_CONTENT_W, height)
            labels = [e for e in walk(root) if str(e.props.get('text', '')).startswith('SOL_SUBGROUP_')]
            self.assertEqual(len(labels), 21)
            for label in labels:
                self.assertEqual(label.w, 114)
                self.assertTrue(eng.text_of(label))
            cards = [e for e in walk(root) if any(str(c.props.get('text', '')).startswith('SOL_SUBGROUP_') for c in walk(e)) and e.kind == 'vbox' and e is not root]
            for card in cards:
                self.assertAlmostEqual(card.w, COMPACT.card_w)
                self.assertAlmostEqual(card.h, COMPACT.card_h)
                cells = [c for c in walk(card) if c.tooltipwidget or c.props.get('tooltip') == 'victuals']
                self.assertLessEqual(len(cells), 6)
                self.assertEqual(len({round(c.y, 1) for c in cells}), 1)
                for child in walk(card):
                    if child.w > 0 and eng.visible(child):
                        self.assertLessEqual(child.x + child.w, card.x + card.w + 1)
                        self.assertLessEqual(child.y + child.h, card.y + card.h + 1)
            self.assertFalse(log, log)


if __name__ == '__main__':
    unittest.main()
