"""Complete current profiler ledger. Original CSV values retained; only Self is additive."""
import csv,collections,decimal,hashlib,json,pathlib,re,sys,bisect
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
ROOT=pathlib.Path.cwd();OUT=ROOT/'docs/analysis/beta_current_profile_complete_20261118';OUT.mkdir(exist_ok=True)
U=pathlib.Path('C:/Users/Hades/Documents/Paradox Interactive/Europa Universalis V');GAME=pathlib.Path('C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis V');D=decimal.Decimal
OLD=pathlib.Path('C:/Users/Hades/Documents/code/eu5-modding-project/tmp/beta-profiler-evidence-20261118')
prior=json.loads((ROOT/'docs/analysis/native_profiler_findings_20261118/evidence.json').read_text());SHA=lambda b:hashlib.sha256(b).hexdigest()
play=next(p for p in json.loads((U/'playsets.json').read_text())['playsets'] if p['isActive'])
mods=[pathlib.Path(m['path']) for m in play['orderedListMods'] if m['isEnabled']]
owner_cache={}
def is_sol(f):return bool(re.search(r'(^|[/_])SOL[_./]',f))
def owner(f):
    if f in owner_cache:return owner_cache[f]
    if f=='<unknown>':ans=('unknown','')
    else:
        ans=('unresolved-source','')
        for base,module in [(GAME/'clausewitz','engine'),(GAME/'jomini','engine'),(GAME/'game','vanilla'),*((p,'CMF' if p.name=='3692202776' else 'SOL' if p.name in ('stable','sol_jtg_compatibility_submod') else 'other-mod:'+p.name) for p in mods)]:
            for stage in ('','loading_screen','main_menu','in_game'):
                p=base/stage/f
                if p.is_file():ans=(module,str(p))
        if is_sol(f):ans=('SOL',ans[1])
    owner_cache[f]=ans;return ans

def category(f,module):
    if is_sol(f):
        if f.endswith('/C_SOL_substitution.txt'):return 'SOL C mixed runtime: subcategory unresolved REPLACE'
        if f.endswith('/SOL_diet_profile_values.txt'):return 'SOL culture religion profile identification'
        if f.endswith('/SOL_diet_factor_values.txt'):return 'SOL per-good diet factors'
        if f.endswith('/A_SOL_economy_effects.txt'):return 'SOL A base driver world/apply mixed; named totals separate'
        if f.endswith('/B_SOL_country_demand_solver.txt'):return 'SOL B numerical solver core'
        if f.endswith('/SOL_pop_values.txt'):return 'SOL base population/income values'
        if f.endswith(('/SOL_cmm_triggers.txt','/SOL_substitution_triggers.txt')):return 'SOL master/settings/substitution guards'
        if '/auto_modifiers/' in f:return 'SOL auto modifier potential/scales'
        if f.endswith(('/SOL_country_substitute_values.txt','/zz_SOL_JTG_substitution_values.txt')):return 'SOL combined/component/cache getters'
        if 'ranking' in f.lower() or 'D_SOL_lshud_ranking' in f:return 'SOL global ranking'
        if '/gui/' in '/'+f or '/resolutions/' in f:return 'SOL GUI/resolution recorded source'
        if '/on_action/' in f:return 'SOL pulse/maintenance dispatch recorded source'
        if '/scripted_effects/' in f:return 'SOL compatibility effects incl mixed runtime'
        return 'SOL other files'
    if module=='unknown':return 'Unknown profiler source'
    if module=='CMF':return 'CMF'
    if module.startswith('other-mod:'):return 'Other active mods / overrides'
    if module in ('vanilla','engine'):return 'Vanilla / native scripted source'
    return 'Unresolved non-SOL source'

all_views={};aggregates={};named=[];summary_meta={}
for filename,view in [('profiling_roots.csv','detail'),('profiling.csv','summary')]:
    p=U/'logs'/filename;b=p.read_bytes();assert SHA(b)==prior['inputs'][filename]['sha256']
    rows=list(csv.DictReader(b.decode('utf-8-sig').splitlines(),delimiter=';'));all_views[view]=rows
    files=collections.defaultdict(lambda:{'self':D(0),'total':D(0),'calls':0,'rows':0,'nonzero':0});groups=collections.defaultdict(lambda:D(0));ops=collections.defaultdict(lambda:D(0));module_time=collections.defaultdict(lambda:D(0))
    fields=['row_id','view','operation','file','line','module','self_category','source_candidate','source_mapping_status',*rows[0].keys()]
    with (OUT/f'current_{view}_all_rows.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for ordinal,row in enumerate(rows,2):
            m=re.match(r'^(.*?) @ (.*):(\d+)$',row['File Location']);operation,file,line=m.groups() if m else ('unparsed',row['File Location'],'0');module,physical=owner(file);cat=category(file,module);selfv=D(row['Self Time']);a=files[file];a['self']+=selfv;a['total']+=D(row['Total Time']);a['calls']+=int(row['Call Count']);a['rows']+=1;a['nonzero']+=selfv!=0;groups[cat]+=selfv;ops[operation]+=selfv;module_time[module]+=selfv
            status='REPLACE inherited-file/line ambiguity; no forced sub-operation mapping' if file.endswith(('C_SOL_substitution.txt','zz_SOL_JTG_substitution.txt')) else 'source candidate only; CSV does not carry source hash/caller id'
            writer.writerow(dict(row_id=ordinal,view=view,operation=operation,file=file,line=line,module=module,self_category=cat,source_candidate=physical,source_mapping_status=status,**row))
    total=sum((v['self'] for v in files.values()),D(0));assert sum(groups.values(),D(0))==total and sum(ops.values(),D(0))==total and sum(module_time.values(),D(0))==total
    def output_csv(path,fields,entries):
        with path.open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(entries)
    file_rows=[]
    for f,a in sorted(files.items(),key=lambda x:x[1]['self'],reverse=True):
        module,physical=owner(f);file_rows.append(dict(file=f,module=module,category=category(f,module),rows=a['rows'],nonzero_self_rows=a['nonzero'],self_raw=str(a['self']),global_self_percent=str(100*a['self']/total),sum_exported_node_calls_NOT_logical_calls=a['calls'],sum_Total_OVERLAPPING_NOT_CPU=str(a['total']),source_candidate=physical))
    output_csv(OUT/f'current_{view}_all_files.csv',list(file_rows[0]),file_rows)
    for kind,data in [('categories',groups),('operations',ops),('modules',module_time)]:output_csv(OUT/f'current_{view}_{kind}.csv',['group','self_raw','global_self_percent'],[dict(group=k,self_raw=str(v),global_self_percent=str(100*v/total)) for k,v in sorted(data.items(),key=lambda x:x[1],reverse=True)])
    aggregates[view]=files;summary_meta[view]={'row_count':len(rows),'nonzero_self_rows':sum(a['nonzero'] for a in files.values()),'file_count':len(files),'self_sum_raw':str(total),'category_sum_raw':str(sum(groups.values(),D(0))),'operation_sum_raw':str(sum(ops.values(),D(0))),'module_sum_raw':str(sum(module_time.values(),D(0))),'groups':{k:str(v) for k,v in groups.items()}}
    print('LEDGER',view,len(rows),len(files),total,flush=True)

# Root definitions: preserve each CSV row separately; never sum duplicate-location calls.
source_defs={}
for f in aggregates['detail']:
    module,p=owner(f)
    if not is_sol(f) or not p or not p.endswith(('.txt','.gui')):continue
    for i,l in enumerate(pathlib.Path(p).read_text(encoding='utf-8-sig',errors='replace').splitlines(),1):
        m=re.match(r'^(?:REPLACE:)?([A-Za-z_]\w*)\s*=\s*\{',l)
        if m:source_defs[(f,i)]=m.group(1)
root_rows=[]
for i,row in enumerate(all_views['detail'],2):
    m=re.match(r'^(.*?) @ (.*):(\d+)$',row['File Location'])
    if not m:continue
    op,f,line=m.groups();symbol=source_defs.get((f,int(line)))
    if not symbol:continue
    count=int(row['Call Count']);root_rows.append(dict(symbol=symbol,file=f,source_line=line,csv_line=i,operation=op,calls=count,self_raw=row['Self Time'],total_raw=row['Total Time'],mean_inclusive_raw=str(D(row['Total Time'])/count) if count else '',mean_exclusive_raw=str(D(row['Self Time'])/count) if count else '',mapping='declaration-line candidate; REPLACE child lines may differ'))
output_csv(OUT/'current_sol_definition_rows.csv',list(root_rows[0]),root_rows)
old_files={x['file']:D(x['self_raw']) for x in csv.DictReader((OLD/'all_files_self.csv').open(encoding='utf-8-sig'))};old_total=sum(old_files.values(),D(0));cur_files=aggregates['detail'];cur_total=D(summary_meta['detail']['self_sum_raw']);oldsol=sum(v for f,v in old_files.items() if is_sol(f));cursol=sum(a['self'] for f,a in cur_files.items() if is_sol(f))
window=[]
for f in sorted(set(old_files)|set(cur_files),key=lambda f:cur_files.get(f,{'self':D(0)})['self'],reverse=True):
    ov=old_files.get(f,D(0));cv=cur_files.get(f,{'self':D(0)})['self'];window.append(dict(file=f,old_observed=f in old_files,current_observed=f in cur_files,old_self_raw=str(ov),old_window_months=20,old_self_per_recorded_month=str(ov/20),current_self_raw=str(cv),current_window_months=1,current_self_per_recorded_month=str(cv),old_global_percent=str(100*ov/old_total),current_global_percent=str(100*cv/cur_total),old_SOL_internal_percent=str(100*ov/oldsol) if is_sol(f) else '',current_SOL_internal_percent=str(100*cv/cursol) if is_sol(f) else ''))
output_csv(OUT/'all_files_old_current_window_normalized.csv',list(window[0]),window)
monthly=collections.defaultdict(lambda:[D(0),D(0)])
for f in set(old_files)|set(cur_files):
    module,_=owner(f);k=category(f,module) if is_sol(f) else 'ALL non-SOL including native CMF other mods unknown';monthly[k][0]+=old_files.get(f,D(0))/20;monthly[k][1]+=cur_files.get(f,{'self':D(0)})['self']
output_csv(OUT/'monthly_complete_groups.csv',['group','historical_self_per_recorded_month','current_self_per_recorded_month','historical_global_percent','current_global_percent','historical_SOL_internal_percent','current_SOL_internal_percent'],[dict(group=k,historical_self_per_recorded_month=str(v[0]),current_self_per_recorded_month=str(v[1]),historical_global_percent=str(v[0]/(old_total/20)*100),current_global_percent=str(v[1]/cur_total*100),historical_SOL_internal_percent=str(v[0]/(oldsol/20)*100) if k.startswith('SOL') else '',current_SOL_internal_percent=str(v[1]/cursol*100) if k.startswith('SOL') else '') for k,v in sorted(monthly.items(),key=lambda x:x[1][1],reverse=True)])
old_roots=list(csv.DictReader((OLD/'all_sol_definitions.csv').open(encoding='utf-8-sig')));oldby=collections.defaultdict(list)
for row in old_roots:oldby[row['symbol']].append(row)
selected=['sol_solve_country_pop_demand','sol_refresh_country_substitution','sol_solve_country_pop_demand_solver','sol_solve_country_pop_demand_raw_only','sol_country_demand_solve_classes','sol_country_demand_solve_approximation','sol_country_demand_run_vertex_selector','sol_compute_location_pop_demand','sol_compute_substitute_unit_spending','sol_prepare_location_funds','sol_apply_local_pop_demand_modifiers','sol_update_local_pop_demand_modifiers','sol_update_estate_building_maintenance']
compare=[]
for name in selected:
    aa=[x for x in root_rows if x['symbol']==name and x['operation']=='effect'];bb=oldby.get(name,[])
    # Named effect declaration rows of interest are unique here, preserve ambiguity if not.
    a=aa[0] if len(aa)==1 else None;b=bb[0] if len(bb)==1 else None
    compare.append(dict(symbol=name,old_candidates=len(bb),current_candidates=len(aa),old_calls=b['calls'] if b else '',old_total_raw=b['total_raw'] if b else '',old_mean_raw=b['mean_inclusive_raw'] if b else '',current_calls=a['calls'] if a else '',current_total_raw=a['total_raw'] if a else '',current_mean_raw=a['mean_inclusive_raw'] if a else '',current_record=f"{a['file']}:{a['source_line']}" if a else '',note='Totals overlap; root candidate multiplicity retained. Different save/window/target.'))
output_csv(OUT/'same_named_effect_comparison.csv',list(compare[0]),compare)
evidence={'inputs':{fn:{k:v for k,v in x.items() if k in ('path','sha256','bytes','mtime_local','rows','header')} for fn,x in prior['inputs'].items()},'current_views':summary_meta,'old_detail_self_raw':str(old_total),'old_SOL_filename_self_raw':str(oldsol),'current_SOL_filename_self_raw':str(cursol),'old_B_self_raw':str(old_files['common/scripted_effects/B_SOL_country_demand_solver.txt']),'current_B_self_raw':str(cur_files['common/scripted_effects/B_SOL_country_demand_solver.txt']['self']),'current_B_percent_global':str(D('.333')/cur_total*100),'current_B_percent_SOL':str(D('.333')/cursol*100),'SOL_filename_rule':r'(^|[/_])SOL[_./]','limits':['U is unscaled raw export, unit not declared','Self partitions exactly; no Total partition assertion','Every raw row including zero-Self retained','Node Calls sum is heterogeneous and not logical calls','REPLACE file/line child ambiguity retained, especially C mixed runtime','Old 20-month multi-segment stable/1.4.4 vs current one-month JTG/1.4.7 and R9/R10 diagnostic; window normalization is not matched-load regression','No source/log/handoff edits; analysis outputs only']}
(OUT/'ledger_evidence.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
print('SELF',cur_total,'SOL',cursol,'OLD',old_total,'OLDSOL',oldsol,flush=True)
print('MONTHLY GROUPS',json.dumps({k:[str(z) for z in v] for k,v in monthly.items()},ensure_ascii=False),flush=True)
print('COMPARISON',json.dumps(compare,ensure_ascii=False),flush=True)