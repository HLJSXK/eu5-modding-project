"""Execute the B/E/T display decomposition without changing the applied demand."""
import sys
import unittest

if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')

from gen_market_unit_consumption import _load_good_rows
from gen_whole_group_baskets import groups_for_pop
from sol_engel_runtime import CLASSES,GROUP_CLASS,class_shares
from test_sol_substitution import Runtime,Scope,CORE,POPS


class ComponentRuntime(Runtime):
    def run(self,effect,scope):
        if effect=='sol_engel_prepare_location':
            for pop in POPS:
                for category in CLASSES:
                    scope.variables[f'sol_engel_factor_{pop}_{category}']=scope.factors.get((pop,category),scope.factors.get('all',1))
            return
        super().run(effect,scope)


class ComponentTests(unittest.TestCase):
    def fixture(self,factor=3,price_ratio=1/0.9):
        runtime=ComponentRuntime(_load_good_rows())
        market=runtime.market(dict.fromkeys(CORE,1));market.prices={g:p*price_ratio for g,p in runtime.prices.items()}
        country=Scope('country');location=Scope('location',owner=country,market=market,pops={'nobles':90})
        location.factors={'all':factor};country.locations=[location]
        return runtime,country,location

    def oracle(self,runtime,country):
        totals={g:[0.,0.,0.] for g in CORE}
        for location in country.locations:
            market=location.market
            for pop, amount in location.pops.items():
                groups=groups_for_pop(pop)
                members={g:sum(g in gs for gs in groups.values()) for g in CORE}
                quantities={g:runtime.quantities[f'sol_unit_consumption_{pop}_{g}'] for g in CORE}
                factors={c:location.factors.get((pop,c),location.factors.get('all',1)) for c in CLASSES}
                for good in CORE:
                    if quantities[good]<=0:continue
                    amount=amount*quantities[good]*market.prices[good]
                    totals[good][0]+=amount
                    totals[good][1]+=amount*sum(a*factors[c] for a,c in zip(class_shares(groups_for_pop(pop),{pop:list(groups)},pop,good),CLASSES))
                for group,goods in groups.items():
                    budget=sum(quantities[g]*runtime.prices[g]/members[g] for g in goods)
                    weights={g:runtime.maps[(f'sol_market_substitute_weight_{g}',id(market))]*max(0,1+country.diet.get(g,0))*runtime.maps[(f'sol_market_consumes_{g}',id(market))] for g in goods}
                    cost=sum(quantities[g]*market.prices[g]*weights[g]/members[g] for g in goods)
                    if cost<=0:continue
                    for good in goods:
                        totals[good][2]+=amount*quantities[good]*market.prices[good]*weights[good]*budget/cost/members[good]*factors[GROUP_CLASS[group]]
        return totals

    def test_large_engel_with_small_allocation_decrease(self):
        r,c,l=self.fixture();r.run('sol_refresh_country_substitution',c)
        self.assertAlmostEqual(c.variables['sol_sub_engel_multiplier_cloth'],3)
        self.assertAlmostEqual(c.variables['sol_sub_allocation_multiplier_cloth'],.9)
        self.assertAlmostEqual(c.variables['sol_sub_multiplier_cloth'],2.7)
        self.assertFalse(any(k.startswith('sol_sub_hud_good_') for k in c.variables))
        self.assertFalse(r.local_context)

    def test_total_neutral_can_still_show_allocation_increase_or_decrease(self):
        for engel,allocation in ((.5,2),(2,.5)):
            r,c,l=self.fixture(engel,1/allocation);r.run('sol_refresh_country_substitution',c)
            self.assertAlmostEqual(c.variables['sol_sub_multiplier_cloth'],1)
            self.assertAlmostEqual(r.auto_strength('cloth',c),0)
            self.assertAlmostEqual(c.variables['sol_sub_engel_multiplier_cloth'],engel)
            self.assertAlmostEqual(c.variables['sol_sub_allocation_multiplier_cloth'],allocation)
            c.variables.pop('sol_sub_size_cloth',None)
            self.assertEqual(r.value('sol_substitute_cloth_components_ready',c),1)
            self.assertEqual(any(k.startswith('sol_sub_hud_good_') for k in c.variables),allocation>1)

    def test_overlapping_groups_and_multiple_markets_match_independent_totals(self):
        r,c,l=self.fixture()
        l.factors={('nobles','need'):1,('nobles','daily'):2,('nobles','luxury'):3}
        second=Scope('location',owner=c,market=r.market(dict.fromkeys(CORE,1)|{'wine':2}),pops={'laborers':20})
        second.market.prices=dict(r.prices);second.factors={'all':.75};c.locations.append(second)
        expected=self.oracle(r,c);r.run('sol_refresh_country_substitution',c)
        for good,(base,engel,target) in expected.items():
            if base>0 and engel>0:
                self.assertAlmostEqual(c.variables['sol_sub_engel_multiplier_'+good],engel/base)
                self.assertAlmostEqual(c.variables['sol_sub_allocation_multiplier_'+good],target/engel)
                self.assertAlmostEqual(c.variables['sol_sub_multiplier_'+good],target/base)
                self.assertAlmostEqual(c.variables['sol_sub_engel_multiplier_'+good]*c.variables['sol_sub_allocation_multiplier_'+good],c.variables['sol_sub_multiplier_'+good])

    def test_positive_weights_leave_engel_basis_unchanged_and_uniform_income_scale_cancels(self):
        r,c,l=self.fixture();r.run('sol_refresh_country_substitution',c)
        engel=c.variables['sol_sub_engel_multiplier_cloth'];before=c.variables['sol_sub_allocation_multiplier_cloth']
        c.diet={'cloth':2};r.run('sol_refresh_country_substitution',c)
        self.assertEqual(c.variables['sol_sub_engel_multiplier_cloth'],engel)
        self.assertNotAlmostEqual(c.variables['sol_sub_allocation_multiplier_cloth'],before)
        allocation=c.variables['sol_sub_allocation_multiplier_cloth'];l.factors={'all':6};r.run('sol_refresh_country_substitution',c)
        self.assertAlmostEqual(c.variables['sol_sub_engel_multiplier_cloth'],engel*2)
        self.assertAlmostEqual(c.variables['sol_sub_allocation_multiplier_cloth'],allocation)

    def test_zero_reference_missing_old_save_disabled_and_empty_cleanup(self):
        r,c,l=self.fixture(0);r.run('sol_refresh_country_substitution',c)
        self.assertEqual(r.value('sol_substitute_cloth_components_ready',c),0)
        self.assertNotIn('sol_sub_allocation_multiplier_cloth',c.variables)
        c.variables={'sol_substitute_initialized':1,'sol_sub_multiplier_cloth':3,'sol_sub_hud_good_1':'SOL_LSHUD_GOOD_ICON_cloth'}
        r.run('sol_refresh_substitution_hud_goods',c)
        self.assertFalse(any(k.startswith('sol_sub_hud_good_') for k in c.variables))
        self.assertEqual(r.value('sol_substitute_cloth_components_ready',c),0)
        l.factors={'all':2};r.run('sol_refresh_country_substitution',c)
        self.assertEqual(r.value('sol_substitute_cloth_components_ready',c),1)
        r.enabled=False;r.run('sol_refresh_country_substitution',c)
        self.assertNotIn('sol_sub_components_initialized',c.variables)
        self.assertFalse(any(k.startswith(('sol_sub_engel_','sol_sub_allocation_')) for k in c.variables))
        c.locations=[];r.run('sol_clear_country_substitution',c)
        self.assertFalse(any(k.startswith('sol_sub_engel_only_') for k in c.variables))


if __name__=='__main__':unittest.main()
