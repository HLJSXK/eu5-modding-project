import sys,csv,json,re,math
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'ai_gui_assessment/renderer'))
from pdx import parse
rows=[r for r in csv.DictReader((HERE/'inputs/locations.csv').open(encoding='utf-8-sig')) if r['owner_tag']=='HUN']
L=len(rows);C=sum(float(r['sol_location_baseline_total_spending'] or 0)>.00001 for r in rows)
effects={}
for f in (ROOT/'src/stable/in_game/common/scripted_effects').glob('*.txt'):
 for n in parse(f.read_text(encoding='utf-8-sig')):
  if isinstance(n.value,list):effects[n.key]=n.value
skip=set();unknown=Counter()
def cond(ns):
 return sum(cond(n.value) if isinstance(n.value,list) and (n.key in ('OR','AND','NOT','owner','location') or n.key.startswith('scope:')) else 1 for n in ns)
def walk(ns,upper,stack=()):
 total=0; index=0
 while index<len(ns):
  n=ns[index]; index+=1; k=n.key; v=n.value
  if k in ('limit','order_by','max','min','check_range_bounds'):continue
  if k=='if':
   chain=[n]
   while index<len(ns) and ns[index].key in ('else_if','else'):
    chain.append(ns[index]);index+=1
   paths=[];guards=0
   for branch in chain:
    conditions=next((x.value for x in branch.value if x.key=='limit'),[])
    guards+=cond(conditions)
    paths.append(guards+walk(branch.value,upper,stack))
   if chain[-1].key!='else':paths.append(guards)
   total+=max(paths) if upper else min(paths)
  elif k in effects:
   total+=1
   if k not in skip:
    if k in stack:raise RuntimeError('recursive '+str(stack+(k,)))
    total+=walk(effects[k],upper,stack+(k,))
  elif k.startswith('every_') or k.startswith('ordered_'):
   if k=='every_owned_location':count=L
   elif k=='ordered_owned_location':count=C
   elif k=='every_buildings_in_location':count=0;unknown['building_iterator']+=1
   else:raise RuntimeError('unknown iterator '+k)
   total+=1+count*(cond(next((x.value for x in v if x.key=='limit'),[]))+walk(v,upper,stack))
  elif isinstance(v,list) and (k in ('owner','owner ?=','location','market','hidden_effect','root','prev') or k.startswith('scope:')):
   total+=1+walk(v,upper,stack)
  else:total+=1
 return total

def bounds(name,excluded=()):
 global skip
 skip=set(excluded)
 return [walk(effects[name],u,(name,)) for u in (False,True)]
spending=json.loads((HERE/'substitution_cost.json').read_text(encoding='utf-8'))['spending_child_only']['total']
base_names=['sol_compute_location_pop_demand','sol_ls_accumulate_country_living_standard']
base={n:bounds(n,['sol_compute_substitute_unit_spending']) for n in base_names}
base['sol_ls_finalize_country_living_standard']=bounds('sol_ls_finalize_country_living_standard')
base['sol_ls_reset_country_living_standard']=bounds('sol_ls_reset_country_living_standard')
solver=bounds('sol_solve_country_pop_demand_solver',base_names+['sol_ls_reset_country_living_standard','sol_ls_finalize_country_living_standard'])
savings=bounds('gls_compute_savings_pressure')
maintenance=bounds('sol_count_location_estate_buildings')
ls_apply=bounds('sol_apply_location_living_standard_modifiers')
types=('nobles','clergy','burghers','laborers','peasants','soldiers')
pools=(('nobles',),('clergy',),('burghers',),('laborers','peasants','soldiers'))
active_types=sum(float(r['population_'+t] or 0)>0 for r in rows for t in types)
active_pools=sum(any(float(r['population_'+t] or 0)>0 for t in pool) for r in rows for pool in pools)
engel_effects=2*4*L+active_types+active_pools
engel_conditions=(6+4)*L
assert engel_effects+engel_conditions==5142
report={'engel_base_details':{'B0_reset_and_cleanup':2*4*L,'nonzero_type_accumulate':active_types,'active_pool_normalize':active_pools,'presence_conditions':engel_conditions},'L':L,'classified':C,'unit':'effect node + condition atom; expression internals not counted','method':'branch-chain lower/min and upper/max with cumulative guards; independent ifs maximize independently; structural estimate, not economic execution','base_per_location':base,'base_total':[L*sum(base[n][i] for n in base_names)+base['sol_ls_finalize_country_living_standard'][i]+base['sol_ls_reset_country_living_standard'][i]+spending+L*(1+ls_apply[i])+1+savings[i] for i in (0,1)],'country_savings_once':savings,'solver_total':[solver[i]+(4*L+4 if i else 3) for i in (0,1)],'solver_driver_bounds_before_modifier_application':solver,'living_standard_modifier_application_per_location':ls_apply,'maintenance_annual_per_location_excluding_buildings':maintenance,'annual_maintenance_total_excluding_native_building_visits':[L*maintenance[i] for i in (0,1)],'per_native_building_visit_bounds':[5,15],'spending_exact_structural_scenario':spending,'engel_added_base_model':engel_effects+engel_conditions,'engel_added_solver':0,'unknown':dict(unknown)}
print(json.dumps(report,indent=2));(HERE/'base_solver_counts.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
