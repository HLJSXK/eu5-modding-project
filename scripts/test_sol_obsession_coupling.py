"""Exercise native Fashion demand through the packaged Situation and SOL effects."""
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from gen_market_unit_consumption import _load_good_rows
from gen_sol_obsession_trial import GOODS
from sol_substitution import CORE, POPS
import test_sol_engel_runtime
from test_sol_obsession_situations import EVENTS, fields, read, situation_mirror
from test_sol_obsession_trial import mirror_country, parse as parse_obsession
from test_sol_substitution import Runtime, Scope, parse


@pytest.mark.slow
@pytest.mark.parametrize("target", ["stable", "sol_standalone"])
@pytest.mark.parametrize("good,peer", [("coffee", "cocoa"), ("tea", "cocoa"), ("tobacco", "beer")])
def test_wave_demand_multiplies_market_response_and_has_a_fashion_only_readout(target, good, peer):
    mirror = situation_mirror(target)
    actor, _ = mirror_country([0] * 10, [0] * 10)
    readout = f"sol_obs_display_sub_multiplier_{good}"
    demand = f"global_{good}_pop_demand"
    actor.other_modifiers[demand] = .25
    runtime = Runtime(_load_good_rows())
    runtime.target = target
    runtime.effects.update({n.key: n.value for n in parse(read(
        target, "in_game/common/scripted_effects/C_SOL_substitution.txt",
    ))})
    runtime.load_gc(target)
    market = runtime.market(dict.fromkeys(CORE, 1.) | {good: .5}, supplied={good, peer})
    country = Scope("country")
    country.locations.append(Scope("location", owner=country, market=market, pops={"nobles": 100}))

    for hot20, hot45, bonus, enabled in ((0, 0, 0., True), (5, 2, .8, True),
                                        (10, 10, 2.5, True), (5, 0, .5, False),
                                        (0, 0, 0., False)):
        actor.variables.update({f"sol_obs_hot20_{good}": hot20, f"sol_obs_hot45_{good}": hot45})
        mirror.effect("sol_obs_update_country", actor)

        # The display follows the wave before and after the SOL solve.
        previous_delta = runtime.auto_strength(good, country)
        expected_external = 1.25 + bonus
        assert mirror.resolve(readout, actor, None) == pytest.approx(1 + bonus)
        external_delta = mirror.resolve(f"modifier:{demand}", actor, None)
        country.external[good] = external_delta - previous_delta
        runtime.enabled = enabled
        runtime.run("sol_refresh_country_substitution", country)

        expected = expected_external * (2 / 3 if enabled else 1)
        assert f"sol_sub_external_{good}" not in country.variables
        if enabled:
            assert country.variables[f"sol_sub_multiplier_{good}"] == pytest.approx(2 / 3)
            assert country.variables[f"sol_sub_multiplier_{peer}"] == pytest.approx(4 / 3)
            assert country.variables[f"sol_good_effective_{peer}"] == pytest.approx(4 / 3)
            assert runtime.auto_strength(good, country) == pytest.approx(-expected_external / 3)
        else:
            assert runtime.auto_strength(good, country) == 0
        assert country.variables[f"sol_good_effective_{good}"] == pytest.approx(expected)
        actor.other_modifiers[demand] = .25 + runtime.auto_strength(good, country)
        assert mirror.resolve(readout, actor, None) == pytest.approx(1 + bonus)


@pytest.mark.slow
@pytest.mark.parametrize("target", ["stable", "sol_standalone"])
@pytest.mark.parametrize("good,rival,event_id", [("tea", "coffee", "sol_obs_tea_pivot.1"),
                                                 ("coffee", "tea", "sol_obs_tea_pivot.2")])
def test_capital_pivot_changes_native_wave_demand_in_the_sol_solve(target, good, rival, event_id):
    mirror = situation_mirror(target)
    heat = {good: [20, 12] + [0] * 18, rival: [50] * 8 + [0] * 12}
    actor, _ = mirror_country(heat["coffee"], heat["tea"], rival)
    mirror.effect("sol_obs_update_country", actor)
    assert mirror.queued_events == [(actor, {"id": event_id, "days": "1"})]

    runtime = Runtime(_load_good_rows())
    runtime.target = target
    runtime.enabled = False
    runtime.effects.update({n.key: n.value for n in parse(read(
        target, "in_game/common/scripted_effects/C_SOL_substitution.txt",
    ))})
    runtime.load_gc(target)
    market = runtime.market(dict.fromkeys(CORE, 1.), supplied={good, rival})
    country = Scope("country")
    country.locations.append(Scope("location", owner=country, market=market, pops={"nobles": 100}))

    def effective_demand():
        for drink in (good, rival):
            delta = mirror.resolve(f"modifier:global_{drink}_pop_demand", actor, None)
            country.external[drink] = delta - runtime.auto_strength(drink, country)
        runtime.run("sol_refresh_country_substitution", country)
        return [country.variables[f"sol_good_effective_{drink}"] for drink in (good, rival)]

    assert effective_demand() == pytest.approx([1.05, 2.0])
    event = fields(parse_obsession(read(target, EVENTS)))[event_id]
    accept = next(body for key, _, body in event if key == "option" and fields(body)["name"] == f"{event_id}.a")
    mirror.run(tuple(node for node in accept if node[0] not in ("name", "custom_tooltip", "ai_chance")), actor, None)
    mirror.effect("sol_obs_update_country", actor)
    assert effective_demand() == pytest.approx([1.10, 1.40])
    assert len(mirror.queued_events) == 1


@pytest.mark.parametrize("good", GOODS)
@pytest.mark.parametrize("target", ["stable"])
@pytest.mark.parametrize("outcome,suffix,factor", [(-1, "rejection", .5), (0, None, 1.), (1, "obsession", 2.)])
def test_settlement_and_legacy_outcomes_keep_permanent_native_demand(good, target, outcome, suffix, factor):
    mirror = situation_mirror(target)
    actor, _ = mirror_country([0] * 10, [0] * 10)
    wave = f"sol_obs_{good}_wave_demand_mod"
    stored_outcome = f"sol_obs_outcome_{good}"
    actor.variables.update({f"sol_obs_hot20_{good}": 5, f"sol_obs_hot45_{good}": 2})
    mirror.effect("sol_obs_update_country", actor)
    assert actor.modifiers == {wave: pytest.approx(.8)}

    # Threshold settlement can happen with active heat. Tradition settles after cooling.
    if outcome:
        actor.variables.update({f"sol_obs_stance_{good}": 99.9 * outcome, f"sol_obs_policy_{good}": outcome})
    else:
        actor.variables.update({f"sol_obs_hot20_{good}": 0, f"sol_obs_hot45_{good}": 0,
                                f"sol_obs_wave_months_{good}": 23})
    mirror.effect("sol_obs_update_country", actor)
    assert actor.variables[stored_outcome] == outcome
    expected = {f"sol_obs_{good}_{suffix}_mod": 1.} if suffix else {}
    assert actor.modifiers == expected
    readout = f"sol_obs_display_sub_multiplier_{good}"
    assert mirror.resolve(readout, actor, None) == factor

    legacy, _ = mirror_country([0], [0])
    legacy.variables.update({stored_outcome: outcome, f"sol_obs_hot20_{good}": 1, f"sol_obs_hot45_{good}": 1})
    legacy.other_modifiers[f"global_{good}_pop_demand"] = .25
    assert mirror.resolve(readout, legacy, None) == factor
    for _ in range(2):
        mirror.effect("sol_obs_update_country", legacy)
        assert legacy.modifiers == expected
        assert mirror.resolve(readout, legacy, None) == factor

    actor.links["num_locations"] = 0
    mirror.effect("sol_obs_update_country", actor)
    assert actor.variables[stored_outcome] == outcome
    assert actor.modifiers == expected
    assert mirror.resolve(readout, actor, None) == factor


@pytest.mark.parametrize("good", GOODS)
def test_empty_country_clears_an_unresolved_wave_and_readout_guards_context(good):
    mirror = situation_mirror()
    actor, _ = mirror_country([0], [0])
    actor.variables.update({f"sol_obs_hot20_{good}": 1, f"sol_obs_hot45_{good}": 1})
    mirror.effect("sol_obs_update_country", actor)
    assert actor.modifiers == {f"sol_obs_{good}_wave_demand_mod": 2.5}
    actor.links["num_locations"] = 0
    mirror.effect("sol_obs_update_country", actor)
    assert not actor.modifiers
    assert mirror.resolve(f"sol_obs_wave_demand_size_{good}", None, None) == 0
    readout = f"sol_obs_display_sub_multiplier_{good}"
    assert mirror.resolve(readout, None, None) == 1
    actor.other_modifiers[f"global_{good}_pop_demand"] = -2
    assert mirror.resolve(readout, actor, None) == 1


@pytest.mark.slow
def test_native_demand_reaches_solver_and_raw_spending_closes_to_funds():
    runtime, country, location, market = test_sol_engel_runtime.EngelTests().fixture(y=1.)
    packaged = read("stable", "in_game/common/scripted_effects/C_SOL_substitution.txt")
    runtime.effects.update({n.key: n.value for n in parse(packaged)})
    runtime.run("sol_solve_country_pop_demand", country)
    base_coffee = country.variables["sol_good_effective_coffee"]
    base_spending = location.variables["sol_location_base_total_spending"]

    mirror = situation_mirror()
    actor, _ = mirror_country([60], [60])
    mirror.effect("sol_obs_update_country", actor)
    country.external.update({g: mirror.resolve(f"modifier:global_{g}_pop_demand", actor, None) for g in GOODS})
    runtime.run("sol_solve_country_pop_demand", country)

    assert country.variables["sol_good_effective_coffee"] == pytest.approx(base_coffee * 3.5)
    assert location.variables["sol_location_base_total_spending"] > base_spending
    unit_spending = runtime.measure_unit_spending(location)
    for pop in POPS:
        expected = sum(runtime.maps[f"sol_market_good_spending_{pop}_{good}", id(market)]
                       * country.variables[f"sol_good_effective_{good}"] for good in CORE)
        assert unit_spending[pop] == pytest.approx(expected)
        assert f"sol_unit_spending_{pop}" not in location.variables
    budget = location.variables["sol_location_liquid_funds"]
    assert location.variables["sol_location_final_demand_scale"] * location.variables[
        "sol_location_base_total_spending"] == pytest.approx(budget)
    assert country.variables["sol_country_base_spending_total"] == pytest.approx(
        location.variables["sol_location_base_total_spending"]
    )
    assert "sol_country_baseline_spending_total" not in country.variables
