"""One-off R9 exact-delta and shipped-file execution audit; not a product test."""
import copy, hashlib, json, pathlib, re, sys, zipfile
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ROOT = pathlib.Path.cwd()
HERE = ROOT / 'docs/analysis/engel_display_stats_isolation_r9_20261118'
sys.path.insert(0, str(ROOT/'scripts'))
from test_sol_substitution import Scope, parse
from test_sol_engel_runtime import EngelRuntime
from gen_market_unit_consumption import _load_good_rows
from sol_diet_profiles import load_target_profiles
SHA = lambda b: hashlib.sha256(b).hexdigest()
ARCHIVE = zipfile.ZipFile(HERE/'before.zip')
CHANGED = json.loads((HERE/'changed_files.json').read_text())
HELPERS = {'sol_engel_reset_country_targets', 'sol_engel_publish_country_targets', 'sol_engel_initialize_goods_metadata', 'sol_engel_prepare_budget_location', 'sol_engel_finalize_country', 'sol_engel_finalize_display'}
FLAGS = {'sol_engel_ready', 'sol_engel_budget_v2_ready', 'sol_engel_target_goods_v2_ready', 'sol_engel_goods_order_v3_ready', 'sol_engel_goods_ui_schema', 'sol_engel_ui_schema'}
POOLS = ('nobles','clergy','burghers','commoners','tribesmen','total')
POPS = ('nobles','clergy','burghers','laborers','peasants','soldiers','tribesmen')
PARSED = {}
def read(name, before):
    return ARCHIVE.read(name) if before else (ROOT/name).read_bytes()
def nodes(name, before):
    key = (name,before)
    if key not in PARSED:
        PARSED[key] = {n.key.removeprefix('REPLACE:'):n.value for n in parse(read(name,before).decode('utf-8-sig'))}
    return PARSED[key]
def canon(value):
    if isinstance(value,list): return tuple((n.key,n.op,canon(n.value)) for n in value)
    return value
GOOD = r'(?:[a-z][a-z0-9_]*)'
OBS = re.compile(r'^sol_engel_(?:nobles|clergy|burghers|commoners|tribesmen)_good_'+GOOD+'$')
TOTAL = re.compile(r'^sol_engel_total_good_'+GOOD+'$')
def prune_refresh(items):
    result=[]
    for n in items:
        fields={x.key:x.value for x in n.value} if isinstance(n.value,list) else {}
        name=fields.get('name','')
        if (n.key=='change_variable' and OBS.fullmatch(name)) or (n.key=='set_variable' and TOTAL.fullmatch(name)):
            continue
        result.append((n.key,n.op,prune_refresh(n.value) if isinstance(n.value,list) else n.value))
    return tuple(result)
report = {'limits':'Static AST plus offline synthetic state comparison, not native timing, save acceptance or multiplayer proof. Runtime uses existing identity resolver and income/trade/living-standard stand-ins; 3-location raw driver, solver core protected by exact unchanged source/AST.', 'allowed_helpers':sorted(HELPERS), 'allowed_ready_schema_names':sorted(FLAGS), 'AST':{}, 'runtime':{}}
for name in CHANGED:
    if not name.endswith('.txt'): continue
    a,b=nodes(name,True),nodes(name,False)
    delta=[]
    for k in set(a)|set(b):
        if k in a and k in b and canon(a[k])==canon(b[k]): continue
        delta.append(k)
        if k=='sol_refresh_country_substitution' or k in {'sol_diet_allocate_'+p for p in POPS}:
            assert prune_refresh(a[k])==prune_refresh(b[k]), ('Economic AST changed',name,k)
        else: assert k in HELPERS, ('Unexpected AST change',name,k)
    for k in ('sol_engel_reset_country_targets','sol_engel_publish_country_targets','sol_engel_prepare_budget_location','sol_engel_finalize_display'):
        assert {n.value for n in b[k] if n.key=='remove_variable'}==FLAGS and all(n.key=='remove_variable' for n in b[k]),(name,k)
    final=b['sol_engel_finalize_country']; branch=final[0]
    assert branch.key=='if' and final[1].key=='else'
    limits=next(n.value for n in branch.value if n.key=='limit')
    oldbranch=a['sol_engel_finalize_country'][0]
    assert canon(limits)==canon(next(n.value for n in oldbranch.value if n.key=='limit'))
    assert canon(final[1].value)==canon(a['sol_engel_finalize_country'][1].value)
    loop=next(n for n in branch.value if n.key=='every_owned_location')
    oldloop=next(n for n in oldbranch.value if n.key=='every_owned_location')
    assert canon(loop.value[0].value)==canon(oldloop.value[0].value)
    assert loop.value[1].key=='remove_variable' and loop.value[1].value=='sol_engel_funds_prepared'
    assert {n.value for n in loop.value[2:]}==FLAGS
    report['AST'][name]={'pass':True,'changed_definitions':sorted(delta),'definitions_checked':len(set(a)|set(b))}
    print('AST PASS',name,len(set(a)|set(b)),flush=True)
(HERE/'ast_equivalence.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
def package(target,before,folder):
    out={}
    targets=('sol_standalone',) if target=='sol_standalone' else ('stable',target) if target!='stable' else ('stable',)
    for t in targets:
        for p in sorted((ROOT/'src'/t/'in_game/common'/folder).glob('*.txt')):
            n=p.relative_to(ROOT).as_posix()
            out.update(nodes(n,before))
    return out
class AuditRuntime(EngelRuntime):
    def run(self,effect,scope):
        if effect=='r9_capture_T':
            self.targets.append(tuple(sorted((k,v) for k,v in scope.variables.items() if k.startswith('sol_sub_target_'))));return
        super().run(effect,scope)
        if effect.startswith(('sol_diet_collect_','sol_diet_load_')):
            self.bucket_trace.append((effect,self.map_state()))
    def map_state(self):
        return tuple(sorted((name,self.labels.get(key,str(key)),self.convert(v)) for (name,key),v in self.maps.items() if name!='sol_engel_goods_tier'))
    def convert(self,v):
        if isinstance(v,Scope): return self.labels.get(id(v),(v.kind,str(v.identity)))
        if isinstance(v,list): return tuple(self.convert(x) for x in v)
        return v
def display_names(goods):
    names=set(FLAGS)|{'sol_engel_local_goods_retired_v2'}
    for p in POOLS:
        names|={f'sol_engel_{p}_{f}' for f in ('basket','y','segment','fraction','funds','sum','need','daily','luxury','need_share','daily_share','luxury_share','allocated_sum','max_good')}
        names|={f'sol_engel_{p}_good_{g}' for g in goods}
    assert 'sol_engel_funds_prepared' not in names and not any(n.startswith('sol_engel_factor_') for n in names)
    return names
STUBS=('sol_compute_location_living_standard','sol_ls_reset_country_living_standard','sol_ls_accumulate_country_living_standard','sol_ls_finalize_country_living_standard','sol_ls_finalize_country_living_standard_yoy','gls_compute_savings_pressure','sol_oos_trace_country','sol_prepare_country_trade_income','sol_compute_location_trade_income')
def fixture(target,before):
    rt=AuditRuntime(_load_good_rows());rt.effects.update(package(target,before,'scripted_effects'));rt.script_values.update(package(target,before,'script_values'))
    for key in STUBS:rt.effects[key]=[]
    # Preserve actual driver and economic preparation; existing fixture supplies income and identity.
    for name,value in rt.script_values.items():
        if name.startswith('sol_unit_consumption_'):rt.quantities[name]=rt.value(value,Scope('country'))
    goods=sorted({n[len('sol_unit_consumption_'+p+'_'):] for p in POPS for n in rt.quantities if n.startswith('sol_unit_consumption_'+p+'_')})
    rt.prices={g:rt.prices.get(g,2.) for g in goods};rt.profile_factors=load_target_profiles(target).profiles
    ids=[0,next((i for i,v in rt.profile_factors.items() if i!=0 and any(x==0 for x in v.values())),1)]
    rt.labels={};rt.targets=[];rt.bucket_trace=[];rt.effects['r9_capture_T']=[]
    def instrument(items):
        out=[]
        for node in items:
            n=copy.deepcopy(node)
            if isinstance(n.value,list):n.value=instrument(n.value)
            out.append(n)
            if n.key=='change_variable' and any(x.key=='name' and str(x.value).startswith('sol_sub_target_') for x in n.value):
                out.extend(parse('r9_capture_T = yes'))
        return out
    for key in ['sol_refresh_country_substitution', *('sol_diet_allocate_'+p for p in POPS)]:
        if key in rt.effects:rt.effects[key]=instrument(rt.effects[key])
    markets=[rt.market({g:(.6 if j%3==0 else 1.6 if j%3==1 else 1) for j,g in enumerate(goods)}) for i in range(2)]
    for i,m in enumerate(markets):m.prices={g:p*(1+.12*((j+i)%3)) for j,(g,p) in enumerate(rt.prices.items())};rt.labels[id(m)]='market'+str(i)
    country=Scope('country');country.diet={'cloth':.2,'wine':-.1};rt.labels[id(country)]='country';locations=[]
    for i in range(3):
        popdata=[('nobles',12,ids[0]),('nobles',8,ids[1]),('clergy',7,ids[1]),('burghers',11,ids[0]),('laborers',15,ids[0]),('peasants',9,ids[1])]
        pops={p:sum(n for k,n,_ in popdata if p==k) for p in POPS};loc=Scope('location',owner=country,market=markets[i%2],pops=pops,pop_objects=[Scope('pop',pop_kind=p,size=n,identity=k) for p,n,k in popdata]);rt.labels[id(loc)]='location'+str(i)
        for estate in POOLS[:-1]:loc.variables['input_'+estate]=sum(rt.quantities.get('sol_unit_consumption_'+p+'_'+g,0)*rt.prices[g]*pops[p] for p in POPS if ('commoners' if p in ('laborers','peasants','soldiers') else p)==estate for g in goods)*(1.2+.2*i)
        locations.append(loc)
    country.locations=locations
    for market in markets:
        for pop in POPS:
            for g in goods:rt.maps[(f'sol_market_good_spending_{pop}_{g}',id(market))]=rt.quantities.get('sol_unit_consumption_'+pop+'_'+g,0)*min(market.prices[g],rt.prices[g])
    ignored=display_names(goods)
    for scope in [country,*locations]:
        for f in FLAGS:scope.variables[f]=999
        scope.variables['sol_engel_total_good_wheat']=99
    display_maps={f'sol_engel_{p}_goods_{f}' for p in POOLS for f in ('amounts','shares','bars')}
    display_lists={f'sol_engel_{p}_goods_order' for p in POOLS}|{'sol_engel_empty_goods_order'}
    def snapshot():
        return {'variables':{rt.labels[id(s)]:{k:v for k,v in s.variables.items() if k not in ignored} for s in [country,*locations]},'maps':rt.map_state(),'scoped_maps':tuple(sorted((rt.labels.get(owner,str(owner)),name,tuple(sorted((str(rt.convert(k)),rt.convert(v)) for k,v in entries.items()))) for (owner,name),entries in rt.scoped_maps.items() if name not in display_maps)), 'lists':{rt.labels[id(s)]:{k:rt.convert(v) for k,v in s.lists.items() if k not in display_lists} for s in [country,*locations]},'target_trace':rt.targets,'bucket_trace':rt.bucket_trace,'local_context':dict(rt.local_context)}
    return rt,country,locations,snapshot
for target in ('stable','sol_jtg_compatibility_submod'):
    runs=[fixture(target,before) for before in (True,False)];cases=[]
    for stage in ('refresh1','refresh2','substitution_off','re_enabled','master_off','empty'):
        snapshots=[]
        for rt,c,locs,snap in runs:
            rt.targets=[];rt.bucket_trace=[]
            if stage=='substitution_off':rt.enabled=False
            if stage=='re_enabled':rt.enabled=True
            if stage=='master_off':rt.master=False
            if stage=='empty':c.locations=[]
            rt.run('sol_clear_country_substitution' if stage in ('master_off','empty') else 'sol_solve_country_pop_demand',c)
            snapshots.append(snap())
        if stage in ('refresh1','refresh2','re_enabled'):
            assert all(x['target_trace'] and x['bucket_trace'] for x in snapshots),(target,stage,'missing target/bucket observations')
        assert snapshots[0]==snapshots[1],(target,stage,'economic state or target/bucket trace mismatch')
        rt,c,locs,_=runs[1]
        assert all(not (FLAGS&set(s.variables)) for s in [c,*locs]),(target,stage,'display still ready')
        assert all('sol_engel_funds_prepared' not in s.variables for s in [c,*locs]),(target,stage,'funds marker leaked')
        assert not rt.local_context,(target,stage,'local temp leaked')
        cases.append({'stage':stage,'pass':True,'target_observations':len(rt.targets),'bucket_observations':len(rt.bucket_trace)})
        print('STATE PASS',target,stage,flush=True)
    assert runs[0][0].operations['ordered_key_in_variable_map']>0 and runs[1][0].operations['ordered_key_in_variable_map']==0
    report['runtime'][target]={'cases':cases,'baseline_ordered_sort_statements':runs[0][0].operations['ordered_key_in_variable_map'],'R9_ordered_sort_statements':runs[1][0].operations['ordered_key_in_variable_map'],'sample':'3 locations, 2 markets, 18 pop objects, 2 real target profile IDs. Existing fixture injects their profile IDs/factors; not a native identity timing test.'}
(HERE/'equivalence.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('R9 equivalence audit complete',flush=True)