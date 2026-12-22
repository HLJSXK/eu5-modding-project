"""Execute generated substitution effects against an offline EU5 scope fixture."""
import math
import re
import sys
import unittest
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass, field
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'ai_gui_assessment/renderer'))
from pdx import parse
from gen_market_unit_consumption import _load_good_rows
from sol_engel_runtime import ACTIVE_POOLS, fmt
from sol_substitution import CORE, GROUPS, CONFIG, POPS, HUD_GOODS, HUD_ICON_PREFIX, price_weight, response, aggregate, render_country_runtime, render_location_spending, render_modifiers, render_values, market_details
from gen_whole_group_baskets import validate_baskets, read_quantities, load_subscriptions, round_component


@lru_cache(maxsize=None)
def shipped_market_refresh(target):
    from gen_market_unit_consumption import _find_effect_block
    filename = {
        'sol_pp_compatibility_submod': 'zz_A_SOL_economy_effects.txt',
        'sol_mnt_compatibility_submod': 'zz_SOL_MnT_compat_effects.txt',
        'sol_jtg_compatibility_submod': 'zz_A_SOL_economy_effects.txt',
    }.get(target, 'A_SOL_economy_effects.txt')
    source = (ROOT / 'src' / target / 'in_game/common/scripted_effects' / filename).read_text(encoding='utf-8-sig')
    start, end = _find_effect_block(source)
    return parse(source[start:end])[0].value


@lru_cache(maxsize=2)
def performance_triggers(base):
    path = ROOT / 'src' / base / 'in_game/common/scripted_triggers/SOL_substitution_triggers.txt'
    return {n.key: n.value for n in parse(path.read_text(encoding='utf-8-sig'))}


@lru_cache(maxsize=1)
def spending_reader():
    path = ROOT / 'src/stable/in_game/common/scripted_effects/A_SOL_economy_effects.txt'
    demand = next(n.value for n in parse(path.read_text(encoding='utf-8-sig'))
                  if n.key == 'sol_compute_location_pop_demand')
    cleanup = [n for n in demand if n.key == 'remove_local_variable' and n.value.startswith('sol_unit_spending_')]
    return demand[:2], cleanup


@dataclass(eq=False)
class Scope:
    kind: str
    variables: dict = field(default_factory=dict)
    local: dict = field(default_factory=dict)
    modifiers: dict = field(default_factory=dict)
    external: dict = field(default_factory=dict)
    pops: dict = field(default_factory=dict)
    locations: list = field(default_factory=list)
    market: object = None
    owner: object = None
    human: bool = True
    identity: int = 0
    valid: bool = True
    active: bool = True
    diet: dict = field(default_factory=dict)
    lists: dict = field(default_factory=dict)


class Runtime:
    @staticmethod
    def reject_quoted_map_parameters(expression):
        if isinstance(expression,str) and re.search(r'(?:global_)?variable_map\([^)]*\$',expression):
            raise AssertionError('quoted map/scope expression parameters are not expanded')

    @staticmethod
    def require_storage(scope, operation):
        if scope.kind in ('market','flag','goods'):
            raise AssertionError(f'{scope.kind} Stores Variables: no ({operation})')

    def __init__(self, rows, enabled=True, *, removed_goods=(), engel=False):
        self.effects = {n.key: n.value for n in parse(render_country_runtime(rows, removed_goods=removed_goods) + render_location_spending(rows, removed_goods=removed_goods))}
        self.quantities = {f'sol_unit_consumption_{pop}_{good}': round(q[pop], 5)
                           for good, _, q in rows for pop in POPS}
        self.prices = {good: price for good, price, _ in rows}
        self.target = "stable"
        self.countries = []
        self.world_markets = []
        self.maps = {}
        self.saved = {}
        self.enabled = enabled
        # Legacy price-response tests explicitly isolate the price stage; full
        # Engel execution is covered by test_sol_engel_runtime with engel=True.
        self.engel = engel
        self.script_values = {n.key: n.value for n in parse(render_values())}
        self.auto_modifiers = {n.key: n.value for n in parse(render_modifiers())}
        self.operations = Counter()
        self.local_context = {}
        self.local_maps = {}
        self.scoped_maps = {}
        self.map_item = None
        self.previous_scope = None
        self.goods_scopes = {}
        self.globals = {'sol_market_substitution_initialized': 2.}
        self.neutral_engel = not engel

    def load_gc(self, target):
        base = target if target in ("stable", "sol_standalone") else "stable"
        for folder, name in [(base, "SOL_state_gc.txt"), (target, "zz_SOL_state_gc.txt")]:
            path = ROOT / "src" / folder / "in_game/common/scripted_effects" / name
            if path.is_file():
                self.effects.update((n.key.removeprefix("REPLACE:"), n.value)
                                    for n in parse(path.read_text(encoding="utf-8-sig")))

    def measure_unit_spending(self, location):
        """Execute the shipped demand reader and its cleanup without running the solver."""
        read, cleanup = spending_reader()
        self.execute(read, location)
        result = {pop: self.local_context['sol_unit_spending_' + pop] for pop in POPS}
        self.execute(cleanup, location)
        return result

    def auto_strength(self, good, scope):
        fields = {n.key: n.value for n in self.auto_modifiers.get('sol_substitute_' + good, [])}
        if not fields or not self.condition(fields['potential_trigger'], scope):
            return 0.
        return self.value(fields['scales_with'], scope) * self.value(fields['global_' + good + '_pop_demand'], scope)

    def value(self, node, scope, initial=0.):
        self.reject_quoted_map_parameters(node)
        if isinstance(node, list):
            value = initial
            matched = False
            for op in node:
                if op.key in ('if', 'else_if', 'else'):
                    if op.key == 'if':
                        matched = False
                    limits = next((n.value for n in op.value if n.key == 'limit'), [])
                    if not matched and self.condition(limits, scope):
                        matched = True
                        value = self.value([n for n in op.value if n.key != 'limit'], scope, value)
                    continue
                if op.key.startswith('scope:') and isinstance(op.value,list):
                    previous=getattr(self,'previous_scope',None);self.previous_scope=scope
                    try:value=self.value(op.value,self.value(op.key,scope),value)
                    finally:self.previous_scope=previous
                    continue
                if op.key == 'floor':
                    value = math.floor(value)
                    continue
                rhs = self.value(op.value, scope)
                if op.key == 'value': value = rhs
                elif op.key == 'add': value += rhs
                elif op.key == 'subtract': value -= rhs
                elif op.key == 'multiply': value *= rhs
                elif op.key == 'divide': value /= rhs
                elif op.key == 'min': value = max(value, rhs)
                elif op.key == 'max': value = min(value, rhs)
                else: raise AssertionError(op.key)
            return value
        if node in ('yes', 'no'): return int(node == 'yes')
        if node == 'prev': return self.previous_scope
        if node.startswith('prev.'):
            return self.value(node[5:],self.previous_scope)
        if node.startswith('global_var:'): return getattr(self,'globals',{})[node[11:]]
        if node.startswith('goods:'):
            if not hasattr(self,'goods_scopes'):self.goods_scopes={}
            return self.goods_scopes.setdefault(node[6:],Scope('goods',identity=node[6:]))
        if node == 'this': return scope.identity if scope.kind=='flag' else scope
        if node.startswith('modifier:sol_'):
            return scope.diet.get(node[len('modifier:sol_'):-len('_weight')],0.)
        if node.startswith('local_variable_map('):
            name, key = node[len('local_variable_map('):-1].split('|')
            return self.local_maps[name][self.value(key, scope)]
        if node.startswith('variable_map('):
            self.require_storage(scope,'variable_map read')
            name,key=node[len('variable_map('):-1].split('|')
            return self.scoped_maps[(id(scope),name)][self.value(key,scope)]
        if node.startswith('scope:'):
            name, sep, tail = node[6:].partition('.')
            value = self.saved[name]
            return self.value(tail, value) if sep else value
        if node.startswith('local_var:'): return self.local_context[node[10:]]
        if node.startswith('var:'):
            self.require_storage(scope,'variable read')
            return scope.variables[node[4:]]
        if node.startswith('flag:'): return sys.intern(node[5:])
        if node.startswith('num_pop_type:'): return scope.pops.get(node[13:], 0.)
        if node.startswith('modifier:global_'):
            good = node[len('modifier:global_'):-len('_pop_demand')]
            return scope.external.get(good, 0.) + scope.modifiers.get('sol_substitute_' + good, 0.) + self.auto_strength(good, scope)
        if node.startswith('country_modifier_strength('):
            return scope.modifiers[node[len('country_modifier_strength('):-1]]
        if node.startswith('global_variable_map('):
            name, key = node[len('global_variable_map('):-1].split('|')
            return self.maps[(name, id(self.value(key, scope)))]
        if node.startswith('goods_supply_in_market(goods:'): return scope.supply.get(node[len('goods_supply_in_market(goods:'):-1], 0)
        if node.startswith('market_price(goods:'): return getattr(scope, 'prices', self.prices)[node[len('market_price(goods:'):-1]]
        if node.startswith('default_price(goods:'): return self.prices[node[len('default_price(goods:'):-1]]
        if node == 'local_commoner_population': return sum(scope.pops.get(p, 0.) for p in ('laborers', 'peasants', 'soldiers'))
        if node == 'total_population': return sum(scope.pops.values()) or sum(sum(loc.pops.values()) for loc in scope.locations)
        if node == 'num_locations': return len(scope.locations)
        if node == 'current_year': return getattr(self, 'year', 1337)
        if node == 'market': return scope.market
        if node == 'owner': return scope.owner
        if node in self.quantities: return self.quantities[node]
        if node in self.script_values: return self.value(self.script_values[node], scope)
        return float(node)

    def condition(self, nodes, scope):
        return all(self.test(n, scope) for n in nodes)

    def global_map_exists(self, name):
        return name in getattr(self, 'empty_maps', set()) or any(k[0] == name for k in self.maps)

    def test(self, node, scope):
        key, val = node.key, node.value
        if key == 'always': return val == 'yes'
        if key == 'sol_sol_is_on': return (getattr(self,'master',True)) == (val == 'yes')
        if key == 'owner' and isinstance(val,list): return scope.owner is not None and self.condition(val,scope.owner)
        if key == 'is_target_in_variable_list':
            self.require_storage(scope,key)
            fields={n.key:n.value for n in val}
            return self.value(fields['target'],scope) in scope.lists.get(fields['name'],[])
        if key == 'has_variable_list': return val in scope.lists
        if key == 'has_local_variable_list': return val in getattr(self, 'local_lists', {})
        if key == 'has_variable_map':
            self.require_storage(scope,key)
            return (id(scope),val) in self.scoped_maps
        if key == 'variable_map_size':
            self.require_storage(scope,key)
            name=next(n.value for n in val if n.key=='name')
            threshold=next(n for n in val if n.key=='value')
            if (id(scope),name) not in self.scoped_maps:raise AssertionError('map size requires an existing guarded map')
            size=len(self.scoped_maps[(id(scope),name)]);rhs=self.value(threshold.value,scope)
            return {'=':lambda:size==rhs,'>':lambda:size>rhs,'<':lambda:size<rhs,'>=':lambda:size>=rhs,'<=':lambda:size<=rhs}[threshold.op]()
        if key == 'has_local_variable_map':
            return val in self.local_maps
        if key in ('is_key_in_local_variable_map', 'is_key_in_variable_map', 'is_key_in_global_variable_map'):
            fields = {n.key: n.value for n in val}
            name = fields['name']
            if key == 'is_key_in_global_variable_map':
                if self.global_map_exists(name):
                    return (name, id(self.value(fields['target'], scope))) in self.maps
            else:
                if key == 'is_key_in_variable_map':
                    self.require_storage(scope, key)
                    bucket = self.scoped_maps.get((id(scope), name))
                else:
                    bucket = self.local_maps.get(name)
                if bucket is not None:
                    return self.value(fields['target'], scope) in bucket
            raise AssertionError(f'{key}: This scope does not have the map under {name}')
        if key == 'OR': return any(self.test(n, scope) for n in val)
        if key == 'AND': return self.condition(val, scope)
        if key == 'NOT': return not any(self.test(child, scope) for child in val)
        if key == 'any_owned_location': return any(self.condition(val, loc) for loc in scope.locations)
        if key == 'has_variable': return val in scope.variables
        if key == 'has_local_variable': return val in self.local_context
        if key == 'has_country_modifier': return val in scope.modifiers
        if key in ('sol_ai_microstate_substitution_is_on', 'sol_ai_microstate_skips_substitution',
                   'sol_solver_ai_full_sweep_is_on'):
            base = 'sol_standalone' if getattr(self, 'target', 'stable') == 'sol_standalone' else 'stable'
            return self.condition(performance_triggers(base)[key], scope) == (val == 'yes')
        if key == 'has_global_variable':
            if val in ('sol_ai_microstate_substitution_enabled', 'sol_solver_ai_full_sweep_enabled'):
                return val in getattr(self, 'globals', {})
            # Legacy economy fixtures assume preinitialized world caches; new goods
            # metadata/schema must use real presence and fail on undefined reads.
            return val in getattr(self,'globals',{}) if val.startswith(('sol_engel_goods_tier', 'sol_sparse_maps_')) or val in ('sol_market_pop_demand_maps_initialized', 'sol_state_gc_year', 'sol_gc_next_location_year') else True
        if key == 'has_global_variable_map':
            return self.global_map_exists(val)
        if key == 'global_variable_map_size':
            name, comparison = val
            size = sum(k[0] == name.value for k in self.maps)
            assert comparison.op == '>'
            return size > self.value(comparison.value, scope)
        if key == 'sol_substitution_is_on': return (self.enabled and getattr(self, 'master', True)) == (val == 'yes')
        if key == 'is_land': return scope.kind == 'location'
        if key == 'is_human': return scope.human == (val == 'yes')
        if key == 'is_ai': return scope.human == (val == 'no')
        if key == 'country_exists':
            return self.value(val, scope).active
        if key == 'has_owner':
            return (scope.owner is not None) == (val == 'yes')
        if key == 'exists':
            try:
                target = self.value(val, scope)
                return target is not None and getattr(target, 'valid', True)
            except KeyError: return False
        if key.startswith('scope:') and isinstance(val, list): return self.condition(val, self.value(key, scope))
        a, b = self.value(key, scope), self.value(val, scope)
        return {'=': lambda: a == b, '!=': lambda: a != b, '>': lambda: a > b, '<': lambda: a < b, '>=': lambda: a >= b, '<=': lambda: a <= b}[node.op]()

    def run(self, effect, scope):
        if effect == 'sol_engel_prepare_location' and self.neutral_engel:
            for p in ACTIVE_POOLS:
                for c in ('need','daily','luxury'): scope.variables[f'sol_engel_factor_{p}_{c}']=1.
            return
        if effect == 'sol_prepare_location_funds' and not self.engel:
            for pool in ('nobles','clergy','burghers','commoners','tribesmen'):
                ps=('laborers','peasants','soldiers') if pool=='commoners' else (pool,)
                baseline = 0.
                for pop in ps:
                    unit_cost = sum(
                        self.quantities.get(f'sol_unit_consumption_{pop}_{good}', 0.) * price
                        for good, price in self.prices.items()
                    )
                    baseline += float(fmt(unit_cost)) * scope.pops.get(pop, 0)
                scope.variables[f'sol_location_{pool}_liquid_funds']=baseline*scope.variables.get('test_y',1.)
            self.run('sol_pp_prepare_location',scope)
            return
        self.execute(self.effects[effect], scope)

    def execute(self, nodes, scope):
        # Jomini local_var is a global event-target link in the script context,
        # and remains visible after scope switches (vanilla transfer_pop).
        if scope.kind == 'market' and not scope.valid:
            raise AssertionError('entered invalid market')
        scope.local = self.local_context
        taken = False
        for node in nodes:
            key, val = node.key, node.value
            if key == 'limit': continue
            if key in ('if', 'else_if', 'else'):
                if key != 'if' and taken:
                    continue
                limits = next((n.value for n in val if n.key == 'limit'), [])
                allowed = self.condition(limits, scope) if key != 'else' else True
                if key == 'if': taken = False
                if allowed and not taken:
                    self.execute([n for n in val if n.key != 'limit'], scope)
                    taken = True
                continue
            taken = False
            self.operations[key] += 1
            if key in ('set_variable', 'set_local_variable', 'save_scope_value_as'):
                if key=='set_variable':self.require_storage(scope,key)
                fields = {n.key: n.value for n in val}
                target = self.saved if key == 'save_scope_value_as' else self.local_context if key == 'set_local_variable' else scope.variables
                target[fields['name']] = self.value(fields['value'], scope)
            elif key in ('change_variable', 'change_local_variable'):
                if key=='change_variable':self.require_storage(scope,key)
                name = next(n.value for n in val if n.key == 'name')
                target = self.local_context if key == 'change_local_variable' else scope.variables
                ops = [n for n in val if n.key != 'name']
                result = target[name]
                for op in ops:
                    rhs = self.value(op.value, scope)
                    if op.key == 'add': result += rhs
                    elif op.key == 'subtract': result -= rhs
                    elif op.key == 'multiply': result *= rhs
                    elif op.key == 'min' and key == 'change_local_variable':
                        # Runtime save evidence: local effect min=0 turns a
                        # positive external baseline into zero. Do not reuse
                        # value-block min's lower-bound semantics here.
                        result = min(result, rhs)
                    else: raise AssertionError(op.key)
                target[name] = result
            elif key in ('remove_variable', 'remove_local_variable'):
                if key=='remove_variable':self.require_storage(scope,key)
                (self.local_context if key == 'remove_local_variable' else scope.variables).pop(val, None)
            elif key in ('remove_country_modifier', 'remove_location_modifier'): scope.modifiers.pop(val, None)
            elif key in ('add_country_modifier', 'add_location_modifier'):
                fields = {n.key: n.value for n in val}
                # Match the current 1.4 source schema; the engine rejects name=.
                scope.modifiers[fields['modifier']] = self.value(fields.get('size', '1'), scope)
            elif key == 'save_scope_as': self.saved[val] = scope
            elif key == 'clear_variable_list':
                self.require_storage(scope,key)
                scope.lists.pop(val,None)
            elif key == 'add_to_variable_list':
                self.require_storage(scope,key)
                fields={n.key:n.value for n in val}
                scope.lists.setdefault(fields['name'],[]).append(self.value(fields['target'],scope))
            elif key == 'every_in_list':
                self.require_storage(scope,key)
                name=next(n.value for n in val if n.key=='variable')
                for item in list(scope.lists.get(name,[])):
                    callback=item if isinstance(item,Scope) else Scope('flag',identity=item)
                    self.execute([n for n in val if n.key!='variable'],callback)
            elif key == 'switch':
                trigger = next(field.value for field in val if field.key == 'trigger')
                selected = self.value(trigger, scope)
                for case in val:
                    if case.key.startswith('flag:') and self.value(case.key, scope) == selected:
                        self.execute(case.value, scope)
                        break
            elif key == 'remove_global_variable':
                self.globals.pop(val, None)
            elif key=='set_global_variable':
                if not hasattr(self,'globals'):self.globals={}
                fields={n.key:n.value for n in val};self.globals[fields['name']]=self.value(fields['value'],scope)
            elif key == 'add_to_local_variable_map':
                fields = {n.key: n.value for n in val}
                self.local_maps.setdefault(fields['name'], {})[self.value(fields['key'], scope)] = self.value(fields['value'], scope)
            elif key == 'clear_local_variable_map':
                getattr(self, 'local_maps', {}).pop(val, None)
            elif key == 'add_to_local_variable_list':
                if not hasattr(self, 'local_lists'): self.local_lists = {}
                fields = {n.key: n.value for n in val}
                self.local_lists.setdefault(fields['name'], []).append(self.value(fields['target'], scope))
            elif key == 'every_in_local_list':
                name = next(n.value for n in val if n.key == 'variable')
                for item in self.local_lists[name]:
                    self.execute([n for n in val if n.key != 'variable'], item)
            elif key == 'clear_local_variable_list':
                self.local_lists.pop(val, None)
            elif key=='clear_global_variable_map':
                if not hasattr(self, 'empty_maps'): self.empty_maps = set()
                self.empty_maps.add(val)
                self.maps={k:v for k,v in self.maps.items() if k[0]!=val}
            elif key in ('remove_from_global_variable_map', 'add_to_global_variable_map'):
                fields = {n.key: n.value for n in val}
                if key.startswith('add') and isinstance(fields.get('value'),list):
                    raise AssertionError('Variable-map value must be scalar, not inline math')
                index = (fields['name'], id(self.value(fields['key'], scope)))
                if key.startswith('remove'): self.maps.pop(index, None)
                else: self.maps.setdefault(index, self.value(fields['value'], scope))
            elif key == 'clear_variable_map':
                self.require_storage(scope,key)
                # Model the documented 'empties the map' behavior: container may persist.
                self.scoped_maps[(id(scope),val)]={}
            elif key in ('add_to_variable_map','remove_from_variable_map'):
                self.require_storage(scope,key)
                fields={n.key:n.value for n in val}
                if key.startswith('add') and isinstance(fields.get('value'),list):
                    raise AssertionError('Variable-map value must be scalar, not inline math')
                bucket=self.scoped_maps.setdefault((id(scope),fields['name']),{})
                item=self.value(fields['key'],scope)
                if key=='remove_from_variable_map': bucket.pop(item,None)
                else: bucket[item]=self.value(fields['value'],scope)
            elif key == 'ordered_key_in_variable_map':
                self.require_storage(scope,key)
                fields={n.key:n.value for n in val};bucket=self.scoped_maps.get((id(scope),fields['variable']),{})
                previous=getattr(self,'previous_scope',None);self.previous_scope=scope
                try:
                    items=[item for item in bucket if self.condition(fields.get('limit',[]),item)]
                    # Callback scope is the actual key, never the map owner.
                    items.sort(key=lambda item:self.value(fields['order_by'],item),reverse=True)
                    if 'min' in fields:raise AssertionError('ordered map min is unsupported by this fixture')
                    requested=self.value(fields.get('max','1'),scope)
                    if not math.isfinite(requested) or requested<=0 or requested!=int(requested):
                        raise AssertionError('ordered map max must be a positive exact integer')
                    count=int(requested)
                    if count>len(items):raise AssertionError('ordered map max exceeds its actual size')
                    body=[n for n in val if n.key not in ('variable','limit','order_by','max','min','check_range_bounds')]
                    for item in items[:count]:self.execute(body,item)
                finally:self.previous_scope=previous
            elif key == 'every_key_in_variable_map':
                self.require_storage(scope,key)
                name=next(n.value for n in val if n.key=='variable')
                for item in list(self.scoped_maps.get((id(scope),name),{})):
                    self.execute([n for n in val if n.key!='variable'],Scope('flag',identity=item))
            elif key == 'every_buildings_in_location':
                for estate in getattr(scope, 'buildings', ()):
                    self.execute(val, Scope('building', identity=estate, owner=scope))
            elif key == 'location' and scope.kind == 'building': self.execute(val, scope.owner)
            elif key == 'every_pop':
                raise AssertionError('substitution must never visit individual pops')
            elif key in ('every_owned_location', 'every_country'):
                limits = next((n.value for n in val if n.key == 'limit'), [])
                for item in (scope.locations if key == 'every_owned_location' else self.countries):
                    if self.condition(limits, item): self.execute(val, item)
            elif key == 'ordered_owned_location':
                fields = {n.key: n.value for n in val}
                eligible = [loc for loc in scope.locations if self.condition(fields['limit'], loc)]
                eligible.sort(key=lambda loc: self.value(fields['order_by'], loc), reverse=True)
                body = [n for n in val if n.key not in ('limit', 'max', 'order_by', 'check_range_bounds')]
                for loc in eligible[:int(fields['max'])]:
                    self.execute(body, loc)
            elif key in ('every_market_in_world', 'every_country_including_inactive', 'every_location_in_the_world'):
                world = (self.world_markets if key == 'every_market_in_world' else
                         getattr(self, 'all_countries', getattr(self, 'countries', [])) if key == 'every_country_including_inactive'
                         else getattr(self, 'world_locations', []))
                limits = next((n.value for n in val if n.key == 'limit'), [])
                for item in world:
                    if self.condition(limits, item): self.execute(val, item)
            elif key == 'every_market_present_in_country':
                limits = next((n.value for n in val if n.key == 'limit'), [])
                markets = dict.fromkeys(loc.market for loc in scope.locations if loc.market is not None)
                for market in markets:
                    if self.condition(limits, market): self.execute(val, market)
            elif key == 'hidden_effect': self.execute(val, scope)
            elif key == 'market': self.execute(val, scope.market)
            elif key == 'owner':
                if scope.owner is not None: self.execute(val, scope.owner)
            elif key.startswith('scope:'):
                previous=getattr(self,'previous_scope',None);self.previous_scope=scope
                try:self.execute(val,self.value(key,scope))
                finally:self.previous_scope=previous
            elif key == 'sol_prepare_location_funds': self.run(key,scope)
            elif key in self.effects:
                if isinstance(val,list):
                    arguments={n.key:n.value for n in val}
                    body=deepcopy(self.effects[key])
                    def expand(nodes):
                        for item in nodes:
                            self.reject_quoted_map_parameters(item.key)
                            if not isinstance(item.value,list):self.reject_quoted_map_parameters(item.value)
                            for parameter,replacement in arguments.items():
                                item.key=item.key.replace('$'+parameter+'$',replacement)
                            if isinstance(item.value,list):expand(item.value)
                            else:
                                for parameter,replacement in arguments.items():
                                    item.value=item.value.replace('$'+parameter+'$',replacement)
                    expand(body)
                    self.execute(body,scope)
                else:self.run(key, scope)
            else: raise AssertionError(key)

    def market(self, weights, supplied=None):
        market = Scope('market')
        self.world_markets.append(market)
        supplied = set(weights) if supplied is None else supplied
        market.supply = {good: 1 for good in supplied}
        ratios = {.25: 2.5, .5: 2, .75: 1.5, 1: 1, 1.25: .75, 1.5: .5, 2: .3}
        market.prices = {g: p * ratios[weights.get(g, 1)] for g, p in self.prices.items()}
        # Seed the numerical input maps, then execute the shipped table publisher.
        for good in set(CORE) | self.prices.keys():
            self.maps[f'sol_market_consumes_{good}', id(market)] = int(good in supplied)
            self.maps[f'sol_market_substitute_weight_{good}', id(market)] = weights.get(good, 1)
            for pop in POPS:
                if self.quantities.get(f'sol_unit_consumption_{pop}_{good}', 0) > 0:
                    self.maps[f'sol_market_good_spending_{pop}_{good}', id(market)] = 0
        for pop in POPS:
            self.maps['sol_market_base_spending_'+pop, id(market)] = 0
        self.refresh_factors(market)
        return market

    def refresh_factors(self, market):
        body = next(n.value for n in shipped_market_refresh(self.target) if n.key == 'every_market_in_world')
        start = next(i for i, n in enumerate(body) if n.key == 'set_local_variable'
                     and n.value[0].value == 'sol_sub_group_count')
        end = next(i for i, n in enumerate(body) if n.key == 'add_to_global_variable_map'
                   and n.value[0].value == 'sol_market_substitute_cache')
        self.saved['sol_market_cache'] = market
        factors = body[start:end+1]
        # This fixture invokes just the single-market tail of the annual rebuild.
        for statement in factors:
            if statement.key == 'add_to_global_variable_map':
                self.maps.pop((statement.value[0].value, id(market)), None)
        self.execute(factors, market)

    def sum_base_spending(self, market):
        for pop in POPS:
            self.maps['sol_market_base_spending_'+pop, id(market)] = sum(
                self.maps.get((f'sol_market_good_spending_{pop}_{g}', id(market)), 0) for g in self.prices)


def assert_performance_registration(test, effects, gui):
    blocks = {n.key.removeprefix('REPLACE:'): n.value for n in parse(effects)}
    register = blocks['sol_register_cmf_mod']
    settings = [dict((f.key, f.value) for f in n.value) for n in register
                if n.key == 'cmm_register_global_bool_setting']
    perf = [s for s in settings if s['tab_id'] == 'perf']
    test.assertEqual([s['setting_id'] for s in perf], [
        'ai_reduced_freq', 'ai_microstate_substitution', 'solver_human_exact', 'solver_human_approx',
        'solver_ai_exact', 'solver_ai_approx', 'solver_ai_full_sweep'])
    defaults = [f.value for n in blocks['sol_initialize_cmm_bool_alias_defaults']
                if n.key == 'set_global_variable' for f in n.value if f.key == 'name']
    switch = next(n.value for n in blocks['sol_handle_cmf_callback'] if n.key == 'switch')
    callbacks = {n.key: n.value for n in switch if n.key.startswith('flag:')}
    guis = {n.key: n.value for n in parse(gui)}
    for setting, group, dependency in (
        ('ai_microstate_substitution', 'ai_substitution', 'sol_substitution_is_on = yes'),
        ('solver_ai_full_sweep', 'country_solver', 'has_global_variable = sol_solver_ai_approx_enabled'),
    ):
        alias = f'sol_{setting}_enabled'
        test.assertIn(dict(mod_id='sol', setting_id=setting, tab_id='perf', group_id=group, default_value='0'), perf)
        test.assertNotIn(alias, defaults)
        for key, fields in [
            ('cmm_add_scripted_gui', dict(mod_id='sol', setting_id=setting)),
            ('cmm_sync_bool_alias', dict(setting='sol__'+setting, alias=alias)),
        ]:
            test.assertEqual(sum({f.key: f.value for f in n.value} == fields
                                 for n in register if n.key == key), 1)
        callback = callbacks['flag:sol__' + setting]
        test.assertEqual(callback[0].key, 'cmm_sync_bool_alias')
        test.assertEqual({f.key: f.value for f in callback[0].value},
                         dict(setting='sol__' + setting, alias=alias))
        if setting == 'solver_ai_full_sweep':
            test.assertEqual(len(callback), 1)
        on_changed = {f.key: f.value for f in guis[f'sol__{setting}_on_changed']}
        test.assertEqual(on_changed['scope'], 'country')
        test.assertEqual(on_changed['effect'], [])
        test.assertEqual([(n.key, n.value) for n in on_changed['is_valid']],
                         [(n.key, n.value) for n in parse('sol_sol_is_on = yes ' + dependency)])


class SubstitutionTests(unittest.TestCase):
    def test_invalid_market_never_counted_or_saved(self):
        for count in (0, 1, 2):
            rt = Runtime(_load_good_rows())
            bad = Scope('market', valid=False, identity=4294967295)
            good = [rt.market(dict.fromkeys(CORE, 1)) for _ in range(count)]
            c = Scope('country')
            c.locations = [Scope('location', owner=c, market=m, pops={'nobles': 1})
                           for m in [bad, *good]]
            rt.run('sol_probe_substitution_markets', c)
            self.assertEqual(rt.local_context['sol_sub_market_count'], count)
            self.assertIs(rt.saved.get('sol_sub_single_market'), good[0] if count else None)
            rt.run('sol_refresh_country_substitution', c)
            rt.run('sol_compute_substitute_unit_spending', c.locations[0])
            rt.run('sol_clear_country_substitution', c)
            self.assertNotIn(bad, rt.saved.values())
            self.assertFalse(any(key == id(bad) for _, key in rt.maps))
            self.assertFalse(rt.operations['sol_refresh_market_pop_demand_maps'])


    @pytest.mark.slow
    def test_performance_settings_and_effective_gates(self):
        common = ROOT / 'src/stable/in_game/common'
        assert_performance_registration(self,
            (common / 'scripted_effects/SOL_cmm_effects.txt').read_text(encoding='utf-8-sig'),
            (common / 'scripted_guis/SOL_cmm_scripted_gui.txt').read_text(encoding='utf-8-sig'))
        rt = Runtime(_load_good_rows())
        country = Scope('country', human=False, locations=[Scope('location')])
        for setting in ('ai_microstate_substitution', 'solver_ai_full_sweep'):
            alias = f'sol_{setting}_enabled'
            trigger = parse(f'sol_{setting}_is_on = yes')
            standalone = performance_triggers('sol_standalone')[trigger[0].key]
            self.assertEqual([(n.key, n.op, n.value) for n in standalone], [('always', '=', 'no')])
            for target in ('stable', 'sol_standalone'):
                rt.target = target
                for cmm in (False, True):
                    rt.maps = {('cmm', 0): 1} if cmm else {}
                    for enabled in (False, True):
                        rt.globals = {alias: 1} if enabled else {}
                        self.assertEqual(rt.condition(parse(f'has_global_variable = {alias}'), country), enabled)
                        for rt.enabled in (False, True):
                            for rt.master in (False, True):
                                expected = target == 'stable' and cmm and enabled
                                if setting == 'ai_microstate_substitution':
                                    expected = expected and rt.enabled and rt.master
                                self.assertEqual(rt.condition(trigger, country), expected)

    @pytest.mark.slow
    def test_packaged_external_scratch_has_only_refresh_local_readers(self):
        targets = ('stable', 'sol_standalone', 'sol_pp_compatibility_submod',
                   'sol_mnt_compatibility_submod', 'sol_jtg_compatibility_submod')
        for target in targets:
            goods = set()
            for path in (ROOT / 'src' / target).rglob('*'):
                if path.suffix not in ('.txt', '.gui', '.yml'):
                    continue
                source = path.read_text(encoding='utf-8-sig')
                if 'sol_sub_external_' not in source:
                    continue
                for match in re.finditer(r'(?ms)^(?:REPLACE:)?(\w+) = \{.*?^\}', source):
                    block = match[1]
                    body = match[0]
                    if block == 'sol_retire_country_scratch':
                        cleaned = re.sub(r'(?:has_variable|remove_variable) = sol_sub_external_\w+', '', body)
                        self.assertNotIn('sol_sub_external_', cleaned, path)
                        continue
                    if block == 'sol_refresh_full_country_substitution':
                        active = set(re.findall(r'set_local_variable = \{ name = sol_sub_external_(\w+) ', body))
                        self.assertEqual(active, set(re.findall(r'remove_local_variable = sol_sub_external_(\w+)', body)))
                        goods.update(active - {'read'})
                        self.assertNotRegex(body, r'\b(?:var:|set_variable = \{ name = )sol_sub_external_')
                # Any other reference (including a GUI getter or script value) is a new consumer.
                for block in ('sol_retire_country_scratch', 'sol_refresh_full_country_substitution'):
                    source = re.sub(r'(?ms)^(?:REPLACE:)?' + block + r' = \{.*?^\}', '', source)
                source = re.sub(r'(?m)^\s*remove_variable = sol_sub_external_\w+\s*$', '', source)
                self.assertNotIn('sol_sub_external_', source, path)
            self.assertEqual(len(goods), 86 if target == 'sol_jtg_compatibility_submod' else 56)

    def setUp(self):
        self.rows = _load_good_rows()

    def fixture(self, weights, external=None, enabled=True):
        rt = Runtime(self.rows, enabled)
        country = Scope('country', external=external or {})
        market = rt.market(weights)
        location = Scope('location', market=market, owner=country, pops={'nobles': 90})
        country.locations = [location]
        return rt, country, location

    def test_strict_boundaries(self):
        for boundary, expected, below, above in ((2.3,.5,.5,.25),(1.7,.75,.75,.5),(1.3,1,1,.75),(.85,1,1.25,1),(.65,1.25,1.5,1.25),(.4,1.5,2,1.5)):
            self.assertEqual(price_weight(boundary), expected)
            self.assertEqual(price_weight(boundary-.00001), below)
            self.assertEqual(price_weight(boundary+.00001), above)

    @pytest.mark.slow
    def test_generated_neutral_overlap_and_cleanup(self):
        rt, country, loc = self.fixture(dict.fromkeys(CORE, 1))
        rt.run('sol_refresh_country_substitution', country)
        self.assertFalse(country.modifiers)
        for good in CORE:
            self.assertEqual(country.variables['sol_sub_multiplier_' + good], 1)
            self.assertNotIn('sol_sub_size_' + good, country.variables)
            potential = next(n.value for n in rt.auto_modifiers['sol_substitute_' + good]
                             if n.key == 'potential_trigger')
            self.assertFalse(rt.condition(potential, country))
            self.assertEqual(rt.auto_strength(good, country), 0)
            self.assertEqual(country.variables['sol_good_effective_' + good], 1)
        self.assertFalse(country.local)
        self.assertFalse(loc.local)
        rt.run('sol_clear_country_substitution', country)
        self.assertFalse(country.variables)

    @pytest.mark.slow
    def test_generated_overlap_matches_independent_response(self):
        weights = dict.fromkeys(CORE, 1)
        weights.update(cloth=.5, lumber=.25, wine=2, fish=1.5)
        rt, country, loc = self.fixture(weights)
        rt.run('sol_refresh_country_substitution', country)
        q = {g: row for g, _, row in self.rows}
        active = {g for g in CORE if q[g]['nobles'] > 0}
        expected = response(weights, active, pop='nobles')
        for good in CORE: self.assertAlmostEqual(country.variables['sol_sub_multiplier_' + good], expected[good])

    @pytest.mark.slow
    def test_generated_two_markets_and_no_self_accumulation(self):
        rt, country, loc = self.fixture({'cloth': .5, 'leather': 1}, {'cloth': -.75})
        loc2 = Scope('location', market=rt.market({'cloth': 2, 'leather': 1}), owner=country, pops={'nobles': 5})
        country.locations.append(loc2)
        rt.run('sol_refresh_country_substitution', country)
        # Cloth overlaps basic_clothing and standard_clothing; the lone cloth
        # in the latter contributes 2 to both current and neutral sums.
        ds = [response(w, set(w), pop='nobles')['cloth'] for w in ({'cloth': .5, 'leather': 1}, {'cloth': 2, 'leather': 1})]
        expected = (90 * ds[0] + 5 * ds[1]) / 95
        self.assertAlmostEqual(country.variables['sol_sub_multiplier_cloth'], expected)
        raw_size = (expected - 1) * .25
        self.assertGreaterEqual(abs(raw_size), .02)
        size = raw_size
        self.assertAlmostEqual(rt.auto_strength('cloth', country), size)
        rt.run('sol_refresh_country_substitution', country)
        self.assertAlmostEqual(rt.auto_strength('cloth', country), size)
        rt.enabled = False
        self.assertAlmostEqual(rt.auto_strength('cloth', country), size)
        rt.run('sol_refresh_country_substitution', country)
        self.assertFalse(country.modifiers)
        self.assertFalse(any(k.startswith('sol_sub_') or k.startswith('sol_substitute_') for k in country.variables))
        self.assertEqual(country.variables['sol_good_effective_cloth'], .25)

    @pytest.mark.slow
    def test_no_supply_single_member_zero_external_and_empty_country(self):
        rt, country, loc = self.fixture({'cloth': .5}, {'cloth': -1.5})
        rt.run('sol_refresh_country_substitution', country)
        self.assertFalse(country.modifiers)
        self.assertEqual(country.variables['sol_good_effective_cloth'], 0)
        country.external.clear()
        rt.run('sol_refresh_country_substitution', country)
        self.assertFalse(country.modifiers)
        country.locations.clear()
        rt.run('sol_refresh_country_substitution', country)
        self.assertFalse(country.modifiers)

    def test_small_positive_baseline_and_reference_price_aggregation(self):
        self.assertEqual(aggregate([{'a': .00001}], [{'a': 1}])['a'], 1)
        self.assertEqual(aggregate([{'a': 1}, {'a': 1}], [{'a': .5}, {'a': 1.5}])['a'], 1)
        self.assertEqual(aggregate([{'a': 0}], [{'a': 2}])['a'], 1)

    @pytest.mark.slow
    def test_generated_tier_boundaries_and_map_overwrite(self):
        rt, country, loc = self.fixture({'cloth': 1})
        rt.effects['tier'] = parse('\n'.join(market_details('cloth', ['nobles'])))
        rt.saved['sol_market_cache'] = loc.market
        rt.local_context['sol_market_nobles_unit_spending'] = 0
        for ratio in (2.3, 1.7, 1.3, .85, .65, .4, 2.30001, 1.70001, 1.30001, .84999, .64999, .39999):
            rt.local_context.update(sol_market_actual_price_cloth=ratio * rt.prices['cloth'], sol_market_effective_price_cloth=min(ratio, 1) * rt.prices['cloth'], sol_market_consumes_cloth_count=1)
            rt.run('tier', loc.market)
            self.assertEqual(rt.maps[('sol_market_substitute_weight_cloth', id(loc.market))], price_weight(ratio))
        rt.local_context['sol_market_consumes_cloth_count'] = 0
        rt.run('tier', loc.market)
        self.assertEqual(rt.maps[('sol_market_good_spending_nobles_cloth', id(loc.market))], 0)

    @pytest.mark.slow
    def test_generated_location_effective_factor_once_and_shared_market(self):
        rt, country, loc = self.fixture({'cloth': .5, 'leather': 1}, {'cloth': -.75})
        other = Scope('country', external={'cloth': .5}, locations=[])
        otherloc = Scope('location', market=loc.market, owner=other, pops={'nobles': 30})
        other.locations = [otherloc]
        rt.maps[('sol_market_good_spending_nobles_cloth', id(loc.market))] = 10
        rt.maps[('sol_market_good_spending_nobles_leather', id(loc.market))] = 20
        rt.sum_base_spending(loc.market)
        by_location = {}
        for owner, location in ((country, loc), (other, otherloc)):
            rt.run('sol_refresh_country_substitution', owner)
            spending = rt.measure_unit_spending(location)
            by_location[location] = spending['nobles']
            expected = 10 * owner.variables['sol_good_effective_cloth'] + 20 * owner.variables['sol_good_effective_leather']
            self.assertAlmostEqual(spending['nobles'], expected)
            self.assertFalse(location.local)
        self.assertLess(by_location[loc], by_location[otherloc])
        loc.market = None
        spending = rt.measure_unit_spending(loc)
        self.assertEqual(spending['nobles'], 0)

    @pytest.mark.slow
    def test_periodic_refresh_rebuilds_market_population_and_external_inputs(self):
        rt, country, loc = self.fixture({'cloth': .5, 'leather': 1})
        rt.run('sol_refresh_country_substitution', country)
        def check_hud():
            expected = [HUD_ICON_PREFIX + g for g in HUD_GOODS
                        if country.variables.get('sol_sub_multiplier_' + g, 1) > 1][:6]
            actual = [country.variables[f'sol_sub_hud_good_{slot}'] for slot in range(1, 7)
                      if f'sol_sub_hud_good_{slot}' in country.variables]
            self.assertEqual(actual, expected)
        check_hud()
        before = rt.auto_strength('cloth', country)
        loc.market = rt.market({'cloth': 2, 'leather': 1})
        loc.pops = {'burghers': 20}
        country.external['cloth'] = -.75
        rt.run('sol_refresh_country_substitution', country)
        check_hud()
        self.assertNotAlmostEqual(rt.auto_strength('cloth', country), before)
        self.assertNotIn('sol_sub_external_cloth', country.variables)
        self.assertAlmostEqual(country.variables['sol_good_effective_cloth'],
                               .25 + rt.auto_strength('cloth', country))
        rt.run('sol_clear_country_substitution', country)
        self.assertFalse(country.variables)
        self.assertEqual(rt.auto_strength('cloth', country), 0)

    @pytest.mark.slow
    def test_hud_goods_cache_discards_stale_slots_and_missing_data(self):
        rt = Runtime(self.rows)
        country = Scope('country', variables={'sol_substitute_initialized': 1})
        for good in CORE:
            country.variables['sol_sub_multiplier_' + good] = 1.25
        rt.run('sol_refresh_substitution_hud_goods', country)
        self.assertEqual([country.variables[f'sol_sub_hud_good_{n}'] for n in range(1, 7)],
                         [HUD_ICON_PREFIX + g for g in HUD_GOODS[:6]])
        for good in CORE:
            country.variables.pop('sol_sub_multiplier_' + good)
        country.variables['sol_sub_multiplier_' + HUD_GOODS[-1]] = 1.00001
        rt.run('sol_refresh_substitution_hud_goods', country)
        self.assertEqual(country.variables['sol_sub_hud_good_1'], HUD_ICON_PREFIX + HUD_GOODS[-1])
        self.assertFalse(any(f'sol_sub_hud_good_{n}' in country.variables for n in range(2, 7)))
        rt.enabled = False
        rt.run('sol_refresh_substitution_hud_goods', country)
        self.assertFalse(any(k.startswith('sol_sub_hud_good_') for k in country.variables))
        self.assertFalse(rt.local_context)
        # Cleanup also removes an old cache even if its initialization marker is absent.
        country.variables = {'sol_sub_hud_good_1': HUD_ICON_PREFIX + HUD_GOODS[0]}
        rt.run('sol_clear_country_substitution', country)
        self.assertFalse(country.variables)

    @pytest.mark.slow
    def test_missing_supply_and_pp_frozen_goods(self):
        rt, country, loc = self.fixture({'cloth': .5, 'leather': 1})
        rt.maps[('sol_market_consumes_leather', id(loc.market))] = 0
        rt.refresh_factors(loc.market)
        rt.run('sol_refresh_country_substitution', country)
        # With only cloth supplied its current and neutral group weights coincide.
        self.assertEqual(country.variables['sol_sub_multiplier_cloth'], 1)
        self.assertNotIn('sol_sub_size_cloth', country.variables)
        from gen_sol_pp_compat import _compat_good_rows
        pp = Runtime(_compat_good_rows(), removed_goods={'lumber'})
        pp.maps[('sol_market_good_spending_nobles_silk', id(loc.market))] = 3
        pp.maps[('sol_market_good_spending_nobles_lumber', id(loc.market))] = 999
        spending = pp.measure_unit_spending(loc)
        self.assertEqual(spending['nobles'], 3)

    @pytest.mark.slow
    def test_commoner_condiments_substitute_with_no_sugar(self):
        for pops in ({'peasants': 100}, {'laborers': 100}, {'soldiers': 100},
                     {'nobles': 1, 'laborers': 30, 'peasants': 60, 'soldiers': 9}):
            with self.subTest(pops=pops):
                rt, country, loc = self.fixture({'olives': 2, 'salt': 1, 'sugar': 1})
                loc.pops = pops
                rt.maps['sol_market_consumes_sugar', id(loc.market)] = 0
                rt.refresh_factors(loc.market)
                rt.run('sol_refresh_country_substitution', country)
                q = {g: row for g, _, row in self.rows}
                weights = {'olives': 2, 'salt': 1, 'sugar': 1}
                ds = {pop: response(weights, {'olives', 'salt'}, pop=pop) for pop in pops}
                for good in ('olives', 'salt'):
                    base = sum(n * q[good][pop] for pop, n in pops.items())
                    expected = sum(n * q[good][pop] * ds[pop][good] for pop, n in pops.items()) / base
                    self.assertAlmostEqual(country.variables['sol_sub_multiplier_' + good], expected)
                self.assertAlmostEqual(country.variables['sol_sub_multiplier_sugar'], 1)

    @pytest.mark.slow
    def test_unsubscribed_groups_do_not_change_overlap_response(self):
        rt, country, loc = self.fixture(dict.fromkeys(CORE, 1) | {'wine': 2})
        loc.pops = {'laborers': 100}
        rt.run('sol_refresh_country_substitution', country)
        # Laborers' wine belongs only to intoxicants; supplied luxury drinks
        # must not dilute it. Mercury belongs only to medicine for laborers.
        expected = response(dict.fromkeys(CORE, 1) | {'wine': 2}, set(CORE), pop='laborers')
        self.assertAlmostEqual(country.variables['sol_sub_multiplier_wine'], expected['wine'])
        from gen_whole_group_baskets import groups_for_pop
        memberships = groups_for_pop('laborers')
        self.assertEqual([g for g, members in memberships.items() if 'mercury' in members], ['medicine'])
        for good in ('tea', 'coffee', 'cocoa', 'fine_cloth', 'incense'):
            self.assertNotIn('sol_sub_size_' + good, country.variables)

    @pytest.mark.slow
    def test_size_dead_zone_matches_native_scale_effective_and_unit_spending(self):
        rt, country, loc = self.fixture({'cloth': 1})
        # Execute the emitted per-good publication block on exact signed boundary
        # inputs, independent of floating-point group allocations in this fixture.
        refresh = rt.effects['sol_refresh_full_country_substitution']
        def writes(node, name):
            return node.key == 'set_variable' and any(n.key == 'name' and n.value == name for n in node.value)
        start = next(i for i, n in enumerate(refresh) if writes(n, 'sol_sub_size_cloth'))
        stop = next(i for i in range(start, len(refresh)) if refresh[i].key == 'remove_local_variable' and refresh[i].value == 'sol_sub_base_cloth')
        rt.maps[('sol_market_good_spending_nobles_cloth', id(loc.market))] = 10
        rt.sum_base_spending(loc.market)
        for magnitude in (.01999, .02, .02001):
            for sign in (-1, 1):
                with self.subTest(magnitude=magnitude, sign=sign):
                    rt.local_context['sol_sub_external_cloth'] = magnitude
                    country.variables.update(sol_sub_size_cloth=.4,
                                             sol_sub_multiplier_cloth=1+sign, sol_substitute_max_size=0)
                    rt.execute(refresh[start:stop], country)
                    size = sign*magnitude if magnitude >= .02 else 0
                    self.assertEqual('sol_sub_size_cloth' in country.variables, magnitude >= .02)
                    self.assertEqual(country.variables['sol_substitute_max_size'], abs(size))
                    self.assertEqual(country.variables['sol_good_effective_cloth'], magnitude + size)
                    for enabled in (False, True):
                        rt.enabled = enabled
                        self.assertEqual(rt.value('sol_substitute_cloth_scale', country), size)
                        self.assertEqual(rt.auto_strength('cloth', country), size)
                    rt.maps.pop(('sol_country_market_spending_owner', id(loc.market)), None)
                    spending = rt.measure_unit_spending(loc)
                    self.assertAlmostEqual(spending['nobles'], 10*(magnitude + size))

    @pytest.mark.slow
    def test_engel_targets_and_published_sizes_across_prices_and_shortages(self):
        # The current beta algorithm observes fixed-reference targets. The old
        # fixed-money/identity contract is recorded in test_sol_substitution_budget.
        for y, external, supplied in ((.25, 0, True), (1, 0, True), (3.5, 0, True),
                                       (12, 0, True), (2, -1, True), (2, 0, False)):
            with self.subTest(y=y, external=external, supplied=supplied):
                rt, country, loc = self.fixture(dict.fromkeys(CORE, 1), dict.fromkeys(CORE, external))
                rt.neutral_engel = False
                loc.variables['test_y'] = y
                loc.market.prices = {g: p*(.5 if i%2 else 1.7) for i, (g, p) in enumerate(rt.prices.items())}
                for good in CORE:
                    rt.maps['sol_market_consumes_'+good, id(loc.market)] = int(supplied)
                rt.refresh_factors(loc.market)
                rt.run('sol_refresh_country_substitution', country)
                for good in CORE:
                    base = 90*rt.quantities['sol_unit_consumption_nobles_'+good]*rt.prices[good]
                    target = country.variables['sol_engel_total_good_'+good]
                    multiplier = target/base if base and supplied else 1
                    self.assertAlmostEqual(country.variables['sol_sub_multiplier_'+good], multiplier)
                    raw = (multiplier-1)*(1+external)
                    delta = raw if abs(raw) >= .02 else 0
                    self.assertAlmostEqual(rt.auto_strength(good, country), delta)
                    self.assertAlmostEqual(country.variables['sol_good_effective_'+good], 1+external+delta)
                self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_location_spending_matches_country_adjusted_market_basket(self):
        rt, country, loc = self.fixture(dict.fromkeys(CORE, 1) | {'wine': 2})
        rt.run('sol_refresh_country_substitution', country)
        for good, price, quantities in self.rows:
            for pop in POPS:
                rt.maps[(f'sol_market_good_spending_{pop}_{good}', id(loc.market))] = quantities[pop] * price
        rt.sum_base_spending(loc.market)
        spending = rt.measure_unit_spending(loc)
        for pop in POPS:
            expected = sum(quantities[pop] * price * country.variables.get('sol_good_effective_' + good, 1)
                           for good, price, quantities in self.rows)
            self.assertAlmostEqual(spending[pop], expected)
        self.assertFalse(rt.local_context)

    def test_whole_group_invariants_for_generated_targets(self):
        target, _ = read_quantities(ROOT / 'data/target_demand.csv')
        table, _ = read_quantities(ROOT / 'data/demand_price_table.csv')
        validate_baskets(target)
        self.assertEqual(target, table)
        for name in ('stable', 'sol_standalone', 'sol_pp_compatibility_submod', 'sol_mnt_compatibility_submod'):
            if name == 'sol_pp_compatibility_submod':
                from gen_sol_pp_compat import _compat_good_rows
                validate_baskets({good: q for good, _, q in _compat_good_rows()}, removed_goods={'lumber'}, label=name)
                pp_runtime = render_country_runtime(_compat_good_rows(), removed_goods={'lumber'})
                self.assertNotIn('name = sol_sub_neutral_lumber', pp_runtime)
                self.assertNotIn('multiply = sol_unit_consumption_peasants_lumber', pp_runtime)
                continue
            values = next((ROOT / 'src' / name / 'in_game/common/script_values').glob('*market_unit_consumption_values.txt'))
            # Zero-consumption constants are intentionally omitted by codegen.
            q = {good: dict.fromkeys(POPS, 0.) for good in CORE}
            for node in parse(values.read_text(encoding='utf-8-sig')):
                key = node.key.removeprefix('REPLACE:')
                for pop in POPS:
                    prefix = f'sol_unit_consumption_{pop}_'
                    if key.startswith(prefix) and key[len(prefix):] in q:
                        q[key[len(prefix):]][pop] = float(next(n.value for n in node.value if n.key == 'value'))
            validate_baskets(q, removed_goods={'lumber'} if name == 'sol_pp_compatibility_submod' else (), label=name)

    def test_generator_rejects_partial_and_unsubscribed_demand(self):
        q = {good: dict(values) for good, _, values in self.rows}
        q['salt']['peasants'] = 0
        with self.assertRaisesRegex(ValueError, 'salt/peasants'):
            render_country_runtime([(good, price, q[good]) for good, price, _ in self.rows])
        q['salt']['peasants'] = .00002
        q['incense']['peasants'] = .00001
        with self.assertRaisesRegex(ValueError, 'outside subscribed groups'):
            validate_baskets(q)
        q['incense']['peasants'] = 0
        q['lumber']['peasants'] = 0
        with self.assertRaisesRegex(ValueError, 'lumber/peasants'):
            validate_baskets(q)
        q['lumber'] = dict.fromkeys(POPS, 0)
        validate_baskets(q, removed_goods={'lumber'})

    def test_subscription_table_rejects_invalid_cells(self):
        source = (ROOT / 'data/pop_group_baskets.csv').read_text(encoding='utf-8')
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'baskets.csv'
            for invalid in (source.replace('basic_clothing,1', 'basic_clothing,2'),
                            source + source.splitlines()[1] + '\n',
                            '\n'.join(source.splitlines()[:-1]) + '\n'):
                path.write_text(invalid, encoding='utf-8')
                with self.assertRaises(ValueError):
                    load_subscriptions(path)

    def test_mnt_tiny_members_survive_price_scaling(self):
        from gen_sol_mnt_compat import _compat_quantities, _load_sol_targets, _validate_demand_invariants, Block
        targets = _load_sol_targets()
        prices = {good: Decimal(1) for good in targets}
        blocks = {good: Block(good, 'default_market_price = 1000000', '', Path('fixture')) for good in targets}
        blocks['tools'] = Block('tools', 'default_market_price = 0.5', '', Path('fixture'))
        q = _compat_quantities(targets, prices, blocks)
        _validate_demand_invariants(targets, q, prices, blocks)
        validate_baskets(q)
        self.assertEqual(q['salt']['peasants'], Decimal('.00001'))
        self.assertEqual(q['tools']['laborers'], Decimal('.002'))

    def test_migration_rounding_preserves_small_budget_and_net_lattice(self):
        ideal = {'sugar': Decimal('.00025') / 9, 'salt': Decimal('.00025') / 12,
                 'olives': Decimal('.00025') / 3}
        prices = {'sugar': Decimal(3), 'salt': Decimal(4), 'olives': Decimal(1)}
        q, error = round_component(ideal, prices, Decimal('.00025'), dict.fromkeys(ideal, Decimal(0)))
        self.assertEqual(error, 0)
        self.assertEqual(q, {'sugar': Decimal('.00003'), 'salt': Decimal('.00002'), 'olives': Decimal('.00008')})
        q, _ = round_component({'masonry': Decimal('.00001')}, {'masonry': Decimal(1)},
                               Decimal('.00001'), {'masonry': Decimal('.000015')})
        self.assertEqual(q['masonry'], Decimal('.000015'))

    def test_contextual_goods_tooltips(self):
        from sol_goods_ui import render_goods_vbox
        location = render_goods_vbox(['cloth'], 'sol_market_consumes', 'Location.GetMarket.MakeScope', '')
        country = render_goods_vbox(['cloth'], 'gls_country_consumes', 'Player.MakeScope', '')
        self.assertIn("Location.GetOwner.MakeScope.ScriptValue('sol_substitute_cloth_display')", location)
        self.assertIn('tooltipwidget = { sol_l2_local_basic_clothing_cloth', location)
        self.assertIn('tooltipwidget = { sol_l2_hud_basic_clothing_cloth', country)
        cards = (ROOT / 'src/stable/in_game/gui/SOL_substitution_tooltips.gui').read_text('utf8')
        country_cards, local_cards = cards.split('type sol_l2_local_base =')
        self.assertIn("'sol_market_substitute_weight_cloth', Location.GetMarket.MakeScope", local_cards)
        self.assertNotIn('sol_market_substitute_weight', country_cards)
        self.assertIn("Player.MakeScope.ScriptValue('sol_substitute_cloth_display')", country)
        self.assertNotIn('sol_market_substitute_weight', country)
        self.assertNotIn('blockoverride \"sol_good_tooltip\"', location)

    @pytest.mark.slow
    def test_substitution_display_lifecycle(self):
        rt, country, loc = self.fixture({'cloth': .5, 'leather': 1})
        self.assertEqual(rt.value('sol_substitute_status_display', country), 1)
        self.assertEqual(rt.value('sol_substitute_cloth_display', country), 1)
        rt.run('sol_refresh_country_substitution', country)
        self.assertEqual(rt.value('sol_substitute_status_display', country), 2)
        self.assertEqual(rt.value('sol_substitute_cloth_display', country), country.variables['sol_sub_multiplier_cloth'])
        rt.enabled = False
        rt.run('sol_refresh_country_substitution', country)
        self.assertEqual(rt.value('sol_substitute_status_display', country), 0)
        self.assertEqual(rt.value('sol_substitute_cloth_display', country), 1)
        rt.enabled = True
        self.assertEqual(rt.value('sol_substitute_status_display', country), 1)

    def test_beta_group_weights_and_historical_fixed_budget_oracle(self):
        # The retired model preserves a 90/10 money budget; beta normalizes
        # against equal neutral group weights. Keep the two contracts explicit.
        from test_sol_substitution_budget import oracle
        neutral = dict.fromkeys(('a', 'b'), 1)
        historical = oracle({'g': ['a', 'b']}, {'a': 90, 'b': 10}, neutral, neutral,
                            {'a': .5, 'b': 1}, set(neutral))
        self.assertAlmostEqual(historical['a'], 10/11)
        self.assertAlmostEqual(historical['b'], 20/11)
        self.assertAlmostEqual(90*historical['a'] + 10*historical['b'], 100)
        d = response({'a': .5, 'b': 1}, {'a', 'b'}, {'g': ['a', 'b']}, {'g': 2})
        self.assertAlmostEqual(d['a'], 2/3)
        self.assertAlmostEqual(d['b'], 4/3)

    @pytest.mark.slow
    def test_interface_coverage_and_packaging(self):
        types = (ROOT / '.eu5-base/reference_game_files/game/main_menu/common/modifier_type_definitions/00_modifier_types.txt').read_text(encoding='utf-8-sig')
        for good in CORE: self.assertRegex(types, rf'(?m)^global_{good}_pop_demand\s*=')
        self.assertEqual(len(GROUPS), 20)
        self.assertEqual(sum(len(m) for m in GROUPS.values()), 67)
        for target in ('stable', 'sol_standalone'):
            path = ROOT / 'src' / target / 'in_game/common/scripted_effects/C_SOL_substitution.txt'
            self.assertTrue(path.read_bytes().startswith(b'\xef\xbb\xbf'))
            source = path.read_text(encoding='utf-8-sig')
            effects = {n.key for n in parse(source)}
            self.assertIn('sol_compute_substitute_unit_spending', effects)
            self.assertIn('sol_clear_country_substitution', effects)
            self.assertIn('sol_refresh_substitution_hud_goods', effects)
            self.assertIn('sol_clear_substitution_hud_goods', effects)
            for obsolete in ('add_country_modifier', 'remove_country_modifier',
                             'country_modifier_strength', 'sol_apply_country_substitution',
                             'sol_check_substitution_snapshot'):
                self.assertNotIn(obsolete, source)
            self.assertFalse((ROOT / 'src' / target / 'main_menu/common/static_modifiers/SOL_substitute_global_modifiers.txt').exists())
            auto_path = ROOT / 'src' / target / 'in_game/common/auto_modifiers/SOL_substitute_global_modifiers.txt'
            self.assertEqual(auto_path.read_text(encoding='utf-8-sig'), render_modifiers())
            self.assertEqual(len(parse(render_modifiers())), len(CORE))
            for language in ('english', 'simp_chinese'):
                loc_path = ROOT / 'src' / target / 'main_menu/localization' / language / f'SOL_substitution_modifiers_l_{language}.yml'
                self.assertTrue(loc_path.read_bytes().startswith(b'\xef\xbb\xbf'))
                localization = loc_path.read_text(encoding='utf-8-sig')
                keys = re.findall(r'^ ([A-Za-z0-9_]+):', localization, re.MULTILINE)
                expected = {f'AUTO_MODIFIER_{kind}_sol_substitute_{good}'
                            for kind in ('NAME', 'DESC') for good in CORE}
                expected.update(HUD_ICON_PREFIX + good for good in CORE)
                expected.update(f'SOL_LSHUD_GOOD_SLOT_{slot}' for slot in range(1, 7))
                self.assertEqual(set(keys), expected)
                self.assertEqual(len(keys), len(expected))
                for line in localization.splitlines()[1:]:
                    self.assertRegex(line, r'^ [A-Za-z0-9_]+: "[^"\r\n]+"$')
        pp = (ROOT / 'src/sol_pp_compatibility_submod/in_game/common/scripted_effects/zz_A_SOL_economy_effects.txt').read_text(encoding='utf-8-sig')
        refresh = next(n for n in parse(pp) if n.key == 'REPLACE:sol_refresh_full_country_substitution')
        body = repr(refresh.value)
        self.assertNotIn('sol_sub_neutral_lumber', body)
        self.assertNotIn('sol_sub_multiplier_victuals', pp)
        # Compatibility targets can embed a complete generated country runtime.
        # Reject stale copies even when the base targets already use auto caches.
        for path in (ROOT / 'src').glob('*/in_game/common/scripted_effects/*.txt'):
            source = path.read_text(encoding='utf-8-sig')
            self.assertNotRegex(source, r'(?:add|remove)_country_modifier[^\n]*\bsol_substitute_', str(path))
            self.assertNotIn('sol_apply_country_substitution', source, str(path))
            self.assertNotIn('sol_check_substitution_snapshot', source, str(path))


if __name__ == '__main__':
    unittest.main()
