"""J-only current-world candidate; production scheduling, fit scoring, compact probes.

This is a new experiment, never an archived-run reproduction. No selection or
published-pointer writes. Register only the candidate J supplied by the reviewer.
"""
from pathlib import Path
from copy import deepcopy
import argparse
import gzip
import hashlib
import json
import math
import shutil
import sys
import time

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import numpy as np
from . import experiment as runtime
from .acceptance import RunMetrics
from .single_wave_fit import SingleWaveExperiment
from .registered_world import bind
from .worlds import canonical_hash

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT/'tmp/obsession_merchant_world_full_20261116'
EXPECTED = dict(runtime_hash='7b1488d1fd883286f77bfc00d34567cb77c349892948b894e76c0d7464060b31',
                world_hash='8b103b68bfbe2d0bade4dee0951267ef168a93ce2d3f419afe8ecd7b09518e2e',
                graph_hash='885eb0440604f979939f2185f356b8d0bc79e51f3585f4d2769c335e63ee8ec3')
CENTERS = ('lisbon','madrid','london','venice','bruges','temasek','isfahan')
NEGATIVES = ('coffee_europe_before_1500','coffee_east_asia_before_1650',
             'tea_stage3_anatolia_region','tea_stage3_france_region','tea_stage3_italy_region',
             'european_tea_without_contact','tobacco_outside_america_before_possession','muslim_wine_and_coffee')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, data):
    def scalar(value):
        if isinstance(value,np.generic): return value.item()
        if isinstance(value,np.ndarray): return value.tolist()
        raise TypeError(type(value).__name__)
    Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False,default=scalar)+'\n',encoding='utf-8')


def parent_identity(parent=PARENT):
    if sha(parent/'run_started.json')!='279fdf4bd400082b56e9be08f63f72702515c1207e9409e72668593b5bf404fe':
        raise ValueError('Original parent manifest changed')
    manifest=read(parent/'run_started.json')
    for key,value in EXPECTED.items():
        if manifest[key]!=value: raise ValueError('Wrong retained parent '+key)
    if sha(parent/'result.json')!='ddf9087d55139e095d3d04ff51847109de6dae171326804d5cd42487780fbf54':
        raise ValueError('Parent result changed')
    if sha(parent/'source_bundle.json')!=manifest['source_bundle_sha256']:
        raise ValueError('Parent source changed')
    saved=read(parent/'inputs/registered_world/manifest.json')
    if saved!=manifest['saved_world_inputs'] or len(saved)!=8:
        raise ValueError('Saved manifest differs from original eight-input binding')
    for name,digest in saved.items():
        if sha(parent/'inputs/registered_world'/name)!=digest: raise ValueError('Saved input changed: '+name)
    if sha(parent/'inputs/graph/eu5_1337.json')!=manifest['graph_hash']: raise ValueError('Parent graph changed')
    if runtime.code_hash()!=manifest['runtime_hash']: raise ValueError('Physical runtime changed')
    return dict(parent_run=str(parent),parent_manifest_sha256=sha(parent/'run_started.json'),
                parent_result_sha256=sha(parent/'result.json'),parent_source_sha256=sha(parent/'source_bundle.json'),
                base_snapshot_sha256=sha(parent/'inputs/R_base.json'),saved_world_inputs=saved,**EXPECTED)


def assert_j_only(config, parent_config):
    restored=deepcopy(config)
    j=restored['fixed']['any_hot_J']
    if isinstance(j,bool) or not isinstance(j,(int,float)) or not math.isfinite(j) or not 0<j<=.18:
        raise ValueError('J must be finite and in (0,.18]')
    restored['fixed']['any_hot_J']=.18
    if parent_config['fixed']['any_hot_J']!=.18 or restored!=parent_config:
        raise ValueError('Only fixed.any_hot_J may differ from retained parent')
    return float(j)


def register(j, directory):
    identity=parent_identity(); parent=read(PARENT/'run_started.json');cfg=deepcopy(parent['config'])
    cfg['fixed']['any_hot_J']=j;assert_j_only(cfg,parent['config'])
    directory=Path(directory)
    if directory.exists() and any(directory.iterdir()): raise ValueError('Registration directory must be fresh')
    directory.mkdir(parents=True,exist_ok=True);write(directory/'candidate_config.json',cfg)
    protocol=dict(version='adjacency-J-only-current-world/1',reproduction=False,selection='J supplied by reviewer after local boundary search; no score-based adoption',
                  execution=dict(world='R',mode='S',seed=0,months=6000,omit_wc=True,fit_only=True),
                  config_file=str((directory/'candidate_config.json').resolve()),config_sha256=sha(directory/'candidate_config.json'),
                  change={'fixed.any_hot_J':[.18,j]},centers=list(CENTERS),hops=2,
                  runner_sha256=sha(__file__),**identity)
    write(directory/'protocol.json',protocol)
    return protocol


def validate_protocol(path):
    p=read(path)
    if p['version']!='adjacency-J-only-current-world/1' or p['reproduction'] is not False: raise ValueError('Wrong candidate protocol')
    for key,value in parent_identity().items():
        if p.get(key)!=value: raise ValueError('Protocol parent binding differs: '+key)
    if p['runner_sha256']!=sha(__file__): raise ValueError('Registered runner changed')
    if p['execution']!=dict(world='R',mode='S',seed=0,months=6000,omit_wc=True,fit_only=True): raise ValueError('Execution changed')
    if p['centers']!=list(CENTERS) or p['hops']!=2: raise ValueError('Preregistered probes changed')
    cfg=read(p['config_file'])
    if sha(p['config_file'])!=p['config_sha256']: raise ValueError('Candidate bytes changed')
    j=assert_j_only(cfg,read(PARENT/'run_started.json')['config'])
    if p['change']!={'fixed.any_hot_J':[.18,j]}: raise ValueError('Change declaration differs')
    return p,cfg


def prepare(out, cfg):
    out=Path(out)
    if out.exists() and any(out.iterdir()): raise ValueError('Output directory must be fresh')
    identity=parent_identity();out.mkdir(parents=True,exist_ok=True)
    graph=out/'inputs/graph/eu5_1337.json';graph.parent.mkdir(parents=True)
    shutil.copyfile(PARENT/'inputs/graph/eu5_1337.json',graph)
    exp=SingleWaveExperiment(out,graph_path=graph,base_snapshot_path=PARENT/'inputs/R_base.json')
    # Preserve the parent's own base bytes, not atomic_json reformatting.
    shutil.copyfile(PARENT/'inputs/R_base.json',out/'inputs/R_base.json')
    saved=bind(exp,out,PARENT,None)
    if saved!=identity['saved_world_inputs']: raise ValueError('Loaded input binding differs')
    assert_j_only(cfg,read(PARENT/'run_started.json')['config'])
    exp.config=deepcopy(cfg)
    exp.frozen_hash=canonical_hash(dict(parent=identity,config=cfg,runner=sha(__file__)))
    timeline=exp.timeline('R',0,True)
    for key,value in dict(runtime_hash=exp.runtime_hash,graph_hash=exp.graph_hash,world_hash=timeline.hash).items():
        if value!=EXPECTED[key]: raise ValueError('Loaded '+key+' differs')
    return exp,identity


class Probe:
    """Observers wrap one original call, recording offers rather than causal claims."""
    def __init__(self,run,graph,months,centers=CENTERS):
        self.run=run;self.months=months;self.groups={}
        for name in centers:
            v=graph.names.index(name);h1=set(graph.incoming[v])|set(graph.outgoing[v]);h2={u for n in h1 for u in (*graph.incoming[n],*graph.outgoing[n])}-{v}-h1
            self.groups[name]=dict(center=v,hop1=sorted(h1),hop2=sorted(h2))
        self.nodes=np.array(sorted({v for row in self.groups.values() for v in [row['center'],*row['hop1'],*row['hop2']]}),dtype=int)
        self.index={int(v):j for j,v in enumerate(self.nodes)};self.arrays={};self.first20={g:{} for g in run.sims}
        self.inputs=[];self.inject_events=[];self.global_monthly=[];self.market_arrays={g:{field:np.zeros((months,len(sim.market_marker)),dtype=bool if field=='marker' else float) for field in ('N','x','f','D','actual_D','I','delta_x','marker')} for g,sim in run.sims.items()}
        for good,sim in run.sims.items():self._attach(good,sim)

    def _attach(self,good,sim):
        shape=(self.months,len(self.nodes))
        ints=('served','sender_eligible','owner','market','adj_witness')
        floats=('pre_reaction_x','post_reaction_x','pre_reaction_f','post_reaction_f','pre_x','pre_f','end_x','end_f','adj_received_offer','market_offer','market_receiving_offer','source_offer','source_receiving_offer','service_net_delta','accepted_external_delta','market_N','market_x','market_f','market_I')
        a={key:np.zeros(shape,dtype=np.int32 if key in ints else np.float64) for key in ints+floats};a['adj_witness'][:]=-1;self.arrays[good]=a
        reaction=sim.local_reaction
        def observed_reaction():
            t=sim.t;ids=self.nodes;a['pre_reaction_x'][t]=sim.x[ids];a['pre_reaction_f'][t]=sim.fatigue[ids];a['sender_eligible'][t]=sim.sender_snapshot[ids]
            result=reaction();a['post_reaction_x'][t]=sim.x[ids];a['post_reaction_f'][t]=sim.fatigue[ids];return result
        sim.local_reaction=observed_reaction
        terms=sim.local_terms
        def observed_terms(v,p,retention,old=None):
            result=terms(v,p,retention,old);j=self.index.get(v)
            if j is not None:
                t=sim.t;amount=float(result[2]);a['market_offer'][t,j]+=amount;a['market_receiving_offer'][t,j]+=min(0.,amount) if sim.full_fatigue_blocked(v) else amount
            return result
        sim.local_terms=observed_terms
        adjacency=sim.any_hot_adjacency_input
        def observed_adjacency(v,p):
            amount=adjacency(v,p);j=self.index.get(v)
            if j is not None:
                a['adj_received_offer'][sim.t,j]+=amount;witness=sim.adjacency_sample[2];a['adj_witness'][sim.t,j]=witness if witness is not None else -1
            return amount
        sim.any_hot_adjacency_input=observed_adjacency
        serve=sim._serve
        def observed_serve(t):
            v=sim.head;j=self.index.get(v);before=float(sim.x[v])
            if j is not None:
                a['served'][t,j]+=1;a['pre_x'][t,j]=before;a['pre_f'][t,j]=sim.fatigue[v];source=sim.sources.get(v,0.);a['source_offer'][t,j]+=source;a['source_receiving_offer'][t,j]+=min(0.,source) if sim.full_fatigue_blocked(v) else source
            result=serve(t)
            if j is not None:a['service_net_delta'][t,j]+=sim.x[v]-before
            return result
        sim._serve=observed_serve
        inject=sim.inject
        def observed_inject(v,amount,kind,source=None):
            before=float(sim.x[v]) if v>=0 else 0.;result=inject(v,amount,kind,source);j=self.index.get(v)
            after=float(sim.x[v]) if v>=0 else 0.
            self.inject_events.append(dict(good=good,month=int(sim.t),node=int(v),type=kind,requested_amount=float(amount),accepted=bool(result),old_x=before,new_x=after,actual_delta=after-before,source=deepcopy(source)))
            if result and j is not None:a['accepted_external_delta'][sim.t,j]+=after-before
            return result
        sim.inject=observed_inject

    def observe(self,month,diagnostics):
        values=diagnostics[3];state=self.run.state;ids=self.nodes
        self.inputs.extend(deepcopy(self.run.inputs_this_month))
        summary=dict(month=month,goods={})
        for good,sim in self.run.sims.items():
            for field,source in (('N',sim.market_hot_count),('x',sim.market_x),('f',sim.market_fatigue),('D',sim.market_drive),('actual_D',sim.market_actual_drive),('I',sim.market_strength),('delta_x',sim.market_delta),('marker',sim.market_marker)):
                self.market_arrays[good][field][month]=source
            a=self.arrays[good];x=values[good];a['end_x'][month]=x[ids];a['end_f'][month]=sim.fatigue[ids];a['owner'][month]=state.owner[ids];a['market'][month]=state.market[ids]
            for field,source in (('market_N',sim.market_hot_count),('market_x',sim.market_x),('market_f',sim.market_fatigue),('market_I',sim.market_strength)):
                a[field][month]=[source[m] if m>=0 else 0. for m in state.market[ids]]
            for v in ids:
                if x[v]>=20:self.first20[good].setdefault(str(v),month)
            summary['goods'][good]=dict(U=int(sim.U),queue_length=int(sim.length),hot=int(np.count_nonzero(x>=20)),hot_population=float(state.population[x>=20].sum()),total_population=float(state.population.sum()))
        self.global_monthly.append(summary)

    def save(self,out):
        for good,arrays in self.arrays.items():np.savez_compressed(out/(good+'_probe_monthly.npz'),**arrays)
        np.savez_compressed(out/'market_state_monthly.npz',**{g+'_'+k:a for g,rows in self.market_arrays.items() for k,a in rows.items()})
        metadata=dict(market_names=self.run.timeline.market_names,nodes=self.nodes.tolist(),names=[self.run.timeline.graph.names[v] for v in self.nodes],groups=self.groups,first20=self.first20,
                      centers_fixed_before_candidate_results=True,hops=2,all_three_goods=True,
                      baseline_roles={'coffee':{'lisbon':'ownership','madrid':'ownership','london':'contact; repeated remote confound','venice':'candidate receiver'},'tobacco':{'lisbon':'CAS reverse contact','bruges':'CAS reverse contact'},'tea':{'temasek':'CHI reverse contact','isfahan':'ownership'}},
                      semantics='sender_eligible is frozen month-start snapshot before prepare/reaction; adj_received_offer is actual helper return. The single witness is not a unique causal parent. Actual signed market receiving offer and accepted inject delta are distinct concurrent channels. Source offers occur during actual service. served=0 means no observed service; zero pre_x/pre_f are placeholders. First20 is effective month-end, not proof of adjacency necessity. Initial cold first ignition and later retained-fatigue rekindling are separate questions; J=.18 itself does not guarantee later rekindling. inputs.json.gz is the unmodified production mixed accepted-input/market-offer log. actual_inject_events.json.gz records each real inject call, including rejected attempts and exact clamped net delta; no standalone causal necessity claim. No origin population is removed.')
        write(out/'probe_metadata.json',metadata);write(out/'global_monthly.json',self.global_monthly)
        with gzip.open(out/'actual_inject_events.json.gz','wt',encoding='utf-8') as file:json.dump(self.inject_events,file,ensure_ascii=False,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist(),separators=(',',':'))
        with gzip.open(out/'inputs.json.gz','wt',encoding='utf-8') as file:json.dump(self.inputs,file,ensure_ascii=False,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist(),separators=(',',':'))


def run_candidate(exp,out,cfg,identity,months,protocol=None):
    parent=read(PARENT/'run_started.json');assert_j_only(cfg,parent['config'])
    profile=read(out/'inputs/registered_world/measurement_targets_v1.json')
    if not all(row['split']=='fit' for row in profile['targets']):raise ValueError('Diagnostic profile must be fit only')
    bundle=runtime.code_bundle();bundle['observer_source']={str(path.relative_to(ROOT)):dict(sha256=sha(path),source=path.read_text(encoding='utf-8')) for path in (Path(__file__),ROOT/'tools/obsession_sim/registered_world.py',ROOT/'tools/obsession_sim/single_wave_fit.py')}
    write(out/'source_bundle.json',bundle)
    manifest=dict(config=cfg,**identity,months=months,seed=0,mode='S',world='R',fit_only=True,reproduction=False,
                  change={'fixed.any_hot_J':[.18,cfg['fixed']['any_hot_J']]},integration_check=months!=6000,
                  protocol_sha256=sha(protocol) if protocol else None,source_bundle_sha256=sha(out/'source_bundle.json'),
                  scope='J-only new candidate; standard production scheduling and fit-only scoring; no automatic adoption or holdout scoring')
    write(out/'run_started.json',manifest);captured=[];original=runtime.StructuralRun;started=time.perf_counter();last=[started]
    def construct(*args,**kwargs):
        # Fail before construction if any production configuration/policy drifted.
        assert_j_only(args[2],parent['config'])
        if args[2]!=cfg or kwargs.get('events')!='none' or kwargs.get('seed')!=0 or kwargs.get('disabled_events') or kwargs.get('mechanics_only'):
            raise ValueError('Constructed production policy differs from registered candidate')
        kwargs['end_month']=months;run=original(*args,**kwargs);captured.append(run)
        probe=Probe(run,exp.graph,months);run.boundary_probe=probe
        diag=RunMetrics(exp.graph,profile['targets']);diag.kind='milestones_only';run.boundary_diagnostic=diag
        observe=run.metrics.observe
        def observed(month,r,diagnostics):
            observe(month,r,diagnostics);diag.observe(month,r,diagnostics);probe.observe(month,diagnostics)
            if time.perf_counter()-last[0]>=45:
                last[0]=time.perf_counter();progress=dict(month=month,year=1337+month/12,elapsed_seconds=last[0]-started,fit_arrivals=len(r.metrics.arrivals));write(out/'progress.json',progress);print(json.dumps(progress),flush=True)
        run.metrics.observe=observed;return run
    runtime.StructuralRun=construct
    try:result=exp.one('R','S',0,params=cfg['params'],omit_wc=True,fit_only=True,frames=0)
    finally:runtime.StructuralRun=original
    if len(captured)!=1:raise ValueError('Expected exactly one new production run')
    run=captured[0];write(out/'result.json',result)
    write(out/'diagnostic.json',dict(arrivals=run.boundary_diagnostic.arrivals,measurements=run.boundary_diagnostic.measurements,violations=run.boundary_diagnostic.violations))
    run.boundary_probe.save(out)
    with gzip.open(out/'contact_signal_diagnostics.json.gz','wt',encoding='utf-8') as file:json.dump(run.contact_signal_diagnostics,file,ensure_ascii=False,separators=(',',':'))
    write(out/'ledger.json',run.ledger)
    write(out/'final_state_hashes.json',{g:dict(x=hashlib.sha256(s.x.tobytes()).hexdigest(),fatigue=hashlib.sha256(s.fatigue.tobytes()).hexdigest(),marker=hashlib.sha256(s.market_marker.tobytes()).hexdigest(),market_x=hashlib.sha256(s.market_x.tobytes()).hexdigest(),market_f=hashlib.sha256(s.market_fatigue.tobytes()).hexdigest(),U=int(s.U),FIFO=canonical_hash(dict(q=list(s.q),head=s.head,tail=s.tail,length=s.length)),RNG=canonical_hash(dict(contact=s.contact_rng.getstate(),ownership=s.ownership_rng.getstate(),origin=s.origin_rng.getstate()))) for g,s in run.sims.items()})
    rows={row['id']:row for row in result['milestones']}
    inventory=[dict(target=row,result=rows.get(row['id']),status='reported_fit' if row['id'] in rows else 'not_scored; holdout/input/reference definition preserved') for row in exp.targets]
    violations=dict(result['violations'])
    write(out/'benchmark_inventory.json',dict(targets=inventory,fit_AB_denominator=24,formal_result_rows=len(rows),negative_constraints=[dict(id=k,violation=violations.get(k),status='violation' if k in violations else 'not_observed') for k in NEGATIVES],K=result['K'],limitations='K1/K7 retain historical heat definition, not marker acceptance; K3 disabled/unimplemented; K4/K5 opening-custom/offer-vs-accepted limitations retained; untriggered is not passed; Muslim wine/coffee structurally untestable at wine<=30. Only one R/S/seed0 run.'))
    write(out/'completed.json',dict(completed=True,months=months,elapsed_seconds=time.perf_counter()-started,result_sha256=sha(out/'result.json'),service_complete=all(s.t==months for s in run.sims.values()),artifacts={p.name:sha(p) for p in out.iterdir() if p.is_file() and p.name!='completed.json'},output_bytes=sum(p.stat().st_size for p in out.rglob('*') if p.is_file())))
    return run,result


def main():
    raise RuntimeError('Historical experiment entry retired by latest-only cleanup. Use epsilon_experiment --current or --reproduce-run tmp/j1517_play_20261116 with fresh output; see handoff91. Original executed source remains in immutable latest source/code archive where applicable.')

    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--register-j',type=float);parser.add_argument('--protocol',type=Path);parser.add_argument('--integration-check',action='store_true');parser.add_argument('--out',required=True,type=Path);args=parser.parse_args()
    out=args.out.resolve()
    if args.register_j is not None:
        if args.protocol or args.integration_check:raise ValueError('Registration does not execute a run')
        register(args.register_j,out);print(out/'protocol.json');return
    if not args.protocol:raise ValueError('Explicit registered protocol required')
    p,cfg=validate_protocol(args.protocol);exp,identity=prepare(out,cfg)
    run_candidate(exp,out,cfg,identity,2 if args.integration_check else 6000,args.protocol)


if __name__=='__main__':main()
