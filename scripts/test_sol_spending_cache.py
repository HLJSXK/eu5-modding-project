"""Check market spending reuse, ownership isolation and refresh invalidation."""
import sys
import unittest
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from gen_market_unit_consumption import _load_good_rows
from sol_substitution import CORE, POPS
from test_sol_substitution import Runtime, Scope, parse

ROOT = Path(__file__).resolve().parent.parent


class CountingRuntime(Runtime):
    def __init__(self, rows, *, removed_goods=()):
        super().__init__(rows, removed_goods=removed_goods)
        self.spending_reads = 0
        self.cached_spending_reads = 0
        self.input_map_probes = 0

    def test(self, node, scope):
        if node.key == 'is_land' and getattr(scope, 'water', False):
            return node.value == 'no'
        if node.key in ('has_global_variable_map', 'is_key_in_global_variable_map'):
            name = node.value if isinstance(node.value, str) else node.value[0].value
            if name.startswith(('sol_market_base_spending_', 'sol_market_consumes_', 'sol_market_good_spending_')):
                self.input_map_probes += 1
        return super().test(node, scope)

    def value(self, node, scope, initial=0.):
        if isinstance(node, str) and node.startswith('global_variable_map(sol_market_good_spending_'):
            self.spending_reads += 1
        if isinstance(node, str) and node.startswith('global_variable_map(sol_country_market_spending_') and not node.startswith('global_variable_map(sol_country_market_spending_owner|'):
            self.cached_spending_reads += 1
        return super().value(node, scope, initial)


class SpendingCacheTests(unittest.TestCase):
    def fixture(self, rows=None, markets=1, locations=1, *, removed_goods=()):
        rows = _load_good_rows() if rows is None else rows
        rt = CountingRuntime(rows, removed_goods=removed_goods)
        country = Scope('country')
        market_scopes = [rt.market(dict.fromkeys(rt.prices, 1)) for _ in range(markets)]
        for index, market in enumerate(market_scopes):
            # Exercise legacy saves unless a case explicitly installs complete annual data.
            rt.maps.pop(('sol_market_substitute_cache', id(market)))
            for good, price, quantities in rows:
                for pop in POPS:
                    if round(quantities[pop], 5) > 0:
                        rt.maps[(f'sol_market_good_spending_{pop}_{good}', id(market))] = round(quantities[pop], 5) * price * (index + 1)
        country.locations = [Scope('location', owner=country, market=market_scopes[i % markets], pops={'nobles': i + 1}) for i in range(locations)]
        return rows, rt, country, market_scopes

    def expected(self, rows, rt, country, market, pop):
        return sum(rt.maps.get((f'sol_market_good_spending_{pop}_{good}', id(market)), 0.)
                   * (country.variables.get('sol_good_effective_' + good, 1.) if good in CORE else 1.)
                   for good, _, quantities in rows if round(quantities[pop], 5) > 0)

    def assert_spending(self, rows, rt, location, spending):
        for pop in POPS:
            self.assertAlmostEqual(spending[pop],
                                   self.expected(rows, rt, location.owner, location.market, pop))
        self.assertFalse(location.local)

    @pytest.mark.slow
    def test_large_country_reads_each_market_basket_once(self):
        rows, rt, country, markets = self.fixture(markets=3, locations=180)
        for index, good in enumerate(CORE):
            country.variables['sol_good_effective_' + good] = (index + 1) / len(CORE)
        for location in country.locations:
            spending = rt.measure_unit_spending(location)
            self.assert_spending(rows, rt, location, spending)
        pairs = sum(round(q[pop], 5) > 0 for _, _, q in rows for pop in POPS)
        self.assertEqual(rt.spending_reads, len(markets) * pairs)
        self.assertEqual(pairs, 246)
        # A location-level basket loop would perform 180 * 246 reads here.
        self.assertEqual(rt.spending_reads, 738)
        self.assertEqual(rt.cached_spending_reads, len(country.locations) * len(POPS))
        for market in markets:
            self.assertFalse(market.local)
            self.assertFalse(market.variables)
            self.assertIs(rt.maps[('sol_country_market_spending_owner', id(market))], country)

    @pytest.mark.slow
    def test_solve_reads_seven_values_once_only_for_a_verified_single_market(self):
        source = ROOT / 'src/stable/in_game/common/scripted_effects/A_SOL_economy_effects.txt'
        effects = {n.key: n.value for n in parse(source.read_text(encoding='utf-8-sig'))}
        cleanup = [n for n in effects['sol_solve_country_pop_demand'] if n.key == 'remove_local_variable']
        for enabled in (True, False):
            rows, rt, country, markets = self.fixture(markets=2, locations=6)
            rt.effects['sol_prepare_single_market_spending'] = effects['sol_prepare_single_market_spending']
            rt.enabled = enabled
            for market in markets:
                rt.refresh_factors(market)
                rt.sum_base_spending(market)
            for count in (1, 2, 0, 1):
                with self.subTest(enabled=enabled, markets=count):
                    for i, site in enumerate(country.locations):
                        site.market = markets[i % count] if count and i else None
                    rt.local_context['sol_ctx_funds_ready'] = 1
                    rt.cached_spending_reads = 0
                    rt.run('sol_refresh_country_substitution', country)
                    self.assertEqual('sol_ctx_single_market_spending_ready' in rt.local_context, count == 1)
                    self.assertEqual(rt.cached_spending_reads, 7 if count == 1 else 0)
                    baseline_calls = rt.operations['sol_compute_substitute_unit_spending']
                    results = [rt.measure_unit_spending(site) for site in country.locations]
                    expected_calls = 5 if count == 2 else 0
                    self.assertEqual(rt.operations['sol_compute_substitute_unit_spending'] - baseline_calls, expected_calls)
                    self.assertEqual(rt.cached_spending_reads, 7 if count == 1 else expected_calls * 7)
                    self.assertEqual(results[0], dict.fromkeys(POPS, 0))
                    orphan = Scope('location', market=markets[0])
                    self.assertEqual(rt.measure_unit_spending(orphan), dict.fromkeys(POPS, 0))
                    maps = rt.maps.copy()
                    rt.execute(cleanup, country)
                    self.assertFalse(rt.local_context)
                    self.assertEqual(results, [rt.measure_unit_spending(site) for site in country.locations])
                    self.assertEqual(rt.maps, maps)
                    for market in markets[:count]:
                        self.assertIs(rt.maps['sol_country_market_spending_owner', id(market)], country)

            for site in country.locations:
                site.market = markets[0]
                site.water = True
            rt.local_context['sol_ctx_funds_ready'] = 1
            rt.cached_spending_reads = 0
            rt.run('sol_refresh_country_substitution', country)
            self.assertNotIn('sol_ctx_single_market_spending_ready', rt.local_context)
            self.assertNotIn(('sol_country_market_spending_owner', id(markets[0])), rt.maps)
            self.assertEqual(rt.cached_spending_reads, 0)
            rt.execute(cleanup, country)
            self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_shared_market_rebuilds_when_country_changes(self):
        rows, rt, country, markets = self.fixture()
        location = country.locations[0]
        country.variables['sol_good_effective_cloth'] = .25
        other = Scope('country', variables={'sol_good_effective_cloth': 1.5})
        other_location = Scope('location', owner=other, market=markets[0])
        other.locations = [other_location]
        pairs = sum(round(q[pop], 5) > 0 for _, _, q in rows for pop in POPS)
        by_location = {}
        for expected_reads, current in ((pairs, location), (pairs, location),
                                        (2 * pairs, other_location), (3 * pairs, location)):
            spending = rt.measure_unit_spending(current)
            by_location[current] = spending['nobles']
            self.assert_spending(rows, rt, current, spending)
            self.assertEqual(rt.spending_reads, expected_reads)
        self.assertNotEqual(by_location[location], by_location[other_location])

    @pytest.mark.slow
    def test_country_refresh_invalidates_same_owner_cache(self):
        rows, rt, country, markets = self.fixture()
        location = country.locations[0]
        rt.refresh_factors(markets[0])
        rt.sum_base_spending(markets[0])
        rt.run('sol_refresh_country_substitution', country)
        spending = rt.measure_unit_spending(location)
        before = spending['nobles']
        country.external['cloth'] = -.75
        # The country's new factors and changed market cost must both be used.
        rt.maps[('sol_market_good_spending_nobles_cloth', id(markets[0]))] *= 2
        rt.sum_base_spending(markets[0])
        rt.run('sol_refresh_country_substitution', country)
        self.assertNotIn(('sol_country_market_spending_owner', id(markets[0])), rt.maps)
        rt.spending_reads = 0
        spending = rt.measure_unit_spending(location)
        self.assert_spending(rows, rt, location, spending)
        self.assertNotEqual(before, spending['nobles'])
        self.assertEqual(rt.spending_reads, sum(q[p] > 0 for g, _, q in rows if g == "cloth" for p in POPS))
        rt.run('sol_clear_country_substitution', country)
        self.assertFalse(any(name.startswith('sol_country_market_spending_') and target == id(markets[0]) for name, target in rt.maps))

    @pytest.mark.slow
    def test_world_market_refresh_invalidates_after_price_or_supply_change(self):
        from gen_market_unit_consumption import _generate_refresh_block
        rows, rt, country, markets = self.fixture()
        location, market = country.locations[0], markets[0]
        country.variables['sol_good_effective_cloth'] = .4
        spending = rt.measure_unit_spending(location)
        # Execute the actual generated refresh prefix, before its price/supply
        # calculations. The fixture supplies their resulting raw spending map.
        refresh = parse(_generate_refresh_block(rows))[0]
        world_loop = next(node for node in refresh.value if node.key == 'every_market_in_world')
        prefix = [node for node in world_loop.value if node.key == 'save_scope_as' or
                  (node.key == 'remove_from_global_variable_map' and node.value[0].value == 'sol_country_market_spending_owner')]
        spending_key = ('sol_market_good_spending_nobles_cloth', id(market))
        for change, new_cost in (('price', rt.maps[spending_key] / 2), ('supply', 0.)):
            with self.subTest(change=change):
                before = spending['nobles']
                rt.execute(prefix, market)
                self.assertNotIn(('sol_country_market_spending_owner', id(market)), rt.maps)
                rt.maps[spending_key] = new_cost
                rt.spending_reads = 0
                spending = rt.measure_unit_spending(location)
                self.assert_spending(rows, rt, location, spending)
                self.assertNotEqual(before, spending['nobles'])
                self.assertEqual(rt.spending_reads, 246)
                # Reuse resumes after rebuilding; no country refresh is needed.
                rt.measure_unit_spending(location)
                self.assertEqual(rt.spending_reads, 246)

    @pytest.mark.slow
    def test_annual_base_and_delta_match_sparse_full_basket(self):
        from gen_market_unit_consumption import _generate_refresh_block
        rows, rt, country, (market,) = self.fixture()
        location = country.locations[0]
        # Execute the actual annual producer with supply above/below the price cap.
        class MarketRuntime(CountingRuntime):
            def value(self, node, scope, initial=0.):
                if isinstance(node, str) and node.startswith('goods_supply_in_market(goods:'):
                    return int(node != 'goods_supply_in_market(goods:wine)')
                return super().value(node, scope, initial)

        rt = MarketRuntime(rows)
        market.prices = {g: p * (1.25 if i % 2 else .75) for i, (g, p, _) in enumerate(rows)}
        body = next(n.value for n in parse(_generate_refresh_block(rows))[0].value if n.key == 'every_market_in_world')
        rt.execute(body, market)
        for pop in POPS:
            total = sum(rt.maps.get((f'sol_market_good_spending_{pop}_{g}', id(market)), 0) for g, _, _ in rows)
            if pop == 'tribesmen':
                self.assertNotIn(('sol_market_base_spending_tribesmen', id(market)), rt.maps)
                self.assertEqual(total, 0)
            else:
                self.assertAlmostEqual(rt.maps['sol_market_base_spending_'+pop, id(market)], total)
        self.assertFalse(rt.local_context)
        rt.spending_reads = 0
        marker = ('sol_market_substitute_cache', id(market))
        schema = rt.maps[marker]
        for label, effective in [('neutral', {}), ('dead zone', {'cloth': 1}),
                                 ('positive/negative and shortage', {'cloth': 1.25, 'leather': .5, 'wine': 2})]:
            country.variables = {'sol_good_effective_'+g: value for g, value in effective.items()}
            for fast in (True, False):
                with self.subTest(case=label, fast=fast):
                    if fast:
                        rt.maps[marker] = schema
                    else:
                        rt.maps[marker] = 1
                    rt.maps.pop(('sol_country_market_spending_owner', id(market)), None)
                    rt.spending_reads = 0
                    rt.input_map_probes = 0
                    self.assertNotIn('sol_sub_size_cloth', country.variables)
                    spending = rt.measure_unit_spending(location)
                    self.assert_spending(rows, rt, location, spending)
                    self.assertEqual(rt.input_map_probes == 0, fast)
                    if fast:
                        reads = sum((f'sol_market_good_spending_{p}_{g}', id(market)) in rt.maps
                                    for g, factor in effective.items() if factor != 1 and g != 'wine' for p in POPS)
                        self.assertEqual(rt.spending_reads, reads)
                    else:
                        self.assertGreater(rt.spending_reads, 0)
                    before = rt.operations.copy()
                    rt.measure_unit_spending(location)
                    self.assertEqual(rt.operations['set_local_variable'] - before['set_local_variable'], 7)
        # With a legacy basket, skip an explicitly unavailable good even when
        # its stale cost is positive. A missing supply key still permits use.
        rt.maps.pop(('sol_market_good_spending_nobles_cloth', id(market)))
        wine_key = ('sol_market_good_spending_nobles_wine', id(market))
        rt.maps[wine_key] = 10
        totals = []
        for supplied in (False, None):
            if supplied is None:
                rt.maps.pop(('sol_market_consumes_wine', id(market)))
            rt.maps.pop(('sol_country_market_spending_owner', id(market)), None)
            spending = rt.measure_unit_spending(location)
            totals.append(spending['nobles'])
        self.assertAlmostEqual(totals[1]-totals[0], 20)

    @pytest.mark.slow
    def test_missing_market_or_owner_resets_all_location_totals(self):
        _, rt, country, _ = self.fixture()
        location = country.locations[0]
        rt.measure_unit_spending(location)
        reads = rt.spending_reads
        market = location.market
        for missing in ('market', 'owner'):
            location.market, location.owner = market, country
            setattr(location, missing, None)
            spending = rt.measure_unit_spending(location)
            self.assertEqual([spending[pop] for pop in POPS], [0.] * len(POPS))
            self.assertEqual(rt.spending_reads, reads)

    @pytest.mark.slow
    def test_absent_map_and_absent_market_key_contribute_zero(self):
        rows, rt, country, markets = self.fixture()
        for key in list(rt.maps):
            if key[0].startswith('sol_market_good_spending_'):
                rt.maps.pop(key)
        # A map can exist globally without an entry for this market.
        rt.maps[('sol_market_good_spending_nobles_cloth', id(Scope('market')))] = 999
        location = country.locations[0]
        spending = rt.measure_unit_spending(location)
        self.assert_spending(rows, rt, location, spending)
        self.assertEqual(rt.spending_reads, 0)

    @pytest.mark.slow
    def test_pp_zero_lumber_and_neutral_extra_good(self):
        from gen_sol_pp_compat import _compat_good_rows
        rows, rt, country, markets = self.fixture(_compat_good_rows(), locations=3, removed_goods={'lumber'})
        country.variables.update(sol_good_effective_cloth=.25, sol_good_effective_victuals=20)
        rt.maps[('sol_market_good_spending_nobles_lumber', id(markets[0]))] = 999
        for location in country.locations:
            spending = rt.measure_unit_spending(location)
            self.assert_spending(rows, rt, location, spending)
        pairs = sum(round(q[pop], 5) > 0 for _, _, q in rows for pop in POPS)
        self.assertEqual(rt.spending_reads, pairs)

    @pytest.mark.slow
    def test_jtg_extra_quantities_and_mnt_calibrated_quantities(self):
        from gen_sol_jtg_compat import _combined_good_rows, _load_rows
        base = _load_good_rows()
        values_file = ROOT / 'src/sol_mnt_compatibility_submod/in_game/common/script_values/zz_SOL_MnT_market_unit_consumption_values.txt'
        values = {node.key.removeprefix('REPLACE:'): float(node.value[0].value)
                  for node in parse(values_file.read_text(encoding='utf-8-sig'))
                  if node.key.removeprefix('REPLACE:').startswith('sol_unit_consumption_')}
        mnt = [(good, price, {pop: values.get(f'sol_unit_consumption_{pop}_{good}', 0.) for pop in POPS})
               for good, price, _ in base]
        for label, compatible in (('JTG', _combined_good_rows(_load_rows())), ('M&T', mnt)):
            with self.subTest(target=label):
                rows, rt, country, _ = self.fixture(compatible, locations=8)
                country.variables.update({'sol_good_effective_' + good: .4 for good in CORE})
                for location in country.locations:
                    spending = rt.measure_unit_spending(location)
                    self.assert_spending(rows, rt, location, spending)
                pairs = sum(round(q[pop], 5) > 0 for _, _, q in rows for pop in POPS)
                self.assertEqual(rt.spending_reads, pairs)


if __name__ == '__main__':
    unittest.main()
