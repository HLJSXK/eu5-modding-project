from copy import deepcopy
import numpy as np
import pytest
from .test_structural import chain_world, CONFIG, SPEC
from .structural import StructuralRun
from .worlds import Timeline

def fixture(enabled=True):
    g,state=chain_world(3);cfg=deepcopy(CONFIG);cfg['fixed']['require_owned_transmission']=enabled;cfg['params']['internal_rate']=0;cfg['initial_customs']={}
    run=StructuralRun(g,Timeline(g,[state]),cfg,SPEC,end_month=1);sim=run.sims['tea'];sim.clock=False;sim.open_wave();return run,sim

def serve(sim,v,t=0):
    while sim.length:sim._pop()
    sim._calendar_served.clear();sim._push(v);sim._serve(t)

@pytest.mark.parametrize('source,target',[(-1,0),(0,-1),(-1,-1)])
def test_actual_edge_blocks_either_unowned_endpoint(source,target):
    run,sim=fixture();run.state.owner[0]=source;run.state.owner[1]=target;sim.x[0]=35;sim.x[1]=0
    serve(sim,1);assert sim.x[1]==0
    assert sim.arrival_parent[1] == -1

def test_current_owner_dynamic_connect_and_disconnect():
    run,sim=fixture();sim.x[0]=35;run.state.owner[1]=-1
    serve(sim,1);assert sim.x[1]==0
    run.state.owner[1]=0;serve(sim,1,1);assert sim.x[1]>0
    sim.x[1]=0;run.state.owner[0]=-1;serve(sim,1,2);assert sim.x[1]==0

def test_default_allows_old_unowned_edge_and_owned_tribes():
    run,sim=fixture(False);run.state.owner[1]=-1;sim.x[0]=35;serve(sim,1);assert sim.x[1]>0
    run,sim=fixture();sim.x[0]=35;serve(sim,1);assert sim.x[1]>0

def test_unowned_custom_not_market_contributor_or_receiver():
    run,sim=fixture();sim.zones={0:35};sim.zone_mask[0]=True;sim.x[0]=35;run.state.owner[0]=-1
    assert sim.eff(0)==0 and sim.effective_values(0,3)[0]==0
    for _ in range(4):sim.refresh_aggregates()
    assert sim.shared_market[0]==0
    assert not sim.inject(0,28,'ownership')
    run.state.owner[0]=0
    assert sim.eff(0)==35


def test_market_owned_denominator_matches_diagnostics():
    run,sim=fixture();sim.zones={0:35};sim.zone_mask[0]=True;sim.x[:]=[35,20,0]
    run.state.owner[0]=-1;run.state.population[:]=[9,1,0];run.apply_state()
    for _ in range(2*run.config['fixed']['aggregate_slices']):sim.refresh_aggregates()
    assert sim.shared_market[0]==pytest.approx(20)
    assert run.diagnostics()[1]['tea'][0]==pytest.approx(20)

def test_world_apply_state_colonization_reconnects_actual_edge():
    run,sim=fixture();sim.x[0]=35
    run.state.owner[1]=-1;run.apply_state();assert sim.owner[1]==-1
    serve(sim,1);assert sim.x[1]==0
    run.state.owner[1]=0;run.apply_state();assert sim.owner[1]==0
    serve(sim,1,1);assert sim.x[1]>0
    sim.x[1]=0;run.state.owner[0]=-1;run.apply_state()
    serve(sim,1,2);assert sim.x[1]==0
