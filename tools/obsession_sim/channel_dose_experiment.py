"""Single registered dose candidate; fit-only monthly observation, no target edits."""
from pathlib import Path
from copy import deepcopy
import argparse, hashlib, json, sys, time
import numpy as np
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from .single_wave_fit import SingleWaveExperiment
from . import experiment as runtime
from .acceptance import RunMetrics
from .metrics import resolve_nodes
from .worlds import canonical_hash
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'tmp/obsession_calendar_slow_p004_T006_20261111'

def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--months',type=int,default=6000);parser.add_argument('--out',default='tmp/obsession_channel_dose14_v2_20261112');args=parser.parse_args()
    out=ROOT/args.out
    if (out/'run_started.json').exists(): raise RuntimeError('Never overwrite a prior run')
    out.mkdir(parents=True,exist_ok=True)
    parent=read(BASE/'manifest.json');exp=SingleWaveExperiment(out)
    cfg=deepcopy(parent['actual_config']);cfg['fixed']['contact_amount']=14.
    reverted=deepcopy(cfg);reverted['fixed']['contact_amount']=28.;assert reverted==parent['actual_config']
    exp.config=cfg;exp.frozen_hash=canonical_hash(dict(parent_manifest=hashlib.sha256((BASE/'manifest.json').read_bytes()).hexdigest(),config=cfg,runtime=exp.runtime_hash))
    timeline=exp.timeline('R',0,True);assert timeline.hash==parent['world_hash'];assert exp.graph_hash==parent['graph_hash']
    profile=read(ROOT/'tools/obsession_sim/measurement_targets_v1.json');assert all(r['split']=='fit' for r in profile['targets'])
    bundle=runtime.code_bundle();bundle['observer_source']={p.name:dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),source=p.read_text()) for p in (Path(__file__),ROOT/'tools/obsession_sim/measurement.py')}
    write(out/'source_bundle.json',bundle)
    manifest=dict(config=cfg,world_hash=timeline.hash,graph_hash=exp.graph_hash,runtime_hash=exp.runtime_hash,profile_sha256=hashlib.sha256((ROOT/'tools/obsession_sim/measurement_targets_v1.json').read_bytes()).hexdigest(),source_bundle_sha256=hashlib.sha256((out/'source_bundle.json').read_bytes()).hexdigest(),parent_manifest_sha256=hashlib.sha256((BASE/'manifest.json').read_bytes()).hexdigest(),seed=0,months=args.months,change={'fixed.contact_amount':[28,14]},scope='fit-only; diagnostic candidates never enter formal scores')
    write(out/'run_started.json',manifest);captured=[];original=runtime.StructuralRun;begin=time.perf_counter();last=[begin]
    def construct(*a,**kw):
        kw['end_month']=args.months
        run=original(*a,**kw);captured.append(run);diagnostic=RunMetrics(exp.graph,profile['targets']);run.dose_diagnostic=diagnostic;diagnostic.kind='milestones_only'
        run.dose_inputs=[];run.dose_city={}
        run.dose_relay={str(v):dict(nodes=sorted({v}|set(exp.graph.incoming[v])),source_start=None,months=[],x=[],fatigue=[]) for v in (7348,2708,381)}
        for row in profile['targets']:
            if 'names' in row:
                v=resolve_nodes(exp.graph,row)[0];neighbors=list(exp.graph.incoming[v]);run.dose_city[row['id']]=dict(node=v,good=row['good'],neighbors=neighbors,first_positive=None,first20=None,max_simultaneous_hot=0,first_all_hot=None,all_hot_months=0)
        for good,sim in run.sims.items():
            inject=sim.inject
            def input_observe(v,amount,kind,source=None,sim=sim,good=good,inject=inject):
                old=float(sim.x[v]);answer=inject(v,amount,kind,source)
                run.dose_inputs.append(dict(month=int(sim.t),good=good,node=int(v),kind=kind,requested=float(amount),accepted=bool(answer),old_x=old,new_x=float(sim.x[v]),actual_delta=float(sim.x[v])-old,source=source))
                return answer
            sim.inject=input_observe
        observe=run.metrics.observe
        def observer(month,r,diagnostics):
            observe(month,r,diagnostics);diagnostic.observe(month,r,diagnostics)
            values=diagnostics[3]
            coffee=r.sims['coffee']
            for center,relay in r.dose_relay.items():
                v=int(center)
                if relay['source_start'] is None and coffee.sources.get(v,0)>0:relay['source_start']=month
                relay['months'].append(month);relay['x'].append([float(coffee.x[u]) for u in relay['nodes']]);relay['fatigue'].append([float(coffee.fatigue[u]) for u in relay['nodes']])
            for city in run.dose_city.values():
                x=values[city['good']];v=city['node']
                if city['first_positive'] is None and x[v]>0:city['first_positive']=month
                if city['first20'] is None and x[v]>=20:city['first20']=month
                count=int(np.count_nonzero(x[city['neighbors']]>=20));city['max_simultaneous_hot']=max(city['max_simultaneous_hot'],count)
                if city['neighbors'] and count==len(city['neighbors']):
                    city['all_hot_months']+=1
                    if city['first_all_hot'] is None:city['first_all_hot']=month
            if time.perf_counter()-last[0]>=60:
                last[0]=time.perf_counter();data=dict(month=month,year=1337+month/12,elapsed_seconds=last[0]-begin,fit_arrivals=len(r.metrics.arrivals),diagnostic_arrivals=len(diagnostic.arrivals),city_first20={k:v['first20'] for k,v in run.dose_city.items()});write(out/'progress.json',data);print(json.dumps(data),flush=True)
        run.metrics.observe=observer
        return run
    runtime.StructuralRun=construct
    try: result=exp.one('R','S',0,params=cfg['params'],omit_wc=True,fit_only=True,frames=0)
    finally:runtime.StructuralRun=original
    assert len(captured)==1
    run=captured[0];write(out/'result.json',result);write(out/'diagnostic.json',dict(arrivals=run.dose_diagnostic.arrivals,measurements=run.dose_diagnostic.measurements,cities=run.dose_city,violations=run.dose_diagnostic.violations));write(out/'inputs.json',run.dose_inputs);write(out/'relay_monthly.json',run.dose_relay)
    write(out/'completed.json',dict(elapsed_seconds=time.perf_counter()-begin,months=args.months,manifest=manifest,service_complete=all(frontier==served for sim in run.sims.values() for _,frontier,served in sim.calendar_service_audit)))
    print('complete',time.perf_counter()-begin,flush=True)
if __name__=='__main__': main()
