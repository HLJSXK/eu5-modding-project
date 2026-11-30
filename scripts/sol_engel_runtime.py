"""Engel runtime emission: fixed reference tables and read-only final-demand UI.

Only market loops expand goods. Location loops touch seven populations/three
categories. The active beta runtime aggregates only population-type quantities.
"""
import json
import math
import hashlib
import sys
from decimal import Decimal
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

POPS = ('nobles','clergy','burghers','laborers','peasants','soldiers','tribesmen')
POOLS = ('nobles','clergy','burghers','commoners','tribesmen')
ACTIVE_POOLS = ('nobles', 'clergy', 'burghers', 'commoners')
CLASSES = ('need','daily','luxury')
# Location-only intermediates. The same inventory drives local and old-save cleanup.
FUNDS_SCRATCH = (
    'sol_location_savings_pressure_adjustment', 'sol_location_liquid_funds_multiplier',
    *(f'sol_location_{estate}_{field}' for estate in POOLS for field in ('income', 'net_income')),
    'sol_location_total_income',
)
DEMAND_SCRATCH = (
    *(f'sol_unit_spending_{pop}' for pop in POPS),
    *(f'sol_location_{pop}_base_spending' for pop in ('laborers', 'peasants', 'soldiers')),
)
ENGEL_FIELDS = ('basket', 'y', 'segment', 'fraction')
ENGEL_SCRATCH = (*(f'sol_engel_{estate}_{field}' for estate in ACTIVE_POOLS for field in ENGEL_FIELDS),
                 'sol_engel_tribesmen_segment')
R51_LOCATION_VARS = (*FUNDS_SCRATCH, *DEMAND_SCRATCH, 'sol_location_lower_base_spending', *ENGEL_SCRATCH,
                         *(f'sol_engel_tribesmen_{field}' for field in ('basket', 'y', 'fraction')))

CLASS_BASES = ('nobles', 'clergy', 'burghers', 'lower')
CLASSIFIER_SCRATCH = (
    *(f'sol_location_share_{basis}' for basis in CLASS_BASES),
    *(f'sol_location_demand_score_{basis}' for basis in CLASS_BASES),
    *(f'sol_location_demand_{field}' for field in (
        'structural_best_score', 'structural_second_score', 'class_score',
        'class_score_candidate', 'class_penalty_candidate')),
)
SOL_TOTALS = ('sol_location_sol_total', *(f'sol_location_{estate}_sol_total' for estate in POOLS))
RETIRED_LOCATION_VARS = (
    *R51_LOCATION_VARS, *(f'sol_location_estate_buildings_{e}' for e in POOLS),
    *(f'sol_pp_{e}_funds' for e in POOLS), *CLASSIFIER_SCRATCH, *SOL_TOTALS,
    'sol_location_demand_class', 'sol_location_demand_class_confidence',
    'sol_location_baseline_total_spending', 'sol_location_trade_weight',
)
# Version 2 of the existing goods-retirement stamp also certifies a full scratch
# sweep. This covers even a single non-representative field in a partial save.
SCRATCH_SENTINELS = (
    'sol_location_total_income', 'sol_unit_spending_nobles', 'sol_engel_nobles_y',
    'sol_engel_tribesmen_basket', 'sol_engel_tribesmen_segment',
    'sol_location_estate_buildings_nobles', 'sol_pp_nobles_funds',
    'sol_location_demand_structural_best_score', 'sol_location_sol_total',
    'sol_location_baseline_total_spending', 'sol_location_trade_weight',
)

# User restored full cached Engel/PP tooltips; identity-profile system remains off.
ENGEL_DISPLAY_STATS = True
CONFIG = json.loads((Path(__file__).resolve().parent.parent/'data/engel_curves.json').read_text(encoding='utf-8'))
GROUP_CLASS = {g: {'necessity':'need','daily':'daily','luxury':'luxury'}[c] for g,c in CONFIG['group_classes'].items()}
_powers=CONFIG['powers']
if (len(_powers)!=3 or not all(math.isfinite(p) and 0<p<=2 for p in _powers)
        or sorted(_powers)!=_powers or _powers[-1]-_powers[0]>1
        or CONFIG['segment_count']!=16 or not math.isfinite(CONFIG['max_x']) or CONFIG['max_x']<=0
        or CONFIG.get('tail_policy')!='linear_extrapolation_last_segment'
        or CONFIG.get('overlap_policy')!='equal_subscribed_membership'):
    raise ValueError('Invalid Engel powers, segments, tail or membership policy')

BREAKPOINTS = tuple(Decimal(str(x)) for x in CONFIG['breakpoints'])
if (len(BREAKPOINTS) != CONFIG['segment_count'] + 1
        or not all(x.is_finite() for x in BREAKPOINTS)
        or BREAKPOINTS[0] != 0 or BREAKPOINTS[-1] != Decimal(str(CONFIG['max_x']))
        or any(x0 >= x1 for x0, x1 in zip(BREAKPOINTS, BREAKPOINTS[1:]))):
    raise ValueError('Require 17 finite, strictly increasing Engel breakpoints from 0 to max_x')


def pool(pop):
    return 'commoners' if pop in ('laborers','peasants','soldiers') else pop

def fmt(x):
    return format(Decimal(str(x)).quantize(Decimal('.00001')), 'f')

def class_shares(groups, subscriptions, pop, good):
    members = [g for g in subscriptions[pop] if good in groups[g]]
    if not members:
        return (1.,0.,0.)
    return tuple(sum(GROUP_CLASS[g] == c for g in members)/len(members) for c in CLASSES)

def coefficients(rows, groups, subscriptions):
    """Dimensionless S_c(x)/C_c; fixed alpha=1/subscribed-membership count."""
    result = {}
    points = tuple(map(float, BREAKPOINTS))
    for estate in ACTIVE_POOLS:
        amounts = [0.,0.,0.]
        for pop in POPS:
            if pool(pop) != estate:
                continue
            for good, price, quantities in rows:
                for i, share in enumerate(class_shares(groups, subscriptions, pop, good)):
                    amounts[i] += round(float(quantities[pop]),5)*float(price)*share
        total=sum(amounts)
        nodes=[]
        for x in points:
            weights=[a*x**power for a,power in zip(amounts,CONFIG['powers'])]
            denom=sum(weights)
            nodes.append([total*x*w/denom/a if denom and a else 0. for w,a in zip(weights,amounts)])
        segments = []
        for k, (x0, x1) in enumerate(zip(points, points[1:])):
            step = x1 - x0
            slopes = [(end - start) / step for start, end in zip(nodes[k], nodes[k+1])]
            segments.append([(slope, start - slope*x0) for slope, start in zip(slopes, nodes[k])])
        result[estate] = segments
    return result

def setv(name, value):
    return f'set_variable = {{ name = {name} value = {value} }}'

def set_local(name, value):
    return f'set_local_variable = {{ name = {name} value = {value} }}'

def calc(value):
    return '{ '+value+' }'

def mapset(name, value, key='scope:sol_engel_market'):
    return [f'remove_from_global_variable_map = {{ name = {name} key = {key} }}',
            f'add_to_global_variable_map = {{ name = {name} key = {key} value = {value} }}']


def reference_terms(rows, estate):
    return ' '.join(f'add = {{ value = {fmt(sum(round(q[p],5)*price for _,price,q in rows))} multiply = num_pop_type:{p} }}' for p in POPS if pool(p)==estate)


PP_UI_FIELDS = ('y', 'balance', 'negative', 'positive', 'cursor_left', 'cursor_right')


def display_schema(goods, *, profile=None, target='stable'):
    """Target-specific snapshot contract for read-only presentation values."""
    return goods_order_schema(goods, profile=profile, target=target) + 300000001


def engel_display_schema(goods, *, profile=None, target='stable'):
    """Beta target amounts use fixed reference prices; reject old R6/profile values."""
    return display_schema(goods, profile=profile, target=target) + 100000001


def render_ui_ready(goods, *, profile=None, target='stable'):
    schema = display_schema(goods, profile=profile, target=target)
    out = []
    for family in ('pp', 'engel'):
        family_schema = schema if family == 'pp' else engel_display_schema(goods, profile=profile, target=target)
        extra = 'sol_substitution_is_on = yes' if family == 'engel' else 'has_variable = sol_pp_ready'
        out += [f'sol_{family}_ui_ready_display = {{ value = 0 if = {{ limit = {{ {extra} has_variable = sol_{family}_ui_schema }} if = {{ limit = {{ var:sol_{family}_ui_schema = {family_schema} }} value = 1 }} }} }}']
    return '\n'.join(out) + '\n'


def purchasing_power_effects(rows, schema):
    """Snapshot the fixed baskets and funds and publish the map balance."""
    out=['sol_pp_prepare_location = {',
         'remove_variable = sol_engel_ui_schema',
         'if = { limit = { is_land = yes exists = owner exists = market }',
         setv('sol_pp_ready','1'),setv('sol_pp_total_funds','0'),setv('sol_pp_total_basket','0')]
    for estate in POOLS:
        out += [setv(f'sol_pp_{estate}_basket',calc('value = 0 '+reference_terms(rows,estate))),
                f'change_variable = {{ name = sol_pp_total_basket add = var:sol_pp_{estate}_basket }}',
                f'change_variable = {{ name = sol_pp_total_funds add = var:sol_location_{estate}_liquid_funds }}']
    out += ['sol_pp_finalize_display = yes', '}', 'else = { sol_pp_clear = yes if = { limit = { OR = { has_variable = sol_engel_budget_v2_ready has_variable = sol_engel_nobles_y } } sol_engel_clear_location = yes } }', 'sol_retire_location_scratch = yes', '}',
            'sol_pp_reset_country = {', 'remove_variable = sol_pp_ui_schema', setv('sol_pp_ready','1')]
    for estate in (*POOLS, 'total'):
        for field in ('funds', 'basket'):
            out.append(setv(f'sol_pp_{estate}_{field}', '0'))
    out += ['}', 'sol_pp_accumulate_country = {', 'if = { limit = { has_variable = sol_pp_ready }',
            'save_scope_as = sol_pp_location', 'owner = {']
    for estate in (*POOLS, 'total'):
        for field in ('funds', 'basket'):
            name = f'sol_pp_{estate}_{field}'
            source = f'sol_location_{estate}_liquid_funds' if field == 'funds' and estate != 'total' else name
            out.append(f'change_variable = {{ name = {name} add = scope:sol_pp_location.var:{source} }}')
    out += ['}', '}', '}', 'sol_pp_finalize_display = {',
            'if = { limit = { has_variable = sol_pp_ready }',
            'if = { limit = { has_variable = sol_pp_total_y }']
    # Retire eager fields once on the first refresh of a pre-A2 save.
    for estate in (*POOLS, 'total'):
        for field in PP_UI_FIELDS:
            if (estate, field) != ('total', 'balance'):
                out.append(f'remove_variable = sol_pp_{estate}_{field}')
    out += ['}', setv('sol_pp_total_balance', calc(
        'value = 0 if = { limit = { var:sol_pp_total_basket > 0 } '
        'value = var:sol_pp_total_funds divide = var:sol_pp_total_basket subtract = 1 }')),
        setv('sol_pp_ui_schema', str(schema)), '}', '}', 'sol_pp_clear = {',
        'remove_variable = sol_pp_ready', 'remove_variable = sol_pp_ui_schema']
    for estate in (*POOLS,'total'):
        for field in ('funds','basket',*PP_UI_FIELDS): out += [f'remove_variable = sol_pp_{estate}_{field}']
    out += ['}']
    return out


def goods_order_schema(goods, *, profile=None, target='stable'):
    """Single identity for the target goods set and its static tier metadata."""
    from sol_engel_ui import good_tier_ids
    tiers=good_tier_ids(goods,profile=profile)
    identity=profile.name if profile is not None else target
    if profile is not None:
        basket_version = [profile.cache_schema]
    else:
        basket_version = [2] if target in ('stable', 'sol_standalone') else []
    blob=json.dumps([identity,sorted(tiers.items()),*basket_version],ensure_ascii=True,separators=(',',':'))
    return int(hashlib.sha256(blob.encode()).hexdigest()[:7],16)+1


def render_target_goods_ready(goods, *, profile=None, target='stable'):
    schema=goods_order_schema(goods,profile=profile,target=target)
    return ('sol_engel_target_goods_ready_display = { value = 0 '
            'if = { limit = { sol_substitution_is_on = yes has_variable = sol_engel_target_goods_v2_ready has_variable = sol_engel_goods_order_v3_ready has_variable = sol_engel_goods_ui_schema } '
            f'if = {{ limit = {{ var:sol_engel_goods_order_v3_ready = {schema} var:sol_engel_goods_ui_schema = {engel_display_schema(goods, profile=profile, target=target)} }} value = 1 }}'
            ' } }\n')


def budget_target_effects(rows, *, profile=None, target='stable'):
    """Read existing curves/funds and retain allocation targets; never recompute goods at locations."""
    goods=[g for g,_,_ in rows]
    schema=goods_order_schema(goods,profile=profile,target=target)
    ui_schema=engel_display_schema(goods,profile=profile,target=target)
    from sol_engel_ui import good_tier_ids
    tiers=good_tier_ids(goods,profile=profile)
    fields=('basket','y','segment','fraction','funds','sum',*CLASSES)
    active_pools=[e for e in POOLS if any(round(q[p],5)>0 for _,_,q in rows for p in POPS if pool(p)==e)]
    out=['sol_engel_clear_budget = {','remove_variable = sol_engel_budget_v2_ready',
         'remove_variable = sol_engel_ready','remove_variable = sol_engel_active',
         'remove_variable = sol_engel_funds_prepared','remove_variable = sol_engel_ui_schema']
    for estate in (*POOLS,'total'):
        out += [f'remove_variable = sol_engel_{estate}_{field}' for field in (*fields, *(c+'_share' for c in CLASSES))]
    out += ['}', 'sol_engel_retire_location_goods = {',
            'if = { limit = { NOT = { has_variable = sol_engel_local_goods_retired_v2 } }',
            'if = { limit = { OR = { has_variable = sol_engel_total_max_good has_variable = sol_engel_nobles_max_good has_variable = sol_engel_commoners_max_good has_variable = sol_engel_total_good_wheat has_variable = sol_engel_nobles_good_wheat } }',
            'remove_variable = sol_engel_target_goods_v2_ready']
    for estate in (*POOLS,'total'):
        out += [f'remove_variable = sol_engel_{estate}_max_good',f'remove_variable = sol_engel_{estate}_allocated_sum']
        out += [f'remove_variable = sol_engel_{estate}_good_{g}' for g in goods]
    out += ['}',setv('sol_engel_local_goods_retired_v2','1'),'}','}',
            'sol_engel_clear_location = {','sol_retire_location_scratch = yes','sol_engel_clear_budget = yes','sol_engel_retire_location_goods = yes']
    for pop in POPS:
        if pool(pop) in ACTIVE_POOLS:
            out.append(f'remove_variable = sol_engel_snapshot_{pop}')
    for pop in (*POPS, 'commoners'):
        out += [f'remove_variable = sol_engel_factor_{pop}_{c}' for c in CLASSES]
    out += ['}', 'sol_engel_clear_country = {',
            'set_local_variable = { name = sol_engel_clear_needed value = 0 }',
            'if = { limit = { OR = { has_variable = sol_engel_locations_prepared has_variable = sol_engel_ready has_variable = sol_engel_active has_variable = sol_engel_budget_v2_ready has_variable = sol_engel_target_goods_v2_ready has_variable = sol_engel_goods_order_v3_ready has_variable = sol_engel_goods_ui_schema has_variable = sol_engel_ui_schema } } set_local_variable = { name = sol_engel_clear_needed value = 1 } }']
    for estate in (*POOLS,'total'):
        for family in ('amounts','shares','bars'):
            name=f'sol_engel_{estate}_goods_{family}'
            out += [f'if = {{ limit = {{ has_variable_map = {name} }}',
                    f'if = {{ limit = {{ variable_map_size = {{ name = {name} value > 0 }} }} set_local_variable = {{ name = sol_engel_clear_needed value = 1 }} }}','}']
    out += ['if = { limit = { local_var:sol_engel_clear_needed = 1 }',
            'remove_variable = sol_engel_locations_prepared','sol_engel_clear_budget = yes','sol_engel_clear_country_targets = yes',
            'every_owned_location = { sol_engel_clear_location = yes }','sol_engel_clear_maps = yes','}','remove_local_variable = sol_engel_clear_needed','}',
            'sol_engel_clear_country_targets = {','remove_variable = sol_engel_target_goods_v2_ready','remove_variable = sol_engel_goods_order_v3_ready','remove_variable = sol_engel_goods_ui_schema','clear_variable_list = sol_engel_empty_goods_order']
    for estate in (*POOLS,'total'):
        out += [f'remove_variable = sol_engel_{estate}_max_good',f'remove_variable = sol_engel_{estate}_allocated_sum']
        out += [f'remove_variable = sol_engel_{estate}_good_{g}' for g in goods]
    for estate in (*POOLS,'total'):
        out += [f'clear_variable_list = sol_engel_{estate}_goods_order',f'clear_variable_map = sol_engel_{estate}_goods_amounts',f'clear_variable_map = sol_engel_{estate}_goods_shares',f'clear_variable_map = sol_engel_{estate}_goods_bars']
    out += ['}',
            'sol_engel_clear_maps = {','every_market_present_in_country = { save_scope_as = sol_engel_market']
    # Retire legacy scratch maps on cleanup/migration only, never rebuild them.
    for pop in POPS:
        for name in (f'sol_engel_ref_{pop}',*[f'sol_engel_final_{pop}_{c}' for c in CLASSES],*[f'sol_engel_population_{pop}_{c}' for c in CLASSES]):
            out += [f'remove_from_global_variable_map = {{ name = {name} key = scope:sol_engel_market }}']
    retired = ['sol_sub_market_population_tribesmen']
    retired += [f'sol_engel_adjusted_{pop}_{c}' for pop in ('tribesmen', 'laborers', 'peasants', 'soldiers') for c in CLASSES]
    for name in retired:
        out.append(f'remove_from_global_variable_map = {{ name = {name} key = scope:sol_engel_market }}')
    out += ['}', '}']
    if not ENGEL_DISPLAY_STATS:
        # Keep cleanup and economic preparation; stale display caches stay unavailable.
        invalidate = ['remove_variable = ' + name for name in (
            'sol_engel_ready', 'sol_engel_budget_v2_ready',
            'sol_engel_target_goods_v2_ready', 'sol_engel_goods_order_v3_ready',
            'sol_engel_goods_ui_schema', 'sol_engel_ui_schema')]
        for name in ('sol_engel_reset_country_targets', 'sol_engel_publish_country_targets',
                     'sol_engel_prepare_budget_location', 'sol_engel_finalize_display'):
            out += [name + ' = {', *invalidate, '}']
        out += country_budget_effects(invalidate, invalidate, invalidate)
        return out
    supported = {estate: [g for g, _, q in rows if any(pool(p) == estate and round(q[p], 5) > 0 for p in POPS)]
                 for estate in active_pools}
    supported['total'] = goods
    out += ['sol_engel_reset_country_targets = {',
            # Old releases initialized every pool/good. Retire those fields once.
            f'if = {{ limit = {{ NOT = {{ AND = {{ has_variable = sol_engel_goods_ui_schema var:sol_engel_goods_ui_schema = {ui_schema} }} }} }} sol_engel_clear_country_targets = yes }}',
            'remove_variable = sol_engel_target_goods_v2_ready','remove_variable = sol_engel_goods_order_v3_ready','remove_variable = sol_engel_goods_ui_schema']
    for estate, members in supported.items():
        out += [setv(f'sol_engel_{estate}_allocated_sum','0'),setv(f'sol_engel_{estate}_max_good','0')]
        if estate != 'total':  # Country targets overwrite every total before publication.
            out += [setv(f'sol_engel_{estate}_good_{g}','0') for g in members]
    out += ['}', 'sol_engel_publish_country_targets = {','if = { limit = { sol_substitution_is_on = yes num_locations > 0 }','sol_engel_initialize_goods_metadata = yes','save_scope_as = sol_engel_sort_owner','clear_variable_list = sol_engel_empty_goods_order']
    for estate, members in supported.items():
        out += [f'clear_variable_list = sol_engel_{estate}_goods_order',f'clear_variable_map = sol_engel_{estate}_goods_amounts',f'clear_variable_map = sol_engel_{estate}_goods_shares',f'clear_variable_map = sol_engel_{estate}_goods_bars',
                'set_local_variable = { name = sol_engel_goods_count value = 0 }']
        for g in members:
            prefix = f'sol_engel_{estate}'
            out += [f'set_local_variable = {{ name = sol_engel_ui_amount value = var:{prefix}_good_{g} }}',
                    'if = { limit = { local_var:sol_engel_ui_amount > 0 }',
                    f'change_variable = {{ name = {prefix}_allocated_sum add = local_var:sol_engel_ui_amount }}',
                    f'if = {{ limit = {{ local_var:sol_engel_ui_amount > var:{prefix}_max_good }} '+setv(prefix+'_max_good','local_var:sol_engel_ui_amount')+' }',
                    f'add_to_variable_map = {{ name = {prefix}_goods_amounts key = goods:{g} value = local_var:sol_engel_ui_amount }}',
                    'change_local_variable = { name = sol_engel_goods_count add = 1 }','}']
        out.append('remove_local_variable = sol_engel_ui_amount')
        out += ['if = { limit = { local_var:sol_engel_goods_count > 0 }',
                f'ordered_key_in_variable_map = {{ variable = sol_engel_{estate}_goods_amounts order_by = sol_engel_{estate}_goods_order_value max = local_var:sol_engel_goods_count check_range_bounds = no',
                f'scope:sol_engel_sort_owner = {{ add_to_variable_list = {{ name = sol_engel_{estate}_goods_order target = prev }}',
                f'set_local_variable = {{ name = sol_engel_ui_amount value = "variable_map(sol_engel_{estate}_goods_amounts|prev)" }}',
                f'set_local_variable = {{ name = sol_engel_ui_ratio value = {{ value = local_var:sol_engel_ui_amount divide = var:sol_engel_{estate}_allocated_sum }} }}',
                f'add_to_variable_map = {{ name = sol_engel_{estate}_goods_shares key = prev value = local_var:sol_engel_ui_ratio }}',
                f'set_local_variable = {{ name = sol_engel_ui_ratio value = {{ value = local_var:sol_engel_ui_amount divide = var:sol_engel_{estate}_max_good }} }}',
                f'add_to_variable_map = {{ name = sol_engel_{estate}_goods_bars key = prev value = local_var:sol_engel_ui_ratio }}',
                'remove_local_variable = sol_engel_ui_ratio','remove_local_variable = sol_engel_ui_amount','}',
                '}','}','remove_local_variable = sol_engel_goods_count']
    out += [setv('sol_engel_target_goods_v2_ready','1'),setv('sol_engel_goods_order_v3_ready',str(schema)),setv('sol_engel_goods_ui_schema',str(ui_schema)),'}','}',
            'sol_engel_initialize_goods_metadata = {','set_local_variable = { name = sol_engel_metadata_missing value = 1 }',
            'if = { limit = { has_global_variable = sol_engel_goods_tier_schema }',
            f'if = {{ limit = {{ global_var:sol_engel_goods_tier_schema = {schema} }} set_local_variable = {{ name = sol_engel_metadata_missing value = 0 }} }}','}',
            'if = { limit = { local_var:sol_engel_metadata_missing = 1 }','clear_global_variable_map = sol_engel_goods_tier']
    for g in goods:
        out += [f'remove_from_global_variable_map = {{ name = sol_engel_goods_tier key = goods:{g} }}',f'add_to_global_variable_map = {{ name = sol_engel_goods_tier key = goods:{g} value = {tiers[g]} }}']
    out += [f'set_global_variable = {{ name = sol_engel_goods_tier_schema value = {schema} }}','}','remove_local_variable = sol_engel_metadata_missing','}', 'sol_engel_prepare_budget_location = {',
            'sol_engel_retire_location_goods = yes',
            'if = { limit = { exists = market exists = owner has_variable = sol_pp_ready }',
            'if = { limit = { has_variable = sol_engel_total_sum }']
    for estate in (*POOLS, 'total'):
        if estate == 'total':
            out.append('remove_variable = sol_engel_total_basket')
        for field in ('sum', 'funds', *CLASSES, *(c+'_share' for c in CLASSES)):
            out.append(f'remove_variable = sol_engel_{estate}_{field}')
    out += ['}']
    for pop in POPS:
        if pool(pop) in active_pools:
            out.append(setv(f'sol_engel_snapshot_{pop}', f'num_pop_type:{pop}'))
    out += ['sol_engel_finalize_display = yes', '}', 'else = { sol_engel_clear_location = yes }', '}']
    reset = ['remove_variable = sol_engel_budget_v2_ready',
             'if = { limit = { has_variable = sol_engel_total_need_share }']
    for estate in (*POOLS, 'total'):
        for field in ('basket', 'funds', *(c+'_share' for c in CLASSES)):
            reset.append(f'remove_variable = sol_engel_{estate}_{field}')
    reset.append('}')
    accumulate = []
    finish = []
    for estate in (*POOLS, 'total'):
        for field in ('sum', *CLASSES):
            name = f'sol_engel_{estate}_{field}'
            reset.append(setv(name, '0'))
            if estate in active_pools:
                finish.append(f'change_variable = {{ name = sol_engel_total_{field} add = var:{name} }}')
    # On a human solve, normalize each pool once and aggregate directly into the owner.
    # Tooltip getters use the very same weights, clamp order and residual.
    for estate in active_pools:
        funds = f'var:sol_location_{estate}_liquid_funds'
        weight = 'local_var:sol_engel_budget_weight'
        accumulate += [f'if = {{ limit = {{ var:sol_pp_{estate}_basket > 0 {funds} > 0 }}']
        for mode in ('weight', 'fallback'):
            if mode == 'fallback':
                accumulate.append(f'if = {{ limit = {{ {weight} <= 0 }}')
            for c in CLASSES:
                accumulate.append(f'set_local_variable = {{ name = sol_engel_budget_{c} value = sol_engel_{mode}_{estate}_{c} }}')
            accumulate.append('set_local_variable = { name = sol_engel_budget_weight value = { value = local_var:sol_engel_budget_need add = local_var:sol_engel_budget_daily add = local_var:sol_engel_budget_luxury } }')
            if mode == 'fallback':
                accumulate.append('}')
        accumulate.append(f'if = {{ limit = {{ {weight} > 0 }}')
        remaining = funds
        for c in ('need', 'daily'):
            amount = f'local_var:sol_engel_budget_{c}'
            formula = budget_fraction(funds, amount, weight, remaining)
            accumulate.append(f'set_local_variable = {{ name = sol_engel_budget_{c} value = {{ {formula} }} }}')
            accumulate.append(f'set_local_variable = {{ name = sol_engel_budget_remaining value = {{ value = {remaining} subtract = {amount} min = 0 }} }}')
            remaining = 'local_var:sol_engel_budget_remaining'
        accumulate += ['owner = {',
                       f'change_variable = {{ name = sol_engel_{estate}_sum add = scope:sol_engel_budget_location.var:sol_location_{estate}_liquid_funds }}']
        for c in CLASSES:
            amount = remaining if c == 'luxury' else f'local_var:sol_engel_budget_{c}'
            accumulate.append(f'change_variable = {{ name = sol_engel_{estate}_{c} add = {amount} }}')
        accumulate += ['}', '}', '}']
    accumulate.insert(0, 'save_scope_as = sol_engel_budget_location')
    accumulate.extend(f'remove_local_variable = sol_engel_budget_{field}' for field in (*CLASSES, 'weight', 'remaining'))
    finish.append('sol_engel_finalize_display = yes')
    out += country_budget_effects(reset, accumulate, finish)
    out += ['sol_engel_finalize_display = {', setv('sol_engel_budget_v2_ready','1'),
            setv('sol_engel_ready','1'), setv('sol_engel_ui_schema',str(ui_schema)), '}']
    return out


def country_budget_effects(reset, accumulate, finish):
    prepared = 'sol_engel_country_budget_prepared'
    enabled = 'sol_substitution_is_on = yes num_locations > 0'
    return [
        'sol_engel_begin_country_budget = {',
        f'if = {{ limit = {{ is_human = yes {enabled} }}', *reset, setv(prepared, '1'), '}',
        f'else = {{ remove_variable = {prepared} }}', '}',
        'sol_engel_accumulate_budget_location = {',
        f'if = {{ limit = {{ sol_engel_ready_display > 0 owner = {{ is_human = yes has_variable = {prepared} }} }}',
        *accumulate, '}', '}',
        'sol_engel_finalize_country = {',
        f'if = {{ limit = {{ is_human = yes {enabled} }}',
        f'if = {{ limit = {{ NOT = {{ has_variable = {prepared} }} }}',
        'sol_engel_begin_country_budget = yes',
        'every_owned_location = { limit = { is_land = yes }',
        'if = { limit = { exists = market } sol_engel_accumulate_budget_location = yes }',
        'else = { sol_engel_clear_location = yes }', '}', '}',
        f'remove_variable = {prepared}', *finish, '}',
        f'else_if = {{ limit = {{ OR = {{ sol_substitution_is_on = no num_locations <= 0 }} }} remove_variable = {prepared} sol_engel_clear_country = yes }}',
        'else_if = { limit = { OR = { has_variable = sol_engel_budget_v2_ready has_variable = sol_engel_ui_schema '
        f'has_variable = {prepared} }} }} remove_variable = {prepared} sol_engel_clear_budget = yes }}', '}',
    ]


def segment_lookup(estate, segments, lo, hi):
    prefix = f'sol_engel_{estate}'
    if hi - lo > 1:
        mid = (lo + hi) // 2
        return [f'if = {{ limit = {{ local_var:{prefix}_y < {fmt(BREAKPOINTS[mid])} }}',
                *segment_lookup(estate, segments, lo, mid), '}', 'else = {',
                *segment_lookup(estate, segments, mid, hi), '}']
    x0, x1 = BREAKPOINTS[lo:lo+2]
    out = [set_local(prefix+'_segment', str(lo+1)),
           set_local(prefix+'_fraction', calc(f'value = local_var:{prefix}_y subtract = {fmt(x0)} divide = {fmt(x1-x0)}'))]
    # Quantize shared endpoints. The last leaf also handles extrapolation.
    for category, (a, b) in zip(CLASSES, segments[lo]):
        start, end = (Decimal(fmt(a*float(x)+b)) for x in (x0, x1))
        if end <= start:
            raise ValueError(f'Non-increasing Engel segment {estate}/{category}/{lo}')
        out.append(setv(f'sol_engel_factor_{estate}_{category}', calc(
            f'value = local_var:{prefix}_fraction multiply = {fmt(end-start)} add = {fmt(start)} min = 0')))
    return out


def render_runtime(rows, groups, subscriptions, *, diet=None, profile=None, target='stable'):
    tables=coefficients(rows,groups,subscriptions)
    out=purchasing_power_effects(rows,display_schema([g for g,_,q in rows],profile=profile,target=target))+['# Generated Engel lookup: fixed reference basket, target-local coefficients.',
         'sol_engel_refresh_reference = { set_variable = { name = sol_engel_active value = 1 } }',
         'sol_retire_location_scratch = {',
         'if = { limit = { OR = {', 'NOT = { has_variable = sol_engel_local_goods_retired_v2 }',
         'AND = { has_variable = sol_engel_local_goods_retired_v2 var:sol_engel_local_goods_retired_v2 != 2 }',
         *(f'has_variable = {name}' for name in SCRATCH_SENTINELS if name != 'sol_location_trade_weight'),
         'AND = { has_variable = sol_location_trade_weight NOT = { has_local_variable = sol_trade_weights_pending } }', '} }',
         'sol_engel_retire_location_goods = yes', setv('sol_engel_local_goods_retired_v2', '2'),
         *(f'remove_variable = {name}' for name in RETIRED_LOCATION_VARS if name != 'sol_location_trade_weight'),
         'if = { limit = { NOT = { has_local_variable = sol_trade_weights_pending } } remove_variable = sol_location_trade_weight }', '}', '}',
         'sol_engel_prepare_location = {', '# @validate_local_variable_cleanup',
         'sol_prepare_location_funds = yes',setv('sol_engel_funds_prepared','1')]
    out.append(set_local('sol_engel_tribesmen_segment', '0'))
    for estate, segments in tables.items():
        prefix = f'sol_engel_{estate}'
        out += [set_local(prefix+'_basket', f'var:sol_pp_{estate}_basket'),
                f'if = {{ limit = {{ local_var:{prefix}_basket > 0 }}',
                set_local(prefix+'_y', calc(f'value = var:sol_location_{estate}_liquid_funds divide = local_var:{prefix}_basket min = 0'))]
        out.extend(segment_lookup(estate, segments, 0, len(segments)))
        out += ['}', 'else = {']
        out.extend(set_local(prefix+'_'+field, '0') for field in ('y', 'segment', 'fraction'))
        out.extend(setv(f'sol_engel_factor_{estate}_{c}', '1') for c in CLASSES)
        out.append('}')
    if ENGEL_DISPLAY_STATS:
        out.append('sol_engel_prepare_budget_location = yes')
    out.extend(f'remove_local_variable = {name}' for name in ENGEL_SCRATCH)
    out += ['}'] + budget_target_effects(rows, profile=profile,target=target)
    # Compatibility generators prefix only top-level definitions with REPLACE:.
    # Keep calls nested so they cannot be mistaken for replacement declarations.
    indented=[]
    depth=0
    for line in out:
        indent=depth-(1 if line.startswith('}') else 0)
        indented.append('\t'*max(0,indent)+line)
        depth+=line.count('{')-line.count('}')
        if depth<0: raise ValueError('Unbalanced Engel effect output')
    if depth: raise ValueError('Unbalanced Engel effect output')
    return '\n'.join(indented)+'\n'

def render_good_display_values(good):
    """Legacy per-good getters read the same cached ratios as typed GUI rows."""
    out=[]
    for estate in (*POOLS,'total'):
        name=f'sol_engel_{estate}_good_{good}'
        out += [f'{name}_display = {{ value = 0 if = {{ limit = {{ sol_engel_target_goods_ready_display > 0 has_variable = {name} }} value = var:{name} }} }}']
        for suffix, family in (('share','shares'),('bar','bars')):
            mapname=f'sol_engel_{estate}_goods_{family}'
            out += [f'{name}_{suffix}_display = {{ value = 0 if = {{ limit = {{ sol_engel_target_goods_ready_display > 0 has_variable_map = {mapname} }} if = {{ limit = {{ is_key_in_variable_map = {{ name = {mapname} target = goods:{good} }} }} value = "variable_map({mapname}|goods:{good})" }} }} }}']
    return '\n'.join(out)+'\n'


def render_budget_weights(rows, groups, subscriptions, *, replace=False):
    """Target-specific coefficients, with the legacy per-pop multiplication order."""
    tables = coefficients(rows, groups, subscriptions)
    out = []
    for estate in ACTIVE_POOLS:
        for i, category in enumerate(CLASSES):
            slope, intercept = tables[estate][0][i]
            normal, fallback = [], []
            for pop in POPS:
                if pool(pop) != estate:
                    continue
                cost = sum(round(q[pop], 5) * price * class_shares(groups, subscriptions, pop, g)[i]
                           for g, price, q in rows)
                if cost > 0:
                    count = f'value = var:sol_engel_snapshot_{pop} multiply = '
                    normal.append(count + fmt(cost) + f' multiply = var:sol_engel_factor_{estate}_{category}')
                    fallback.append(count + fmt(100000 * cost * (slope * float(BREAKPOINTS[1]) + intercept)))
            for mode, terms in (('weight', normal), ('fallback', fallback)):
                name = f'sol_engel_{mode}_{estate}_{category}'
                body = ' '.join([terms[0], *(f'add = {{ {term} }}' for term in terms[1:])]) if terms else 'value = 0'
                out.append(f'{"REPLACE:" if replace else ""}{name} = {{ {body} }}')
    return '\n'.join(out) + '\n'


def budget_fraction(funds, amount, weight, ceiling):
    return f'value = {funds} multiply = {amount} divide = {weight} min = 0 max = {ceiling}'


def local_budget_values(estate):
    """Pure calculations on the six population snapshots, PP inputs and factors."""
    prefix = f'sol_engel_local_{estate}'
    funds = f'var:sol_location_{estate}_liquid_funds'
    eligible = f'var:sol_pp_{estate}_basket > 0 {funds} > 0'
    out = []
    for mode in ('weight', 'fallback'):
        weights = f'sol_engel_{mode}_{estate}'
        out.append(f'{weights}_sum = {{ value = {weights}_need add = {weights}_daily add = {weights}_luxury }}')
    # Retain the old endpoint fallback for tiny funds whose normal weights truncate to zero.
    for field in ('sum', 'need', 'daily'):
        parts = [f'{prefix}_{field} = {{ value = 0 if = {{ limit = {{ {eligible} }}']
        for mode, branch in (('weight', 'if'), ('fallback', 'else_if')):
            weights = f'sol_engel_{mode}_{estate}'
            parts.append(f'{branch} = {{ limit = {{ {weights}_sum > 0 }}')
            if field != 'sum':
                bound = funds if field == 'need' else calc(f'value = {funds} subtract = {prefix}_need min = 0')
                parts.append(budget_fraction(funds, f'{weights}_{field}', f'{weights}_sum', bound))
            else:
                parts.append(f'value = {funds}')
            parts.append('}')
        out.append(' '.join([*parts, '} }']))
    out.append(f'{prefix}_luxury = {{ value = {prefix}_sum subtract = {prefix}_need min = 0 subtract = {prefix}_daily min = 0 }}')
    return out


def pp_display_values(estate):
    prefix = f'sol_pp_{estate}'
    basket = f'var:{prefix}_basket'
    funds = f'{prefix}_snapshot_funds' if estate != 'total' else f'var:{prefix}_funds'
    ratio = f'value = {funds} divide = {basket}'
    balance = f'{prefix}_balance_display'
    formulas = {
        'y': ratio,
        'negative': ratio + ' min = 0 max = 1 multiply = -1 add = 1',
        'positive': f'value = {balance} min = 0 max = 2 divide = 2',
        'cursor_left': (ratio + ' min = 0 max = 1 divide = 2 '
                        f'if = {{ limit = {{ {balance} > 0 }} value = {prefix}_positive_display divide = 2 add = 0.5 }} '
                        'min = 0 max = 1 multiply = 10000 floor = yes'),
        'cursor_right': f'value = 10000 subtract = {prefix}_cursor_left_display',
    }
    if estate != 'total':
        formulas['balance'] = ratio + ' subtract = 1'
    out = []
    cached = ('funds', 'basket', 'balance') if estate == 'total' else ('funds', 'basket')
    if estate != 'total':
        # Old snapshots and country aggregates can carry the PP field. On a
        # refreshed location only the synchronous liquid-funds source exists.
        out.append(f'{funds} = {{ value = 0 if = {{ limit = {{ has_variable = {prefix}_funds }} value = var:{prefix}_funds }} '
                   f'else_if = {{ limit = {{ has_variable = sol_location_{estate}_liquid_funds }} value = var:sol_location_{estate}_liquid_funds }} }}')
    for field in cached:
        if field == 'funds' and estate != 'total':
            out.append(f'{prefix}_funds_display = {{ value = 0 if = {{ limit = {{ sol_pp_ui_ready_display > 0 }} value = {funds} }} }}')
            continue
        name = f'{prefix}_{field}'
        out.append(f'{name}_display = {{ value = 0 if = {{ limit = {{ sol_pp_ui_ready_display > 0 has_variable = {name} }} value = var:{name} }} }}')
    for field, formula in formulas.items():
        default = 5000 if field.startswith('cursor_') else 0
        out.append(f'{prefix}_{field}_display = {{ value = 0 if = {{ limit = {{ sol_pp_ui_ready_display > 0 }} '
                   f'value = {default} if = {{ limit = {{ {basket} > 0 }} {formula} }} }} }}')
    return out


def render_display_values(extra_goods=(), *, profile=None, target="stable"):
    from sol_goods_order import PRIMARY_GROUP
    base_goods = tuple(PRIMARY_GROUP) if profile is None else tuple(profile.goods)
    goods = tuple(dict.fromkeys((*base_goods, *extra_goods)))
    out = ['# Read-only tooltip formulas use the last synchronized economic snapshot.',
           render_ui_ready(goods, profile=profile, target=target),
           'sol_pp_ready_display = { value = sol_pp_ui_ready_display }']
    for estate in ACTIVE_POOLS:
        out.extend(local_budget_values(estate))
    for field in ('sum', *CLASSES):
        terms = ' '.join(f'add = sol_engel_local_{estate}_{field}' for estate in ACTIVE_POOLS)
        out.append(f'sol_engel_local_total_{field} = {{ value = 0 {terms} }}')
    for estate in (*POOLS, 'total'):
        out.extend(pp_display_values(estate))
        prefix = f'sol_engel_{estate}'
        fields = ('funds', 'basket', 'segment') if estate == 'total' else ('funds', 'basket')
        for field in fields:
            name = f'{prefix}_{field}'
            if field == 'funds' and estate != 'total':
                out.append(f'{name}_display = {{ value = 0 if = {{ limit = {{ sol_engel_ready_display > 0 }} value = sol_pp_{estate}_snapshot_funds }} }}')
                continue
            source = name if field == 'segment' else f'sol_pp_{estate}_{field}'
            out.append(f'{name}_display = {{ value = 0 if = {{ limit = {{ sol_engel_ready_display > 0 has_variable = {source} }} value = var:{source} }} }}')
        for field in ('sum', *CLASSES):
            name = f'{prefix}_{field}'
            # New location snapshots carry counts. Country scopes hold the amount-weighted sums.
            local = f'sol_engel_local_{estate}_{field}' if estate != 'tribesmen' else '0'
            out.append(f'{name}_display = {{ value = 0 if = {{ limit = {{ sol_engel_ready_display > 0 }} '
                       f'if = {{ limit = {{ has_variable = sol_engel_snapshot_nobles }} value = {local} }} '
                       f'else_if = {{ limit = {{ has_variable = {name} }} value = var:{name} }} }} }}')
        for c in CLASSES:
            out.append(f'{prefix}_{c}_share_display = {{ value = 0 if = {{ limit = {{ {prefix}_sum_display > 0 }} '
                       f'value = {prefix}_{c}_display divide = {prefix}_sum_display }} }}')
        for field in ('allocated_sum','max_good'):
            name=f'sol_engel_{estate}_{field}'
            out += [f'{name}_display = {{ value = 0 if = {{ limit = {{ sol_engel_target_goods_ready_display > 0 has_variable = {name} }} value = var:{name} }} }}']
        out += [f'sol_engel_{estate}_y_display = {{ value = 0 if = {{ limit = {{ sol_engel_ready_display > 0 }} value = sol_pp_{estate}_y_display }} }}']
    for good in goods:
        out.append(render_good_display_values(good).rstrip('\n'))
    out += [render_target_goods_ready(goods,profile=profile,target=target)]
    for estate in (*POOLS,'total'):
        out += [f'sol_engel_{estate}_goods_order_value = {{ scope:sol_engel_sort_owner = {{ value = "variable_map(sol_engel_{estate}_goods_amounts|prev)" }} }}']
    out += ['sol_engel_ready_display = { value = 0 if = { limit = { sol_engel_ui_ready_display > 0 has_variable = sol_engel_budget_v2_ready } value = 1 } }']
    return '\n'.join(out)+'\n'
