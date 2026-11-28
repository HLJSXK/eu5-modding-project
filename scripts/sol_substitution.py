"""Price-only substitute response and generated EU5 country demand runtime.

Algorithm A compares historical weighted group averages to the same eligible
neutral basket. Beta algorithm retained; user-approved Engel group multipliers are the only economic extension.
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
from sol_engel_runtime import ENGEL_DISPLAY_STATS, pool as engel_pool, GROUP_CLASS, CLASSES, render_runtime as render_engel_runtime, render_display_values as render_engel_values

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "data/substitute_groups.json").read_text(encoding="utf-8"))
assert len(CORE) == 56 and len(GROUPS) == 20
assert set(GROUPS) == set(CONFIG["historical_sizes"])
assert CONFIG["algorithm"] == "A" and CONFIG["preference"] == 1 and CONFIG["epsilon"] == 0
validate_baskets(read_quantities(ROOT / "data/target_demand.csv")[0], label="target_demand.csv")
HUD_GOODS = tuple(PRIMARY_GROUP)
HUD_GOODS_LIMIT = 6
HUD_ICON_PREFIX = "SOL_LSHUD_GOOD_ICON_"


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
             pop: str | None = None, removed_goods=(), profile=None) -> dict[str, float]:
    if pop is not None:
        if groups is not None:
            raise ValueError("Pass either explicit groups or a pop subscription")
        groups = groups_for_pop(pop, removed_goods, profile=profile)
    groups = (GROUPS if profile is None else profile.groups) if groups is None else groups
    sizes = (CONFIG["historical_sizes"] if profile is None else profile.historical_sizes) if sizes is None else sizes
    current = {good: 0. for good in weights}
    neutral = current.copy()
    for group, members in groups.items():
        active = [good for good in members if good in eligible]
        total = sum(weights[good] for good in active)
        if not active or total <= 0:
            continue
        for good in active:
            current[good] += sizes[group] * weights[good] / total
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
    lines += ["\t\tremove_local_variable = sol_sub_unit_cost", "\t\tremove_local_variable = sol_sub_price_weight"]
    return lines


def render_location_spending(rows, replace: bool = False, extra_goods=(), removed_goods=(), external_goods=(), *, profile=None, diet_target="stable") -> str:
    lines = [f"{'REPLACE:' if replace else ''}sol_compute_substitute_unit_spending = {{",
             "\t# Location scope; reuse country-adjusted unit spending within each market.",
             "\t# Country/world market refresh invalidates the market-keyed owner map."]
    for pop in POPS:
        lines.append(f"\tset_variable = {{ name = sol_unit_spending_{pop} value = 0 }}")
    lines += ["\towner ?= { save_scope_as = sol_spending_country }",
              "\tif = { limit = { exists = market exists = owner }",
              "\t\tmarket = {",
              "\t\t\tsave_scope_as = sol_location_market",
              '\t\t\tif = { limit = { NOT = { AND = { has_global_variable_map = sol_country_market_spending_owner is_key_in_global_variable_map = { name = sol_country_market_spending_owner target = scope:sol_location_market } "global_variable_map(sol_country_market_spending_owner|scope:sol_location_market)" = scope:sol_spending_country } } }']
    for pop in POPS:
        lines.append(f"\t\t\t\tset_local_variable = {{ name = sol_spending_cache_{pop} value = 0 }}")
    removed = set(removed_goods)
    for good, _, quantities in rows:
        if good in removed:
            continue
        lines.append("\t\t\t\tset_local_variable = { name = sol_sub_effective value = 1 }")
        if good in external_goods:
            lines.append(f"\t\t\t\tscope:sol_spending_country = {{ set_local_variable = {{ name = sol_sub_external_fallback value = {{ value = 1 add = modifier:global_{good}_pop_demand min = 0 }} }} save_scope_value_as = {{ name = sol_spending_external value = local_var:sol_sub_external_fallback }} remove_local_variable = sol_sub_external_fallback }}")
            lines.append("\t\t\t\tset_local_variable = { name = sol_sub_effective value = scope:sol_spending_external }")
        if profile is not None and good in profile.goods:
            # A first location solve or a partial old save may lack the country cache.
            # Reading the aggregate here already includes any currently active auto delta.
            lines.append(f"\t\t\t\tif = {{ limit = {{ scope:sol_spending_country = {{ NOT = {{ has_variable = sol_good_effective_{good} }} }} }} scope:sol_spending_country = {{ set_local_variable = {{ name = sol_sub_effective value = {{ value = 1 add = modifier:global_{good}_pop_demand min = 0 }} }} }} }}")
        if good in (CORE if profile is None else profile.goods) or good in extra_goods:
            lines.append(f"\t\t\t\tif = {{ limit = {{ scope:sol_spending_country = {{ has_variable = sol_good_effective_{good} }} }} set_local_variable = {{ name = sol_sub_effective value = scope:sol_spending_country.var:sol_good_effective_{good} }} }}")
        for pop in POPS:
            if round(quantities[pop], 5) <= 0:
                continue
            name = f"sol_market_good_spending_{pop}_{good}"
            lines += [f"\t\t\t\tif = {{ limit = {{ has_global_variable_map = {name} is_key_in_global_variable_map = {{ name = {name} target = scope:sol_location_market }} }}",
                      f'\t\t\t\t\tchange_local_variable = {{ name = sol_spending_cache_{pop} add = {{ value = "global_variable_map({name}|scope:sol_location_market)" multiply = local_var:sol_sub_effective }} }}',
                      "\t\t\t\t}"]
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
        for field in ("multiplier", "size", "external", "base", "target"):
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
                  f"\tset_variable = {{ name = sol_sub_base_{good} value = 0 }}",
                  f"\tset_variable = {{ name = sol_sub_target_{good} value = 0 }}"]
    lines += ["\tremove_local_variable = sol_sub_external_read",
              "\tif = { limit = { sol_substitution_is_on = yes num_locations > 0 }",
              *(["\t\tsol_engel_reset_country_targets = yes"] if ENGEL_DISPLAY_STATS else []),
              "\t\t# Basket response is identical for all owned locations in one market.",
              "\t\tevery_market_present_in_country = {",
              "\t\t\tsave_scope_as = sol_sub_population_market"]
    for pop in POPS:
        lines += [f"\t\t\tremove_from_global_variable_map = {{ name = sol_sub_market_population_{pop} key = scope:sol_sub_population_market }}",
                  f"\t\t\tadd_to_global_variable_map = {{ name = sol_sub_market_population_{pop} key = scope:sol_sub_population_market value = 0 }}"]
    for pop in POPS:
        for category in CLASSES:
            name=f'sol_engel_adjusted_{pop}_{category}'
            lines += [f'remove_from_global_variable_map = {{ name = {name} key = scope:sol_sub_population_market }}',
                      f'add_to_global_variable_map = {{ name = {name} key = scope:sol_sub_population_market value = 0 }}']
    # The map key, rather than local_var scope, isolates each market's population.
    lines += ["\t\t}", "\t\tevery_owned_location = { limit = { is_land = yes exists = market }",
              "\t\t\tsol_engel_prepare_location = yes",
              "\t\t\tmarket = { save_scope_as = sol_sub_population_market }"]
    for pop in POPS:
        lines += [f'\t\t\tset_local_variable = {{ name = sol_sub_population_amount value = {{ value = "global_variable_map(sol_sub_market_population_{pop}|scope:sol_sub_population_market)" add = num_pop_type:{pop} }} }}',
                  f"\t\t\tremove_from_global_variable_map = {{ name = sol_sub_market_population_{pop} key = scope:sol_sub_population_market }}",
                  f"\t\t\tadd_to_global_variable_map = {{ name = sol_sub_market_population_{pop} key = scope:sol_sub_population_market value = local_var:sol_sub_population_amount }}"]
    for pop in POPS:
        for category in CLASSES:
            name=f'sol_engel_adjusted_{pop}_{category}'
            lines += [f'set_local_variable = {{ name = sol_sub_population_amount value = {{ value = "global_variable_map({name}|scope:sol_sub_population_market)" add = {{ value = num_pop_type:{pop} multiply = var:sol_engel_factor_{pop}_{category} }} }} }}',
                      f'remove_from_global_variable_map = {{ name = {name} key = scope:sol_sub_population_market }}',
                      f'add_to_global_variable_map = {{ name = {name} key = scope:sol_sub_population_market value = local_var:sol_sub_population_amount }}']
    lines += ["\t\t}", "\t\tevery_market_present_in_country = {",
              "\t\t\tsave_scope_as = sol_sub_market"]
    for pop in POPS:
        lines.append(f'\t\t\tset_local_variable = {{ name = sol_sub_population_{pop} value = "global_variable_map(sol_sub_market_population_{pop}|scope:sol_sub_market)" }}')
    for pop in POPS:
        for category in CLASSES:
            lines += [f'set_local_variable = {{ name = sol_engel_average_{pop}_{category} value = 1 }}',
                      f'if = {{ limit = {{ local_var:sol_sub_population_{pop} > 0 }} set_local_variable = {{ name = sol_engel_average_{pop}_{category} value = {{ value = "global_variable_map(sol_engel_adjusted_{pop}_{category}|scope:sol_sub_market)" divide = local_var:sol_sub_population_{pop} }} }} }}']
    for good in active_core:
        name = f"sol_market_substitute_weight_{good}"
        supply = f"sol_market_consumes_{good}"
        lines += [f"\t\t\tset_local_variable = {{ name = sol_sub_weight_{good} value = 0 }}",
                  f"\t\t\tif = {{ limit = {{ has_global_variable_map = {name} is_key_in_global_variable_map = {{ name = {name} target = scope:sol_sub_market }} has_global_variable_map = {supply} is_key_in_global_variable_map = {{ name = {supply} target = scope:sol_sub_market }}",
                  f'\t\t\t\t"global_variable_map({supply}|scope:sol_sub_market)" > 0 scope:sol_sub_country.var:sol_sub_external_{good} > 0 }}',
                  f'\t\t\t\tset_local_variable = {{ name = sol_sub_weight_{good} value = "global_variable_map({name}|scope:sol_sub_market)" }}', "\t\t\t}"]
    for pop in POPS:
        pop_groups = {name: [g for g in groups[name] if g not in removed] for name in subscriptions[pop]}
        used = sorted({good for members in pop_groups.values() for good in members})
        if not used:
            continue
        lines.append(f"\t\t\tif = {{ limit = {{ local_var:sol_sub_population_{pop} > 0 }}")
        for good in used:
            lines += [f"\t\t\t\tset_local_variable = {{ name = sol_sub_current_{good} value = 0 }}",
                      f"\t\t\t\tset_local_variable = {{ name = sol_sub_neutral_{good} value = 0 }}"]
        for group, active in pop_groups.items():
            if not active:
                continue
            size = sizes[group]
            lines += ["\t\t\t\tset_local_variable = { name = sol_sub_group_count value = 0 }",
                      "\t\t\t\tset_local_variable = { name = sol_sub_group_weight value = 0 }"]
            for good in active:
                lines.append(f"\t\t\t\tif = {{ limit = {{ local_var:sol_sub_weight_{good} > 0 }} change_local_variable = {{ name = sol_sub_group_count add = 1 }} change_local_variable = {{ name = sol_sub_group_weight add = local_var:sol_sub_weight_{good} }} }}")
            lines.append("\t\t\t\tif = { limit = { local_var:sol_sub_group_weight > 0 local_var:sol_sub_group_count > 0 }")
            for good in active:
                lines += [f"\t\t\t\t\tif = {{ limit = {{ local_var:sol_sub_weight_{good} > 0 }}",
                          f"\t\t\t\t\t\tchange_local_variable = {{ name = sol_sub_current_{good} add = {{ value = {size} multiply = local_var:sol_sub_weight_{good} divide = local_var:sol_sub_group_weight multiply = local_var:sol_engel_average_{pop}_{GROUP_CLASS[group]} }} }}",
                          f"\t\t\t\t\t\tchange_local_variable = {{ name = sol_sub_neutral_{good} add = {{ value = {size} divide = local_var:sol_sub_group_count }} }}", "\t\t\t\t\t}"]
            lines.append("\t\t\t\t}")
        for good in used:
            lines += [f"\t\t\t\tif = {{ limit = {{ local_var:sol_sub_neutral_{good} > 0 }}",
                      f'\t\t\t\t\tset_local_variable = {{ name = sol_sub_amount value = {{ value = local_var:sol_sub_population_{pop} multiply = sol_unit_consumption_{pop}_{good} multiply = "default_price(goods:{good})" }} }}',
                      f"\t\t\t\t\tset_local_variable = {{ name = sol_sub_response value = {{ value = local_var:sol_sub_current_{good} divide = local_var:sol_sub_neutral_{good} }} }}",
                      "\t\t\t\t\tsave_scope_value_as = { name = sol_sub_base_amount value = local_var:sol_sub_amount }",
                      "\t\t\t\t\tsave_scope_value_as = { name = sol_sub_target_amount value = { value = local_var:sol_sub_amount multiply = local_var:sol_sub_response } }",
                      f"\t\t\t\t\tscope:sol_sub_country = {{ change_variable = {{ name = sol_sub_base_{good} add = scope:sol_sub_base_amount }} change_variable = {{ name = sol_sub_target_{good} add = scope:sol_sub_target_amount }} " + (f"change_variable = {{ name = sol_engel_{engel_pool(pop)}_good_{good} add = scope:sol_sub_target_amount }} " if ENGEL_DISPLAY_STATS else "") + "}",
                      "\t\t\t\t}",
                      f"\t\t\t\tremove_local_variable = sol_sub_current_{good}",
                      f"\t\t\t\tremove_local_variable = sol_sub_neutral_{good}"]
        lines.append("\t\t\t}")
    for good in active_core:
        lines.append(f"\t\t\tremove_local_variable = sol_sub_weight_{good}")
    for name in ("group_count", "group_weight", "amount", "response"):
        lines.append(f"\t\t\tremove_local_variable = sol_sub_{name}")
    for pop in POPS:
        lines.append(f"\t\t\tremove_local_variable = sol_sub_population_{pop}")
        lines.append(f"\t\t\tremove_from_global_variable_map = {{ name = sol_sub_market_population_{pop} key = scope:sol_sub_market }}")
    for pop in POPS:
        for category in CLASSES:
            lines += [f'remove_local_variable = sol_engel_average_{pop}_{category}',
                      f'remove_from_global_variable_map = {{ name = sol_engel_adjusted_{pop}_{category} key = scope:sol_sub_market }}']
    lines += ["\t\t}", "\t\tremove_local_variable = sol_sub_population_amount", "\t}"]
    for good in active_core:
        lines += [f"\tif = {{ limit = {{ var:sol_sub_base_{good} > 0 }}",
                  f"\t\tset_variable = {{ name = sol_sub_multiplier_{good} value = {{ value = var:sol_sub_target_{good} divide = var:sol_sub_base_{good} min = 0 }} }}",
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
                  *([f"\tset_variable = {{ name = sol_engel_total_good_{good} value = var:sol_sub_target_{good} }}"] if ENGEL_DISPLAY_STATS else []),
                  f"\tremove_variable = sol_sub_base_{good}", f"\tremove_variable = sol_sub_target_{good}"]
    lines += ["\tremove_local_variable = sol_sub_abs",
              "\tset_variable = { name = sol_substitute_year value = current_year }",
              "\tset_variable = { name = sol_substitute_initialized value = 1 }",
              "\tsol_refresh_substitution_hud_goods = yes",
              *(["\tsol_engel_publish_country_targets = yes"] if ENGEL_DISPLAY_STATS else []),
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
