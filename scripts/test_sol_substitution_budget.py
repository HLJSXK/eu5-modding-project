"""Check packaged substitution spending and the historical fixed-budget oracle."""
import random
import sys
import unittest
from decimal import Decimal, ROUND_DOWN

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from sol_substitution import CORE, POPS, response
from gen_whole_group_baskets import groups_for_pop
from gen_market_unit_consumption import _load_good_rows
import test_sol_beta_engel_diagnostic as diagnostic
from gen_sol_chain import TARGET_NAMES
from test_sol_substitution import Runtime, Scope, shipped_market_refresh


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
        fixtures = diagnostic.BetaEngelDiagnosticTests()
        for target in TARGET_NAMES:
            rows, kwargs, spending, profile = fixtures.rows_target(target)
            for condition in ("neutral", "hot", "shortage", "empty"):
                with self.subTest(target=target, condition=condition):
                    runtime = fixtures.runtime(rows, kwargs, spending, profile, target=target)
                    goods = set(runtime.prices)
                    weights = {good: (1. if condition == "neutral" else (.25, .5, 1., 2.)[i % 4])
                               for i, good in enumerate(sorted(goods))}
                    if condition == "empty":
                        supplied = set()
                    elif condition == "shortage":
                        supplied = set(sorted(goods)[::2])
                    else:
                        supplied = goods
                    external = {good: (0., .25, 1., 2.)[i % 4] for i, good in enumerate(sorted(goods))}
                    country = Scope("country", external={good: value - 1 for good, value in external.items()})
                    market = runtime.market(weights, supplied=supplied)
                    location = Scope("location", owner=country, market=market, pops={"nobles": 100})
                    country.locations = [location]
                    heat = {"coffee": 100, "tea": 70, "tobacco": 25} if condition != "neutral" else {}
                    outcomes = {"coffee": 1, "tobacco": -1} if heat else {}
                    location.variables.update({f"sol_obs_x_{good}": h for good, h in heat.items()})
                    country.variables.update({f"sol_obs_outcome_{good}": value for good, value in outcomes.items()})
                    groups = groups_for_pop("nobles", kwargs.get("removed_goods", ()), profile=profile)
                    for group, members in kwargs.get("group_overrides", {}).items():
                        if group in groups:
                            groups[group] = members
                    expected = response(weights, supplied, groups, profile=profile,
                                        removed_goods=kwargs.get("removed_goods", ()),
                                        obsession_heat=heat, obsession_outcomes=outcomes)

                    # Actual costs use current prices. Algorithm A uses reference prices for T/B.
                    costs = {}
                    for i, (good, price, _) in enumerate(rows):
                        costs[good] = runtime.quantities[f"sol_unit_consumption_nobles_{good}"] * price * (1 + i % 3)
                        runtime.maps[f"sol_market_good_spending_nobles_{good}", id(market)] = costs[good] if good in supplied else 0
                    runtime.sum_base_spending(market)
                    runtime.run("sol_refresh_country_substitution", country)
                    runtime.run("sol_compute_substitute_unit_spending", location)

                    expected_spending = 0.
                    for good in goods - kwargs.get("removed_goods", set()):
                        key = f"sol_sub_multiplier_{good}"
                        multiplier = expected[good]
                        self.assertAlmostEqual(country.variables[key], multiplier, msg=good)
                        delta = (multiplier - 1) * external[good]
                        effective = external[good] + (delta if abs(delta) >= .02 else 0)
                        if good in supplied:
                            expected_spending += costs[good] * effective
                    self.assertAlmostEqual(location.variables["sol_unit_spending_nobles"], expected_spending)
                    self.assertFalse(runtime.local_context)
                    self.assertFalse(any(name.startswith("sol_obs_sub_heat_") for name, _ in runtime.maps))

    def test_market_price_counterexample_and_shortage_boundary(self):
        q={'a':1.,'b':1.}; base={'a':1.,'b':1.}; market={'a':4.,'b':1.}
        w={'a':.25,'b':1.}; e={'a':1.,'b':1.}; groups={'group':['a','b']}
        result=oracle(groups,q,base,e,w,set(q),market)
        self.assertEqual(result,{'a':.25,'b':1.})
        self.assertAlmostEqual(sum(q[g]*market[g]*result[g] for g in q),2.)
        missing=oracle(groups,q,base,e,w,{'b'},market)
        self.assertEqual(missing['b'],2.)  # Missing A's target budget is retained and goes to B.
        zero=oracle(groups,q,base,e,w,set(q),dict.fromkeys(q,0.))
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
            r=oracle(groups,q,base,external,weights,set(q),market)
            self.assertAlmostEqual(sum(q[g]*market[g]*r[g] for g in q),sum(q[g]*base[g] for g in q))

    def test_two_goods_and_random_overlap(self):
        groups = {'one': ['a', 'b']}
        expected = oracle(groups, dict(a=1,b=1), dict(a=1,b=5),
                          dict(a=1,b=1), dict(a=.5,b=1), {'a','b'})
        self.assertEqual(expected, dict(a=6/11,b=12/11))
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
            actual = oracle(groups, q, p, e, w, supplied)
            # Only supplied goods receive the allocation; an empty group keeps
            # its entire target as unmet; zero preference creates no fallback spending.
            memberships={g:sum(g in members for members in groups.values()) for g in goods}
            served_budget=sum(sum(q[g]*p[g]/memberships[g] for g in members)
                              for members in groups.values() if any(g in supplied and e[g]>0 for g in members))
            supplied_cost=sum(q[g]*p[g]*actual[g] for g in supplied)
            self.assertAlmostEqual(served_budget,supplied_cost)
            self.assertTrue(all(actual[g] == 0 for g in set(goods) - supplied))

    def test_generated_multimarket_external_and_lifecycle(self):
        rows = _load_good_rows()
        rt = Runtime(rows)
        external = {g: (.25 if i % 2 else 2.) for i, g in enumerate(CORE)}
        country = Scope('country', external={g: e-1 for g, e in external.items()})
        market_prices={g:p * (2. if i%2 else .5) for i,(g,p) in enumerate(rt.prices.items())}
        scenarios = []
        rng = random.Random(9)
        for population in (90, 30):
            weights = {g: rng.choice([.25, .5, 1., 2.]) for g in CORE}
            market = rt.market(weights)
            market.prices=market_prices
            country.locations.append(Scope('location', market=market, owner=country, pops={'nobles': population}))
            q = {g: rt.quantities['sol_unit_consumption_nobles_'+g] for g in CORE}
            expected = response(weights, set(CORE), pop='nobles')
            scenarios.append((population, q, expected))
        rt.run('sol_refresh_country_substitution', country)
        for g in CORE:
            denominator = sum(n*q[g] for n,q,_ in scenarios)
            expected = sum(n*q[g]*r[g] for n,q,r in scenarios)/denominator if denominator else 1
            self.assertAlmostEqual(country.variables['sol_sub_multiplier_'+g], expected)
            delta = (expected - 1) * external[g]
            self.assertAlmostEqual(country.variables['sol_good_effective_'+g],
                                   external[g] + (delta if abs(delta) >= .02 else 0))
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

    def test_fully_missing_supply_and_cache_refresh(self):
        runtime = Runtime(_load_good_rows())
        runtime.effects["sol_oos_trace_global"] = []
        runtime.effects["sol_refresh_market_pop_demand_maps"] = shipped_market_refresh("stable")
        country = Scope("country")
        market = runtime.market(dict.fromkeys(CORE, 1.), supplied=set())
        location = Scope("location", owner=country, market=market, pops={"nobles": 100})
        country.locations = [location]
        total = sum(runtime.quantities[f"sol_unit_consumption_nobles_{good}"] * price
                    for good, price in runtime.prices.items())
        for supplied, expected in (({}, 0.), (dict.fromkeys(runtime.prices, 1), total), ({}, 0.)):
            market.supply = supplied
            runtime.run("sol_refresh_market_pop_demand_maps", country)
            runtime.run("sol_refresh_country_substitution", country)
            runtime.run("sol_compute_substitute_unit_spending", location)
            self.assertAlmostEqual(location.variables["sol_unit_spending_nobles"], expected)
            self.assertTrue(all(country.variables[f"sol_sub_multiplier_{g}"] == 1 for g in CORE))
            self.assertFalse(runtime.local_context)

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
