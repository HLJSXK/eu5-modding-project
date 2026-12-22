"""Check demo amounts, aggregate semantics and generated UI integration."""
import re
import sys
import os
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from sol_engel_ui import POOLS, STRINGS, TIERS, tier_bar_assets, demo_snapshot, render_tooltips
from gen_sol_ls_gui import _outputs

ROOT = Path(__file__).resolve().parent.parent


def assert_l2_layout(case, engine, card, width):
    """Audit the visible header and content in logical pixels, including scrolled rows."""
    case.assertEqual(card.w, width)
    painted = []

    def visit(node):
        pushed = engine.push(node)
        try:
            if not engine.visible(node):
                return
            if node.kind == 'textbox' and engine.text_of(node):
                l, t, r, b = engine.margins(node)
                available = node.w - l - r
                rich = engine.richtext(node, available if node.get('multiline') == 'yes' else None)
                case.assertLessEqual(rich.width, available + .01, engine.text_of(node))
                case.assertLessEqual(rich.height, node.h - t - b + .01, engine.text_of(node))
                for _, _, kind, token, _, _ in rich.items:
                    if kind == 'icon':
                        case.assertLessEqual(round(token['size'][1]), node.h, engine.text_of(node))
            if node.kind in ('textbox', 'icon', 'piechart', 'progressbar') and node.w and node.h:
                # The veil and strike are backgrounds. The badge, icons and all
                # numeric columns still have to occupy separate rectangles.
                for peer in painted:
                    if (min(node.x+node.w, peer.x+peer.w) > max(node.x, peer.x)+.01 and
                            min(node.y+node.h, peer.y+peer.h) > max(node.y, peer.y)+.01):
                        case.fail(f'{card.typename} overlap: {peer.props} / {node.props}')
                painted.append(node)
            for child in engine.vis_children(node):
                if not child.w and not child.h:
                    continue
                case.assertGreaterEqual(child.x, node.x-.01, child.typename)
                case.assertGreaterEqual(child.y, node.y-.01, child.typename)
                case.assertLessEqual(child.x+child.w, node.x+node.w+.01, child.typename)
                if node.kind == 'scrollarea':
                    case.assertEqual(child.get('name'), 'sol_engel_sorted_goods')
                    case.assertEqual(node.h, min(child.h, 207))
                    case.assertEqual(node.h % 23, 0)
                else:
                    case.assertLessEqual(child.y+child.h, node.y+node.h+.01, child.typename)
                visit(child)
        finally:
            engine.pop(pushed)

    # Native hotkeys and lock decorations are outside the SOL content tree.
    frame, = [child for child in card.children if child.kind == 'vbox']
    sections = [child for child in frame.children if child.typename in
                ('ContextualTooltipHeader', 'TooltipContentSection')]
    case.assertEqual(len(sections), 2)
    for section in sections:
        case.assertTrue(card.x <= section.x <= section.x+section.w <= card.x+card.w)
        case.assertTrue(card.y <= section.y <= section.y+section.h <= card.y+card.h)
        visit(section)
    case.assertEqual((painted[0].w, painted[0].h), (36, 36))
    case.assertEqual((painted[2].get('fontsize'), painted[2].h), ('12', 18))


def visible_elements(engine, element):
    pushed = engine.push(element)
    try:
        if engine.visible(element):
            yield element
            for child in element.children:
                yield from visible_elements(engine, child)
    finally:
        engine.pop(pushed)


def bind_sorted_goods(evaluator, runtime, country, loc):
    """Bridge verified native APIs to executed fixture data, without sorting or inventing rows.

    The generic renderer does not interpret multi-part Scope calls. Evaluate the
    Select_CString list-name argument first, then expose the persistent list and
    map values produced by the effect interpreter. Native APIs are source-verified
    separately; this adapter is not evidence of native execution.
    """
    original_eval = evaluator.eval
    list_reads = []
    def key(item):
        value = getattr(item, 'identity', item)
        return str(value).removeprefix('goods:')
    def row(item):
        if getattr(item, 'kind', None) != 'goods':
            raise AssertionError('Invalid/stale goods list was materialized: ' + repr(item))
        good = key(item)
        return {'__type__': 'Scope', 'GetGoods': {
            '__type__': 'Goods', 'MakeScope': good, 'Self': good,
            'GetIcon': f'@{good}!', 'GetNameWithNoTooltip': loc.get(good) or good,
        }}
    def evaluate(node):
        if node[0] == 'chain':
            parts = node[1]
            if [name for name, _ in parts] == ['Player', 'MakeScope', 'GetList']:
                name = evaluator.eval(parts[-1][1][0])
                list_reads.append(name)
                if name == 'sol_engel_empty_goods_order':
                    return []
                if not re.fullmatch(r'sol_engel_(?:total|nobles|clergy|burghers|commoners|tribesmen)_goods_order', name):
                    raise AssertionError('Unexpected persistent list name: ' + str(name))
                return [row(item) for item in country.lists.get(name, [])]
        return original_eval(node)
    evaluator.eval = evaluate
    def amount(match):
        name, good = match[1], match[2]
        bucket = runtime.scoped_maps[(id(country), name)]
        return next(value for item, value in bucket.items() if key(item) == good)
    def tier(match):
        good = match[1]
        item = next(item for name, items in country.lists.items()
                    if name.endswith('_goods_order') for item in items if key(item) == good)
        return runtime.maps[('sol_engel_goods_tier', id(item))]
    evaluator.mocks[:0] = [
        (re.compile(r"Player\.MakeScope\.GetVariableFromVariableMap\('(sol_engel_\w+_goods_(?:amounts|shares|bars))','([^']+)'\)\.GetValue"), amount),
        (re.compile(r"GetVariableFromGlobalVariableMap\('sol_engel_goods_tier','([^']+)'\)\.GetValue"), tier),
    ]
    return list_reads


class EngelUI(unittest.TestCase):
    def test_no_dot_separators_in_deployed_ui(self):
        from gen_sol_chain import TARGET_NAMES
        for target in TARGET_NAMES:
            for path in (ROOT / 'src' / target).rglob('*'):
                if path.suffix not in ('.gui', '.yml') or path.match('SOL_obs_historical_*.yml'):
                    continue
                for n, line in enumerate(path.read_text('utf-8-sig').splitlines(), 1):
                    if re.search('[·•・]', line):
                        self.fail(f"{path}:{n} contains a dot separator")

    def test_compact_budget_titles(self):
        for lang, names, suffix, national, local in (
            ("english", ("All Estates", "Nobles", "Clergy", "Burghers", "Commoners", "Tribesmen"),
             " Engel Budget", "National Budget", "Local Budget"),
            ("simp_chinese", ("全部阶层", "贵族", "教士", "市民", "平民", "部族"),
             "恩格尔预算", "全国预算", "本地预算"),
        ):
            labels = STRINGS[lang]
            for pool, name in zip(("total", *POOLS), names):
                self.assertEqual(labels["SOL_ENGEL_TITLE_" + pool.upper()], name + suffix)
            self.assertEqual(labels["SOL_ENGEL_SCOPE_COUNTRY"], national)
            self.assertEqual(labels["SOL_ENGEL_SCOPE_LOCAL"], local)
            for key in ("FINAL", "LOCAL", "COUNTRY", "BUDGET_HEADER"):
                self.assertNotIn("SOL_ENGEL_" + key, labels)

    def test_formula_projection_is_read_only_and_uses_retained_numerators(self):
        from test_sol_living_standard import LivingStandardRuntime, fixture, solve, parse
        from sol_formula_tooltips import projections

        runtime, country = LivingStandardRuntime(), fixture()
        solve(runtime, country)
        source = projections()
        self.assertNotRegex(source, r"every_|ordered_|random_|(?:set|change|remove)_|\.Execute")
        runtime.script_values.update({n.key: n.value for n in parse(source)})
        for e in POOLS:
            for suffix, amount in ((f"local_sol_{e}_liquid_display", 4),
                                   (f"local_sol_trade_income_{e}", 1.25),
                                   (f"local_sol_{e}_building_maintenance_display", -2)):
                runtime.script_values[suffix] = parse(f"x = {{ value = {amount} }}")[0].value
        for metric, expected in (("funds", 20), ("trade", 6.25), ("maintenance", -10)):
            self.assertEqual(runtime.value("sol_calc_" + metric + "_all", country.locations[0]), expected)
        # Means may be rounded or absent. Both cases must leave the saved numerators intact.
        country.variables.update(sol_ls_sol_nobles=999, sol_ls_sol_total_clergy=3)
        snapshot = country.variables.copy()
        for e in POOLS:
            for metric, key in (("points", "sol_total"), ("share", "pop")):
                self.assertAlmostEqual(runtime.value(f"sol_calc_{metric}_{e}", country),
                                       snapshot[f"sol_ls_{key}_{e}"] / snapshot["sol_ls_pop_all"])
        self.assertAlmostEqual(runtime.value("sol_calc_points_all", country), snapshot["sol_ls_sol"])
        self.assertEqual(country.variables, snapshot)
        country.variables["sol_ls_pop_all"] = 0
        self.assertEqual(runtime.value("sol_calc_points_all", country), 0)

    def test_deployed_formula_hooks_and_translations(self):
        from gen_sol_chain import TARGET_NAMES
        from sol_formula_tooltips import localization, projections
        base = ROOT / "src/stable"
        for target in TARGET_NAMES:
            root = ROOT / "src" / target

            def effective(path):
                return (root / path if (root / path).exists() else base / path).read_text("utf-8-sig")

            with self.subTest(target=target):
                gui = "in_game/gui/"
                cards = effective(gui + "SOL_formula_tooltips.gui")
                self.assertEqual(effective("in_game/common/script_values/SOL_formula_values.txt"), projections())
                hud = effective(gui + "SOL_lshud.gui")
                ranking = effective(gui + "SOL_map_tooltips.gui")
                detail = effective(gui + "SOL_location_detail.gui")
                local = effective(gui + ("zz_" if (root / gui / "zz_SOL_economy_local.gui").exists() else "")
                                  + "SOL_economy_local.gui")
                budget = effective(gui + "SOL_engel_tooltips.gui")
                self.assertNotIn("SOL_CALC_COUNTRY_NOTE", budget)
                self.assertEqual(cards.count(" = ContextualTooltipType {"), 19)
                self.assertEqual(hud.count("using = sol_formula_header_nation "), 2)
                self.assertEqual(detail.count("using = sol_formula_header_local_"), 7)
                self.assertEqual(detail.count("using = Estate_tooltip"), 5)
                for kind, host, scope in (("map", ranking, "Scope.GetCountry"), ("hud", hud, "Player")):
                    for e in ("total", *POOLS):
                        suffix = "" if e == "total" else "_" + e
                        name = f"sol_calc_{kind}_rank_{e}"
                        self.assertEqual(host.count(f"tooltipwidget = {{ {name} ="), 2)
                        block = cards.split(f"type {name} =")[1].split("\n\ttype ")[0]
                        self.assertIn(f"{scope}.MakeScope.GetVariable('sol_ls_rank{suffix}')", block)
                        self.assertIn(f"GetGlobalVariable('sol_ls_rank_count{suffix}')", block)
                        self.assertIn(f"sol_ls_percentile{suffix}", block)
                        self.assertIn("SOL_CALC_SINGLE", block)
                for host in (local, detail, hud):
                    children = re.findall(r'name = "sol_balance_(?:label|funds_baseline)".*', host)
                    self.assertEqual(len(children), 12)
                    for child in children:
                        self.assertIn("alwaystransparent = yes", child)
                        self.assertNotIn("tooltip", child)
                self.assertNotRegex(cards + budget + detail + hud + local + ranking,
                                    r"\.Execute|SOL_C_(?:BALANCE|FUNDS_BASELINE)_TOOLTIP|SOL_ENGEL_GOODS_HEADER")
                self.assertNotRegex(cards + budget, r"[\u4e00-\u9fff]|every_|GetScriptedGui")
                self.assertEqual(budget.count('name = "sol_engel_'), 234)
                self.assertEqual(budget.count("size = { 88 8 }"), 18)
                self.assertEqual(budget.count("maximumsize = { -1 207 }"), 6)
                self.assertEqual(budget.count("sol_engel_factor_"), 12)
                factor_rows = [line for line in budget.splitlines() if "sol_engel_factor_" in line]
                self.assertEqual(len(factor_rows), 4)
                for line in factor_rows:
                    self.assertEqual(line.count("size = { 128 22 } autoresize = no align = center"), 3)
                for scope in ("Location", "Player", "Scope.GetCountry"):
                    for pool in ("total", *POOLS):
                        suffix = "" if pool == "total" else f" [Localize('SOL_ESTATE_{pool.upper()}')]"
                        caption = f'raw_text = "[{scope}.GetNameWithNoTooltip]{suffix}"'
                        # Each caption is on the tooltip type and its nested instance.
                        self.assertEqual(cards.count(caption), 4 if scope == "Player" and not suffix else 2)
                self.assertNotRegex(budget, r"\b(?:tooltip|tooltipwidget)\s*=")
                for lang in ("english", "simp_chinese"):
                    yml = effective(f"main_menu/localization/{lang}/SOL_ls_ui_l_{lang}.yml")
                    self.assertNotIn("SOL_CALC_COUNTRY_NOTE", yml)
                    keys = set(re.findall(r"^ (SOL_\w+):", yml, re.M))
                    self.assertFalse(set(re.findall(r"\bSOL_(?:CALC|ENGEL)_\w+", cards + budget)) - keys)
                    self.assertEqual({k for k in keys if k.startswith("SOL_CALC_")}, set(localization(lang)))
                    self.assertNotIn("SOL_ENGEL_GOODS_HEADER", keys)

    def test_tier_fill_palette(self):
        from io import BytesIO
        from PIL import Image
        assets = tier_bar_assets()
        for category, _, _, color, _, _ in TIERS:
            name = f'bar_engel_{category}.dds'
            expected = tuple(round(float(v) * 255) for v in color.split())
            texture = Image.open(BytesIO(assets[name])).convert('RGBA')
            pixels = list(texture.getdata())
            self.assertIn(expected, pixels)
            source = Image.open(ROOT / 'src/stable/in_game/gfx/interface/sol_proto/bar_green.dds').convert('RGBA')
            self.assertEqual([p[3] for p in pixels], [p[3] for p in source.getdata()])
            self.assertGreater(len(set(pixels)), 1)
            for target in ('stable', 'sol_standalone'):
                self.assertEqual((ROOT / 'src' / target / 'in_game/gfx/interface/sol_proto' / name).read_bytes(), assets[name])

    def test_totals_are_amount_weighted(self):
        for context in ("local", "country"):
            total = demo_snapshot(context, "total")
            pools = [demo_snapshot(context, p) for p in POOLS]
            self.assertEqual(total["basket"], sum(p["basket"] for p in pools))
            self.assertEqual(total["amounts"], [sum(p["amounts"][i] for p in pools) for i in range(3)])
            self.assertIsNone(total["segment"])
            for i in range(3):
                self.assertEqual(total["shares"][i], total["amounts"][i] / total["total"])
        self.assertEqual(demo_snapshot("local", "total")["total"], Decimal("3045.13"))

    def test_pool_and_zero_semantics(self):
        d = demo_snapshot("local", "commoners")
        self.assertEqual(d["y"], Decimal("1.37"))
        self.assertEqual(d["segment"], 10)
        for context in ("local", "country"):
            zero = demo_snapshot(context, "tribesmen")
            self.assertIsNone(zero["y"])
            self.assertEqual(zero["shares"], [None] * 3)
        for pool in POOLS:
            self.assertIsNone(demo_snapshot("country", pool)["segment"])

    def test_outputs_and_localization(self):
        for path, expected in _outputs().items():
            self.assertEqual(path.read_text(encoding="utf-8-sig"), expected, str(path))
        self.assertEqual(set(STRINGS["english"]), set(STRINGS["simp_chinese"]))
        tf_path = ROOT / "src" / "stable" / "main_menu" / "gui" / "SOL_textformatting.gui"
        tf_text = tf_path.read_text(encoding="utf-8")
        for fmt_name in ("sol_tier_need", "sol_tier_daily", "sol_tier_luxury"):
            self.assertIn(fmt_name, tf_text)
        text = render_tooltips()
        self.assertEqual(text.count('type sol_engel_'), 12)
        for removed in (
            'SOL_ENGEL_FINAL',
            'SOL_ENGEL_Y',
            'SOL_ENGEL_SEGMENT',
            'SOL_ENGEL_BASKET',
            'SOL_ENGEL_NOTE',
            'SOL_ENGEL_AGGREGATE',
            'SOL_ENGEL_ZERO',
        ):
            self.assertNotIn(f'text = "{removed}"', text)
        for expected_token in (
            'tier_need.dds',
            'tier_daily.dds',
            'tier_lux.dds',
            '#sol_tier_need',
            '#sol_tier_daily',
            '#sol_tier_luxury',
            'TooltipListScrollArea',
            'progressbar',
            'sol_engel_goods_tier',
            'Scope.GetGoods',
            'GetVariableFromVariableMap',
            '_share_display',
        ):
            self.assertIn(expected_token, text)
        self.assertNotIn('SOL_ENGEL_DEMO', text)
        self.assertNotIn('Divide_CFixedPoint', text)
        self.assertIn('_goods_shares', text)
        self.assertIn('_goods_bars', text)
        self.assertIn("ScriptValue('sol_engel_ready_display')", text)
        self.assertEqual(text.count('pieslice ='), 36)
        for forbidden in ('Execute', 'set_variable', 'on_game_start'):
            self.assertNotIn(forbidden, text)

    def test_location_budget_and_country_target_interfaces(self):
        text = render_tooltips()
        for context in ('local', 'country'):
            for estate in ('total', *POOLS):
                name = f'sol_engel_{context}_{estate}_tooltip'
                body = text.split(f'type {name} = ', 1)[1].split('\n\ttype ', 1)[0]
                self.assertNotIn('text = \"SOL_ENGEL_BUDGET_HEADER\"', body)
                self.assertIn(f"sol_engel_{estate}_basket_display", body)
                self.assertIn('SOL_ENGEL_ZERO_BASKET', body)
                scope = 'Location.MakeScope' if context == 'local' else 'Player.MakeScope'
                for tier in ('need', 'daily', 'luxury'):
                    amount = f"{scope}.ScriptValue('sol_engel_{estate}_{tier}_display')"
                    share = f"{scope}.ScriptValue('sol_engel_{estate}_{tier}_share_display')"
                    self.assertIn(f'value = "[FixedPointToFloat({amount})]"', body)
                    self.assertIn(f'[{share}|1%]', body)
                if context == 'local':
                    self.assertEqual('SOL_CALC_LOCAL_NOTE' in body, estate == 'total')
                    self.assertEqual('SOL_CALC_COMMON_NOTE' in body, estate == 'commoners')
                    self.assertNotIn('good_', body)
                    self.assertNotIn('TooltipListScrollArea', body)
                    self.assertNotIn('allocated_sum', body)
                else:
                    self.assertNotIn('SOL_CALC_COUNTRY_NOTE', body)
                    self.assertNotIn('SOL_CALC_LOCAL_NOTE', body)
                    self.assertNotIn('SOL_CALC_COMMON_NOTE', body)
                    self.assertIn('sol_engel_target_goods_ready_display', body)
                    self.assertIn('visible = \"[Or(GreaterThan_CFixedPoint', body)
                    self.assertIn(f'sol_engel_{estate}_allocated_sum_display', body)
                    self.assertNotIn('text = \"SOL_ENGEL_GOODS_HEADER\"', body)
                    self.assertNotIn('text = \"SOL_ENGEL_ALLOCATED_NOTE\"', body)
                    self.assertIn('SOL_ENGEL_GOODS_EMPTY', body)
                    self.assertIn('TooltipListScrollArea', body)
                    self.assertIn(f"sol_engel_{estate}_goods_order", body)
                    self.assertIn('GetList(Select_CString', body)
                    self.assertIn('name = \"sol_engel_goods_share\"', body)
                    self.assertIn('name = \"sol_engel_goods_amount\"', body)
                    self.assertIn('Goods.MakeScope).GetValue|2] @gold!', body)
                    self.assertNotIn('_good_wheat_', body)
        self.assertEqual(text.count('TooltipListScrollArea'), 6)
        # F=0 with a positive basket still exposes the numeric zero; only shares need sum>0.
        amount = next(line for line in text.splitlines()
                      if 'raw_text = "[Location.MakeScope.ScriptValue(\'sol_engel_nobles_need_display\')' in line)
        self.assertIn('sol_engel_nobles_basket_display', amount)
        self.assertNotIn('sol_engel_nobles_sum_display', amount)

    @pytest.mark.slow
    def test_render_tooltip_preview(self):
        sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "ai_gui_assessment/renderer")]
        from PIL import Image
        import data as binding
        import textures
        from data import Evaluator, Formats, Loc, TextIcons
        from engine import Engine
        from gui import Expander, GuiDB, collect_files
        from pdx import parse
        from test_sol_engel_runtime import EngelTests

        runtime, country, _location, _market = EngelTests().fixture(y=1.37)
        runtime.run('sol_solve_country_pop_demand', country)
        values = {
            key: runtime.value(key, country)
            for key in runtime.script_values
            if key.startswith(('sol_pp_', 'sol_engel_')) and key.endswith('_display')
        }
        orig_lang = binding.LANG
        orig_search = list(textures.SEARCH)
        db = GuiDB(collect_files(mod_root=ROOT / "src" / "stable"))
        scratch = tempfile.TemporaryDirectory(prefix="eu5-engel-budget-preview-")
        out_dir = Path(os.environ.get("SOL_ENGEL_PREVIEW_OUT", scratch.name))
        out_dir.mkdir(parents=True, exist_ok=True)
        try:
            target_root = ROOT / "src" / "stable"
            textures.SEARCH[:] = [target_root / stage for stage in ("loading_screen", "main_menu", "in_game")]
            textures.SEARCH += [p for p in orig_search if ROOT / "src" not in p.parents]
            for language in ("english", "simp_chinese"):
                binding.LANG = language
                textures.TEXTURES.load.cache_clear()
                textures.TEXTURES.missing.clear()
                loc = Loc()
                for path in (target_root / "main_menu/localization" / language).glob("*.yml"):
                    for line in path.read_text(encoding="utf-8-sig").splitlines():
                        match = Loc.LINE_RE.match(line)
                        if match:
                            loc.d[match[1]] = match[2].replace('\\"', '"').replace("\\n", "\n")
                formats = Formats()
                tf_text = (target_root / "main_menu/gui/SOL_textformatting.gui").read_text(encoding="utf-8-sig")
                for m in re.finditer(r'name\s*=\s*"?([A-Za-z0-9_]+)"?\s*format\s*=\s*"([^"]*)"', tf_text):
                    formats.raw[m.group(1)] = m.group(2)
                mocks = [
                    (r"UIAction\.HasAnyClickModifierAvailable", False),
                    (r"Player\.MakeScope\.ScriptValue\('((?:sol_pp_|sol_engel_)\w+)'\)", lambda m: values[m[1]]),
                    (r"Localize\('([^']+)'\)", lambda m, _loc=loc: _loc.get(m[1]) or m[1]),
                ]
                log = []
                ex = Expander(db, log)
                evaluator = Evaluator(mocks, loc, log)
                list_reads = bind_sorted_goods(evaluator, runtime, country, loc)
                eng = Engine(ex, evaluator, loc, formats, TextIcons(), 1)
                node = parse("sol_engel_country_nobles_tooltip = { using = sol_budget_header_country_nobles }")[0]
                tip = ex.build(node.key, node.value, {}, "<preview>", 1)
                w, h = eng.measure(tip, None)["hint"]
                eng.place(tip, 12, 12, w, h)
                assert_l2_layout(self, eng, tip, 440)
                rendered_rows = [e for e in visible_elements(eng, tip)
                                 if e.props.get('name') == 'sol_engel_goods_row']
                ordered_keys = [e.ctx_item['GetGoods']['MakeScope'] for e in rendered_rows]
                source_keys = [str(item.identity) for item in country.lists['sol_engel_nobles_goods_order']]
                self.assertEqual(ordered_keys, source_keys)
                amount_map = runtime.scoped_maps[(id(country), 'sol_engel_nobles_goods_amounts')]
                amounts = [next(v for item, v in amount_map.items() if item.identity == g) for g in ordered_keys]
                self.assertEqual(amounts, sorted(amounts, reverse=True))
                self.assertTrue(all(value > 0 for value in amounts))
                budget_cells = {e.props.get('name'): e for e in visible_elements(eng, tip)
                                if str(e.props.get('name', '')).startswith('sol_engel_budget_')}
                for row, amount in zip(rendered_rows, amounts):
                    values_box = next(c for c in row.children if c.props.get('name') == 'sol_engel_goods_values')
                    share_cell = next(c for c in values_box.children if c.props.get('name') == 'sol_engel_goods_share')
                    amount_cell = next(c for c in values_box.children if c.props.get('name') == 'sol_engel_goods_amount')
                    pushed = eng.push(row)
                    try:
                        self.assertIn(f'{amount:.2f}', eng.text_of(amount_cell))
                        self.assertIn('%', eng.text_of(share_cell))
                    finally:
                        eng.pop(pushed)
                    for category in ('need', 'daily', 'luxury'):
                        upper_share = budget_cells[f'sol_engel_budget_{category}_share']
                        upper_amount = budget_cells[f'sol_engel_budget_{category}']
                        self.assertAlmostEqual(upper_share.x + upper_share.w, share_cell.x + share_cell.w, delta=.1)
                        self.assertAlmostEqual(upper_amount.x + upper_amount.w, amount_cell.x + amount_cell.w, delta=.1)
                    total_cell = budget_cells['sol_engel_budget_sum']
                    self.assertAlmostEqual(total_cell.x + total_cell.w, amount_cell.x + amount_cell.w, delta=.1)
                    self.assertLessEqual(share_cell.x + share_cell.w, amount_cell.x)
                    self.assertLessEqual(amount_cell.x + amount_cell.w, row.x + row.w + .1)
                    self.assertLessEqual(amount_cell.x + amount_cell.w, tip.x + tip.w + .1)


                self.assertGreater(w, 380)
                self.assertGreater(h, 200)
                self.assertFalse(textures.TEXTURES.missing, textures.TEXTURES.missing)
                image = Image.new("RGBA", (int(w + 24), int(h + 24)), (32, 40, 38, 255))
                eng.render(tip, image)
                for category in ('need', 'daily', 'luxury'):
                    share = budget_cells[f'sol_engel_budget_{category}_share']
                    self.assertIn('%', eng.text_of(share))
                    crop = image.crop((round(share.x), round(share.y), round(share.x + share.w), round(share.y + share.h)))
                    self.assertGreater(sum(max(pixel[:3]) > 150 for pixel in crop.getdata()), 15)
                image.save(out_dir / f"engel_nobles_{language}.png")
                commoner_node = parse("sol_engel_country_commoners_tooltip = { using = sol_budget_header_country_commoners }")[0]
                commoner = ex.build(commoner_node.key, commoner_node.value, {}, '<commoner-preview>', 1)
                cw, ch = eng.measure(commoner, None)['hint']
                eng.place(commoner, 12, 12, cw, ch)
                commoner_image = Image.new('RGBA', (int(cw + 24), int(ch + 24)), (32, 40, 38, 255))
                eng.render(commoner, commoner_image)
                commoner_image.save(out_dir / f'engel_commoners_{language}.png')
                # Large amounts retain the same column boundaries and fit the frame.
                original_amounts = dict(amount_map)
                original_values = dict(values)
                for good in amount_map:
                    amount_map[good] *= 100000
                for name in list(values):
                    if name.startswith('sol_engel_nobles_') and name.endswith('_display') and '_share_' not in name:
                        if name.rsplit('_', 2)[-2] in ('need', 'daily', 'luxury', 'sum', 'basket') or 'max_good' in name or 'allocated_sum' in name:
                            values[name] *= 100000
                large = ex.build(node.key, node.value, {}, '<large-preview>', 1)
                lw, lh = eng.measure(large, None)['hint']
                eng.place(large, 12, 12, lw, lh)
                assert_l2_layout(self, eng, large, 440)
                for element in visible_elements(eng, large):
                    if element.props.get('name') in ('sol_engel_goods_amount', 'sol_engel_goods_share'):
                        self.assertLessEqual(element.x + element.w, large.x + large.w + .1)
                large_image = Image.new('RGBA', (int(lw + 24), int(lh + 24)), (32, 40, 38, 255))
                eng.render(large, large_image)
                large_image.save(out_dir / f'engel_nobles_large_{language}.png')
                amount_map.clear(); amount_map.update(original_amounts)
                values.clear(); values.update(original_values)
                # Exercise readiness independently of positive amounts and of the other schema.
                baseline = dict(values)
                for state, budget_ready, goods_ready in (
                    ('old_schema', 0, 0), ('wrong_target', 0, 0), ('budget_pending', 0, 1),
                    ('goods_pending', 1, 0), ('zero_funds', 1, 1), ('zero_basket', 1, 1),
                ):
                    with self.subTest(language=language, state=state):
                        values.clear(); values.update(baseline)
                        values['sol_engel_ready_display'] = budget_ready
                        values['sol_engel_target_goods_ready_display'] = goods_ready
                        if state in ('zero_funds', 'zero_basket'):
                            for field in ('need', 'daily', 'luxury', 'sum', 'allocated_sum'):
                                values[f'sol_engel_nobles_{field}_display'] = 0
                        if state == 'zero_basket':
                            values['sol_engel_nobles_basket_display'] = 0
                        sample = ex.build(node.key, node.value, {}, '<state-preview>', 1)
                        if state in ('old_schema', 'wrong_target'):
                            # Even an eager datamodel evaluation must never touch stale goods scopes.
                            old_list = country.lists.get('sol_engel_nobles_goods_order', [])
                            country.lists['sol_engel_nobles_goods_order'] = [object()]
                            pending_nodes = [sample]
                            while pending_nodes:
                                current = pending_nodes.pop()
                                if current.props.get('name') == 'sol_engel_sorted_goods':
                                    expression = current.props['datamodel']
                                    break
                                pending_nodes.extend(current.children)
                            else:
                                self.fail('Sorted goods datamodel was not found in the actual tooltip')
                            self.assertEqual(evaluator.eval_str(expression), [])
                            self.assertEqual(list_reads[-1], 'sol_engel_empty_goods_order')
                            country.lists['sol_engel_nobles_goods_order'] = old_list
                        sw, sh = eng.measure(sample, None)['hint']
                        eng.place(sample, 12, 12, sw, sh)
                        assert_l2_layout(self, eng, sample, 440)
                        visible_texts = [(e, eng.text_of(e)) for e in visible_elements(eng, sample)]
                        visible = [e for e, _ in visible_texts]
                        texts = [text for _, text in visible_texts if text]
                        if state in ('old_schema','zero_funds','zero_basket'):
                            state_image=Image.new('RGBA',(int(sw+24),int(sh+24)),(32,40,38,255))
                            eng.render(sample,state_image)
                            state_image.save(out_dir/f'engel_{state}_{language}.png')
                        bars = sum(e.kind == 'progressbar' for e in visible)
                        if state == 'budget_pending':
                            self.assertGreater(bars, 0)  # ready targets survive a missing budget schema
                        else:
                            self.assertEqual(bars, 0)
                        if state in ('old_schema', 'wrong_target', 'budget_pending', 'goods_pending'):
                            self.assertIn(STRINGS[language]['SOL_ENGEL_PENDING'], texts)
                        if state == 'zero_funds':
                            self.assertTrue(any('0.00' in text for text in texts))
                            self.assertNotIn(STRINGS[language]['SOL_ENGEL_PENDING'], texts)
                        if state == 'zero_basket':
                            self.assertIn(STRINGS[language]['SOL_ENGEL_ZERO_BASKET'], texts)
                values.clear(); values.update(baseline)

        finally:
            binding.LANG = orig_lang
            textures.SEARCH[:] = orig_search
            textures.TEXTURES.load.cache_clear()
            scratch.cleanup()

    def test_row_hooks_isolate_budget_titles(self):
        paths = list((ROOT / "src").glob('*/in_game/gui/*economy_local.gui'))
        paths += list((ROOT / 'src').glob('*/in_game/gui/SOL_lshud.gui'))
        self.assertEqual(len(paths), 8)
        for path in paths:
            text = path.read_text(encoding="utf-8-sig")
            context = 'local' if 'economy_local' in path.name else 'country'
            for pool in ("total", *POOLS):
                self.assertEqual(text.count(f'tooltipwidget = {{ sol_engel_{context}_{pool}_tooltip = {{ using = sol_budget_header_{context}_{pool} }} }}'), 1, str(path))
            self.assertNotIn('tooltipwidget = { using = sol_engel_', text)
            self.assertEqual(text.count('using = Estate_tooltip'), 10 if path.name == 'SOL_lshud.gui' else 0)
            self.assertNotIn('SOL_C_FUNDS_BASELINE_TOOLTIP', text)


if __name__ == "__main__":
    unittest.main()
