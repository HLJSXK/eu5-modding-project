"""Read-only annual spatial/concurrent coverage diagnostics for scored fit targets."""
from pathlib import Path
import argparse,base64,gzip,hashlib,json,sys
import numpy as np
if hasattr(sys.stdout,"reconfigure"):sys.stdout.reconfigure(encoding="utf-8",errors="replace")
from .graph import load_json
from .metrics import resolve_nodes
from .worlds import Timeline,religion_groups
ROOT=Path(__file__).resolve().parents[2]
def read(path):return json.loads(path.read_text(encoding="utf-8-sig"))
def validate_target(row):
    if row.get('threshold')!=20:raise ValueError('This annual diagnostic currently supports intensity threshold20 only')
    if row.get('split')!='fit' or row.get('grade') not in ('A','B') or not row.get('scored',True):raise ValueError('Only scored A/B fit targets may be diagnosed')

def summarize(q,weights,months):
    hot=q>=13107;total=weights.sum(axis=1);shares=(hot*weights).sum(axis=1)/total;peak=int(shares.argmax());ever=hot.any(axis=0);first=np.array([np.flatnonzero(hot[:,j])[0] if ever[j] else -1 for j in range(hot.shape[1])]);past=(~hot[peak])&(first>=0)&(first<peak);future=(~hot[peak])&(first>peak);never=~ever
    masks=dict(current_hot=hot[peak],previously_hot_now_cold=past,future_first_hot=future,never_observed_hot=never);assert np.all(sum(mask.astype(int) for mask in masks.values())==1)
    w=weights[peak];fraction=lambda mask:float(w[mask].sum()/w.sum());width=[]
    for j in np.flatnonzero(ever):
        end=first[j]
        while end<len(hot) and hot[end,j]:end+=1
        width.append(end-first[j])
    return dict(annual_peak_fraction=float(shares[peak]),annual_peak_month=int(months[peak]),annual_peak_year=1337+months[peak]/12,gap_below_half_pp=float((.5-shares[peak])*100),ever_observed_nodes=int(ever.sum()),ever_observed_population_fraction=fraction(ever),first_observed_span_years=[1337+months[first[ever].min()]/12,1337+months[first[ever].max()]/12] if ever.any() else None,median_first_hot_observation_count=float(np.median(width)) if width else None,median_total_hot_observation_count=float(np.median(hot[:,ever].sum(axis=0))) if ever.any() else None,peak_population_partition={key:fraction(mask) for key,mask in masks.items()},threshold_sensitive_q13107_count=int(np.count_nonzero(q==13107)),population_constant=bool(np.all(weights==weights[0])),_hot=hot,_first=first,_peak=peak,_masks=masks)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run',default='tmp/obsession_adjacency_p00375_full_20261112');parser.add_argument('--baseline',default='tmp/obsession_fatigue_retain_full_20261112');parser.add_argument('--ids',nargs='+',default=['coffee_4','tobacco_9']);parser.add_argument('--out',default='docs/design/obsession/experiments/target_coverage_diagnostics/evidence.json');args=parser.parse_args();current=ROOT/args.run;baseline=ROOT/args.baseline
    manifests={label:read(folder/'run_started.json') for label,folder in [('baseline',baseline),('current',current)]};assert manifests['baseline']['world_hash']==manifests['current']['world_hash'];gpath=ROOT/'tmp/obsession_real/eu5_1337.json';assert hashlib.sha256(gpath.read_bytes()).hexdigest()==manifests['current']['graph_hash'];graph=load_json(gpath);priors=read(ROOT/'tools/obsession_sim/world_priors.json');snapshot=read(current/'inputs/R_base.json')['snapshot'];timeline=Timeline(graph,[snapshot],kind='R',facts=read(ROOT/'tools/obsession_sim/world_facts.json')['facts'],seed=0,faith_groups=religion_groups(ROOT/'.eu5-base/reference_game_files/game'),omit_wc=True,residency_power=priors['foreign_share_quantiles'][priors['r_common_share_quantile']]);assert timeline.hash==manifests['current']['world_hash']
    targets={r['id']:r for r in read(ROOT/'tools/obsession_sim/regional_targets.json')['targets']};output=dict(scope='Annual observed coverage only; not a monthly peak or proof of never reaching between frames. Existing monthly benchmark remains authoritative.',world_hash=timeline.hash,records={},sources={})
    for target_id in args.ids:
        row=targets[target_id];validate_target(row);vs=resolve_nodes(graph,row);data={};statistics={};months=None
        for label,folder in [('baseline',baseline),('current',current)]:
            result=read(folder/'result.json');assert result['fit_only'];formal=next(r for r in result['milestones'] if r['id']==target_id);validate_target(formal);path=folder/('annual_'+row['good']+'.json.gz');raw=path.read_bytes();payload=json.loads(gzip.decompress(raw));overlap=set(vs)&set(payload['masked_nodes']);output['sources'][str(path.relative_to(ROOT))]=hashlib.sha256(raw).hexdigest()
            if overlap:data[label]=dict(masked_scope_unavailable=True,masked_nodes=len(overlap),formal_simulated_month=formal['simulated_month']);continue
            frame_months=np.array([r['month'] for r in payload['x_frames']]);assert months is None or np.array_equal(months,frame_months),'Annual sample months differ between runs';months=frame_months;q=np.array([np.frombuffer(base64.b64decode(r['values_b64']),dtype='<u2')[vs] for r in payload['x_frames']]);fatigue=np.array([np.frombuffer(base64.b64decode(r['values_b64']),dtype=np.uint8)[vs].astype(float)/255 for r in payload['fatigue_frames']]);population_rows=[];owner_rows=[]
            for month in months:
                state,_=timeline.at(int(month));population_rows.append(state.population[vs].copy());owner_rows.append(state.owner[vs].copy())
            weights=np.asarray(population_rows);owners=np.asarray(owner_rows);summary=summarize(q,weights,months);statistics[label]=summary
            data[label]=dict(formal_simulated_month=formal['simulated_month'],formal_simulated_year=formal['simulated_year'],**{k:v for k,v in summary.items() if not k.startswith('_')});data[label]['never_observed_and_always_unowned_population_fraction']=float(weights[summary['_peak']][(~summary['_hot'].any(axis=0))&np.all(owners<0,axis=0)].sum()/weights[summary['_peak']].sum())
            statistics[label].update(_q=q,_weights=weights,_fatigue=fatigue)
        record=dict(target=row,nodes=len(vs),measurement='simultaneous current-population share >=.5, intensity threshold20',runs=data)
        if len(statistics)==2:
            old,new=statistics['baseline'],statistics['current'];hot_old=old['_hot'];hot_new=new['_hot'];symmetric=hot_old.any(axis=0)^hot_new.any(axis=0);ref=old['_peak'];w=new['_weights'][ref];assert np.array_equal(w,old['_weights'][ref]);pct=lambda mask:float(w[mask].sum()/w.sum()*100);lost=hot_old[ref]&~hot_new[ref];notyet=lost&(new['_first']>ref);retired=lost&(new['_first']>=0)&(new['_first']<ref);other=lost&~notyet&~retired
            def top(mask,index,limit=7):
                first=new['_first'];rows=[]
                for j in sorted(np.flatnonzero(mask),key=lambda j:-new['_weights'][index,j])[:limit]:
                    last=int(np.flatnonzero(hot_new[:,j])[-1]);rows.append(dict(node=vs[j],name=graph.names[vs[j]],area=graph.attrs['area'][vs[j]],population_share_pp=float(new['_weights'][index,j]/new['_weights'][index].sum()*100),baseline_x=float(old['_q'][index,j])*100/65535,current_x=float(new['_q'][index,j])*100/65535,current_f=float(new['_fatigue'][index,j]),first_observed_year=1337+months[first[j]]/12,last_observed_year=1337+months[last]/12))
                return rows
            record['ever_symmetric_difference_nodes']=[vs[j] for j in np.flatnonzero(symmetric)];record['at_baseline_annual_peak']=dict(year=1337+months[ref]/12,baseline_hot_pp=pct(hot_old[ref]),current_hot_pp=pct(hot_new[ref]),lost_pp=pct(lost),not_yet_hot_pp=pct(notyet),previously_hot_now_cold_pp=pct(retired),other_lost_pp=pct(other),gained_pp=pct(hot_new[ref]&~hot_old[ref]),top_not_yet=top(notyet,ref),top_previously_hot_now_cold=top(retired,ref));record['at_current_annual_peak_top_retired']=top(new['_masks']['previously_hot_now_cold'],new['_peak'])
            areas=[]
            for area in sorted({graph.attrs['area'][v] for v in vs}):
                group=np.array([graph.attrs['area'][v]==area for v in vs]);areas.append(dict(area=area,population_share_pp=pct(group),baseline_hot_pp=pct(group&hot_old[ref]),current_hot_pp=pct(group&hot_new[ref])))
            record['area_contributions_at_baseline_peak']=sorted(areas,key=lambda r:r['baseline_hot_pp']-r['current_hot_pp'],reverse=True)
        output['records'][target_id]=record
    output['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest();path=ROOT/args.out;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(path)
if __name__=='__main__':main()
