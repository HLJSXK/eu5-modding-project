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

def calc(value):
    return '{ '+value+' }'

def mapset(name, value, key='scope:sol_engel_market'):
    return [f'remove_from_global_variable_map = {{ name = {name} key = {key} }}',
            f'add_to_global_variable_map = {{ name = {name} key = {key} value = {value} }}']


def reference_terms(rows, estate):
    return ' '.join(f'add = {{ value = {fmt(sum(round(q[p],5)*price for _,price,q in rows))} multiply = num_pop_type:{p} }}' for p in POPS if pool(p)==estate)


PP_UI_FIELDS = ('y', 'balance', 'negative', 'positive', 'cursor_left', 'cursor_right')


def display_schema(goods, *, profile=None, target='stable'):
    """Versioned, target-resolved identity for precomputed presentation values."""
    return goods_order_schema(goods, profile=profile, target=target) + 300000000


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
    """Prepare final display values only at the existing location/country refresh."""
    out=['sol_pp_prepare_location = {',
         'if = { limit = { is_land = yes exists = owner exists = market }',
         setv('sol_pp_ready','1'),setv('sol_pp_total_funds','0'),setv('sol_pp_total_basket','0')]
    for estate in POOLS:
        out += [setv(f'sol_pp_{estate}_funds',f'var:sol_location_{estate}_liquid_funds'),
                setv(f'sol_pp_{estate}_basket',calc('value = 0 '+reference_terms(rows,estate)))]
        for field in ('funds','basket'):
            out += [f'change_variable = {{ name = sol_pp_total_{field} add = var:sol_pp_{estate}_{field} }}']
    out += ['sol_pp_finalize_display = yes','}', 'else = { sol_pp_clear = yes }', '}', 'sol_pp_reset_country = {','remove_variable = sol_pp_ui_schema',setv('sol_pp_ready','1')]
    for estate in (*POOLS,'total'):
        for field in ('funds','basket'): out += [setv(f'sol_pp_{estate}_{field}','0')]
    out += ['}', 'sol_pp_accumulate_country = {','if = { limit = { has_variable = sol_pp_ready }','save_scope_as = sol_pp_location','owner = {']
    for estate in (*POOLS,'total'):
        for field in ('funds','basket'):
            out += [f'change_variable = {{ name = sol_pp_{estate}_{field} add = scope:sol_pp_location.var:sol_pp_{estate}_{field} }}']
    out += ['}', '}', '}', 'sol_pp_finalize_display = {','remove_variable = sol_pp_ui_schema',
            'if = { limit = { has_variable = sol_pp_ready }']
    for estate in (*POOLS,'total'):
        prefix=f'sol_pp_{estate}'
        out += [f'if = {{ limit = {{ var:{prefix}_basket > 0 }}',
                setv(prefix+'_y',calc(f'value = var:{prefix}_funds divide = var:{prefix}_basket')),
                setv(prefix+'_balance',calc(f'value = var:{prefix}_y subtract = 1')),
                setv(prefix+'_negative',calc(f'value = var:{prefix}_y min = 0 max = 1 multiply = -1 add = 1')),
                setv(prefix+'_positive',calc(f'value = var:{prefix}_balance min = 0 max = 2 divide = 2')),
                setv(prefix+'_cursor_left',calc(
                    f'value = var:{prefix}_y min = 0 max = 1 divide = 2 '
                    f'if = {{ limit = {{ var:{prefix}_balance > 0 }} value = var:{prefix}_positive divide = 2 add = 0.5 }} '
                    'min = 0 max = 1 multiply = 10000 floor = yes')),
                setv(prefix+'_cursor_right',calc(f'value = 10000 subtract = var:{prefix}_cursor_left')),
                '}', 'else = {']
        for field in PP_UI_FIELDS:
            out.append(setv(prefix+'_'+field, '5000' if field.startswith('cursor_') else '0'))
        out.append('}')
    out += [setv('sol_pp_ui_schema',str(schema)),'}','}', 'sol_pp_clear = {','remove_variable = sol_pp_ready','remove_variable = sol_pp_ui_schema']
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


def budget_target_effects(rows, groups, subscriptions, tables, *, profile=None, target='stable'):
    """Read existing curves/funds and retain allocation targets; never recompute goods at locations."""
    goods=[g for g,_,_ in rows]
    schema=goods_order_schema(goods,profile=profile,target=target)
    ui_schema=engel_display_schema(goods,profile=profile,target=target)
    from sol_engel_ui import good_tier_ids
    tiers=good_tier_ids(goods,profile=profile)
    fields=('basket','y','segment','fraction','funds','sum',*CLASSES)
    active_pools=[e for e in POOLS if any(round(q[p],5)>0 for _,_,q in rows for p in POPS if pool(p)==e)]
    def sum_terms(terms):
        return terms[0]+' '+ ' '.join('add = { '+t+' }' for t in terms[1:]) if terms else 'value = 0'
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
            'sol_engel_clear_location = {','sol_engel_clear_budget = yes','sol_engel_retire_location_goods = yes']
    for pop in (*POPS, 'commoners'):
        out += [f'remove_variable = sol_engel_factor_{pop}_{c}' for c in CLASSES]
    out += ['}', 'sol_engel_clear_country = {',
            'set_local_variable = { name = sol_engel_clear_needed value = 0 }',
            'if = { limit = { OR = { has_variable = sol_engel_ready has_variable = sol_engel_active has_variable = sol_engel_budget_v2_ready has_variable = sol_engel_target_goods_v2_ready has_variable = sol_engel_goods_order_v3_ready has_variable = sol_engel_goods_ui_schema has_variable = sol_engel_ui_schema } } set_local_variable = { name = sol_engel_clear_needed value = 1 } }']
    for estate in (*POOLS,'total'):
        for family in ('amounts','shares','bars'):
            name=f'sol_engel_{estate}_goods_{family}'
            out += [f'if = {{ limit = {{ has_variable_map = {name} }}',
                    f'if = {{ limit = {{ variable_map_size = {{ name = {name} value > 0 }} }} set_local_variable = {{ name = sol_engel_clear_needed value = 1 }} }}','}']
    out += ['if = { limit = { local_var:sol_engel_clear_needed = 1 }',
            'sol_engel_clear_budget = yes','sol_engel_clear_country_targets = yes',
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
        out += country_budget_effects(invalidate, ['remove_variable = sol_engel_funds_prepared', *invalidate], invalidate)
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
            'sol_engel_retire_location_goods = yes','remove_variable = sol_engel_budget_v2_ready',
            'if = { limit = { exists = market exists = owner has_variable = sol_pp_ready }']
    for estate in (*POOLS,'total'):
        for field in ('sum',*CLASSES):out += [setv(f'sol_engel_{estate}_{field}','0')]
        for field in ('basket','funds'):out += [setv(f'sol_engel_{estate}_{field}',f'var:sol_pp_{estate}_{field}')]
    for estate in active_pools:
        pops=[p for p in POPS if pool(p)==estate]
        out += [f'if = {{ limit = {{ var:sol_engel_{estate}_basket > 0 var:sol_engel_{estate}_funds > 0 }}']
        costs={p:[sum(round(q[p],5)*price*class_shares(groups,subscriptions,p,g)[i] for g,price,q in rows) for i in range(3)] for p in pops}
        for i,c in enumerate(CLASSES):
            terms=sum_terms([f'value = num_pop_type:{p} multiply = {fmt(costs[p][i])} multiply = var:sol_engel_factor_{estate}_{c}' for p in pops if costs[p][i]>0])
            out += [f'set_local_variable = {{ name = sol_engel_budget_{c} value = {{ {terms} }} }}']
        out += ['set_local_variable = { name = sol_engel_budget_weight value = { value = local_var:sol_engel_budget_need add = local_var:sol_engel_budget_daily add = local_var:sol_engel_budget_luxury } }']
        # Tiny positive funds may quantize every first-segment factor to zero.
        # Reuse that segment's generated endpoint proportions rather than inventing a denominator.
        out += ['if = { limit = { local_var:sol_engel_budget_weight <= 0 }']
        for i,c in enumerate(CLASSES):
            terms=sum_terms([f'value = num_pop_type:{p} multiply = {fmt(100000*costs[p][i]*(tables[estate][0][i][0]*float(BREAKPOINTS[1])+tables[estate][0][i][1]))}' for p in pops if costs[p][i]>0])
            out += [f'set_local_variable = {{ name = sol_engel_budget_{c} value = {{ {terms} }} }}']
        out += ['set_local_variable = { name = sol_engel_budget_weight value = { value = local_var:sol_engel_budget_need add = local_var:sol_engel_budget_daily add = local_var:sol_engel_budget_luxury } }','}',
                'if = { limit = { local_var:sol_engel_budget_weight > 0 }',
                setv(f'sol_engel_{estate}_need',calc(f'value = var:sol_engel_{estate}_funds multiply = local_var:sol_engel_budget_need divide = local_var:sol_engel_budget_weight min = 0 max = var:sol_engel_{estate}_funds')),
                f'set_local_variable = {{ name = sol_engel_budget_remaining value = {{ value = var:sol_engel_{estate}_funds subtract = var:sol_engel_{estate}_need min = 0 }} }}',
                setv(f'sol_engel_{estate}_daily',calc(f'value = var:sol_engel_{estate}_funds multiply = local_var:sol_engel_budget_daily divide = local_var:sol_engel_budget_weight min = 0 max = local_var:sol_engel_budget_remaining')),
                setv(f'sol_engel_{estate}_luxury',calc(f'value = local_var:sol_engel_budget_remaining subtract = var:sol_engel_{estate}_daily min = 0')),
                setv(f'sol_engel_{estate}_sum',f'var:sol_engel_{estate}_funds'),'}','}']
    for i,estate in enumerate(active_pools):
        for field in ('sum',*CLASSES):out += [setv(f'sol_engel_total_{field}',f'var:sol_engel_{estate}_{field}') if i==0 else f'change_variable = {{ name = sol_engel_total_{field} add = var:sol_engel_{estate}_{field} }}']
    out += [f'remove_local_variable = sol_engel_budget_{x}' for x in (*CLASSES,'weight','remaining')]
    out += ['sol_engel_finalize_display = yes',setv('sol_engel_budget_v2_ready','1'),setv('sol_engel_ready','1'),'}','else = { sol_engel_clear_location = yes }','}']
    reset = ['remove_variable = sol_engel_budget_v2_ready']
    finish = []
    for estate in (*POOLS, 'total'):
        for field in ('sum', *CLASSES):
            reset.append(setv(f'sol_engel_{estate}_{field}', '0'))
        for field in ('basket', 'funds'):
            pp = f'sol_pp_{estate}_{field}'
            value = calc(f'value = 0 if = {{ limit = {{ has_variable = {pp} }} value = var:{pp} }}')
            finish.append(setv(f'sol_engel_{estate}_{field}', value))
    accumulate = [
        'remove_variable = sol_engel_funds_prepared',
        'sol_engel_prepare_budget_location = yes',
        'if = { limit = { has_variable = sol_engel_budget_v2_ready }',
        'save_scope_as = sol_engel_budget_location', 'owner = {',
    ]
    for estate in active_pools:
        for field in ('sum', *CLASSES):
            name = f'sol_engel_{estate}_{field}'
            accumulate.append(f'change_variable = {{ name = {name} add = scope:sol_engel_budget_location.var:{name} }}')
    accumulate += ['}', '}']
    for i, estate in enumerate(active_pools):
        for field in ('sum', *CLASSES):
            total = f'sol_engel_total_{field}'
            amount = f'var:sol_engel_{estate}_{field}'
            finish.append(setv(total, amount) if i == 0 else f'change_variable = {{ name = {total} add = {amount} }}')
    finish += ['sol_engel_finalize_display = yes', setv('sol_engel_budget_v2_ready', '1'), setv('sol_engel_ready', '1')]
    out += country_budget_effects(reset, accumulate, finish)
    out += ['sol_engel_finalize_display = {','remove_variable = sol_engel_ui_schema']
    for estate in (*POOLS, 'total'):
        for category in CLASSES:
            out += [setv(f'sol_engel_{estate}_{category}_share','0'),
                    f'if = {{ limit = {{ var:sol_engel_{estate}_sum > 0 }} '+setv(f'sol_engel_{estate}_{category}_share',calc(f'value = var:sol_engel_{estate}_{category} divide = var:sol_engel_{estate}_sum'))+' }']
    out += [setv('sol_engel_ui_schema',str(ui_schema)),'}']
    return out


def country_budget_effects(reset, accumulate, finish):
    prepared = 'sol_engel_country_budget_prepared'
    enabled = 'sol_substitution_is_on = yes num_locations > 0'
    return [
        'sol_engel_begin_country_budget = {',
        f'if = {{ limit = {{ {enabled} }}', *reset, setv(prepared, '1'), '}',
        f'else = {{ remove_variable = {prepared} }}', '}',
        'sol_engel_accumulate_budget_location = {',
        f'if = {{ limit = {{ owner = {{ has_variable = {prepared} }} }}', *accumulate, '}', '}',
        'sol_engel_finalize_country = {',
        f'if = {{ limit = {{ {enabled} }}',
        f'if = {{ limit = {{ NOT = {{ has_variable = {prepared} }} }}',
        'sol_engel_begin_country_budget = yes',
        'every_owned_location = { limit = { is_land = yes } sol_engel_accumulate_budget_location = yes }', '}',
        f'remove_variable = {prepared}', *finish, '}',
        f'else = {{ remove_variable = {prepared} sol_engel_clear_country = yes }}', '}',
    ]


def segment_lookup(estate, segments, lo, hi):
    prefix = f'sol_engel_{estate}'
    if hi - lo > 1:
        mid = (lo + hi) // 2
        return [f'if = {{ limit = {{ var:{prefix}_y < {fmt(BREAKPOINTS[mid])} }}',
                *segment_lookup(estate, segments, lo, mid), '}', 'else = {',
                *segment_lookup(estate, segments, mid, hi), '}']
    x0, x1 = BREAKPOINTS[lo:lo+2]
    out = [setv(prefix+'_segment', str(lo+1)),
           setv(prefix+'_fraction', calc(f'value = var:{prefix}_y subtract = {fmt(x0)} divide = {fmt(x1-x0)}'))]
    # Quantize shared endpoints. The last leaf also handles extrapolation.
    for category, (a, b) in zip(CLASSES, segments[lo]):
        start, end = (Decimal(fmt(a*float(x)+b)) for x in (x0, x1))
        if end <= start:
            raise ValueError(f'Non-increasing Engel segment {estate}/{category}/{lo}')
        out.append(setv(f'sol_engel_factor_{estate}_{category}', calc(
            f'value = var:{prefix}_fraction multiply = {fmt(end-start)} add = {fmt(start)} min = 0')))
    return out


def render_runtime(rows, groups, subscriptions, *, diet=None, profile=None, target='stable'):
    tables=coefficients(rows,groups,subscriptions)
    out=purchasing_power_effects(rows,display_schema([g for g,_,q in rows],profile=profile,target=target))+['# Generated Engel lookup: fixed reference basket, target-local coefficients.',
         'sol_engel_refresh_reference = { set_variable = { name = sol_engel_active value = 1 } }',
         'sol_engel_prepare_location = {','sol_prepare_location_funds = yes',setv('sol_engel_funds_prepared','1')]
    for field in ('basket', 'y', 'segment', 'fraction'):
        out.append(setv('sol_engel_tribesmen_' + field, '0'))
    for estate, segments in tables.items():
        prefix = f'sol_engel_{estate}'
        out += [setv(prefix+'_basket', f'var:sol_pp_{estate}_basket'),
                f'if = {{ limit = {{ var:{prefix}_basket > 0 }}',
                setv(prefix+'_y', calc(f'value = var:sol_location_{estate}_liquid_funds divide = var:{prefix}_basket min = 0'))]
        out.extend(segment_lookup(estate, segments, 0, len(segments)))
        out += ['}', 'else = {']
        out.extend(setv(prefix+'_'+field, '0') for field in ('y', 'segment', 'fraction'))
        out.extend(setv(f'sol_engel_factor_{estate}_{c}', '1') for c in CLASSES)
        out.append('}')
    out += ['}'] + budget_target_effects(rows, groups, subscriptions, tables,profile=profile,target=target)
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


def render_display_values(extra_goods=(), *, profile=None, target="stable"):
    from sol_goods_order import PRIMARY_GROUP
    base_goods = tuple(PRIMARY_GROUP) if profile is None else tuple(profile.goods)
    goods = tuple(dict.fromkeys((*base_goods, *extra_goods)))
    out=['# Precomputed presentation values; guarded variable reads only, no GUI ratios.']
    out += [render_ui_ready(goods,profile=profile,target=target)]
    out += ['sol_pp_ready_display = { value = sol_pp_ui_ready_display }']
    for estate in (*POOLS,'total'):
        for field in ('funds','basket',*PP_UI_FIELDS):
            name=f'sol_pp_{estate}_{field}'
            out += [f'{name}_display = {{ value = 0 if = {{ limit = {{ sol_pp_ui_ready_display > 0 has_variable = {name} }} value = var:{name} }} }}']
    for estate in (*POOLS,'total'):
        for field in ('basket','funds','sum','segment',*CLASSES,*(c+'_share' for c in CLASSES)):
            name=f'sol_engel_{estate}_{field}'
            out += [f'{name}_display = {{ value = 0 if = {{ limit = {{ sol_engel_ui_ready_display > 0 has_variable = sol_engel_budget_v2_ready has_variable = {name} }} value = var:{name} }} }}']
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
