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
                body = text.split(f'type {name} = ', 1)[1].split('\ntype ', 1)[0]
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
                    self.assertNotIn('good_', body)
                    self.assertNotIn('TooltipListScrollArea', body)
                    self.assertNotIn('allocated_sum', body)
                else:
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
                node = parse(
                    'sol_engel_country_nobles_tooltip = { '
                    'blockoverride "title_icon" {} '
                    'blockoverride "title_text" { text = "SOL_ENGEL_TITLE_NOBLES" } '
                    'blockoverride "concept_link_obj" {} }'
                )[0]
                tip = ex.build(node.key, node.value, {}, "<preview>", 1)
                w, h = eng.measure(tip, None)["hint"]
                eng.place(tip, 12, 12, w, h)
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
                commoner_node = parse('sol_engel_country_commoners_tooltip = { blockoverride "title_icon" {} blockoverride "title_text" { text = "SOL_ENGEL_TITLE_COMMONERS" } blockoverride "concept_link_obj" {} }')[0]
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

    def test_row_hooks_keep_existing_tooltips(self):
        paths = list((ROOT / "src").glob('*/in_game/gui/*economy_local.gui'))
        paths += list((ROOT / "src").glob('*/in_game/gui/panels/situation/global_living_standard.gui'))
        paths += list((ROOT / 'src').glob('*/in_game/gui/SOL_lshud.gui'))
        self.assertEqual(len(paths), 11)
        for path in paths:
            text = path.read_text(encoding="utf-8-sig")
            context = 'local' if 'economy_local' in path.name else 'country'
            for pool in ("total", *POOLS):
                self.assertEqual(text.count(f'tooltipwidget = {{ sol_engel_{context}_{pool}_tooltip = {{ blockoverride "title_icon" {{}} blockoverride "title_text" {{ text = "SOL_ENGEL_TITLE_{pool.upper()}" }} blockoverride "concept_link_obj" {{}} }} }}'), 1, str(path))
            self.assertNotIn('tooltipwidget = { using = sol_engel_', text)
            self.assertEqual(text.count('using = Estate_tooltip'), 15 if path.name == 'SOL_lshud.gui' else 5)
            self.assertIn('tooltip = "SOL_C_FUNDS_BASELINE_TOOLTIP"', text)


if __name__ == "__main__":
    unittest.main()
