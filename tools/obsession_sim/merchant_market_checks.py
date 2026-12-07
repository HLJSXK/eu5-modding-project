from .retained_history import unit_config
"""Focused deterministic bookkeeping/freeze tests for merchant-market receipts."""
from pathlib import Path
from copy import deepcopy
from types import SimpleNamespace
import json,sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
import numpy as np
from .merchant_market_probe import fixture,ROOT,SOURCE,read,write
from .graph import from_adjacency
from .worlds import Timeline,canonical_hash
from .structural import StructuralRun

def execute(out):
    out.mkdir(parents=True,exist_ok=False);checks={}
    # Batch boundary: actual source/target eligibility was exercised by native
    # forward/reverse fixtures. This calls the admission primitive twice only.
    r,s,m=fixture(False,1.,months=4);source=r.timeline.market_names.index('m0');s.open_wave('queue_unit');s.contact_rng=SimpleNamespace(random=lambda:.999999);s.market_evidence[source].add('upstream_proof');s.queue_merchant_market_receipt(1,source,False,False,[source],['actual_contact_proof'],0);s.queue_merchant_market_receipt(2,source,False,False,[source],['second_proof'],0)
    assert s.market_x[m]==0 and not s.market_marker[m];rows=[];r.metrics=SimpleNamespace(observe=lambda t,rr,d:rows.append((s.market_x[m],bool(s.market_marker[m]))));r.run();delivery=next(x for x in s.merchant_market_ledger if x['type']=='merchant_market_consume');assert delivery['merged_calls']==2 and delivery['requested']==28 and delivery['actual_delta']==28 and rows[0][0]==0 and rows[1][1];assert {'upstream_proof','actual_contact_proof','second_proof'}<=s.market_evidence[m];checks['max_batch_next_month_and_ancestry']=dict(pass_=True,delivery=delivery)
    # Market-only delivery, no fake location contact: real receiver input row.
    r,s,m=fixture(False,1.,months=6,location_f1=True);source=r.timeline.market_names.index('m0');s.market_evidence[source].add('market_only_source_proof');captured=[];r.metrics=SimpleNamespace(observe=lambda t,rr,d:captured.extend(deepcopy(rr.inputs_this_month)));r.run();arrivals=[x for x in captured if x['type']=='contact_market_arrival'];received=[x for x in captured if x['type']=='contact_market_received'];assert arrivals and all(x['node'] is None for x in arrivals);assert received and all(x['node']!=1 and x['amount']>0 for x in received);assert all(x['actual_net_delta']==x['new_x']-x['old_x'] for x in received);assert 'market_only_source_proof' in s.market_evidence[m];assert s.x[1]==0;checks['real_market_only_provenance']=dict(pass_=True,arrivals=arrivals,first_actual_receiver=received[0],blocked_capital_still_zero=True)
    # Existing K5 definition anchors the first ACTUAL location receipt, not
    # market-private arrival; contact arrives at t1, market delivered at t2.
    n=31;names=[f'n{i}' for i in range(n)];g=from_adjacency([() for _ in names],names=names,owner=[0]+[1]*30,group_names=['A','B'],attrs=dict(region=['test']*n,area=['test']*n,province=['test']*n,continent=['europe']*n,subcontinent=['western_europe']*n,raw_material=[None]*n));cfg=unit_config('ref2_ownership_off_control');cfg['fixed'].update(merchant_market_pulse=28.,merchant_market_wake=True,merchant_market_receipt_gain=1.);cfg['origin_markets']['tobacco']=['m0'];snap=dict(format='obsession.world-snapshot/2',metadata=dict(date='1337.1.1',playthrough_id='K5-real-market-receipt'),countries={'A':dict(capital='n0',tag='A'),'B':dict(capital='n1',tag='B')},markets={'m0':dict(center='n0',merchants={'A':1.}),'m1':dict(center='n1',merchants={'B':1.})},roads=[],locations={name:dict(owner='A' if i==0 else 'B',market='m0' if i==0 else 'm1',population=1.,culture='test',religion='catholic') for i,name in enumerate(names)})
    for mids in cfg['origin_markets'].values():
        for mid in mids:snap['markets'].setdefault(mid,dict(center=None,merchants={}))
    arrival=deepcopy(snap);arrival['metadata']['date']='1337.2.1';arrival['markets']['m0']['merchants']['B']=1.;end=deepcopy(snap);end['metadata']['date']='1337.3.1';tl=Timeline(g,[snap,arrival,end],kind='O',faith_groups=read(SOURCE/'inputs/registered_world/faith_groups.json'));tl.end=5;spec=deepcopy(read(SOURCE/'inputs/registered_world/acceptance_spec.json'));spec['targets']=[];run=StructuralRun(g,tl,cfg,spec,end_month=5,seed=0,events='none',mechanics_only=False);sim=run.sims['tobacco'];sim.fatigue[1]=1.;seen=[];observe=run.metrics.observe
    def observer(t,r,d):seen.extend(deepcopy(r.inputs_this_month));observe(t,r,d)
    run.metrics.kind='R';run.evaluator.padding=0;run.metrics.observe=observer;run.run();cases=[x for x in run.evaluator.cases if x['id']=='K5' and x['country']==tl.country_index['B']];assert len(cases)==1 and cases[0]['t0']==2;assert run.metrics.contact_evidence['tobacco']['type']=='contact_market_received' and run.metrics.contact_evidence['tobacco']['node']!=1;assert not any(x['type']=='contact' and x.get('node')==1 for x in seen);checks['K5_and_negative_real_receiver_input']=dict(pass_=True,K5=cases[0],external_first=run.metrics.external_first['tobacco'],contact_evidence=run.metrics.contact_evidence['tobacco'],no_fake_capital_contact=True,benchmark_harness='Original R diagnostic definitions over isolated world, zero O padding; not a historical world result')
    write(out/'checks.json',checks);print(json.dumps({k:v.get('pass_') for k,v in checks.items()}));return checks

def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True);a=p.parse_args();execute(ROOT/a.out)
if __name__=='__main__':main()
