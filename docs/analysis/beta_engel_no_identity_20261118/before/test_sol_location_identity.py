"""User-approved location approximation: execute real generated identity formulas."""
import sys
import unittest
from collections import Counter
from types import SimpleNamespace
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from test_sol_substitution import Runtime, Scope
from pdx import parse
import test_sol_diet_profiles as diet_tests
from gen_market_unit_consumption import _load_good_rows
from sol_substitution import render_diet_location_cache, diet_location_schema, render_country_runtime, render_location_spending

class IdentityRuntime(Runtime):
    def value(self, node, scope, initial=0.):
        if isinstance(node, str):
            if node in ('dominant_culture','dominant_religion'):
                return getattr(scope,node)
            if node in ('sol_diet_culture_id','sol_diet_religion_id','sol_diet_profile_id'):
                self.operations['identity:'+node] += 1
                return self.value(self.script_values[node],scope)
        if isinstance(node,list):
            value=initial; taken=False
            for op in node:
                if op.key in ('if','else_if','else'):
                    if op.key=='if': taken=False
                    if not taken and (op.key=='else' or self.condition(next(n.value for n in op.value if n.key=='limit'),scope)):
                        value=self.value([n for n in op.value if n.key!='limit'],scope,value);taken=True
                else: value=super().value([op],scope,value)
            return value
        return super().value(node,scope,initial)

    def test(self,node,scope):
        if node.key in ('dominant_culture','dominant_religion'):
            target=getattr(scope,node.key)
            if isinstance(node.value,list): return target is not None and self.condition(node.value,target)
            return target is not None and target.name==node.value.split(':',1)[1]
        if node.key=='has_culture_group': return node.value.split(':',1)[1] in scope.groups
        return super().test(node,scope)

class LocationIdentityTests(unittest.TestCase):
    def setUp(self):
        diet_tests.DietFixtureTests.setUp(self)
        self.rt=IdentityRuntime(_load_good_rows())
        self.rt.effects.update({n.key:n.value for n in parse(render_diet_location_cache(self.diets))})
        self.rt.script_values.update({n.key:n.value for n in parse(self.diets.render_location_profile_value())})

    def location(self):
        return Scope('location',pops={'nobles':90,'clergy':10,'laborers':7,'peasants':8,'soldiers':9,'tribesmen':0,'slaves':500},
            dominant_culture=SimpleNamespace(name='a',groups={'g','h'}),
            dominant_religion=SimpleNamespace(name='faith'))

    def vector(self,loc,pop):
        bucket=self.rt.scoped_maps[(id(loc),'sol_diet_loc_'+pop)]
        self.assertEqual(len(bucket),1)
        key,count=next(iter(bucket.items()))
        return self.diets.profiles[int(key.split('_')[-1])],count

    def test_real_location_links_clergy_and_fragment_independence(self):
        loc=self.location();loc.pop_objects=[object()]
        self.rt.run('sol_diet_cache_location',loc)
        self.assertEqual(self.vector(loc,'nobles'),({'tea':1.5,'wine':0.},90))
        self.assertEqual(self.vector(loc,'clergy'),({'tea':4.5,'wine':0.,'incense':10.},10))
        self.assertEqual(self.vector(loc,'laborers')[1],7)
        self.assertNotIn((id(loc),'sol_diet_loc_slaves'),self.rt.scoped_maps)
        self.assertEqual(self.rt.operations['identity:sol_diet_culture_id'],2)
        self.assertEqual(self.rt.operations['identity:sol_diet_religion_id'],2)
        self.assertFalse(self.rt.local_context)
        old={name:dict(values) for (owner,name),values in self.rt.scoped_maps.items() if owner==id(loc)}
        loc.pop_objects=[object() for _ in range(70)]
        self.rt.run('sol_diet_cache_location',loc)
        self.assertEqual(old,{name:dict(values) for (owner,name),values in self.rt.scoped_maps.items() if owner==id(loc)})
        loc.dominant_culture=SimpleNamespace(name='c',groups={'h'})
        self.rt.run('sol_diet_cache_location',loc)
        self.assertEqual(self.vector(loc,'nobles'),({'tea':.5},90))

    def test_missing_links_neutral_and_legacy_schema_retirement(self):
        loc=self.location();loc.dominant_culture=None;loc.dominant_religion=None
        loc.variables['sol_diet_location_cached']=1
        loc.variables['sol_diet_location_schema']=-1
        self.rt.scoped_maps[(id(loc),'sol_diet_loc_nobles')]={'flag:sol_diet_99999':90}
        self.rt.run('sol_diet_cache_location',loc)
        self.assertEqual(self.vector(loc,'nobles'),({},90))
        self.assertNotIn('sol_diet_location_cached',loc.variables)
        self.assertEqual(loc.variables['sol_diet_location_schema'],diet_location_schema(self.diets))
        self.rt.run('sol_diet_clear_location',loc)
        self.assertNotIn('sol_diet_location_schema',loc.variables)
        self.assertFalse(any(self.rt.scoped_maps.values()))

    def test_full_production_collector_and_stale_consumer(self):
        from sol_diet_profiles import load_target_profiles
        from sol_substitution import CORE
        diet=load_target_profiles()
        rt=IdentityRuntime(_load_good_rows());rt.profile_factors=diet.profiles
        rt.script_values.update({n.key:n.value for n in parse(diet.render_location_profile_value())})
        country=Scope('country');market=rt.market(dict.fromkeys(CORE,1))
        # Independent expected prohibition: the checked-in Sunni religion forbids wine.
        loc=Scope('location',owner=country,market=market,pops={'nobles':90,'clergy':10},
                  dominant_culture=None,dominant_religion=SimpleNamespace(name='sunni'))
        country.locations=[loc];loc.pop_objects=[object() for _ in range(45)]
        rt.run('sol_refresh_country_substitution',country)
        self.assertEqual(rt.operations['identity:sol_diet_culture_id'],2)
        self.assertEqual(rt.operations['identity:sol_diet_religion_id'],2)
        for pop in ('nobles','clergy'):
            key,amount=next(iter(rt.scoped_maps[(id(loc),'sol_diet_loc_'+pop)].items()))
            self.assertEqual(diet.profiles[int(key.split('_')[-1])].get('wine'),0)
            self.assertEqual(amount,loc.pops[pop])
        # A legacy/other-target schema and poisoned map must be rebuilt by the consumer.
        loc.variables['sol_diet_location_cached']=1
        loc.variables['sol_diet_location_schema']=-1
        rt.scoped_maps[(id(loc),'sol_diet_loc_nobles')]={'flag:sol_diet_99999':90}
        for good,price,q in _load_good_rows():
            for pop in loc.pops: rt.maps[(f'sol_market_good_spending_{pop}_{good}',id(market))]=q[pop]*price
        before=rt.operations['identity:sol_diet_culture_id']
        rt.run('sol_compute_substitute_unit_spending',loc)
        self.assertEqual(rt.operations['identity:sol_diet_culture_id']-before,2)
        self.assertEqual(loc.variables['sol_diet_location_schema'],diet_location_schema(diet))
        self.assertNotIn('sol_diet_location_cached',loc.variables)
        self.assertNotIn('flag:sol_diet_99999',rt.scoped_maps[(id(loc),'sol_diet_loc_nobles')])
        loc.variables.pop('sol_diet_location_schema')
        before=rt.operations['identity:sol_diet_culture_id']
        rt.run('sol_compute_substitute_unit_spending',loc)
        self.assertEqual(rt.operations['identity:sol_diet_culture_id']-before,2)
        self.assertEqual(loc.variables['sol_diet_location_schema'],diet_location_schema(diet))
        self.assertNotIn('sol_diet_cache_valid',rt.local_context)
        self.assertFalse(rt.local_context)
        rt.run('sol_clear_country_substitution',country)
        self.assertNotIn('sol_diet_location_schema',loc.variables)
        self.assertNotIn('sol_diet_location_cached',loc.variables)

    def test_actual_base_plus_jtg_collector_uses_location(self):
        from test_sol_jtg_substitution import JtgRuntime
        from sol_diet_profiles import load_target_profiles
        rt=JtgRuntime();rt.__class__=IdentityRuntime
        diet=load_target_profiles('sol_jtg_compatibility_submod')
        rt.script_values.update({n.key:n.value for n in parse(diet.render_location_profile_value())})
        country=Scope('country');market=rt.market(dict.fromkeys(rt.prices,1))
        loc=Scope('location',owner=country,market=market,pops={'nobles':9,'clergy':3},
                  dominant_religion=SimpleNamespace(name='sunni'))
        country.locations=[loc];loc.pop_objects=[object()]
        rt.run('sol_refresh_country_substitution',country)
        first=dict(country.variables)
        self.assertEqual(loc.variables['sol_diet_location_schema'],diet_location_schema(diet))
        self.assertEqual(rt.operations['identity:sol_diet_culture_id'],2)
        for pop in ('nobles','clergy'):
            key,count=next(iter(rt.scoped_maps[(id(loc),'sol_diet_loc_'+pop)].items()))
            self.assertEqual(diet.profiles[int(key.split('_')[-1])].get('wine'),0)
            self.assertEqual(count,loc.pops[pop])
        loc.pop_objects=[object() for _ in range(85)]
        rt.run('sol_refresh_country_substitution',country)
        self.assertEqual(country.variables['sol_sub_perf_refresh_count'],first['sol_sub_perf_refresh_count']+1)
        self.assertEqual({k:v for k,v in first.items() if k!='sol_sub_perf_refresh_count'},
                         {k:v for k,v in country.variables.items() if k!='sol_sub_perf_refresh_count'})
        self.assertFalse(rt.local_context)

    def test_no_pop_walk_and_empty_location_skips_identity(self):
        source=render_country_runtime(_load_good_rows())+render_location_spending(_load_good_rows())
        self.assertNotIn('every_pop',source);self.assertNotIn('pop_size',source)
        loc=self.location();loc.pops={}
        self.rt.run('sol_diet_cache_location',loc)
        self.assertEqual(self.rt.operations['identity:sol_diet_culture_id'],0)
        self.assertFalse(self.rt.local_context)

if __name__=='__main__': unittest.main()
