"""Substitute response and generated EU5 country demand runtime.

Algorithm A compares historical weighted group averages to the same eligible
neutral basket. Engel and Obsession scale current contributions.
Vendored from local beta 6e8897f3; no identity-profile pipeline.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from gen_whole_group_baskets import (  # noqa: E402
    CORE, GROUPS, POPS, SUBSCRIBED, groups_for_pop, read_quantities, validate_baskets,
)
from sol_goods_order import PRIMARY_GROUP  # noqa: E402
from sol_engel_runtime import ACTIVE_POOLS, ENGEL_DISPLAY_STATS, pool as engel_pool, GROUP_CLASS, CLASSES, render_runtime as render_engel_runtime, render_display_values as render_engel_values

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "data/substitute_groups.json").read_text(encoding="utf-8"))
assert len(CORE) == 56 and len(GROUPS) == 20
assert set(GROUPS) == set(CONFIG["historical_sizes"])
assert CONFIG["algorithm"] == "A" and CONFIG["preference"] == 1 and CONFIG["epsilon"] == 0
validate_baskets(read_quantities(ROOT / "data/target_demand.csv")[0], label="target_demand.csv")
HUD_GOODS = tuple(PRIMARY_GROUP)
HUD_GOODS_LIMIT = 6
HUD_ICON_PREFIX = "SOL_LSHUD_GOOD_ICON_"
OBSESSION_GROUPS = {
    "luxury_drinks": (("coffee", "tea"), ("nobles", "clergy", "burghers", "soldiers")),
    "intoxicants": (("tobacco",), ("nobles", "clergy", "burghers", "commoners")),
}
OBSESSION_WAVE_PER_HEAT = 0.04
OBSESSION_BUDGET_PER_HEAT = 0.01
OBSESSION_OUTCOMES = {-1: 0.5, 1: 2.0}


def render_hud_goods_cache(extra_goods=(), *, profile=None, diet_target="stable") -> str:
    """Select icon labels once per substitution refresh, never in the GUI tick."""
    lines = ["sol_clear_substitution_hud_goods = {"]
    for slot in range(1, HUD_GOODS_LIMIT + 1):
        lines.append(f"\tremove_variable = sol_sub_hud_good_{slot}")
    lines += ["}", "", "sol_refresh_substitution_hud_goods = {",
              "\tsol_clear_substitution_hud_goods = yes",
              "\tif = { limit = { sol_substitution_is_on = yes has_variable = sol_substitute_initialized }",
              "\t\tset_local_variable = { name = sol_sub_hud_count value = 0 }"]
    for good in ((*HUD_GOODS, *extra_goods) if profile is None else profile.hud_goods):
        lines += [f"\t\tif = {{ limit = {{ local_var:sol_sub_hud_count < {HUD_GOODS_LIMIT} has_variable = sol_sub_multiplier_{good} var:sol_sub_multiplier_{good} > 1 }}",
                  "\t\t\tchange_local_variable = { name = sol_sub_hud_count add = 1 }"]
        for slot in range(1, HUD_GOODS_LIMIT + 1):
            branch = "if" if slot == 1 else "else_if"
            lines.append(f"\t\t\t{branch} = {{ limit = {{ local_var:sol_sub_hud_count = {slot} }} set_variable = {{ name = sol_sub_hud_good_{slot} value = flag:{HUD_ICON_PREFIX}{good} }} }}")
        lines.append("\t\t}")
    lines += ["\t\tremove_local_variable = sol_sub_hud_count", "\t}", "}", ""]
    return "\n".join(lines)


def price_weight(ratio: float) -> float:
    for threshold, weight in ((2.30, .25), (1.70, .50), (1.30, .75)):
        if ratio > threshold:
            return weight
    for threshold, weight in ((.40, 2.), (.65, 1.50), (.85, 1.25)):
        if ratio < threshold:
            return weight
    return 1.


def response(weights: dict[str, float], eligible: set[str],
             groups: dict[str, list[str]] | None = None,
             sizes: dict[str, int] | None = None, *,
             pop: str | None = None, removed_goods=(), profile=None,
             obsession_heat: dict[str, float] | None = None,
             obsession_outcomes: dict[str, int | None] | None = None) -> dict[str, float]:
    """Compute basket response with optional market heat and country outcomes.

    Eligible goods have positive market supply and external demand. With
    Obsession inputs, apply the emitted positive-weight gate as well.
    """
    if pop is not None:
        if groups is not None:
            raise ValueError("Pass either explicit groups or a pop subscription")
        groups = groups_for_pop(pop, removed_goods, profile=profile)
    groups = (GROUPS if profile is None else profile.groups) if groups is None else groups
    sizes = (CONFIG["historical_sizes"] if profile is None else profile.historical_sizes) if sizes is None else sizes
    group_budgets = {}
    if obsession_heat or obsession_outcomes:
        eligible = {good for good in eligible if weights[good] > 0}
        weights = weights.copy()
        heat_by_good = obsession_heat or {}
        outcomes_by_good = obsession_outcomes or {}
        for group, (goods, _) in OBSESSION_GROUPS.items():
            budget = 1.
            for good in goods:
                if good not in eligible or good not in groups.get(group, ()):
                    continue
                outcome = outcomes_by_good.get(good)
                if outcome is not None:
                    weights[good] *= OBSESSION_OUTCOMES.get(outcome, 1.)
                else:
                    heat = min(100., max(0., heat_by_good.get(good, 0.)))
                    weights[good] *= 1 + OBSESSION_WAVE_PER_HEAT * heat
                    budget += OBSESSION_BUDGET_PER_HEAT * heat
            group_budgets[group] = budget
    current = {good: 0. for good in weights}
    neutral = current.copy()
    for group, members in groups.items():
        active = [good for good in members if good in eligible]
        total = sum(weights[good] for good in active)
        if not active or total <= 0:
            continue
        for good in active:
            current[good] += (sizes[group] * weights[good] / total) * group_budgets.get(group, 1.)
            neutral[good] += sizes[group] / len(active)
    # Membership-count division cancels in H_T / H_1, including overlaps.
    return {good: current[good] / neutral[good] if neutral[good] > 0 else 1.
            for good in weights}


def aggregate(baselines: list[dict[str, float]],
              responses: list[dict[str, float]]) -> dict[str, float]:
    goods = set().union(*baselines)
    result = {}
    for good in goods:
        base = sum(row.get(good, 0.) for row in baselines)
        target = sum(row.get(good, 0.) * d.get(good, 1.)
                     for row, d in zip(baselines, responses, strict=True))
        result[good] = target / base if base > 0 else 1.
    return result


def map_write(name: str, value: str, indent: str = "\t\t") -> list[str]:
    return [f"{indent}remove_from_global_variable_map = {{ name = {name} key = scope:sol_market_cache }}",
            f"{indent}add_to_global_variable_map = {{ name = {name} key = scope:sol_market_cache value = {value} }}"]


def market_details(good: str, pops: list[str]) -> list[str]:
    lines = [f"\t\tset_local_variable = {{ name = sol_sub_price_weight value = 1 }}"]
    for index, (op, threshold, weight) in enumerate(((">", 2.30, .25), (">", 1.70, .5), (">", 1.30, .75), ("<", .4, 2), ("<", .65, 1.5), ("<", .85, 1.25))):
        kind = "if" if index == 0 else "else_if"
        lines.append(f'\t\t{kind} = {{ limit = {{ local_var:sol_market_actual_price_{good} {op} {{ value = "default_price(goods:{good})" multiply = {threshold} }} }} set_local_variable = {{ name = sol_sub_price_weight value = {weight} }} }}')
    lines += map_write(f"sol_market_substitute_weight_{good}", "local_var:sol_sub_price_weight")
    for pop in pops:
        lines += ["\t\tset_local_variable = { name = sol_sub_unit_cost value = 0 }",
                  f"\t\tif = {{ limit = {{ local_var:sol_market_consumes_{good}_count > 0 }} set_local_variable = {{ name = sol_sub_unit_cost value = {{ value = sol_unit_consumption_{pop}_{good} multiply = local_var:sol_market_effective_price_{good} }} }} }}"]
        lines += map_write(f"sol_market_good_spending_{pop}_{good}", "local_var:sol_sub_unit_cost")
        lines.append(f"\t\tchange_local_variable = {{ name = sol_market_{pop}_unit_spending add = local_var:sol_sub_unit_cost }}")
    lines += ["\t\tremove_local_variable = sol_sub_unit_cost", "\t\tremove_local_variable = sol_sub_price_weight"]
    return lines


def market_key_guard(name, key):
    return f"has_global_variable_map = {name} is_key_in_global_variable_map = {{ name = {name} target = {key} }}"


def spending_miss_goods(rows, effective_goods, external_goods, *, delta):
    key = "scope:sol_location_market"
    lines = []
    for good, _, quantities in rows:
        pops = [p for p in POPS if round(quantities[p], 5) > 0]
        if not pops:
            continue
        effective = f"sol_good_effective_{good}"
        fallback = f"{{ value = 1 add = modifier:global_{good}_pop_demand min = 0 }}" if good in external_goods else "1"
        if good in effective_goods:
            lines += ["scope:sol_spending_country = {",
                      f"if = {{ limit = {{ has_variable = {effective} }} set_local_variable = {{ name = sol_sub_effective value = var:{effective} }} }}",
                      f"else = {{ set_local_variable = {{ name = sol_sub_effective value = {fallback} }} }}", "}"]
        elif good in external_goods:
            lines.append(f"scope:sol_spending_country = {{ set_local_variable = {{ name = sol_sub_effective value = {fallback} }} }}")
        elif delta:
            continue  # Always neutral and included in the market base.
        else:
            lines.append("set_local_variable = { name = sol_sub_effective value = 1 }")
        supply = f"sol_market_consumes_{good}"
        guard = market_key_guard(supply, key)
        supply_value = f'"global_variable_map({supply}|{key})"'
        if delta:
            factor = "local_var:sol_sub_delta"
            lines.append("set_local_variable = { name = sol_sub_delta value = { value = local_var:sol_sub_effective subtract = 1 } }")
            limit = f"{factor} != 0 {guard} {supply_value} > 0"
        else:
            factor = "local_var:sol_sub_effective"
            limit = f"NOT = {{ AND = {{ {guard} {supply_value} <= 0 }} }}"
        lines.append(f"if = {{ limit = {{ {limit} }}")
        for pop in pops:
            name = f"sol_market_good_spending_{pop}_{good}"
            lines += [f"\tif = {{ limit = {{ {market_key_guard(name, key)} }}",
                      f'\t\tchange_local_variable = {{ name = sol_spending_cache_{pop} add = {{ value = "global_variable_map({name}|{key})" multiply = {factor} }} }}', "\t}"]
        lines.append("}")
    return ["\t\t\t\t\t" + line for line in lines]


def render_location_spending(rows, replace: bool = False, extra_goods=(), removed_goods=(), external_goods=(), *, profile=None, diet_target="stable") -> str:
    lines = [f"{'REPLACE:' if replace else ''}sol_compute_substitute_unit_spending = {{",
             "\t# Location scope; reuse country-adjusted unit spending within each market.",
             "\t# Country/world market refresh invalidates the market-keyed owner map."]
    lines += ["\towner ?= { save_scope_as = sol_spending_country }",
              "\tif = { limit = { exists = market exists = owner }",
              "\t\tmarket = {",
              "\t\t\tsave_scope_as = sol_location_market",
              '\t\t\tif = { limit = { NOT = { AND = { has_global_variable_map = sol_country_market_spending_owner is_key_in_global_variable_map = { name = sol_country_market_spending_owner target = scope:sol_location_market } "global_variable_map(sol_country_market_spending_owner|scope:sol_location_market)" = scope:sol_spending_country } } }']
    rows = [row for row in rows if row[0] not in removed_goods]
    subscribed = [p for p in POPS if any(round(q[p], 5) > 0 for _, _, q in rows)]
    effective_goods = set(CORE if profile is None else profile.goods) | set(extra_goods)
    fallback_goods = set(external_goods) | (set(profile.goods) if profile is not None else set())
    key = "scope:sol_location_market"
    base_guard = " ".join(market_key_guard(f"sol_market_base_spending_{p}", key) for p in subscribed)
    lines.append(f"\t\t\t\tif = {{ limit = {{ {base_guard} }}")
    for pop in POPS:
        value = f'"global_variable_map(sol_market_base_spending_{pop}|{key})"' if pop in subscribed else "0"
        lines.append(f"\t\t\t\t\tset_local_variable = {{ name = sol_spending_cache_{pop} value = {value} }}")
    lines.extend(spending_miss_goods(rows, effective_goods, fallback_goods, delta=True))
    lines += ["\t\t\t\t\tremove_local_variable = sol_sub_delta", "\t\t\t\t}", "\t\t\t\telse = {"]
    for pop in POPS:
        lines.append(f"\t\t\t\t\tset_local_variable = {{ name = sol_spending_cache_{pop} value = 0 }}")
    lines.extend(spending_miss_goods(rows, effective_goods, fallback_goods, delta=False))
    lines.append("\t\t\t\t}")
    lines.append("\t\t\t\tremove_local_variable = sol_sub_effective")
    for pop in POPS:
        name = f"sol_country_market_spending_{pop}"
        lines += [f"\t\t\t\tremove_from_global_variable_map = {{ name = {name} key = scope:sol_location_market }}",
                  f"\t\t\t\tadd_to_global_variable_map = {{ name = {name} key = scope:sol_location_market value = local_var:sol_spending_cache_{pop} }}",
                  f"\t\t\t\tremove_local_variable = sol_spending_cache_{pop}"]
    lines += ["\t\t\t\tremove_from_global_variable_map = { name = sol_country_market_spending_owner key = scope:sol_location_market }",
              "\t\t\t\tadd_to_global_variable_map = { name = sol_country_market_spending_owner key = scope:sol_location_market value = scope:sol_spending_country }",
              "\t\t\t}", "\t\t}"]
    for pop in POPS:
        lines.append(f'\t\tset_variable = {{ name = sol_unit_spending_{pop} value = "global_variable_map(sol_country_market_spending_{pop}|scope:sol_location_market)" }}')
    lines += ["\t}", "\telse = {"]
    for pop in POPS:
        lines.append(f"\t\tset_variable = {{ name = sol_unit_spending_{pop} value = 0 }}")
    lines += ["\t}", "}"]
    return "\n".join(lines) + "\n"


def render_modifiers(extra_goods=(), *, profile=None, diet_target="stable") -> str:
    return "# Generated by gen_sol_substitution.py; arithmetic runs in country pulses.\n" + "\n".join(
        f"sol_substitute_{good} = {{\n\tcategory = country\n\trequires_real = no\n"
        f"\tpotential_trigger = {{ has_variable = sol_sub_size_{good} }}\n"
        f"\tscales_with = sol_substitute_{good}_scale\n\tglobal_{good}_pop_demand = 1\n}}\n"
        for good in ((*CORE, *extra_goods) if profile is None else profile.goods))


def render_values(extra_goods=(), *, profile=None, diet_target="stable") -> str:
    lines = ["# Generated by gen_sol_substitution.py"]
    lines += ["sol_substitute_status_display = {", "\tvalue = 0",
              "\tif = { limit = { sol_substitution_is_on = yes }",
              "\t\tvalue = 1",
              "\t\tif = { limit = { has_variable = sol_substitute_initialized } value = 2 }",
              "\t}", "}"]
    for name in ("year", "goods_count", "max_size"):
        lines += [f"sol_substitute_{name}_display = {{", "\tvalue = 0",
                  f"\tif = {{ limit = {{ has_variable = sol_substitute_{name} }} add = var:sol_substitute_{name} }}", "}"]
    for good in ((*CORE, *extra_goods) if profile is None else profile.goods):
        # Shared with the pulse's external-offset read: never read an aggregate
        # modifier from an auto modifier, which could recursively reevaluate it.
        lines += [f"sol_substitute_{good}_scale = {{", "\tvalue = 0",
                  f"\tif = {{ limit = {{ has_variable = sol_sub_size_{good} }} value = var:sol_sub_size_{good} }}", "}"]
        lines += [f"sol_substitute_{good}_display = {{", "\tvalue = 1",
                  f"\tif = {{ limit = {{ has_variable = sol_sub_multiplier_{good} }} value = var:sol_sub_multiplier_{good} }}", "}"]
    return "\n".join(lines) + "\n" + render_engel_values(extra_goods, profile=profile, target=diet_target)


def obsession_location_heat(goods, key):
    """Accumulate weighted heat only at locations where that good is warm."""
    lines = []
    for good, pops in goods.items():
        heat = f"sol_obs_x_{good}"
        name = f"sol_obs_sub_heat_{good}"
        populations = ["local_commoner_population" if pop == "commoners" else f"num_pop_type:{pop}"
                       for pop in pops]
        population = f"value = {populations[0]}" + "".join(f" add = {pop}" for pop in populations[1:])
        lines += [
            f"\t\t\tif = {{ limit = {{ has_variable = {heat} var:{heat} > 0 }}",
            f"\t\t\t\tset_local_variable = {{ name = sol_sub_population_amount value = {{ {population} multiply = var:{heat} }} }}",
            f"\t\t\t\tif = {{ limit = {{ {market_key_guard(name, key)} }}",
            f'\t\t\t\t\tchange_local_variable = {{ name = sol_sub_population_amount add = {{ value = "global_variable_map({name}|{key})" }} }}',
            "\t\t\t\t}",
            f"\t\t\t\tremove_from_global_variable_map = {{ name = {name} key = {key} }}",
            f"\t\t\t\tadd_to_global_variable_map = {{ name = {name} key = {key} value = local_var:sol_sub_population_amount }}",
            "\t\t\t}",
        ]
    return lines


def obsession_market_heat(goods, key):
    lines = []
    for good, pops in goods.items():
        name = f"sol_obs_sub_heat_{good}"
        populations = [f"local_var:sol_sub_population_{pop}" for pop in pops]
        population = f"value = {populations[0]}" + "".join(f" add = {pop}" for pop in populations[1:])
        lines += [
            f"\t\t\tset_local_variable = {{ name = sol_obs_heat_{good} value = 0 }}",
            f"\t\t\tif = {{ limit = {{ {market_key_guard(name, key)} }}",
            f"\t\t\t\tset_local_variable = {{ name = sol_obs_sub_population value = {{ {population} }} }}",
            "\t\t\t\tif = { limit = { local_var:sol_obs_sub_population > 0 }",
            f'\t\t\t\t\tset_local_variable = {{ name = sol_obs_heat_{good} value = {{ value = "global_variable_map({name}|{key})" divide = local_var:sol_obs_sub_population min = 0 max = 100 }} }}',
            "\t\t\t\t}",
            "\t\t\t\tremove_local_variable = sol_obs_sub_population",
            "\t\t\t}",
        ]
    return lines


def market_allocation(groups, subscriptions, sizes, removed, obsession_goods):
    """Calculate group factors once per market and apply each occupation's response."""
    occupations = [('nobles',), ('clergy',), ('burghers',), ('laborers', 'peasants'), ('soldiers',)]
    memberships = {}
    overlaps = set()
    for pops in occupations:
        by_good = {}
        for group in subscriptions[pops[0]]:
            for good in groups[group]:
                if good not in removed:
                    by_good.setdefault(good, []).append(group)
        memberships[pops] = by_good
        overlaps.update(g for g, subscribed in by_good.items() if len(subscribed) > 1)

    lines = []
    scratch = []
    for group, members in groups.items():
        goods = [g for g in members if g not in removed]
        coupled_goods = set(goods).intersection(OBSESSION_GROUPS.get(group, ((), ()))[0], obsession_goods)
        budget = f"sol_obs_budget_{group}"
        if coupled_goods:
            lines.append(f"set_local_variable = {{ name = {budget} value = 1 }}")
            scratch.append(budget)
        lines += ["set_local_variable = { name = sol_sub_group_count value = 0 }",
                  "set_local_variable = { name = sol_sub_group_weight value = 0 }"]
        for good in goods:
            weight = f"sol_sub_weight_{good}"
            count_and_sum = (f"change_local_variable = {{ name = sol_sub_group_count add = 1 }} "
                             f"change_local_variable = {{ name = sol_sub_group_weight add = local_var:{weight} }}")
            if good not in coupled_goods:
                lines.append(f"if = {{ limit = {{ local_var:{weight} > 0 }} {count_and_sum} }}")
                continue
            heat = f"local_var:sol_obs_heat_{good}"
            outcome = f"sol_obs_outcome_{good}"
            lines += [
                f"if = {{ limit = {{ local_var:{weight} > 0 }}",
                "\tscope:sol_sub_country = {",
                f"\t\tif = {{ limit = {{ has_variable = {outcome} }}",
            ]
            for index, (code, factor) in enumerate(OBSESSION_OUTCOMES.items()):
                branch = "if" if index == 0 else "else_if"
                lines.append(f"\t\t\t{branch} = {{ limit = {{ var:{outcome} = {code} }} change_local_variable = {{ name = {weight} multiply = {factor} }} }}")
            lines += [
                "\t\t}",
                f"\t\telse_if = {{ limit = {{ {heat} > 0 }}",
                f"\t\t\tset_local_variable = {{ name = sol_obs_weight_factor value = {{ value = {heat} multiply = {OBSESSION_WAVE_PER_HEAT} add = 1 }} }}",
                f"\t\t\tchange_local_variable = {{ name = {weight} multiply = local_var:sol_obs_weight_factor }}",
                "\t\t\tremove_local_variable = sol_obs_weight_factor",
                f"\t\t\tchange_local_variable = {{ name = {budget} add = {{ value = {heat} multiply = {OBSESSION_BUDGET_PER_HEAT} }} }}",
                "\t\t}",
                "\t}",
                f"\t{count_and_sum}", "}",
            ]
        lines.append("if = { limit = { local_var:sol_sub_group_weight > 0 }")
        if overlaps.intersection(goods):
            name = f"sol_sub_gv_{group}"
            scratch.append(name)
            lines.append(f"\tset_local_variable = {{ name = {name} value = {{ value = {sizes[group]} divide = local_var:sol_sub_group_count }} }}")
        for good in goods:
            weight = f"local_var:sol_sub_weight_{good}"
            lines.append(f"\tif = {{ limit = {{ {weight} > 0 }}")
            factors = [("gr", "local_var:sol_sub_group_count")]
            if good in overlaps:
                factors.append(("gu", sizes[group]))
            for kind, numerator in factors:
                name = f"sol_sub_{kind}_{group}_{good}"
                scratch.append(name)
                budget_scale = f" multiply = local_var:{budget}" if coupled_goods else ""
                lines.append(f"\t\tset_local_variable = {{ name = {name} value = {{ value = {numerator} multiply = {weight} divide = local_var:sol_sub_group_weight{budget_scale} }} }}")
            lines.append("\t}")
        lines.append("}")

    for pops, by_good in memberships.items():
        estate = engel_pool(pops[0])
        limit = " ".join(f"local_var:sol_sub_population_{p} > 0" for p in pops)
        if len(pops) > 1:
            limit = f"OR = {{ {limit} }}"
        lines.append(f"if = {{ limit = {{ {limit} }}")
        for good, subscribed in sorted(by_good.items()):
            # A positive weight guarantees every group containing this good is valid.
            lines.append(f"\tif = {{ limit = {{ local_var:sol_sub_weight_{good} > 0 }}")
            if len(subscribed) == 1:
                group = subscribed[0]
                response = f"local_var:sol_sub_gr_{group}_{good} multiply = local_var:sol_engel_average_{estate}_{GROUP_CLASS[group]}"
            else:
                for kind in ("current", "neutral"):
                    lines.append(f"\t\tset_local_variable = {{ name = sol_sub_{kind}_{good} value = 0 }}")
                for group in subscribed:
                    average = f"local_var:sol_engel_average_{estate}_{GROUP_CLASS[group]}"
                    lines += [f"\t\tchange_local_variable = {{ name = sol_sub_current_{good} add = {{ value = local_var:sol_sub_gu_{group}_{good} multiply = {average} }} }}",
                              f"\t\tchange_local_variable = {{ name = sol_sub_neutral_{good} add = local_var:sol_sub_gv_{group} }}"]
                response = f"local_var:sol_sub_current_{good} divide = local_var:sol_sub_neutral_{good}"
            terms = [f"value = local_var:sol_sub_population_{p} multiply = sol_unit_consumption_{p}_{good}" for p in pops]
            amount = terms[0] + "".join(f" add = {{ {term} }}" for term in terms[1:])
            lines += [f"\t\tset_local_variable = {{ name = sol_sub_response value = {{ value = {response} }} }}",
                      f'\t\tset_local_variable = {{ name = sol_sub_amount value = {{ {amount} multiply = "default_price(goods:{good})" }} }}',
                      f"\t\tchange_local_variable = {{ name = sol_sub_base_{good} add = local_var:sol_sub_amount }}",
                      "\t\tchange_local_variable = { name = sol_sub_amount multiply = local_var:sol_sub_response }",
                      f"\t\tchange_local_variable = {{ name = sol_sub_target_{good} add = local_var:sol_sub_amount }}"]
            if ENGEL_DISPLAY_STATS:
                lines.append(f"\t\tif = {{ limit = {{ scope:sol_sub_country.var:sol_sub_perf_human = 1 }} scope:sol_sub_country = {{ change_variable = {{ name = sol_engel_{estate}_good_{good} add = local_var:sol_sub_amount }} }} }}")
            if len(subscribed) > 1:
                lines += [f"\t\tremove_local_variable = sol_sub_current_{good}", f"\t\tremove_local_variable = sol_sub_neutral_{good}"]
            lines.append("\t}")
        lines.append("}")
    lines.extend("remove_local_variable = " + name for name in scratch)
    return ["\t\t\t" + line for line in lines]


def render_country_runtime(rows, *, removed_goods=(), extra_goods=(), group_overrides=None, group_sizes=None, profile=None, diet_target="stable") -> str:
    removed = set(removed_goods)
    core = CORE if profile is None else profile.goods
    active_core = tuple(good for good in core if good not in removed)
    active_extra = tuple(good for good in extra_goods if good not in removed)
    goods = active_core + active_extra
    quantities = {good: q for good, _, q in rows}
    validate_baskets({good: q for good, q in quantities.items() if good in core}, removed_goods=removed, label="runtime", profile=profile)
    active_quantities = {good: quantities[good] for good in goods if good in quantities}
    if set(active_quantities) != set(goods):
        raise ValueError(f"runtime goods mismatch: expected {sorted(goods)}, got {sorted(active_quantities)}")
    groups = {name: list(members) for name, members in (GROUPS if profile is None else profile.groups).items()}
    for name, members in (group_overrides or {}).items():
        groups[name] = list(members)
    sizes = dict(CONFIG["historical_sizes"] if profile is None else profile.historical_sizes)
    sizes.update(group_sizes or {})
    subscriptions = {pop: [group for group in groups if group in (SUBSCRIBED if profile is None else profile.subscriptions)[pop]] for pop in POPS}
    obsession_goods = {good: pops for group, (members, pops) in OBSESSION_GROUPS.items()
                       for good in members if good in groups.get(group, ()) and good in active_core}
    assert not subscriptions['tribesmen'], "tribesmen must have no substitute basket"
    assert subscriptions['laborers'] == subscriptions['peasants'], "combined allocation requires identical subscriptions"
    populations = tuple(p for p in POPS if subscriptions[p]) + ('commoners',)
    for pop in POPS:
        expected = {good for group in subscriptions[pop] for good in groups[group] if good not in removed_goods}
        actual = {good for good in goods if active_quantities[good][pop] > 0}
        if expected != actual:
            raise ValueError(f"runtime {pop} basket mismatch: missing={sorted(expected - actual)}, extra={sorted(actual - expected)}")
    # PP still inherits the base lumber auto modifier. Retire any size carried
    # over from a base-game save, including on a switch-off before its next solve.
    clear_removed_sizes = [f"\tremove_variable = sol_sub_size_{good}" for good in sorted(removed)]
    lines = ["# Generated by gen_sol_substitution.py; algorithm A, V=1.",
             render_hud_goods_cache(profile=profile),
             "sol_clear_country_substitution = {", *clear_removed_sizes,
             "\tsol_engel_clear_country = yes",
             "\tif = { limit = { sol_sol_is_on = no }",
             "\t\tif = { limit = { OR = { has_variable = sol_pp_ready has_variable = sol_pp_ui_schema } }",
             "\t\t\tevery_owned_location = { sol_pp_clear = yes }",
             "\t\t\tsol_pp_clear = yes",
             "\t\t}", "\t}",
             "\t# Empty/inactive countries without SOL state need no repeated cleanup.",
             "\tif = { limit = { OR = { has_variable = sol_substitute_initialized has_variable = sol_good_effective_amber has_variable = sol_sub_hud_good_1 } }",
             "\tsol_clear_substitution_hud_goods = yes"]
    for good in active_core:
        for field in ("multiplier", "size", "external"):
            lines.append(f"\tremove_variable = sol_sub_{field}_{good}")
        lines.append(f"\tremove_variable = sol_good_effective_{good}")
    for name in ("initialized", "year", "goods_count", "max_size"):
        lines.append(f"\tremove_variable = sol_substitute_{name}")
    for name in ("refresh_count", "human"):
        lines.append(f"\tremove_variable = sol_sub_perf_{name}")
    lines += ["\tevery_market_present_in_country = { save_scope_as = sol_spending_clear_market " + " ".join(f"remove_from_global_variable_map = {{ name = sol_country_market_spending_{field} key = scope:sol_spending_clear_market }}" for field in ("owner", *POPS)) + " }",
              "\t}", "}", "", "sol_refresh_country_substitution = {",
              "\t# Scheduled pulse: subtract the cached auto-modifier contribution before solving.",
              "\tsave_scope_as = sol_sub_country", *clear_removed_sizes,
              "\tif = { limit = { NOT = { has_global_variable = sol_market_substitution_initialized } } sol_refresh_market_pop_demand_maps = yes }",
              "\tset_local_variable = { name = sol_sub_market_missing value = 0 }",
              "\tevery_market_present_in_country = { save_scope_as = sol_sub_market_probe if = { limit = { OR = { NOT = { has_global_variable_map = sol_market_substitute_cache } NOT = { is_key_in_global_variable_map = { name = sol_market_substitute_cache target = scope:sol_sub_market_probe } } } } scope:sol_sub_country = { set_local_variable = { name = sol_sub_market_missing value = 1 } } } }",
              "\tif = { limit = { local_var:sol_sub_market_missing = 1 } sol_refresh_market_pop_demand_maps = yes }",
              "\tremove_local_variable = sol_sub_market_missing",
              "\tset_variable = { name = sol_substitute_goods_count value = 0 }",
              "\tset_variable = { name = sol_substitute_max_size value = 0 }",
              "\tif = { limit = { sol_substitution_is_on = yes }",
              "\t\tset_variable = { name = sol_sub_perf_human value = 0 }",
              "\t\tif = { limit = { is_human = yes } set_variable = { name = sol_sub_perf_human value = 1 } }",
              "\t\tif = { limit = { NOT = { has_variable = sol_sub_perf_refresh_count } } set_variable = { name = sol_sub_perf_refresh_count value = 0 } }",
              "\t\tchange_variable = { name = sol_sub_perf_refresh_count add = 1 }",
              "\t}"]
    for good in active_core:
        lines += [f"\tset_local_variable = {{ name = sol_sub_external_read value = {{ value = 1 add = modifier:global_{good}_pop_demand }} }}",
                  f"\tchange_local_variable = {{ name = sol_sub_external_read subtract = sol_substitute_{good}_scale }}",
                  f"\tset_variable = {{ name = sol_sub_external_{good} value = {{ value = local_var:sol_sub_external_read min = 0 }} }}",
                  f"\tset_variable = {{ name = sol_sub_multiplier_{good} value = 1 }}",
                  f"\tset_local_variable = {{ name = sol_sub_base_{good} value = 0 }}",
                  f"\tset_local_variable = {{ name = sol_sub_target_{good} value = 0 }}"]
    lines += ["\tremove_local_variable = sol_sub_external_read",
              "\tif = { limit = { is_human = no OR = { has_variable = sol_engel_target_goods_v2_ready has_variable = sol_engel_goods_order_v3_ready has_variable = sol_engel_goods_ui_schema } } sol_engel_clear_country_targets = yes }",
              "\tif = { limit = { sol_substitution_is_on = yes num_locations > 0 }",
              *(["\t\tif = { limit = { is_human = yes } sol_engel_reset_country_targets = yes }"] if ENGEL_DISPLAY_STATS else []),
              "\t\t# Basket response is identical for all owned locations in one market.",
              "\t\tevery_market_present_in_country = {",
              "\t\t\tsave_scope_as = sol_sub_population_market"]
    buckets = {}
    for pop in populations:
        population = 'local_commoner_population' if pop == 'commoners' else f'num_pop_type:{pop}'
        buckets[pop] = [(f'sol_sub_market_population_{pop}', population)]
        if pop in ACTIVE_POOLS:
            for category in CLASSES:
                weighted = f'{{ value = {population} multiply = var:sol_engel_factor_{pop}_{category} }}'
                buckets[pop].append((f'sol_engel_adjusted_{pop}_{category}', weighted))

    key = 'scope:sol_sub_population_market'
    for fields in buckets.values():
        for name, _ in fields:
            lines += [f'\t\t\tremove_from_global_variable_map = {{ name = {name} key = {key} }}',
                      f'\t\t\tadd_to_global_variable_map = {{ name = {name} key = {key} value = 0 }}']
    lines += ["\t\t}", "\t\tevery_owned_location = { limit = { is_land = yes exists = market }",
              "\t\t\tsol_engel_prepare_location = yes", "\t\t\tmarket = { save_scope_as = sol_sub_population_market }"]
    for fields in buckets.values():
        lines.append(f'\t\t\tif = {{ limit = {{ {fields[0][1]} > 0 }}')
        for name, addition in fields:
            lines += [f'\t\t\t\tset_local_variable = {{ name = sol_sub_population_amount value = {{ value = "global_variable_map({name}|{key})" add = {addition} }} }}',
                      f'\t\t\t\tremove_from_global_variable_map = {{ name = {name} key = {key} }}',
                      f'\t\t\t\tadd_to_global_variable_map = {{ name = {name} key = {key} value = local_var:sol_sub_population_amount }}']
        lines.append("\t\t\t}")
    lines.extend(obsession_location_heat(obsession_goods, key))
    lines += ["\t\t}", "\t\tevery_market_present_in_country = {", "\t\t\tsave_scope_as = sol_sub_market"]
    for pop in populations:
        lines.append(f'\t\t\tset_local_variable = {{ name = sol_sub_population_{pop} value = "global_variable_map(sol_sub_market_population_{pop}|scope:sol_sub_market)" }}')
    for estate in ACTIVE_POOLS:
        lines.append(f'\t\t\tif = {{ limit = {{ local_var:sol_sub_population_{estate} > 0 }}')
        for c in CLASSES:
            lines.append(f'\t\t\t\tset_local_variable = {{ name = sol_engel_average_{estate}_{c} value = {{ value = "global_variable_map(sol_engel_adjusted_{estate}_{c}|scope:sol_sub_market)" divide = local_var:sol_sub_population_{estate} }} }}')
        lines.append("\t\t\t}")
    for good in active_core:
        name = f"sol_market_substitute_weight_{good}"
        supply = f"sol_market_consumes_{good}"
        lines += [f"\t\t\tset_local_variable = {{ name = sol_sub_weight_{good} value = 0 }}",
                  f"\t\t\tif = {{ limit = {{ has_global_variable_map = {name} is_key_in_global_variable_map = {{ name = {name} target = scope:sol_sub_market }} has_global_variable_map = {supply} is_key_in_global_variable_map = {{ name = {supply} target = scope:sol_sub_market }}",
                  f'\t\t\t\t"global_variable_map({supply}|scope:sol_sub_market)" > 0 scope:sol_sub_country.var:sol_sub_external_{good} > 0 }}',
                  f'\t\t\t\tset_local_variable = {{ name = sol_sub_weight_{good} value = "global_variable_map({name}|scope:sol_sub_market)" }}', "\t\t\t}"]
    lines.extend(obsession_market_heat(obsession_goods, "scope:sol_sub_market"))
    lines.extend(market_allocation(groups, subscriptions, sizes, removed, obsession_goods))
    for good in active_core:
        lines.append(f"\t\t\tremove_local_variable = sol_sub_weight_{good}")
    for name in ("group_count", "group_weight", "amount", "response"):
        lines.append(f"\t\t\tremove_local_variable = sol_sub_{name}")
    for pop in populations:
        lines.append(f"\t\t\tremove_local_variable = sol_sub_population_{pop}")
        lines.append(f"\t\t\tremove_from_global_variable_map = {{ name = sol_sub_market_population_{pop} key = scope:sol_sub_market }}")
    for pop in ACTIVE_POOLS:
        for category in CLASSES:
            lines += [f'\t\t\tremove_local_variable = sol_engel_average_{pop}_{category}',
                      f'\t\t\tremove_from_global_variable_map = {{ name = sol_engel_adjusted_{pop}_{category} key = scope:sol_sub_market }}']
    for good in obsession_goods:
        lines += [f"\t\t\tremove_local_variable = sol_obs_heat_{good}",
                  f"\t\t\tremove_from_global_variable_map = {{ name = sol_obs_sub_heat_{good} key = scope:sol_sub_market }}"]
    lines += ["\t\t}", "\t\tremove_local_variable = sol_sub_population_amount", "\t}"]
    for good in active_core:
        lines += [f"\tif = {{ limit = {{ local_var:sol_sub_base_{good} > 0 }}",
                  f"\t\tset_variable = {{ name = sol_sub_multiplier_{good} value = {{ value = local_var:sol_sub_target_{good} divide = local_var:sol_sub_base_{good} min = 0 }} }}",
                  "\t\tchange_variable = { name = sol_substitute_goods_count add = 1 }", "\t}",
                  f"\tset_variable = {{ name = sol_sub_size_{good} value = {{ value = var:sol_sub_multiplier_{good} subtract = 1 multiply = var:sol_sub_external_{good} }} }}",
                  f"\tset_local_variable = {{ name = sol_sub_abs value = var:sol_sub_size_{good} }}",
                  "\tif = { limit = { local_var:sol_sub_abs < 0 } change_local_variable = { name = sol_sub_abs multiply = -1 } }",
                  "\tif = { limit = { local_var:sol_sub_abs < 0.02 }",
                  f"\t\tset_variable = {{ name = sol_sub_size_{good} value = 0 }}",
                  "\t\tset_local_variable = { name = sol_sub_abs value = 0 }",
                  "\t}",
                  f"\tset_variable = {{ name = sol_good_effective_{good} value = {{ value = var:sol_sub_external_{good} add = var:sol_sub_size_{good} min = 0 }} }}",
                  "\tif = { limit = { local_var:sol_sub_abs > var:sol_substitute_max_size } set_variable = { name = sol_substitute_max_size value = local_var:sol_sub_abs } }",
                  # Keep zero available until all spending/summary reads above
                  # finish, then remove it so the auto potential is false.
                  f"\tif = {{ limit = {{ var:sol_sub_size_{good} = 0 }} remove_variable = sol_sub_size_{good} }}",
                  f"\tremove_local_variable = sol_sub_base_{good}"]
    if ENGEL_DISPLAY_STATS:
        lines.append("\tif = { limit = { is_human = yes sol_substitution_is_on = yes num_locations > 0 }")
        for good in active_core:
            lines.append(f"\t\tset_variable = {{ name = sol_engel_total_good_{good} value = local_var:sol_sub_target_{good} }}")
        lines += ["\t\tsol_engel_publish_country_targets = yes", "\t}"]
    for good in active_core:
        lines.append(f"\tremove_local_variable = sol_sub_target_{good}")
    lines += ["\tremove_local_variable = sol_sub_abs",
              "\tset_variable = { name = sol_substitute_year value = current_year }",
              "\tset_variable = { name = sol_substitute_initialized value = 1 }",
              "\tsol_refresh_substitution_hud_goods = yes",
              "\t# Disabled substitution retains only the solver's external-demand baseline.",
              "\tif = { limit = { sol_substitution_is_on = no }",
              "\t\tsol_clear_country_substitution = yes"]
    for good in active_core:
        lines.append(f"\t\tset_variable = {{ name = sol_good_effective_{good} value = {{ value = 1 add = modifier:global_{good}_pop_demand min = 0 }} }}")
    lines.append("\t}")
    lines += ["\t# Invalidate country-specific unit totals before the following location solve.",
              "\tevery_market_present_in_country = { save_scope_as = sol_spending_clear_market remove_from_global_variable_map = { name = sol_country_market_spending_owner key = scope:sol_spending_clear_market } }",
              "}"]
    if profile is not None:
        # An old save may have valid base markers but no target-specific weights.
        anchor = "\tif = { limit = { NOT = { has_global_variable = sol_market_substitution_initialized } } sol_refresh_market_pop_demand_maps = yes }"
        lines[lines.index(anchor)] = f"\tif = {{ limit = {{ OR = {{ NOT = {{ has_global_variable = sol_market_substitution_initialized }} NOT = {{ has_global_variable = {profile.cache_schema} }} }} }} sol_refresh_market_pop_demand_maps = yes }}"
    # Version 2 is the rebalanced vanilla basket. Compatibility retains version 1.
    # Rebuild market costs after a release upgrade or switching between the two.
    version = 2 if diet_target in ("stable", "sol_standalone") else 1
    guard = "NOT = { has_global_variable = sol_market_substitution_initialized }"
    versioned_guard = (
        "NOT = { AND = { has_global_variable = sol_market_substitution_initialized "
        f"global_var:sol_market_substitution_initialized = {version} }} }}"
    )
    lines = [line.replace(guard, versioned_guard) for line in lines]
    return "\n".join(lines) + "\n" + render_engel_runtime([r for r in rows if r[0] in goods], groups, subscriptions, diet={}, profile=profile, target=diet_target)
