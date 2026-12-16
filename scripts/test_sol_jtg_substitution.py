"""Execute emitted JTG effects with an independently configured arithmetic oracle."""
import sys
import unittest
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

import gen_sol_jtg_compat as jtg
from sol_substitution import render_country_runtime, render_location_spending, render_values, render_modifiers, POPS
from sol_substitution_profile import load_jtg_profile
from test_sol_substitution import Runtime, Scope, parse
from test_sol_beta_engel_diagnostic import BETA


class JtgRuntime(Runtime):
    def __init__(self):
        rows = jtg._combined_good_rows(jtg._load_rows())
        super().__init__(rows)
        self.target = "sol_jtg_compatibility_submod"
        self.globals['sol_market_substitution_initialized'] = 1.
        p = load_jtg_profile()
        self.effects = {n.key.removeprefix("REPLACE:"): n.value for n in parse(render_country_runtime(rows, profile=p) + render_location_spending(rows, profile=p))}
        # Override with the real compatibility entry points, including REPLACE operation wrappers.
        for n in parse(jtg._render_substitution_runtime(jtg._load_rows()) + jtg._render_effects(jtg._load_rows())):
            self.effects[n.key.removeprefix("REPLACE:")] = n.value
        self.quantities = {f"sol_unit_consumption_{pop}_{g}": q[pop] for g, _, q in rows for pop in POPS}
        self.prices = {g: price for g, price, _ in rows}
        self.maps, self.saved = {}, {}
        self.enabled = True
        self.script_values = {n.key: n.value for n in parse(render_values(profile=p))}
        self.auto_modifiers = {n.key: n.value for n in parse(render_modifiers(profile=p))}
        root = Path(__file__).resolve().parents[1]
        actual_values = (root / "src/stable/in_game/common/script_values/SOL_country_substitute_values.txt").read_text(encoding="utf-8-sig") + jtg.SUBSTITUTION_VALUES_OUTPUT.read_text(encoding="utf-8-sig")
        actual_modifiers = (root / "src/stable/in_game/common/auto_modifiers/SOL_substitute_global_modifiers.txt").read_text(encoding="utf-8-sig") + jtg.SUBSTITUTION_MODIFIERS_OUTPUT.read_text(encoding="utf-8-sig")
        nodes = parse(actual_modifiers)
        assert len(nodes) == len({n.key for n in nodes}) == 86
        self.auto_modifiers = {n.key: n.value for n in nodes}
        self.script_values = {n.key: n.value for n in parse(actual_values)}
        self.operations, self.local_context = Counter(), {}
        self.rows = rows


class JtgExecution(unittest.TestCase):
    @pytest.mark.slow
    def test_profile_only_values_match_shipped_lazy_budget_coefficients(self):
        profile = load_jtg_profile()
        published = jtg.SUBSTITUTION_VALUES_OUTPUT.read_text(encoding='utf-8-sig').splitlines()
        coefficients = [line for line in render_values(profile=profile).splitlines()
                        if line.startswith(('sol_engel_weight_', 'sol_engel_fallback_'))
                        and not line.split(' = ', 1)[0].endswith('_sum')]
        self.assertEqual(len(coefficients), 24)
        for line in coefficients:
            self.assertIn('REPLACE:' + line, published)

    @pytest.mark.slow
    def test_legacy_market_cache_requires_profile_schema(self):
        class LegacyRuntime(JtgRuntime):
            migrated = False

            def test(self, node, scope):
                if node.key == "has_global_variable" and node.value == load_jtg_profile().cache_schema:
                    return self.migrated
                return super().test(node, scope)

            def run(self, effect, scope):
                if effect == "sol_refresh_market_pop_demand_maps":
                    self.migrated = True
                    self.globals['sol_market_substitution_initialized'] = 1.
                    self.operations["profile_world_refresh"] += 1
                    return
                return super().run(effect, scope)

        rt = LegacyRuntime()
        rt.globals['sol_market_substitution_initialized'] = 2.
        country = Scope("country", human=False)
        market = rt.market({g: 1 for g in rt.prices if g not in jtg.EXPECTED_DEMAND_GOODS})
        country.locations = [Scope("location", owner=country, market=market, pops={"nobles": 100})]
        rt.run("sol_refresh_country_substitution", country)
        self.assertTrue(rt.migrated)
        self.assertEqual(rt.operations["profile_world_refresh"], 1)
        rt.run("sol_refresh_country_substitution", country)
        self.assertEqual(rt.operations["profile_world_refresh"], 1)

    def fixture(self, weights=None, supplied=None, external=None):
        rt = JtgRuntime()
        country = Scope("country", external=external or {})
        market = rt.market(weights or dict.fromkeys(rt.prices, 1), supplied)
        loc = Scope("location", owner=country, market=market, pops={"nobles": 100})
        country.locations = [loc]
        return rt, country, loc

    @pytest.mark.slow
    def test_neutral_all_eighty_six_and_no_drift(self):
        rt, country, loc = self.fixture()
        for _ in range(3):
            rt.run("sol_refresh_country_substitution", country)
            for good in rt.prices:
                self.assertAlmostEqual(country.variables["sol_good_effective_" + good], 1)
                self.assertEqual(rt.auto_strength(good, country), 0)
        self.assertEqual(len(rt.auto_modifiers), 86)

    @pytest.mark.slow
    def test_overlap_price_supply_external_and_country_isolation(self):
        rt, country, loc = self.fixture(external={"candles": .5})
        weights = dict.fromkeys(rt.prices, 1)
        weights.update(candles=2, soap=.5, aromatics=1.5)
        for g, w in weights.items():
            rt.maps[("sol_market_substitute_weight_" + g, id(loc.market))] = w
        # Missing whale oil supply excludes it from both historical and current averages.
        rt.maps[("sol_market_consumes_whaleoil", id(loc.market))] = 0
        rt.refresh_factors(loc.market)
        rt.run("sol_refresh_country_substitution", country)
        p = load_jtg_profile()
        # Frozen beta Algorithm A with neutral Engel. Native external demand
        # scales the final signed delta.
        expected = BETA['response'](weights, set(weights) - {'whaleoil'}, pop='nobles', profile=p)
        for good in jtg.EXPECTED_DEMAND_GOODS:
            self.assertAlmostEqual(country.variables['sol_sub_multiplier_'+good],expected.get(good,1),msg=good)
        economic = lambda c: {k: v for k, v in c.variables.items() if not k.startswith("sol_sub_perf_")}
        saved = economic(country)
        rt.run("sol_refresh_country_substitution", country)
        self.assertEqual(economic(country), saved)

        other = Scope("country", locations=[])
        rt.run("sol_refresh_country_substitution", other)
        self.assertEqual(economic(country), saved)
        rt.enabled = False
        rt.run("sol_refresh_country_substitution", country)
        self.assertAlmostEqual(country.variables["sol_good_effective_candles"], 1.5)
        self.assertEqual(rt.auto_strength("candles", country), 0)
        rt.enabled = True
        rt.run("sol_refresh_country_substitution", country)
        self.assertEqual(economic(country), saved)

    @pytest.mark.slow
    def test_shared_market_spending_counts_each_good_once(self):
        rt, country, loc = self.fixture(external={"candles": .5})
        other = Scope("country", external={"candles": -.5})
        otherloc = Scope("location", owner=other, market=loc.market, pops={"nobles": 100})
        other.locations = [otherloc]
        for good, _, quantities in rt.rows:
            if quantities["nobles"] > 0:
                rt.maps[("sol_market_good_spending_nobles_" + good, id(loc.market))] = 1
        rt.sum_base_spending(loc.market)
        by_location = {}
        for owner, location in ((country, loc), (other, otherloc), (country, loc)):
            rt.run("sol_refresh_country_substitution", owner)
            spending = rt.measure_unit_spending(location)
            by_location[location] = spending['nobles']
            expected = sum(owner.variables["sol_good_effective_" + g] for g, _, qs in rt.rows if qs["nobles"] > 0)
            self.assertAlmostEqual(spending['nobles'], expected)
        self.assertAlmostEqual(by_location[loc] - by_location[otherloc], 1)

    @pytest.mark.slow
    def test_two_markets_weight_by_population(self):
        rt, country, loc = self.fixture()
        second_weights = dict.fromkeys(rt.prices, 1)
        second_weights["candles"] = 2
        second = Scope("location", owner=country, market=rt.market(second_weights), pops={"nobles": 300})
        country.locations.append(second)
        rt.run("sol_refresh_country_substitution", country)
        p = load_jtg_profile()
        response = BETA['response'](second_weights, set(second_weights), pop='nobles', profile=p)
        expected=(100+300*response['candles'])/400
        self.assertAlmostEqual(country.variables["sol_sub_multiplier_candles"], expected)

    @pytest.mark.slow
    def test_missing_effective_cache_uses_external_demand_once(self):
        for external, expected in ((.5, 1.5), (-.5, .5), (-2, 0)):
            rt, country, loc = self.fixture(external={"candles": external})
            rt.maps[("sol_market_good_spending_nobles_candles", id(loc.market))] = 10
            rt.sum_base_spending(loc.market)
            spending = rt.measure_unit_spending(loc)
            self.assertAlmostEqual(spending['nobles'], 10 * expected)



if __name__ == "__main__":
    unittest.main()
