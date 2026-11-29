"""Read-only ownership inject ledger for immutable reference version2."""
from pathlib import Path
from collections import Counter
import argparse, base64, json, sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
from .graph import load_json
from .metrics import resolve_nodes
ROOT=Path(__file__).resolve().parents[2]
DOCS=ROOT/'docs/design/obsession/experiments/ref2_ownership_off_20261117'
BASE=ROOT/'tmp/land080_full_20261117'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def date(m):return f'{1337+m//12}-{m%12+1:02d}'

def analyze():
    graph=load_json(BASE/'inputs/graph/eu5_1337.json');all_events=read(BASE/'inputs.json');events=[];first_monthly={}
    meta=read(BASE/'selected99/probe_metadata.json')
    for good in ['coffee','tea','tobacco']:
        x=np.load(BASE/'selected99'/(good+'_probe_monthly.npz'))['end_x'];hot=x>=20
        for j,node in enumerate(meta['nodes']):
            hits=np.flatnonzero(hot[:,j])
            if len(hits):first_monthly[(good,node)]=int(hits[0])
    monthly=read(BASE/'land_calibration_monthly.json')
    for row in monthly.values():
        if row['threshold']!=20:continue
        n=len(row['nodes']);hot=np.array([np.unpackbits(np.frombuffer(base64.b64decode(b),dtype=np.uint8),bitorder='little')[:n] for b in row['hot_bits']],dtype=bool)
        for j,node in enumerate(row['nodes']):
            hits=np.flatnonzero(hot[:,j])
            if len(hits):first_monthly[('coffee',node)]=min(first_monthly.get(('coffee',node),int(hits[0])),int(hits[0]))
    earlier_inject={};same_month={}
    for index,e in enumerate(all_events):
        key=(e['good'],e['node']);month_key=(*key,e['month']);prior=same_month.get(month_key,[])
        if e['kind']=='ownership':
            old=e['old_x'];bucket='old_x_zero' if old==0 else 'old_x_between0and20' if old<20 else 'old_x_at_least20';witness=e['source']['node'];first=first_monthly.get(key)
            row=dict(index=index,**e,date=date(e['month']),target_name=graph.names[e['node']],hot_source_witness_name=graph.names[witness],old_heat_bucket=bucket,earlier_recorded_monthend_hot=first is not None and first<e['month'],earlier_recorded_inject_to20=earlier_inject.get(key),earlier_same_month_positive_inputs=prior.copy(),source_heat_bound='>=20 at candidate snapshot; exact source x not archived globally; witness is maximum eligible node ID, not hottest or unique causal source')
            row['crossed20_immediately']=old<20 and e['new_x']>=20 and e['actual_delta']>0;events.append(row)
        if e['accepted'] and e['actual_delta']>0:
            same_month.setdefault(month_key,[]).append(dict(kind=e['kind'],old_x=e['old_x'],new_x=e['new_x'],delta=e['actual_delta']))
            if e['new_x']>=20:earlier_inject.setdefault(key,e['month'])
    summaries={}
    for good in ['coffee','tea','tobacco']:
        subset=[e for e in events if e['good']==good];summaries[good]=dict(recorded_inject_calls=len(subset),accepted=sum(e['accepted'] for e in subset),positive_delta=sum(e['actual_delta']>0 for e in subset),zero_or_negative_delta=sum(e['actual_delta']<=0 for e in subset),instantaneous_positive_delta_sum=sum(max(0,e['actual_delta']) for e in subset),unique_target_locations=len({e['node'] for e in subset}),buckets={b:dict(calls=sum(e['old_heat_bucket']==b for e in subset),positive=sum(e['old_heat_bucket']==b and e['actual_delta']>0 for e in subset),cross20=sum(e['old_heat_bucket']==b and e['crossed20_immediately'] for e in subset)) for b in ['old_x_zero','old_x_between0and20','old_x_at_least20']},zero_heat_receipts_with_prior_monthend_hot=sum(e['old_heat_bucket']=='old_x_zero' and e['actual_delta']>0 and e['earlier_recorded_monthend_hot'] for e in subset))
    regions=[]
    for target in read(BASE/'land_calibration.json')['regions']:
        nodes=set(monthly[target['id']]['nodes']);end=target['first50_month'] if target['first50_month'] is not None else 5999;before=[e for e in events if e['good']=='coffee' and e['node'] in nodes and e['month']<=end];regions.append(dict(id=target['id'],name=target['name'],threshold=target['threshold'],first50=target['first50_month'],cutoff=end,ownership_calls_before_half_or_end=len(before),positive_before_half_or_end=sum(e['actual_delta']>0 for e in before),first_positive=next((e for e in before if e['actual_delta']>0),None)))
    cases={}
    for name,node in [('Vienna',1377),('Lisbon',2708),('London',381)]:
        rows=[e for e in events if e['good']=='coffee' and e['node']==node];cases[name]=dict(node=node,all_calls=len(rows),positive_calls=sum(e['actual_delta']>0 for e in rows),first_positive=next((e for e in rows if e['actual_delta']>0),None),first_zero_heat_receipt_with_prior_hot=next((e for e in rows if e['old_heat_bucket']=='old_x_zero' and e['actual_delta']>0 and e['earlier_recorded_monthend_hot']),None))
    value=dict(reference='参考版本2',run=str(BASE.relative_to(ROOT)),scope='Actual successful-Bernoulli inject calls, not every hazard candidate/trial; immediate intensity deltas are not whole-model net heat effects',mechanism='Non-capital-market actual hot owned population / total national population enters hazard; maximum eligible node ID is a witness. Candidate capital effective x<20 is tested before contact loop; merchant/contact runs before ownership, so actual old_x can already>=20. Dose28 does not deduct source heat or directly write market_x. Full-fatigue receive gate remains.',summary=summaries,regions=regions,representative_cases=cases,limitations=['old_x0 is zero heat at receipt, not proof of first-ever ignition or f0.','Prior monthly hot evidence verifies a previously observed hot state; absence of that evidence is unknown, not proof of virgin state.','old_x>=20 can be same-month contact/other prior input stacking after candidate construction.','World-intervention differences also include market/contact/adjacency feedback; a logged witness is not a unique necessary parent.'])
    write(DOCS/'reference2_ownership_events.json',events);write(DOCS/'reference2_ownership_analysis.json',value)
    md=['# 参考版本2真实领地回流注入','',value['mechanism'],'','|商品|实际inject调用|正delta|零/负delta|old_x=0正输入|0<old_x<20正输入|old_x≥20正输入|','|---|---:|---:|---:|---:|---:|---:|']
    for g,v in summaries.items():md.append('|'+g+'|'+ '|'.join(str(v[k]) for k in ['recorded_inject_calls','positive_delta','zero_or_negative_delta'])+'|'+'|'.join(str(v['buckets'][b]['positive']) for b in ['old_x_zero','old_x_between0and20','old_x_at_least20'])+'|')
    md.extend(['','old_x0不自动称首次ever；已有月末热记录/之前inject过20才作过去热态的证据。source node是最大ID见证，不是最热/唯一源。详细逐调用old/new/delta/date/facts/same-month输入在JSON。'])
    (DOCS/'reference2_ownership_ledger.md').write_text('\n'.join(md)+'\n',encoding='utf-8');print(json.dumps(summaries,ensure_ascii=False));return value

def main():
    argparse.ArgumentParser(description=__doc__).parse_args();analyze()
if __name__=='__main__':main()
