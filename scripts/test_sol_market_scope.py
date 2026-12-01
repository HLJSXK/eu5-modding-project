"""Enforce native market capabilities and verify country substitution isolation."""
import sys
import unittest
import re
from pathlib import Path

if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')

from gen_market_unit_consumption import _load_good_rows
from test_sol_substitution import Runtime, Scope, CORE, parse, shipped_market_refresh


def tokens(nodes):
    for node in nodes:
        yield node.key
        if isinstance(node.value, list):
            yield from tokens(node.value)
        else:
            yield node.value


class MarketScopeTests(unittest.TestCase):
    def runtime(self):
        return Runtime(_load_good_rows())

    def country(self, market, amount=90):
        country=Scope('country')
        location=Scope('location',owner=country,market=market,pops={'nobles':amount})
        country.locations=[location]
        return country

    def assert_clean(self, runtime, countries):
        self.assertFalse(any(name.startswith(('sol_diet_', 'sol_engel_adjusted_', 'sol_sub_market_population_', 'sol_obs_sub_')) for name,key in runtime.maps))
        for country in countries:
            self.assertFalse(any(name.startswith('sol_diet_') for name in country.lists))
        self.assertFalse(runtime.local_context)

    def test_pre_fix_market_bucket_excerpt_is_rejected(self):
        runtime=self.runtime();market=runtime.market(dict.fromkeys(CORE,1))
        country=self.country(market)
        # Exact operation/entry scope emitted before the repair; the old float fixture accepted it.
        legacy=parse('legacy = { every_market_present_in_country = { clear_variable_map = sol_diet_nobles_population } }')[0]
        runtime.effects['legacy']=legacy.value
        with self.assertRaisesRegex(AssertionError,'market Stores Variables: no'):
            runtime.run('legacy',country)
        for operation in ('set_variable = { name = x value = 1 }',
                          'add_to_variable_map = { name = x key = flag:a value = 1 }',
                          'every_key_in_variable_map = { variable = x }'):
            runtime.effects['legacy']=parse('legacy = { '+operation+' }')[0].value
            with self.assertRaisesRegex(AssertionError,'market Stores Variables: no'):
                runtime.run('legacy',market)

    def test_new_generated_refresh_reaches_size_auto_modifier_and_hud(self):
        runtime=self.runtime();market=runtime.market(dict.fromkeys(CORE,1)|{'cloth':.5})
        country=self.country(market)
        runtime.run('sol_refresh_country_substitution',country)
        size=country.variables['sol_sub_size_cloth']
        self.assertNotEqual(size,0)
        self.assertAlmostEqual(size,runtime.auto_strength('cloth',country))
        icons=[v for k,v in country.variables.items() if k.startswith('sol_sub_hud_good_')]
        self.assertIn('SOL_LSHUD_GOOD_ICON_leather',icons)
        self.assertFalse(market.variables)
        self.assert_clean(runtime,[country])

    def test_shared_market_countries_refresh_without_leaking_population(self):
        runtime=self.runtime();market=runtime.market(dict.fromkeys(CORE,1)|{'cloth':.5})
        first=self.country(market,90);second=self.country(market,7)
        first.locations[0].pops.update(laborers=11, soldiers=7)
        second.locations[0].pops = {'peasants': 15}
        for pop in ('tribesmen', 'laborers', 'peasants', 'soldiers'):
            for category in ('need', 'daily', 'luxury'):
                runtime.maps['sol_engel_adjusted_'+pop+'_'+category, id(market)] = 99
        runtime.maps['sol_sub_market_population_tribesmen', id(market)] = 123
        runtime.run('sol_engel_clear_maps', first)
        self.assert_clean(runtime, [first])
        first.external={'cloth':1};second.external={'cloth':-.8}
        runtime.run('sol_refresh_country_substitution',first)
        self.assert_clean(runtime, [first])
        snapshot={k:v for k,v in first.variables.items() if k.startswith(('sol_sub_multiplier_','sol_good_effective_'))}
        runtime.run('sol_refresh_country_substitution',second)
        self.assert_clean(runtime, [second])
        self.assertNotAlmostEqual(first.variables['sol_good_effective_cloth'],second.variables['sol_good_effective_cloth'])
        runtime.run('sol_refresh_country_substitution',first)
        for key,value in snapshot.items():self.assertAlmostEqual(first.variables[key],value)
        self.assert_clean(runtime,[first,second])

    def test_multiple_markets_match_population_weighted_results(self):
        runtime=self.runtime()
        markets=[runtime.market(dict.fromkeys(CORE,1)|{'cloth':weight}) for weight in (.5,2)]
        country=self.country(markets[0],90)
        other=self.country(markets[1],10).locations[0];other.owner=country;country.locations.append(other)
        runtime.run('sol_refresh_country_substitution',country)
        actual=country.variables['sol_sub_multiplier_cloth']
        independent=[]
        for weight,amount in ((.5,90),(2,10)):
            isolated=self.runtime()
            clone=isolated.market(dict.fromkeys(CORE,1)|{'cloth':weight})
            member=self.country(clone,amount);isolated.run('sol_refresh_country_substitution',member)
            independent.append(member.variables['sol_sub_multiplier_cloth'])
        self.assertAlmostEqual(actual,(90*independent[0]+10*independent[1])/100)
        self.assert_clean(runtime,[country])

    def test_actual_old_quoted_value_and_guard_parameters_are_rejected(self):
        runtime=self.runtime();country=Scope('country')
        for body in (
            'set_local_variable = { name = count value = "global_variable_map(sol_diet_$pop$_population_$profile$|scope:sol_diet_market)" }',
            'if = { limit = { "global_variable_map(sol_diet_nobles_population_$profile$|scope:sol_sub_market)" > 0 } }',
        ):
            runtime.effects['old_macro']=parse('old_macro = { '+body+' }')[0].value
            runtime.effects['old_entry']=parse('old_entry = { old_macro = { pop = nobles profile = 93 } }')[0].value
            with self.assertRaisesRegex(AssertionError,'quoted map/scope expression'):
                runtime.run('old_entry',country)

    def test_all_five_targets_have_no_parameterized_quoted_map_reads(self):
        root=Path(__file__).resolve().parents[1]/'src'
        for target in ('stable','sol_standalone','sol_pp_compatibility_submod','sol_mnt_compatibility_submod','sol_jtg_compatibility_submod'):
            for folder in ('scripted_effects','script_values'):
                for path in (root/target/'in_game/common'/folder).glob('*.txt'):
                    text=path.read_text(encoding='utf-8-sig')
                    self.assertNotRegex(text,r'"[^"\n]*(?:global_)?variable_map\([^"\n]*\$',str(path))

    def test_five_shipped_targets_keep_one_group_pass_and_sparse_collection(self):
        root = Path(__file__).resolve().parents[1] / 'src'
        packages = {
            'stable': 'C_SOL_substitution.txt',
            'sol_standalone': 'C_SOL_substitution.txt',
            'sol_pp_compatibility_submod': 'zz_A_SOL_economy_effects.txt',
            'sol_mnt_compatibility_submod': 'zz_SOL_MnT_compat_effects.txt',
            'sol_jtg_compatibility_submod': 'zz_SOL_JTG_substitution.txt',
        }
        for target, filename in packages.items():
            with self.subTest(target=target):
                path = root / target / 'in_game/common/scripted_effects' / filename
                effects = {n.key.removeprefix('REPLACE:'): n.value for n in parse(path.read_text(encoding='utf-8-sig'))}
                refresh = effects['sol_refresh_country_substitution']
                paths = next(n.value for n in refresh if n.key == 'if' and
                             any(x.key == 'else_if' and 'local_var:sol_sub_market_count' in tokens(x.value) for x in n.value))
                for kind, op in [('if', 'change_local_variable'), ('else_if', 'add_to_global_variable_map')]:
                    path = next(n.value for n in paths if n.key == kind and 'every_owned_location' in tokens(n.value))
                    locations = next(n.value for n in path if n.key == 'every_owned_location')
                    self.assertIn('exists', set(tokens(locations[0].value)))
                    guards = {}
                    heat_guards = set()
                    for branch in (n for n in locations if n.key == 'if'):
                        guard, *checks = branch.value[0].value
                        if guard.key == 'has_variable':
                            good = guard.value.removeprefix('sol_obs_x_')
                            positive, = checks
                            self.assertEqual((guard.value, positive.key, positive.op, positive.value),
                                             (f'sol_obs_x_{good}', f'var:sol_obs_x_{good}', '>', '0'))
                            heat_guards.add(good)
                            if kind == 'if':
                                self.assertIn(f'sol_obs_heat_{good}', set(tokens(branch.value)))
                            else:
                                self.assertIn(f'sol_obs_sub_heat_{good}', set(tokens(branch.value)))
                            continue
                        self.assertFalse(checks)
                        self.assertEqual((guard.op, guard.value), ('>', '0'))
                        guards[guard.key] = sum(n.key == op for n in branch.value)
                    self.assertEqual(heat_guards, {'coffee', 'tea', 'tobacco'})
                    self.assertEqual(guards, {'num_pop_type:nobles': 4, 'num_pop_type:clergy': 4,
                                     'num_pop_type:burghers': 4, 'num_pop_type:laborers': 1,
                                     'num_pop_type:peasants': 1, 'num_pop_type:soldiers': 1,
                                     'local_commoner_population': 4})
                    if kind == 'if':
                        self.assertNotIn('global_variable_map', ' '.join(tokens(path)))
                        self.assertIn('scope:sol_sub_single_market', ' '.join(tokens(path)))
                    else:
                        market = [n.value for n in path if n.key == 'every_market_present_in_country'][-1]
                        self.assertEqual(market[-1].key, 'sol_sub_allocate_market')
                        self.assertEqual(
                            {field.value for node in market[:-1] if node.key == 'if'
                             for child in node.value if child.key == 'remove_from_global_variable_map'
                             for field in child.value if field.key == 'name' and field.value.startswith('sol_obs_sub_')},
                            {f'sol_obs_sub_heat_{good}' for good in heat_guards})
                self.assertNotIn('sol_sub_group_count', ' '.join(tokens(refresh)))
                world = next(n.value for n in shipped_market_refresh(target) if n.key == 'every_market_in_world')
                self.assertEqual(sum(n.key == 'set_local_variable' and n.value[0].value == 'sol_sub_group_count'
                                     for n in world), 20)
                allocation = effects['sol_sub_allocate_market']
                self.assertEqual(
                    {field.value for node in allocation if node.key == 'if'
                     for child in node.value if child.key == 'set_local_variable'
                     for field in child.value if field.key == 'name' and field.value.startswith('sol_obs_budget_')},
                    {'sol_obs_budget_luxury_drinks', 'sol_obs_budget_intoxicants'})
                index, = [i for i, n in enumerate(allocation)
                          if n.key == 'if' and 'is_human' in tokens(n.value[0].value)]
                self.assertEqual(allocation[index+1].key, 'else')
                ai = allocation[index+1].value
                self.assertNotIn('default_price(', ' '.join(tokens(ai)))
                self.assertNotIn('is_human', ' '.join(tokens(ai)))
                self.assertNotIn('sol_sub_external_', ' '.join(tokens(allocation)))
                self.assertNotIn('sol_sub_perf_human', ' '.join(tokens(allocation)))
                good_branches = [n for n in ai if n.key == 'if' and
                                 n.value[0].value[0].key.startswith(('global_variable_map(', 'local_var:sol_obs_gr_'))]
                expected_goods = 86 if 'jtg' in target else 56  # PP replaces lumber with silk.
                self.assertEqual(len(good_branches), expected_goods)
                for n in good_branches:
                    if n.value[0].value[0].key.startswith(('global_variable_map(sol_market_sub_gr_', 'local_var:sol_obs_gr_')):
                        self.assertEqual([op.key for op in n.value], ['limit', 'change_local_variable', 'change_local_variable'])
                tooltip = (root / 'stable/in_game/gui/SOL_map_tooltips.gui').read_text(encoding='utf-8-sig')
                self.assertIn("sol_substitute_wheat_display", tooltip)
                self.assertNotIn("sol_sub_hud_good_", tooltip)

    def test_missing_or_wrong_marker_in_second_market_rebuilds_world_once(self):
        rt = self.runtime()
        rt.effects['sol_oos_trace_global'] = []
        rt.effects['sol_refresh_market_pop_demand_maps'] = shipped_market_refresh('stable')
        first, second = (rt.market(dict.fromkeys(CORE, 1)) for _ in range(2))
        country = self.country(first)
        country.locations.append(Scope('location', owner=country, market=second))
        marker = ('sol_market_substitute_cache', id(second))
        original = {key: val for key, val in rt.maps.items() if key[0].startswith('sol_market_sub_') and key[1] == id(second)}
        self.assertTrue(all(v > 0 for v in original.values()))
        for stale in (None, 1, 4202, 4203, 4204):
            second.supply = {} if stale is None else dict.fromkeys(CORE, 1)
            if stale is None:
                rt.maps.pop(marker)
            else:
                rt.maps[marker] = stale
            before = rt.operations['every_market_in_world']
            for _ in range(2):
                rt.run('sol_refresh_country_substitution', country)
            self.assertEqual(rt.maps[marker], 4201)
            self.assertEqual({k: rt.maps[k] for k in original}, original if second.supply else dict.fromkeys(original, 0))
            self.assertEqual(rt.operations['every_market_in_world'] - before, 1)
            self.assert_clean(rt, [country])


    def test_jtg_literal_helpers_replace_only_existing_base_entries(self):
        root=Path(__file__).resolve().parents[1]/'src'
        base=(root/'stable/in_game/common/scripted_effects/C_SOL_substitution.txt').read_text(encoding='utf-8-sig')
        text=(root/'sol_jtg_compatibility_submod/in_game/common/scripted_effects/zz_SOL_JTG_substitution.txt').read_text(encoding='utf-8-sig')
        base_keys=set(re.findall(r'(?m)^(sol_\w+)\s*=\s*\{',base))
        jtg_keys=[]
        for replacement,key in re.findall(r'(?m)^(REPLACE:)?(sol_\w+)\s*=\s*\{',text):
            self.assertEqual(bool(replacement),key in base_keys,key)
            jtg_keys.append(key)
        self.assertEqual(len(jtg_keys),len(set(jtg_keys)))


if __name__=='__main__':unittest.main()
