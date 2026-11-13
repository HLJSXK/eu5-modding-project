"""Threshold snapshot semantics and archived continuous-mode compatibility."""
from copy import deepcopy
from pathlib import Path
import json,sys,types
import numpy as np
import pytest
from .test_structural import chain_world,SPEC
from .worlds import Timeline
from .structural import StructuralRun
from .core import Simulation

ROOT=Path(__file__).resolve().parents[2]
PARENT=ROOT/'tmp/obsession_coffee_fatigue_norm_full_20261113'
def make(enabled=True):
    g,state=chain_world(5);cfg=deepcopy(json.loads((PARENT/'run_started.json').read_text(encoding='utf-8'))['config'])
    cfg['fixed'].update(coffee_any_hot_adjacency=enabled,coffee_any_hot_J=.18)
    run=StructuralRun(g,Timeline(g,[state],kind='R',faith_groups={'sunni':'muslim'}),cfg,SPEC,end_month=80,seed=0)
    return run,run.sims['coffee']

def dose(sim,v):
    pp,_,_=sim.local_terms(v,sim.pp[v],1.,sim.x[v]);return sim.any_hot_adjacency_input(v,pp)

def test_zero_one_many_and_receiver_modifiers():
    run,sim=make();sim.x[:]=0;sim.snapshot_any_hot_senders();assert dose(sim,1)==0
    sim.x[0]=20;sim.snapshot_any_hot_senders();assert dose(sim,1)==pytest.approx(.36)
    sim.x[2]=100;sim.snapshot_any_hot_senders();assert dose(sim,1)==pytest.approx(.36)
    run.state.religion_group[1]='christian';run.preemption_load=lambda *args:.550538;run.multiplier=lambda *args:.5
    assert dose(sim,1)==pytest.approx(.18*.8*.5)
    sim.x[1]=1;sim.shared_open_market[:]=100
    _,_,internal=sim.local_terms(1,sim.pp[1],1.,sim.x[1])
    assert internal==pytest.approx(run.config['params']['internal_rate']*100*.8*.5/(1+.550538))

def test_new_hot_remote_and_hot_off_wait_for_next_snapshot():
    run,sim=make();sim.open_wave();sim.x[:]=0;sim.x[0]=19.99;sim.snapshot_any_hot_senders()
    sim.x[0]=20;assert dose(sim,1)==0
    assert sim.inject(2,28,'contact',{'market':0});assert dose(sim,3)==0
    sim.t+=1;sim.snapshot_any_hot_senders();assert dose(sim,1)>0 and dose(sim,3)>0
    sim.x[0]=0;assert dose(sim,1)>0
    sim.x[2]=0;sim.t+=1;sim.snapshot_any_hot_senders();assert dose(sim,1)==0

def test_owner_custom_and_diagnostic_witness():
    run,sim=make();sim.x[:]=0;sim.x[0]=20;sim.x[2]=100;sim.zone_mask[2]=True
    run.state.owner[0]=-1;sim.snapshot_any_hot_senders();assert dose(sim,1)==0
    run.state.owner[0]=0;sim.snapshot_any_hot_senders();sim.x[0]=0;sim.x[2]=100
    assert dose(sim,1)==pytest.approx(.36);assert sim.adjacency_sample[2]==0
    sim._note(1,1.,sim.t);assert sim.arrival_parent[1]==0 and sim.arrival_kind[1]=='adjacency'
    sim.adjacency_sample=None;sim.direct_kind=None;sim._note(3,1.,sim.t)
    assert sim.arrival_parent[3]==-1 and sim.arrival_kind[3]=='local_unattributed'
    assert 3 not in sim.entries

def test_snapshot_precedes_prepare_and_new_owner_is_respected():
    run,sim=make();sim.x[:]=0;run.state.owner[0]=-1;sim.x[0]=100
    prepare=run.prepare_good
    def mutate(s):
        if s is sim:s.x[2]=100
        prepare(s)
    run.prepare_good=mutate;sim.begin_month()
    assert not sim.sender_snapshot[0] and not sim.sender_snapshot[2]

def trace():
    run,sim=make(False)
    for sim in run.sims.values():sim.open_wave();sim.inject(0,80,'event',{});sim.inject(2,65,'event',{})
    original=run.metrics.observe;rows=[]
    def observe(t,r,d):
        original(t,r,d);rows.append(np.concatenate([np.r_[s.x,s.fatigue,s.U] for s in r.sims.values()]))
    run.metrics.observe=observe;run.run();assert len(rows)==80 and run.sims['coffee'].t==80;return np.array(rows)

def test_default_full_multineighbor_run_exact_to_archived_core(monkeypatch):
    current=trace();bundle=json.loads((PARENT/'source_bundle.json').read_text(encoding='utf-8'))
    source=bundle['files']['tools/obsession_sim/core.py']['source'];module=types.ModuleType('tools.obsession_sim._archived_continuous_core');sys.modules[module.__name__]=module
    exec(compile(source,'<archived continuous core>','exec'),module.__dict__)
    with monkeypatch.context() as patch:
        patch.setattr(Simulation,'_serve',module.Simulation._serve);patch.setattr(Simulation,'_note',module.Simulation._note)
        archived=trace()
    np.testing.assert_array_equal(current,archived)
