"""Independent Yemen land-front diagnostic; native scheduling and channel ablations.

Egypt is user-authorized calibration in this study; original splits never change.
A=production, B=no contact/ownership, C=additionally no market receiving input.
Native adjacency includes real straits; provenance denotes possible exposure only.
"""
from pathlib import Path
from copy import deepcopy
import argparse
import gzip
import hashlib
import json
import math
import sys
import time

if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')

import numpy as np
from . import experiment as runtime
from .adjacency_boundary_world import ROOT,PARENT,parent_identity,prepare,read,sha,write
from .metrics import resolve_nodes
from .measurement import snapshot_met
from .worlds import canonical_hash

ARMS={'A':[],'B':['contact','ownership'],'C':['contact','ownership','market']}
TARGET_IDS=('coffee_1','coffee_2','coffee_3','coffee_5')
ROLES={'coffee_1':'calibration','coffee_2':'calibration','coffee_3':'route_diagnostic','coffee_5':'calibration'}
SOURCE,REMOTE,MARKET,STRAIT=1,2,4,8


def register(directory):
    identity=parent_identity();directory=Path(directory)
    if directory.exists() and any(directory.iterdir()):raise ValueError('Fresh registration required')
    directory.mkdir(parents=True,exist_ok=True)
    cfg=deepcopy(read(PARENT/'run_started.json')['config'])
    if cfg['fixed']['any_hot_J']!=.18 or cfg['disabled_rules']:raise ValueError('Requires unchanged current J=.18 configuration')
    write(directory/'config.json',cfg)
    original=read(PARENT/'inputs/registered_world/regional_targets.json')['targets']
    selected=[deepcopy(r) for r in original if r['id'] in TARGET_IDS]
    if len(selected)!=4:raise ValueError('Missing original target')
    profile=dict(version='yemen-land-calibration-profile/1',targets=selected,roles=ROLES,
                 authorization='User explicitly selected Hedjaz1505/Egypt1520/Persia1575 for calibration; Levant1535 is intermediate diagnostic. Egypt was holdout in original study and is calibration here only. Original split fields/files/results remain unchanged; this is not held-out confirmation.',
                 source_anchor='Actual continuous Yemen source activation and source first20, not a region milestone or merchant landing',
                 measurement='Original snapshot_met: simultaneous current-population fraction>=.5 with effective x>=20; never cumulative ever-hot')
    write(directory/'calibration_profile.json',profile)
    protocol=dict(version='yemen-land-front-diagnostic/1',config_file=str((directory/'config.json').resolve()),config_sha256=sha(directory/'config.json'),
                  profile_file=str((directory/'calibration_profile.json').resolve()),profile_sha256=sha(directory/'calibration_profile.json'),
                  J=.18,months=3600,arms=deepcopy(ARMS),world='R',mode='S',seed=0,omit_wc=True,fit_only=True,
                  expected_source=dict(node=7348,month=1319,first20=1326,duration=240,amount=2.),
                  study_scope='Three channel diagnostics only; no J fitting, no new production rule, no automatic adoption. Disabled rules apply to all goods and include network/preemption feedback.',
                  adjacency_scope='Original graph includes straits; native and strict-land opportunity paths and possible strait exposure are separate diagnostics, not causal necessity claims.',
                  runner_sha256=sha(__file__),binding_helper_sha256=sha(ROOT/'tools/obsession_sim/adjacency_boundary_world.py'),**identity)
    write(directory/'protocol.json',protocol);return protocol


def validate_protocol(path):
    p=read(path)
    if p['version']!='yemen-land-front-diagnostic/1':raise ValueError('Wrong study protocol')
    for key,value in parent_identity().items():
        if p.get(key)!=value:raise ValueError('Parent binding changed: '+key)
    if p['arms']!=ARMS or (p['J'],p['months'],p['world'],p['mode'],p['seed'],p['omit_wc'],p['fit_only'])!=(.18,3600,'R','S',0,True,True):raise ValueError('Unregistered execution change')
    if p['runner_sha256']!=sha(__file__) or p['binding_helper_sha256']!=sha(ROOT/'tools/obsession_sim/adjacency_boundary_world.py'):raise ValueError('Registered source changed')
    if sha(p['config_file'])!=p['config_sha256'] or sha(p['profile_file'])!=p['profile_sha256']:raise ValueError('Registered input bytes changed')
    cfg=read(p['config_file']);profile=read(p['profile_file'])
    if cfg!=read(PARENT/'run_started.json')['config']:raise ValueError('Production configuration must remain exactly current')
    original=read(PARENT/'inputs/registered_world/regional_targets.json')['targets']
    if profile['targets']!=[r for r in original if r['id'] in TARGET_IDS] or profile['roles']!=ROLES:raise ValueError('Calibration target definitions changed')
    return p,cfg,profile


def bfs(graph,start,straits=(),land_only=False):
    from collections import deque
    blocked={frozenset((int(e['a']),int(e['b']))) for e in straits if e['type']=='strait'};dist=np.full(graph.n,-1,dtype=np.int32);dist[start]=0;todo=deque([start])
    while todo:
        u=todo.popleft()
        for v in graph.outgoing[u]:
            if dist[v]<0 and not (land_only and frozenset((u,v)) in blocked):dist[v]=dist[u]+1;todo.append(v)
    return dist


class LandObserver:
    """Bounded instrumentation of actual original calls; no physics/U/RNG edits."""
    def __init__(self,run,graph,months,targets):
        self.run=run;self.sim=sim=run.sims['coffee'];self.graph=graph;self.months=months
        self.targets=targets;self.regions={r['id']:np.asarray(resolve_nodes(graph,r),dtype=int) for r in targets}
        origin_where=run.config['profiles']['coffee']['origin_where'];self.yemen=np.asarray(resolve_nodes(graph,dict(where=origin_where)),dtype=int)
        self.nodes=np.array(sorted(set(self.yemen.tolist()).union(*(set(v.tolist()) for v in self.regions.values()))),dtype=int)
        self.index=np.full(sim.n,-1,dtype=np.int32);self.index[self.nodes]=np.arange(len(self.nodes));shape=(months,len(self.nodes))
        floats=('x','f','adj_offer','market_offer','market_receiving_offer','source_receiving_offer','accepted_external_delta')
        self.a={k:np.zeros(shape,dtype=float) for k in floats}
        self.a.update(served=np.zeros(shape,dtype=np.uint8),sender_hot=np.zeros(shape,dtype=bool),owner=np.zeros(shape,dtype=np.int32),market=np.zeros(shape,dtype=np.int32),witness=np.full(shape,-1,dtype=np.int32),provenance=np.zeros(shape,dtype=np.uint8),frozen_provenance=np.zeros(shape,dtype=np.uint8))
        self.first=np.full((3,sim.n),-1,dtype=np.int32);self.first_x=np.zeros((3,sim.n));self.first_f=np.zeros((3,sim.n));self.first_flags=np.zeros((3,sim.n),dtype=np.uint8);self.first_native=np.zeros((3,sim.n),dtype=bool);self.first_land=np.zeros((3,sim.n),dtype=bool)
        self.flags=np.zeros(sim.n,dtype=np.uint8);self.frozen_flags=self.flags.copy();self.native_time=np.full(sim.n,-1,dtype=np.int32);self.land_time=self.native_time.copy();self.frozen_native=self.native_time.copy();self.frozen_land=self.land_time.copy()
        self.native_parent=np.full(sim.n,-1,dtype=np.int32);self.land_parent=self.native_parent.copy();self.native_parent_x=np.zeros(sim.n);self.native_parent_f=np.zeros(sim.n);self.land_parent_x=np.zeros(sim.n);self.land_parent_f=np.zeros(sim.n);self.snapshot_x=sim.x.copy();self.snapshot_f=sim.fatigue.copy()
        self.market_memory=np.zeros(len(sim.market_marker),dtype=np.uint8)
        self.straits={frozenset((int(e['a']),int(e['b']))) for e in graph.meta.get('special_edges',[]) if e['type']=='strait'}
        self.offset=np.r_[0,np.cumsum([len(v) for v in graph.incoming])];self.edge_source=np.array([u for vs in graph.incoming for u in vs],dtype=np.int32);self.edge_target=np.repeat(np.arange(sim.n,dtype=np.int32),np.diff(self.offset));self.edge_strait=np.array([frozenset((int(u),int(v))) in self.straits for u,v in zip(self.edge_source,self.edge_target)])
        self.edge_first=np.full(len(self.edge_source),-1,dtype=np.int32);self.edge_count=np.zeros(len(self.edge_source),dtype=np.int32)
        self.adj_total=np.zeros(sim.n);self.market_positive=np.zeros(sim.n);self.remote_delta=np.zeros(sim.n);self.first_adj=np.full(sim.n,-1,dtype=np.int32);self.first_witness=self.first_adj.copy()
        self.events=[];self.source_months=[];self.source_info={};self.trace={key:[] for key in self.regions};self.population_versions={key:[] for key in self.regions};self.last_population={};self.first50={};self.extinction_month=None;self.global_rows=[]
        self.market_arrays={k:np.zeros((months,len(sim.market_marker)),dtype=bool if k=='marker' else float) for k in ('N','x','f','I','marker')}
        snapshot=sim.snapshot_any_hot_senders
        def observed_snapshot():
            result=snapshot();self.snapshot_x=sim.x.copy();self.snapshot_f=sim.fatigue.copy();self.frozen_flags=self.flags.copy();self.frozen_native=self.native_time.copy();self.frozen_land=self.land_time.copy();return result
        sim.snapshot_any_hot_senders=observed_snapshot
        market_snapshot=sim.snapshot_market_strength
        def observed_market_snapshot():
            result=market_snapshot();state=run.state
            hot=sim.sender_snapshot&(state.market>=0)
            np.bitwise_or.at(self.market_memory,state.market[hot],self.frozen_flags[hot])
            return result
        sim.snapshot_market_strength=observed_market_snapshot
        terms=sim.local_terms
        def observed_terms(v,p,retention,old=None):
            result=terms(v,p,retention,old);amount=float(result[2]);received=min(0.,amount) if sim.full_fatigue_blocked(v) else amount;j=self.index[v]
            if received>0:
                m=int(run.state.market[v]);self.flags[v]|=MARKET|(int(self.market_memory[m]) if m>=0 else 0);self.market_positive[v]+=received
            if j>=0:self.a['market_offer'][sim.t,j]+=amount;self.a['market_receiving_offer'][sim.t,j]+=received
            return result
        sim.local_terms=observed_terms
        adjacency=sim.any_hot_adjacency_input
        def observed_adjacency(v,p):
            amount=adjacency(v,p)
            if amount>0:
                t=sim.t;eligible=[]
                for k,u in enumerate(graph.incoming[v]):
                    if sim.sender_snapshot[u] and sim.edge_allowed(u,v) and (sim.w is None or sim.w[v][k]>0):
                        eligible.append(int(u));edge=int(self.offset[v]+k)
                        if self.edge_first[edge]<0:self.edge_first[edge]=t
                        self.edge_count[edge]+=1;water=bool(self.edge_strait[edge]);self.flags[v]|=int(self.frozen_flags[u])|(STRAIT if water else 0)
                        if self.frozen_native[u]>=0 and self.native_time[v]<0:self.native_time[v]=t;self.native_parent[v]=u;self.native_parent_x[v]=self.snapshot_x[u];self.native_parent_f[v]=self.snapshot_f[u]
                        if not water and self.frozen_land[u]>=0 and self.land_time[v]<0:self.land_time[v]=t;self.land_parent[v]=u;self.land_parent_x[v]=self.snapshot_x[u];self.land_parent_f[v]=self.snapshot_f[u]
                self.adj_total[v]+=amount
                if self.first_adj[v]<0:self.first_adj[v]=t;self.first_witness[v]=sim.adjacency_sample[2] if sim.adjacency_sample[2] is not None else -1
                j=self.index[v]
                if j>=0:self.a['adj_offer'][t,j]+=amount;self.a['witness'][t,j]=sim.adjacency_sample[2] if sim.adjacency_sample[2] is not None else -1
            return amount
        sim.any_hot_adjacency_input=observed_adjacency
        serve=sim._serve
        def observed_serve(t):
            v=sim.head;j=self.index[v];offer=float(sim.sources.get(v,0.));received=min(0.,offer) if sim.full_fatigue_blocked(v) else offer
            if received>0:
                self.flags[v]|=SOURCE
                if self.native_time[v]<0:self.native_time[v]=t
                if self.land_time[v]<0:self.land_time[v]=t
            if j>=0:self.a['served'][t,j]+=1;self.a['source_receiving_offer'][t,j]+=received
            return serve(t)
        sim._serve=observed_serve
        inject=sim.inject
        def observed_inject(v,amount,kind,source=None):
            before=float(sim.x[v]) if v>=0 else 0.;accepted=inject(v,amount,kind,source);after=float(sim.x[v]) if v>=0 else 0.;delta=after-before
            event=dict(month=int(sim.t),node=int(v),kind=kind,requested=float(amount),accepted=bool(accepted),old_x=before,new_x=after,actual_delta=delta,source=deepcopy(source));self.events.append(event)
            if accepted and delta>0:
                self.flags[v]|=REMOTE;self.remote_delta[v]+=delta;j=self.index[v]
                if j>=0:self.a['accepted_external_delta'][sim.t,j]+=delta
            return accepted
        sim.inject=observed_inject

    def observe(self,month,diagnostics):
        sim=self.sim;run=self.run;values=diagnostics[3]['coffee'];state=run.state;ids=self.nodes
        for k,met in enumerate((values>0,values>=6,values>=20)):
            new=(self.first[k]<0)&met;self.first[k,new]=month;self.first_x[k,new]=values[new];self.first_f[k,new]=sim.fatigue[new];self.first_flags[k,new]=self.flags[new];self.first_native[k,new]=self.native_time[new]>=0;self.first_land[k,new]=self.land_time[new]>=0
        self.a['x'][month]=values[ids];self.a['f'][month]=sim.fatigue[ids];self.a['sender_hot'][month]=sim.sender_snapshot[ids];self.a['owner'][month]=state.owner[ids];self.a['market'][month]=state.market[ids];self.a['provenance'][month]=self.flags[ids];self.a['frozen_provenance'][month]=self.frozen_flags[ids]
        for field,array in (('N',sim.market_hot_count),('x',sim.market_x),('f',sim.market_fatigue),('I',sim.market_strength),('marker',sim.market_marker)):self.market_arrays[field][month]=array
        if sim.origin_node is not None:
            v=int(sim.origin_node);self.source_info=dict(node=v,name=self.graph.names[v],month=int(sim.origin_month),duration=int(run.config['fixed']['origin_duration']),amount=float(run.config['fixed']['origin_amount']),first_positive=int(self.first[0,v]),first6=int(self.first[1,v]),first20=int(self.first[2,v]))
            self.source_months.append(dict(month=month,active=v in sim.sources,offer=float(sim.sources.get(v,0.)),x=float(values[v]),f=float(sim.fatigue[v])))
        for target in self.targets:
            key=target['id'];vs=self.regions[key];weights=state.population[vs];x=values[vs];hot=x>=20;total=float(weights.sum());attained=float(weights[hot].sum());met=snapshot_met(target,x,weights)
            if key not in self.last_population or not np.array_equal(weights,self.last_population[key]):self.population_versions[key].append(dict(month=month,values=weights.tolist()));self.last_population[key]=weights.copy()
            if met:self.first50.setdefault(key,month)
            self.trace[key].append(dict(month=month,hot_count=int(hot.sum()),population=total,hot_population=attained,share=attained/total if total else None,met_half=bool(met),hot_remote_possible_population=float(weights[hot&((self.flags[vs]&REMOTE)>0)].sum()),hot_market_possible_population=float(weights[hot&((self.flags[vs]&MARKET)>0)].sum()),hot_strait_possible_population=float(weights[hot&((self.flags[vs]&STRAIT)>0)].sum()),hot_native_connected_population=float(weights[hot&(self.native_time[vs]>=0)].sum()),hot_land_connected_population=float(weights[hot&(self.land_time[vs]>=0)].sum())))
        positive=int(np.count_nonzero(values>0));hot=int(np.count_nonzero(values>=20));future_source=sim.origin_node is None or month<sim.origin_month+run.config['fixed']['origin_duration']-1
        no_remote={'contact','ownership'}<=run.disabled_rules
        extinct=bool(no_remote and not future_source and np.all(sim.x==0) and np.all(sim.market_x==0) and not sim.pending and sim.event_cursor>=len(sim.events) and run.events_mode=='none')
        if extinct and self.extinction_month is None:self.extinction_month=month
        self.global_rows.append(dict(month=month,positive=positive,hot=hot,market_positive=int(np.count_nonzero(sim.market_x>0)),U=int(sim.U),finite_source_finished=not future_source,diagnostic_extinct=extinct))

    def save(self,out,profile,arm):
        sim=self.sim;run=self.run;write(out/'source.json',dict(actual=self.source_info,months=self.source_months,actual_active_months=[r['month'] for r in self.source_months if r['active']],actual_source_offer_total=sum(r['offer'] for r in self.source_months),actual_receiving_offer_total=float(self.a['source_receiving_offer'][:,self.index[self.source_info['node']]].sum()) if self.source_info else 0.,expected_reference=dict(node=7348,month=1319,first20=1326),semantics='Actual continuous source and node state, not a merchant landing or a regional half-population clock'))
        np.savez_compressed(out/'coffee_selected_monthly.npz',nodes=self.nodes,**self.a)
        np.savez_compressed(out/'coffee_market_monthly.npz',**self.market_arrays)
        source=self.source_info.get('node',7348);special=self.graph.meta.get('special_edges',[]);native=bfs(self.graph,source,special);land=bfs(self.graph,source,special,True)
        np.savez_compressed(out/'front_thresholds.npz',first_positive=self.first[0],first6=self.first[1],first20=self.first[2],provenance=self.first_flags,x_at_threshold=self.first_x,f_at_threshold=self.first_f,native_opportunity_parent=self.native_parent,land_opportunity_parent=self.land_parent,native_parent_snapshot_x=self.native_parent_x,native_parent_snapshot_f=self.native_parent_f,land_parent_snapshot_x=self.land_parent_x,land_parent_snapshot_f=self.land_parent_f,native_connection_time=self.native_time,land_connection_time=self.land_time,native_at_threshold=self.first_native,land_at_threshold=self.first_land,first_adj=self.first_adj,first_witness=self.first_witness,actual_adj_offer_total=self.adj_total,market_positive_offer_total=self.market_positive,actual_remote_delta=self.remote_delta,native_static_hops=native,land_static_hops=land)
        used=self.edge_first>=0;u=self.edge_source[used];v=self.edge_target[used];first=self.edge_first[used];donor20=self.first[2,u];recipient20=self.first[2,v];lags=np.where((donor20>=0)&(recipient20>=0)&(donor20<recipient20)&(first<=recipient20),recipient20-donor20,-1)
        np.savez_compressed(out/'eligible_adj_edge_evidence.npz',source=u,target=v,first_offer_month=first,qualified_offer_context_count=self.edge_count[used],strait=self.edge_strait[used],donor_first20=donor20,recipient_first20=recipient20,first20_lag=lags)
        with gzip.open(out/'actual_inject_events.json.gz','wt',encoding='utf-8') as file:json.dump(self.events,file,ensure_ascii=False,separators=(',',':'))
        with gzip.open(out/'contact_signal_diagnostics.json.gz','wt',encoding='utf-8') as file:json.dump(run.contact_signal_diagnostics,file,separators=(',',':'))
        rows=[]
        for target in self.targets:
            key=target['id'];vs=self.regions[key];firsts={label:int(self.first[k,vs][self.first[k,vs]>=0].min()) if np.any(self.first[k,vs]>=0) else None for k,label in enumerate(('positive','six','twenty'))};arrival=self.first50.get(key);direct=[e for e in self.events if e['accepted'] and e['actual_delta']>0 and e['node'] in set(vs.tolist())]
            rows.append(dict(id=key,role=profile['roles'][key],original_split=target['split'],definition=target,nodes=vs.tolist(),first_entry=firsts,first50=arrival,delay_from_actual_source=arrival-self.source_info['month'] if arrival is not None else None,delay_from_source_first20=arrival-self.source_info['first20'] if arrival is not None else None,direct_positive_inputs=direct,static_min_native_hops=int(native[vs][native[vs]>=0].min()) if np.any(native[vs]>=0) else None,static_min_land_hops=int(land[vs][land[vs]>=0].min()) if np.any(land[vs]>=0) else None,status='attained' if arrival is not None else 'finite_wave_extinct_in_this_diagnostic' if self.extinction_month is not None else 'right_censored_at'+str(self.months),observations=self.trace[key],population_versions=self.population_versions[key]))
        write(out/'calibration.json',dict(profile=profile,arm=arm,months=self.months,source=self.source_info,source_activated=bool(self.source_info),static_BFS_anchor_basis='Actual source if activated; otherwise parent reference7348, with actual source still empty',regions=rows,extinction_month=self.extinction_month,scope='Only original source+regional snapshot operators; no original split or scoring change. Source-rooted opportunity paths and bounded provenance are contamination screening, not necessary-cause proof. A/B/C disabled rules affect all goods and network competition. Native adjacency includes straits.'))
        write(out/'observation_metadata.json',dict(nodes=self.nodes.tolist(),names=[self.graph.names[v] for v in self.nodes],region_nodes={k:v.tolist() for k,v in self.regions.items()},yemen_nodes=self.yemen.tolist(),provenance_bits=dict(source=SOURCE,remote=REMOTE,market=MARKET,possible_strait=STRAIT),phase='Month-end effective x/f and cumulative provenance; sender_hot and frozen_provenance are frozen before prepare/reaction. Offers are actual helper returns/receiving terms, not isolated net causal writes.',edge_evidence='All snapshot-qualified hot neighbours on a real positive single-witness helper call are bounded possible predecessors. One offer per service, never count stacking. Chosen witness is not unique necessary parent. First20 lag is a descriptive feasible predecessor lag.',path_evidence='Native/land connection time is an actual positive-offer opportunity path from the continuous Yemen source. Connection is an ever-source-exposed opportunity and persists after cooling/reheating. Parent arrays certify one actual eligible opportunity, not a unique necessary parent or a continuously hot chain. A/B may coexist with preheating/direct input; it does not show that removing another channel leaves the same arrival time.',coverage='Detailed monthly x/f only for Yemen plus four target regions. Intermediate corridors retain first-threshold x/f, bounded edge summaries and opportunity-parent snapshot certificates, not full monthly private trajectories.',static_hops='Static graph distances ignore changing ownership/road eligibility; shortest route is not necessarily the observed front.',special_edges=special,global_rows=self.global_rows))


def execute(exp,out,protocol,cfg,profile,arm,months):
    out=Path(out);rules=ARMS[arm];original=runtime.StructuralRun;captured=[];started=time.perf_counter();last=[started]
    bundle=runtime.code_bundle();bundle['observer_source']={p.name:dict(sha256=sha(p),source=p.read_text(encoding='utf-8')) for p in (Path(__file__),ROOT/'tools/obsession_sim/adjacency_boundary_world.py',ROOT/'tools/obsession_sim/registered_world.py',ROOT/'tools/obsession_sim/single_wave_fit.py')};write(out/'source_bundle.json',bundle)
    manifest=dict(protocol=protocol,config=cfg,**{key:protocol[key] for key in ('runtime_hash','world_hash','graph_hash','saved_world_inputs','base_snapshot_sha256','parent_manifest_sha256','parent_result_sha256')},effective_disabled_rules=rules,arm=arm,months=months,scope='Yemen regional calibration/channel diagnostic, not a full6000 acceptance run or published change',source_bundle_sha256=sha(out/'source_bundle.json'),reproduction=False,integration_check=months!=3600)
    write(out/'run_started.json',manifest)
    def construct(*args,**kwargs):
        expected=deepcopy(cfg);expected['disabled_rules']=rules
        if args[2]!=expected or kwargs.get('events')!='none' or kwargs.get('seed')!=0 or kwargs.get('disabled_events') or kwargs.get('mechanics_only'):raise ValueError('Actual production policy differs from registered arm')
        kwargs['end_month']=months;run=original(*args,**kwargs);captured.append(run);observer=LandObserver(run,exp.graph,months,profile['targets']);run.land_observer=observer;observe=run.metrics.observe
        def observed(month,r,diagnostics):
            observe(month,r,diagnostics);observer.observe(month,diagnostics)
            if time.perf_counter()-last[0]>=45:
                last[0]=time.perf_counter();progress=dict(arm=arm,month=month,year=1337+month/12,elapsed_seconds=last[0]-started,source=observer.source_info,first50=observer.first50);write(out/'progress.json',progress);print(json.dumps(progress),flush=True)
        run.metrics.observe=observed;return run
    runtime.StructuralRun=construct
    try:result=exp.one('R','S',0,params=cfg['params'],omit_wc=True,fit_only=True,frames=0,disabled_rules=rules)
    finally:runtime.StructuralRun=original
    if len(captured)!=1:raise ValueError('Expected one new native run')
    run=captured[0];write(out/'result.json',result);run.land_observer.save(out,profile,arm)
    if months==3600:
        expected=protocol['expected_source'];actual=run.land_observer.source_info
        if any(actual[k]!=expected[k] for k in ('node','month','first20','duration','amount')):raise ValueError('Source activation differs from registered current reference')
        source_rows=run.land_observer.source_months
        if [r['month'] for r in source_rows if r['active']]!=list(range(1319,1559)) or any(r['offer']!=2. for r in source_rows if r['active']):raise ValueError('Actual source +2 monthly240-window differs')
    if months==3600 and arm=='A':
        arrivals={r['id']:r['simulated_month'] for r in result['milestones']}
        if any(arrivals[k]!=v or run.land_observer.first50.get(k)!=v for k,v in {'coffee_1':1834,'coffee_3':2127,'coffee_5':2357}.items()):raise ValueError('Production A does not match retained current regional prefix')
    write(out/'ledger.json',run.ledger);write(out/'completed.json',dict(completed=True,arm=arm,months=months,service_complete=all(s.t==months for s in run.sims.values()),elapsed_seconds=time.perf_counter()-started,result_sha256=sha(out/'result.json'),artifacts={p.name:sha(p) for p in out.iterdir() if p.is_file() and p.name!='completed.json'},output_bytes=sum(p.stat().st_size for p in out.rglob('*') if p.is_file())))
    return run,result


def main():
    raise RuntimeError('Historical experiment entry retired by latest-only cleanup. Use epsilon_experiment --current or --reproduce-run tmp/j1517_play_20261116 with fresh output; see handoff91. Original executed source remains in immutable latest source/code archive where applicable.')

    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--register',action='store_true');parser.add_argument('--protocol',type=Path);parser.add_argument('--arm',choices=tuple(ARMS));parser.add_argument('--integration-check',action='store_true');parser.add_argument('--out',type=Path,required=True);args=parser.parse_args();out=args.out.resolve()
    if args.register:
        if args.protocol or args.arm or args.integration_check:raise ValueError('Register separately')
        register(out);print(out/'protocol.json');return
    if not args.protocol or not args.arm:raise ValueError('Explicit protocol and arm required')
    protocol,cfg,profile=validate_protocol(args.protocol);exp,identity=prepare(out,cfg);exp.frozen_hash=canonical_hash(dict(parent=identity,protocol_sha256=sha(args.protocol),arm=args.arm,months=2 if args.integration_check else 3600,runner=sha(__file__)))
    execute(exp,out,protocol,cfg,profile,args.arm,2 if args.integration_check else 3600)

if __name__=='__main__':main()
