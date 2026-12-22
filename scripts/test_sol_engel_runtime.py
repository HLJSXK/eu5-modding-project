"""Execute emitted Engel effects against independent budget and UI-cost oracles."""
import math
import re
import subprocess
import sys
import unittest
from collections import Counter
from decimal import Decimal, ROUND_DOWN
from pathlib import Path
from itertools import product

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from gen_sol_chain import TARGET_NAMES
from gen_market_unit_consumption import _load_good_rows
from gen_whole_group_baskets import GROUPS, SUBSCRIBED, POPS
from sol_country_scratch import PANEL_FIELDS, RETIRED, RETIRED_EXTERNAL_GOODS, SOLVER_SCRATCH
from sol_engel_runtime import ACTIVE_POOLS, R51_LOCATION_VARS, RETIRED_LOCATION_VARS, BREAKPOINTS, POOLS, PP_UI_FIELDS, CLASSES, GROUP_CLASS, coefficients, pool, fmt
from test_sol_substitution import Runtime, Scope, parse
from test_sol_substitution_budget import oracle

ROOT=Path(__file__).resolve().parent.parent
POINTS = tuple(map(float, BREAKPOINTS))

class EngelRuntime(Runtime):
    def __init__(self, rows=None, *, base='stable'):
        super().__init__(rows or _load_good_rows(),engel=True)
        self.calls=Counter()
        common = ROOT / 'src' / base / 'in_game/common'
        pop_values = common / 'script_values/SOL_pop_values.txt'
        self.script_values.update({n.key: n.value for n in parse(pop_values.read_text(encoding='utf-8-sig'))})
        economy={n.key:n.value for n in parse((common/'scripted_effects/A_SOL_economy_effects.txt').read_text(encoding='utf-8-sig'))}
        self.effects['sol_prepare_location_funds']=economy['sol_prepare_location_funds']
        self.effects['sol_compute_location_pop_demand']=economy['sol_compute_location_pop_demand']
        self.effects['sol_compute_location_living_standard']=[]
        for name in ('sol_solve_country_pop_demand','sol_solve_country_pop_demand_raw_only','sol_solve_country_pop_demand_solver',
                     'sol_prepare_single_market_spending', 'sol_prepare_microstate_market_spending'):
            self.effects[name]=economy[name]
        # This fixture supplies total income explicitly; trade accounting has its own suite.
        for name in ('sol_ls_reset_country_living_standard','sol_ls_accumulate_country_living_standard','sol_ls_finalize_country_living_standard','sol_ls_finalize_country_living_standard_yoy','gls_compute_savings_pressure','sol_oos_trace_country','sol_prepare_country_trade_income'):
            self.effects[name]=[]
        self.effects["sol_compute_location_trade_income"] = economy["sol_compute_location_trade_income"]

    def run(self,effect,scope):
        self.calls[effect]+=1
        super().run(effect,scope)

    def test(self,node,scope):
        if node.key == "owner" and isinstance(node.value,list):
            return scope.owner is not None and self.condition(node.value,scope.owner)
        return super().test(node,scope)

    def value(self,node,scope,initial=0.):
        if isinstance(node,str):
            # Inject the fixture income through trade with a zero wealth/tax base.
            if node in ('location_potential_tax_base', 'location_tax_base', 'modifier:local_peasant_enfranchisment',
                        'owner.modifier:global_peasant_enfranchisment', 'modifier:global_peasant_enfranchisment') or node.startswith(('owner.estate_tax_percentage:', 'estate_tax_percentage:')):
                return 0.
            if node.startswith('owner.'):
                return self.value(node[6:],scope.owner)
            for estate in POOLS:
                if node==f'local_sol_trade_income_{estate}': return scope.variables.get('input_'+estate,0.)
                if node==f'local_sol_{estate}_building_maintenance': return scope.variables.get('maintenance_'+estate,0.)
        return super().value(node,scope,initial)


def independent_classes(rows,groups,subs,pop):
    result=[0.,0.,0.]
    for good,price,q in rows:
        eligible=[g for g in subs[pop] if good in groups[g]]
        for group in eligible:
            result[CLASSES.index(GROUP_CLASS[group])]+=round(q[pop],5)*price/len(eligible)
    return result


def pool_classes(rows, groups, subs, estate):
    amounts = [independent_classes(rows, groups, subs, p) for p in POPS if pool(p) == estate]
    return [sum(values) for values in zip(*amounts)]


def segment_index(x):
    return sum(x >= knot for knot in POINTS[1:-1])


def independent_factors(amounts,x):
    # Interpolate absolute spending nodes, then divide by each class baseline.
    index = segment_index(x)
    x0, x1 = POINTS[index:index+2]
    def amounts_at(y):
        weights=[a*y**p for a,p in zip(amounts,(.5,1.,1.5))]
        return [sum(amounts)*y*w/sum(weights) if sum(weights) else 0 for w in weights]
    low, high = amounts_at(x0), amounts_at(x1)
    fraction = (x - x0) / (x1 - x0)
    return [(a+(b-a)*fraction)/base if base else 0 for a,b,base in zip(low,high,amounts)]


class EngelTests(unittest.TestCase):
    def fixture(self,scale=1.,y=1.37):
        rt=EngelRuntime()
        weights={g:1. for g in rt.prices}
        m=rt.market(weights)
        m.prices={g:p*(1+.1*(i%3)) for i,(g,p) in enumerate(rt.prices.items())}
        for pop in POPS:
            for good,price in m.prices.items():
                rt.maps[(f'sol_market_good_spending_{pop}_{good}',id(m))]=rt.quantities[f'sol_unit_consumption_{pop}_{good}']*min(price,rt.prices[good])
        rt.sum_base_spending(m)
        country=Scope('country')
        pops={'nobles':2*scale,'clergy':3*scale,'burghers':4*scale,'laborers':5*scale,'peasants':7*scale,'soldiers':2*scale}
        loc=Scope('location',owner=country,market=m,pops=pops)
        for estate in POOLS:
            base = sum(
                float(fmt(sum(rt.quantities[f'sol_unit_consumption_{pop}_{good}'] * price
                              for good, price in rt.prices.items()))) * pops.get(pop, 0)
                for pop in POPS if pool(pop) == estate
            )
            loc.variables['input_'+estate]=base*y
        country.locations=[loc]
        return rt,country,loc,m

    @pytest.mark.slow
    def test_retired_location_scratch_in_all_deploy_files(self):
        names = set(R51_LOCATION_VARS)
        expected = {
            'sol_location_savings_pressure_adjustment', 'sol_location_liquid_funds_multiplier', 'sol_location_total_income',
            *(f'sol_location_{pool}_{field}' for pool in POOLS for field in ('income', 'net_income')),
            *(f'sol_unit_spending_{pop}' for pop in POPS),
            *(f'sol_location_{pop}_base_spending' for pop in ('peasants', 'laborers', 'soldiers', 'lower')),
            *(f'sol_engel_{pool}_{field}' for pool in POOLS for field in ('basket', 'y', 'fraction', 'segment')),
        }
        self.assertEqual(names, expected)
        token = re.compile(r'\b(?:' + '|'.join(sorted(names)) + r')\b')
        segment_getter = re.compile(r'\bsol_engel_(?:' + '|'.join(POOLS) + r')_segment_display\b')
        for target in ('stable', 'sol_standalone', 'sol_pp_compatibility_submod',
                       'sol_mnt_compatibility_submod', 'sol_jtg_compatibility_submod'):
            for path in (ROOT/'src'/target).rglob('*'):
                if path.suffix not in ('.txt', '.gui', '.yml'):
                    continue
                source = path.read_text(encoding='utf-8-sig')
                self.assertIsNone(segment_getter.search(source), path)
                if not token.search(source):
                    continue
                self.assertEqual(path.parent.name, 'scripted_effects', path)
                for effect in parse(source):
                    name = effect.key.removeprefix('REPLACE:')
                    if name == 'sol_engel_prepare_location':
                        self.assertNotRegex(str(effect.value), r'sol_engel_\w+_segment\b')
                    if name == 'sol_retire_location_scratch':
                        for estate in POOLS:
                            self.assertIn(f'remove_variable = sol_engel_{estate}_segment', source)
                    local_writes, local_reads = set(), set()
                    def audit(nodes, parents=()):
                        for node in nodes:
                            if node.is_block():
                                if node.key in ('set_variable', 'change_variable', 'set_local_variable', 'change_local_variable'):
                                    field = next(n.value for n in node.value if n.key == 'name')
                                    if field in names:
                                        self.assertIn(node.key, ('set_local_variable', 'change_local_variable'), (path, field))
                                        self.assertTrue(set(parents) <= {'if', 'else', 'else_if'}, (name, parents))
                                        local_writes.add(field)
                                audit(node.value, (*parents, node.key))
                            for text in (node.key, node.value):
                                if isinstance(text, str) and (match := token.search(text)):
                                    field = match[0]
                                    if text == 'local_var:' + field:
                                        local_reads.add(field)
                                        self.assertFalse(any(p in ('market', 'owner', 'prev') or
                                                             p.startswith(('scope:', 'var:')) for p in parents))
                                    else:
                                        self.assertIn(node.key, ('name', 'remove_variable', 'remove_local_variable', 'has_variable'),
                                                      (path.name, name, text))
                                        if node.key == 'has_variable':
                                            self.assertTrue(name == 'sol_retire_location_scratch' or
                                                (name, field) == ('sol_pp_prepare_location', 'sol_engel_nobles_y'))
                    audit(effect.value)
                    clean = {n.value for n in effect.value if n.key == 'remove_local_variable'}
                    self.assertLessEqual(local_reads, local_writes, (path, name))
                    self.assertEqual(local_writes, clean & names, (path, name))

    @pytest.mark.slow
    def test_retired_getters_and_returned_score_lifetimes(self):
        names = {f"local_sol_{pool}_estate_buildings" for pool in POOLS}
        names.add("sol_engel_total_segment_display")
        pattern = re.compile(r"\b(?:" + "|".join(sorted(names)) + r")\b")
        for path in (ROOT / "src").rglob("*"):
            if path.suffix in (".txt", ".gui", ".yml"):
                self.assertIsNone(pattern.search(path.read_text(encoding="utf-8-sig")), path)
        for target in ("stable", "sol_standalone"):
            path = ROOT / "src" / target / "in_game/common/scripted_effects/A_SOL_economy_effects.txt"
            source = path.read_text(encoding="utf-8-sig")
            bodies = dict(re.findall(r"(?ms)^(\w+) = \{(.*?)^\}", source))
            helper = "sol_location_prepare_demand_class_scores"
            self.assertNotIn("@validate_local_variable_cleanup", bodies[helper])
            callers = {name for name, body in bodies.items() if helper + " = yes" in body}
            self.assertEqual(callers, {"sol_location_prepare_demand_confidence", "sol_location_assign_demand_class"})
            for name in callers:
                self.assertIn("@validate_local_variable_cleanup", bodies[name])
                for basis in ("nobles", "clergy", "burghers", "lower"):
                    self.assertIn("remove_local_variable = sol_location_demand_score_" + basis, bodies[name])

    def test_round_52_migration_inventory(self):
        bases = ('nobles', 'clergy', 'burghers', 'lower')
        expected = {
            *(f'sol_location_estate_buildings_{estate}' for estate in POOLS),
            *(f'sol_pp_{estate}_funds' for estate in POOLS),
            *(f'sol_location_{estate}_sol_total' for estate in POOLS),
            *(f'sol_location_share_{basis}' for basis in bases),
            *(f'sol_location_demand_score_{basis}' for basis in bases),
            *(f'sol_location_demand_{field}' for field in (
                'structural_best_score', 'structural_second_score', 'class_score',
                'class_score_candidate', 'class_penalty_candidate', 'class', 'class_confidence')),
            'sol_location_sol_total', 'sol_location_trade_weight', 'sol_location_baseline_total_spending',
        }
        self.assertEqual(set(RETIRED_LOCATION_VARS) - set(R51_LOCATION_VARS), expected)

    @pytest.mark.slow
    def test_scratch_migration_self_extinguishes_and_preserves_legacy_pp_guard(self):
        rt, country, loc, _ = self.fixture()
        # Every single-field partial save must extinguish, including middle fields.
        for name in RETIRED_LOCATION_VARS:
            loc.variables = {name: 42, 'keep': 7}
            rt.run('sol_retire_location_scratch', loc)
            self.assertEqual(loc.variables, {'keep': 7, 'sol_engel_local_goods_retired_v2': 2}, name)
            before = rt.operations.copy()
            rt.run('sol_retire_location_scratch', loc)
            self.assertEqual(rt.operations, before)
        snapshots = []
        for legacy in (False, True):
            active, owner, site, _ = self.fixture()
            if legacy:
                site.variables.update(dict.fromkeys(RETIRED_LOCATION_VARS, 999))
            active.run('sol_solve_country_pop_demand', owner)
            self.assertFalse(set(RETIRED_LOCATION_VARS).intersection(site.variables))
            snapshots.append(site.variables)
        self.assertEqual(*snapshots)
        # A marketless old save with only nobles_y identifying its stale Engel state.
        loc.market = None
        loc.variables = dict(sol_engel_nobles_y=1, sol_engel_factor_nobles_need=2)
        rt.run('sol_compute_location_pop_demand', loc)
        self.assertNotIn('sol_engel_factor_nobles_need', loc.variables)
        self.assertFalse(set(RETIRED_LOCATION_VARS).intersection(loc.variables))
        self.assertFalse(rt.local_context)
        for master, active in ((True, 'sol_engel_locations_prepared'), (False, 'sol_pp_locations_prepared')):
            rt.master = master
            country.variables = {active: 1}
            loc.variables = dict.fromkeys(RETIRED_LOCATION_VARS, 17)
            rt.run('sol_clear_country_substitution', country)
            self.assertFalse(set(RETIRED_LOCATION_VARS).intersection(loc.variables))

    @pytest.mark.slow
    def test_v1_partial_goods_upgrade_and_warm_probe_order(self):
        rt, _, loc, _ = self.fixture()
        loc.market = None
        loc.variables = {"sol_engel_local_goods_retired_v2": 1, "sol_engel_total_good_wheat": 8,
                         "sol_engel_clergy_good_jade": 2, "sol_location_total_income": 7,
                         "sol_engel_nobles_y": 1, "sol_engel_factor_nobles_need": 2}
        rt.run("sol_compute_location_pop_demand", loc)
        self.assertEqual(loc.variables["sol_engel_local_goods_retired_v2"], 2)
        for key in ("sol_engel_total_good_wheat", "sol_engel_clergy_good_jade", "sol_location_total_income",
                    "sol_engel_nobles_y", "sol_engel_factor_nobles_need"):
            self.assertNotIn(key, loc.variables)
        probes = []
        test = rt.test
        def count_probe(node, scope):
            if node.key == "has_variable":
                probes.append(node.value)
            return test(node, scope)
        rt.test = count_probe
        rt.run("sol_retire_location_scratch", loc)
        self.assertEqual(probes, ["sol_engel_local_goods_retired_v2"])

    def test_curve_oracle_and_tail(self):
        rows=_load_good_rows()
        tables=coefficients(rows,GROUPS,SUBSCRIBED)
        samples = sorted(set(POINTS) | {i*.125 for i in range(241)})
        self.assertEqual(set(tables), set(ACTIVE_POOLS))
        for pop in ACTIVE_POOLS:
            classes=pool_classes(rows,GROUPS,SUBSCRIBED,pop)
            previous=None
            for x in samples:
                segment = segment_index(x)
                got=[a*x+b for a,b in tables[pop][segment]]
                expected=independent_factors(classes,x)
                for a,b in zip(got,expected): self.assertAlmostEqual(a,b,places=10)
                spending=[a*b for a,b in zip(got,classes)]
                self.assertAlmostEqual(sum(spending),sum(classes)*x,places=9)
                if previous:
                    for a,b in zip(spending,previous): self.assertGreater(a,b)
                previous=spending

    @pytest.mark.slow
    def test_emitted_segment_lookup_at_knots_and_tail(self):
        rt, _, loc, _ = self.fixture()
        # A unit basket makes the funds ratio equal to each exact test input.
        rt.effects['sol_prepare_location_funds'] = []
        loc.variables['sol_pp_ready'] = 1
        for estate in POOLS:
            loc.variables[f'sol_pp_{estate}_basket'] = 1
        # Count executed y comparisons so a second dispatch or a linear scan
        # cannot satisfy the same numerical knot assertions.
        probes = Counter()
        observed = {}
        run = rt.run
        def observe(effect, scope):
            if effect == 'sol_engel_prepare_budget_location':
                observed.update(rt.local_context)
            run(effect, scope)
        rt.run = observe
        test = rt.test
        def count(node, scope):
            if node.key.startswith('local_var:sol_engel_') and node.key.endswith('_y') and node.op == '<':
                probes[node.key] += 1
            return test(node, scope)
        rt.test = count
        cases = [(x, 0) for x in POINTS[:-1]]
        cases += [(0.25, 0.5), (10, 1), (12.4, 2)]
        for y, fraction in cases:
            with self.subTest(y=y):
                for estate in POOLS:
                    loc.variables[f'sol_location_{estate}_liquid_funds'] = y
                probes.clear()
                rt.run('sol_engel_prepare_location', loc)
                self.assertEqual(probes, {f'local_var:sol_engel_{e}_y': 4 for e in ACTIVE_POOLS})
                if y == 1:
                    for e in ACTIVE_POOLS:
                        for c in CLASSES:
                            self.assertEqual(loc.variables[f'sol_engel_factor_{e}_{c}'], 1)
                self.assertFalse(rt.local_context)
                self.assertFalse(set(RETIRED_LOCATION_VARS).intersection(loc.variables))
                self.assertFalse(any(key.endswith('_segment') for key in observed))
                for estate in ACTIVE_POOLS:
                    self.assertAlmostEqual(observed[f'sol_engel_{estate}_fraction'], fraction)

    @pytest.mark.slow
    def test_emitted_fixed_point_endpoints_are_continuous(self):
        rt=EngelRuntime()
        segments={}
        def visit(nodes):
            for n in nodes:
                if n.key=='set_variable':
                    fields={x.key:x.value for x in n.value}
                    name=fields['name']
                    value=fields['value']
                    if name.startswith('sol_engel_factor_') and isinstance(value,list):
                        ops={x.key:x.value for x in value}
                        segments.setdefault(name,[]).append((Decimal(ops['multiply']),Decimal(ops['add'])))
                if isinstance(n.value,list): visit(n.value)
        visit(rt.effects['sol_engel_prepare_location'])
        trunc=lambda v:v.quantize(Decimal('.00001'),rounding=ROUND_DOWN)
        for name,pieces in segments.items():
            self.assertEqual(len(pieces),16,name)
            previous=Decimal(0)
            for index,(delta,start) in enumerate(pieces):
                if index: self.assertEqual(start,previous,name)
                self.assertGreaterEqual(delta,0)
                # Execute the emitted multiply/add with five-decimal truncation.
                previous=trunc(trunc(Decimal(1)*delta)+start)
                self.assertEqual(trunc(trunc(Decimal(0)*delta)+start),start)

    @pytest.mark.slow
    def test_shared_pool_full_price_and_funds_once(self):
        rt,c,l,m=self.fixture()
        rt.run('sol_refresh_country_substitution',c)
        self.assertEqual(rt.calls['sol_prepare_location_funds'],1)
        self.assertAlmostEqual(rt.value('sol_engel_commoners_y_display', l),1.37)
        expected=independent_factors(pool_classes(_load_good_rows(),GROUPS,SUBSCRIBED,'commoners'),1.37)
        for category, factor in zip(CLASSES, expected):
            self.assertAlmostEqual(l.variables[f'sol_engel_factor_commoners_{category}'],factor,delta=3e-5)
        self.assertEqual(sum(k.startswith('sol_engel_factor_') for k in l.variables), 12)
        self.assertEqual(POINTS[9:11], (1.35, 1.8))
        self.assertEqual(segment_index(1.37)+1, 10)
        self.assertNotIn('sol_engel_commoners_segment', l.variables)
        rt.run('sol_compute_location_pop_demand',l)
        self.assertEqual(rt.calls['sol_prepare_location_funds'],1)
        self.assertNotIn('sol_engel_tribesmen_basket', l.variables)

    def finalize(self, rt, country):
        # The standalone finalizer has no preceding country budget begin/accumulation.
        if not country.human:
            rt.run('sol_engel_finalize_country',country)
            return
        rt.run('sol_pp_reset_country',country)
        for loc in country.locations:
            if loc.market is not None and 'sol_pp_ready' in loc.variables:
                rt.run('sol_pp_accumulate_country',loc)
        rt.run('sol_pp_finalize_display',country)
        rt.run('sol_engel_finalize_country',country)

    @pytest.mark.slow
    def test_budget_and_exact_targets_are_distinct_and_scale_independent(self):
        rt,c,l,m=self.fixture();rt.run('sol_refresh_country_substitution',c)
        targets={g:c.variables['sol_engel_total_good_'+g] for g in rt.prices}
        for g in rt.prices:
            # Targets observe beta's fixed reference-price basis.
            base=sum(rt.quantities[f'sol_unit_consumption_{p}_{g}']*l.pops.get(p,0)*rt.prices[g] for p in POPS)
            self.assertAlmostEqual(targets[g],base*c.variables['sol_sub_multiplier_'+g])
            self.assertAlmostEqual(sum(c.variables.get(f'sol_engel_{e}_good_{g}', 0) for e in POOLS),targets[g])
        l.variables['sol_location_final_demand_scale']=.75;self.finalize(rt,c)
        for estate in POOLS:
            budget=c.variables[f'sol_engel_{estate}_sum'];local=rt.value(f'sol_engel_{estate}_sum_display',l)
            self.assertAlmostEqual(budget,local)
            self.assertAlmostEqual(sum(rt.value(f'sol_engel_{estate}_{x}_display',l) for x in CLASSES),local)
            expected=l.variables[f'sol_location_{estate}_liquid_funds'] if l.variables[f'sol_pp_{estate}_basket']>0 else 0
            self.assertAlmostEqual(local,expected)
        self.assertAlmostEqual(c.variables['sol_engel_total_sum'],sum(c.variables[f'sol_engel_{e}_sum'] for e in POOLS))
        for estate in (*POOLS,'total'):
            costs=[c.variables.get(f'sol_engel_{estate}_good_{g}', 0) for g in rt.prices]
            self.assertAlmostEqual(sum(costs),c.variables.get(f'sol_engel_{estate}_allocated_sum', 0))
            self.assertAlmostEqual(max(costs),c.variables.get(f'sol_engel_{estate}_max_good', 0))
        self.assertFalse(any('_good_' in k or k.endswith('_max_good') for k in l.variables if k.startswith('sol_engel_')))
        wheat=c.variables['sol_engel_commoners_good_wheat']
        self.assertAlmostEqual(rt.value('sol_engel_commoners_good_wheat_share_display',c),wheat/c.variables['sol_engel_commoners_allocated_sum'])
        self.assertAlmostEqual(rt.value('sol_engel_commoners_good_wheat_bar_display',c),wheat/c.variables['sol_engel_commoners_max_good'])
        before=dict(c.variables);l.variables['sol_location_final_demand_scale']=17;self.finalize(rt,c)
        for key,value in before.items():
            if key.startswith('sol_engel_'):self.assertAlmostEqual(c.variables[key],value)
        self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_zero_funds_zero_reference_missing_market_and_disabled(self):
        rt,c,l,m=self.fixture(y=0);rt.run('sol_refresh_country_substitution',c);self.finalize(rt,c)
        self.assertEqual(rt.value('sol_engel_ready_display',l),1)
        self.assertGreater(rt.value('sol_engel_nobles_basket_display', l),0)
        self.assertEqual(rt.value('sol_engel_nobles_sum_display',l),0)
        self.assertNotIn('sol_engel_tribesmen_basket', l.variables)
        self.assertEqual(rt.value('sol_engel_tribesmen_sum_display',l),0)
        self.assertEqual(c.variables['sol_engel_total_allocated_sum'],0)
        rt.enabled=False;rt.run('sol_refresh_country_substitution',c)
        for scope in (c,l):
            self.assertEqual(rt.value('sol_engel_ready_display',scope),0)
            self.assertEqual(rt.value('sol_engel_target_goods_ready_display',scope),0)
        rt.enabled=True;l.market=None;rt.run('sol_refresh_country_substitution',c);self.finalize(rt,c)
        self.assertEqual(rt.value('sol_engel_ready_display',l),0)
        self.assertEqual(c.variables['sol_engel_total_sum'],0)
        c.locations=[];rt.run('sol_clear_country_substitution',c)
        self.assertNotIn('sol_engel_target_goods_v2_ready',c.variables)

    @pytest.mark.slow
    def test_missing_supply_and_country_isolation(self):
        rt,c,l,m=self.fixture();l.pops={'nobles':5}
        # The budget display stays populated when no goods can be allocated.
        for g in rt.prices:rt.maps[('sol_market_consumes_'+g,id(m))]=0
        rt.refresh_factors(m)
        rt.run('sol_refresh_country_substitution',c);self.finalize(rt,c)
        self.assertEqual(c.variables['sol_engel_total_allocated_sum'],0)
        self.assertGreater(c.variables['sol_engel_total_sum'],0)
        before=dict(c.variables)
        other=Scope('country');loc2=Scope('location',owner=other,market=m,pops={'nobles':8});loc2.variables['input_nobles']=500;other.locations=[loc2]
        rt.run('sol_refresh_country_substitution',other);self.finalize(rt,other)
        self.assertEqual(c.variables,before)
        self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_schema_guards_and_one_time_local_goods_retirement(self):
        rt,c,l,m=self.fixture()
        for scope in (c,l):scope.variables.update(sol_engel_ready=1,sol_engel_nobles_sum=999,sol_engel_nobles_good_wheat=999,sol_engel_nobles_max_good=999)
        self.assertEqual(rt.value('sol_engel_nobles_sum_display',c),0)
        self.assertEqual(rt.value('sol_engel_nobles_good_wheat_display',c),0)
        rt.run('sol_refresh_country_substitution',c);self.finalize(rt,c)
        self.assertNotIn('sol_engel_nobles_good_wheat',l.variables)
        self.assertNotIn('sol_engel_nobles_max_good',l.variables)
        self.assertEqual(l.variables['sol_engel_local_goods_retired_v2'],2)
        before=rt.operations['remove_variable'];rt.run('sol_engel_retire_location_goods',l)
        self.assertEqual(rt.operations['remove_variable'],before)
        rt.run('sol_clear_country_substitution',c);before=rt.operations['remove_variable'];rt.run('sol_clear_country_substitution',c)
        self.assertLess(rt.operations['remove_variable']-before,100)

    @pytest.mark.slow
    def test_tiny_budget_residual_and_first_segment_underflow(self):
        rt,c,l,m=self.fixture();rt.run('sol_refresh_country_substitution',c)
        for p in ACTIVE_POOLS:
            for category in CLASSES:l.variables[f'sol_engel_factor_{p}_{category}']=0
        l.variables['sol_location_nobles_liquid_funds']=.00001
        rt.run('sol_engel_prepare_budget_location',l)
        amounts=[rt.value('sol_engel_nobles_'+x+'_display',l) for x in CLASSES]
        classes = independent_classes(_load_good_rows(), GROUPS, SUBSCRIBED, 'nobles')
        factors = independent_factors(classes, POINTS[1])
        weights = [cost * factor for cost, factor in zip(classes, factors)]
        for amount, weight in zip(amounts, weights):
            self.assertAlmostEqual(amount, .00001 * weight / sum(weights), places=12)
        self.assertTrue(all(a>=0 for a in amounts));self.assertAlmostEqual(sum(amounts),.00001,places=15)
        self.assertEqual(rt.value('sol_engel_nobles_sum_display',l),.00001)

    @pytest.mark.slow
    def test_fixed_point_low_population_and_low_reference_budget(self):
        from sol_engel_runtime import budget_target_effects, render_budget_weights
        class FixedBudgetRuntime(EngelRuntime):
            quantize_budget=False
            def value(self,node,scope,initial=0.):
                if not self.quantize_budget or not isinstance(node,list):return super().value(node,scope,initial)
                v=initial
                matched=False
                for op in node:
                    if op.key in ('if','else_if'):
                        if op.key=='if':matched=False
                        limit=next((n.value for n in op.value if n.key=='limit'),[])
                        if not matched and self.condition(limit,scope):
                            matched=True
                            v=self.value([n for n in op.value if n.key!='limit'],scope,v)
                        continue
                    rhs=self.value(op.value,scope)
                    if op.key=='value':v=rhs
                    elif op.key=='add':v+=rhs
                    elif op.key=='subtract':v-=rhs
                    elif op.key=='multiply':v*=rhs
                    elif op.key=='divide':v/=rhs
                    elif op.key=='min':v=max(v,rhs)
                    elif op.key=='max':v=min(v,rhs)
                    else:raise AssertionError(op.key)
                    v=float(Decimal(str(v)).quantize(Decimal('.00001'),rounding=ROUND_DOWN))
                return v
        for low_reference in (False,True):
            rt=FixedBudgetRuntime();c=Scope('country');l=Scope('location',owner=c,market=rt.market(dict.fromkeys(rt.prices,1)),pops={'nobles':1 if low_reference else .00001})
            for e in (*POOLS,'total'):
                l.variables['sol_location_'+e+'_liquid_funds']=0;l.variables['sol_pp_'+e+'_basket']=0
            l.variables.update(sol_pp_ready=1,sol_location_nobles_liquid_funds=.00001,sol_pp_nobles_basket=.00001)
            for p0 in ACTIVE_POOLS:
                for category in CLASSES:l.variables[f'sol_engel_factor_{p0}_{category}']=0
            if low_reference:
                rows=[('wheat',1.,{p0:(.00001 if p0=='nobles' else 0.) for p0 in POPS})]
                groups={'staple':['wheat']};subs={p0:(['staple'] if p0=='nobles' else []) for p0 in POPS}
                rt.effects.update({n.key:n.value for n in parse('\n'.join(budget_target_effects(rows)))})
                rt.script_values.update({n.key:n.value for n in parse(render_budget_weights(rows,groups,subs))})
            rt.quantize_budget=True;rt.run('sol_engel_prepare_budget_location',l)
            amounts=[rt.value('sol_engel_local_nobles_'+category,l) for category in CLASSES]
            self.assertTrue(all(v>=0 for v in amounts));self.assertEqual(sum(amounts),.00001)
            self.assertEqual(rt.value('sol_engel_local_nobles_sum',l),.00001)

    def assert_sorted_goods(self, rt, country):
        for estate in (*POOLS,'total'):
            name=f'sol_engel_{estate}_goods_amounts'
            entries=country.lists.get(f'sol_engel_{estate}_goods_order',[])
            bucket=rt.scoped_maps.get((id(country),name),{})
            self.assertTrue(all(item.kind=='goods' for item in entries))
            self.assertEqual(set(entries),set(bucket))
            actual=[bucket[item] for item in entries]
            self.assertEqual(actual,sorted(actual,reverse=True))
            self.assertTrue(all(v>0 for v in actual))
            expected={g:country.variables[f'sol_engel_{estate}_good_{g}'] for g in rt.prices if country.variables.get(f'sol_engel_{estate}_good_{g}',0)>0}
            self.assertEqual({item.identity:bucket[item] for item in entries},expected)
            for family,denominator in (('shares','allocated_sum'),('bars','max_good')):
                ratios=rt.scoped_maps.get((id(country),f'sol_engel_{estate}_goods_{family}'),{})
                self.assertEqual(set(ratios),set(entries))
                for item in entries:
                    self.assertAlmostEqual(ratios[item],bucket[item]/country.variables[f'sol_engel_{estate}_{denominator}'])

    @pytest.mark.slow
    def test_inline_variable_map_math_is_rejected(self):
        rt,c,l,m=self.fixture()
        for command in ('add_to_variable_map','add_to_global_variable_map'):
            with self.assertRaisesRegex(AssertionError,'must be scalar'):
                rt.execute(parse(command+' = { name = unsafe key = goods:wheat value = { value = 1 divide = 2 } }'),c)

    @pytest.mark.slow
    def test_display_ratio_schema_and_orphan_maps_cleanup(self):
        rt,c,l,m=self.fixture();rt.run('sol_solve_country_pop_demand',c)
        schema=c.variables.pop('sol_engel_goods_ui_schema')
        self.assertEqual(rt.value('sol_engel_target_goods_ready_display',c),0)
        c.variables['sol_engel_goods_ui_schema']=schema+1
        self.assertEqual(rt.value('sol_engel_target_goods_ready_display',c),0)
        c.variables['sol_engel_goods_ui_schema']=schema
        self.assertEqual(rt.value('sol_engel_target_goods_ready_display',c),1)
        for scope in (c,l):
            saved=scope.variables.pop('sol_engel_ui_schema')
            self.assertEqual(rt.value('sol_engel_ready_display',scope),0)
            self.assertEqual(rt.value('sol_engel_nobles_need_share_display',scope),0)
            scope.variables['sol_engel_ui_schema']=saved
        # A partial state containing only a nonempty new map still clears once.
        rt.run('sol_engel_clear_country',c)
        c.variables.clear()
        rt.scoped_maps[(id(c),'sol_engel_nobles_goods_shares')]={rt.value('goods:wheat',c):.25}
        before=rt.calls['sol_engel_clear_location']
        rt.run('sol_engel_clear_country',c)
        self.assertGreater(rt.calls['sol_engel_clear_location'],before)
        before=rt.calls['sol_engel_clear_location']
        rt.run('sol_engel_clear_country',c)
        self.assertEqual(rt.calls['sol_engel_clear_location'],before)

    @pytest.mark.slow
    def test_sorted_goods_maps_and_lists_refresh_without_changing_amounts(self):
        rt,c,l,m=self.fixture();rt.run('sol_refresh_country_substitution',c);self.assert_sorted_goods(rt,c)
        self.assertEqual(rt.value('sol_engel_target_goods_ready_display',c),1)
        first=[g.identity for g in c.lists['sol_engel_total_goods_order']]
        rt.run('sol_refresh_country_substitution',c);self.assert_sorted_goods(rt,c)
        self.assertEqual(first,[g.identity for g in c.lists['sol_engel_total_goods_order']])
        # Remove all supply: no stale positive rows may remain.
        for g in rt.prices:rt.maps[('sol_market_consumes_'+g,id(m))]=0
        rt.refresh_factors(m)
        rt.run('sol_refresh_country_substitution',c);self.assert_sorted_goods(rt,c)
        self.assertEqual(rt.value('sol_engel_target_goods_ready_display',c),1)
        self.assertFalse(c.lists.get('sol_engel_total_goods_order',[]))
        rt.enabled=False;rt.run('sol_refresh_country_substitution',c)
        self.assertEqual(rt.value('sol_engel_target_goods_ready_display',c),0)
        for e in (*POOLS,'total'):
            self.assertFalse(c.lists.get(f'sol_engel_{e}_goods_order',[]))
            self.assertFalse(rt.scoped_maps.get((id(c),f'sol_engel_{e}_goods_amounts'),{}))

    @pytest.mark.slow
    def test_ai_handover_clears_only_goods_and_human_republishes(self):
        rt, country, location, _ = self.fixture()
        country.locations.extend(Scope('location', owner=country) for _ in range(4))
        refresh = 'sol_refresh_country_substitution'
        rt.run(refresh, country)
        expected = {k: v for k, v in country.variables.items() if k.startswith(('sol_sub_size_', 'sol_sub_multiplier_', 'sol_good_effective_'))}
        markers = ('sol_engel_target_goods_v2_ready', 'sol_engel_goods_order_v3_ready', 'sol_engel_goods_ui_schema')
        for marker in markers:
            # Even a partial old save with just one of the three markers must clear.
            for other in markers:
                if other != marker:
                    country.variables.pop(other)
            country.variables['sol_engel_tribesmen_good_wheat'] = 123
            before = rt.calls.copy()
            country.human = False
            for pulse in range(2):
                rt.run(refresh, country)
                self.finalize(rt, country)
                self.assertEqual(rt.calls['sol_engel_clear_country_targets'] - before['sol_engel_clear_country_targets'], 1)
                for effect in ('sol_engel_reset_country_targets', 'sol_engel_publish_country_targets'):
                    self.assertEqual(rt.calls[effect], before[effect])
                self.assertFalse(any(key in country.variables for key in markers))
                self.assertFalse(any('_good_' in key for key in country.variables if key.startswith('sol_engel_')))
                self.assertFalse(any(country.lists.get(f'sol_engel_{e}_goods_order') for e in (*POOLS, 'total')))
                self.assertFalse(any(values for (owner, name), values in rt.scoped_maps.items()
                                     if owner == id(country) and name.startswith('sol_engel_')))
                self.assertEqual(rt.value('sol_engel_ready_display', location), 1)
                self.assertEqual(rt.value('sol_pp_ready_display', location), 1)
                self.assertNotIn('sol_engel_commoners_sum', country.variables)
                self.assertGreater(rt.value('sol_engel_commoners_sum_display', location), 0)
                for key, value in expected.items():
                    self.assertAlmostEqual(country.variables[key], value, places=5, msg=key)
                self.assertFalse(any(k.startswith('sol_sub_hud_good_') for k in country.variables))
                self.assertEqual(rt.calls['sol_clear_substitution_hud_goods'] - before['sol_clear_substitution_hud_goods'], 1)
                self.assertEqual(rt.calls['sol_refresh_substitution_hud_goods'], before['sol_refresh_substitution_hud_goods'])
                self.assertFalse(rt.local_context)
            country.human = True
            rt.run(refresh, country)
            self.assertEqual(rt.value('sol_engel_target_goods_ready_display', country), 1)
            self.assert_sorted_goods(rt, country)

    @pytest.mark.slow
    def test_old_v2_and_wrong_target_schema_are_pending(self):
        rt,c,l,m=self.fixture();rt.run('sol_refresh_country_substitution',c)
        schema=c.variables.pop('sol_engel_goods_order_v3_ready')
        self.assertEqual(rt.value('sol_engel_target_goods_ready_display',c),0)
        self.assertEqual(rt.value('sol_engel_total_good_wheat_display',c),0)
        c.variables['sol_engel_goods_order_v3_ready']=schema+1
        self.assertEqual(rt.value('sol_engel_target_goods_ready_display',c),0)
        c.variables['sol_engel_goods_order_v3_ready']=schema
        self.assertEqual(rt.value('sol_engel_target_goods_ready_display',c),1)
        rt.run('sol_engel_initialize_goods_metadata',c);before=rt.operations['add_to_global_variable_map']
        rt.run('sol_engel_initialize_goods_metadata',c)
        self.assertEqual(rt.operations['add_to_global_variable_map'],before)
        rt.globals['sol_engel_goods_tier_schema']=schema+1
        rt.run('sol_engel_initialize_goods_metadata',c)
        self.assertEqual(rt.globals['sol_engel_goods_tier_schema'],schema)
        self.assertEqual(rt.operations['add_to_global_variable_map']-before,len(rt.prices))

    @pytest.mark.slow
    def test_sorting_callback_scope_and_exact_positive_count(self):
        rt,c,l,m=self.fixture();rt.run('sol_refresh_country_substitution',c)
        goods=c.lists['sol_engel_total_goods_order'][0]
        with self.assertRaisesRegex(AssertionError,'goods Stores Variables'):
            rt.value('variable_map(sol_engel_total_goods_amounts|this)',goods)
        # A write in an ordered callback would target goods, not the owner.
        rt.local_context['oversized']=len(c.lists['sol_engel_total_goods_order'])+1
        with self.assertRaisesRegex(AssertionError,'exceeds its actual size'):
            rt.execute(parse('ordered_key_in_variable_map = { variable = sol_engel_total_goods_amounts order_by = sol_engel_total_goods_order_value max = local_var:oversized }'),c)
        rt.local_context.pop('oversized')
        with self.assertRaisesRegex(AssertionError,'goods Stores Variables'):
            rt.execute(parse('ordered_key_in_variable_map = { variable = sol_engel_total_goods_amounts order_by = sol_engel_total_goods_order_value max = 1 set_variable = { name = wrong_owner value = 1 } }'),c)
        self.assertNotIn('wrong_owner',c.variables)

    @pytest.mark.slow
    def test_partial_sorting_state_clears_for_empty_country(self):
        rt,c,l,m=self.fixture();rt.run('sol_refresh_country_substitution',c)
        c.variables={'sol_engel_goods_order_v3_ready':c.variables['sol_engel_goods_order_v3_ready']};c.locations=[]
        rt.run('sol_clear_country_substitution',c)
        self.assertNotIn('sol_engel_goods_order_v3_ready',c.variables)
        self.assertFalse(any(bucket for (owner,name),bucket in rt.scoped_maps.items() if owner==id(c) and name.endswith('_goods_amounts')))
        self.assertFalse(any(c.lists.get(f'sol_engel_{e}_goods_order') for e in (*POOLS,'total')))

    @pytest.mark.slow
    def test_empty_map_retention_does_not_repeat_bulk_cleanup(self):
        rt,c,l,m=self.fixture()
        with self.assertRaisesRegex(AssertionError,'existing guarded map'):
            rt.test(parse('variable_map_size = { name = never_created value > 0 }')[0],c)
        rt.run('sol_refresh_country_substitution',c)
        rt.enabled=False;rt.run('sol_engel_clear_country',c)
        self.assertIn((id(c),'sol_engel_total_goods_amounts'),rt.scoped_maps)
        self.assertEqual(rt.scoped_maps[(id(c),'sol_engel_total_goods_amounts')],{})
        removals=rt.operations['remove_variable'];visits=rt.operations['every_owned_location']
        rt.run('sol_engel_clear_country',c)
        self.assertEqual(rt.operations['remove_variable'],removals)
        self.assertEqual(rt.operations['every_owned_location'],visits)
        self.assertNotIn('sol_engel_clear_needed',rt.local_context)

    @pytest.mark.slow
    def test_observational_target_caches_leave_economic_state_unchanged(self):
        from copy import deepcopy
        rt,c,l,m=self.fixture();other,c2,l2,m2=self.fixture()
        # Counterfactual removes only the new display observers, not allocation arithmetic.
        other.effects=deepcopy(other.effects)
        other.effects['sol_engel_reset_country_targets']=[];other.effects['sol_engel_publish_country_targets']=[]
        def strip(nodes):
            keep=[]
            for n in nodes:
                if n.key in ('set_variable','change_variable'):
                    name=next((x.value for x in n.value if x.key=='name'),'')
                    if name.startswith('sol_engel_') and '_good_' in name:continue
                if isinstance(n.value,list):n.value=strip(n.value)
                keep.append(n)
            return keep
        refresh = 'sol_refresh_country_substitution'
        for effect in ("sol_refresh_full_country_substitution", "sol_sub_allocate_market"):
            other.effects[effect] = strip(other.effects[effect])
        rt.run('sol_refresh_country_substitution',c);other.run('sol_refresh_country_substitution',c2)
        self.assertEqual({k:v for k,v in c.variables.items() if not k.startswith('sol_engel_')},{k:v for k,v in c2.variables.items() if not k.startswith('sol_engel_')})
        self.assertEqual(l.variables,l2.variables)

    @pytest.mark.slow
    def test_actual_raw_dispatch_preserves_targets_and_repeated_refresh(self):
        rt,c,l,m=self.fixture()
        rt.run('sol_solve_country_pop_demand',c)
        self.assertEqual(rt.calls['sol_prepare_location_funds'],1)
        self.assertEqual(c.variables['sol_country_demand_solve_status'],-9)
        for estate in POOLS:
            self.assertNotIn('sol_country_demand_target_'+estate,c.variables)
            self.assertEqual(l.variables['sol_location_'+estate+'_liquid_funds'], l.variables['input_'+estate])
        self.assertGreater(l.variables['sol_location_final_demand_scale'],0)
        first={k:v for k,v in l.variables.items() if k.startswith('sol_engel_')}
        rt.run('sol_solve_country_pop_demand',c)
        self.assertEqual(rt.calls['sol_prepare_location_funds'],2)
        for k,v in first.items(): self.assertAlmostEqual(l.variables[k],v)
        self.assertNotIn('sol_engel_funds_prepared',l.variables)
        self.assertFalse(any(name.startswith(('sol_engel_ref_','sol_engel_final_','sol_engel_population_')) for name,_ in rt.maps))

    @pytest.mark.slow
    def test_merged_pass_matches_round_two_on_both_dispatch_paths(self):
        from test_sol_solver_replay import BASELINE, EFFECTS, load_effects
        old = {}
        for file in ('A_SOL_economy_effects.txt', 'C_SOL_substitution.txt'):
            data = subprocess.check_output(['git', 'show', f'{BASELINE}:{(EFFECTS/file).as_posix()}'], cwd=ROOT)
            old.update((n.key, n.value) for n in parse(data.decode('utf-8-sig')))
        # Keep the numerical kernel identical on the two sides of this traversal test.
        math = {k: v for k, v in load_effects(None).items()
                if k.startswith(('sol_vertex_', 'sol_country_demand_', 'sol_location_demand_',
                                 'sol_location_prepare_demand_', 'sol_location_assign_demand_'))}
        for size, no_base in ((3, False), (5, False), (5, True)):
            snapshots = []
            for baseline in (True, False):
                rt, country, loc, market = self.fixture()
                rt.effects.update(math)
                if baseline:
                    rt.effects.update({k: v for k, v in old.items() if k.startswith(('sol_pp_', 'sol_engel_', 'sol_location_'))})
                    for name in ('sol_compute_substitute_unit_spending', 'sol_compute_location_pop_demand', 'sol_solve_country_pop_demand', 'sol_solve_country_pop_demand_raw_only',
                                 'sol_solve_country_pop_demand_solver', 'sol_engel_finalize_country'):
                        rt.effects[name] = old[name]
                if no_base:
                    for key in rt.maps:
                        if key[0].startswith('sol_market_good_spending_'):
                            rt.maps[key] = 0
                    rt.sum_base_spending(market)
                rt.effects['sol_country_demand_log_refresh'] = []
                for i in range(1, size - 1):
                    country.locations.append(Scope('location', owner=country, market=market,
                        pops=loc.pops.copy(), variables={'input_nobles': 1.75 * i}))
                missing = Scope('location', owner=country, variables={'sol_engel_budget_v2_ready': 1,
                                'sol_engel_ready': 1, 'sol_engel_total_sum': 99})
                country.locations.append(missing)
                funds = Counter()
                finalize_visits = []
                run = rt.run
                def traced(effect, scope):
                    if effect == 'sol_prepare_location_funds':
                        funds[scope] += 1
                    before = rt.operations['every_owned_location']
                    run(effect, scope)
                    if effect == 'sol_engel_finalize_country':
                        finalize_visits.append(rt.operations['every_owned_location'] - before)
                rt.run = traced
                rt.run('sol_solve_country_pop_demand', country)
                if size < 5 or no_base:
                    self.assertEqual(country.variables['sol_country_demand_solve_status'], -9 if size < 5 else -5)
                else:
                    self.assertEqual(rt.calls['sol_country_demand_solve_classes'], 1)
                    self.assertEqual(rt.operations['ordered_owned_location'], 1)
                self.assertEqual(finalize_visits, [int(baseline)])
                self.assertEqual([funds[site] for site in country.locations[:-1]], [1] * (size-1))
                self.assertEqual(rt.calls['sol_engel_prepare_budget_location'], size if baseline else size-1)
                self.assertNotIn('sol_engel_budget_v2_ready', missing.variables)
                self.assertNotIn('sol_engel_total_sum', missing.variables)
                self.assertNotIn('sol_engel_country_budget_prepared', country.variables)
                self.assertFalse(rt.local_context)
                snapshots.append([{k: v for k, v in scope.variables.items()
                                   if k not in (*RETIRED_LOCATION_VARS, *RETIRED, *SOLVER_SCRATCH) and (not k.startswith(('sol_pp_', 'sol_engel_')) or k.startswith('sol_engel_factor_'))}
                                  for scope in [country, *country.locations]])
            self.assertEqual(*snapshots)

    @pytest.mark.slow
    def test_prepared_marker_clears_on_disabled_and_empty_country(self):
        rt, country, loc, _ = self.fixture()
        rt.run('sol_solve_country_pop_demand', country)
        rt.enabled = False
        for empty in (False, True):
            if empty:
                country.locations.clear()
                rt.enabled = True
            country.variables['sol_engel_country_budget_prepared'] = 1
            rt.run('sol_solve_country_pop_demand', country)
            self.assertNotIn('sol_engel_country_budget_prepared', country.variables)
            self.assertNotIn('sol_engel_budget_v2_ready', country.variables)
            if not empty:
                self.assertIn('sol_pp_ready', loc.variables)
                self.assertGreater(country.variables['sol_pp_total_funds'], 0)

    @pytest.mark.slow
    def test_packaged_ui_schema_helpers_match_effect_producers(self):
        # Read the final generated packages, not render_values(profile): JTG filters it.
        helpers={'sol_pp_ui_ready_display':'sol_pp_ui_schema','sol_engel_ui_ready_display':'sol_engel_ui_schema'}
        def walk(nodes):
            for node in nodes:
                yield node
                if isinstance(node.value,list):yield from walk(node.value)
        for target in ('stable','sol_standalone','sol_pp_compatibility_submod','sol_mnt_compatibility_submod','sol_jtg_compatibility_submod'):
            with self.subTest(target=target):
                roots=[ROOT/'src'/('sol_standalone' if target=='sol_standalone' else 'stable')]
                if target not in ('stable','sol_standalone'):roots.append(ROOT/'src'/target)
                values={};effects={}
                for root in roots:
                    for path in sorted((root/'in_game/common/script_values').glob('*.txt')):
                        values.update({n.key.removeprefix('REPLACE:'):n.value for n in parse(path.read_text(encoding='utf-8-sig'))})
                    for path in sorted((root/'in_game/common/scripted_effects').glob('*.txt')):
                        effects.update({n.key.removeprefix('REPLACE:'):n.value for n in parse(path.read_text(encoding='utf-8-sig'))})
                for helper,marker in helpers.items():
                    producer='sol_pp_finalize_display' if marker=='sol_pp_ui_schema' else 'sol_engel_finalize_display'
                    writes=[next(c.value for c in n.value if c.key=='value') for n in walk(effects[producer])
                            if n.key=='set_variable' and any(c.key=='name' and c.value==marker for c in n.value)]
                    reads=[n.value for n in walk(values[helper]) if n.key=='var:'+marker]
                    self.assertEqual(reads,writes,f'{target}: packaged {helper} must match {producer}')

    def packaged_fixture(self, target):
        import gen_sol_pp_compat as pp
        import gen_sol_mnt_compat as mnt
        import gen_sol_jtg_compat as jtg
        from sol_substitution_profile import load_jtg_profile
        read=lambda p:p.read_text(encoding='utf-8-sig')
        rows=_load_good_rows()
        groups={g:list(v) for g,v in GROUPS.items()}
        subs=SUBSCRIBED
        extra=None
        if target=='sol_pp_compatibility_submod':
            rows=[r for r in pp._compat_good_rows() if r[0]!='lumber']
            groups={g:[v for v in members if v!='lumber'] for g,members in groups.items()}
            groups['luxury_goods'].append('silk')
            extra=pp.EFFECTS_OUTPUT
        elif target=='sol_mnt_compatibility_submod':
            q={f'sol_unit_consumption_{p}_{g}':round(v[p],5) for g,_,v in rows for p in POPS}
            q.update({n.key.removeprefix('REPLACE:'):float(next(x.value for x in n.value if x.key=='value')) for n in parse(read(mnt.VALUES_OUTPUT)) if n.key.removeprefix('REPLACE:').startswith('sol_unit_consumption_')})
            prices={n.key.removeprefix('REPLACE:'):float(next(x.value for x in n.value if x.key=='default_market_price')) for n in parse(read(mnt.GOODS_OUTPUT))}
            rows=[(g,prices[g],{p:q[f'sol_unit_consumption_{p}_{g}'] for p in POPS}) for g,_,_ in rows]
            extra=mnt.EFFECTS_OUTPUT
        elif target=='sol_jtg_compatibility_submod':
            rows=jtg._combined_good_rows(jtg._load_rows())
            profile=load_jtg_profile()
            groups=profile.groups
            subs=profile.subscriptions
            extra=jtg.SUBSTITUTION_OUTPUT
        base = 'sol_standalone' if target == 'sol_standalone' else 'stable'
        rt=EngelRuntime(base=base)
        rt.target = target
        rt.prices={g:p for g,p,_ in rows}
        rt.quantities={f'sol_unit_consumption_{p}_{g}':round(q[p],5) for g,_,q in rows for p in POPS}
        paths=[ROOT/'src'/base/'in_game/common/scripted_effects/C_SOL_substitution.txt']
        if extra: paths.append(extra)
        if target == 'sol_jtg_compatibility_submod':
            paths.append(jtg.EFFECTS_OUTPUT)
        for path in paths:
            nodes=parse(read(path))
            rt.effects.update({n.key.removeprefix('REPLACE:'):n.value for n in nodes})
            def check_nested(nodes):
                for n in nodes:
                    self.assertFalse(n.key.startswith('REPLACE:'))
                    if isinstance(n.value,list): check_nested(n.value)
            for n in nodes:
                if isinstance(n.value,list): check_nested(n.value)
        for folder,output in (('script_values',rt.script_values),('auto_modifiers',rt.auto_modifiers)):
            for path in (ROOT/'src'/target/'in_game/common'/folder).glob('*.txt'):
                output.update({n.key.removeprefix('REPLACE:'):n.value for n in parse(read(path))})
        if target not in ('stable', 'sol_standalone'):
            rt.globals['sol_market_substitution_initialized'] = 1.
        return rt, base, rows, groups, subs, paths

    @pytest.mark.slow
    def test_four_to_five_to_four_before_refresh(self):
        from test_sol_state_gc import gc_dispatcher

        snapshot = {f'sol_engel_factor_{pool}_{tier}' for pool in ACTIVE_POOLS for tier in CLASSES}
        snapshot.update(('sol_engel_ready', 'sol_engel_ui_schema', 'sol_engel_budget_v2_ready',
                         'sol_engel_funds_prepared'))
        for target, opt_in in product(TARGET_NAMES, (False, True)):
            with self.subTest(target=target, opt_in=opt_in):
                rt, base, *_ = self.packaged_fixture(target)
                rt.maps['cmm', 0] = 1
                if opt_in:
                    rt.globals['sol_ai_microstate_substitution_enabled'] = 1
                full = opt_in and target != 'sol_standalone'
                rt.load_gc(target)
                dispatch = gc_dispatcher(rt, base)
                market = rt.market(dict.fromkeys(rt.prices, 1.))
                country = Scope('country', human=False)
                previous = Scope('country')
                country.locations = [Scope('location', owner=country, market=market, pops={'nobles': 1},
                                           variables={'input_nobles': i + 1}) for i in range(4)]
                acquired = Scope('location', owner=previous, market=market, pops={'nobles': 1},
                                 variables=dict.fromkeys(snapshot, 1) | {
                                     'sol_location_nobles_liquid_funds': 99, 'input_nobles': 5})
                previous.locations = [acquired, Scope('location', owner=previous)]

                def transfer(site, recipient):
                    rt.saved['loser'] = site.owner
                    site.owner.locations.remove(site)
                    recipient.locations.append(site)
                    site.owner = recipient
                    dispatch('on_location_changed_owner', site)

                transfer(acquired, country)
                self.assertEqual(len(country.locations), 5)
                self.assertTrue(snapshot.isdisjoint(acquired.variables))
                transfer(country.locations[0], previous)
                self.assertEqual(len(country.locations), 4)
                rt.run('sol_refresh_country_substitution', country)
                self.assertEqual(rt.value('sol_substitute_status_display', country), 2 if full else 0)
                self.assertEqual(rt.operations['every_owned_location'] > 0, full)
                rt.run('sol_solve_country_pop_demand', country)
                self.assertEqual(rt.calls['sol_clear_country_substitution'], 0)
                self.assertEqual(rt.calls['sol_prepare_location_funds'], 8 if full else 4)
                for site in country.locations:
                    if full:
                        self.assertIn('sol_engel_factor_nobles_need', site.variables)
                    else:
                        self.assertTrue(snapshot.isdisjoint(site.variables))
                    self.assertNotIn('sol_engel_funds_prepared', site.variables)
                    self.assertEqual(site.variables['sol_location_nobles_liquid_funds'],
                                     site.variables['input_nobles'])
                self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_shrinking_to_four_retires_country_class_coefficients(self):
        coefficients = {f'sol_country_class_coefficient_{i}': i for i in range(1, 5)}
        for target in TARGET_NAMES:
            with self.subTest(target=target):
                rt, *_ = self.packaged_fixture(target)
                country = Scope('country', human=False, variables=coefficients.copy())
                country.variables.update(sol_country_demand_solve_status=1,
                                         sol_country_demand_exact_status=1,
                                         sol_country_demand_selected_strategy=7)
                market = rt.market(dict.fromkeys(rt.prices, 1.))
                country.locations = [
                    Scope('location', owner=country, market=market, pops={'nobles': 1},
                          variables={'input_nobles': i, 'sol_location_final_demand_scale': 9})
                    for i in range(1, 6)]
                country.locations.pop().owner = None
                rt.run('sol_solve_country_pop_demand', country)
                self.assertTrue(coefficients.keys().isdisjoint(country.variables))
                self.assertEqual(country.variables['sol_country_demand_solve_status'], -9)
                self.assertEqual(country.variables['sol_country_demand_exact_status'], -9)
                self.assertEqual(country.variables['sol_country_demand_selected_strategy'], 0)
                for site in country.locations:
                    self.assertEqual(site.variables['sol_location_final_demand_scale'],
                                     site.variables['sol_location_raw_demand_scale'])
                self.assertFalse(rt.local_context)

    def load_microstate_callback(self, rt, target):
        from test_sol_economy_cadence import block, read_nodes

        cmm_target = 'stable' if target == 'sol_jtg_compatibility_submod' else target
        folder = ROOT / 'src' / cmm_target / 'in_game/common/scripted_effects'
        source, = folder.glob('*cmm_effects.txt')
        rt.effects.update((n.key.removeprefix('REPLACE:'), n.value) for n in read_nodes(source))
        aliases = ROOT / '.eu5-base/reference_mods/3692202776/in_game/common/scripted_effects/cmm_core_alias_effects.txt'
        rt.effects['cmm_sync_bool_alias'] = block(read_nodes(aliases), 'cmm_sync_bool_alias')
        return read_nodes(ROOT / 'src/stable/in_game/common/on_action/SOL_cmm_on_actions.txt')

    @pytest.mark.slow
    def test_microstate_opt_in_refresh_and_disable(self):
        from test_sol_economy_cadence import block, dispatch_cmf_callback, read_nodes

        setting = 'ai_microstate_substitution'
        for target in TARGET_NAMES:
            rt, base, *_ = self.packaged_fixture(target)
            common = ROOT / 'src' / base / 'in_game/common'
            market = rt.market(dict.fromkeys(rt.prices, 1.) | {'cloth': .5})
            rt.maps['sol_market_base_spending_nobles', id(market)] = 2.
            rt.maps['cmm', 0] = 1
            countries = []
            for size in (0, 1, 4, 5):
                c = Scope('country', human=False, pops={'nobles': 1})
                c.locations = [Scope('location', owner=c, market=market, pops={'nobles': 1},
                                     variables={'input_nobles': 5}) for _ in range(size)]
                countries.append(c)
            rt.countries = countries
            for opt_in in (False, True):
                if opt_in:
                    rt.globals['sol_ai_microstate_substitution_enabled'] = 1
                for c in countries:
                    with self.subTest(target=target, size=len(c.locations), opt_in=opt_in):
                        full = len(c.locations) >= 5 or (opt_in and base == 'stable')
                        rt.run('sol_clear_country_substitution', c)
                        self.assertEqual(rt.value('sol_substitute_status_display', c), int(full))
                        rt.run('sol_refresh_country_substitution', c)
                        self.assertEqual(rt.value('sol_substitute_status_display', c), 2 if full else 0)
                        self.assertEqual('sol_substitute_initialized' in c.variables, full)
                        for site in c.locations:
                            self.assertEqual('sol_engel_factor_nobles_need' in site.variables, full)
                        if len(c.locations) == 4:
                            rt.run('sol_solve_country_pop_demand', c)
                            self.assertEqual(c.variables['sol_country_demand_selected_strategy'], 0)
                            self.assertEqual(rt.calls['sol_solve_country_pop_demand_solver'], 0)
                        self.assertFalse(rt.local_context)
            if base == 'sol_standalone':
                continue
            # Disable through the packaged switch with populated country and location caches.
            actions = self.load_microstate_callback(rt, target)
            economy = read_nodes(common / 'scripted_effects/A_SOL_economy_effects.txt')
            for name in ('sol_update_local_pop_demand_modifiers', 'sol_apply_local_pop_demand_modifiers',
                         'sol_apply_cached_location_modifiers', 'sol_apply_location_living_standard_modifiers',
                         'sol_clear_location_living_standard_modifiers'):
                rt.effects[name] = block(economy, name)
            rt.script_values['sol_country_location_modifier_months'] = parse('value = 15')
            for c in countries[1:3]:
                self.assertTrue(any(k.startswith('sol_sub_size_') for k in c.variables))
                for site in c.locations:
                    site.modifiers['sol_local_pop_demand_modifier'] = 17
            dispatch_cmf_callback(rt, actions, setting, False)
            for c in countries[:3]:
                self.assertEqual(rt.auto_strength('cloth', c), 0)
                self.assertFalse(any(k.startswith(('sol_sub_size_', 'sol_good_effective_')) for k in c.variables))
                self.assertEqual(rt.value('sol_substitute_status_display', c), 0)
                for site in c.locations:
                    self.assertFalse(any(k.startswith('sol_engel_factor_') for k in site.variables))
                    self.assertEqual(site.variables['sol_location_base_total_spending'], 2.)
                    raw = site.variables['sol_location_raw_demand_scale']
                    self.assertEqual(raw, 2.5)
                    self.assertEqual(site.variables['sol_location_final_demand_scale'], raw)
                    self.assertEqual(site.modifiers['sol_local_pop_demand_modifier'], raw - 1)
            self.assertEqual(rt.value('sol_substitute_status_display', countries[-1]), 2)
            # CMF itself keeps this event-local flag until the end of its callback.
            self.assertEqual(set(rt.local_context), {'cmm_tmp_flag'})

    @pytest.mark.slow
    def test_microstate_disable_clears_transferred_location_with_zero_population(self):
        from test_sol_economy_cadence import dispatch_cmf_callback

        setting = 'ai_microstate_substitution'
        factors = {f'sol_engel_factor_{pool}_{tier}' for pool in ACTIVE_POOLS for tier in CLASSES}
        self.assertEqual(len(factors), 12)
        snapshot = factors | {'sol_engel_ready', 'sol_engel_ui_schema', 'sol_engel_budget_v2_ready',
                              'sol_engel_funds_prepared'}
        for target in TARGET_NAMES:
            if target == 'sol_standalone':
                continue
            with self.subTest(target=target):
                rt, *_ = self.packaged_fixture(target)
                actions = self.load_microstate_callback(rt, target)
                country = Scope('country', human=False)
                site = Scope('location', owner=country, variables=dict.fromkeys(snapshot, 1))
                country.locations = [site]
                rt.countries = [country]
                rt.maps['cmm', 0] = 1

                dispatch_cmf_callback(rt, actions, setting, True)
                self.assertIn('sol_ai_microstate_substitution_enabled', rt.globals)
                self.assertEqual(country.variables, {})
                self.assertEqual(site.variables.keys(), snapshot)
                dispatch_cmf_callback(rt, actions, setting, False)
                self.assertNotIn('sol_ai_microstate_substitution_enabled', rt.globals)
                self.assertEqual(snapshot.intersection(site.variables), set())
                # The CMF alias owns this event-local flag. SOL must leave no other locals.
                self.assertEqual(rt.local_context, {'cmm_tmp_flag': 'sol__' + setting})

    @pytest.mark.slow
    def test_pre_r63_transferred_location_is_repaired_during_microstate_solve(self):
        snapshot = {f'sol_engel_factor_{estate}_{tier}' for estate in ACTIVE_POOLS for tier in CLASSES}
        snapshot.update(('sol_engel_ready', 'sol_engel_budget_v2_ready', 'sol_engel_ui_schema',
                         'sol_engel_funds_prepared'))
        for target, opt_in in product(TARGET_NAMES, (False, True)):
            rt, *_ = self.packaged_fixture(target)
            full = opt_in and target != 'sol_standalone'
            rt.maps['cmm', 0] = 1
            if opt_in:
                rt.globals['sol_ai_microstate_substitution_enabled'] = 1
            a, b = [rt.market(dict.fromkeys(rt.prices, 1.)) for _ in range(2)]
            # Observe the pending trade weight at the point of consumption on either path.
            rt.effects['sol_compute_location_trade_income'] = parse(
                'if = { limit = { has_variable = sol_location_trade_weight } '
                'set_variable = { name = observed_weight value = var:sol_location_trade_weight } }'
            ) + rt.effects['sol_compute_location_trade_income']
            for markets in ((a, a, a, a), (a, None, a, b), (a, b, a, None), (None,) * 4):
                with self.subTest(target=target, opt_in=opt_in, markets=len(set(markets) - {None})):
                    country = Scope('country', human=False)
                    country.locations = [
                        Scope('location', owner=country, market=market, pops={'nobles': 1},
                              variables={'input_nobles': funds})
                        for market, funds in zip(markets, (2, 3, 5, 7))]
                    # Loaded from 8954f364 after transfer: no new ownership callback will fire.
                    acquired = country.locations[-1]
                    acquired.variables.update(dict.fromkeys(snapshot, 1), sol_location_nobles_liquid_funds=83)
                    rt.operations.clear()
                    rt.calls.clear()
                    rt.run('sol_refresh_country_substitution', country)
                    if not full:
                        self.assertEqual(rt.operations['every_owned_location'], 0)
                    self.assertEqual(rt.calls['sol_prepare_microstate_market_spending'], 0)
                    self.assertFalse(rt.local_context)

                    # The fixture stubs country trade preparation. Seed its output.
                    acquired.variables['sol_location_trade_weight'] = 4
                    rt.run('sol_solve_country_pop_demand', country)
                    if not full:
                        self.assertEqual(rt.calls['sol_prepare_location_funds'], 4)
                    if not full or acquired.market is None:
                        self.assertTrue(snapshot.isdisjoint(acquired.variables))
                    else:
                        self.assertIn('sol_engel_factor_nobles_need', acquired.variables)
                    self.assertNotIn('sol_engel_funds_prepared', acquired.variables)
                    for site in country.locations:
                        self.assertEqual(site.variables['sol_location_nobles_liquid_funds'],
                                         site.variables['input_nobles'])
                    self.assertEqual(acquired.variables['observed_weight'], 4)
                    self.assertNotIn('sol_location_trade_weight', acquired.variables)
                    self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_owner_change_clears_partial_engel_snapshots(self):
        from test_sol_state_gc import gc_dispatcher

        markers = ('sol_engel_factor_nobles_need', 'sol_engel_funds_prepared', 'sol_engel_ready',
                   'sol_engel_budget_v2_ready', 'sol_engel_ui_schema')
        for target in TARGET_NAMES:
            rt, base, *_ = self.packaged_fixture(target)
            dispatch = gc_dispatcher(rt, base)
            for human, size in ((False, 5), (True, 1)):
                owner = Scope('country', human=human)
                site = Scope('location', owner=owner)
                owner.locations = [site] + [Scope('location', owner=owner) for _ in range(size - 1)]
                for marker in markers:
                    with self.subTest(target=target, human=human, marker=marker):
                        site.variables = {marker: 1, 'sol_engel_factor_clergy_daily': 2,
                                          'sol_pp_ready': 1, 'sol_location_trade_weight': 7}
                        if human:
                            rt.local_context['sol_trade_weights_pending'] = 1
                        dispatch('on_location_changed_owner', site)
                        self.assertNotIn(marker, site.variables)
                        self.assertNotIn('sol_engel_factor_clergy_daily', site.variables)
                        self.assertEqual(site.variables['sol_pp_ready'], 1)
                        self.assertEqual(site.variables['sol_location_trade_weight'], 7)
                        self.assertEqual(rt.local_context, {'sol_trade_weights_pending': 1} if human else {})

    @pytest.mark.slow
    def test_pp_stale_country_clears_removed_lumber(self):
        rt, *_ = self.packaged_fixture('sol_pp_compatibility_submod')
        lumber = ('sol_sub_size_lumber', 'sol_sub_multiplier_lumber', 'sol_good_effective_lumber')
        country = Scope('country', human=False, variables=dict.fromkeys(lumber, 2) |
                        {'sol_substitute_initialized': 1})
        rt.run('sol_clear_country_substitution', country)
        self.assertTrue(set(lumber).isdisjoint(country.variables))
        self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_five_generated_target_interfaces(self):
        for target in TARGET_NAMES:
            with self.subTest(target=target):
                rt, base, rows, groups, subs, paths = self.packaged_fixture(target)
                self.assert_microstate_lifecycle(rt, base)
                country=Scope('country')
                market=rt.market({g:1. for g in rt.prices})
                loc=Scope('location',owner=country,market=market,pops={'nobles':10})
                country.locations=[loc]
                baseline=sum(rt.quantities['sol_unit_consumption_nobles_'+g]*p for g,p in rt.prices.items())
                loc.variables['input_nobles']=baseline*10*2.4
                rt.run('sol_refresh_country_substitution',country)
                reference=float(fmt(baseline))
                expected_y=baseline*2.4/reference
                self.assertAlmostEqual(rt.value('sol_engel_nobles_y_display', loc),expected_y)
                expected=independent_factors(independent_classes(rows,groups,subs,'nobles'),expected_y)
                for category,value in zip(CLASSES,expected):
                    self.assertAlmostEqual(loc.variables['sol_engel_factor_nobles_'+category],value,delta=5e-5)
                loc.variables['sol_location_final_demand_scale']=.8
                self.finalize(rt,country)
                actual=sum(rt.quantities['sol_unit_consumption_nobles_'+g]*p*country.variables['sol_good_effective_'+g]*8 for g,p in rt.prices.items())
                self.assertAlmostEqual(country.variables['sol_engel_total_sum'],loc.variables['input_nobles'],delta=.001)
                self.assertAlmostEqual(country.variables['sol_engel_total_allocated_sum'],sum(country.variables['sol_engel_total_good_'+g] for g in rt.prices),delta=.001)
                self.assertFalse(any('_good_' in k for k in loc.variables if k.startswith('sol_engel_'))) 
                self.assertEqual(country.variables['sol_engel_tribesmen_sum'],0)
                self.assertEqual(rt.value('sol_engel_target_goods_ready_display',country),1)
                self.assert_sorted_goods(rt,country)
                visits = rt.calls['sol_engel_begin_country_budget']
                prepared = rt.calls['sol_prepare_location_funds']
                rt.run('sol_solve_country_pop_demand',country)
                self.assertEqual(rt.calls['sol_engel_begin_country_budget'] - visits, 1)
                self.assertEqual(rt.calls['sol_prepare_location_funds'] - prepared, 1)
                self.assertNotIn('sol_engel_country_budget_prepared', country.variables)
                for scope in (loc,country):
                    self.assertEqual(rt.value('sol_pp_ready_display',scope),1,target)
                    self.assertEqual(rt.value('sol_engel_ready_display',scope),1,target)
                    self.assertAlmostEqual(rt.value('sol_pp_nobles_funds_display',scope),loc.variables['input_nobles'],delta=.001)
                    self.assertAlmostEqual(rt.value('sol_pp_nobles_y_display',scope),expected_y,delta=5e-5)
                    self.assertAlmostEqual(rt.value('sol_pp_nobles_balance_display',scope),expected_y-1,delta=5e-5)
                    self.assertAlmostEqual(rt.value('sol_engel_nobles_need_share_display',scope),country.variables['sol_engel_nobles_need']/country.variables['sol_engel_nobles_sum'])
                if target=='sol_jtg_compatibility_submod':self.assert_jtg_hud_cached_display(rt,country)
                self.load_solver(rt, base)
                self.assert_lazy_snapshot_parity(rt, country, loc, paths)
                self.assert_refresh_lifetimes(rt, country, loc)
                self.assert_country_refresh_replay(rt, base, paths)
                print('Full Engel effects executed:',target)

    def assert_microstate_lifecycle(self, template, base):
        rt = EngelRuntime()
        rt.target, rt.prices, rt.quantities = template.target, template.prices, template.quantities
        rt.effects.update(template.effects)
        rt.script_values.update(template.script_values)
        rt.auto_modifiers.update(template.auto_modifiers)
        rt.globals.update(template.globals)
        common = ROOT / 'src' / base / 'in_game/common'
        economy = parse((common / 'scripted_effects/A_SOL_economy_effects.txt').read_text(encoding='utf-8-sig'))
        rt.effects['sol_compute_location_living_standard'] = next(
            n.value for n in economy if n.key == 'sol_compute_location_living_standard')
        rt.script_values.update({n.key: n.value for n in parse(
            (common / 'script_values/SOL_living_standard_values.txt').read_text(encoding='utf-8-sig'))})
        for getter in ('modifier:local_sol_living_standard', 'modifier:local_sol_living_standard_modifier'):
            rt.script_values[getter] = parse('value = 0')
        country = Scope('country', human=False, external={'cloth': 2})
        markets = [rt.market(dict.fromkeys(rt.prices, 1.) | {'cloth': .5}) for _ in range(2)]
        for index, market in enumerate(markets, 1):
            for i, pop in enumerate(POPS, 1):
                rt.maps['sol_market_base_spending_' + pop, id(market)] = index * i
        sites = [Scope('location', owner=country, market=markets[0], pops=dict.fromkeys(POPS, 1),
                       variables={'input_' + estate: 5 for estate in POOLS}) for _ in range(5)]
        country.locations = sites[:]
        refresh = 'sol_refresh_country_substitution'
        rt.run(refresh, country)
        goods = [k.removeprefix('sol_good_effective_') for k in country.variables if k.startswith('sol_good_effective_')]
        self.assertEqual(len(goods), 86 if 'jtg' in rt.target else 56)
        self.assertTrue(any(k.startswith('sol_sub_size_') for k in country.variables))
        country.locations.pop()
        sites[0].market = None
        for i in range(1, 7):
            country.variables[f'sol_sub_hud_good_{i}'] = 'old'
        base_reads = []
        value = rt.value
        def microstate_value(node, scope, initial=0.):
            if isinstance(node, str):
                self.assertFalse(node.startswith('modifier:global_') and node.endswith('_pop_demand'), node)
                self.assertFalse(node.startswith('global_variable_map(sol_market_good_spending_'), node)
                if node.startswith('global_variable_map(sol_market_base_spending_'):
                    base_reads.append(node)
            return value(node, scope, initial)
        rt.value = microstate_value
        for markets_present in (1, 2, 1):
            sites[1].market = markets[markets_present - 1]
            before = rt.calls.copy()
            inserts = rt.operations['add_to_global_variable_map']
            base_reads.clear()
            rt.run('sol_solve_country_pop_demand', country)
            self.assertEqual(len(base_reads), 6 if markets_present == 1 else 18)
            self.assertEqual(rt.operations['add_to_global_variable_map'], inserts)
            self.assertEqual(rt.calls['sol_clear_country_substitution'], 1)
            for helper in ('sol_sub_allocate_market', 'sol_compute_substitute_unit_spending',
                           'sol_engel_prepare_location', 'sol_compute_market_substitute_unit_spending'):
                self.assertEqual(rt.calls[helper], before[helper], helper)
            for helper in ('sol_prepare_location_funds', 'sol_pp_prepare_location', 'sol_compute_location_living_standard'):
                self.assertEqual(rt.calls[helper] - before[helper], 4)
            self.assertFalse(any(k.startswith(('sol_sub_', 'sol_good_effective_', 'sol_substitute_'))
                                 for k in country.variables))
            self.assertNotIn('sol_engel_locations_prepared', country.variables)
            self.assertFalse(any(name.startswith('sol_country_market_spending_') for name, _ in rt.maps))
            self.assertEqual(rt.value('sol_substitute_status_display', country), 0)
            for good in goods:
                self.assertEqual(rt.value(f'sol_substitute_{good}_display', country), 1)
                self.assertEqual(rt.auto_strength(good, country), 0)
            for site in country.locations:
                multiplier = markets.index(site.market) + 1 if site.market else 0
                v = site.variables
                self.assertEqual(v['sol_location_base_total_spending'], 21 * multiplier)
                self.assertEqual(v['sol_location_tribesmen_base_spending'], 0)
                scale = v['sol_location_liquid_funds'] / (21 * multiplier) if multiplier else 1
                self.assertEqual(v['sol_location_raw_demand_scale'], scale)
                self.assertEqual(v['sol_location_final_demand_scale'], scale)
                self.assertEqual(v['sol_location_pop_demand_modifier_size'], scale - 1)
                self.assertGreater(v['sol_location_sol'], 0)
                self.assertEqual(rt.value('sol_pp_ready_display', site), bool(multiplier))
                self.assertEqual(rt.value('sol_engel_ready_display', site), 0)
                self.assertFalse(any(k.startswith('sol_engel_factor_') for k in v))
                self.assertNotIn('sol_engel_funds_prepared', v)
            self.assertFalse(rt.local_context)
        rt.value = value
        # Evaluate the getters used by the shipped hover surfaces with strict
        # missing-variable reads, including inherited base GUI for compat.
        gui_roots = {ROOT / 'src' / name / 'in_game/gui' for name in (base, rt.target)}
        for folder in gui_roots:
            for pattern in ('*SOL_engel_tooltips.gui', '*SOL_economy_local.gui', '*SOL_map_tooltips.gui'):
                for path in folder.glob(pattern):
                    gui = path.read_text(encoding='utf-8-sig')
                    self.assertNotRegex(gui, r"GetVariable\('sol_sub_")
                    # Only the four local rows may read the persisted class factors.
                    # Disabled microstates have no factors, so the ready guard must hide them.
                    factors = re.findall(r"GetVariable\('(sol_engel_factor_\w+)'\)", gui)
                    if 'engel' in pattern:
                        self.assertCountEqual(factors, [f"sol_engel_factor_{e}_{tier}"
                            for e in ('nobles', 'clergy', 'burghers', 'commoners')
                            for tier in ('need', 'daily', 'luxury')])
                        for e in ('nobles', 'clergy', 'burghers', 'commoners'):
                            block = gui.split(f"type sol_engel_local_{e}_tooltip =")[1].split("\n\ttype ")[0]
                            field = block.split(f"GetVariable('sol_engel_factor_{e}_need')")[0].rsplit("TooltipManualTableField =", 1)[1]
                            self.assertIn("GreaterThan_CFixedPoint(Location.MakeScope.ScriptValue('sol_engel_ready_display')", field)
                            for tier in ('need', 'daily', 'luxury'):
                                self.assertIn(f"Location.MakeScope.GetVariable('sol_engel_factor_{e}_{tier}').GetValue", block)
                    else:
                        self.assertFalse(factors)
                    getters = set(re.findall(r"ScriptValue\('(sol_(?:engel|substitute)_\w+)'\)", gui))
                    self.assertTrue(getters, path)
                    for scope in (country, sites[1]) if 'engel' in pattern else (country,):
                        enabled = {k: rt.value(k, scope) for k in getters}
                        rt.enabled = False
                        self.assertEqual(enabled, {k: rt.value(k, scope) for k in getters}, path)
                        rt.enabled = True
        # Older saves can have a partial publication or only the disabled
        # external baseline. Any one sentinel must clean the rest in one pass.
        for marker in ('sol_substitute_initialized', 'sol_good_effective_amber',
                       'sol_substitute_goods_count', 'sol_sub_hud_good_1', 'sol_engel_locations_prepared'):
            country.variables.update({marker: 1, 'sol_sub_size_cloth': .25, 'sol_sub_hud_good_6': 'old'})
            before = rt.calls['sol_clear_country_substitution']
            rt.run(refresh, country)
            rt.run(refresh, country)
            self.assertEqual(rt.calls['sol_clear_country_substitution'], before + 1)
            self.assertNotIn(marker, country.variables)
            self.assertNotIn('sol_sub_size_cloth', country.variables)
            self.assertNotIn('sol_sub_hud_good_6', country.variables)
            self.assertFalse(rt.local_context)
        # A returning player gets full goods and Engel even as an OPM.
        country.locations = [sites[1]]
        for human in (True, False):
            country.human = human
            if not human:
                rt.run(refresh, country)
                country.locations = sites[:]
            rt.run(refresh, country)
            self.assertTrue(all('sol_good_effective_' + g in country.variables for g in goods))
            self.assertIn('sol_engel_factor_nobles_need', sites[1].variables)
            self.assertEqual(rt.value('sol_substitute_status_display', country), 2)
            self.assertFalse(rt.local_context)

    def assert_country_refresh_replay(self, template, base, substitution_paths):
        """Replay R5.2 and current packaged outputs through control and substitution switches."""
        directory = ROOT / 'src' / base / 'in_game/common/scripted_effects'
        files = [directory / 'A_SOL_economy_effects.txt', directory / 'B_SOL_country_demand_solver.txt',
                 *substitution_paths]
        if template.target == 'sol_jtg_compatibility_submod':
            files.append(substitution_paths[-1].with_name('zz_A_SOL_economy_effects.txt'))
        short_lived = set(RETIRED) | set(SOLVER_SCRATCH) | {'sol_country_trade_pool', 'sol_country_trade_weight'}
        snapshots = []
        for revision in ('d9835ae6', None):
            rt = EngelRuntime()
            rt.target, rt.quantities, rt.prices = template.target, template.quantities, template.prices
            rt.script_values.update(template.script_values)
            rt.auto_modifiers.update(template.auto_modifiers)
            # The native income inputs, trade allocation and log sinks have separate fixtures.
            native = {key: body for key, body in rt.effects.items() if key in (
                'sol_oos_trace_country', 'gls_compute_savings_pressure', 'sol_prepare_country_trade_income',
                'sol_ls_finalize_country_living_standard_yoy')}
            for path in files:
                data = (subprocess.check_output(['git', 'show', f'{revision}:{path.relative_to(ROOT).as_posix()}'],
                                                cwd=ROOT) if revision else path.read_bytes())
                rt.effects.update({n.key.removeprefix('REPLACE:'): n.value for n in parse(data.decode('utf-8-sig'))})
            rt.effects.update(native)
            rt.effects['sol_country_demand_log_refresh'] = []
            values = directory.parent / 'script_values/SOL_living_standard_values.txt'
            rt.script_values.update({n.key: n.value for n in parse(values.read_text(encoding='utf-8-sig'))})
            for getter, value in (('modifier:local_sol_living_standard', '.13'),
                                  ('modifier:local_sol_living_standard_modifier', '.07'),
                                  ('local_control', '.6'), ('local_wealth_display', '11')):
                rt.script_values[getter] = parse('value = ' + value)
            rt.globals['sol_market_substitution_initialized'] = template.globals['sol_market_substitution_initialized']
            market = rt.market(dict.fromkeys(rt.prices, 1.) | {'cloth': .5, 'wheat': 2.})
            for pop in POPS:
                for good in rt.prices:
                    rt.maps[f'sol_market_good_spending_{pop}_{good}', id(market)] = (
                        rt.quantities[f'sol_unit_consumption_{pop}_{good}'] * rt.prices[good])
            rt.sum_base_spending(market)
            country = Scope('country', external={'cloth': -.75, 'wheat': .15})
            for index in range(5):
                country.locations.append(Scope('location', owner=country, market=market,
                    pops={pop: 1 + (i + index) % 5 for i, pop in enumerate(POPS)},
                    variables={'input_' + e: (i + 1) * 3.87654 + index for i, e in enumerate(POOLS)}))
            externals = {'sol_sub_external_' + g for g in RETIRED_EXTERNAL_GOODS}
            hidden = short_lived | externals
            country.variables.update(dict.fromkeys(hidden | set(PANEL_FIELDS), 91))
            outcomes = []
            for human, enabled in ((True, True), (False, True), (False, False), (True, True)):
                country.human, rt.enabled = human, enabled
                rt.run('sol_solve_country_pop_demand', country)
                rt.run('gls_accumulate_panel_stats', country)
                if not revision:
                    self.assertFalse(hidden.intersection(country.variables), rt.target)
                    solver_outputs = {'sol_country_demand_solve_status', 'sol_country_demand_exact_status',
                                      'sol_country_demand_selected_strategy', 'sol_country_base_spending_total',
                                      *(f'sol_country_class_coefficient_{i}' for i in range(1, 5))}
                    self.assertEqual({k for k in country.variables if k.startswith(
                        ('sol_country_', 'sol_m_', 'sol_original_m_', 'sol_b_', 'sol_approx_', 'sol_demand_',
                         'sol_delta_', 'sol_pivot_abs_'))}, solver_outputs)
                    self.assertEqual(set(PANEL_FIELDS).intersection(country.variables), set(PANEL_FIELDS) if human else set())
                    removals = rt.operations['remove_variable']
                    rt.run('sol_retire_country_scratch', country)
                    self.assertEqual(rt.operations['remove_variable'], removals)
                self.assertFalse(rt.local_context)
                self.assertGreater(country.variables['sol_ls_sol'], 0)
                self.assertGreater(country.variables['sol_country_base_spending_total'], 0)
                excluded = hidden | (set() if human else set(PANEL_FIELDS))
                outcomes.append([{k: v for k, v in scope.variables.items()
                                  if isinstance(v, (int, float, str)) and k not in excluded}
                                 for scope in (country, *country.locations)])
                outcomes.append({key: [item.identity for item in items]
                                 for key, items in country.lists.items() if key.endswith('_goods_order')})
                outcomes.append({key: {item.identity: value for item, value in bucket.items()}
                                 for (owner, key), bucket in rt.scoped_maps.items() if owner == id(country)})
                outcomes.append({key: value for (key, owner), value in rt.maps.items()
                                 if owner == id(country) and key.startswith('gls_country_consumes_') and value > 0})
            if not revision:
                country.human = False
                country.variables.update(dict.fromkeys(hidden | set(PANEL_FIELDS), 91))
                rt.run('sol_clear_country_substitution', country)
                self.assertFalse((hidden | set(PANEL_FIELDS)).intersection(country.variables))
            snapshots.append(outcomes)
        self.assertEqual(*snapshots, template.target)

    def load_solver(self, rt, base):
        effects = ROOT / "src" / base / "in_game/common/scripted_effects"
        for path in (effects / "A_SOL_economy_effects.txt", effects / "B_SOL_country_demand_solver.txt"):
            for node in parse(path.read_text(encoding="utf-8-sig")):
                if node.key.startswith(("sol_location_", "sol_country_demand_", "sol_vertex_", "sol_solve_country_pop_demand")):
                    rt.effects[node.key] = node.value
        rt.effects["sol_country_demand_log_refresh"] = []

    def assert_refresh_lifetimes(self, rt, country, loc):
        country.human = True
        for pop in POPS:
            rt.maps[f"sol_market_good_spending_{pop}_wheat", id(loc.market)] = 1
        rt.sum_base_spending(loc.market)
        for size, strategy in ((1, 0), (5, 0), (5, 8)):
            stale = set(RETIRED) | set(SOLVER_SCRATCH) | {'sol_sub_external_' + g for g in rt.prices}
            country.variables.update(dict.fromkeys(stale, 91))
            while len(country.locations) < size:
                market = loc.market if len(country.locations) < 4 else None
                country.locations.append(Scope("location", owner=country, market=market,
                                               pops=loc.pops.copy(), variables={"input_nobles": 9}))
            for place in country.locations:
                place.variables.update(dict.fromkeys(RETIRED_LOCATION_VARS, 91))
                place.variables["sol_engel_local_goods_retired_v2"] = 1
            # Matrix replay tests the numerical selector. Force both downstream
            # outcomes here, including the fallback that skips final application.
            rt.effects["sol_country_demand_solve_approximation"] = parse(
                f"set_variable = {{ name = sol_country_demand_selected_strategy value = {strategy} }}")
            before_ordered = rt.operations["ordered_owned_location"]
            rt.run("sol_solve_country_pop_demand", country)
            self.assertFalse(stale.intersection(country.variables), rt.target)
            self.assertEqual(country.variables["sol_country_demand_selected_strategy"], strategy)
            self.assertEqual(rt.operations["ordered_owned_location"] - before_ordered, int(size >= 5))
            self.assertFalse(rt.local_context)
            self.assertFalse(getattr(rt, "local_maps", {}))
            for place in country.locations:
                self.assertFalse(set(place.variables).intersection(RETIRED_LOCATION_VARS), rt.target)
            for estate in POOLS:
                self.assertEqual(country.variables[f"sol_pp_{estate}_funds"], sum(
                    place.variables[f"sol_location_{estate}_liquid_funds"] for place in country.locations
                    if "sol_pp_ready" in place.variables))

    def assert_lazy_snapshot_parity(self, rt, country, loc, effect_paths):
        """Compare with the actual R4.2 target effects on the identical economic snapshot."""
        from copy import copy
        eager = copy(rt)
        eager.effects = rt.effects.copy()
        revision = 'b3ba2b9fe06e940260c54233e31a9d367f3a8788'
        for path in effect_paths:
            spec = f'{revision}:{path.relative_to(ROOT).as_posix()}'
            data = subprocess.check_output(['git', 'show', spec], cwd=ROOT)
            for node in parse(data.decode('utf-8-sig')):
                name = node.key.removeprefix('REPLACE:')
                if name.startswith(('sol_pp_', 'sol_engel_')):
                    eager.effects[name] = node.value
        for human in (True, False):
            country.human = human
            if not human:
                country.locations.extend(Scope('location', owner=country) for _ in range(4))
            loc.pops = dict(zip(POPS, (1.25, 3.5, 2, 5, 7.125, 4.25, 3)))
            for estate, funds in zip(POOLS, (8.73486, 0, 19.341, 6.71328, 3)):
                loc.variables['input_' + estate] = funds
            calls = rt.calls.copy()
            rt.run('sol_solve_country_pop_demand', country)
            self.assertEqual(rt.calls['sol_engel_begin_country_budget'] - calls['sol_engel_begin_country_budget'], int(human))
            for helper in ('sol_pp_accumulate_country', 'sol_engel_accumulate_budget_location'):
                self.assertEqual(rt.calls[helper] - calls[helper], int(human))
            self.assertEqual(rt.value('sol_pp_ready_display', country), int(human))
            self.assertEqual(rt.value('sol_engel_ready_display', country), int(human))
            self.assertNotIn('sol_engel_funds_prepared', loc.variables)
            for key in ('sol_pp_ready', 'sol_pp_ui_schema', 'sol_pp_total_basket', 'sol_pp_total_balance'):
                self.assertIn(key, loc.variables)
            old_loc = Scope('location', owner=country, market=loc.market,
                            pops=loc.pops.copy(), variables=loc.variables.copy())
            eager.run('sol_pp_prepare_location', old_loc)
            eager.run('sol_engel_prepare_budget_location', old_loc)
            # Live changes between anniversaries must leave every widget at the solved value.
            loc.pops = {'soldiers': 99}
            loc.variables['input_commoners'] = 2000
            before = loc.variables.copy()
            for estate in (*POOLS, 'total'):
                for family, fields in (('pp', (*PP_UI_FIELDS, 'funds', 'basket')),
                                       ('engel', ('funds', 'basket', 'sum', *CLASSES, *(c+'_share' for c in CLASSES)))):
                    for field in fields:
                        name = f'sol_{family}_{estate}_{field}'
                        self.assertAlmostEqual(rt.value(name+'_display', loc), old_loc.variables[name],
                                               places=5, msg=f'{rt.target} {human=} {name}')
                        if human:
                            self.assertAlmostEqual(rt.value(name+'_display', country), old_loc.variables[name],
                                                   places=5, msg='country ' + name)
            self.assertEqual(loc.variables, before)
            self.assertNotIn('sol_pp_nobles_cursor_left', before)
            self.assertNotIn('sol_engel_commoners_need', before)
            self.assertFalse(rt.local_context)
        # A second direct economic consumption must prepare fresh funds, even for an AI.
        count = rt.calls['sol_prepare_location_funds']
        rt.run('sol_compute_location_pop_demand', loc)
        self.assertEqual(rt.calls['sol_prepare_location_funds'], count + 1)
        self.assertEqual(rt.value('sol_pp_commoners_funds_display', loc), 2000)
        self.assertEqual(rt.value('sol_engel_ready_display', loc), 0)
        self.assertEqual(rt.value('sol_pp_ready_display', loc), 1)

        country.locations = [loc]

    def assert_jtg_hud_cached_display(self, runtime, country):
        """Expand the shipped JTG HUD caller plus its Engel child using composed getters."""
        sys.path[:0]=[str(ROOT/'ai_gui_assessment/renderer')]
        import json,os,re
        from gui import GuiDB,Expander,collect_files
        from engine import Engine
        from data import Evaluator,Formats,Loc,TextIcons
        from test_sol_engel_ui import bind_sorted_goods,visible_elements
        base=ROOT/'src/stable';jtg=ROOT/'src/sol_jtg_compatibility_submod'
        files=collect_files(mod_root=base)+list((jtg/'in_game/gui').rglob('*.gui'))
        db=GuiDB(files);log=[];ex=Expander(db,log);loc=Loc()
        for root in (base,jtg):
            for path in (root/'main_menu/localization/english').glob('*.yml'):
                for line in path.read_text(encoding='utf-8-sig').splitlines():
                    match=Loc.LINE_RE.match(line)
                    if match:loc.d[match[1]]=match[2].replace('\\n','\n')
        values={key:runtime.value(key,country) for key in runtime.script_values
                if key.startswith(('sol_pp_','sol_engel_')) and key.endswith('_display')}
        ev=Evaluator([(r"Player\.MakeScope\.ScriptValue\('((?:sol_pp_|sol_engel_)\w+)'\)",lambda m:values[m[1]]),
                      (r"Player\.GetGovernment\.GetEstateFromKey\('[^']+'\)\.ExistsForCountry",True),
                      (r"UIAction\.HasAnyClickModifierAvailable",False)],loc,log)
        bind_sorted_goods(ev,runtime,country,loc)
        engine=Engine(ex,ev,loc,Formats(),TextIcons(),1)
        path=jtg/'in_game/gui/SOL_lshud.gui'
        node=next(n for n in db.roots[str(path)] if n.key=='widget')
        hud=ex.build(node.key,node.value,{},str(path),node.line)
        def walk(element):
            yield element
            for child in element.children:yield from walk(child)
        section=next(e for e in walk(hud) if e.props.get('name')=='sol_lshud4_section_2')
        outer=ex.build_lazy(section.tooltipwidget)
        w,h=engine.measure(outer,None)['hint'];engine.place(outer,0,0,w,h)
        row=next(e for e in visible_elements(engine,outer) if e.props.get('name')=='sol_balance_estate_row_nobles')
        numeric=next(e for e in visible_elements(engine,row) if e.props.get('name')=='sol_balance_value')
        power=engine.text_of(numeric)
        expected=f"{100*values['sol_pp_nobles_balance_display']:.1f}%"
        self.assertIn(expected,power)
        child=ex.build_lazy(row.tooltipwidget)
        w,h=engine.measure(child,None)['hint'];engine.place(child,0,0,w,h)
        budget=next(e for e in visible_elements(engine,child) if e.props.get('name')=='sol_engel_budget_sum')
        amount=engine.text_of(budget)
        self.assertIn(f"{values['sol_engel_nobles_sum_display']:.2f}",amount)
        report={'caller':str(path),'target':'sol_jtg_compatibility_submod','power_text':power,'engel_budget_text':amount,
                'pp_ready':values['sol_pp_ready_display'],'engel_ready':values['sol_engel_ready_display'],
                'scope':'Offline actual generated base+JTG getters/effects/HUD caller; not native deployment acceptance'}
        if os.environ.get('SOL_PP_SCHEMA_PREVIEW_OUT'):
            out=Path(os.environ['SOL_PP_SCHEMA_PREVIEW_OUT']);out.mkdir(parents=True,exist_ok=True)
            (out/'jtg_actual_hud_dom.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

    @pytest.mark.slow
    def test_solve_order(self):
        text=(ROOT/'src/stable/in_game/common/scripted_effects/A_SOL_economy_effects.txt').read_text(encoding='utf-8-sig')
        effects={n.key:n.value for n in parse(text)}
        body=effects['sol_solve_country_pop_demand']
        keys=[n.key for n in body]
        self.assertLess(keys.index('gls_compute_savings_pressure'),keys.index('sol_refresh_country_substitution'))
        finish = next(i for i, node in enumerate(body) if node.key == 'if' and
                      any(child.key == 'sol_engel_finalize_country' for child in node.value))
        self.assertGreater(finish, keys.index('else'))

if __name__=='__main__': unittest.main()
