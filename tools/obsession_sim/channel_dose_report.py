"""Summarize the single fit-only dose candidate without touching holdout scores."""
from pathlib import Path
import argparse,hashlib,json,sys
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
    parser=argparse.ArgumentParser();parser.add_argument('--run',default='tmp/obsession_channel_dose14_v2_20261112');parser.add_argument('--out',default='docs/design/obsession/experiments/channel_dose/comparison.json');args=parser.parse_args()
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
    out=dict(scope='one paired seed0; no holdout; candidate diagnostics separate',baseline=old['name'],candidate='dose14',counts=counts,pairs=pairs,baseline_summary={k:old[k] for k in ('within_tol','within_2tol','p_order','violation_names','sanity')},candidate_summary={k:result[k] for k in ('fit_within_tol','fit_within_2tol','fit_p_order','violations','sanity')},cities=city,relay={k:relay_summary(k,v,inputs) for k,v in relay.items()},completed=completed,input_counts={g:{kind:sum(e['good']==g and e['kind']==kind and e['accepted'] for e in inputs) for kind in ('contact','ownership','event')} for g in ('coffee','tea','tobacco')},files_sha256={name:hashlib.sha256((base/name).read_bytes()).hexdigest() for name in ('result.json','diagnostic.json','inputs.json','relay_monthly.json','source_bundle.json')})
    p=ROOT/args.out;p.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(p)
if __name__=='__main__':main()
