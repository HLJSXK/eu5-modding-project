"""Native isolated time-scale evidence; explicitly not a full-world simulation."""
from pathlib import Path
from copy import deepcopy
from types import SimpleNamespace
import argparse, hashlib, json, sys, time
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import numpy as np
from .graph import from_adjacency, load_json
from .structural import StructuralRun
from .worlds import Timeline, canonical_hash

CASES=[('coffee_christian','coffee','catholic','chain'),('coffee_christian_wine','coffee','catholic','france_region'),('coffee_muslim','coffee','sunni','chain'),('tea_default','tea','hindu','chain'),('tea_buddhist','tea','mahayana','chain'),('tobacco_affinity13','tobacco','catholic','chain')]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def fixture(source,case,rate,months,n=5,source_mode=False,single_market=False):
    parent=read(source/'run_started.json');cfg=deepcopy(parent['config']);good,faith,region=case[1:]
    if rate!=1.:cfg['fixed']['endogenous_time_scale']=rate
    if source_mode:cfg['fixed']['origin_start']=[1337,1337]
    names=[f'n{i}' for i in range(n)];edges=[tuple(j for j in (i-1,i+1) if 0<=j<n) for i in range(n)]
    attrs=dict(region=[region]*n,continent=['asia']*n,area=['chain']*n,province=['chain']*n,subcontinent=['other']*n,raw_material=[None]*n)
    if source_mode:
        attrs['raw_material'][0]='coffee'
        for key,value in cfg['profiles']['coffee'].get('origin_where',{}).items():attrs[key]=[(value[0] if isinstance(value,list) else value)]*n
    graph=from_adjacency(edges,names=names,owner=list(range(n)),group_names=[f'A{i}' for i in range(n)],attrs=attrs)
    snap=dict(format='obsession.world-snapshot/2',metadata=dict(date='1337.1.1',playthrough_id='explicit-isolated-time-scale'),countries={f'A{i}':dict(capital=name,tag=f'A{i}') for i,name in enumerate(names)},markets={f'm{i}':dict(center=name,merchants={f'A{i}':1.}) for i,name in enumerate(names)},roads=[],locations={name:dict(owner=f'A{i}',market='m0' if single_market else f'm{i}',population=1.,culture='test',religion=faith,raw_material='coffee' if source_mode and i==0 else None) for i,name in enumerate(names)})
    if source_mode:
        for key,value in cfg['profiles']['coffee'].get('origin_where',{}).items():
            for row in snap['locations'].values():row[key]=value[0] if isinstance(value,list) else value
    for mids in cfg.get('origin_markets',{}).values():
        for mid in mids:snap['markets'].setdefault(mid,dict(center=None,merchants={}))
    timeline=Timeline(graph,[snap],kind='R',faith_groups=read(source/'inputs/registered_world/faith_groups.json'));timeline.end=months
    run=StructuralRun(graph,timeline,cfg,read(source/'inputs/registered_world/acceptance_spec.json'),end_month=months,seed=0,events='none',mechanics_only=True)
    sim=run.sims[good]
    assert all(np.all(s.x==0) and np.all(s.fatigue==0) for s in run.sims.values())
    if not source_mode:
        prepare=run.prepare_good
        def start(s,opening=False):
            prepare(s,opening=opening)
            if s is sim and s.t==0 and not opening:
                s.open_wave('isolated_same_28_point_initial_impulse');assert s.inject(0,28.,'contact',dict(market=int(run.state.market[0]),facts=[]))
        run.prepare_good=start
    return run,sim

def metrics(x):
    rows=[]
    for v in range(x.shape[1]):
        series=x[:,v];hits=np.flatnonzero(series>=20);first=int(hits[0]) if len(hits) else None
        end=next((i for i in range(first+1,len(series)) if series[i]<20),None) if first is not None else None
        rows.append(dict(first20=first,first45=int(np.flatnonzero(series>=45)[0]) if np.any(series>=45) else None,peak=float(series.max()),peak_month=int(series.argmax()),first_hot_end=end,first_hot_months=end-first if first is not None and end is not None else None,first_hot_right_censored=first is not None and end is None))
    return rows

def native(source,case,rate,out,months,n=5,source_mode=False):
    run,sim=fixture(source,case,rate,months,n,source_mode);x=np.empty((months,n));f=np.empty_like(x);mx=np.empty_like(x);mf=np.empty_like(x);source_offers=np.zeros(months)
    def observe(t,r,d):
        x[t]=sim.x;f[t]=sim.fatigue;mx[t]=sim.market_x[run.state.market];mf[t]=sim.market_fatigue[run.state.market];source_offers[t]=sim.sources.get(0,0.)
    run.metrics=SimpleNamespace(observe=observe);run.run()
    np.savez_compressed(out,x=x,f=f,market_x=mx,market_f=mf,source_offer=source_offers)
    assert not run.contact_signal_diagnostics and not run.event_log
    return dict(case=case[0],rate=rate,months=months,nodes=n,metrics=metrics(x),source_offered_total=float(source_offers.sum()),source_positive_months=int(np.count_nonzero(source_offers)),external_inputs='One t0 +28 impulse only' if not source_mode else 'Native coffee origin at t0; continuous source scaled and duration stretched',state_hash=canonical_hash(dict(x={g:s.x.tolist() for g,s in run.sims.items()},f={g:s.fatigue.tolist() for g,s in run.sims.items()},U={g:int(s.U) for g,s in run.sims.items()},rng={g:[s.contact_rng.getstate(),s.ownership_rng.getstate(),s.origin_rng.getstate()] for g,s in run.sims.items()},queue={g:[s.head,s.tail,s.length] for g,s in run.sims.items()})))

def market(source,rate,months,out):
    run,sim=fixture(source,CASES[3],rate,months,n=25,single_market=True)
    sim.x[:]=28.;arr=np.empty((months,4));m=int(run.state.market[0])
    for t in range(months):
        sim.t=t;sim.snapshot_market_strength();arr[t]=[sim.market_x[m],sim.market_fatigue[m],sim.market_strength[m],sim.market_actual_drive[m]]
    np.savez_compressed(out,market=arr)
    return dict(rate=rate,months=months,normalized_forcing='N=25 fixed hot eligible locations; native market dynamics only; no location reaction',peak=float(arr[:,0].max()),peak_month=int(arr[:,0].argmax()),first20=int(np.flatnonzero(arr[:,0]>=20)[0]) if np.any(arr[:,0]>=20) else None)

def full_prefix(source,out):
    parent=read(source/'run_started.json');inputs=source/'inputs/registered_world';priors=read(inputs/'world_priors.json');base=read(source/'inputs/R_base.json');graph=load_json(source/'inputs/graph/eu5_1337.json')
    timeline=Timeline(graph,[base.get('snapshot',base)],kind='R',facts=read(inputs/'world_facts.json')['facts'],seed=0,faith_groups=read(inputs/'faith_groups.json'),omit_wc=True,residency_power=priors['foreign_share_quantiles'][priors['r_common_share_quantile']])
    assert timeline.hash==parent['world_hash']
    run=StructuralRun(graph,timeline,parent['config'],read(inputs/'acceptance_spec.json'),end_month=2,seed=0,events='none',mechanics_only=True);run.run()
    np.savez_compressed(out,**{g+'_'+field:getattr(s,field) for g,s in run.sims.items() for field in ['x','fatigue','market_x','market_fatigue','market_marker','sender_snapshot']})
    return dict(U={g:s.U for g,s in run.sims.items()},ledger=run.ledger,months=2)

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source-run',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--compat-only',action='store_true');args=ap.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=False);source=args.source_run
    result=dict(kind='Explicit isolated native time-scale verification; not full-world experiment',source_run=str(source),source_result_sha256=sha(source/'result.json'),cases=[])
    cases=CASES[:1] if args.compat_only else CASES
    for case in cases:
        for rate in ([1.] if args.compat_only else [1.,.1]):
            months=1600 if rate==1 else 16000;row=native(source,case,rate,out/(case[0]+f'_{rate:g}.npz'),months);result['cases'].append(row);print(json.dumps(row),flush=True)
    result['prefix']=full_prefix(source,out/'full_world_prefix_s1.npz')
    if not args.compat_only:
        result['source_pulse']=[];result['market']=[]
        for rate in [1.,.1]:
            months=1600 if rate==1 else 16000
            result['source_pulse'].append(native(source,CASES[2],rate,out/f'source_{rate:g}.npz',months,n=1,source_mode=True))
            result['market'].append(market(source,rate,months,out/f'market_{rate:g}.npz'))
    write(out/'results.json',result)
if __name__=='__main__':main()
