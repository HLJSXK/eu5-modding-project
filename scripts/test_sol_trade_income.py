"""Execute trade allocation and its real income integration against economic fixtures."""
from collections import Counter
from decimal import Decimal, ROUND_DOWN, ROUND_FLOOR
import operator
from pathlib import Path
import sys
import unittest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from test_sol_wealth import WealthRuntime, TAX_KEYS
from test_sol_substitution import Scope, parse
from sol_trade_income_source import ESTATES, render_effects, render_values
from sol_economy_effects_source import ScriptWriter, emit_section_20_location_pop_demand, emit_section_32_country_demand_driver

ROOT = Path(__file__).resolve().parents[1]
FIXED_OPS = {"add": operator.add, "subtract": operator.sub, "multiply": operator.mul,
             "divide": operator.truediv, "min": max, "max": min}


class TradeRuntime(WealthRuntime):
    def __init__(self, target="stable", fixed=False):
        super().__init__(target)
        # Exercise the real merged funds helper rather than the price-stage fixture stub.
        self.engel = True
        self.fixed = fixed
        self.reads = Counter()
        self.effects.update({n.key: n.value for n in parse(render_effects())})
        writer = ScriptWriter()
        emit_section_20_location_pop_demand(writer)
        emit_section_32_country_demand_driver(writer)
        self.effects.update({n.key: n.value for n in parse("\n".join(writer.lines))})
        # Only unrelated native spending/SOL dependencies are stubbed.
        self.effects["sol_compute_substitute_unit_spending"] = []
        self.effects["sol_compute_location_living_standard"] = []
        self.effects["sol_ls_accumulate_country_living_standard"] = []

    def value(self, node, scope, initial=0.):
        if isinstance(node, list) and self.fixed:
            value = Decimal(str(initial))
            for op in node:
                if op.key == "if":
                    limits = next((n.value for n in op.value if n.key == "limit"), [])
                    if self.condition(limits, scope):
                        branch = [n for n in op.value if n.key != "limit"]
                        value = Decimal(str(self.value(branch, scope, value)))
                elif op.key == "floor":
                    value = value.to_integral_value(rounding=ROUND_FLOOR)
                else:
                    # Truncate decimal arithmetic directly. A binary float addition
                    # before quantization can spuriously lose a full fixed-point unit.
                    rhs = Decimal(str(self.value(op.value, scope)))
                    value = rhs if op.key == "value" else FIXED_OPS[op.key](value, rhs)
                    value = value.quantize(Decimal("0.00001"), rounding=ROUND_DOWN)
            return float(value)
        if isinstance(node, str):
            if node.startswith("owner.") and not node.startswith("owner.estate_tax_percentage:"):
                return self.value(node[6:], scope.owner)
            if node == "monthly_trade_income" or node.startswith("local_relative_estate_power("):
                self.reads[node] += 1
                return scope.external.get(node, 0)
            if node.startswith("modifier:"):
                self.reads[node] += 1
        return super().value(node, scope, initial)

    def refresh(self, country):
        self.run("sol_prepare_country_trade_income", country)
        for location in country.locations:
            self.run("sol_compute_location_pop_demand", location)


def fixture():
    c = Scope("country", modifiers={"trade_income": .5},
              external={**dict.fromkeys(TAX_KEYS, .9), "monthly_trade_income": 100},
              variables={"gls_savings_pressure_adjustment": .25})
    for capacity, bonus, powers in [(10, 1, (1, 1, 2, 0, 0)), (20, 0, (0, 0, 1, 3, 0))]:
        p = Scope("location", owner=c,
                  modifiers={"local_merchant_capacity": capacity, "local_merchant_capacity_modifier": bonus},
                  external={"local_control": .01, "location_tax_base": 0, "location_potential_tax_base": 0},
                  pops={"nobles": 1, "clergy": 1, "burghers": 1, "peasants": 1})
        for key, power in zip(ESTATES.values(), powers):
            p.external[f"local_relative_estate_power(estate_type:{key})"] = power
        for pop in ("nobles", "clergy", "burghers", "laborers", "peasants", "soldiers", "tribesmen"):
            p.variables[f"sol_unit_spending_{pop}"] = 1
        c.locations.append(p)
    return c


def shares(c):
    return [[loc.variables[f"sol_location_trade_income_{e}"] for e in ESTATES] for loc in c.locations]


class TradeTests(unittest.TestCase):
    def test_weight_then_local_power_and_income_pipeline(self):
        for target in ("stable", "sol_standalone"):
            rt, c = TradeRuntime(target), fixture()
            c.locations[0].variables["sol_location_estate_building_maintenance_burghers"] = 3
            rt.refresh(c)
            self.assertEqual(shares(c), [[12.5, 12.5, 25, 0, 0], [0, 0, 12.5, 37.5, 0]])
            self.assertEqual(sum(map(sum, shares(c))), c.variables["sol_country_trade_pool"])
            p = c.locations[0]
            self.assertEqual(p.variables["sol_location_burghers_net_income"], 22)
            self.assertEqual(p.variables["sol_location_burghers_liquid_funds"], 27.5)
            self.assertEqual(rt.value("local_burghers_gdp_display", p), 22)
            self.assertEqual(p.variables["sol_location_raw_demand_scale"], 47 * 1.25 / 4)
            self.assertEqual(rt.local_context, {})

    def test_prepared_funds_match_display_values_at_fixed_precision(self):
        for target in ("stable", "sol_standalone"):
            rt = TradeRuntime(target, fixed=True)
            # Use the original transfer-bearing denominator as the display oracle.
            old_total = parse(
                "add = local_nobles_effective_tax_share add = local_clergy_tax_share "
                "add = local_burghers_tax_share add = local_commoner_effective_tax_share "
                "add = local_tribesmen_tax_share min = 0.01"
            )
            shipped_total = rt.script_values["local_total_tax_share"]
            rt.script_values["local_total_tax_share"] = old_total
            for local_rights, global_rights, wealth, tax, pressure, empty, owned in (
                (.04, -.2, 90.375, 53.125, .25, False, True),
                (.21, .34, 84.625, 15.75, -.125, False, True),
                (.85, .55, 3.5, 29.125, -1.25, False, True),
                (.8, .2, 60, 20, 0, True, True),
                (.76, .1, 60, 20, 0, False, False),
            ):
                with self.subTest(target=target, rights=local_rights, owned=owned):
                    c = fixture()
                    c.external.update(zip(TAX_KEYS, (.125, .375, .625, .75, .25)))
                    c.modifiers["global_peasant_enfranchisment"] = global_rights
                    c.variables["gls_savings_pressure_adjustment"] = pressure
                    loc = c.locations[0]
                    loc.external.update(location_potential_tax_base=wealth, location_tax_base=tax)
                    loc.modifiers["local_peasant_enfranchisment"] = local_rights
                    loc.pops = {} if empty else dict(nobles=.25, clergy=.5, burghers=.125,
                        peasants=2.375, soldiers=.25, laborers=.0625, tribesmen=1.5)
                    loc.variables["sol_location_estate_building_maintenance_nobles"] = 72.375
                    if not owned:
                        loc.owner = None
                    rt.run("sol_prepare_country_trade_income", c)
                    rt.run("sol_prepare_location_funds", loc)
                    self.assertEqual(rt.value(shipped_total, loc), rt.value(old_total, loc))
                    multiplier = max(0, 1 + (pressure if owned else 0))
                    self.assertEqual(loc.variables["sol_location_liquid_funds_multiplier"], multiplier)
                    for estate, display in zip(ESTATES, ("noble", "clergy", "burghers", "commoner", "tribesmen")):
                        prefix = f"sol_location_{estate}"
                        self.assertEqual(loc.variables[prefix + "_income"], rt.value(f"local_sol_{estate}_income_display", loc))
                        net = rt.value(f"local_{display}_gdp_display", loc)
                        self.assertEqual(loc.variables[prefix + "_net_income"], net)
                        expected = rt.value(parse(f"value = {net} multiply = {multiplier}"), loc)
                        self.assertEqual(loc.variables[prefix + "_liquid_funds"], expected)
                    total = rt.value("local_gdp", loc)
                    self.assertEqual(loc.variables["sol_location_total_income"], total)
                    self.assertEqual(loc.variables["sol_location_liquid_funds"],
                                     rt.value(parse(f"value = {total} multiply = {multiplier}"), loc))
                    self.assertFalse(rt.local_context)

    def test_idempotence_and_zero_reset(self):
        rt, c = TradeRuntime(), fixture()
        rt.refresh(c); before = shares(c)
        rt.refresh(c); self.assertEqual(shares(c), before)
        for coefficient, income in [(0, 100), (-1, 100), (1, 100), (2, 100), (.5, 0), (.5, -10)]:
            c.modifiers["trade_income"] = coefficient
            c.external["monthly_trade_income"] = income
            rt.refresh(c)
            self.assertEqual(sum(map(sum, shares(c))), 0)

    def test_zero_capacity_and_zero_non_crown_power(self):
        rt, c = TradeRuntime(), fixture()
        rt.refresh(c)
        for loc in c.locations:
            loc.modifiers["local_merchant_capacity_modifier"] = -1.5
        rt.refresh(c)
        self.assertEqual(sum(map(sum, shares(c))), 0)
        for loc in c.locations:
            loc.modifiers["local_merchant_capacity_modifier"] = 0
            for key in ESTATES.values():
                loc.external[f"local_relative_estate_power(estate_type:{key})"] = 0
        rt.refresh(c)
        self.assertEqual(sum(map(sum, shares(c))), 0)

    def test_owner_change_and_missing_old_save_cache(self):
        rt, c = TradeRuntime(), fixture()
        p = c.locations[0]
        self.assertEqual(rt.value("local_sol_trade_income_burghers", p), 0)
        rt.refresh(c)
        p.owner = Scope("country")
        self.assertEqual(rt.value("local_sol_trade_income_burghers", p), 0)
        rt.run("sol_compute_location_trade_income", p)
        self.assertEqual(p.variables["sol_location_trade_income_burghers"], 0)
        p.owner = None
        self.assertEqual(rt.value("local_sol_trade_income_burghers", p), 0)

    def test_independent_countries_and_global_capacity_invariance(self):
        rt, a, b = TradeRuntime(), fixture(), fixture()
        b.external["monthly_trade_income"] = 200
        a.modifiers["global_merchant_capacity_modifier"] = 100
        rt.refresh(a); rt.refresh(b)
        self.assertEqual(sum(map(sum, shares(a))), 100)
        self.assertEqual(sum(map(sum, shares(b))), 200)
        self.assertFalse(any("global_merchant" in k for k in rt.reads))

    def test_fixed_point_small_pool_survives_large_national_weight(self):
        rt, c = TradeRuntime(fixed=True), fixture()
        c.external["monthly_trade_income"] = .1
        for loc in c.locations:
            loc.modifiers.update(local_merchant_capacity=100000, local_merchant_capacity_modifier=0)
        rt.refresh(c)
        self.assertAlmostEqual(sum(map(sum, shares(c))), .1, places=4)

    def test_fixed_point_nonbinary_shares_bound_rounding_loss(self):
        rt, c = TradeRuntime(fixed=True), fixture()
        c.external["monthly_trade_income"] = 1
        for i, loc in enumerate(c.locations):
            loc.modifiers.update(local_merchant_capacity=i+1, local_merchant_capacity_modifier=0)
            for key in ESTATES.values():
                loc.external[f"local_relative_estate_power(estate_type:{key})"] = .2
        rt.refresh(c)
        self.assertLessEqual(abs(sum(map(sum, shares(c))) - 1), .0002)

    def test_country_targets_use_post_maintenance_post_savings_income(self):
        rt, c = TradeRuntime(), fixture()
        c.locations[0].variables["sol_location_estate_building_maintenance_burghers"] = 3
        rt.run("sol_prepare_country_trade_income", c)
        rt.run("sol_solve_country_pop_demand_raw_only", c)
        self.assertEqual(c.variables["sol_country_demand_target_burghers"], (25 + 12.5 - 3) * 1.25)
        self.assertEqual(sum(c.variables[f"sol_country_demand_target_{e}"] for e in ESTATES), 97 * 1.25)

    def test_generated_entry_points_and_compat_inheritance(self):
        for target in ("stable", "sol_standalone"):
            root = ROOT / "src" / target / "in_game/common"
            effects = {n.key:n.value for n in parse((root / "scripted_effects/A_SOL_economy_effects.txt").read_text(encoding="utf-8-sig"))}
            wrapper = [n.key for n in effects["sol_solve_country_pop_demand"]]
            self.assertEqual(wrapper.count("sol_prepare_country_trade_income"), 1)
            self.assertLess(wrapper.index("sol_prepare_country_trade_income"), wrapper.index("if"))
            local = [n.key for n in effects["sol_prepare_location_funds"]]
            self.assertLess(local.index("sol_compute_location_trade_income"), local.index("set_variable"))
            self.assertLess(local.index("sol_compute_location_trade_income"), local.index("sol_pp_prepare_location"))
            self.assertLess(wrapper.index("sol_prepare_country_trade_income"),wrapper.index("sol_refresh_country_substitution"))
            self.assertEqual((root / "script_values/SOL_trade_income_values.txt").read_text(encoding="utf-8-sig"), render_values())
        for target in ("sol_pp_compatibility_submod", "sol_mnt_compatibility_submod", "sol_jtg_compatibility_submod"):
            for path in (ROOT / "src" / target / "in_game/common/scripted_effects").glob("*.txt"):
                keys = {n.key.removeprefix("REPLACE:") for n in parse(path.read_text(encoding="utf-8-sig"))}
                self.assertFalse(keys & {"sol_solve_country_pop_demand", "sol_compute_location_pop_demand", "sol_prepare_country_trade_income"}, path)

    def test_native_reads_scale_linearly(self):
        rt, c = TradeRuntime(), fixture()
        rt.run("sol_prepare_country_trade_income", c)
        for loc in c.locations:
            rt.run("sol_compute_location_trade_income", loc)
        self.assertEqual(sum(rt.reads.values()), 7 * len(c.locations) + 2)

    def test_trade_funds_feed_the_shared_pp_and_engel_input(self):
        rt,c=TradeRuntime(),fixture()
        rt.neutral_engel=False
        for loc in c.locations:loc.market=Scope('market')
        location=c.locations[0]
        location.variables['sol_location_estate_building_maintenance_burghers']=3
        rt.run('sol_prepare_country_trade_income',c)
        rt.run('sol_engel_prepare_location',location)
        funds=(25-3)*1.25
        self.assertAlmostEqual(location.variables['sol_location_burghers_liquid_funds'],funds)
        self.assertAlmostEqual(location.variables['sol_pp_burghers_funds'],funds)
        self.assertAlmostEqual(location.variables['sol_engel_burghers_y'],funds/location.variables['sol_pp_burghers_basket'])


if __name__ == "__main__":
    unittest.main()
