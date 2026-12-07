"""Independent finite-chain extension of the frozen two-hop J experiment."""
from __future__ import annotations
import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys,time
from types import SimpleNamespace
import numpy as np
from . import adjacency_boundary as base
from .graph import from_adjacency
from .structural import StructuralRun
from .worlds import Timeline,canonical_hash
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')

class Stop(Exception):pass

def evaluate(case,J,parent,faiths,n=10,months=6000,contract="overlap"):
    begin=time.perf_counter();names=[f'n{i}' for i in range(n)]
    _,good,faith,region=case
    graph=from_adjacency([tuple(v for v in (i-1,i+1) if 0<=v<n) for i in range(n)],names=names,
        owner=list(range(n)),group_names=[f'A{i}' for i in range(n)],
        attrs={'region':[region]*n,'continent':['asia']*n,'area':['chain']*n,'province':['chain']*n,
               'subcontinent':['other']*n,'raw_material':[None]*n})
    snapshot=dict(format='obsession.world-snapshot/2',metadata=dict(date='1337.1.1',playthrough_id='isolated-chain-J'),
        countries={f'A{i}':dict(capital=name,tag=f'A{i}') for i,name in enumerate(names)},
        markets={f'm{i}':dict(center=name,merchants={f'A{i}':1.}) for i,name in enumerate(names)},roads=[],
        locations={name:dict(owner=f'A{i}',market=f'm{i}',population=1.,culture='test',religion=faith) for i,name in enumerate(names)})
    for origin_ids in parent['config'].get('origin_markets',{}).values():
        for market_id in origin_ids:snapshot['markets'].setdefault(market_id,dict(center=None,merchants={}))
    cfg=deepcopy(parent['config']);cfg['fixed']['any_hot_J']=J
    restored=deepcopy(cfg);restored['fixed']['any_hot_J']=.18
    assert restored==parent['config']
    timeline=Timeline(graph,[snapshot],kind='R',faith_groups=faiths)
    run=StructuralRun(graph,timeline,cfg,base.read(base.PARENT/'inputs/registered_world/acceptance_spec.json'),
                      events='none',seed=0,end_month=months,mechanics_only=True)
    assert all(np.all(s.x==0) and np.all(s.fatigue==0) and not np.any(s.origin_node_mask) for s in run.sims.values())
    actual_injects=[]
    for g,s in run.sims.items():
        original=s.inject
        def inject(v,amount,kind,source=None,g=g,s=s,original=original):
            before=float(s.x[v]);accepted=original(v,amount,kind,source)
            actual_injects.append(dict(good=g,node=v,month=s.t,kind=kind,delta=float(s.x[v]-before),accepted=bool(accepted)))
            return accepted
        s.inject=inject
    sim=run.sims[good];prepare=run.prepare_good
    def prepared(s,opening=False):
        prepare(s,opening=opening)
        if s is sim and s.t==0 and not opening:
            s.open_wave('isolated_single_contact');assert s.inject(0,28.,'contact',{'market':int(run.state.market[0]),'facts':[]})
    run.prepare_good=prepared
    first=[None]*n;first[0]=0;first_f=[None]*n;first_f[0]=0.;ends=[None]*n
    rows=[];adj={};market={};services={};bad_off=[];premarket=[]
    original_adj=sim.any_hot_adjacency_input
    def adjacency(v,p):
        amount=original_adj(v,p);adj[sim.t,v]=amount
        if amount and not any(sim.sender_snapshot[u] for u in graph.incoming[v]):bad_off.append((sim.t,v))
        return amount
    sim.any_hot_adjacency_input=adjacency
    original_terms=sim.local_terms
    def terms(v,p,retention,old=None):
        result=original_terms(v,p,retention,old);market[sim.t,v]=result[2]
        if first[v] is None and result[2]>0:premarket.append((sim.t,v))
        return result
    sim.local_terms=terms
    original_serve=sim._serve
    def serve(t):
        v=sim.head;services[t,v]=services.get((t,v),0)+1;return original_serve(t)
    sim._serve=serve
    def observe(t,r,d):
        for v in range(n):
            if first[v] is None and sim.x[v]>=20:first[v]=t;first_f[v]=float(sim.fatigue[v])
            if first[v] is not None and ends[v] is None and sim.x[v]<20:ends[v]=t
        rows.append(dict(x=sim.x.tolist(),f=sim.fatigue.tolist(),snapshot=sim.sender_snapshot.astype(int).tolist(),
            adjacency=[adj.get((t,v),0.) for v in range(n)],market=[market.get((t,v),0.) for v in range(n)],services=[services.get((t,v),0) for v in range(n)]))
        if contract=='overlap':
            for v in range(1,n):
                if ends[v-1] is not None and (first[v] is None or first[v]>=ends[v-1]):raise Stop()
            if all(a is not None for a in first) and all(b is not None for b in ends[:-1]):raise Stop()
        else:
            # Exact absorbing extinction: no local x or market x can offer future
            # positive inputs. Retained fatigue may remain, but no source/facts/
            # events/foreign merchants or ownership transfers exist in fixture.
            if all(a is not None for a in first):raise Stop()
            if t>0 and np.all(sim.x==0) and np.all(sim.market_x==0):raise Stop()
    run.metrics=SimpleNamespace(observe=observe)
    try:run.run()
    except Stop:pass
    failed=next((v for v in range(1,n) if ends[v-1] is not None and (first[v] is None or first[v]>=ends[v-1])),None)
    extinct=bool(np.all(sim.x==0) and np.all(sim.market_x==0))
    if contract=='overlap':
        status='fail' if failed is not None else 'pass' if all(a is not None for a in first) else 'censored'
    else:
        status='pass' if all(a is not None for a in first) else 'fail' if extinct else 'censored'
        failed=None if status!='fail' else next((i for i,v in enumerate(first) if v is None),None)
    assert len(actual_injects)==1 and actual_injects[0]['node']==0 and actual_injects[0]['month']==0 and actual_injects[0]['delta']==28
    assert not run.contact_signal_diagnostics and not run.event_log and not bad_off and not premarket
    assert all(s.reaction_passes==len(rows) for s in run.sims.values()) and all(k<=1 for k in services.values())
    firstpos=[next((t for t,row in enumerate(rows) if row['x'][v]>0),None) for v in range(n)]
    assert all(firstpos[v] is None or (first[v-1] is not None and firstpos[v]>first[v-1]) for v in range(1,n))
    record=dict(case=case[0],J=J,nodes=n,contract=contract,status=status,failed_hop=failed,exact_absorbing_extinction=extinct,
        extinction_month=len(rows)-1 if extinct else None,first20=first,f_at_first20=first_f,
        first_end_exclusive=ends,hot_duration=[None if a is None or b is None else b-a for a,b in zip(first,ends)],
        interhop_months=[None if a is None or b is None else b-a for a,b in zip(first,first[1:])],
        donor_margin_months=[None if a is None or b is None else b-a for a,b in zip(first[1:],ends[:-1])],
        observed_months=len(rows),requested_months=months,effective_horizon=run.end,timeline_end=timeline.end,
        actual_inject_calls=actual_injects,positive_market_before_first_hot=len(premarket),donor_off_positive_doses=len(bad_off),
        service_counts=[sum(row['services'][v] for row in rows) for v in range(n)],U=int(sim.U),config_sha256=canonical_hash(cfg),fixture_world_sha256=timeline.hash,
        elapsed_seconds=time.perf_counter()-begin)
    return record,rows

def main():
    raise RuntimeError('Historical experiment entry retired by latest-only cleanup. Use epsilon_experiment --current or --reproduce-run tmp/j1517_play_20261116 with fresh output; see handoff91. Original executed source remains in immutable latest source/code archive where applicable.')

    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--nodes',type=int,default=10)
    p.add_argument('--contract',choices=['overlap','sustained'],default='overlap')
    p.add_argument('--months',type=int,default=6000);p.add_argument('--j',type=float,nargs='+',default=[.1522,.1532,.18])
    p.add_argument('--cases',nargs='+',default=[c[0] for c in base.CASES]);args=p.parse_args()
    assert args.nodes>=3 and 0<args.months<=6000
    out=Path(args.out).resolve();assert out.is_relative_to(base.ROOT) and not out.exists();out.mkdir(parents=True)
    parent,faiths,saved=base.bind();start=time.perf_counter()
    protocol=dict(version='finite-chain-extension/1',source_sha256=base.sha(Path(__file__)),base_source_sha256=base.sha(Path(base.__file__)),
        runtime_hash=base.code_hash(),parent_manifest_sha256=base.sha(base.PARENT/'run_started.json'),saved_world_inputs=saved,
        nodes=args.nodes,requested_months=args.months,J=args.j,cases=args.cases,command=sys.argv,contract_name=args.contract,
        contract=('Every consecutive receiver reaches20 before donor first continuous hot episode ends' if args.contract=='overlap' else 'Every receiver eventually reaches20 within actual horizon; parent may turn off before child self-excites; failure only exact all-node x=0 AND all-market x=0, with no future sources; otherwise censored')+'; native production monthly calendar, one t0 +28, separate owner/market per node, no raw/facts/events',
        relation_to_two_hop='Independent stronger finite-chain extension; original 3-node results remain unchanged; no claim of an infinite-chain theorem')
    base.write(out/'protocol.json',protocol);records=[];arrays={};index=[]
    ordered=sorted([c for c in base.CASES if c[0] in args.cases],key=lambda c:c[0]!='coffee_christian_wine')
    for J in args.j:
        for case in ordered:
            rec,rows=evaluate(case,J,parent,faiths,args.nodes,args.months,args.contract);records.append(rec)
            with (out/'evaluations.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
            prefix=f't{len(index)}';index.append(dict(prefix=prefix,case=case[0],J=J,months=len(rows)))
            for field in ('x','f','snapshot','adjacency','market','services'):arrays[prefix+'_'+field]=np.asarray([r[field] for r in rows])
            print(json.dumps(rec,ensure_ascii=False),flush=True)
    np.savez_compressed(out/'traces.npz',**arrays);base.write(out/'trace_index.json',index)
    base.write(out/'result.json',dict(protocol_sha256=base.sha(out/'protocol.json'),records=records,elapsed_seconds=time.perf_counter()-start,runtime_hash_after=base.code_hash()))
if __name__=='__main__':main()
