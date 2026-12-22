"""Demand knowledge routes must activate from tasks/files without broad false hits."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

ROOT = Path(__file__).resolve().parents[1]
HANDOFF = 'docs/knowledge/SOL_Religion_Culture_Replan_Handoff_20261119.md'


def context(*args):
    result = subprocess.run([sys.executable, 'scripts/ai_context.py', *args, '--json'], cwd=ROOT, capture_output=True, encoding='utf-8', check=True)
    return json.loads(result.stdout)


class DemandContextTests(unittest.TestCase):
    @pytest.mark.slow
    def test_uncreated_map_routes_to_sparse_cache_evidence(self):
        for args, expected in [(('--task', 'uncreated variable map'), True),
                               (('--task', '清除 Standalone CMF 日志依赖'), True),
                               (('--files', 'scripts/sol_country_demand_solver_source.py'), True),
                               (('--task', '修复无效市场与幽灵排名'), True),
                               (('--files', 'scripts/sol_lshud_ranking_source.py'), True),
                               (('--files', 'scripts/sol_economy_effects_source.py'), True),
                               (('--task', '修改事件标题文字'), False)]:
            with self.subTest(args=args):
                cards = context(*args)['cards']
                self.assertEqual(any(row['path'].endswith('sol_market_cache_scope.md') for row in cards), expected)

    @pytest.mark.slow
    def test_world_monthly_visibility_route(self):
        for args, expected in [(('--task', '隐藏局势的后台月度刷新'), True),
                               (('--task', 'weather_monthly_pulse'), True),
                               (('--files', 'scripts/sol_lifecycle_source.py'), True),
                               (('--task', '修改事件标题文字'), False)]:
            with self.subTest(args=args):
                cards = context(*args)['cards']
                self.assertEqual(any(c['path'].endswith('sol_gui_script_oos.md') for c in cards), expected)

    def assertDemand(self, result):
        self.assertTrue(any(row.get('id') == 'sol_demand_budget_authority' for row in result['alerts']))
        self.assertTrue(any(row['path'].endswith('sol_demand_budgets.md') for row in result['cards']))

    @pytest.mark.slow
    def test_natural_language_routes(self):
        for task in ('调整恩格尔曲线固定组预算', 'change diet profile preferences', '修改文化需求和宗教需求',
                     'Obsession coupling', '痴迷耦合', 'Fashion demand'):
            self.assertDemand(context('--task', task))

    @pytest.mark.slow
    def test_file_routes(self):
        for path in ('scripts/sol_substitution.py', 'scripts/gen_sol_obsession_trial.py',
                     'data/engel_curves.json', HANDOFF):
            self.assertDemand(context('--files', path))

    @pytest.mark.slow
    def test_unrelated_task_does_not_load_demand_card(self):
        result = context('--task', '修改事件标题文字')
        self.assertFalse(any(row['path'].endswith('sol_demand_budgets.md') for row in result['cards']))

    @pytest.mark.slow
    def test_engel_handoff_task_route(self):
        for task in ('恩格尔 tooltip 交接，继续国家商品排序', 'Read the Engel tooltip handoff', 'SOL 宗教文化与恩格尔交接'):
            result=context('--task',task)
            self.assertTrue(any(r['path']==HANDOFF for r in result['reads']))

    @pytest.mark.slow
    def test_engel_handoff_file_route(self):
        result = context('--files', HANDOFF)
        self.assertEqual(sum(r['path'] == HANDOFF for r in result['reads']), 1)

    @pytest.mark.slow
    def test_engel_handoff_unrelated_task_does_not_load(self):
        result=context('--task','修改事件标题文字')
        self.assertFalse(any(r['path']==HANDOFF for r in result['reads']))

    @pytest.mark.slow
    def test_engel_handoff_task_and_file_deduplicate(self):
        result=context('--task','Engel tooltip handoff','--files',HANDOFF)
        self.assertEqual(sum(r['path']==HANDOFF for r in result['reads']),1)
        self.assertEqual(sum(r['path'].endswith('sol_engel_frontend.md') for r in result['cards']),1)

    @pytest.mark.slow
    def test_substitution_card_routes(self):
        for args in (('--task', '修复全球排名错位和标题居中'),
                     ('--task', '清除中点，精简双语标签'),
                     ('--task', '去掉中点分隔', '--files', 'scripts/sol_engel_ui.py'),
                     ('--task', '商品替代三列卡片'),
                     ('--task', '调整替代倍率箭头'),
                     ('--task', '调整替代箭头二次幂和中性区间'),
                     ('--task', 'Switch substitution arrow bands to strict powers of 2'),
                     ('--task', 'Update substitution multiplier arrow thresholds', '--files', 'scripts/sol_goods_ui.py'),
                     ('--task', '把商品替代一级工具提示缩小'),
                     ('--task', 'Shrink SOL_LSHUD4_tooltip_3'),
                     ('--task', '单商品二级提示'),
                     ('--task', 'Scale L2 tooltip fonts to match L1'),
                     ('--task', '统一二级提示字号'),
                     ('--task', '生活水平算式和全球排名公式'),
                     ('--files', 'scripts/sol_formula_tooltips.py'),
                     ('--files', 'src/stable/in_game/common/script_values/SOL_formula_values.txt'),
                     ('--files', 'scripts/sol_substitution_tooltips.py'),
                     ('--files', 'src/sol_jtg_compatibility_submod/in_game/gui/SOL_l2_headers.gui'),
                     ('--task', '地点详情面板收起和悬停'),
                     ('--task', '地点 GUI 上的图工具提示和 HUD 全国一致'),
                     ('--task', 'Shrink Location Detail Panel', '--files', 'scripts/sol_location_detail.py'),
                     ('--files', 'scripts/sol_location_detail.py'),
                     ('--files', 'src/sol_pp_compatibility_submod/in_game/gui/SOL_location_detail_goods.gui'),
                     ('--files', 'scripts/test_sol_lshud_ui.py'),
                     ('--files', 'scripts/sol_map_modes_source.py'),
                     ('--task', '全球排名列对齐', '--files', 'scripts/test_sol_lshud_ui.py'),
                     ('--task', '商品替代卡片移除供应分数与金色进度条'),
                     ('--task', '商品替代横幅和三级分类标题'),
                     ('--task', '移除商品替代三档分类标题左侧的亮竖线'),
                     ('--files', 'scripts/sol_goods_ui.py'),
                     ('--files', 'ai_gui_assessment/prototypes/living_standard_4sections/build.py'),
                     ('--task', '商品替代横幅', '--files', 'scripts/gen_sol_lshud.py', 'scripts/gen_sol_pp_compat.py'),
                     ('--files', 'src/stable/in_game/gui/SOL_living_standard_kit.gui'),
                     ('--files', 'data/sol_ui_f_spec.yaml')):
            with self.subTest(args=args):
                cards = context(*args)['cards']
                self.assertEqual(sum(r['path'].endswith('sol_engel_frontend.md') for r in cards), 1)

    @pytest.mark.slow
    def test_hidden_engel_tooltip_cache_route(self):
        card='sol_engel_frontend.md'
        for task in ('恩格尔UI画面卡顿，尽可能缓存', 'tooltip未打开仍求值', '购买力显示缓存'):
            self.assertTrue(any(row['path'].endswith(card) for row in context('--task',task)['cards']))
        self.assertTrue(any(row['path'].endswith(card) for row in context('--files','scripts/gen_sol_ls_gui.py')['cards']))
        self.assertFalse(any(row['path'].endswith(card) for row in context('--task','修改事件标题文字')['cards']))

    @pytest.mark.slow
    def test_shared_and_local_rules_both_loaded(self):
        result = context('--task', 'Engel goods weight')
        self.assertDemand(result)
        self.assertGreater(result['counts']['shared_anti_patterns'], 0)
        self.assertGreater(result['counts']['workspace_anti_patterns'], 0)
        self.assertEqual(result['counts']['merged_anti_patterns'], result['counts']['shared_anti_patterns'] + result['counts']['workspace_anti_patterns'])
        self.assertTrue(any(row['path'].startswith('.eu5-base/') for row in result.get('reads', [])))


if __name__ == '__main__':
    unittest.main()
