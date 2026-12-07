"""Current-runtime, isolated J-only adjacency boundary; never changes science runs.

Run: python -m tools.obsession_sim.adjacency_boundary --out <new directory>
The independent markets preserve native local feedback and eliminate remote market
transfer. All goods run through StructuralRun; only the studied good gets one t0
contact inject. mechanics_only removes historical scorers, not physical rules.
"""
from __future__ import annotations
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace
import numpy as np

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from .experiment import code_hash
from .graph import from_adjacency
from .structural import StructuralRun
from .worlds import Timeline, canonical_hash

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / 'tmp/obsession_merchant_world_full_20261116'
CASES = (
    ('coffee_christian_B0', 'coffee', 'catholic', 'chain'),
    ('coffee_christian_wine', 'coffee', 'catholic', 'france_region'),
    ('coffee_muslim_B0', 'coffee', 'sunni', 'chain'),
    ('tea_default', 'tea', 'hindu', 'chain'),
    ('tea_buddhist', 'tea', 'mahayana', 'chain'),
    ('tobacco_affinity13', 'tobacco', 'catholic', 'chain'),
)

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')

def bind():
    parent = read(PARENT / 'run_started.json')
    assert code_hash() == parent['runtime_hash'], 'Physical runtime differs from current'
    assert read(ROOT / 'docs/design/obsession/experiments/current_working_config.json') == parent['config']
    saved = read(PARENT / 'inputs/registered_world/manifest.json')
    assert saved == parent['saved_world_inputs']
    for name, digest in saved.items():
        assert sha(PARENT / 'inputs/registered_world' / name) == digest
    assert len(saved) == 8
    assert parent['config']['fixed']['any_hot_J'] == .18
    return parent, read(PARENT / 'inputs/registered_world/faith_groups.json'), saved

def fixture(case, J, parent, faiths, months, injection_kind):
    _, good, faith, region = case
    names = ['n0', 'n1', 'n2']
    graph = from_adjacency([(1,), (0, 2), (1,)], names=names,
        owner=[0, 1, 2], group_names=['A0', 'A1', 'A2'],
        attrs={'region':[region]*3, 'continent':['asia']*3,
               'area':['chain']*3, 'province':['chain']*3,
               'subcontinent':['other']*3, 'raw_material':[None]*3})
    snapshot = dict(format='obsession.world-snapshot/2',
        metadata=dict(date='1337.1.1', playthrough_id='isolated-J-boundary'),
        countries={f'A{i}':dict(capital=name, tag=f'A{i}') for i,name in enumerate(names)},
        markets={f'm{i}':dict(center=name, merchants={f'A{i}':1.}) for i,name in enumerate(names)},
        roads=[], locations={name:dict(owner=f'A{i}',market=f'm{i}',population=1.,
            culture='test',religion=faith) for i,name in enumerate(names)})
    # Keep every native stable origin ID valid without assigning any node to it.
    for origin_ids in parent['config'].get('origin_markets',{}).values():
        for market_id in origin_ids:
            snapshot['markets'].setdefault(market_id,dict(center=None,merchants={}))
    cfg = deepcopy(parent['config']); cfg['fixed']['any_hot_J'] = J
    restored=deepcopy(cfg); restored['fixed']['any_hot_J']=.18
    assert restored == parent['config'], 'J-only contract violated'
    timeline = Timeline(graph, [snapshot], kind='R', faith_groups=faiths)
    spec=read(PARENT / 'inputs/registered_world/acceptance_spec.json')
    run=StructuralRun(graph,timeline,cfg,spec,end_month=months,seed=0,
                      events='none',mechanics_only=True)
    assert all(np.all(s.x==0) and np.all(s.fatigue==0) and not np.any(s.zone_mask)
               and not np.any(s.origin_node_mask) for s in run.sims.values())
    sim=run.sims[good]; injections=[]; actual_injects=[]
    for g,s in run.sims.items():
        original_inject=s.inject
        def checked_inject(v,amount,kind,source=None,s=s,g=g,original_inject=original_inject):
            before=float(s.x[v]);accepted=original_inject(v,amount,kind,source)
            actual_injects.append(dict(good=g,month=s.t,node=v,kind=kind,amount=amount,accepted=bool(accepted),delta=float(s.x[v]-before)))
            return accepted
        s.inject=checked_inject
    run.boundary_actual_injects=actual_injects
    prepare=run.prepare_good
    def initialize(s, opening=False):
        prepare(s,opening=opening)
        if s is sim and s.t==0 and not opening:
            s.open_wave('isolated_single_contact')
            source=({'market':int(run.state.market[0]),'facts':[]} if injection_kind=='contact' else {'node':0,'population_share':1.})
            accepted=s.inject(0,28.,injection_kind,source)
            injections.append(dict(month=0,node=0,amount=28.,accepted=bool(accepted)))
    run.prepare_good=initialize
    return run,sim,injections,canonical_hash(snapshot),canonical_hash(cfg)

class Finished(Exception):
    pass

def evaluate(case, J, parent, faiths, months=2400, instrument=True, full_window=False, injection_kind='contact'):
    begin=time.perf_counter();run,sim,injections,world,cfg=fixture(case,J,parent,faiths,months,injection_kind)
    rows=[];first=[None]*3;ends=[None]*3
    # The explicit t0 injection establishes node0's initial hot episode even if
    # reaction/service later changes its end-of-month state.
    first[0]=0
    offers={};services={};market={};positive_market_before_hot=[];bad_off=[]
    if instrument:
        adjacency=sim.any_hot_adjacency_input
        def observed_adj(v,p):
            value=adjacency(v,p);offers[(sim.t,v)]=float(value)
            if value and not any(sim.sender_snapshot[u] for u in sim.g.incoming[v]):
                bad_off.append((sim.t,v,value))
            return value
        sim.any_hot_adjacency_input=observed_adj
        terms=sim.local_terms
        def observed_terms(v,p,retention,old=None):
            result=terms(v,p,retention,old);market[(sim.t,v)]=float(result[2])
            if first[v] is None and result[2]>0:
                positive_market_before_hot.append((sim.t,v,float(result[2])))
            return result
        sim.local_terms=observed_terms
        serve=sim._serve
        def observed_serve(t):
            v=sim.head;services[(t,v)]=services.get((t,v),0)+1
            return serve(t)
        sim._serve=observed_serve
    def observe(t,r,d):
        x=sim.x.copy();f=sim.fatigue.copy()
        for v in range(3):
            if first[v] is None and x[v]>=20:first[v]=t
            if first[v] is not None and ends[v] is None and x[v]<20:ends[v]=t
        rows.append(dict(month=t,x=x.tolist(),f=f.tolist(),snapshot=sim.sender_snapshot.astype(int).tolist(),
            adjacency=[offers.get((t,v),0.) for v in range(3)],
            market=[market.get((t,v),0.) for v in range(3)],
            services=[services.get((t,v),0) for v in range(3)],U=int(sim.U)))
        # Failure can be certified only after the corresponding donor's first
        # continuous hot episode actually ends; successful pairs need no wait
        # beyond the n1 episode end and n0 episode end.
        if not full_window:
            if ends[0] is not None and (first[1] is None or first[1]>=ends[0]):raise Finished()
            if ends[1] is not None and ends[0] is not None:raise Finished()
    run.metrics=SimpleNamespace(observe=observe)
    try:run.run()
    except Finished:pass
    tlast=len(rows)-1
    hop1=first[1] is not None and (ends[0] is None or first[1]<ends[0])
    hop2=hop1 and first[2] is not None and (ends[1] is None or first[2]<ends[1])
    if not hop1:
        status='fail' if ends[0] is not None else 'censored'
        reason='first_hop_missed_first_donor_episode' if status=='fail' else 'first_donor_episode_right_censored'
    elif not hop2:
        status='fail' if ends[1] is not None else 'censored'
        reason='second_hop_missed_first_donor_episode' if status=='fail' else 'second_donor_episode_right_censored'
    else:status,reason='pass','two_hops_within_first_donor_episodes'
    firstpos=[next((row['month'] for row in rows if row['x'][v]>0),None) for v in range(3)]
    if instrument:
        assert not bad_off and not positive_market_before_hot
        assert firstpos[1] is None or firstpos[1]>=1
        assert firstpos[2] is None or (first[1] is not None and firstpos[2]>first[1])
        assert all(k<=1 for k in services.values())
        assert all(s.reaction_passes==len(rows) for s in run.sims.values())
    assert injections==[dict(month=0,node=0,amount=28.,accepted=True)]
    assert len(run.boundary_actual_injects)==1 and run.boundary_actual_injects[0]['node']==0
    assert run.boundary_actual_injects[0]['delta']==28. and run.boundary_actual_injects[0]['month']==0
    assert not run.contact_signal_diagnostics and not run.event_log
    assert all(not s.sources for s in run.sims.values())
    assert all(np.all(s.x==0) for g,s in run.sims.items() if g!=case[1])
    record=dict(case=case[0],good=case[1],J=J,status=status,reason=reason,
        first20=first,first_positive=firstpos,first_episode_end_exclusive=ends,
        first_hot_months=[None if a is None or b is None else b-a for a,b in zip(first,ends)],
        observed_months=len(rows),window_months=months,B=float(run.preemption_load(case[1],1)),
        affinity=float(parent['config']['profiles'][case[1]].get('affinity',1.)*
            parent['config']['profiles'][case[1]].get('religion_group',{}).get(run.state.religion_group[1],1.)),
        injections=injections,actual_inject_calls=run.boundary_actual_injects,config_sha256=cfg,fixture_world_sha256=world,
        positive_market_before_first_hot=len(positive_market_before_hot),donor_off_positive_doses=len(bad_off),
        remote_contact_diagnostics=len(run.contact_signal_diagnostics),events=len(run.event_log),
        service_count_by_node=[sum(row['services'][v] for row in rows) for v in range(3)],
        reaction_passes=sim.reaction_passes,U=int(sim.U),elapsed_seconds=time.perf_counter()-begin)
    state=dict(x={g:s.x.tolist() for g,s in run.sims.items()},f={g:s.fatigue.tolist() for g,s in run.sims.items()},
        U={g:int(s.U) for g,s in run.sims.items()},ledger=run.ledger,
        market_and_snapshot={g:{field:(getattr(s,field).tolist() if getattr(s,field,None) is not None else None)
            for field in ('market_x','market_fatigue','market_marker','market_strength','market_delta',
                          'market_hot_count','market_drive','market_actual_drive','sender_snapshot',
                          'shared_country','shared_market','shared_open_country','shared_open_market')}
            for g,s in run.sims.items()},
        queue={g:[s.head,s.length,s.q.tolist() if hasattr(s.q,'tolist') else list(s.q)] for g,s in run.sims.items()},
        rng={g:[s.contact_rng.getstate(),s.ownership_rng.getstate(),s.origin_rng.getstate()] for g,s in run.sims.items()})
    return record,rows,canonical_hash(state)

def main():
    raise RuntimeError('Historical experiment entry retired by latest-only cleanup. Use epsilon_experiment --current or --reproduce-run tmp/j1517_play_20261116 with fresh output; see handoff91. Original executed source remains in immutable latest source/code archive where applicable.')

    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True)
    parser.add_argument('--baseline-only',action='store_true');parser.add_argument('--months',type=int,default=2400)
    args=parser.parse_args();out=Path(args.out).resolve()
    assert out.is_relative_to(ROOT) and not out.exists(), 'Use a fresh workspace output directory'
    parent,faiths,saved=bind();out.mkdir(parents=True)
    start=time.perf_counter();script_sha=sha(Path(__file__))
    protocol=dict(version='current-J-only-isolated-adjacency-boundary/1',created='2026-11-16',
        parent_run=str(PARENT.relative_to(ROOT)),parent_manifest_sha256=sha(PARENT/'run_started.json'),
        parent_result_sha256=sha(PARENT/'result.json'),parent_source_bundle_sha256=sha(PARENT/'source_bundle.json'),
        runtime_hash=code_hash(),parent_world_hash=parent['world_hash'],saved_world_inputs=saved,
        script_sha256=script_sha,command=sys.argv,python=sys.executable,months=args.months,
        cases=[list(c) for c in CASES],change='Only fixed.any_hot_J; all other config values exactly current',
        contract='3-node bidirectional chain; cold x=f=0; one native contact +28 at n0 during t0 prepare after sender snapshot; n1/n2 each reach20 before previous donor first hot episode ends',
        fixture_isolation='One owner and one market per node, only domestic merchants, no raw, no facts, no events. Native local market feedback retained. Not a full-world experiment.',
        resolution=.0001,coarse_step=.01,zero_endpoint='Native J<=0 rejection; cold recipient stays x=f=0 with J=0 and no cross-market/external inputs, an analytical endpoint, not a production simulation',
        stopping='2400-month maximum; only stop early after donor first episodes close; unclosed unsuccessful episode is censored')
    write(out/'protocol.json',protocol)
    records=[];cache={};traces={}
    def get(case,J,keep=False):
        key=(case[0],round(J,8))
        if key not in cache:
            rec,rows,_=evaluate(case,J,parent,faiths,args.months)
            cache[key]=rec;records.append(rec)
            with (out/'evaluations.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
            if keep:traces[key]=rows
            print(json.dumps({k:rec[k] for k in ('case','J','status','first20','first_episode_end_exclusive','elapsed_seconds')}),flush=True)
        elif keep and key not in traces:
            rec,rows,_=evaluate(case,J,parent,faiths,args.months);assert rec['status']==cache[key]['status'];traces[key]=rows
        return cache[key]
    baseline=[get(c,.18,True) for c in CASES]
    write(out/'baseline.json',baseline)
    # Instrumentation purity covers the limiting wine environment through 240
    # real months, including all goods, U, FIFO and native RNG state.
    a,_,hash_a=evaluate(CASES[1],.18,parent,faiths,240,True,True)
    b,_,hash_b=evaluate(CASES[1],.18,parent,faiths,240,False,True)
    assert hash_a==hash_b
    purity=dict(months=240,state_hash=hash_a,uninstrumented_state_hash=hash_b,equal=True,
                fields='all-good x/f/U, native markets/markers/strength/drives/aggregates/sender snapshot, ledger, FIFO head/length/next array, contact/ownership/origin RNG')
    _,_,ownership_hash=evaluate(CASES[1],.18,parent,faiths,240,True,True,'ownership')
    assert ownership_hash==hash_a
    purity['contact_ownership_equivalent_state_hash']=ownership_hash
    write(out/'observer_neutrality.json',purity)
    boundaries=[]
    if not args.baseline_only:
        for i in range(17,0,-1):
            for c in CASES:get(c,i/100.)
        for c in CASES:
            samples=sorted([r for (name,_),r in cache.items() if name==c[0]],key=lambda r:r['J'])
            flips=[(a['J'],b['J'],a['status'],b['status']) for a,b in zip(samples,samples[1:]) if a['status']!=b['status']]
            passes=[r for r in samples if r['status']=='pass']
            if not passes:
                boundaries.append(dict(case=c[0],status='baseline_contract_infeasible',coarse_flips=flips));continue
            hi=min(r['J'] for r in passes)
            below=[r['J'] for r in samples if r['J']<hi and r['status']=='fail']
            lo=max(below,default=0.)
            # Finite-grid refinement of every coarse fail->pass transition;
            # report flips instead of asserting global strict monotonicity.
            intervals=[]
            transitions=[(a['J'],b['J']) for a,b in zip(samples,samples[1:]) if a['status']=='fail' and b['status']=='pass']
            if hi==.01:transitions=[(0.,.01)]+transitions
            for left,right in transitions:
                while round((right-left)*10000)>1:
                    middle=round((round(left*10000)+round(right*10000))//2/10000,4)
                    r=get(c,middle)
                    if r['status']=='pass':right=middle
                    elif r['status']=='fail':left=middle
                    else:break
                # Direct adjacent samples make the finite-resolution claim.
                get(c,right,True)
                if left>0:get(c,left,True)
                intervals.append(dict(fail_J=left,pass_J=right,width=round(right-left,8),
                    status='resolved' if round(right-left,8)<=.0001 else 'unresolved_censored'))
            chosen=min((v['pass_J'] for v in intervals),default=hi)
            get(c,chosen,True)
            boundaries.append(dict(case=c[0],status='resolved' if intervals and all(v['status']=='resolved' for v in intervals) else 'unresolved',coarse_flips=flips,intervals=intervals,
                minimum_observed_pass_J=chosen,small_margin_J=round(min(.18,chosen+.001),4)))
        resolved=[b for b in boundaries if b['status']=='resolved']
        if len(resolved)==len(CASES):
            strict=max(b['minimum_observed_pass_J'] for b in resolved)
            margin=round(min(.18,strict+.001),4)
            strict_rows=[get(c,strict,True) for c in CASES]
            margin_rows=[get(c,margin,True) for c in CASES]
            strict_failures=[r['case'] for r in strict_rows if r['status']!='pass']
            margin_failures=[r['case'] for r in margin_rows if r['status']!='pass']
            if strict_failures:strict=None
            if margin_failures:margin=None
        else:strict=margin=None
    else:strict=margin=None
    strict_all_case_pass=bool(strict is not None and all(cache[c[0],strict]['status']=='pass' for c in CASES))
    margin_all_case_pass=bool(margin is not None and all(cache[c[0],margin]['status']=='pass' for c in CASES))
    if strict is not None:assert strict_all_case_pass
    if margin is not None:assert margin_all_case_pass
    arrays={};trace_index=[]
    for i,((case,J),rows) in enumerate(traces.items()):
        prefix=f't{i}';trace_index.append(dict(prefix=prefix,case=case,J=J,months=len(rows)))
        for field in ('x','f','snapshot','adjacency','market','services','U'):
            arrays[prefix+'_'+field]=np.asarray([r[field] for r in rows])
    np.savez_compressed(out/'traces.npz',**arrays);write(out/'trace_index.json',trace_index)
    result=dict(protocol_sha256=sha(out/'protocol.json'),baseline_all_pass=all(r['status']=='pass' for r in baseline),
        evaluations=len(records),boundaries=boundaries,strict_all_case_candidate_J=strict,small_margin_candidate_J=margin,
        actual_all_case_pass=strict_all_case_pass,small_margin_all_case_pass=margin_all_case_pass,
        candidate_failed_cases=locals().get('strict_failures',[]),small_margin_failed_cases=locals().get('margin_failures',[]),
        elapsed_seconds=time.perf_counter()-start,runtime_hash_after=code_hash(),script_sha256=script_sha,
        observer_neutrality=purity,finite_grid_only=True,
        limitations=['Isolated local propagation, not historical timing/coverage','Retained fatigue and native local market cooling can stop later relapses','No global strict monotonicity theorem; coarse flips and local brackets only','J=0 analytical endpoint; native runtime requires positive J'])
    assert result['runtime_hash_after']==parent['runtime_hash'] and sha(Path(__file__))==script_sha
    write(out/'result.json',result)
    print(json.dumps(result,ensure_ascii=False),flush=True)

if __name__=='__main__':main()





