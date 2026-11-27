"""Enforce native market capabilities and execute the global diet bucket protocol."""
import sys
import unittest
import re
from pathlib import Path

if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')

from gen_market_unit_consumption import _load_good_rows
from test_sol_substitution import Runtime, Scope, CORE, parse
from sol_substitution import render_country_runtime


class MarketScopeTests(unittest.TestCase):
    def runtime(self):
        return Runtime(_load_good_rows())

    def country(self, market, amount=90, profile=0):
        country=Scope('country')
        location=Scope('location',owner=country,market=market,pops={'nobles':amount},
                       pop_objects=[Scope('pop',pop_kind='nobles',size=amount,identity=profile)])
        country.locations=[location]
        return country

    def assert_clean(self, runtime, countries):
        self.assertFalse(any(name.startswith('sol_diet_') for name,key in runtime.maps))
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
        first.diet={'cloth':1};second.diet={'cloth':-.8}
        runtime.run('sol_refresh_country_substitution',first)
        snapshot={k:v for k,v in first.variables.items() if k.startswith(('sol_sub_multiplier_','sol_good_effective_'))}
        location_map=dict(runtime.scoped_maps[(id(first.locations[0]),'sol_diet_loc_nobles')])
        runtime.run('sol_refresh_country_substitution',second)
        self.assertNotAlmostEqual(first.variables['sol_good_effective_cloth'],second.variables['sol_good_effective_cloth'])
        self.assertEqual(location_map,runtime.scoped_maps[(id(first.locations[0]),'sol_diet_loc_nobles')])
        runtime.run('sol_refresh_country_substitution',first)
        for key,value in snapshot.items():self.assertAlmostEqual(first.variables[key],value)
        self.assert_clean(runtime,[first,second])

    def test_profile_absent_from_another_market_is_skipped(self):
        runtime=self.runtime();runtime.profile_factors={0:{},1:{'wine':0}}
        markets=[runtime.market(dict.fromkeys(CORE,1)|{'cloth':weight}) for weight in (.5,2)]
        country=self.country(markets[0],90,0)
        other=self.country(markets[1],10,1).locations[0];other.owner=country;country.locations.append(other)
        runtime.run('sol_refresh_country_substitution',country)
        actual=country.variables['sol_sub_multiplier_cloth']
        independent=[]
        for market,amount,profile in zip(markets,(90,10),(0,1)):
            isolated=self.runtime();isolated.profile_factors=runtime.profile_factors
            clone=isolated.market(dict.fromkeys(CORE,1)|{'cloth':.5 if profile==0 else 2})
            member=self.country(clone,amount,profile);isolated.run('sol_refresh_country_substitution',member)
            independent.append(member.variables['sol_sub_multiplier_cloth'])
        self.assertAlmostEqual(actual,(90*independent[0]+10*independent[1])/100)
        self.assert_clean(runtime,[country])

    def test_old_directory_lost_market_disabled_and_empty_cleanup(self):
        for enabled,empty in ((True,False),(False,False),(True,True)):
            with self.subTest(enabled=enabled,empty=empty):
                runtime=self.runtime();old=runtime.market(dict.fromkeys(CORE,1));current=runtime.market(dict.fromkeys(CORE,1))
                country=self.country(current);country.lists={'sol_diet_refresh_markets':[old],'sol_diet_active_nobles':['sol_diet_0']}
                for field in ('population','need','daily','luxury'):
                    runtime.maps[(f'sol_diet_nobles_{field}_0',id(old))]=999
                runtime.enabled=enabled
                if empty:country.locations=[]
                runtime.run('sol_refresh_country_substitution',country)
                self.assert_clean(runtime,[country])

    def test_global_families_use_literal_dispatch_and_scalar_writes(self):
        text=render_country_runtime(_load_good_rows())
        self.assertIn('name = sol_diet_nobles_population_0 key = scope:sol_diet_market value = local_var:sol_diet_count',text)
        self.assertIn('sol_diet_collect_nobles_0 = yes',text)
        self.assertNotIn('profile = local_var:',text)
        self.assertNotIn('bucket_host',text)
        self.assertNotIn('variable_map(sol_diet_nobles_population|',text)
        self.assertNotRegex(text,r'"[^"\n]*(?:global_)?variable_map\([^"\n]*\$')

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
        self.assertIn('sol_diet_load_nobles_545',jtg_keys)
        self.assertIn('REPLACE:sol_diet_load_nobles_0 = {',text)
        self.assertIn('\nsol_diet_load_nobles_545 = {',text)


if __name__=='__main__':unittest.main()
