"""Independent budget oracle and offline generated-effect checks (not engine tests)."""
import random
import sys
import unittest
from pathlib import Path
from decimal import Decimal, ROUND_DOWN

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from sol_substitution import CORE, POPS, response
from gen_whole_group_baskets import groups_for_pop
from gen_market_unit_consumption import _load_good_rows
from test_sol_substitution import Runtime, Scope, parse


def oracle(groups, quantities, prices, external, weights, supplied, market_prices=None):
    """Independent quantity-preference allocation with a nominal money constraint."""
    market_prices=prices if market_prices is None else market_prices
    memberships={g:sum(g in members for members in groups.values()) for g in quantities}
    supported={g for g in quantities if g in supplied and weights[g]>0 and external[g]>0}
    allocated=dict.fromkeys(quantities,0)
    for members in groups.values():
        active=[g for g in members if g in supported]
        budget=sum(quantities[g]*prices[g]/memberships[g] for g in members if g in quantities)
        preferences={g:quantities[g]*external[g]*weights[g]/memberships[g] for g in active if prices[g]>0}
        cost=sum(preferences[g]*max(0,market_prices[g]) for g in preferences)
        if cost>0 and budget>0:
            for g in preferences:
                allocated[g]+=budget*preferences[g]/cost
    return {g:allocated[g]/quantities[g] if quantities[g]>0 else 1.
            for g in quantities}


class BudgetTests(unittest.TestCase):
    def test_five_actual_target_effects(self):
        import gen_sol_pp_compat as pp
        import gen_sol_mnt_compat as mnt
        import gen_sol_jtg_compat as jtg
        from sol_substitution_profile import load_jtg_profile
        root = Path(__file__).resolve().parents[1]
        base = root/'src/stable/in_game/common'
        read = lambda p: p.read_text(encoding='utf-8-sig')
        for target in ('stable','sol_standalone','sol_pp_compatibility_submod',
                       'sol_mnt_compatibility_submod','sol_jtg_compatibility_submod'):
            with self.subTest(target=target):
                rows = _load_good_rows()
                groups = groups_for_pop('nobles')
                extra_effect = None
                if target == 'sol_pp_compatibility_submod':
                    rows = pp._compat_good_rows()
                    groups = groups_for_pop('nobles', {'lumber'})
                    groups['luxury_goods'] = [*groups['luxury_goods'], 'silk']
                    extra_effect = pp.EFFECTS_OUTPUT
                elif target == 'sol_mnt_compatibility_submod':
                    quantities = {'sol_unit_consumption_'+pop+'_'+g: round(float(q[pop]),5) for g,_,q in rows for pop in POPS}
                    quantities.update({n.key.removeprefix('REPLACE:'): float(next(x.value for x in n.value if x.key == 'value'))
                                  for n in parse(read(mnt.VALUES_OUTPUT)) if n.key.removeprefix('REPLACE:').startswith('sol_unit_consumption_')})
                    prices = {n.key.removeprefix('REPLACE:'): float(next(x.value for x in n.value if x.key == 'default_market_price'))
                              for n in parse(read(mnt.GOODS_OUTPUT))}
                    rows = [(g, prices[g], {pop: quantities['sol_unit_consumption_'+pop+'_'+g] for pop in POPS}) for g in CORE]
                    extra_effect = mnt.EFFECTS_OUTPUT
                elif target == 'sol_jtg_compatibility_submod':
                    rows = jtg._combined_good_rows(jtg._load_rows())
                    profile = load_jtg_profile()
                    groups = groups_for_pop('nobles', profile=profile)
                    extra_effect = jtg.SUBSTITUTION_OUTPUT if hasattr(jtg, 'SUBSTITUTION_OUTPUT') else jtg.TARGET_ROOT/'in_game/common/scripted_effects/zz_SOL_JTG_substitution.txt'
                for neutral in (True, False, 'market', 'shortage', 'empty'):
                    rt = Runtime(_load_good_rows())
                    rt.load_gc(target)
                    rt.prices = {g: float(p) for g,p,_ in rows}
                    rt.quantities = {'sol_unit_consumption_'+pop+'_'+g: round(float(q[pop]),5) for g,_,q in rows for pop in POPS}
                    effect_path = (root/'src'/target/'in_game/common/scripted_effects/C_SOL_substitution.txt') if extra_effect is None else base/'scripted_effects/C_SOL_substitution.txt'
                    texts = [read(effect_path)]
                    if extra_effect:
                        texts.append(read(extra_effect))
                    for text in texts:
                        rt.effects.update({n.key.removeprefix('REPLACE:'): n.value for n in parse(text)})
                    for path in (root/'src'/target/'in_game/common/script_values').glob('*.txt'):
                        rt.script_values.update({n.key.removeprefix('REPLACE:'): n.value for n in parse(read(path))})
                    for path in (root/'src'/target/'in_game/common/auto_modifiers').glob('*.txt'):
                        rt.auto_modifiers.update({n.key.removeprefix('REPLACE:'): n.value for n in parse(read(path))})
                    if target == 'sol_jtg_compatibility_submod':
                        rt.script_values.update({n.key.removeprefix('REPLACE:'): n.value for n in parse(read(jtg.SUBSTITUTION_VALUES_OUTPUT))})
                        rt.auto_modifiers.update({n.key.removeprefix('REPLACE:'): n.value for n in parse(read(jtg.SUBSTITUTION_MODIFIERS_OUTPUT))})
                    goods = set(g for members in groups.values() for g in members)
                    e = {g: (.25 if i%2 else 2.) for i,g in enumerate(sorted(rt.prices))}
                    w = {g: (1. if neutral is True else [.25,.5,1.,2.][i%4]) for i,g in enumerate(sorted(rt.prices))}
                    country = Scope('country', diet={g:v-1 for g,v in e.items()}, external={g:7. for g in e})
                    supplied=set(rt.prices) if neutral not in ('shortage','empty') else {g for i,g in enumerate(sorted(rt.prices)) if neutral=='shortage' and i%2==0}
                    country.locations = [Scope('location', owner=country, market=rt.market(w,supplied=supplied), pops={'nobles':100})]
                    current_prices = {g:p * ([.4,1.,2.,4.][i%4] if isinstance(neutral,str) else 1.) for i,(g,p) in enumerate(rt.prices.items())}
                    country.locations[0].market.prices = current_prices
                    rt.run('sol_refresh_country_substitution',country)
                    q = {g:rt.quantities['sol_unit_consumption_nobles_'+g] for g in goods}
                    expected = oracle(groups,q,rt.prices,e,w,supplied,current_prices)
                    for g in goods:
                        self.assertAlmostEqual(country.variables['sol_sub_multiplier_'+g],expected[g],places=10)
                    before = sum(q[g]*rt.prices[g] for g in goods)
                    after = sum(q[g]*current_prices[g]*country.variables['sol_sub_multiplier_'+g] for g in goods if g in supplied)
                    memberships={g:sum(g in members for members in groups.values()) for g in goods}
                    served=sum(sum(q[g]*rt.prices[g]/memberships[g] for g in members)
                               for members in groups.values() if any(g in supplied for g in members))
                    self.assertAlmostEqual(served,after,places=10)
                    self.assertAlmostEqual(country.variables['sol_sub_unmet_budget_total'],100*(before-served),places=8)
                print('Actual emitted effect executed:',target,'neutral + price shock + partial shortage + fully missing budget')

    def test_market_price_counterexample_and_shortage_boundary(self):
        q={'a':1.,'b':1.}; base={'a':1.,'b':1.}; market={'a':4.,'b':1.}
        w={'a':.25,'b':1.}; e={'a':1.,'b':1.}; groups={'group':['a','b']}
        result=response(w,set(q),groups,quantities=q,prices=base,external=e,market_prices=market)
        self.assertEqual(result,{'a':.25,'b':1.})
        self.assertAlmostEqual(sum(q[g]*market[g]*result[g] for g in q),2.)
        self.assertEqual(result,oracle(groups,q,base,e,w,set(q),market))
        missing=response(w,{'b'},groups,quantities=q,prices=base,external=e,market_prices=market)
        self.assertEqual(missing['b'],2.)  # Missing A's target budget is retained and goes to B.
        zero=response(w,set(q),groups,quantities=q,prices=base,external=e,market_prices=dict.fromkeys(q,0.))
        self.assertEqual(zero,dict.fromkeys(q,0.))  # No cost denominator: retain unmet budget and allocate zero.

    def test_random_market_price_group_conservation(self):
        rng=random.Random(20261114)
        groups={'one':['a','b','c'],'two':['b','c','d']}
        for _ in range(100):
            q={g:rng.uniform(.0001,5) for g in 'abcd'}
            base={g:rng.uniform(.1,10) for g in q}
            market={g:base[g]*rng.uniform(.2,5) for g in q}
            external={g:rng.uniform(.1,3) for g in q}
            weights={g:rng.choice((.25,.5,1.,1.5,2.)) for g in q}
            r=response(weights,set(q),groups,quantities=q,prices=base,external=external,market_prices=market)
            expected=oracle(groups,q,base,external,weights,set(q),market)
            for g in q: self.assertAlmostEqual(r[g],expected[g])
            self.assertAlmostEqual(sum(q[g]*market[g]*r[g] for g in q),sum(q[g]*base[g] for g in q))

    def test_two_goods_and_random_overlap(self):
        groups = {'one': ['a', 'b']}
        actual = response(dict(a=.5,b=1), {'a','b'}, groups,
                          quantities=dict(a=1,b=1), prices=dict(a=1,b=5))
        expected = oracle(groups, dict(a=1,b=1), dict(a=1,b=5),
                          dict(a=1,b=1), dict(a=.5,b=1), {'a','b'})
        self.assertEqual(expected, dict(a=6/11,b=12/11))
        self.assertEqual(actual, expected)
        self.assertEqual(oracle(groups, {'a': 1, 'b': 5}, dict(a=1,b=1),
                                dict(a=1,b=1), dict(a=1,b=2), {'a','b'}),
                         {'a': 6/11, 'b': 12/11})
        rng = random.Random(4815)
        for _ in range(100):
            goods = list('abcd')
            groups = {'x': list('abc'), 'y': list('bcd'), 'single': ['a']}
            q = {g: rng.uniform(.001, 3) for g in goods}
            p = {g: rng.uniform(.1, 20) for g in goods}
            e = {g: rng.choice([0., .25, 1., 3.]) for g in goods}
            w = {g: rng.choice([.25, .5, 1., 2.]) for g in goods}
            supplied = {g for g in goods if rng.random() > .3}
            expected = oracle(groups, q, p, e, w, supplied)
            actual = response(w, supplied, groups, quantities=q, prices=p, external=e)
            for g in goods:
                self.assertAlmostEqual(actual[g], expected[g])
            # Only supplied goods receive the allocation; an empty group keeps
            # its entire target as unmet; zero preference creates no fallback spending.
            memberships={g:sum(g in members for members in groups.values()) for g in goods}
            served_budget=sum(sum(q[g]*p[g]/memberships[g] for g in members)
                              for members in groups.values() if any(g in supplied and e[g]>0 for g in members))
            supplied_cost=sum(q[g]*p[g]*actual[g] for g in supplied)
            self.assertAlmostEqual(served_budget,supplied_cost)
            neutral = response(dict.fromkeys(goods, 1), supplied, groups, quantities=q, prices=p, external=e)
            neutral_expected=oracle(groups,q,p,e,dict.fromkeys(goods,1),supplied)
            for g in goods: self.assertAlmostEqual(neutral[g],neutral_expected[g])

    def test_generated_multimarket_external_and_lifecycle(self):
        rows = _load_good_rows()
        rt = Runtime(rows)
        external = {g: (.25 if i % 2 else 2.) for i, g in enumerate(CORE)}
        country = Scope('country', diet={g: e-1 for g,e in external.items()}, external={g:7. for g in external})
        market_prices={g:p * (2. if i%2 else .5) for i,(g,p) in enumerate(rt.prices.items())}
        scenarios = []
        rng = random.Random(9)
        for population in (90, 30):
            weights = {g: rng.choice([.25, .5, 1., 2.]) for g in CORE}
            market = rt.market(weights)
            market.prices=market_prices
            country.locations.append(Scope('location', market=market, owner=country, pops={'nobles': population}))
            q = {g: rt.quantities['sol_unit_consumption_nobles_'+g] for g in CORE}
            expected = oracle(groups_for_pop('nobles'), q, rt.prices, external, weights, set(CORE), market_prices)
            scenarios.append((population, q, expected))
        rt.run('sol_refresh_country_substitution', country)
        for g in CORE:
            denominator = sum(n*q[g] for n,q,_ in scenarios)
            expected = sum(n*q[g]*r[g] for n,q,r in scenarios)/denominator if denominator else 1
            self.assertAlmostEqual(country.variables['sol_sub_multiplier_'+g], expected)
        before = sum(n*q[g]*rt.prices[g] for n,q,_ in scenarios for g in CORE)
        after = sum(n*q[g]*market_prices[g]*country.variables['sol_sub_multiplier_'+g] for n,q,_ in scenarios for g in CORE)
        self.assertAlmostEqual(before, after)
        snapshot = {g: country.variables['sol_good_effective_'+g] for g in CORE}
        rt.run('sol_refresh_country_substitution', country)
        for g in CORE:
            self.assertAlmostEqual(country.variables['sol_good_effective_'+g], snapshot[g])
        rt.enabled = False
        rt.run('sol_refresh_country_substitution', country)
        rt.enabled = True
        rt.run('sol_refresh_country_substitution', country)
        for g in CORE:
            self.assertAlmostEqual(country.variables['sol_good_effective_'+g], snapshot[g])

    def test_fully_missing_group_budget_ledger_and_cache_refresh(self):
        rows=_load_good_rows(); rt=Runtime(rows)
        country=Scope('country')
        market=rt.market(dict.fromkeys(CORE,1.), supplied=set())
        country.locations=[Scope('location',owner=country,market=market,pops={'nobles':100})]
        budget=sum(rt.quantities['sol_unit_consumption_nobles_'+g]*p for g,p in rt.prices.items())*100
        rt.run('sol_refresh_country_substitution',country)
        self.assertAlmostEqual(country.variables['sol_sub_unmet_budget_total'],budget)
        groups=groups_for_pop('nobles')
        self.assertAlmostEqual(sum(country.variables['sol_sub_unmet_budget_'+g] for g in groups),budget)
        self.assertFalse(rt.local_context)
        rt.run('sol_refresh_country_substitution',country)
        self.assertAlmostEqual(country.variables['sol_sub_unmet_budget_total'],budget)
        for g in CORE: rt.maps[('sol_market_consumes_'+g,id(market))]=1
        rt.run('sol_refresh_country_substitution',country)
        self.assertEqual(country.variables['sol_sub_unmet_budget_total'],0)
        for g in CORE: rt.maps[('sol_market_consumes_'+g,id(market))]=0
        country.external={g:1. for g in CORE}  # Legacy global demand is ignored by budgets.
        rt.run('sol_refresh_country_substitution',country)
        self.assertAlmostEqual(country.variables['sol_sub_unmet_budget_total'],budget)
        rt.enabled=False
        rt.run('sol_refresh_country_substitution',country)
        self.assertFalse(any(k.startswith('sol_sub_unmet_budget_') for k in country.variables))
        self.assertFalse(rt.local_context)

    def test_decimal_truncation_model_small_quantity_and_bound(self):
        # Explicit hypothetical truncation model; this does not assert engine rounding.
        d = Decimal
        trunc = lambda x: x.quantize(d('.00001'), rounding=ROUND_DOWN)
        q = [d('.00001'), d('.00005')]
        budgets = [trunc(trunc(d(100000)*v)*d(1)) for v in q]
        self.assertEqual(budgets, [d(1), d(5)])
        weighted = budgets[0]+budgets[1]*2
        r = [trunc(budgets[0]+budgets[1])/weighted,
             trunc(2*(budgets[0]+budgets[1]))/weighted]
        r = [trunc(v) for v in r]
        self.assertLessEqual(abs(sum(v*x for v,x in zip(q,r))-sum(q)), sum(q)*d('.00001'))
        rows = _load_good_rows()
        maximum = max(d(str(round(values[pop],5)))*d(str(price))*d(100000)
                      for _,price,values in rows for pop in POPS)
        self.assertLess(maximum, d(2)**31)
        print('Scaled maximum q*p0 (E=1):', maximum,
              '; preference E does not change this budget bound; engine numeric range is not proven here.')

    def test_operation_order_decimal_overlap(self):
        # Each arithmetic operation truncates, matching generated expression order.
        # ROUND_DOWN is a sensitivity model, not evidence of Jomini internals.
        d = Decimal
        tick = d('.00001')
        t = lambda x: x.quantize(tick, rounding=ROUND_DOWN)
        groups = {'x': list('abc'), 'y': list('abd'), 'z': list('acd')}
        memberships = {g: sum(g in m for m in groups.values()) for g in 'abcd'}
        q = dict(zip('abcd', map(d, ['.00001','.00005','.00009','.00002'])))
        p = dict(zip('abcd', map(d, ['1.00001','4.99999','2.00001','.99999'])))
        e = dict(zip('abcd', map(d, ['.25001','1.99999','3.00001','.99999'])))
        for weights in (dict.fromkeys('abcd', d(1)),
                        dict(zip('abcd', map(d, ['.49999','1.00001','1.99999','.25001'])))):
            current = dict.fromkeys('abcd', d(0))
            for members in groups.values():
                slices = {}
                budget = weighted = d(0)
                for g in members:
                    v = d(100000)
                    for factor in (q[g], p[g]):
                        v = t(v*factor)
                    v = t(v/d(memberships[g]))
                    slices[g] = v
                    budget = t(budget+v)
                    weighted = t(weighted+t(t(v*weights[g])*e[g]))
                for g in members:
                    v = t(t(weights[g]*e[g])*budget)
                    v = t(v/weighted)
                    v = t(v/d(memberships[g]))
                    current[g] = t(current[g]+v)
            exact = oracle(groups, q, p, e, weights, set('abcd'))
            error = max(abs(current[g]-exact[g]) for g in 'abcd')
            # Each ratio has two division truncations, each below one tick;
            # alpha splits can contribute up to three slices. Budget truncation
            # sensitivity is separately bounded from the minimum scaled budget.
            minimum = min(q[g]*p[g]*100000/d(memberships[g]) for g in 'abcd')
            tolerance = 6*tick + 12*tick/minimum
            self.assertLess(error, tolerance)
            # Weight-side E adds a truncation in each allocation numerator:
            # t(w*budget) becomes t(t(w*E)*budget); denominator accumulation
            # similarly uses two preference multiplications instead of one.
            # The explicit fixture ceiling therefore includes one extra output
            # lattice tick (three versus two). This is not a universal bound;
            # the independent minimum-budget analytic bound above remains.
            self.assertLessEqual(error, 3*tick)
            money_error = abs(sum(q[g]*p[g]*(current[g]-1) for g in 'abcd'))
            print('Decimal overlap max response error:', error,
                  'derived bound:', tolerance, 'budget drift:', money_error)
            # Equal price preferences still reflect E: compare with the
            # independent weight oracle instead of expecting neutral quantities.
            if all(w == 1 for w in weights.values()):
                self.assertGreater(current['c'], current['a'])


if __name__ == '__main__':
    unittest.main()
