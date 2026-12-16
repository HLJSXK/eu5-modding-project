"""Execute trade allocation and its real income integration against economic fixtures."""
from collections import Counter
from decimal import Decimal, ROUND_DOWN, ROUND_FLOOR
import operator
import subprocess
from pathlib import Path
import sys
import unittest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from sol_engel_runtime import POPS, FUNDS_SCRATCH, RETIRED_LOCATION_VARS, PP_UI_FIELDS, CLASSES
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
        self.funds_inputs = {}
        self.effects["sol_compute_location_pop_demand"][:2] = parse("\n".join(
            f"set_local_variable = {{ name = sol_unit_spending_{pop} value = 1 }}" for pop in POPS
        ))
        self.effects["sol_compute_location_living_standard"] = []
        self.effects["sol_ls_accumulate_country_living_standard"] = []

    def run(self, effect, scope):
        if effect == "sol_pp_prepare_location" and "sol_location_total_income" in self.local_context:
            self.funds_inputs[scope] = {key: self.local_context[key] for key in FUNDS_SCRATCH if key in self.local_context}
        super().run(effect, scope)

    def value(self, node, scope, initial=0.):
        if isinstance(node, list) and self.fixed:
            value = Decimal(str(initial))
            matched = False
            for op in node:
                if op.key in ("if", "else_if", "else"):
                    if op.key == "if":
                        matched = False
                    if matched:
                        continue
                    limits = next((n.value for n in op.value if n.key == "limit"), [])
                    if self.condition(limits, scope):
                        matched = True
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
            if node.startswith(("estate_tax_percentage:", "owner.estate_tax_percentage:")):
                self.reads[node] += 1
            if node.startswith("modifier:"):
                self.reads[node] += 1
        return super().value(node, scope, initial)

    def refresh(self, country):
        self.run("sol_prepare_country_trade_income", country)
        for location in country.locations:
            self.run("sol_compute_location_pop_demand", location)

    def prepare_solve_context(self, country):
        driver = self.effects["sol_solve_country_pop_demand"]
        start = next(i for i, n in enumerate(driver) if n.key == "gls_compute_savings_pressure") + 1
        stop = next(i for i, n in enumerate(driver) if n.key == "sol_refresh_country_substitution")
        self.execute(driver[start:stop], country)

    def clear_solve_context(self, country):
        driver = self.effects["sol_solve_country_pop_demand"]
        self.execute([n for n in driver if n.key == "remove_local_variable"], country)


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
        c.locations.append(p)
    return c


def shares(c):
    return [[loc.variables[f"sol_location_trade_income_{e}"] for e in ESTATES] for loc in c.locations]


class TradeTests(unittest.TestCase):
    @pytest.mark.slow
    def test_country_funds_context_matches_standalone_at_five_decimals(self):
        for target in ("stable", "sol_standalone"):
            rt = TradeRuntime(target, fixed=True)
            for pressure in (None, -.54321, -1.00001, .12345):
                country = fixture()
                country.external.update(zip(TAX_KEYS, (.00001, .98765, .45678, .12345, .57777)))
                country.modifiers["global_peasant_enfranchisment"] = .43219
                if pressure is None:
                    del country.variables["gls_savings_pressure_adjustment"]
                else:
                    country.variables["gls_savings_pressure_adjustment"] = pressure
                for site, rights in zip(country.locations, (-.43218, .99999)):
                    site.modifiers["local_peasant_enfranchisment"] = rights
                    site.external.update(location_potential_tax_base=123.45678, location_tax_base=86.54321)
                    site.pops.update(laborers=.23456, soldiers=.34567, tribesmen=.56789)
                initial = [dict(site.variables) for site in country.locations]
                states = []
                for hoist in (False, True):
                    for site, original in zip(country.locations, initial):
                        site.variables = original.copy()
                    rt.reads.clear()
                    rt.run("sol_prepare_country_trade_income", country)
                    if hoist:
                        rt.prepare_solve_context(country)
                    for site in country.locations:
                        rt.run("sol_prepare_location_funds", site)
                    states.append([dict(site.variables) for site in country.locations])
                    for key in TAX_KEYS:
                        self.assertEqual(rt.reads["estate_tax_percentage:" + key], int(hoist))
                        self.assertEqual(rt.reads["owner.estate_tax_percentage:" + key], 0 if hoist else 2)
                    if hoist:
                        rt.clear_solve_context(country)
                    self.assertFalse(rt.local_context)
                self.assertEqual(*states)

    @pytest.mark.slow
    def test_standalone_panel_repairs_trade_without_leaving_weights(self):
        path = ROOT / "src/sol_standalone/in_game/common/scripted_effects/A_SOL_economy_effects.txt"
        shipped = {n.key: n.value for n in parse(path.read_text(encoding="utf-8-sig"))}
        for mixed in (False, True):
            with self.subTest(mixed=mixed):
                rt, c = TradeRuntime("sol_standalone"), fixture()
                c.human = False
                for name in ("gls_accumulate_panel_stats", "sol_ls_clear_location_totals",
                             "sol_prepare_country_trade_income", "sol_compute_location_trade_income"):
                    rt.effects[name] = shipped[name]
                for loc in c.locations:
                    loc.variables["sol_location_final_demand_scale"] = 17
                if mixed:
                    del c.locations[1].variables["sol_location_final_demand_scale"]
                rt.run("gls_accumulate_panel_stats", c)
                self.assertEqual(rt.operations["sol_prepare_country_trade_income"], int(mixed))
                self.assertEqual(c.locations[0].variables["sol_location_final_demand_scale"], 17)
                for loc in c.locations:
                    self.assertNotIn("sol_location_trade_weight", loc.variables)
                self.assertFalse({"sol_country_trade_weight", "sol_country_trade_pool"} & c.variables.keys())
                if mixed:
                    self.assertEqual(c.locations[1].variables["sol_location_trade_income_commoners"], 37.5)
                    self.assertIn("sol_location_final_demand_scale", c.locations[1].variables)

    @pytest.mark.slow
    def test_weight_then_local_power_and_income_pipeline(self):
        for target in ("stable", "sol_standalone"):
            rt, c = TradeRuntime(target), fixture()
            c.locations[0].variables["sol_location_estate_building_maintenance_burghers"] = 3
            rt.refresh(c)
            self.assertEqual(shares(c), [[12.5, 12.5, 25, 0, 0], [0, 0, 12.5, 37.5, 0]])
            self.assertEqual(sum(map(sum, shares(c))), c.variables["sol_country_trade_pool"])
            p = c.locations[0]
            self.assertEqual(rt.funds_inputs[p]["sol_location_burghers_net_income"], 22)
            self.assertEqual(p.variables["sol_location_burghers_liquid_funds"], 27.5)
            self.assertEqual(rt.value("local_burghers_gdp_display", p), 22)
            self.assertEqual(p.variables["sol_location_raw_demand_scale"], 47 * 1.25 / 4)
            self.assertEqual(rt.local_context, {})

    @pytest.mark.slow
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
                    self.assertEqual(rt.funds_inputs[loc]["sol_location_liquid_funds_multiplier"], multiplier)
                    for estate, display in zip(ESTATES, ("noble", "clergy", "burghers", "commoner", "tribesmen")):
                        prefix = f"sol_location_{estate}"
                        self.assertEqual(rt.funds_inputs[loc][prefix + "_income"], rt.value(f"local_sol_{estate}_income_display", loc))
                        net = rt.value(f"local_{display}_gdp_display", loc)
                        self.assertEqual(rt.funds_inputs[loc][prefix + "_net_income"], net)
                        expected = rt.value(parse(f"value = {net} multiply = {multiplier}"), loc)
                        self.assertEqual(loc.variables[prefix + "_liquid_funds"], expected)
                    total = rt.value("local_gdp", loc)
                    self.assertEqual(rt.funds_inputs[loc]["sol_location_total_income"], total)
                    self.assertEqual(loc.variables["sol_location_liquid_funds"],
                                     rt.value(parse(f"value = {total} multiply = {multiplier}"), loc))
                    self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_pp_total_rounds_estates_before_summing(self):
        rt, country = TradeRuntime(fixed=True), fixture()
        loc = country.locations[0]
        loc.market = Scope("market")
        loc.variables.update(sol_trade_cache_owner=country, sol_location_trade_income_nobles=.00003,
                             sol_location_trade_income_clergy=.00003)
        rt.effects["sol_compute_location_trade_income"] = []  # Use the two known income shares above.
        for population in (loc.pops.copy(), {}):
            loc.pops = population
            rt.run("sol_prepare_location_funds", loc)
            self.assertEqual(loc.variables["sol_pp_total_funds"], .00006)
            self.assertEqual(loc.variables["sol_location_liquid_funds"], .00007)
            self.assertEqual(loc.variables["sol_pp_ready"], 1)
        loc.market = None
        rt.run("sol_prepare_location_funds", loc)
        self.assertNotIn("sol_pp_total_funds", loc.variables)
        self.assertEqual(loc.variables["sol_location_liquid_funds"], .00007)

    @pytest.mark.slow
    def test_five_target_location_outputs_equal_pre_localization_at_five_decimals(self):
        class DecimalRuntime(TradeRuntime):
            # Preserve five-place values across direct change_(local_)variable additions
            # as well as inside the value blocks evaluated by TradeRuntime.
            def value(self, node, scope, initial=0):
                result = super().value(node, scope, initial)
                if isinstance(result, (int, float, Decimal)):
                    return Decimal(str(result)).quantize(Decimal("0.00001"), rounding=ROUND_DOWN)
                return result

        overlays = {
            "stable": (), "sol_standalone": (),
            "sol_pp_compatibility_submod": ("zz_A_SOL_economy_effects.txt",),
            "sol_mnt_compatibility_submod": ("zz_SOL_MnT_compat_effects.txt",),
            "sol_jtg_compatibility_submod": ("zz_SOL_JTG_substitution.txt", "zz_A_SOL_economy_effects.txt"),
        }
        for target, overrides in overlays.items():
            base = "sol_standalone" if target == "sol_standalone" else "stable"
            folder = Path("in_game/common/scripted_effects")
            paths = [Path("src")/base/folder/name for name in ("A_SOL_economy_effects.txt", "C_SOL_substitution.txt")]
            paths.extend(Path("src")/target/folder/name for name in overrides)
            snapshots = []
            values_dir = Path("in_game/common/script_values")
            values = [Path("src")/base/values_dir/name for name in ("SOL_living_standard_values.txt", "SOL_country_substitute_values.txt")]
            if overrides:
                values.extend(sorted((Path("src")/target/values_dir).glob("zz_SOL*values.txt")))
            for revision, hoist in (("346c3f0f1cc77517e36baa38f2eb31cbf813eb77", False),
                                    ("7e4bafdb", False), (None, False), (None, True)):
                rt = DecimalRuntime(base, fixed=True)
                rt.neutral_engel = False
                for path in (*paths, *values):
                    data = (subprocess.check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=ROOT)
                            if revision else (ROOT/path).read_bytes())
                    for node in parse(data.decode("utf-8-sig")):
                        name = node.key.removeprefix("REPLACE:")
                        if path.parent.name == "script_values":
                            rt.script_values[name] = node.value
                        elif name.startswith(("sol_pp_", "sol_engel_")) or name in (
                            "sol_prepare_location_funds", "sol_compute_location_pop_demand",
                            "sol_compute_substitute_unit_spending", "sol_compute_market_substitute_unit_spending", "sol_retire_location_scratch",
                            "sol_prepare_country_trade_income", "sol_compute_location_trade_income",
                            "sol_compute_location_living_standard", "sol_ls_clear_location_totals",
                            "sol_ls_accumulate_country_living_standard", "sol_ls_reset_country_living_standard",
                            "sol_ls_finalize_country_living_standard",
                        ):
                            rt.effects[name] = node.value
                country = fixture()
                loc = country.locations[0]
                loc.pops.update(laborers=.12345, soldiers=3.14285, tribesmen=.00456)
                loc.external.update(location_tax_base=1.23456, location_potential_tax_base=100.45678)
                market = Scope("market")
                # Missing schema exercises the sparse old-save path, then the same-owner hit.
                for index, pop in enumerate(POPS, 1):
                    rt.maps[(f"sol_market_good_spending_{pop}_wheat", id(market))] = Decimal(".32109") * index
                series = []
                for current_market in (market, market, None):
                    rt.run("sol_prepare_country_trade_income", country)
                    loc.market = current_market
                    if hoist:
                        rt.prepare_solve_context(country)
                        if current_market:
                            rt.saved["sol_sub_single_market"] = current_market
                            rt.run("sol_prepare_single_market_spending", country)
                    if current_market:
                        rt.run("sol_engel_prepare_location", loc)
                    rt.run("sol_compute_location_pop_demand", loc)
                    if hoist:
                        rt.clear_solve_context(country)
                    rt.run("sol_ls_reset_country_living_standard", country)
                    rt.run("sol_ls_accumulate_country_living_standard", loc)
                    rt.run("sol_ls_finalize_country_living_standard", country)
                    self.assertFalse(rt.local_context)
                    if current_market:
                        self.assertGreater(loc.variables["sol_location_base_total_spending"], 0)
                        self.assertIn("sol_pp_total_balance", loc.variables)
                        self.assertIn("sol_engel_factor_commoners_luxury", loc.variables)
                    else:
                        self.assertEqual(loc.variables["sol_location_base_total_spending"], 0)
                        self.assertNotIn("sol_pp_ready", loc.variables)
                    if revision is None:
                        self.assertFalse(set(RETIRED_LOCATION_VARS).intersection(loc.variables))
                    self.assertIs(loc.variables["sol_trade_cache_owner"], country)
                    state = {k: v for k, v in loc.variables.items() if k not in RETIRED_LOCATION_VARS
                             and k not in ("sol_trade_cache_owner", "sol_engel_local_goods_retired_v2")}
                    state.update({k: v for k, v in country.variables.items() if k.startswith("sol_ls_")})
                    rt.run("sol_pp_reset_country", country)
                    rt.run("sol_engel_begin_country_budget", country)
                    rt.run("sol_pp_accumulate_country", loc)
                    rt.run("sol_engel_accumulate_budget_location", loc)
                    rt.run("sol_pp_finalize_display", country)
                    rt.run("sol_engel_finalize_country", country)
                    for scope in (country, loc):
                        for estate in (*ESTATES, "total"):
                            for family, fields in (("pp", ("funds", "basket", *PP_UI_FIELDS)),
                                                   ("engel", ("funds", "basket", "sum", *CLASSES))):
                                for field in fields:
                                    getter = f"sol_{family}_{estate}_{field}_display"
                                    state[(scope.kind, getter)] = rt.value(getter, scope)
                    self.assertFalse(rt.local_context)
                    series.append(state)
                snapshots.append(series)
            for baseline in snapshots[:-1]:
                self.assertEqual(baseline, snapshots[-1], target)

    @pytest.mark.slow
    def test_idempotence_and_zero_reset(self):
        rt, c = TradeRuntime(), fixture()
        rt.refresh(c); before = shares(c)
        rt.refresh(c); self.assertEqual(shares(c), before)
        for coefficient, income in [(0, 100), (-1, 100), (1, 100), (2, 100), (.5, 0), (.5, -10)]:
            c.modifiers["trade_income"] = coefficient
            c.external["monthly_trade_income"] = income
            rt.refresh(c)
            self.assertEqual(sum(map(sum, shares(c))), 0)

    @pytest.mark.slow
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

    @pytest.mark.slow
    def test_substitution_cleanup_preserves_unconsumed_trade_weights(self):
        rt, country = TradeRuntime(), fixture()
        rt.run("sol_prepare_country_trade_income", country)
        rt.local_context["sol_trade_weights_pending"] = 1
        for loc in country.locations:
            loc.variables["sol_location_estate_buildings_nobles"] = 5
            rt.run("sol_engel_clear_location", loc)
            self.assertNotIn("sol_location_estate_buildings_nobles", loc.variables)
            self.assertGreater(loc.variables["sol_location_trade_weight"], 0)
        del rt.local_context["sol_trade_weights_pending"]
        for loc in country.locations:
            rt.run("sol_compute_location_trade_income", loc)
            self.assertNotIn("sol_location_trade_weight", loc.variables)
        self.assertEqual(shares(country), [[12.5, 12.5, 25, 0, 0], [0, 0, 12.5, 37.5, 0]])

    @pytest.mark.slow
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

    @pytest.mark.slow
    def test_independent_countries_and_global_capacity_invariance(self):
        rt, a, b = TradeRuntime(), fixture(), fixture()
        b.external["monthly_trade_income"] = 200
        a.modifiers["global_merchant_capacity_modifier"] = 100
        rt.refresh(a); rt.refresh(b)
        self.assertEqual(sum(map(sum, shares(a))), 100)
        self.assertEqual(sum(map(sum, shares(b))), 200)
        self.assertFalse(any("global_merchant" in k for k in rt.reads))

    @pytest.mark.slow
    def test_fixed_point_small_pool_survives_large_national_weight(self):
        rt, c = TradeRuntime(fixed=True), fixture()
        c.external["monthly_trade_income"] = .1
        for loc in c.locations:
            loc.modifiers.update(local_merchant_capacity=100000, local_merchant_capacity_modifier=0)
        rt.refresh(c)
        self.assertAlmostEqual(sum(map(sum, shares(c))), .1, places=4)

    @pytest.mark.slow
    def test_fixed_point_nonbinary_shares_bound_rounding_loss(self):
        rt, c = TradeRuntime(fixed=True), fixture()
        c.external["monthly_trade_income"] = 1
        for i, loc in enumerate(c.locations):
            loc.modifiers.update(local_merchant_capacity=i+1, local_merchant_capacity_modifier=0)
            for key in ESTATES.values():
                loc.external[f"local_relative_estate_power(estate_type:{key})"] = .2
        rt.refresh(c)
        self.assertLessEqual(abs(sum(map(sum, shares(c))) - 1), .0002)

    @pytest.mark.slow
    def test_raw_country_pass_uses_post_maintenance_post_savings_income(self):
        rt, c = TradeRuntime(), fixture()
        c.locations[0].variables["sol_location_estate_building_maintenance_burghers"] = 3
        rt.run("sol_prepare_country_trade_income", c)
        rt.run("sol_solve_country_pop_demand_raw_only", c)
        funds = {e: sum(loc.variables[f"sol_location_{e}_liquid_funds"] for loc in c.locations) for e in ESTATES}
        self.assertEqual(funds["burghers"], (25 + 12.5 - 3) * 1.25)
        self.assertEqual(sum(funds.values()), 97 * 1.25)
        self.assertFalse(any(key.startswith("sol_country_demand_target_") for key in c.variables))

    @pytest.mark.slow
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

    @pytest.mark.slow
    def test_native_reads_scale_linearly(self):
        rt, c = TradeRuntime(), fixture()
        rt.run("sol_prepare_country_trade_income", c)
        for loc in c.locations:
            rt.run("sol_compute_location_trade_income", loc)
        self.assertEqual(sum(rt.reads.values()), 7 * len(c.locations) + 2)

    @pytest.mark.slow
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
        self.assertAlmostEqual(rt.value('sol_pp_burghers_funds_display',location),funds)
        self.assertAlmostEqual(rt.value('sol_engel_burghers_y_display', location),funds/location.variables['sol_pp_burghers_basket'])


if __name__ == "__main__":
    unittest.main()
