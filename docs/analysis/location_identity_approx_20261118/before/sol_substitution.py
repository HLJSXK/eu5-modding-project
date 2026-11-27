"""Price-only substitute response and generated EU5 country demand runtime.

Full subscribed group budgets are independent of supply. Country-refresh budget caches and generated quantity numerators feed market-price normalization. Engel factors are applied once after price normalization.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from gen_whole_group_baskets import (  # noqa: E402
    CORE, GROUPS, POPS, SUBSCRIBED, groups_for_pop, read_quantities, validate_baskets,
)
from sol_engel_runtime import ENGEL_DISPLAY_STATS, CLASSES as ENGEL_CLASSES, GROUP_CLASS, class_shares, pool as engel_pool, fmt, render_runtime as render_engel_runtime, render_display_values as render_engel_values
from sol_goods_order import PRIMARY_GROUP
from decimal import Decimal  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "data/substitute_groups.json").read_text(encoding="utf-8"))
assert len(CORE) == 56 and len(GROUPS) == 20
assert set(GROUPS) == set(CONFIG["historical_sizes"])
assert CONFIG["algorithm"] == "market_price_budget" and CONFIG["preference"] == 1 and CONFIG["epsilon"] == 0
validate_baskets(read_quantities(ROOT / "data/target_demand.csv")[0], label="target_demand.csv")
HUD_GOODS = tuple(PRIMARY_GROUP)
HUD_GOODS_LIMIT = 6
HUD_ICON_PREFIX = "SOL_LSHUD_GOOD_ICON_"


def render_hud_goods_cache(extra_goods=(), *, profile=None) -> str:
    """Select icon labels once per substitution refresh, never in the GUI tick."""
    lines = ["sol_clear_substitution_hud_goods = {"]
    for slot in range(1, HUD_GOODS_LIMIT + 1):
        lines.append(f"\tremove_variable = sol_sub_hud_good_{slot}")
    lines += ["}", "", "sol_refresh_substitution_hud_goods = {",
              "\tsol_clear_substitution_hud_goods = yes",
              "\tif = { limit = { sol_substitution_is_on = yes has_variable = sol_substitute_initialized has_variable = sol_sub_components_initialized }",
              "\t\tset_local_variable = { name = sol_sub_hud_count value = 0 }"]
    for good in ((*HUD_GOODS, *extra_goods) if profile is None else profile.hud_goods):
        lines += [f"\t\tif = {{ limit = {{ local_var:sol_sub_hud_count < {HUD_GOODS_LIMIT} has_variable = sol_sub_allocation_multiplier_{good} var:sol_sub_allocation_multiplier_{good} > 1 }}",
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
             pop: str | None = None, removed_goods=(), profile=None, quantities=None, prices=None, external=None, market_prices=None) -> dict[str, float]:
    if pop is not None:
        if groups is not None:
            raise ValueError("Pass either explicit groups or a pop subscription")
        groups = groups_for_pop(pop, removed_goods, profile=profile)
    groups = (GROUPS if profile is None else profile.groups) if groups is None else groups
    sizes = (CONFIG["historical_sizes"] if profile is None else profile.historical_sizes) if sizes is None else sizes
    quantities = {good: 1. for good in weights} if quantities is None else quantities
    prices = {good: 1. for good in weights} if prices is None else prices
    market_prices = prices if market_prices is None else market_prices
    external = {good: 1. for good in weights} if external is None else external
    memberships = {good: sum(good in members for members in groups.values()) for good in {g for members in groups.values() for g in members}}
    current = {good: 0. for good in weights}
    supported = set()
    for members in groups.values():
        active = [good for good in members if good in eligible and weights[good] > 0 and external.get(good, 1.) > 0 and quantities.get(good, 0.) > 0]
        budgets = {good: quantities.get(good, 0.) * prices[good] / memberships[good]
                   for good in members if quantities.get(good,0.)>0}
        total = sum(budgets.values())
        weighted = sum(budgets[good] * weights[good] * external.get(good,1.) * max(0., market_prices[good]) / prices[good]
                       for good in active if prices[good] > 0)
        if weighted <= 0:
            continue
        for good in active:
            current[good] += weights[good] * external.get(good,1.) * total / weighted / memberships[good]
            supported.add(good)
    return {good: current[good] if quantities.get(good,0.)>0 else 1. for good in weights}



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


def render_location_spending(rows, replace: bool = False, extra_goods=(), removed_goods=(), external_goods=(), *, profile=None, diet_target='stable') -> str:
    from sol_diet_profiles import load_target_profiles
    diet=load_target_profiles(diet_target)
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
            lines.append(f"\t\t\t\tscope:sol_spending_country = {{ set_local_variable = {{ name = sol_sub_external_fallback value = 1 }} save_scope_value_as = {{ name = sol_spending_external value = local_var:sol_sub_external_fallback }} remove_local_variable = sol_sub_external_fallback }}")
            lines.append("\t\t\t\tset_local_variable = { name = sol_sub_effective value = scope:sol_spending_external }")
        if profile is not None and good in profile.goods:
            # A first location solve or a partial old save may lack the country cache.
            # Reading the aggregate here already includes any currently active auto delta.
            lines.append(f"\t\t\t\tif = {{ limit = {{ scope:sol_spending_country = {{ NOT = {{ has_variable = sol_good_effective_{good} }} }} }} scope:sol_spending_country = {{ set_local_variable = {{ name = sol_sub_effective value = 1 }} }} }}")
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
    lines += ['save_scope_as = sol_diet_spending_location',
              'if = { limit = { OR = { NOT = { has_variable = sol_diet_location_cached } '+ ' '.join(f'AND = {{ num_pop_type:{p} > 0 NOT = {{ has_variable_map = sol_diet_loc_{p} }} }}' for p in POPS)+' } } sol_diet_cache_location = yes }']
    zero_goods={g for values in diet.profiles.values() for g,v in values.items() if v==0}
    for pop in POPS:
        lines += [f'set_local_variable = {{ name = sol_diet_spending_total value = 0 }}',
                  f'every_key_in_variable_map = {{ variable = sol_diet_loc_{pop}',
                  'set_local_variable = { name = sol_diet_map_key value = this }']
        for index in diet.profiles: lines.append(f'if = {{ limit = {{ local_var:sol_diet_map_key = flag:sol_diet_{index} }} set_local_variable = {{ name = sol_diet_profile_id value = {index} }} }}')
        lines += ['scope:sol_diet_spending_location = {',f'set_local_variable = {{ name = sol_diet_spending_cost value = var:sol_unit_spending_{pop} }}']
        for good,_,q in rows:
            if good not in zero_goods or q[pop]<=0: continue
            name=f'sol_market_good_spending_{pop}_{good}'
            lines += [f'if = {{ limit = {{ sol_diet_factor_{good} = 0 has_global_variable_map = {name} is_key_in_global_variable_map = {{ name = {name} target = scope:sol_location_market }} }}',
                      'set_local_variable = { name = sol_diet_spending_effective value = 1 }',
                      f'if = {{ limit = {{ scope:sol_spending_country = {{ has_variable = sol_good_effective_{good} }} }} set_local_variable = {{ name = sol_diet_spending_effective value = scope:sol_spending_country.var:sol_good_effective_{good} }} }}',
                      f'change_local_variable = {{ name = sol_diet_spending_cost subtract = {{ value = "global_variable_map({name}|scope:sol_location_market)" multiply = local_var:sol_diet_spending_effective }} }}','}']
        lines += [f'change_local_variable = {{ name = sol_diet_spending_total add = {{ value = "variable_map(sol_diet_loc_{pop}|local_var:sol_diet_map_key)" multiply = local_var:sol_diet_spending_cost }} }}','}', '}',
                  f'if = {{ limit = {{ num_pop_type:{pop} > 0 }} set_variable = {{ name = sol_unit_spending_{pop} value = {{ value = local_var:sol_diet_spending_total divide = num_pop_type:{pop} min = 0 }} }} }}']
    lines += [f'remove_local_variable = sol_diet_{n}' for n in ('map_key','profile_id','spending_cost','spending_total','spending_effective')]
    lines += ['}', '}']
    return _indent_effects('\n'.join(lines))


def render_modifiers(extra_goods=(), *, profile=None) -> str:
    return "# Generated by gen_sol_substitution.py; arithmetic runs in country pulses.\n" + "\n".join(
        f"sol_substitute_{good} = {{\n\tcategory = country\n\trequires_real = no\n"
        f"\tpotential_trigger = {{ sol_substitution_is_on = yes has_variable = sol_sub_size_{good} }}\n"
        f"\tscales_with = sol_substitute_{good}_scale\n\tglobal_{good}_pop_demand = 1\n}}\n"
        for good in ((*CORE, *extra_goods) if profile is None else profile.goods))


def render_component_values(good):
    out=[]
    for field in ('engel','allocation'):
        out += [f'sol_substitute_{good}_{field}_display = {{ value = 1 if = {{ limit = {{ has_variable = sol_sub_{field}_multiplier_{good} }} value = var:sol_sub_{field}_multiplier_{good} }} }}']
    out += [f'sol_substitute_{good}_components_ready = {{ value = 0 if = {{ limit = {{ sol_substitution_is_on = yes has_variable = sol_sub_components_initialized has_variable = sol_sub_engel_multiplier_{good} has_variable = sol_sub_allocation_multiplier_{good} }} value = 1 }} }}']
    return '\n'.join(out)+'\n'


def render_values(extra_goods=(), *, profile=None) -> str:
    lines = ["# Generated by gen_sol_substitution.py",
             'sol_substitute_components_ready_display = { value = 0 if = { limit = { sol_substitution_is_on = yes has_variable = sol_sub_components_initialized } value = 1 } }']
    lines += ["sol_substitute_status_display = {", "\tvalue = 0",
              "\tif = { limit = { sol_substitution_is_on = yes }",
              "\t\tvalue = 1",
              "\t\tif = { limit = { has_variable = sol_substitute_initialized } value = 2 }",
              "\t}", "}"]
    for name in ("year", "goods_count", "max_size"):
        lines += [f"sol_substitute_{name}_display = {{", "\tvalue = 0",
                  f"\tif = {{ limit = {{ has_variable = sol_substitute_{name} }} add = var:sol_substitute_{name} }}", "}"]
    for group in (*(GROUPS if profile is None else profile.groups), "total"):
        name=f"sol_sub_unmet_budget_{group}"
        lines += [f'{name}_display = {{ value = 0 if = {{ limit = {{ sol_substitution_is_on = yes has_variable = {name} }} value = var:{name} }} }}']
    for good in ((*CORE, *extra_goods) if profile is None else profile.goods):
        # Shared with the pulse's external-offset read: never read an aggregate
        # modifier from an auto modifier, which could recursively reevaluate it.
        lines += [f"sol_substitute_{good}_scale = {{", "\tvalue = 0",
                  f"\tif = {{ limit = {{ sol_substitution_is_on = yes has_variable = sol_sub_size_{good} }} value = var:sol_sub_size_{good} }}", "}"]
        lines += [f"sol_substitute_{good}_display = {{", "\tvalue = 1",
                  f"\tif = {{ limit = {{ has_variable = sol_sub_multiplier_{good} }} value = var:sol_sub_multiplier_{good} }}", "}"]
        lines.append(render_component_values(good))
    return "\n".join(lines) + "\n" + render_engel_values(extra_goods, profile=profile)


def _indent_effects(text: str) -> str:
    """Keep nested calls indented for compatibility wrappers and symbol indexes."""
    out=[]; depth=0
    for raw in text.splitlines():
        line=raw.strip()
        syntax=re.sub(r'"(?:\\.|[^"\\])*"|#[^\n]*', '', line)
        out.append("\t" * max(0,depth-int(syntax.startswith("}"))) + line if line else "")
        depth += syntax.count("{")-syntax.count("}")
        if depth < 0: raise ValueError("Unbalanced substitution output")
    if depth: raise ValueError("Unbalanced substitution output")
    return "\n".join(out)+"\n"


def render_diet_location_cache(diet):
    out=['sol_diet_clear_location = {','remove_variable = sol_diet_location_cached']
    out += [f'clear_variable_map = sol_diet_loc_{p}' for p in POPS]
    out += ['}', 'sol_diet_cache_location = {','sol_diet_clear_location = yes','save_scope_as = sol_diet_cache_owner','every_pop = {',
            'set_local_variable = { name = sol_diet_culture_id value = sol_diet_culture_id }',
            'set_local_variable = { name = sol_diet_religion_id value = sol_diet_religion_id }',
            'set_local_variable = { name = sol_diet_profile_id value = sol_diet_profile_id }',
            'save_scope_value_as = { name = sol_diet_size value = pop_size }']
    for i in diet.profiles: out.append(f'if = {{ limit = {{ local_var:sol_diet_profile_id = {i} }} set_local_variable = {{ name = sol_diet_map_key value = flag:sol_diet_{i} }} }}')
    for p in POPS:
        out += [f'if = {{ limit = {{ pop_type = pop_type:{p} }} scope:sol_diet_cache_owner = {{',
                'set_local_variable = { name = sol_diet_count value = 0 }',
                f'if = {{ limit = {{ is_key_in_variable_map = {{ name = sol_diet_loc_{p} target = local_var:sol_diet_map_key }} }} set_local_variable = {{ name = sol_diet_count value = "variable_map(sol_diet_loc_{p}|local_var:sol_diet_map_key)" }} }}',
                'change_local_variable = { name = sol_diet_count add = scope:sol_diet_size }',
                f'remove_from_variable_map = {{ name = sol_diet_loc_{p} key = local_var:sol_diet_map_key }}',
                f'add_to_variable_map = {{ name = sol_diet_loc_{p} key = local_var:sol_diet_map_key value = local_var:sol_diet_count }}','} }']
    out += ['}', 'set_variable = { name = sol_diet_location_cached value = 1 }']
    out += [f'remove_local_variable = sol_diet_{n}' for n in ('culture_id','religion_id','profile_id','map_key','count')]
    out += ['}']
    return _indent_effects('\n'.join(out))


def render_diet_global_buckets(diet):
    """Fully literal four-field IO wrappers; the group algorithm remains shared."""
    fields=('population',*ENGEL_CLASSES)
    out=[]
    for pop in POPS:
        for index in diet.profiles:
            out += [f'sol_diet_collect_{pop}_{index} = {{','scope:sol_sub_country = {',
                    f'if = {{ limit = {{ NOT = {{ is_target_in_variable_list = {{ name = sol_diet_active_{pop} target = flag:sol_diet_{index} }} }} }}',
                    f'add_to_variable_list = {{ name = sol_diet_active_{pop} target = flag:sol_diet_{index} }}',
                    'every_in_list = { variable = sol_diet_refresh_markets']
            for field in fields:
                name=f'sol_diet_{pop}_{field}_{index}'
                out += [f'remove_from_global_variable_map = {{ name = {name} key = this }}',
                        f'add_to_global_variable_map = {{ name = {name} key = this value = 0 }}']
            out += ['}','}','}']
            for field in fields:
                name=f'sol_diet_{pop}_{field}_{index}'
                amount='scope:sol_diet_size' if field=='population' else f'{{ value = scope:sol_diet_size multiply = scope:sol_diet_location.var:sol_engel_factor_{pop}_{field} }}'
                out += [f'set_local_variable = {{ name = sol_diet_count value = "global_variable_map({name}|scope:sol_diet_market)" }}',
                        f'change_local_variable = {{ name = sol_diet_count add = {amount} }}',
                        f'remove_from_global_variable_map = {{ name = {name} key = scope:sol_diet_market }}',
                        f'add_to_global_variable_map = {{ name = {name} key = scope:sol_diet_market value = local_var:sol_diet_count }}']
            out += ['remove_local_variable = sol_diet_count','}',f'sol_diet_load_{pop}_{index} = {{']
            for field in fields:
                out += [f'set_local_variable = {{ name = sol_diet_bucket_{field} value = "global_variable_map(sol_diet_{pop}_{field}_{index}|scope:sol_diet_market)" }}']
            out += ['}',f'sol_diet_remove_{pop}_{index} = {{','scope:sol_diet_cleanup_country = {',
                    'every_in_list = { variable = sol_diet_refresh_markets']
            for field in fields:
                out += [f'remove_from_global_variable_map = {{ name = sol_diet_{pop}_{field}_{index} key = this }}']
            out += ['}','}','}']
    out += ['sol_diet_clear_market_buckets = {','save_scope_as = sol_diet_cleanup_country']
    for pop in POPS:
        out += [f'every_in_list = {{ variable = sol_diet_active_{pop}',
                'set_local_variable = { name = sol_diet_cleanup_profile value = this }']
        for index in diet.profiles:
            out += [f'if = {{ limit = {{ local_var:sol_diet_cleanup_profile = flag:sol_diet_{index} }} sol_diet_remove_{pop}_{index} = yes }}']
        out += ['}',f'clear_variable_list = sol_diet_active_{pop}']
    out += ['clear_variable_list = sol_diet_refresh_markets','remove_local_variable = sol_diet_cleanup_profile','}']
    return _indent_effects('\n'.join(out))


def render_country_runtime(rows, *, removed_goods=(), extra_goods=(), group_overrides=None, group_sizes=None, profile=None, diet_target='stable') -> str:
    from sol_diet_profiles import load_target_profiles
    diet = load_target_profiles(diet_target)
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
    fixed_setup=[]; fixed_cleanup=[]; fixed_by_pop={}
    for pop in POPS:
        setup=[]; cleanup=[]
        fixed_setup.append(f"remove_local_variable = sol_fixed_ready_{pop}")
        pop_groups={name:[g for g in groups[name] if g not in removed] for name in subscriptions[pop]}
        used=sorted({g for members in pop_groups.values() for g in members})
        memberships={g:sum(g in members for members in pop_groups.values()) for g in used}
        for good in used:
            scaled=int(round(round(quantities[good][pop],5)*100000))
            name=f'sol_fixed_slice_{pop}_{good}'
            setup += [f'set_local_variable = {{ name = {name} value = {Decimal(scaled)*Decimal(str(dict((g,p) for g,p,q in rows)[good]))/Decimal(memberships[good]):.5f} }}']
            cleanup += [f'remove_local_variable = {name}']
        for group,members in pop_groups.items():
            name=f'sol_fixed_budget_{pop}_{group}'
            budget=sum(Decimal(int(round(round(quantities[g][pop],5)*100000)))*Decimal(str(dict((x,p) for x,p,q in rows)[g]))/Decimal(memberships[g]) for g in members)
            setup += [f'set_local_variable = {{ name = {name} value = {budget:.5f} }}']
            cleanup += [f'remove_local_variable = {name}']
        fixed_by_pop[pop]=setup+[f'set_local_variable = {{ name = sol_fixed_ready_{pop} value = 1 }}']
        fixed_cleanup += [f'if = {{ limit = {{ has_local_variable = sol_fixed_ready_{pop} }}', *cleanup, f'remove_local_variable = sol_fixed_ready_{pop}', '}']
    lines = ["# Generated by gen_sol_substitution.py; base-price target budget, market-price cost normalization.",
             render_hud_goods_cache(profile=profile),
             "sol_clear_country_substitution = {",
             "\tsol_diet_clear_market_buckets = yes",
             "\tif = { limit = { OR = { sol_sol_is_on = no num_locations = 0 } } sol_pp_clear = yes }",
             "\tsol_engel_clear_country = yes",
             "\tevery_owned_location = { sol_diet_clear_location = yes if = { limit = { owner = { sol_sol_is_on = no } } sol_pp_clear = yes } }",
             "\t# Empty/inactive countries without SOL state need no repeated cleanup.",
             "\tif = { limit = { OR = { has_variable = sol_substitute_initialized has_variable = sol_good_effective_amber has_variable = sol_sub_hud_good_1 } }",
             "\tsol_clear_substitution_hud_goods = yes"]
    for name in (*groups, "total"):
        lines.append(f"\tremove_variable = sol_sub_unmet_budget_{name}")
    for good in active_core:
        for field in ("multiplier", "size", "external", "base", "target", "weight_factor", "engel_only", "engel_multiplier", "allocation_multiplier"):
            lines.append(f"\tremove_variable = sol_sub_{field}_{good}")
        lines.append(f"\tremove_variable = sol_good_effective_{good}")
    for name in ("initialized", "year", "goods_count", "max_size"):
        lines.append(f"\tremove_variable = sol_substitute_{name}")
    lines.append('\tremove_variable = sol_sub_components_initialized')
    for name in ("refresh_count", "human"):
        lines.append(f"\tremove_variable = sol_sub_perf_{name}")
    lines += ["\tevery_market_present_in_country = { save_scope_as = sol_spending_clear_market " + " ".join(f"remove_from_global_variable_map = {{ name = sol_country_market_spending_{field} key = scope:sol_spending_clear_market }}" for field in ("owner", *POPS)) + " }",
              "\t}", "}", "", "sol_refresh_country_substitution = {",
              "\t# Scheduled pulse: subtract the cached auto-modifier contribution before solving.",
              "\tsave_scope_as = sol_sub_country",
              "\tremove_variable = sol_sub_components_initialized",
              "\tremove_variable = sol_engel_target_goods_v2_ready",
              "\tremove_variable = sol_engel_goods_order_v3_ready",
              "\tsol_diet_clear_market_buckets = yes",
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
    for name in (*groups, "total"):
        lines.append(f"\tset_variable = {{ name = sol_sub_unmet_budget_{name} value = 0 }}")
    for good in active_core:
        lines += [f"\tset_variable = {{ name = sol_sub_weight_factor_{good} value = {{ value = 1 add = modifier:sol_{good}_weight min = 0 }} }}",
                  f"\tset_local_variable = {{ name = sol_sub_external_read value = 1 }}",

                  f"\tset_variable = {{ name = sol_sub_external_{good} value = {{ value = local_var:sol_sub_external_read min = 0 }} }}",
                  f"\tset_variable = {{ name = sol_sub_multiplier_{good} value = 1 }}",
                  f"\tset_variable = {{ name = sol_sub_base_{good} value = 0 }}",
                  f"\tset_variable = {{ name = sol_sub_target_{good} value = 0 }}",
                  f"\tset_variable = {{ name = sol_sub_engel_only_{good} value = 0 }}",
                  f"\tremove_variable = sol_sub_engel_multiplier_{good}",
                  f"\tremove_variable = sol_sub_allocation_multiplier_{good}"]
    lines += ["\tremove_local_variable = sol_sub_external_read",
              "\tif = { limit = { sol_substitution_is_on = yes num_locations > 0 }",
              "\t\tsol_engel_refresh_reference = yes",
              "\t\tsol_engel_reset_country_targets = yes",
              *fixed_setup,
              "\t\t# Price response is shared per market; Engel-adjusted populations carry location differences.",
              "\t\tevery_market_present_in_country = {",
              "\t\t\tsave_scope_as = sol_diet_index_market",
              "\t\t\tscope:sol_sub_country = { add_to_variable_list = { name = sol_diet_refresh_markets target = scope:sol_diet_index_market } }"]
    lines += ['}', 'every_owned_location = { limit = { is_land = yes exists = market }',
              'sol_engel_prepare_location = yes', 'sol_diet_clear_location = yes', 'save_scope_as = sol_diet_location',
              'market = { save_scope_as = sol_diet_market }', 'every_pop = {',
              'set_local_variable = { name = sol_diet_culture_id value = sol_diet_culture_id }',
              'set_local_variable = { name = sol_diet_religion_id value = sol_diet_religion_id }',
              'set_local_variable = { name = sol_diet_profile_id value = sol_diet_profile_id }',
              'save_scope_value_as = { name = sol_diet_size value = pop_size }']
    for index in diet.profiles:
        lines.append(f'if = {{ limit = {{ local_var:sol_diet_profile_id = {index} }} set_local_variable = {{ name = sol_diet_map_key value = flag:sol_diet_{index} }}')
        for pop in POPS:
            lines.append(f'if = {{ limit = {{ pop_type = pop_type:{pop} }} sol_diet_collect_{pop}_{index} = yes }}')
        lines.append('}')
    for pop in POPS:
        lines += [f'if = {{ limit = {{ pop_type = pop_type:{pop} }}',
                  'scope:sol_diet_location = {',
                  'set_local_variable = { name = sol_diet_count value = 0 }',
                  f'if = {{ limit = {{ is_key_in_variable_map = {{ name = sol_diet_loc_{pop} target = local_var:sol_diet_map_key }} }} set_local_variable = {{ name = sol_diet_count value = "variable_map(sol_diet_loc_{pop}|local_var:sol_diet_map_key)" }} }}',
                  'change_local_variable = { name = sol_diet_count add = scope:sol_diet_size }',
                  f'remove_from_variable_map = {{ name = sol_diet_loc_{pop} key = local_var:sol_diet_map_key }}',
                  f'add_to_variable_map = {{ name = sol_diet_loc_{pop} key = local_var:sol_diet_map_key value = local_var:sol_diet_count }}','}', '}']
    lines += ['remove_local_variable = sol_diet_count' , 'remove_local_variable = sol_diet_profile_id', 'remove_local_variable = sol_diet_map_key', 'remove_local_variable = sol_diet_culture_id', 'remove_local_variable = sol_diet_religion_id', '}', 'set_variable = { name = sol_diet_location_cached value = 1 }', '}',
              'every_market_present_in_country = { save_scope_as = sol_sub_market save_scope_as = sol_diet_market']
    # Reuse one guarded market/base ratio per good across all populations/groups.
    for good in active_core:
        lines += [f'\t\t\tset_local_variable = {{ name = sol_price_ratio_{good} value = {{ value = 0 if = {{ limit = {{ "default_price(goods:{good})" > 0 }} value = "market_price(goods:{good})" min = 0 divide = "default_price(goods:{good})" }} }} }}']
    for good in active_core:
        name = f"sol_market_substitute_weight_{good}"
        supply = f"sol_market_consumes_{good}"
        lines += [f"\t\t\tset_local_variable = {{ name = sol_sub_market_weight_{good} value = 0 }}",
                  f"\t\t\tif = {{ limit = {{ has_global_variable_map = {name} is_key_in_global_variable_map = {{ name = {name} target = scope:sol_sub_market }} has_global_variable_map = {supply} is_key_in_global_variable_map = {{ name = {supply} target = scope:sol_sub_market }}",
                  f'\t\t\t\t"global_variable_map({supply}|scope:sol_sub_market)" > 0 scope:sol_sub_country.var:sol_sub_external_{good} > 0 }}',
                  f'\t\t\t\tset_local_variable = {{ name = sol_sub_market_weight_{good} value = {{ value = "global_variable_map({name}|scope:sol_sub_market)" multiply = {{ value = scope:sol_sub_country.var:sol_sub_weight_factor_{good} }} }} }}', "\t\t\t}"]
    allocation_effects=[]
    for pop in POPS:
        pop_groups = {name: [g for g in groups[name] if g not in removed] for name in subscriptions[pop]}
        used = sorted({good for members in pop_groups.values() for good in members})
        if not used:
            continue
        lines += ['scope:sol_sub_country = {',f'every_in_list = {{ variable = sol_diet_active_{pop}',
                  'set_local_variable = { name = sol_diet_map_key value = this }']
        for index in diet.profiles:
            lines.append(f'if = {{ limit = {{ local_var:sol_diet_map_key = flag:sol_diet_{index} }} set_local_variable = {{ name = sol_diet_profile_id value = {index} }} sol_diet_load_{pop}_{index} = yes sol_diet_allocate_{pop} = yes }}')
        lines += ['}','}']
        country_lines=lines
        lines=allocation_effects
        lines += [f'sol_diet_allocate_{pop} = {{','scope:sol_sub_market = {',
                  'if = { limit = { local_var:sol_diet_bucket_population > 0 }',
                  f'set_local_variable = {{ name = sol_sub_population_{pop} value = local_var:sol_diet_bucket_population }}']
        lines += [f'if = {{ limit = {{ NOT = {{ has_local_variable = sol_fixed_ready_{pop} }} }}', *fixed_by_pop[pop], '}']
        for category in ENGEL_CLASSES:
            lines += [f'set_local_variable = {{ name = sol_engel_average_{pop}_{category} value = {{ value = local_var:sol_diet_bucket_{category} divide = local_var:sol_sub_population_{pop} }} }}']
        mix_vars={};mix_cleanup=[]
        for good in used:
            shares=class_shares(groups,subscriptions,pop,good)
            active=[(c,w) for c,w in zip(ENGEL_CLASSES,shares) if w]
            if len(active)==1:
                mix_vars[good]=f'local_var:sol_engel_average_{pop}_{active[0][0]}'
                continue
            vector=tuple(shares)
            if vector not in mix_vars:
                name=f'sol_sub_engel_mix_{pop}_{len(mix_cleanup)}'
                if len(active)==2 and all(w==.5 for c,w in active):
                    value=f'value = local_var:sol_engel_average_{pop}_{active[0][0]} add = local_var:sol_engel_average_{pop}_{active[1][0]} multiply = 0.5'
                else:
                    member_groups=[g for g in subscriptions[pop] if good in groups[g]]
                    counts={c:sum(GROUP_CLASS[g]==c for g in member_groups) for c in ENGEL_CLASSES}
                    value='value = 0 '+' '.join(f'add = {{ value = local_var:sol_engel_average_{pop}_{c} multiply = {count} }}' for c,count in counts.items() if count)+f' divide = {len(member_groups)}'
                lines += [f'set_local_variable = {{ name = {name} value = {{ {value} }} }}']
                mix_vars[vector]='local_var:'+name;mix_cleanup.append(name)
            mix_vars[good]=mix_vars[vector]
        for good in used:
            lines += [f'set_local_variable = {{ name = sol_sub_diet_{good} value = sol_diet_factor_{good} }}',
                      f'set_local_variable = {{ name = sol_sub_weight_{good} value = {{ value = local_var:sol_sub_market_weight_{good} multiply = local_var:sol_sub_diet_{good} }} }}']
        for good in used:
            lines += [f"\t\t\t\tset_local_variable = {{ name = sol_sub_current_{good} value = 0 }}",
                      f"\t\t\t\tset_local_variable = {{ name = sol_sub_neutral_{good} value = 0 }}"]
        memberships = {good: sum(good in members for members in pop_groups.values()) for good in used}
        for group, active in pop_groups.items():
            if not active:
                continue
            terms=' '.join(f'add = {{ value = local_var:sol_fixed_slice_{pop}_{g} multiply = local_var:sol_sub_weight_{g} multiply = local_var:sol_price_ratio_{g} }}' for g in active)
            lines += [f'set_local_variable = {{ name = sol_sub_group_budget value = local_var:sol_fixed_budget_{pop}_{group} }}',
                      f'set_local_variable = {{ name = sol_sub_group_weight value = {{ value = 0 {terms} }} }}']
            lines.append("\t\t\t\tif = { limit = { local_var:sol_sub_group_weight > 0 local_var:sol_sub_group_budget > 0 }")
            for good in active:
                lines += [f"\t\t\t\t\tif = {{ limit = {{ local_var:sol_sub_weight_{good} > 0 }}",
                          f"\t\t\t\t\t\tchange_local_variable = {{ name = sol_sub_current_{good} add = {{ value = local_var:sol_sub_weight_{good} multiply = local_var:sol_sub_group_budget divide = local_var:sol_sub_group_weight divide = {memberships[good]} multiply = local_var:sol_engel_average_{pop}_{GROUP_CLASS[group]} }} }}",
                          f"\t\t\t\t\t\tset_local_variable = {{ name = sol_sub_neutral_{good} value = 1 }}", "\t\t\t\t\t}"]
            lines.append("\t\t\t\t}")
            lines += [f'else_if = {{ limit = {{ local_var:sol_sub_group_budget > 0 }}',
                      f'save_scope_value_as = {{ name = sol_sub_unmet_amount value = {{ value = local_var:sol_sub_group_budget multiply = local_var:sol_engel_average_{pop}_{GROUP_CLASS[group]} multiply = local_var:sol_sub_population_{pop} divide = 100000 }} }}',
                      f'scope:sol_sub_country = {{ change_variable = {{ name = sol_sub_unmet_budget_{group} add = scope:sol_sub_unmet_amount }} change_variable = {{ name = sol_sub_unmet_budget_total add = scope:sol_sub_unmet_amount }} }}', '}']
        for good in used:
            display_observation = (f"change_variable = {{ name = sol_engel_{engel_pool(pop)}_good_{good} add = scope:sol_sub_target_amount }} " if ENGEL_DISPLAY_STATS else "")
            lines += [f"\t\t\t\tif = {{ limit = {{ local_var:sol_sub_diet_{good} > 0 }}",
                      f'\t\t\t\t\tset_local_variable = {{ name = sol_sub_amount value = {{ value = local_var:sol_sub_population_{pop} multiply = sol_unit_consumption_{pop}_{good} multiply = "market_price(goods:{good})" }} }}',
                      f"\t\t\t\t\tset_local_variable = {{ name = sol_sub_response value = {{ value = local_var:sol_sub_current_{good} }} }}",
                      "\t\t\t\t\tsave_scope_value_as = { name = sol_sub_base_amount value = local_var:sol_sub_amount }",
                      "\t\t\t\t\tsave_scope_value_as = { name = sol_sub_target_amount value = { value = local_var:sol_sub_amount multiply = local_var:sol_sub_response } }",
                      f"\t\t\t\t\tscope:sol_sub_country = {{ change_variable = {{ name = sol_sub_base_{good} add = scope:sol_sub_base_amount }} change_variable = {{ name = sol_sub_target_{good} add = scope:sol_sub_target_amount }} {display_observation}change_variable = {{ name = sol_sub_engel_only_{good} add = {{ value = scope:sol_sub_base_amount multiply = {mix_vars[good]} }} }} }}",
                      "\t\t\t\t}",
                      f"\t\t\t\tremove_local_variable = sol_sub_current_{good}",
                      f"\t\t\t\tremove_local_variable = sol_sub_neutral_{good}"]
        for good in used:
            lines += [f"remove_local_variable = sol_sub_weight_{good}",f"remove_local_variable = sol_sub_diet_{good}"]
        lines += [f'remove_local_variable = {name}' for name in mix_cleanup]
        lines += ["}","}","}"]
        lines=country_lines
    for good in active_core:
        lines.append(f"\t\t\tremove_local_variable = sol_sub_market_weight_{good}")
        lines.append(f"\t\t\tremove_local_variable = sol_price_ratio_{good}")
    for name in ('group_budget','group_weight','amount','response'):
        lines.append(f'remove_local_variable = sol_sub_{name}')
    for pop in POPS:
        lines.append(f'remove_local_variable = sol_sub_population_{pop}')
        for category in ENGEL_CLASSES:
            lines.append(f'remove_local_variable = sol_engel_average_{pop}_{category}')
    lines += ['remove_local_variable = sol_diet_profile_id','remove_local_variable = sol_diet_map_key']
    lines += [f'remove_local_variable = sol_diet_bucket_{field}' for field in ('population',*ENGEL_CLASSES)]
    lines += ["\t\t}", "\t\tremove_local_variable = sol_sub_population_amount", *fixed_cleanup, "\t}",
              "\tsol_diet_clear_market_buckets = yes"]
    for good in active_core:
        lines += [f"\tif = {{ limit = {{ var:sol_sub_base_{good} > 0 }}",
                  f"\t\tset_variable = {{ name = sol_sub_multiplier_{good} value = {{ value = var:sol_sub_target_{good} divide = var:sol_sub_base_{good} min = 0 }} }}",
                  f"\t\tif = {{ limit = {{ var:sol_sub_engel_only_{good} > 0 }} set_variable = {{ name = sol_sub_engel_multiplier_{good} value = {{ value = var:sol_sub_engel_only_{good} divide = var:sol_sub_base_{good} }} }} set_variable = {{ name = sol_sub_allocation_multiplier_{good} value = {{ value = var:sol_sub_target_{good} divide = var:sol_sub_engel_only_{good} }} }} }}",
                  "\t\tchange_variable = { name = sol_substitute_goods_count add = 1 }", "\t}",
                  f"\tset_variable = {{ name = sol_sub_size_{good} value = {{ value = var:sol_sub_multiplier_{good} subtract = 1 multiply = var:sol_sub_external_{good} }} }}",
                  f"\tset_variable = {{ name = sol_good_effective_{good} value = {{ value = var:sol_sub_external_{good} add = var:sol_sub_size_{good} min = 0 }} }}",
                  f"\tset_local_variable = {{ name = sol_sub_abs value = var:sol_sub_size_{good} }}",
                  "\tif = { limit = { local_var:sol_sub_abs < 0 } change_local_variable = { name = sol_sub_abs multiply = -1 } }",
                  "\tif = { limit = { local_var:sol_sub_abs > var:sol_substitute_max_size } set_variable = { name = sol_substitute_max_size value = local_var:sol_sub_abs } }",
                  # Keep zero available until all spending/summary reads above
                  # finish, then remove it so the auto potential is false.
                  f"\tif = {{ limit = {{ var:sol_sub_size_{good} = 0 }} remove_variable = sol_sub_size_{good} }}",
                  *([f"\tset_variable = {{ name = sol_engel_total_good_{good} value = var:sol_sub_target_{good} }}"] if ENGEL_DISPLAY_STATS else []), f"\tremove_variable = sol_sub_base_{good}", f"\tremove_variable = sol_sub_target_{good}", f"\tremove_variable = sol_sub_engel_only_{good}"]
    lines += ["\tremove_local_variable = sol_sub_abs",
              "\tset_variable = { name = sol_substitute_year value = current_year }",
              "\tset_variable = { name = sol_substitute_initialized value = 1 }",
              "\tset_variable = { name = sol_sub_components_initialized value = 1 }",
              "\tsol_refresh_substitution_hud_goods = yes",
              "\tsol_engel_publish_country_targets = yes",
              "\t# Disabled substitution retains only the solver's external-demand baseline.",
              "\tif = { limit = { sol_substitution_is_on = no }",
              "\t\tsol_clear_country_substitution = yes"]
    for good in active_core:
        lines.append(f"\t\tset_variable = {{ name = sol_good_effective_{good} value = 1 }}")
    lines.append("\t}")
    lines += ["\t# Invalidate country-specific unit totals before the following location solve.",
              "\tevery_market_present_in_country = { save_scope_as = sol_spending_clear_market remove_from_global_variable_map = { name = sol_country_market_spending_owner key = scope:sol_spending_clear_market } }",
              "}"]
    if profile is not None:
        # An old save may have valid base markers but no target-specific weights.
        anchor = "\tif = { limit = { NOT = { has_global_variable = sol_market_substitution_initialized } } sol_refresh_market_pop_demand_maps = yes }"
        lines[lines.index(anchor)] = f"\tif = {{ limit = {{ OR = {{ NOT = {{ has_global_variable = sol_market_substitution_initialized }} NOT = {{ has_global_variable = {profile.cache_schema} }} }} }} sol_refresh_market_pop_demand_maps = yes }}"
    return _indent_effects("\n".join(lines+allocation_effects)) + render_diet_global_buckets(diet) + render_diet_location_cache(diet) + render_engel_runtime([r for r in rows if r[0] in goods], groups, subscriptions, diet=diet, profile=profile, target=diet_target)
