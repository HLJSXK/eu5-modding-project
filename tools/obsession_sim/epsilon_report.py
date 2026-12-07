"""Summarize the single epsilon-only heat-duration candidate without touching holdout scores."""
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
    parser=argparse.ArgumentParser();parser.add_argument('--run',default='tmp/obsession_epsilon00175_full_20261112');parser.add_argument('--out',default=None);args=parser.parse_args()
    base=ROOT/args.run;result=read(base/'result.json');completed=read(base/'completed.json');diag=read(base/'diagnostic.json');inputs=read(base/'inputs.json');relay=read(base/'relay_monthly.json')
    p_value=completed['manifest']['config']['params']['p'];epsilon_value=completed['manifest']['config']['fixed']['local_excitable_eps'];epsilon_tag=format(epsilon_value,'.7f').rstrip('0').split('.')[1]
    if args.out is None:args.out='docs/design/obsession/experiments/epsilon_slowdown/comparison.json'
    baseline_path=ROOT/'tmp/obsession_adjacency_p00375_full_20261112';baseline=read(baseline_path/'result.json');assert baseline['fit_only'];baseline_rows=[r for r in baseline['milestones'] if r['split']=='fit' and r['grade'] in ('A','B') and r.get('scored',True)]
    old=dict(name='45_p00375_eps002',milestones=baseline_rows,within_tol=sum(r['within_tolerance'] for r in baseline_rows),within_2tol=sum(r['within_2tol'] for r in baseline_rows),p_order=baseline['fit_p_order'],violation_names=[r[0] for r in baseline['violations']],sanity=baseline['sanity'])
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
    out=dict(scope='one paired seed0; no holdout; candidate diagnostics separate',baseline=old['name'],candidate='epsilon_'+epsilon_tag,counts=counts,pairs=pairs,baseline_summary={k:old[k] for k in ('within_tol','within_2tol','p_order','violation_names','sanity')},candidate_summary={k:result[k] for k in ('fit_within_tol','fit_within_2tol','fit_p_order','violations','sanity')},cities=city,relay={k:relay_summary(k,v,inputs) for k,v in relay.items()},completed=completed,input_counts={g:{kind:sum(e['good']==g and e['kind']==kind and e['accepted'] for e in inputs) for kind in ('contact','ownership','event')} for g in ('coffee','tea','tobacco')},files_sha256={name:hashlib.sha256((base/name).read_bytes()).hexdigest() for name in ('result.json','diagnostic.json','inputs.json','relay_monthly.json','source_bundle.json')})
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
    for row in out['cities'].values():
        event=row['first_actual_input'];resident=event.get('source',{}).get('resident') if event else None;row['resident_country']=timeline.country_names[resident] if resident is not None else None
    def intervals(mask):
        mask=np.asarray(mask,dtype=bool);starts=np.flatnonzero(mask&~np.r_[False,mask[:-1]]);ends=np.flatnonzero(mask&~np.r_[mask[1:],False]);return [dict(start_month=int(a),end_month=int(b),months=int(b-a+1)) for a,b in zip(starts,ends)]
    baseline_relay=read(baseline_path/'relay_monthly.json');source_intervals={}
    for label,collection in [('baseline',baseline_relay),('candidate',relay)]:
        row=collection['7348'];column=row['nodes'].index(7348);values=np.asarray(row['x'])[:,column];spans=intervals(values>=20);source_intervals[label]=dict(all_hot_spans=spans,late_hot_spans=[r for r in spans if r['start_month']>=(1600-1337)*12],late_hot_counts_by_duration={str(n):sum(r['start_month']>=(1600-1337)*12 and r['months']>=n for r in spans) for n in (1,12,60)})
    yemen=read(base/'yemen_monthly.json');matrix=np.asarray([np.unpackbits(np.frombuffer(base64.b64decode(row),dtype=np.uint8),bitorder='little',count=len(yemen['nodes'])) for row in yemen['packed_hot_base64']],dtype=bool);assert list(matrix.sum(axis=1))==yemen['hot_counts']
    reheat=[]
    for j,v in enumerate(yemen['nodes']):
        spans=intervals(matrix[:,j]);late=[r for i,r in enumerate(spans) if i>0 and r['start_month']>=(1600-1337)*12];reheat.append(dict(node=v,name=yemen['names'][j],first_hot_month=spans[0]['start_month'] if spans else None,late_reheat_spans=late))
    out['yemen_monthly']=dict(late_any_hot_months=int(np.count_nonzero(matrix[(1600-1337)*12:].any(axis=1))),late_max_hot_count=int(matrix[(1600-1337)*12:].sum(axis=1).max()) if len(matrix)>(1600-1337)*12 else None,nodes=len(yemen['nodes']),months=len(matrix),source_intervals=source_intervals,late_reheat_nodes_by_duration={str(n):sum(any(r['months']>=n for r in row['late_reheat_spans']) for row in reheat) for n in (1,12,60)},per_node_reheat=reheat,note='Both43 baseline and candidate have exact Yemen month-end booleans; duration1/12/60 are parallel diagnostics, not acceptance gates')
    source_patch_comparison={}
    for v in relay['7348']['nodes']:
        item={}
        for label,collection in [('baseline',baseline_relay),('candidate',relay)]:
            r=collection['7348'];j=r['nodes'].index(v);spans=intervals(np.asarray(r['x'])[:,j]>=20);item[label]=dict(all_hot_spans=spans,late_hot_spans=[span for span in spans if span['start_month']>=(1600-1337)*12])
        source_patch_comparison[str(v)]=dict(name=experiment.graph.names[v],**item)
    out['source_five_point_intervals']=source_patch_comparison
    annual_baseline=json.loads(gzip.decompress((baseline_path/'annual_coffee.json.gz').read_bytes()));annual_candidate=json.loads(gzip.decompress((base/'annual_coffee.json.gz').read_bytes()));baseline_frames={row['month']:row for row in annual_baseline['x_frames']};annual_rows=[]
    for frame in annual_candidate['x_frames']:
        year=1337+frame['month']/12
        if year in (1650,1654,1656,1658,1700,1830):
            decode=lambda row:np.frombuffer(base64.b64decode(row['values_b64']),dtype='<u2').astype(float)*100/65535
            old_values=decode(baseline_frames[frame['month']]);new_values=decode(frame);annual_rows.append(dict(year=year,nodes=len(yemen['nodes']),baseline_hot=int(np.count_nonzero(old_values[yemen['nodes']]>=20)),candidate_hot=int(np.count_nonzero(new_values[yemen['nodes']]>=20))))
    out['yemen_same_annual_samples']=annual_rows
    from collections import deque
    baseline_inputs=read(baseline_path/'inputs.json');expansion={}
    for label,folder,collection,allinputs in [('baseline',baseline_path,baseline_relay,baseline_inputs),('candidate',base,relay,inputs)]:
        frames=json.loads(gzip.decompress((folder/'annual_coffee.json.gz').read_bytes()))['x_frames'];masked=set(json.loads(gzip.decompress((folder/'annual_coffee.json.gz').read_bytes()))['masked_nodes']);measurements={}
        for center,row in collection.items():
            c=int(center);accepted=[e for e in allinputs if e['good']=='coffee' and e['node']==c and e['accepted'] and e['actual_delta']>0];start=row['source_start'] if row['source_start'] is not None else min((e['month'] for e in accepted),default=None)
            if start is None:continue
            state,_=timeline.at(start);distance={c:0};queue=deque([c])
            while queue:
                v=queue.popleft()
                if distance[v]>=3:continue
                for u in experiment.graph.outgoing[v]:
                    if u not in distance and u not in masked and state.owner[u]>=0 and state.owner[v]>=0:distance[u]=distance[v]+1;queue.append(u)
            rings={}
            for hop in (1,2,3):
                members=sorted(v for v,distance_v in distance.items() if distance_v==hop);first={}
                for frame in frames:
                    if frame['month']>start+480:break
                    q=np.frombuffer(base64.b64decode(frame['values_b64']),dtype='<u2')
                    for v in members:
                        if q[v]>=13107:first.setdefault(v,frame['month'])
                fresh={v:t for v,t in first.items() if t>=start};offsets=[t-start for t in fresh.values()];direct=[e for e in allinputs if e['good']=='coffee' and e['node'] in members and e['accepted'] and start<=e['month']<=start+480]
                rings[str(hop)]=dict(nodes=len(members),observed_hot=len(first),prehot_nodes=[v for v,t in first.items() if t<start],fresh_observed_hot=len(fresh),annual_offset_min=min(offsets) if offsets else None,annual_offset_max=max(offsets) if offsets else None,node_first_observed_month={str(v):t for v,t in first.items()},other_direct_inputs_480=direct)
            center_inputs=[e for e in accepted if start<=e['month']<=start+480]
            measurements[center]=dict(start=start,rings=rings,center_inputs_480=center_inputs,center_actual_delta_480=sum(e['actual_delta'] for e in center_inputs))
        expansion[label]=measurements
    out['local_expansion']=dict(data=expansion,note='1-hop exact monthly timing remains in relay; rings1/2/3 here use annual first-observed x>=20 on eligible topology at landing. Short pulses can be missed; no unique causal attribution. Coordinates are map pixels, not kilometers.')
    baseline_yemen=read(baseline_path/'yemen_monthly.json');out['yemen_monthly']['baseline_late_max_hot_count']=max(baseline_yemen['hot_counts'][(1600-1337)*12:])
    archived_runner=base/'runner_executed.py'
    out['observer_archive_verified']=hashlib.sha256(archived_runner.read_bytes()).hexdigest()==source['observer_source']['epsilon_experiment.py']['sha256'] if archived_runner.exists() else None
    out['actual_p']=p_value
    regions=read(base/'region_monthly.json');region_summary={}
    for target_id,region in regions.items():
        assert region['months']==list(range(completed['months']));matrix=np.array([np.unpackbits(np.frombuffer(base64.b64decode(row),dtype=np.uint8),bitorder='little',count=len(region['nodes'])) for row in region['hot_bits']],dtype=bool);versions=region['population_versions'];assert versions[0]['from_month']==0
        k=0;weights=np.asarray(versions[0]['values'],dtype=float);rebuilt=[];met=[]
        for month,hot in enumerate(matrix):
            while k+1<len(versions) and versions[k+1]['from_month']<=month:k+=1;weights=np.asarray(versions[k]['values'],dtype=float)
            attained=float(weights[hot].sum());total=float(weights.sum());rebuilt.append(attained/total if total else None);met.append(bool(total>0 and attained>=.5*total))
        np.testing.assert_allclose(rebuilt,region['shares'],rtol=0,atol=1e-12);assert met==region['met_half'];assert matrix.sum(axis=1).tolist()==region['hot_counts'];hits=np.flatnonzero(met);first=int(hits[0]) if len(hits) else None;formal=next(r for r in result['milestones'] if r['id']==target_id);assert first==formal['simulated_month']
        peak=int(np.argmax(region['shares']));version=max((v for v in versions if v['from_month']<=peak),key=lambda v:v['from_month']);weights=np.asarray(version['values']);ever=matrix.any(axis=0);first_node=np.array([np.flatnonzero(matrix[:,j])[0] if ever[j] else -1 for j in range(matrix.shape[1])]);now=matrix[peak];past=(~now)&(first_node>=0)&(first_node<peak);future=(~now)&(first_node>peak);never=~ever;assert np.all(now.astype(int)+past+future+never==1);part={name:float(weights[mask].sum()/weights.sum()) for name,mask in [('current_hot',now),('previously_hot_now_cold',past),('future_first_hot',future),('never_monthly_hot',never)]}
        widths=[]
        for j in np.flatnonzero(ever):
            start=int(first_node[j]);end=start
            while end<len(matrix) and matrix[end,j]:end+=1
            widths.append(end-start)
        region_summary[target_id]=dict(exact_month_peak_fraction=max(region['shares']),exact_month_peak_month=peak,exact_month_peak_year=1337+peak/12,first_month_met_half=first,first_year_met_half=1337+first/12 if first is not None else None,total_months_met_half=len(hits),continuous_met_half_spans=intervals(met),peak_population_partition=part,median_first_contiguous_hot_months=float(np.median(widths)) if widths else None,monthly_ever_nodes=int(ever.sum()),monthly_ever_population_fraction=float(weights[ever].sum()/weights.sum()),population_versions=len(versions),reconstructed_shares_match=True,formal_first_month_matches=True,note='Exact candidate monthly measurements; baseline45 monthly peak is unknown. Use annual matched samples for baseline comparisons.')
    out['regions_exact_monthly']=region_summary;out['actual_epsilon']=epsilon_value
    out['reporter_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    p=ROOT/args.out;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(p)
if __name__=='__main__':main()
