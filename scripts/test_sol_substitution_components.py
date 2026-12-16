"""Check the active Engel current/neutral contributions and published totals."""
import sys
import unittest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from gen_market_unit_consumption import _load_good_rows
from gen_whole_group_baskets import groups_for_pop
from sol_engel_runtime import ACTIVE_POOLS, CLASSES, GROUP_CLASS, pool
from sol_substitution import CONFIG, CORE
from test_sol_substitution import Runtime, Scope


class ComponentRuntime(Runtime):
    def run(self, effect, scope):
        if effect == "sol_engel_prepare_location":
            for estate in ACTIVE_POOLS:
                for category in CLASSES:
                    scope.variables[f"sol_engel_factor_{estate}_{category}"] = scope.factors.get(
                        (estate, category), scope.factors.get("all", 1.))
            return
        super().run(effect, scope)


class ComponentTests(unittest.TestCase):
    def fixture(self, factor=3., weight=.5):
        runtime = ComponentRuntime(_load_good_rows())
        country = Scope("country")
        market = runtime.market({"coffee": weight, "cocoa": 2. - weight})
        location = Scope("location", owner=country, market=market, pops={"nobles": 90})
        location.factors = {"all": factor}
        country.locations = [location]
        return runtime, country, location

    def reference_totals(self, runtime, country):
        bases = dict.fromkeys(CORE, 0.)
        targets = bases.copy()
        for location in country.locations:
            # Each fixture location owns its own market.
            market = id(location.market)
            for pop, population in location.pops.items():
                current = dict.fromkeys(CORE, 0.)
                neutral = current.copy()
                for group, goods in groups_for_pop(pop).items():
                    active = [g for g in goods if runtime.maps.get((f"sol_market_consumes_{g}", market), 0)]
                    if not active:
                        continue
                    weights = {g: runtime.maps[f"sol_market_substitute_weight_{g}", market] for g in active}
                    size = CONFIG["historical_sizes"][group]
                    factor = location.factors.get((pool(pop), GROUP_CLASS[group]), location.factors.get("all", 1.))
                    for good in active:
                        current[good] += size * factor * weights[good] / sum(weights.values())
                        neutral[good] += size / len(active)
                for good in CORE:
                    if neutral[good] > 0:
                        amount = population * runtime.quantities[f"sol_unit_consumption_{pop}_{good}"] * runtime.prices[good]
                        bases[good] += amount
                        targets[good] += amount * current[good] / neutral[good]
        return bases, targets

    @pytest.mark.slow
    def test_engel_scales_the_current_price_response(self):
        runtime, country, _ = self.fixture()
        runtime.run("sol_refresh_country_substitution", country)
        self.assertAlmostEqual(country.variables["sol_sub_multiplier_coffee"], 3 * .5)
        base = 90 * runtime.quantities["sol_unit_consumption_nobles_coffee"] * runtime.prices["coffee"]
        self.assertAlmostEqual(country.variables["sol_engel_total_good_coffee"], base * 1.5)
        self.assertFalse(runtime.local_context)

    @pytest.mark.slow
    def test_engel_and_price_can_offset_to_neutral_total(self):
        for factor, price_response in ((2, .5), (2 / 3, 1.5)):
            runtime, country, _ = self.fixture(factor, price_response)
            runtime.run("sol_refresh_country_substitution", country)
            self.assertAlmostEqual(country.variables["sol_sub_multiplier_coffee"], 1)
            self.assertEqual(runtime.auto_strength("coffee", country), 0)
            self.assertNotIn("SOL_LSHUD_GOOD_ICON_coffee", country.variables.values())

    @pytest.mark.slow
    def test_overlapping_groups_and_multiple_markets_match_independent_totals(self):
        runtime, country, first = self.fixture()
        first.market = runtime.market(dict.fromkeys(CORE, 1.))
        first.factors = {("nobles", "need"): 1., ("nobles", "daily"): 2., ("nobles", "luxury"): 3.}
        second = Scope("location", owner=country, market=runtime.market(dict.fromkeys(CORE, 1.) | {"wine": 2.}),
                       pops={"laborers": 20, "soldiers": 10})
        second.factors = {"all": .75}
        country.locations.append(second)
        bases, targets = self.reference_totals(runtime, country)
        runtime.run("sol_refresh_country_substitution", country)
        for good in CORE:
            expected = targets[good] / bases[good] if bases[good] > 0 else 1.
            self.assertAlmostEqual(country.variables[f"sol_sub_multiplier_{good}"], expected, msg=good)
            self.assertAlmostEqual(country.variables[f"sol_engel_total_good_{good}"], targets[good], msg=good)

    @pytest.mark.slow
    def test_uniform_engel_scale_preserves_within_group_weight_ratio(self):
        runtime, country, location = self.fixture()
        runtime.run("sol_refresh_country_substitution", country)
        first = {good: country.variables[f"sol_sub_multiplier_{good}"] for good in ("coffee", "cocoa")}
        location.factors = {"all": 6.}
        runtime.run("sol_refresh_country_substitution", country)
        for good, value in first.items():
            self.assertAlmostEqual(country.variables[f"sol_sub_multiplier_{good}"], 2 * value)
        runtime.maps["sol_market_substitute_weight_coffee", id(location.market)] = 1.5
        runtime.refresh_factors(location.market)
        runtime.run("sol_refresh_country_substitution", country)
        self.assertEqual(country.variables["sol_sub_multiplier_coffee"], 6.)
        self.assertEqual(country.variables["sol_sub_multiplier_cocoa"], 6.)

    @pytest.mark.slow
    def test_zero_target_and_active_cache_cleanup(self):
        runtime, country, location = self.fixture(0)
        runtime.run("sol_refresh_country_substitution", country)
        self.assertEqual(country.variables["sol_engel_total_good_coffee"], 0)
        self.assertEqual(country.variables["sol_good_effective_coffee"], 0)
        # Old component values cannot override the active target or HUD selection.
        country.variables["sol_sub_engel_multiplier_coffee"] = 42
        location.factors = {"all": 4}
        runtime.run("sol_refresh_country_substitution", country)
        self.assertAlmostEqual(country.variables["sol_sub_multiplier_coffee"], 2)
        runtime.enabled = False
        runtime.run("sol_refresh_country_substitution", country)
        self.assertEqual(country.variables["sol_good_effective_coffee"], 1)
        self.assertNotIn("sol_sub_size_coffee", country.variables)
        self.assertNotIn("sol_engel_total_good_coffee", country.variables)
        country.locations.clear()
        runtime.run("sol_clear_country_substitution", country)
        self.assertNotIn("sol_good_effective_coffee", country.variables)
        self.assertFalse(runtime.local_context)


if __name__ == "__main__":
    unittest.main()
