"""Parameter diagnostics using the production StructuralRun, never a surrogate."""
from copy import deepcopy
import argparse
import json
import hashlib
from pathlib import Path
import time
import numpy as np
from .graph import from_adjacency
from .structural import StructuralRun
from .worlds import Timeline, canonical_hash
ROOT=Path(__file__).resolve().parents[2]
PARENT=ROOT/'tmp/obsession_local_input4x_p024_20261111'

def micro(config,topology='chain',competition=False,months=1200,religion='sunni',signal=28,isolated=False):
    n=13
    edges=[(i,i+1) for i in range(n-1)]
    if topology=='hub':edges=[(0,i) for i in range(1,n)]
    if topology=='bottleneck':edges=[(i,j) for start in (0,6) for i in range(start,start+6) for j in range(i+1,start+6)]+[(5,6),(11,12)]
    adj=[tuple(j if i==v else i for i,j in edges if v in (i,j)) for v in range(n)]
    names=[f'n{i}' for i in range(n)]
    g=from_adjacency(adj,names=names,owner=[0]*n,group_names=['A'],attrs={'region':['test']*n,'continent':['asia']*n,'subcontinent':['test']*n,'raw_material':[None]*n})
    snap=dict(format='obsession.world-snapshot/2',metadata=dict(date='1337.1.1',playthrough_id='parameter-micro'),countries={'A':dict(capital='n0',tag='A')},markets={'m':dict(center='n0',merchants={'A':1.})},roads=[],locations={name:dict(owner='A',market='m',population=1.,culture='test',religion=religion) for name in names})
    cfg=deepcopy(config);cfg['initial_customs']={};cfg['fixed']['origin_start']=[2500,2501]
    if isolated:cfg['params'].update(internal_rate=0.,lambda_contact=0.,lambda_ownership=0.)
    spec=json.loads((ROOT/'tools/obsession_sim/acceptance_spec.json').read_text())
    r=StructuralRun(g,Timeline(g,[snap],kind='R',faith_groups={'sunni':'muslim','catholic':'christian'}),cfg,spec,end_month=months,mechanics_only=True)
    coffee,tea=r.sims['coffee'],r.sims['tea']
    coffee.open_wave();coffee.inject(0,signal,'event',{'fixture':'finite pulse'})
    if competition:
        tea.open_wave()
        if competition=='incumbent':
            for v in range(n):tea.inject(v,70,'event',{'fixture':'incumbent'})
            for _ in range(cfg['fixed']['aggregate_slices']):tea.refresh_aggregates()
        else:tea.inject(n-1,28,'event',{'fixture':'finite rival pulse'})
    if signal<20:
        for v in range(1,n):coffee.inject(v,signal,'event',{'fixture':'small perturbation'})
    trace=[];ftrace=[];original=coffee._finish_month
    def observe(*args):
        original(*args);trace.append(coffee.x.copy());ftrace.append(coffee.fatigue.copy())
    coffee._finish_month=observe;r.run();x=np.asarray(trace);assert len(x)==months
    hits=[int(np.flatnonzero(x[:,v]>=20)[0]) if np.any(x[:,v]>=20) else None for v in range(n)]
    peak_month=int(np.argmax(x[:,0]));after=np.flatnonzero(x[peak_month:,0]<20)
    return dict(actual_config_hash=canonical_hash(cfg),isolated=isolated,topology=topology,competition=competition,religion=religion,signal=signal,max_x=float(x.max()),end_max_x=float(x[-1].max()),max_fatigue=float(np.max(ftrace)),arrivals20=hits,reached=sum(t is not None for t in hits),last_arrival=max((t for t in hits if t is not None),default=None),source_peak=float(x[:,0].max()),source_peak_month=peak_month,source_below20_after_peak=int(peak_month+after[0]) if len(after) else None,end_hot=int((x[-1]>=20).sum()),end_source=float(x[-1,0]),tea_end_hot=int((tea.x>=20).sum()))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',default='tmp/obsession_parameter_diagnostics_bound_20261111.json')
    parser.add_argument('--months',type=int,default=1200)
    parser.add_argument('--suite',choices=['grid','adversarial','isolation','signal2','intermediate','finalcheck'],default='grid')
    args=parser.parse_args()
    from .experiment import code_bundle
    base=json.loads((PARENT/'manifest.json').read_text(encoding='utf-8'))['actual_config']
    configs=[('baseline',.024,.2,.002)]
    if args.suite=='grid':
        for adjacency in (.0048,.008,.012):
            for threshold in (.04,.08,.12):
                for fatigue in (.0005,.001,.002):configs.append((f'p{adjacency}_T{threshold}_e{fatigue}',adjacency,threshold,fatigue))
    elif args.suite=='finalcheck':configs += [('preferred_p008_T010',.008,.10,.002),('final_p010_T010',.01,.10,.002)]
    elif args.suite=='intermediate':configs += [('mid12',.008,.12,.002),('mid10',.008,.10,.002)]
    else:configs += [('candidate08',.0048,.08,.002),('candidate12',.0048,.12,.002)]
    out=ROOT/args.out
    runtime=code_bundle();raw=Path(__file__).read_bytes()
    runtime['diagnostic']={'path':str(Path(__file__)),'sha256':hashlib.sha256(raw).hexdigest(),'source':raw.decode('utf-8')}
    sources=out.with_suffix('.sources.json');sources.write_text(json.dumps(runtime,ensure_ascii=False),encoding='utf-8')
    rows=[];start=time.perf_counter()
    for name,pv,T,eps in configs:
        c=deepcopy(base);c['params']['p']=pv;c['fixed'].update(local_excitable_T=T,local_excitable_eps=eps)
        if args.suite=='grid':
            cases=[micro(c,t,comp,args.months) for t in ('chain','hub','bottleneck') for comp in (False,True)]
        elif args.suite=='finalcheck':
            cases=[micro(c,t,comp,args.months,religion,signal,isolated) for t in ('chain','hub','bottleneck') for religion in ('sunni','catholic') for comp,signal,isolated in [(False,28,False),('incumbent',28,False),(False,2,True)]]
        elif args.suite in ('adversarial','intermediate'):
            cases=[micro(c,t,comp,args.months,religion,signal) for t in ('chain','hub','bottleneck') for religion in ('sunni','catholic') for comp,signal in [(False,28),('incumbent',28),(False,.001)]]
        else:
            cases=[micro(c,t,False,args.months,religion,2 if args.suite=='signal2' else 28,True) for t in ('chain','hub','bottleneck') for religion in ('sunni','catholic')]
        rows.append(dict(name=name,p=pv,T=T,eps=eps,config=c,cases=cases))
        print(name,[(v['reached'],v['last_arrival'],v['source_below20_after_peak'],v['end_hot']) for v in cases],flush=True)
        out.write_text(json.dumps(dict(format='obsession.parameter-diagnostics/2',base_config_hash=canonical_hash(base),runtime_hash=runtime['runtime_hash'],diagnostic_sha256=runtime['diagnostic']['sha256'],sources=str(sources),suite=args.suite,months=args.months,elapsed_seconds=time.perf_counter()-start,fixture_overrides={'initial_customs':{},'origin_start':[2500,2501],'isolated_params':{'internal_rate':0,'lambda_contact':0,'lambda_ownership':0}},rows=rows),indent=2),encoding='utf-8')
if __name__=='__main__':main()
