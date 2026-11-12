"""Single epsilon-only heat-duration full run; fit-only monthly observation, no target edits."""
from pathlib import Path
from copy import deepcopy
import argparse, base64, gzip, hashlib, json, sys, time
import numpy as np
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from .single_wave_fit import SingleWaveExperiment
from . import experiment as runtime
from .acceptance import RunMetrics
from .metrics import resolve_nodes
from .worlds import canonical_hash
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'tmp/obsession_adjacency_p00375_full_20261112'

def read(p): return json.loads(p.read_text(encoding="utf-8"))
def write(p,d): p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def scope_sample(values,population):
    hot=np.asarray(values)>=20;weights=np.asarray(population);attained=float(weights[hot].sum());total=float(weights.sum())
    return hot,attained,total,bool(total>0 and attained>=.5*total)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--months',type=int,default=6000);parser.add_argument('--current',action='store_true');parser.add_argument('--epsilon',type=float,default=.00175);parser.add_argument('--out',default='tmp/obsession_epsilon00175_full_20261112');args=parser.parse_args()
    if not args.current and args.epsilon != .00175:raise ValueError('Only registered epsilon .00175 is allowed')
    out=ROOT/args.out
    if (out/'run_started.json').exists(): raise RuntimeError('Never overwrite a prior run')
    out.mkdir(parents=True,exist_ok=True)
    if args.current:
        metadata=read(ROOT/'docs/design/obsession/experiments/current_working_baseline.json')
        source_run=ROOT/metadata['run'];parent_path=source_run/'run_started.json';parent=read(parent_path)
        cfg=read(ROOT/'docs/design/obsession/experiments/current_working_config.json');assert cfg==parent['config']
        exp=SingleWaveExperiment(out,graph_path=source_run/'inputs/graph/eu5_1337.json',base_snapshot_path=source_run/'inputs/R_base.json')
        bindings=source_run/'inputs/world_bindings'
        if bindings.exists():
            target=out/'inputs/world_bindings';target.mkdir(parents=True,exist_ok=True)
            for file in bindings.glob('*.json'):(target/file.name).write_bytes(file.read_bytes())
    else:
        parent_path=BASE/'run_started.json'
        if not parent_path.exists():raise ValueError('Historical comparison data retired; use --current --out <new directory>')
        parent=read(parent_path);exp=SingleWaveExperiment(out)
        cfg=deepcopy(parent['config']);cfg['fixed']['local_excitable_eps']=args.epsilon
        reverted=deepcopy(cfg);reverted['fixed']['local_excitable_eps']=.002;assert reverted==parent['config']
    exp.config=cfg;exp.frozen_hash=canonical_hash(dict(parent_manifest=hashlib.sha256(parent_path.read_bytes()).hexdigest(),config=cfg,runtime=exp.runtime_hash))
    timeline=exp.timeline('R',0,True);assert timeline.hash==parent['world_hash'];assert exp.graph_hash==parent['graph_hash']
    profile=read(ROOT/'tools/obsession_sim/measurement_targets_v1.json');assert all(r['split']=='fit' for r in profile['targets'])
    bundle=runtime.code_bundle();bundle['observer_source']={p.name:dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),source=p.read_text()) for p in (Path(__file__),ROOT/'tools/obsession_sim/measurement.py')}
    write(out/'source_bundle.json',bundle)
    manifest=dict(config=cfg,world_hash=timeline.hash,graph_hash=exp.graph_hash,runtime_hash=exp.runtime_hash,profile_sha256=hashlib.sha256((ROOT/'tools/obsession_sim/measurement_targets_v1.json').read_bytes()).hexdigest(),source_bundle_sha256=hashlib.sha256((out/'source_bundle.json').read_bytes()).hexdigest(),parent_manifest_sha256=hashlib.sha256(parent_path.read_bytes()).hexdigest(),seed=0,months=args.months,change={} if args.current else {'fixed.local_excitable_eps':[.002,args.epsilon]},reproduction=args.current,scope='fit-only; diagnostic candidates never enter formal scores')
    write(out/'run_started.json',manifest);captured=[];original=runtime.StructuralRun;begin=time.perf_counter();last=[begin]
    def construct(*a,**kw):
        kw['end_month']=args.months
        run=original(*a,**kw);captured.append(run);diagnostic=RunMetrics(exp.graph,profile['targets']);run.dose_diagnostic=diagnostic;diagnostic.kind='milestones_only'
        run.dose_inputs=[];run.dose_city={};run.gate_annual={}
        for good,sim in run.sims.items():
            masked=sorted(set().union(*(set(resolve_nodes(exp.graph,row)) for row in exp.targets if row['split']=='holdout' and row['good']==good)))
            run.gate_annual[good]=dict(nodes=sim.n,frames=[],x_frames=[],fatigue_frames=[],owner_frames=[],masked_nodes=masked,custom_nodes=sorted(sim.zones),custom_values={str(v):value for v,value in sim.zones.items()},x_step=100/65535)
        masked_coffee=set(run.gate_annual['coffee']['masked_nodes']);run.yemen_nodes=[v for v in range(exp.graph.n) if exp.graph.attrs['area'][v] in ('north_yemen_area','south_yemen_area') and v not in masked_coffee];run.yemen_months=[];run.yemen_hot_counts=[];run.yemen_hot_bits=[]
        run.region_monthly={}
        for target_id in ('coffee_4','tobacco_9'):
            target=next(row for row in exp.targets if row['id']==target_id);assert target['split']=='fit' and target['grade'] in ('A','B') and target.get('scored',True);nodes=resolve_nodes(exp.graph,target);assert not set(nodes)&set(run.gate_annual[target['good']]['masked_nodes'])
            weights=run.state.population[nodes].copy();run.region_monthly[target_id]=dict(good=target['good'],selector=target['where'],nodes=nodes,names=[exp.graph.names[v] for v in nodes],months=[],hot_counts=[],shares=[],attained_population=[],total_population=[],met_half=[],hot_bits=[],population_versions=[dict(from_month=0,values=weights.tolist())],_last_population=weights,bitorder='little',threshold=20,phase='same effective month-end values and current population as formal observer')
        run.dose_relay={str(v):dict(nodes=sorted({v}|set(exp.graph.incoming[v])),source_start=None,months=[],x=[],fatigue=[]) for v in (7348,2708,381)}
        for row in profile['targets']:
            if 'names' in row:
                v=resolve_nodes(exp.graph,row)[0];neighbors=list(exp.graph.incoming[v]);run.dose_city[row['id']]=dict(node=v,good=row['good'],neighbors=neighbors,first_positive=None,first20=None,max_simultaneous_hot=0,first_all_hot=None,all_hot_months=0)
        for label,v in [('tea_abakasnk',5787),('tea_sarai',5243)]:
            run.dose_city[label]=dict(node=v,good='tea',neighbors=list(exp.graph.incoming[v]),first_positive=None,first20=None,max_simultaneous_hot=0,first_all_hot=None,all_hot_months=0)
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
            if month%12==0 or month==args.months-1:
                for good,payload in r.gate_annual.items():
                    sim=r.sims[good];masked=np.asarray(payload['masked_nodes'],dtype=int);x=values[good];q=np.rint(np.clip(x,0,100)*65535/100).astype('<u2');q[masked]=0;fat=np.rint(np.clip(sim.fatigue,0,1)*255).astype(np.uint8);fat[masked]=0;owners=np.asarray(r.state.owner,dtype='<i4').copy();owners[masked]=-1;stages=list(sim.stage_string())
                    for v in set(masked.tolist())|set(np.flatnonzero(r.state.owner<0).tolist()):stages[int(v)]='a'
                    payload['frames'].append(dict(month=month,stages=''.join(stages)));payload['x_frames'].append(dict(month=month,values_b64=base64.b64encode(q.tobytes()).decode()));payload['fatigue_frames'].append(dict(month=month,values_b64=base64.b64encode(fat.tobytes()).decode()));payload['owner_frames'].append(dict(month=month,values_b64=base64.b64encode(owners.tobytes()).decode()))
            hot=np.asarray(values['coffee'])[r.yemen_nodes]>=20;r.yemen_months.append(month);r.yemen_hot_counts.append(int(hot.sum()));r.yemen_hot_bits.append(base64.b64encode(np.packbits(hot,bitorder='little').tobytes()).decode())
            for target_id,region in r.region_monthly.items():
                weights=r.state.population[region['nodes']];hot,attained,total,met=scope_sample(values[region['good']][region['nodes']],weights)
                if not np.array_equal(weights,region['_last_population']):region['population_versions'].append(dict(from_month=month,values=weights.tolist()));region['_last_population']=weights.copy()
                region['months'].append(month);region['hot_counts'].append(int(hot.sum()));region['shares'].append(attained/total if total>0 else None);region['attained_population'].append(attained);region['total_population'].append(total);region['met_half'].append(met);region['hot_bits'].append(base64.b64encode(np.packbits(hot,bitorder='little').tobytes()).decode())
                if met:assert target_id in r.metrics.arrivals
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
                last[0]=time.perf_counter();data=dict(month=month,year=1337+month/12,elapsed_seconds=last[0]-begin,fit_AB_arrivals=sum(row['grade'] in ('A','B') and row['split']=='fit' and row.get('scored',True) and row['id'] in r.metrics.arrivals for row in r.metrics.targets),fit_AB_denominator=24,diagnostic_arrivals=len(diagnostic.arrivals),diagnostic_denominator=24,city_first20={k:v['first20'] for k,v in run.dose_city.items()},city_first20_year={k:1337+v['first20']/12 if v['first20'] is not None else None for k,v in run.dose_city.items()});write(out/'progress.json',data);print(json.dumps(data),flush=True)
        run.metrics.observe=observer
        return run
    runtime.StructuralRun=construct
    try: result=exp.one('R','S',0,params=cfg['params'],omit_wc=True,fit_only=True,frames=0)
    finally:runtime.StructuralRun=original
    assert len(captured)==1
    run=captured[0];write(out/'result.json',result);write(out/'diagnostic.json',dict(arrivals=run.dose_diagnostic.arrivals,measurements=run.dose_diagnostic.measurements,cities=run.dose_city,violations=run.dose_diagnostic.violations));write(out/'inputs.json',run.dose_inputs);write(out/'relay_monthly.json',run.dose_relay)
    for good,payload in run.gate_annual.items():
        payload['origin']=dict(node=run.sims[good].origin_node,month=run.sims[good].origin_month) if run.sims[good].origin_node is not None else None
        (out/('annual_'+good+'.json.gz')).write_bytes(gzip.compress(json.dumps(payload,separators=(',',':')).encode(),mtime=0))
    write(out/'yemen_monthly.json',dict(nodes=run.yemen_nodes,names=[exp.graph.names[v] for v in run.yemen_nodes],months=run.yemen_months,hot_counts=run.yemen_hot_counts,packed_hot_base64=run.yemen_hot_bits,bitorder='little',threshold=20,phase='effective month-end x',observer_only=True))
    write(out/'region_monthly.json',{key:{k:v for k,v in value.items() if not k.startswith('_')} for key,value in run.region_monthly.items()})
    write(out/'completed.json',dict(elapsed_seconds=time.perf_counter()-begin,months=args.months,manifest=manifest,service_complete=all(frontier==served for sim in run.sims.values() for _,frontier,served in sim.calendar_service_audit)))
    print('complete',time.perf_counter()-begin,flush=True)
if __name__=='__main__': main()
