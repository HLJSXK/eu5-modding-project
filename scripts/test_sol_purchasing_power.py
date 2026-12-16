"""Execute purchasing-power statistics through the real economic driver."""
import sys
import unittest

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import pytest

import test_sol_engel_runtime as engel_fixture
from sol_engel_runtime import POOLS
from test_sol_substitution import Scope, parse
from gen_sol_ls_gui import f_coef, f_capacity_components


class PurchasingPowerTests(unittest.TestCase):
    def fixture(self):
        return engel_fixture.EngelTests().fixture(y=1.37)

    def assert_same_y(self, rt, scope):
        for pool in (*POOLS, 'total'):
            basket=rt.value(f'sol_pp_{pool}_basket_display',scope)
            if basket>0:
                y=rt.value(f'sol_pp_{pool}_y_display',scope)
                self.assertAlmostEqual(y,rt.value(f'sol_engel_{pool}_y_display',scope))
                self.assertAlmostEqual(y,rt.value(f'sol_pp_{pool}_funds_display',scope)/basket)

    @pytest.mark.slow
    def test_market_prices_weights_and_solver_scale_do_not_change_y(self):
        rt,c,l,m=self.fixture()
        rt.run('sol_solve_country_pop_demand',c)
        self.assert_same_y(rt,l);self.assert_same_y(rt,c)
        before=rt.value('sol_pp_total_y_display',l)
        m.prices={g:p*2 for g,p in m.prices.items()}
        c.diet={'wine':2,'cloth':-.7}
        rt.run('sol_solve_country_pop_demand',c)
        self.assertAlmostEqual(rt.value('sol_pp_total_y_display',l),before)
        self.assert_same_y(rt,l)
        expected_raw=l.variables['sol_location_liquid_funds']/l.variables['sol_location_base_total_spending']
        self.assertAlmostEqual(l.variables['sol_location_raw_demand_scale'],expected_raw)
        self.assertAlmostEqual(l.variables['sol_location_final_demand_scale'],expected_raw)
        l.variables['sol_location_final_demand_scale']=8
        self.assertAlmostEqual(rt.value('sol_pp_total_y_display',l),before)

    @pytest.mark.slow
    def test_funds_change_proportionally_and_commoners_share_one_pool(self):
        rt,c,l,m=self.fixture();rt.run('sol_solve_country_pop_demand',c)
        before=rt.value('sol_pp_commoners_y_display',l)
        for pool in POOLS:l.variables['input_'+pool]*=2
        rt.run('sol_solve_country_pop_demand',c)
        self.assertAlmostEqual(rt.value('sol_pp_commoners_y_display',l),2*before)
        expected=sum(rt.quantities[f'sol_unit_consumption_{p}_{g}']*rt.prices[g]*l.pops[p]
                     for p in ('laborers','peasants','soldiers') for g in rt.prices)
        self.assertAlmostEqual(l.variables['sol_pp_commoners_basket'],expected,delta=.0001)
        self.assert_same_y(rt,l)

    @pytest.mark.slow
    def test_country_uses_sums_not_average_ratios_and_filters_missing_market(self):
        rt,c,l,m=self.fixture()
        other=Scope('location',owner=c,market=m,pops={'nobles':100})
        basket=sum(rt.quantities['sol_unit_consumption_nobles_'+g]*p*100 for g,p in rt.prices.items())
        other.variables['input_nobles']=basket*.5
        c.locations.append(other)
        rt.run('sol_solve_country_pop_demand',c)
        funds=sum(x.variables['sol_pp_total_funds'] for x in c.locations)
        reference=sum(x.variables['sol_pp_total_basket'] for x in c.locations)
        self.assertAlmostEqual(rt.value('sol_pp_total_y_display',c),funds/reference)
        simple_mean=sum(rt.value('sol_pp_total_y_display',x) for x in c.locations)/2
        self.assertNotAlmostEqual(funds/reference,simple_mean)
        self.assert_same_y(rt,c)
        other.market=None
        rt.run('sol_solve_country_pop_demand',c)
        self.assertNotIn('sol_pp_ready',other.variables)
        self.assertAlmostEqual(rt.value('sol_pp_total_y_display',c),rt.value('sol_pp_total_y_display',l))

    @pytest.mark.slow
    def test_disabled_substitution_master_cleanup_and_empty_country(self):
        rt,c,l,m=self.fixture();rt.run('sol_solve_country_pop_demand',c)
        before=rt.value('sol_pp_total_y_display',l)
        rt.enabled=False;rt.run('sol_solve_country_pop_demand',c)
        self.assertNotIn('sol_engel_ready',l.variables)
        self.assertEqual(rt.value('sol_pp_ready_display',l),1)
        self.assertAlmostEqual(rt.value('sol_pp_total_y_display',l),before)
        rt.master=False;rt.run('sol_clear_country_substitution',c)
        self.assertNotIn('sol_pp_ready',l.variables);self.assertNotIn('sol_pp_ready',c.variables)
        rt.master=True;c.locations=[];rt.run('sol_solve_country_pop_demand',c)
        self.assertEqual(rt.value('sol_pp_total_basket_display',c),0)

    @pytest.mark.slow
    def test_ai_demotion_and_master_cleanup_keep_separate_location_lifetimes(self):
        rt, country, loc, market = self.fixture()
        rt.run('sol_solve_country_pop_demand', country)
        country.human = False
        rt.run('sol_solve_country_pop_demand', country)
        self.assertNotIn('sol_pp_total_balance', country.variables)
        self.assertNotIn('sol_engel_total_sum', country.variables)
        self.assertEqual(rt.value('sol_engel_ready_display', loc), 0)
        self.assertEqual(rt.value('sol_pp_ready_display', loc), 1)
        calls = rt.calls.copy()
        rt.run('sol_solve_country_pop_demand', country)
        for helper in ('sol_pp_clear', 'sol_engel_clear_budget', 'sol_engel_finalize_country'):
            self.assertEqual(rt.calls[helper], calls[helper])
        loc.market = None
        rt.run('sol_solve_country_pop_demand', country)
        for key in ('sol_pp_ready', 'sol_engel_ui_schema', 'sol_engel_snapshot_soldiers', 'sol_engel_funds_prepared'):
            self.assertNotIn(key, loc.variables)
        loc.market = market
        rt.run('sol_solve_country_pop_demand', country)
        rt.enabled = False
        rt.run('sol_solve_country_pop_demand', country)
        self.assertNotIn('sol_engel_snapshot_soldiers', loc.variables)
        self.assertEqual(rt.value('sol_pp_ready_display', loc), 1)
        rt.master = False
        rt.run('sol_clear_country_substitution', country)
        self.assertNotIn('sol_pp_total_balance', loc.variables)
        self.assertNotIn('sol_pp_locations_prepared', country.variables)

    @pytest.mark.slow
    def test_missing_zero_and_tiny_positive_baskets(self):
        rt,c,l,m=self.fixture()
        self.assertEqual(rt.value('sol_pp_ready_display',l),0)
        rt.run('sol_solve_country_pop_demand',c)
        for b,f in ((0,0),(.000001,.000002)):
            l.variables.update(sol_pp_ready=1,sol_pp_total_basket=b,sol_pp_total_funds=f)
            l.variables.pop('sol_pp_ui_schema',None)
            self.assertEqual(rt.value('sol_pp_total_y_display',l),0)
            self.assertEqual(rt.value('sol_pp_ready_display',l),0)
            rt.run('sol_pp_finalize_display',l)
            self.assertEqual(rt.value('sol_pp_total_y_display',l),2 if b else 0)
        scope='Location.MakeScope'
        expressions=[f_coef(scope,'sol_pp_total_funds_display','sol_pp_total_basket_display'),
                     *f_capacity_components(scope,'sol_pp_total_funds_display','sol_pp_total_basket_display')]
        self.assertTrue(all('Divide_' not in e and 'Subtract_' not in e for e in expressions))
        self.assertIn('sol_pp_total_balance_display',expressions[0])
        self.assertIn('sol_pp_total_cursor_left_display',expressions[-1])
        self.assertTrue(all('0.0001' not in e for e in expressions))

    @pytest.mark.slow
    def test_display_cache_boundaries_and_no_live_recalculation(self):
        import math
        rt,c,l,m=self.fixture();rt.run('sol_solve_country_pop_demand',c)
        for y in (-.25,0,.00001,.33333,.99999,1,1.00001,2,2.99999,3,10):
            l.variables.update(sol_pp_total_basket=1,sol_pp_total_funds=y)
            rt.run('sol_pp_finalize_display',l)
            expected_negative=1-min(1,max(0,y))
            expected_positive=min(2,max(0,y-1))/2
            position=.5+expected_positive/2 if y>1 else min(1,max(0,y))/2
            self.assertAlmostEqual(rt.value('sol_pp_total_y_display',l),y)
            self.assertAlmostEqual(rt.value('sol_pp_total_balance_display',l),y-1)
            self.assertAlmostEqual(rt.value('sol_pp_total_negative_display',l),expected_negative)
            self.assertAlmostEqual(rt.value('sol_pp_total_positive_display',l),expected_positive)
            self.assertEqual(rt.value('sol_pp_total_cursor_left_display',l),math.floor(min(1,max(0,position))*10000))
            self.assertEqual(rt.value('sol_pp_total_cursor_right_display',l)+rt.value('sol_pp_total_cursor_left_display',l),10000)
        cached=rt.value('sol_pp_total_balance_display',l)
        l.variables['sol_pp_total_funds']=999
        self.assertEqual(rt.value('sol_pp_total_balance_display',l),cached)
        self.assertEqual(rt.value('sol_pp_total_y_display',l),999)
        l.variables['sol_pp_ui_schema']+=1
        self.assertEqual(rt.value('sol_pp_ready_display',l),0)
        self.assertEqual(rt.value('sol_pp_total_y_display',l),0)
        rt.run('sol_pp_finalize_display',l)
        rt.run('sol_pp_clear',l)
        self.assertFalse(any(name.startswith('sol_pp_') for name in l.variables))

    @pytest.mark.slow
    def test_cursor_fixed_point_operation_order(self):
        from decimal import Decimal, ROUND_DOWN, ROUND_FLOOR
        rt,c,l,m=self.fixture();rt.run('sol_solve_country_pop_demand',c)
        original=rt.value
        trunc=lambda x:x.quantize(Decimal('.00001'),rounding=ROUND_DOWN)
        def fixed(node,scope,initial=0):
            if not isinstance(node,list):return original(node,scope,initial)
            value=Decimal(str(initial))
            for op in node:
                if op.key=='if':
                    if rt.condition(next(n.value for n in op.value if n.key=='limit'),scope):
                        value=Decimal(str(fixed([n for n in op.value if n.key!='limit'],scope,value)))
                    continue
                if op.key=='floor':value=value.to_integral_value(rounding=ROUND_FLOOR);continue
                rhs=Decimal(str(fixed(op.value,scope)))
                if op.key=='value':value=rhs
                elif op.key=='add':value+=rhs
                elif op.key=='subtract':value-=rhs
                elif op.key=='multiply':value*=rhs
                elif op.key=='divide':value/=rhs
                elif op.key=='min':value=max(value,rhs)
                elif op.key=='max':value=min(value,rhs)
                else:raise AssertionError(op.key)
                value=trunc(value)
            return float(value)
        rt.value=fixed
        for raw in ('0.00001','.33333','.99999','1.00001','1.33333','2.99999','3.00001'):
            y=Decimal(raw);l.variables.update(sol_pp_total_funds=float(y),sol_pp_total_basket=1)
            rt.run('sol_pp_finalize_display',l)
            positive=trunc(min(Decimal(2),max(Decimal(0),trunc(y-1)))/2)
            position=trunc(trunc(positive/2)+Decimal('.5')) if y>1 else trunc(min(Decimal(1),max(Decimal(0),y))/2)
            weight=int(trunc(position*10000))
            self.assertEqual(rt.value('sol_pp_total_cursor_left_display',l),weight,raw)
            self.assertEqual(rt.value('sol_pp_total_cursor_right_display',l),10000-weight,raw)


if __name__=='__main__':unittest.main()
