"""Exercise Obsession through emitted substitution and SOL spending effects."""
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from gen_market_unit_consumption import _load_good_rows
from sol_substitution import CONFIG, CORE, POPS, ROOT, response
import test_sol_engel_runtime
from test_sol_obsession_situations import situation_mirror
from test_sol_obsession_trial import mirror_country
from test_sol_substitution import Runtime, Scope, parse


def stock_market(runtime, country, supplied, *, weights=None, pops=None):
    market = runtime.market(dict.fromkeys(CORE, 1.) | (weights or {}), supplied=supplied)
    location = Scope("location", owner=country, market=market, pops=pops or {"nobles": 100})
    country.locations.append(location)
    for good in supplied:
        for pop in POPS:
            cost = runtime.quantities[f"sol_unit_consumption_{pop}_{good}"] * runtime.prices[good]
            runtime.maps[f"sol_market_good_spending_{pop}_{good}", id(market)] = cost
    runtime.sum_base_spending(market)
    return location


def multiplier(country, good):
    return country.variables[f"sol_sub_multiplier_{good}"]


@pytest.mark.parametrize("good,peer", [("coffee", "cocoa"), ("tea", "cocoa"), ("tobacco", "beer")])
@pytest.mark.parametrize("heat", [0, 25, 50, 100, 120])
def test_linear_good_weight_and_group_budget(good, peer, heat):
    runtime = Runtime(_load_good_rows())
    country = Scope("country")
    location = stock_market(runtime, country, {good, peer})
    location.variables[f"sol_obs_x_{good}"] = heat
    runtime.run("sol_refresh_country_substitution", country)

    h = min(100, heat)
    actual = {g: multiplier(country, g) for g in (good, peer)}
    assert actual[good] / actual[peer] == pytest.approx(1 + .04 * h)
    assert sum(actual.values()) / 2 == pytest.approx(1 + .01 * h)
    reference = response(dict.fromkeys(actual, 1.), set(actual), pop="nobles",
                         obsession_heat={good: heat}, obsession_outcomes={good: None})
    assert actual == pytest.approx(reference)
    assert runtime.operations["every_owned_location"] == 1
    assert not runtime.local_context
    assert not any(name.startswith("sol_obs_sub_heat_") for name, _ in runtime.maps)


@pytest.mark.parametrize("heats", [{"coffee": 100, "tea": 100}, {"coffee": 20, "tea": 50, "tobacco": 75}])
def test_stacked_budget_reaches_overlap_via_current_contribution(heats):
    runtime = Runtime(_load_good_rows())
    country = Scope("country")
    supplied = {"coffee", "tea", "wine", "tobacco"}
    location = stock_market(runtime, country, supplied)
    location.variables.update({f"sol_obs_x_{good}": value for good, value in heats.items()})
    runtime.run("sol_refresh_country_substitution", country)

    coffee, tea, tobacco = (heats.get(good, 0) for good in ("coffee", "tea", "tobacco"))
    luxury_budget = 1 + .01 * coffee + .01 * tea
    intoxicant_budget = 1 + .01 * tobacco
    luxury_weight = 3 + .04 * (coffee + tea)
    intoxicant_weight = 2 + .04 * tobacco
    sizes = CONFIG["historical_sizes"]
    current_wine = (sizes["luxury_drinks"] * luxury_budget / luxury_weight
                    + sizes["intoxicants"] * intoxicant_budget / intoxicant_weight)
    neutral_wine = sizes["luxury_drinks"] / 3 + sizes["intoxicants"] / 2
    assert multiplier(country, "wine") == pytest.approx(current_wine / neutral_wine)
    assert multiplier(country, "coffee") == pytest.approx(3 * (1 + .04 * coffee) / luxury_weight * luxury_budget)
    assert multiplier(country, "tea") == pytest.approx(3 * (1 + .04 * tea) / luxury_weight * luxury_budget)
    assert multiplier(country, "tobacco") == pytest.approx(2 * (1 + .04 * tobacco) / intoxicant_weight * intoxicant_budget)
    assert {g: multiplier(country, g) for g in supplied} == pytest.approx(
        response(dict.fromkeys(supplied, 1.), supplied, pop="nobles", obsession_heat=heats))


@pytest.mark.parametrize("cache_complete", [True, False])
def test_unsupplied_goods_neither_enter_spending_nor_raise_wine_budget(cache_complete):
    runtime = Runtime(_load_good_rows())
    country = Scope("country", variables={"sol_obs_outcome_coffee": 1, "sol_obs_outcome_tobacco": 1})
    location = stock_market(runtime, country, {"tea", "wine", "beer"})
    location.variables.update(sol_obs_x_coffee=100, sol_obs_x_tobacco=100)
    # Retained costs with a known zero supply must also be excluded from spending.
    for good in ("coffee", "tobacco"):
        runtime.maps[f"sol_market_good_spending_nobles_{good}", id(location.market)] = 100
    runtime.run("sol_refresh_country_substitution", country)
    if not cache_complete:
        runtime.maps.pop(("sol_market_substitute_cache", id(location.market)))
    runtime.run("sol_compute_substitute_unit_spending", location)
    assert country.variables["sol_substitute_goods_count"] == 3
    assert all(multiplier(country, good) == 1 for good in CORE)
    assert location.variables["sol_unit_spending_nobles"] == pytest.approx(
        sum(runtime.maps[f"sol_market_good_spending_nobles_{good}", id(location.market)]
            for good in ("tea", "wine", "beer")))
    relevant = dict.fromkeys(("coffee", "tea", "wine", "beer", "tobacco"), 1.)
    heat = {"coffee": 100, "tobacco": 100}
    outcomes = dict.fromkeys(heat, 1)
    assert response(relevant, {"tea", "wine", "beer"}, pop="nobles",
                    obsession_heat=heat, obsession_outcomes=outcomes) == relevant
    assert response(relevant | dict.fromkeys(heat, 0.), set(relevant), pop="nobles",
                    obsession_heat=heat, obsession_outcomes=outcomes) == relevant


@pytest.mark.parametrize("good,peer", [("coffee", "cocoa"), ("tea", "cocoa"), ("tobacco", "beer")])
@pytest.mark.parametrize("outcome,heat,factor", [(1, 100, 2.), (-1, 50, .5), (0, 19, 1.)])
def test_country_outcome_overrides_residual_heat_and_budget(good, peer, outcome, heat, factor):
    runtime = Runtime(_load_good_rows())
    country = Scope("country", variables={f"sol_obs_outcome_{good}": outcome})
    location = stock_market(runtime, country, {good, peer})
    location.variables[f"sol_obs_x_{good}"] = heat
    runtime.run("sol_refresh_country_substitution", country)
    actual = {g: multiplier(country, g) for g in (good, peer)}
    assert actual[good] / actual[peer] == pytest.approx(factor)
    assert sum(actual.values()) / 2 == pytest.approx(1.)
    assert actual == pytest.approx(response(dict.fromkeys(actual, 1.), set(actual), pop="nobles",
                                           obsession_heat={good: heat}, obsession_outcomes={good: outcome}))


@pytest.mark.parametrize("started,policy,hot,wave_months,outcome,weight", [
    (-99.9, -1, 1, 0, -1, 0.5),
    (99.9, 1, 1, 0, 1, 2.0),
    (25, 1, 0, 23, 0, 1.0),
])
def test_monthly_settlement_sets_the_coupled_demand_weight(started, policy, hot, wave_months, outcome, weight):
    mirror = situation_mirror()
    actor, _ = mirror_country([0] * 10, [0] * 10)
    actor.variables.update(sol_obs_stance_coffee=started, sol_obs_policy_coffee=policy,
                           sol_obs_hot20_coffee=hot, sol_obs_wave_months_coffee=wave_months)
    if wave_months:
        actor.variables["sol_obs_wave_seen_coffee"] = 1
    mirror.effect("sol_obs_update_country", actor)
    assert actor.variables["sol_obs_outcome_coffee"] == outcome
    assert actor.variables["sol_obs_policy_coffee"] == policy

    runtime = Runtime(_load_good_rows())
    country = Scope("country", variables=actor.variables.copy())
    location = stock_market(runtime, country, {"coffee", "cocoa"})
    location.variables["sol_obs_x_coffee"] = 70
    runtime.run("sol_refresh_country_substitution", country)
    assert multiplier(country, "coffee") / multiplier(country, "cocoa") == pytest.approx(weight)
    assert multiplier(country, "coffee") + multiplier(country, "cocoa") == pytest.approx(2.)


def test_resolved_coffee_and_active_tea_apply_independent_coupling():
    runtime = Runtime(_load_good_rows())
    country = Scope("country", variables={"sol_obs_outcome_coffee": 1})
    supplied = {"coffee", "tea", "cocoa"}
    location = stock_market(runtime, country, supplied)
    location.variables.update(sol_obs_x_coffee=100, sol_obs_x_tea=100)
    runtime.run("sol_refresh_country_substitution", country)

    actual = {good: multiplier(country, good) for good in supplied}
    assert actual["coffee"] / actual["cocoa"] == pytest.approx(2.)
    assert actual["tea"] / actual["cocoa"] == pytest.approx(5.)
    assert sum(actual.values()) / len(supplied) == pytest.approx(2.)
    assert actual == pytest.approx(response(dict.fromkeys(supplied, 1.), supplied, pop="nobles",
                                           obsession_heat={"coffee": 100, "tea": 100},
                                           obsession_outcomes={"coffee": 1}))


@pytest.mark.parametrize("human", [True, False])
def test_market_heat_uses_subscribed_population_and_country_isolation(human):
    runtime = Runtime(_load_good_rows())
    country, other = Scope("country", human=human), Scope("country", human=human)
    supplied = {"coffee", "tea", "cocoa", "tobacco", "beer", "wine"}
    hot = stock_market(runtime, country, supplied, pops={"nobles": 1, "soldiers": 3,
                                                        "laborers": 30, "tribesmen": 1000})
    hot.variables.update(sol_obs_x_coffee=100, sol_obs_x_tea=30, sol_obs_x_tobacco=100)
    cold = Scope("location", owner=country, market=hot.market, pops={"clergy": 3, "burghers": 3})
    cold.variables.update(sol_obs_x_coffee=0, sol_obs_x_tea=10, sol_obs_x_tobacco=-1)
    empty = stock_market(runtime, country, supplied, pops={"tribesmen": 100})
    empty.variables.update(sol_obs_x_coffee=100, sol_obs_x_tea=100, sol_obs_x_tobacco=100)
    country.locations.append(cold)
    other.locations.append(Scope("location", owner=other, market=hot.market, pops={"nobles": 100}))

    shared = {key: value for key, value in runtime.maps.items() if key[0].startswith("sol_market_sub_")}
    runtime.run("sol_refresh_country_substitution", country)
    # Drink population is 4 hot / 6 cold, tobacco is 34 hot / 6 cold.
    heats = {"coffee": 40, "tea": 18, "tobacco": 85}
    for good in supplied:
        expected, total = 0., 0.
        for location in (hot, cold):
            for pop, population in location.pops.items():
                reference = response(dict.fromkeys(supplied, 1.), supplied, pop=pop, obsession_heat=heats)
                amount = population * runtime.quantities[f"sol_unit_consumption_{pop}_{good}"]
                expected += amount * reference[good]
                total += amount
        assert multiplier(country, good) == pytest.approx(expected / total)
    runtime.run("sol_refresh_country_substitution", other)
    assert all(multiplier(other, good) == 1 for good in supplied)
    assert runtime.operations["every_owned_location"] == 2  # One visit to each country's location list.
    assert not runtime.local_context
    assert not any(name.startswith("sol_obs_sub_") for name, _ in runtime.maps)
    assert {key: value for key, value in runtime.maps.items() if key[0].startswith("sol_market_sub_")} == shared


def test_cold_runtime_and_explicit_tradition_are_exactly_neutral():
    runtime = Runtime(_load_good_rows())
    country = Scope("country")
    weights = dict.fromkeys(CORE, 1.) | {"coffee": .5, "wine": 2}
    location = stock_market(runtime, country, set(CORE), weights=weights)
    runtime.run("sol_refresh_country_substitution", country)
    before = country.variables.copy()
    location.variables.update(sol_obs_x_coffee=0, sol_obs_x_tea=0, sol_obs_x_tobacco=0)
    country.variables.update(sol_obs_outcome_coffee=0, sol_obs_outcome_tea=0, sol_obs_outcome_tobacco=0)
    runtime.run("sol_refresh_country_substitution", country)
    assert {k: v for k, v in before.items() if k.startswith(("sol_good_effective_", "sol_sub_multiplier_"))} == {
        k: v for k, v in country.variables.items() if k.startswith(("sol_good_effective_", "sol_sub_multiplier_"))}
    assert response(weights, set(CORE), pop="nobles") == response(
        weights, set(CORE), pop="nobles", obsession_heat={"coffee": 0}, obsession_outcomes={"coffee": 0})


def test_effective_demand_reaches_solver_and_raw_spending_closes_to_funds():
    runtime, country, location, market = test_sol_engel_runtime.EngelTests().fixture(y=1.)
    packaged = ROOT / "src/stable/in_game/common/scripted_effects/C_SOL_substitution.txt"
    runtime.effects.update({n.key: n.value for n in parse(packaged.read_text(encoding="utf-8-sig"))})
    runtime.run("sol_solve_country_pop_demand", country)
    base_coffee = country.variables["sol_good_effective_coffee"]
    base_spending = location.variables["sol_location_base_total_spending"]
    location.variables.update(sol_obs_x_coffee=100, sol_obs_x_tea=100, sol_obs_x_tobacco=100)
    runtime.run("sol_solve_country_pop_demand", country)
    assert country.variables["sol_good_effective_coffee"] > base_coffee
    assert location.variables["sol_location_base_total_spending"] > base_spending
    for pop in POPS:
        expected = sum(runtime.maps[f"sol_market_good_spending_{pop}_{good}", id(market)]
                       * country.variables[f"sol_good_effective_{good}"] for good in CORE)
        assert location.variables[f"sol_unit_spending_{pop}"] == pytest.approx(expected)
    budget = location.variables["sol_location_liquid_funds"]
    assert location.variables["sol_location_final_demand_scale"] * location.variables[
        "sol_location_base_total_spending"] == pytest.approx(budget)
    assert country.variables["sol_country_baseline_spending_total"] == pytest.approx(budget)
