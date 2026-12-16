"""User-approved beta A + Engel only: frozen beta oracle and shipped target effects."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from test_sol_substitution import Runtime,Scope,parse
from sol_substitution import CORE,POPS,GROUPS,CONFIG,render_country_runtime,render_location_spending,render_values,render_modifiers
from sol_engel_runtime import ACTIVE_POOLS, GROUP_CLASS
from gen_market_unit_consumption import _load_good_rows
ROOT=Path(__file__).resolve().parents[1]
BASELINE=ROOT/'docs/analysis/beta_engel_no_identity_20261118/beta_source_6e8897f3.py'
BETA={'__file__':str(ROOT/'scripts/sol_substitution.py')}
exec(compile(BASELINE.read_text(encoding='utf-8'),str(BASELINE),'exec'),BETA)

class FactorRuntime(Runtime):
    def run(self,effect,scope):
        if effect=='sol_engel_prepare_location':
            for pop in ACTIVE_POOLS:
                for cls in ('need','daily','luxury'):
                    scope.variables[f'sol_engel_factor_{pop}_{cls}']=scope.variables.get('test_'+cls,1.)
            return
        return super().run(effect,scope)

class BetaEngelDiagnosticTests(unittest.TestCase):
    def rows_target(self,target):
        rows=_load_good_rows();kwargs={};spend={};profile=None
        if target=='sol_pp_compatibility_submod':
            import gen_sol_pp_compat as pp
            rows=pp._compat_good_rows();kwargs={'removed_goods':{'lumber'},'extra_goods':('silk',),'group_overrides':{'luxury_goods':[*GROUPS['luxury_goods'],'silk']}}
            spend={'removed_goods':{'lumber'},'extra_goods':pp.COMPAT_EXTRA_GOODS}
        elif target=='sol_jtg_compatibility_submod':
            import gen_sol_jtg_compat as jtg
            from sol_substitution_profile import load_jtg_profile
            rows=jtg._combined_good_rows(jtg._load_rows());profile=load_jtg_profile()
            kwargs={'profile':profile};spend={'profile':profile}
        elif target=='sol_mnt_compatibility_submod':
            import gen_sol_mnt_compat as mnt
            quantities={f'sol_unit_consumption_{p}_{g}':q[p] for g,price,q in rows for p in POPS}
            for n in parse(mnt.VALUES_OUTPUT.read_text(encoding='utf-8-sig')):
                key=n.key.removeprefix('REPLACE:')
                if key.startswith('sol_unit_consumption_'):quantities[key]=float(next(x.value for x in n.value if x.key=='value'))
            prices={n.key.removeprefix('REPLACE:'):float(next(x.value for x in n.value if x.key=='default_market_price')) for n in parse(mnt.GOODS_OUTPUT.read_text(encoding='utf-8-sig'))}
            rows=[(g,prices[g],{p:quantities[f'sol_unit_consumption_{p}_{g}'] for p in POPS}) for g,price,q in rows]
        return rows,kwargs,spend,profile

    def runtime(self,rows,kwargs,spend,profile,beta=False,target='stable'):
        rt=FactorRuntime(_load_good_rows())
        rt.target = target
        if target not in ('stable', 'sol_standalone'):
            rt.globals['sol_market_substitution_initialized'] = 1.
        if beta:
            saved_core,saved_hud=BETA['CORE'],BETA['HUD_GOODS']
            if target=='sol_pp_compatibility_submod':
                BETA['CORE']=[*saved_core,'silk']
                BETA['HUD_GOODS']=(*[g for g in saved_hud if g!='lumber'],'silk')
            try:text=BETA['render_country_runtime'](rows,**kwargs)+BETA['render_location_spending'](rows,**spend)
            finally:BETA['CORE'],BETA['HUD_GOODS']=saved_core,saved_hud
        else:
            text=(ROOT/'src/stable/in_game/common/scripted_effects/C_SOL_substitution.txt').read_text(encoding='utf-8-sig')
            if target=='sol_standalone':text=(ROOT/'src/sol_standalone/in_game/common/scripted_effects/C_SOL_substitution.txt').read_text(encoding='utf-8-sig')
            rel={'sol_pp_compatibility_submod':'zz_A_SOL_economy_effects.txt','sol_mnt_compatibility_submod':'zz_SOL_MnT_compat_effects.txt','sol_jtg_compatibility_submod':'zz_SOL_JTG_substitution.txt'}.get(target)
            if rel:text+='\n'+(ROOT/'src'/target/'in_game/common/scripted_effects'/rel).read_text(encoding='utf-8-sig')
            if target=='sol_jtg_compatibility_submod':text+='\n'+(ROOT/'src'/target/'in_game/common/scripted_effects/zz_A_SOL_economy_effects.txt').read_text(encoding='utf-8-sig')
        rt.effects={n.key.removeprefix('REPLACE:'):n.value for n in parse(text)}
        if not beta:
            rt.load_gc(target)
        rt.prices={g:price for g,price,q in rows};rt.quantities={f'sol_unit_consumption_{p}_{g}':q[p] for g,price,q in rows for p in POPS}
        values = BETA['render_values'] if beta else render_values
        modifiers = BETA['render_modifiers'] if beta else render_modifiers
        rt.script_values={n.key:n.value for n in parse(values(extra_goods=spend.get('extra_goods',()),profile=profile))}
        rt.auto_modifiers={n.key:n.value for n in parse(modifiers(extra_goods=spend.get('extra_goods',()),profile=profile))}
        return rt

    def scenario(self,rt,rows,shortage=False):
        goods=list(rt.prices);country=Scope('country',external={g:(-1. if i%7==0 else -.8 if i%5==0 else .35) for i,g in enumerate(goods)})
        for index,amount in enumerate((17,31)):
            weights={g:(.5 if i%2 else 1.5+.5*index) for i,g in enumerate(goods)}
            market=rt.market(weights,supplied=(set(goods[::2]) if shortage else None))
            loc=Scope('location',owner=country,market=market,pops={p:amount*(j+1) for j,p in enumerate(POPS)})
            country.locations.append(loc)
            for g,price,q in rows:
                for p in POPS:rt.maps[(f'sol_market_good_spending_{p}_{g}',id(market))]=q[p]*price*rt.maps['sol_market_consumes_'+g,id(market)]
            rt.sum_base_spending(market)
        return country

    def economic(self,c):
        return {k:v for k,v in c.variables.items() if k.startswith(('sol_sub_multiplier_','sol_sub_size_','sol_good_effective_','sol_sub_hud_'))}

    @pytest.mark.slow
    def test_five_shipped_targets_neutral_match_frozen_beta(self):
        for target in ('stable','sol_standalone','sol_pp_compatibility_submod','sol_mnt_compatibility_submod','sol_jtg_compatibility_submod'):
            rows,kwargs,spend,profile=self.rows_target(target)
            for shortage in (False,True):
                with self.subTest(target=target,shortage=shortage):
                    current=self.runtime(rows,kwargs,spend,profile,target=target);old=self.runtime(rows,kwargs,spend,profile,beta=True,target=target)
                    a=self.scenario(current,rows,shortage);b=self.scenario(old,rows,shortage)
                    # Frozen beta has the same membership when all externals are positive.
                    # Zero-external behavior is checked independently against the unified table.
                    a.external = b.external = {g: max(-.99, x) for g, x in a.external.items()}
                    for enabled in (True,True,False,True):
                        current.enabled=old.enabled=enabled
                        current.run('sol_refresh_country_substitution',a);old.run('sol_refresh_country_substitution',b)
                        # Apply only the new publication threshold to beta's independent
                        # result. Its next refresh and its spending engine see the same delta.
                        for good, _, _ in rows:
                            size_key = 'sol_sub_size_' + good
                            if size_key in b.variables and abs(b.variables[size_key]) < .02:
                                del b.variables[size_key]
                                b.variables['sol_good_effective_' + good] = b.variables['sol_sub_external_' + good]
                        actual, expected = self.economic(a), self.economic(b)
                        self.assertEqual(actual.keys(), expected.keys())
                        for key, value in expected.items():
                            if key.startswith('sol_sub_hud_'):
                                self.assertEqual(actual[key], value)
                            else:
                                self.assertAlmostEqual(actual[key], value, delta=.00001, msg=key)
                        for la,lb in zip(a.locations,b.locations):
                            spending = current.measure_unit_spending(la)
                            old.run('sol_compute_substitute_unit_spending',lb)
                            for pop in POPS:self.assertAlmostEqual(spending[pop],lb.variables['sol_unit_spending_'+pop])
                        self.assertFalse(current.local_context)
                        self.assertFalse(any(name.startswith(('sol_diet_','sol_engel_adjusted_','sol_sub_market_population_')) for name,key in current.maps))

    @pytest.mark.slow
    def test_ai_and_human_match_every_target_good_with_local_and_keyed_population(self):
        from sol_substitution import MARKET_SCHEMA
        self.assertEqual(len(set(MARKET_SCHEMA.values())), 4)
        for target, schema in MARKET_SCHEMA.items():
            rows, kwargs, spend, profile = self.rows_target(target)
            rt = self.runtime(rows, kwargs, spend, profile, target=target)
            markets = self.scenario(rt, rows, shortage=True).locations
            first, second = (loc.market for loc in markets)
            empty = rt.market(dict.fromkeys(rt.prices, 1))
            self.assertEqual(rt.maps['sol_market_substitute_cache', id(first)], schema)
            def solve(human, use_second, force_maps):
                country = Scope('country', human=human, external={g: (-1, -.4, .7)[i % 3]
                                                                 for i, g in enumerate(rt.prices)})
                for i, market in enumerate((first, second if use_second else first, None)):
                    pop = {p: (i+1)*(j+1)**(i+1) for j, p in enumerate(POPS)}
                    loc = Scope('location', owner=country, market=market, pops=pop)
                    loc.variables.update(test_need=.45+i, test_daily=1.4-.2*i, test_luxury=2.1-i*.25)
                    country.locations.append(loc)
                if force_maps:
                    country.locations.append(Scope('location', owner=country, market=empty))
                while len(country.locations) < 5:
                    country.locations.append(Scope('location', owner=country))
                rt.run('sol_refresh_country_substitution', country)
                self.assertFalse(rt.local_context)
                self.assertFalse(any(k.startswith(('sol_engel_adjusted_', 'sol_sub_market_population_')) for k, _ in rt.maps))
                return {k: country.variables.get(k, 0) for g in rt.prices if g not in kwargs.get('removed_goods', ())
                        for k in ('sol_sub_multiplier_'+g, 'sol_sub_size_'+g, 'sol_good_effective_'+g)}
            for multi in (False, True):
                reference = solve(True, multi, False)
                for human, force_maps in ((False, False), (True, True), (False, True)):
                    with self.subTest(target=target, multi=multi, human=human, force_maps=force_maps):
                        actual = solve(human, multi, force_maps)
                        for key, value in reference.items():
                            self.assertAlmostEqual(actual[key], value, places=5, msg=key)

    @pytest.mark.slow
    def test_shipped_spending_reader_selects_its_own_complete_schema(self):
        from sol_substitution import MARKET_SCHEMA
        for target, schema in MARKET_SCHEMA.items():
            rows, kwargs, spend, profile = self.rows_target(target)
            rt = self.runtime(rows, kwargs, spend, profile, target=target)
            country = self.scenario(rt, rows, shortage=True)
            loc = country.locations[0]
            country.variables.update({'sol_good_effective_'+g: i % 3 * .7 for i, g in enumerate(rt.prices)})
            expected = {}
            for pop in POPS:
                expected[pop] = sum(rt.maps['sol_market_good_spending_'+pop+'_'+g, id(loc.market)]
                                    * country.variables['sol_good_effective_'+g] for g, _, q in rows
                                    if round(q[pop], 5) > 0)
            for marker in (None, 1, *sorted(set(MARKET_SCHEMA.values()))):
                with self.subTest(target=target, marker=marker):
                    key = ('sol_market_substitute_cache', id(loc.market))
                    if marker is None:
                        rt.maps.pop(key)
                    else:
                        rt.maps[key] = marker
                    rt.maps.pop(('sol_country_market_spending_owner', id(loc.market)), None)
                    before = rt.operations['remove_local_variable']
                    spending = rt.measure_unit_spending(loc)
                    # The complete reader owns one additional local (the effective delta).
                    self.assertEqual(rt.operations['remove_local_variable'] - before, 2 * len(POPS)+1+(marker == schema))
                    for pop in POPS:
                        self.assertAlmostEqual(spending[pop], expected[pop], places=5)
                    self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_non_neutral_group_contribution_uses_budget_without_cancelling(self):
        rows=_load_good_rows();rt=self.runtime(rows,{}, {},None);country=self.scenario(rt,rows)
        for loc in country.locations:loc.variables.update(test_need=.5,test_daily=1.5,test_luxury=2.)
        rt.run('sol_refresh_country_substitution',country)
        # Independent beta equations, modified only by each group's class multiplier.
        base={g:0. for g in CORE};target={g:0. for g in CORE};f={'need':.5,'daily':1.5,'luxury':2.}
        for loc in country.locations:
            weights={g:(.5 if i%2 else 1.5+.5*country.locations.index(loc)) for i,g in enumerate(rt.prices)}
            for pop in POPS:
                current={g:0. for g in CORE};neutral=current.copy()
                from gen_whole_group_baskets import groups_for_pop
                for group,members in groups_for_pop(pop).items():
                    active=[g for g in members if weights[g]>0]
                    if not active:continue
                    total=sum(weights[g] for g in active);n=CONFIG['historical_sizes'][group]
                    for g in active:
                        current[g]+=n*weights[g]/total*f[GROUP_CLASS[group]]
                        neutral[g]+=n/len(active)
                for g,price,q in rows:
                    if neutral[g]>0:
                        amount=loc.pops[pop]*q[pop]*price;base[g]+=amount;target[g]+=amount*current[g]/neutral[g]
        for g in CORE:
            expected=target[g]/base[g] if base[g]>0 else 1.
            self.assertAlmostEqual(country.variables['sol_sub_multiplier_'+g],expected,msg=g)
            if 'sol_engel_total_good_'+g in country.variables:
                self.assertAlmostEqual(country.variables['sol_engel_total_good_'+g],target[g],msg='display must observe same reference T: '+g)
        self.assertTrue(any(abs(country.variables['sol_sub_multiplier_'+g]-1)>.1 for g in CORE))

    @pytest.mark.slow
    def test_shared_market_population_weighted_factors(self):
        rows=_load_good_rows();rt=self.runtime(rows,{}, {},None);c=self.scenario(rt,rows)
        first,second=c.locations;second.market=first.market
        first.variables.update(test_need=.5,test_daily=1.,test_luxury=2.)
        second.variables.update(test_need=1.5,test_daily=2.,test_luxury=.5)
        rt.run('sol_refresh_country_substitution',c)
        from gen_whole_group_baskets import groups_for_pop
        weighted={k:(17*first.variables['test_'+k]+31*second.variables['test_'+k])/48 for k in ('need','daily','luxury')}
        B={g:0. for g in CORE};T=B.copy();weights={g:(.5 if i%2 else 1.5) for i,g in enumerate(rt.prices)}
        for pop in POPS:
            cur={g:0. for g in CORE};neutral=cur.copy()
            for group,members in groups_for_pop(pop).items():
                active=members;total=sum(weights[g] for g in active)
                for g in active:
                    n=CONFIG['historical_sizes'][group];cur[g]+=n*weights[g]/total*weighted[GROUP_CLASS[group]];neutral[g]+=n/len(active)
            for g,price,q in rows:
                if neutral[g]>0:
                    amount=(first.pops[pop]+second.pops[pop])*q[pop]*price;B[g]+=amount;T[g]+=amount*cur[g]/neutral[g]
        for g in CORE:self.assertAlmostEqual(c.variables['sol_sub_multiplier_'+g],T[g]/B[g] if B[g]>0 else 1.,msg=g)

    @pytest.mark.slow
    def test_commoner_average_with_disjoint_occupations_and_soldier_drinks(self):
        from gen_whole_group_baskets import groups_for_pop
        rows = _load_good_rows()
        rt = self.runtime(rows, {}, {}, None)
        country = Scope('country')
        weights = dict.fromkeys(rt.prices, 1) | {'wine': 2, 'coffee': .5}
        market = rt.market(weights)
        census = [('laborers', 4, .5), ('peasants', 9, 2), ('soldiers', 2, 3)]
        for pop, count, factor in census:
            loc = Scope('location', owner=country, market=market, pops={pop: count})
            loc.variables.update(test_need=factor, test_daily=1, test_luxury=1/factor)
            country.locations.append(loc)
        rt.run('sol_refresh_country_substitution', country)
        total = sum(n for _, n, _ in census)
        averages = {'need': sum(n*f for _, n, f in census)/total,
                    'daily': 1, 'luxury': sum(n/f for _, n, f in census)/total}
        self.assertEqual(groups_for_pop('laborers'), groups_for_pop('peasants'))
        self.assertNotIn('luxury_drinks', groups_for_pop('peasants'))
        self.assertIn('luxury_drinks', groups_for_pop('soldiers'))
        for good, price, quantities in rows:
            expected = 0
            for pop, count, _ in census:
                current = neutral = 0
                for group, members in groups_for_pop(pop).items():
                    if good in members:
                        size = CONFIG['historical_sizes'][group]
                        current += size * weights[good] / sum(weights[g] for g in members) * averages[GROUP_CLASS[group]]
                        neutral += size / len(members)
                if neutral:
                    expected += count * quantities[pop] * price * current / neutral
            self.assertAlmostEqual(country.variables['sol_engel_total_good_'+good], expected, msg=good)
        self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_actual_curve_lookup_and_shared_pool_are_live(self):
        rows=_load_good_rows();rt=Runtime(rows);rt.neutral_engel=False
        c=self.scenario(rt,rows);first=c.locations[0]
        first.variables['test_y']=.5;c.locations=[first]
        rt.run('sol_refresh_country_substitution',c)
        before_multipliers={g:c.variables['sol_sub_multiplier_'+g] for g in CORE}
        before={p:tuple(first.variables[f'sol_engel_factor_{p}_{k}'] for k in ('need','daily','luxury')) for p in ACTIVE_POOLS}
        self.assertAlmostEqual(rt.value('sol_engel_commoners_y_display', first),.5)
        first.variables['test_y']=2.
        rt.run('sol_refresh_country_substitution',c)
        self.assertAlmostEqual(rt.value('sol_engel_commoners_y_display', first),2.)
        for p in ACTIVE_POOLS:
            after=tuple(first.variables[f'sol_engel_factor_{p}_{k}'] for k in ('need','daily','luxury'))
            self.assertNotEqual(before[p],after)
        self.assertNotEqual(before_multipliers,{g:c.variables['sol_sub_multiplier_'+g] for g in CORE})
        self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_empty_country_and_shipped_effects_have_no_identity_pipeline(self):
        rt=self.runtime(_load_good_rows(),{}, {},None);c=Scope('country')
        rt.run('sol_refresh_country_substitution',c)
        self.assertFalse(rt.local_context)
        for target in ('stable','sol_standalone','sol_pp_compatibility_submod','sol_mnt_compatibility_submod','sol_jtg_compatibility_submod'):
            for p in (ROOT/'src'/target/'in_game/common/scripted_effects').glob('*.txt'):
                text=p.read_text(encoding='utf-8-sig')
                self.assertNotIn('sol_diet_',text,str(p));self.assertNotIn('every_pop',text,str(p))
                self.assertNotIn('sol_sub_engel_only_',text,str(p))

if __name__=='__main__':unittest.main()
