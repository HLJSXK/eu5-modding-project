"""Current-code HUN structural comparison, not a replay of missing market data."""
import csv, json, sys, inspect, textwrap, hashlib
from pathlib import Path
from collections import Counter
if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8',errors='replace')
ROOT=Path.cwd(); sys.path.insert(0,str(ROOT/'scripts'))
from test_sol_engel_runtime import EngelRuntime
from test_sol_substitution import Runtime,Scope,parse
from sol_substitution import CORE,POPS
from gen_market_unit_consumption import _load_good_rows
INPUT=Path('C:/Users/Hades/Documents/code/eu5-modding-project/tmp/hun_1337_0802_latest/locations.csv')
records=[r for r in csv.DictReader(INPUT.open(encoding='utf-8-sig')) if r['owner_tag']=='HUN']
rows=_load_good_rows()

class Bench(EngelRuntime):
    def __init__(self):
        super().__init__(); self.stack=[]; self.nodes=Counter(); self.atoms=Counter(); self.math=Counter(); self.reads=Counter(); self.event_category='substitution'
    def category(self, name=''):
        if any(n in self.stack for n in ('sol_prepare_location_funds','sol_engel_refresh_reference','sol_compute_location_pop_demand','sol_compute_substitute_unit_spending')): return 'base'
        if 'sol_engel_prepare_location' in self.stack and (name.endswith(('_basket','_y')) or name=='sol_engel_funds_prepared'): return 'base'
        return 'substitution'
    def record(self,key,value):
        name=next((n.value for n in value if n.key=='name'),'') if isinstance(value,list) else ''
        self.event_category=self.category(name)
        self.nodes[self.event_category]+=1
        if key in ('change_variable','change_local_variable'):
            self.math[self.event_category]+=sum(n.key in ('add','subtract','multiply','divide') for n in value)
    def run(self,effect,scope):
        self.stack.append(effect)
        try: super().run(effect,scope)
        finally: self.stack.pop()
    def test(self,node,scope):
        if node.key not in ('OR','AND','NOT','owner'):
            self.atoms[self.category(node.key.removeprefix('var:'))]+=1
        return super().test(node,scope)
    def value(self,node,scope,initial=0.):
        if isinstance(node,list): self.math[self.event_category]+=sum(n.key in ('add','subtract','multiply','divide') for n in node)
        if isinstance(node,str) and node.startswith(('market_price(','default_price(','global_variable_map(')):
            self.reads[node.split('(')[0]]+=1
        return super().value(node,scope,initial)
# Instrument only actually executed effects, retaining the existing interpreter control flow.
source=textwrap.dedent(inspect.getsource(Runtime.execute)).replace('self.operations[key] += 1','self.operations[key] += 1\n        self.record(key, val)')
namespace={}; exec(source,namespace); Bench.execute=namespace['execute']

def run(proposed):
    rt=Bench()
    c=Scope('country',human=True)
    markets={key:rt.market(dict.fromkeys(CORE,1.)) for key in {r['market_id'] for r in records}}
    for m in markets.values():
        m.prices=rt.prices.copy()
        for g,price,q in rows:
            for p in POPS:
                if round(q[p],5)>0: rt.maps[(f'sol_market_good_spending_{p}_{g}',id(m))]=round(q[p],5)*price
    for r in records:
        loc=Scope('location',owner=c,market=markets[r['market_id']],pops={p:float(r['population_'+p] or 0) for p in POPS})
        for estate in ('nobles','clergy','burghers','commoners','tribesmen'):
            loc.variables['input_'+estate]=float(r.get('sol_location_'+estate+'_liquid_funds') or 0)
        loc.variables['sol_location_final_demand_scale']=float(r.get('sol_location_final_demand_scale') or 1)
        c.locations.append(loc)
    if not proposed:
        # Reconstruct the previous denominator from current production AST;
        # the after case executes production effects without any injection.
        def remove_price_normalization(nodes):
            result=[]
            for n in nodes:
                if n.key=='set_local_variable' and isinstance(n.value,list) and any(x.key=='name' and str(x.value).startswith('sol_price_ratio_') for x in n.value):
                    continue
                if n.key=='remove_local_variable' and str(n.value).startswith('sol_price_ratio_'): continue
                if n.key=='multiply' and str(n.value).startswith('local_var:sol_price_ratio_'): continue
                if isinstance(n.value,list): n.value=remove_price_normalization(n.value)
                result.append(n)
            return result
        rt.effects['sol_refresh_country_substitution']=remove_price_normalization(rt.effects['sol_refresh_country_substitution'])
    rt.run('sol_refresh_country_substitution',c)
    for loc in c.locations: rt.run('sol_compute_location_pop_demand',loc)
    rt.run('sol_engel_finalize_country',c)
    return dict(nodes=dict(rt.nodes),condition_atoms=dict(rt.atoms),arithmetic=dict(rt.math),reads=dict(rt.reads),economic_sha256=hashlib.sha256(json.dumps(c.variables,sort_keys=True).encode()).hexdigest())
before=run(False); after=run(True)
assert before['economic_sha256']==after['economic_sha256'], 'Neutral scenario must preserve the economic result'
assert after['nodes']['substitution']-before['nodes']['substitution']==448
assert after['condition_atoms']['substitution']-before['condition_atoms']['substitution']==224
assert after['arithmetic']['substitution']-before['arithmetic']['substitution']==1388
assert before['nodes']['base']==after['nodes']['base']
# Re-evaluate unchanged solver and SOL support from CURRENT generated effects.
old=ROOT/'docs/analysis/hun_engel_cost_20261111/count_base_solver.py'
ns={'__file__':str(old),'__name__':'structural_bounds'}
exec(old.read_text(encoding='utf-8').split('spending=json.loads')[0],ns)
bounds=ns['bounds']; L=len(records)
base_names=['sol_compute_location_pop_demand','sol_ls_accumulate_country_living_standard']
solver=bounds('sol_solve_country_pop_demand_solver',base_names+['sol_ls_reset_country_living_standard','sol_ls_finalize_country_living_standard'])
# Added base support excludes the already executed location computation and funds.
support=L*sum(bounds(n)[1] for n in ('sol_compute_location_living_standard','sol_ls_accumulate_country_living_standard'))
support+=sum(bounds(n)[1] for n in ('sol_ls_reset_country_living_standard','sol_ls_finalize_country_living_standard','sol_ls_finalize_country_living_standard_yoy','gls_compute_savings_pressure'))
support+=L*(1+bounds('sol_apply_location_living_standard_modifiers')[1])+1

def category_totals(x):
    return {'base':x['nodes'].get('base',0)+x['condition_atoms'].get('base',0)+support,
            'solver':solver[1]+4*L+4,
            'substitution':x['nodes'].get('substitution',0)+x['condition_atoms'].get('substitution',0)}
a=category_totals(before); b=category_totals(after)
report={'comparison':'before = current AST with only price normalization removed; after = unmodified production AST','date':'2026-11-14','save':'1337.8.2.9, game 1.3.11','scenario':'Saved HUN population, markets and funds; assumed full supply, market prices=base prices, E=1. Not actual price replay. Solver/SOL support use current-code conservative branch bounds.',
'locations':L,'markets':len({r['market_id'] for r in records}),'counter_unit':'effect statements + atomic conditions; arithmetic and reads reported separately, never added to statement counts',
'before':before,'after':after,'base_support_upper':support,'solver_bounds':solver,'before_by_category':a,'after_by_category':b,
'node_percent_by_category':{k:100*(b[k]-a[k])/a[k] for k in a},'total_before':sum(a.values()),'total_after':sum(b.values()),'total_node_percent':100*(sum(b.values())-sum(a.values()))/sum(a.values()),
'substitution_arithmetic_percent':100*(after['arithmetic']['substitution']-before['arithmetic']['substitution'])/before['arithmetic']['substitution'],
'source_hashes':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ('scripts/sol_substitution.py','scripts/sol_engel_runtime.py','src/stable/in_game/common/scripted_effects/A_SOL_economy_effects.txt','src/stable/in_game/common/scripted_effects/B_SOL_country_demand_solver.txt')},'original_save_exists':Path('C:/Users/Hades/Documents/Paradox Interactive/Europa Universalis V/save games/SP_HUN_1337_08_02_5b80b576-ad9c-47a3-a60f-50060f6a43a7.eu5').exists(),'missing_replay_fields':['per-market per-good actual price','per-market per-good supply/support','per-country per-good external effective demand multiplier'],'input_sha256':hashlib.sha256(INPUT.read_bytes()).hexdigest()}
print(json.dumps(report,indent=2))
(ROOT/'docs/analysis/market_budget_cost_20261114/production_counts.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
