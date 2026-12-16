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
                               (('--files', 'scripts/sol_economy_effects_source.py'), True),
                               (('--task', '修改事件标题文字'), False)]:
            with self.subTest(args=args):
                cards = context(*args)['cards']
                self.assertEqual(any(row['path'].endswith('sol_market_cache_scope.md') for row in cards), expected)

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
