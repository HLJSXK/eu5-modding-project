"""Finite production-calendar screens for optional single-variable fatigue updates."""
from copy import deepcopy
from pathlib import Path
import hashlib,json,sys,time
import numpy as np
if hasattr(sys.stdout,"reconfigure"):sys.stdout.reconfigure(encoding="utf-8",errors="replace")
from .graph import from_adjacency
from .structural import StructuralRun
from .worlds import Timeline
ROOT=Path(__file__).resolve().parents[2]

def case(config,rule,kind='pulse',religion='sunni',topology='chain',competition=False):
    n=1 if kind in ('weak1200','late_fresh') else 13
    edges=[(i,i+1) for i in range(n-1)] if topology=='chain' else [(0,i) for i in range(1,n)]
    if topology=='bottleneck':edges=[(i,j) for start in (0,6) for i in range(start,start+6) for j in range(i+1,start+6)]+[(5,6),(11,12)]
    adj=[tuple(j if i==v else i for i,j in edges if v in (i,j)) for v in range(n)];names=[f'n{i}' for i in range(n)]
    g=from_adjacency(adj,names=names,owner=[0]*n,group_names=['A'],attrs=dict(region=['test']*n,area=['south_yemen_area']*n,continent=['asia']*n,subcontinent=['test']*n,raw_material=['coffee' if i==0 and kind=='source240' else None for i in range(n)]))
    if competition=='wine':g.attrs['region']=[config['wine_background']['regions'][0]]*n;g.attrs['continent']=['europe']*n
    snap=dict(format='obsession.world-snapshot/2',metadata=dict(date='1337.1.1',playthrough_id='fatigue-screen'),countries={'A':dict(capital='n0',tag='A',religion=religion)},markets={'m':dict(center='n0',merchants={'A':1.})},roads=[],locations={name:dict(owner='A',market='m',population=1.,culture='test',religion=religion,raw_material=g.attrs['raw_material'][i]) for i,name in enumerate(names)})
    cfg=deepcopy(config);cfg['fixed']['fatigue_rule']=rule;cfg['initial_customs']={};cfg['fixed']['origin_start']=[1337,1337.001] if kind=='source240' else [2500,2501]
    cfg['params'].update(lambda_contact=0.,lambda_ownership=0.)
    if kind!='neighbor_market':cfg['params']['internal_rate']=0.
    months=1800 if n==1 else 3000;second=1200 if n==1 else 2400
    spec=json.loads((ROOT/'tools/obsession_sim/acceptance_spec.json').read_text());run=StructuralRun(g,Timeline(g,[snap],kind='R',faith_groups={'sunni':'muslim','catholic':'christian'}),cfg,spec,end_month=months,mechanics_only=True);sim=run.sims['coffee'];sim.open_wave();inputs=[];trace=[];fat=[]
    if kind not in ('source240','weak1200','late_fresh'):sim.inject(0,28,'event',{'fixture':'first pulse'})
    prepare=run.prepare_good
    def prepare_observe(s,opening=False):
        prepare(s,opening=opening)
        if s.good!='coffee' or opening:return
        if kind=='weak1200' and s.t<1200:s.inject(0,max(0.,5-float(s.x[0])),'event',{'fixture':'maintained subthreshold x5'})
        if s.t==second:
            old=float(s.x[0]);oldf=float(s.fatigue[0]);s.inject(0,28,'event',{'fixture':'late same pulse'});inputs.append(dict(month=s.t,old_x=old,old_f=oldf,instant_x=float(s.x[0])))
        if kind=='neighbor_market' and second<=s.t<second+240:s.sources={1:2.}
    run.prepare_good=prepare_observe;finish=sim._finish_month
    def observed(*args):
        finish(*args);trace.append(sim.x.copy());fat.append(sim.fatigue.copy())
    sim._finish_month=observed;run.run();x=np.asarray(trace);f=np.asarray(fat);assert len(x)==months
    first_window=x[:min(1200,second)];second_window=x[second:];firsthot=np.any(first_window>=20,axis=0);secondhot=np.any(second_window>=20,axis=0)
    arrivals=lambda a:[int(np.flatnonzero(a[:,v]>=20)[0]) if np.any(a[:,v]>=20) else None for v in range(n)]
    return dict(first_center_hot_months=int(np.count_nonzero(x[:second,0]>=20)),first_center_f_peak=float(f[:second,0].max()),first_center_last_hot_month=int(np.flatnonzero(x[:second,0]>=20)[-1]) if np.any(x[:second,0]>=20) else None,first_total_reached_before_second=int(np.any(x[:second]>=20,axis=0).sum()),first_arrivals_before_second=arrivals(x[:second]),hot_before_second=int((x[second-1]>=20).sum()),competition=competition,rule=rule,kind=kind,religion=religion,topology=topology,first_reached=int(firsthot.sum()),first_arrivals20=arrivals(first_window),first_end_hot=int((x[1199]>=20).sum()),first_center_peak=float(first_window[:,0].max()),f_before_second=float(f[second-1,0]),x_before_second=float(x[second-1,0]),second_injection=inputs[0],second_monthend_center=float(x[second,0]),second_reached=int(secondhot.sum()),second_arrivals20=arrivals(second_window),second_hot_center_months=int((second_window[:,0]>=20).sum()),second_peak=float(second_window.max()),final_hot=int((x[-1]>=20).sum()),final_f=float(f[-1,0]),fatigue_non_decreasing=bool(np.all(np.diff(f,axis=0)>=-1e-14)),states_per_location='existing x and fatigue only',config=cfg)

def main():
    baseline=json.loads((ROOT/'tmp/obsession_owned_gate_full_20261112/run_started.json').read_text())['config'];out=ROOT/'docs/design/obsession/experiments/fatigue_retention';out.mkdir(exist_ok=True);results=[];begin=time.perf_counter()
    for rule in ('recovering','retain','accumulate'):
        cases=[('pulse',faith,topology) for faith in ('sunni','catholic') for topology in ('chain','hub')]+[('source240','sunni','chain'),('neighbor_market','sunni','chain'),('weak1200','catholic','chain'),('late_fresh','catholic','chain')]
        for kind,faith,topology in cases:
            row=case(baseline,rule,kind,faith,topology);results.append(row);print(rule,kind,faith,topology,'first',row['first_reached'],'second',row['second_reached'],'2ndmonthend',round(row['second_monthend_center'],3),'f',round(row['f_before_second'],3),flush=True)
            (out/'screen.json').write_text(json.dumps(dict(format='obsession.fatigue-screen/1',source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),local_reaction_sha256=hashlib.sha256((ROOT/'tools/obsession_sim/local_excitable.py').read_bytes()).hexdigest(),elapsed_seconds=time.perf_counter()-begin,scope='Controlled production calendar micro runs; not a global counterfactual; 41 city trace lacks B/environment so no fabricated actual-city replay.',results=results),indent=2)+'\n')
if __name__=='__main__':main()
