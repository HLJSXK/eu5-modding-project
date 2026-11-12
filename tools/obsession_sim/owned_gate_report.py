"""Summarize the fit-only owned-transmission gate candidate without touching holdout scores."""
from pathlib import Path
import argparse,base64,gzip,hashlib,json,sys
import numpy as np
if hasattr(sys.stdout,"reconfigure"):sys.stdout.reconfigure(encoding="utf-8",errors="replace")
ROOT=Path(__file__).resolve().parents[2]
def read(p):return json.loads(p.read_text(encoding="utf-8"))
def first(mask,start=0):
    hit=np.flatnonzero(mask);return int(start+hit[0]) if len(hit) else None

def relay_summary(center,row,inputs):
    nodes=row['nodes'];x=np.asarray(row['x']);assert row.get('months',list(range(len(x))))==list(range(len(x)));neighbors=[j for j,v in enumerate(nodes) if v!=int(center)]
    accepted=[e for e in inputs if e['good']=='coffee' and e['node']==int(center) and e['accepted'] and e['actual_delta']>0]
    start=row['source_start'] if row['source_start'] is not None else min((e['month'] for e in accepted),default=None)
    if start is None:return dict(start=None)
    end=min(start+480,len(x));window=x[start:end];hot=window[:,neighbors]>=20;allhot=np.all(hot,axis=1);longest=current=0
    for value in allhot:current=current+1 if value else 0;longest=max(longest,current)
    return dict(start=start,observed_window_months=end-start,right_censored=end-start<480,center_hot_before_landing=bool(np.any(x[:start,nodes.index(int(center))]>=20)),neighbor_hot_history_before_landing={str(nodes[j]):bool(np.any(x[:start,j]>=20)) for j in neighbors},first_input=accepted[0] if accepted else None,neighbor_count=len(neighbors),first20={str(nodes[j]):first(window[:,j]>=20,start) for j in neighbors},first_positive={str(nodes[j]):first(window[:,j]>0,start) for j in neighbors},max_simultaneous_hot_neighbors=int(hot.sum(axis=1).max()),first_all_neighbors_hot_month=first(allhot,start),longest_all_neighbors_hot_months=longest,neighbors_in_first240=int(np.any(hot[:240],axis=0).sum()),neighbors_in_first480=int(np.any(hot,axis=0).sum()))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run',default='tmp/obsession_owned_gate_full_20261112');parser.add_argument('--out',default='docs/design/obsession/experiments/owned_gate_full/comparison.json');args=parser.parse_args()
    base=ROOT/args.run;result=read(base/'result.json');completed=read(base/'completed.json');diag=read(base/'diagnostic.json');inputs=read(base/'inputs.json');relay=read(base/'relay_monthly.json')
    old=next(r for r in read(ROOT/'docs/design/obsession/experiments/calendar_slowdown/comparison.json')['runs'] if r['name']=='p004_T006')
    assert result['fit_only'] and all(r['split']=='fit' for r in result['milestones'])
    result['milestones']=[r for r in result['milestones'] if r['grade'] in ('A','B') and r.get('scored',True)]
    oldby={r['id']:r for r in old['milestones']};assert {r['id'] for r in result['milestones']}==set(oldby)
    pairs=[dict(id=r['id'],old_year=oldby[r['id']]['simulated_year'],candidate_year=r['simulated_year'],target_year=r['target_year'],error_years=r['error_months']/12 if r['error_months'] is not None else None,diagnostic_year=1337+diag['arrivals'][r['id']]/12 if r['id'] in diag['arrivals'] else None) for r in result['milestones']]
    common=[p for p in pairs if p['old_year'] is not None and p['candidate_year'] is not None]
    counts=dict(denominator=24,baseline_reached=sum(p['old_year'] is not None for p in pairs),candidate_reached=sum(p['candidate_year'] is not None for p in pairs),candidate_within_tol=sum(r['within_tolerance'] for r in result['milestones']),candidate_within_2tol=sum(r['within_2tol'] for r in result['milestones']),baseline_within_tol=sum(r['within_tolerance'] for r in old['milestones']),baseline_within_2tol=sum(r['within_2tol'] for r in old['milestones']),lost=[p['id'] for p in pairs if p['old_year'] is not None and p['candidate_year'] is None],regained=[p['id'] for p in pairs if p['old_year'] is None and p['candidate_year'] is not None],common_reached=len(common),absolute_error_improved=sum(abs(p['candidate_year']-p['target_year'])<abs(p['old_year']-p['target_year']) for p in common),absolute_error_worsened=sum(abs(p['candidate_year']-p['target_year'])>abs(p['old_year']-p['target_year']) for p in common),absolute_error_equal=sum(abs(p['candidate_year']-p['target_year'])==abs(p['old_year']-p['target_year']) for p in common))
    city={}
    for key,row in diag['cities'].items():
        events=[e for e in inputs if e['good']==row['good'] and e['node']==row['node'] and e['accepted'] and e['actual_delta']>0]
        first_event=events[0] if events else None;cross=row['first20'];same=[e for e in events if e['month']==cross]
        city[key]={**row,'first_actual_input':first_event,'inputs_at_first_monthend20':same,'attribution_note':'same-month input association; absence does not uniquely prove adjacency, and input is not counterfactual necessity'}
    out=dict(scope='one paired seed0; no holdout; candidate diagnostics separate',baseline=old['name'],candidate='owned_gate',counts=counts,pairs=pairs,baseline_summary={k:old[k] for k in ('within_tol','within_2tol','p_order','violation_names','sanity')},candidate_summary={k:result[k] for k in ('fit_within_tol','fit_within_2tol','fit_p_order','violations','sanity')},cities=city,relay={k:relay_summary(k,v,inputs) for k,v in relay.items()},completed=completed,input_counts={g:{kind:sum(e['good']==g and e['kind']==kind and e['accepted'] for e in inputs) for kind in ('contact','ownership','event')} for g in ('coffee','tea','tobacco')},files_sha256={name:hashlib.sha256((base/name).read_bytes()).hexdigest() for name in ('result.json','diagnostic.json','inputs.json','relay_monthly.json','source_bundle.json')})
    from .single_wave_fit import SingleWaveExperiment
    experiment=SingleWaveExperiment(base);timeline=experiment.timeline('R',0,True)
    assert timeline.hash==completed['manifest']['world_hash']
    relay_owner_checks={}
    for center,row in relay.items():
        start=out['relay'][center].get('start')
        if start is None:
            relay_owner_checks[center]={'window_present':False};continue
        end=min(start+480,len(row['months']));unowned=[]
        for month in range(start,end):
            state,_=timeline.at(month)
            bad=[int(v) for v in row['nodes'] if state.owner[v]<0]
            if bad:unowned.append({'month':month,'nodes':bad})
        relay_owner_checks[center]=dict(window_present=True,all_patch_nodes_owned=not unowned,unowned_node_months=unowned)
        if unowned:raise ValueError('Raw relay contains unowned node-months; effective masking is required before reporting')
    out['relay_owner_checks']=relay_owner_checks
    out['russia_tea']=dict(formal_contact_year=next(r['candidate_year'] for r in pairs if r['id']=='tea_3'),formal_fashion_year=next(r['candidate_year'] for r in pairs if r['id']=='tea_4'),city_first_positive=diag['cities']['tea_3']['first_positive'],city_first20=diag['cities']['tea_4']['first20'])
    a,b=out['russia_tea']['formal_contact_year'],out['russia_tea']['formal_fashion_year'];out['russia_tea']['formal_gap_years']=b-a if a is not None and b is not None else None
    cp,cf=out['russia_tea']['city_first_positive'],out['russia_tea']['city_first20'];out['russia_tea']['city_gap_years']=(cf-cp)/12 if cp is not None and cf is not None else None
    out['counts']['candidate_early']=sum(p['error_years'] is not None and p['error_years']<0 for p in pairs);out['counts']['candidate_late']=sum(p['error_years'] is not None and p['error_years']>0 for p in pairs);out['counts']['candidate_exact']=sum(p['error_years']==0 for p in pairs)
    path_world=[]
    for name in ('gulya','angoya','novosyolovo','abakasnk'):
        v=experiment.graph.names.index(name);first,_=timeline.at(0);last,_=timeline.at(5999)
        path_world.append(dict(name=name,node=v,initial_owner=timeline.country_names[first.owner[v]] if first.owner[v]>=0 else None,final_owner=timeline.country_names[last.owner[v]] if last.owner[v]>=0 else None,ownership_fact_ids=[f['id'] for f in timeline.facts if f.get('kind') in ('ownership','ownership_region') and v in timeline.fact_nodes.get(f['id'],[])]))
    out['siberia_world_boundary']=path_world
    out['annual_files']={good:dict(path=str(base/('annual_'+good+'.json.gz')),sha256=hashlib.sha256((base/('annual_'+good+'.json.gz')).read_bytes()).hexdigest()) for good in ('coffee','tea','tobacco')}
    annual_validation={}
    expected=list(range(0,completed['months'],12))
    if completed['months']-1 not in expected:expected.append(completed['months']-1)
    for good in ('coffee','tea','tobacco'):
        payload=json.loads(gzip.decompress((base/('annual_'+good+'.json.gz')).read_bytes()))
        for field in ('frames','x_frames','fatigue_frames','owner_frames'):
            assert [f['month'] for f in payload[field]]==expected
        for xf,ff,of in zip(payload['x_frames'],payload['fatigue_frames'],payload['owner_frames']):
            x=np.frombuffer(base64.b64decode(xf['values_b64']),dtype='<u2');fatigue=np.frombuffer(base64.b64decode(ff['values_b64']),dtype=np.uint8);owners=np.frombuffer(base64.b64decode(of['values_b64']),dtype='<i4')
            assert len(x)==len(fatigue)==len(owners)==payload['nodes']
            assert np.all(x[payload['masked_nodes']]==0) and np.all(fatigue[payload['masked_nodes']]==0) and np.all(owners[payload['masked_nodes']]==-1)
            assert np.all(x[owners<0]==0)
        annual_validation[good]=dict(frames=len(expected),first_month=expected[0],last_month=expected[-1],dtype_x='<u2',dtype_fatigue='uint8',dtype_owner='<i4',mask_and_unowned_zero=True)
    out['annual_validation']=annual_validation
    source=read(base/'source_bundle.json')
    out['source_current']=all((ROOT/name).exists() and hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==row['sha256'] for name,row in source['files'].items())
    out['world_fact_scope_note']='Timeline.at writes owner via ownership and ownership_region facts only; formation creates country identity/capital but does not settle land. These selectors are resolved to fact_nodes.'
    out['frozen_valid']=experiment.frozen_valid
    out['selected_config_sha256']=hashlib.sha256((ROOT/'docs/design/obsession/experiments/calendar_slowdown/selected_config.json').read_bytes()).hexdigest()
    out['observer_source_current']=all(hashlib.sha256((ROOT/'tools/obsession_sim'/name).read_bytes()).hexdigest()==row['sha256'] for name,row in source['observer_source'].items())
    tea_payload=json.loads(gzip.decompress((base/'annual_tea.json.gz').read_bytes()));masked=set(tea_payload['masked_nodes']);moscow=experiment.graph.names.index('moscow');neighborhood=[moscow]+list(experiment.graph.incoming[moscow]);assert not set(neighborhood)&masked
    neighborhood_frames=[]
    for frame in tea_payload['x_frames']:
        year=1337+frame['month']/12
        if 1598<=year<=1604:
            x=np.frombuffer(base64.b64decode(frame['values_b64']),dtype='<u2').astype(float)*100/65535
            neighborhood_frames.append(dict(year=year,x={experiment.graph.names[v]:float(x[v]) for v in neighborhood}))
    event=city['tea_3']['first_actual_input'];resident=event.get('source',{}).get('resident') if event else None
    existing_fact=next((f for f in read(ROOT/'tools/obsession_sim/world_facts.json')['facts'] if f['id']=='rw_muscovy_moscow'),None)
    out['moscow_new_route']=dict(first_input=event,resident_country=timeline.country_names[resident] if resident is not None else None,existing_world_fact=existing_fact,annual_neighborhood=neighborhood_frames,interpretation='Reverse residency contact targets Moscow after an English-owned hot market qualifies. This input log does not identify a unique English supply location; existing world fact was not added in this experiment.')
    out['reporter_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    p=ROOT/args.out;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(p)
if __name__=='__main__':main()
