"""Full fatigue blocks reception universally; origin is only an initial condition."""
from pathlib import Path
from copy import deepcopy
import json
import numpy as np
import pytest
from .test_structural import tiny_world,SPEC
from .structural import StructuralRun
from .worlds import Timeline
from .retained_history import unit_config
ROOT=Path(__file__).resolve().parents[2]
def make(gate=True,origin=True):
    g,state=tiny_world();cfg=unit_config('marker_gate_control');cfg['fixed']['full_fatigue_receiving_gate']=gate;cfg['origin_markets']={good:['0'] if origin else [] for good in ('coffee','tea','tobacco')}
    r=StructuralRun(g,Timeline(g,[state],kind='R',faith_groups={'sunni':'muslim'}),cfg,SPEC,end_month=4,mechanics_only=True)
    for s in r.sims.values():s.open_wave();s.origin_node=None;s.origin_month=99999
    return r
@pytest.mark.parametrize('good',['coffee','tea','tobacco'])
def test_full_nonorigin_rejects_all_positive_injections_but_partial_is_unchanged(good):
    r=make();s=r.sims[good];s.fatigue[1]=1
    for kind in ('contact','ownership','event','source'):assert not s.inject(1,28,kind,{}) and s.x[1]==0
    s.fatigue[1]=.9;assert s.inject(1,28,'contact',{'market':0}) and s.x[1]==28
    # Origin identity has no input, donor, edge, or push prohibition after controlled lowering.
    s.fatigue[0]=.9;assert s.inject(0,28,'event',{}) and s.edge_allowed(0,1) and s.edge_allowed(1,0)
    assert s._push(0)!=s.price['push_rejected']

def service(s,node,source,internal):
    while s.length:s._pop()
    s._push(node);s._calendar_served.clear();s.sources={node:source};s.local_terms=lambda v,p,retention,old=None:(p,1.,internal)
    s._serve(s.t)
@pytest.mark.parametrize('good',['coffee','tea','tobacco'])
def test_full_reception_gate_covers_actual_service_and_keeps_negative_cooling(good):
    r=make();s=r.sims[good];s.fatigue[1]=1.;s.x[2]=80;s.snapshot_any_hot_senders()
    service(s,1,10,10);assert s.x[1]==0 # source, adjacency and market positive all blocked
    s.x[1]=40;service(s,1,-3,-2);assert s.x[1]==35 # no zero clamp and cooling retained
    s.x[1]=40;s.local_reaction();assert 0<s.x[1]<40 and s.fatigue[1]==1
    s.x[1]=0;s.t+=1;s.snapshot_any_hot_senders();s.local_reaction();assert s.x[1]==0 and s.fatigue[1]==1

def test_market_offered_drive_is_kept_actual_is_rejected_at_full_fatigue():
    r=make();s=r.sims['tea'];s.x[1]=28;s.market_fatigue[1]=1.;s.market_strength_month=None;s.snapshot_market_strength()
    assert s.market_drive[1]>.0 and s.market_actual_drive[1]==0 and s.market_x[1]==0 and s.market_fatigue[1]==1
    s.market_x[1]=40;s.t+=1;s.snapshot_market_strength();assert 0<s.market_x[1]<40 and s.market_actual_drive[1]==0

def test_partial_receiving_and_operators_match_disabled_gate_exactly():
    states=[]
    for enabled in (False,True):
        r=make(enabled,False);s=r.sims['tea'];s.fatigue[1]=.9;s.x[1]=12;s.x[2]=28;s.market_fatigue[:]=.9;s.market_x[:]=3;s.snapshot_market_strength();s.snapshot_any_hot_senders();service(s,1,2,.5);s.local_reaction();states.append([s.x.copy(),s.fatigue.copy(),s.market_x.copy(),s.market_fatigue.copy(),s.market_actual_drive.copy()])
    for a,b in zip(*states):np.testing.assert_array_equal(a,b)

def test_membership_and_owner_changes_do_not_reinitialize_any_fatigue():
    r=make();s=r.sims['tea'];s.x[1]=12;s.fatigue[1]=.4;r.state.market[1]=0;r.apply_state();assert s.x[1]==12 and s.fatigue[1]==.4
    r.state.market[0]=1;r.apply_state();assert s.fatigue[0]==1 and s.origin_node_mask.tolist()==[True,False,False]
    s.fatigue[0]=.2;s.x[0]=28;r.state.owner[0]=1;r.apply_state();assert s.x[0]==28 and s.fatigue[0]==.2

def test_full_fatigue_hot_donor_is_not_forbidden_and_marker_is_not_intensity():
    r=make();s=r.sims['tea'];s.fatigue[0]=1;s.x[0]=28;s.snapshot_any_hot_senders();assert s.sender_snapshot[0]
    s.snapshot_market_strength();p=s.local_terms(1,s.pp[1],1.,0)[0];assert s.any_hot_adjacency_input(1,p)>0
    for m in (0,1):r.state.markets[m]['merchants']={0:1.,1:1.}
    class Always:
        def random(self):return 0.
    s.x[0]=0;s.contact_rng=Always();r.prepare_good(s)
    assert any(z['actual_delta']>0 and z['source_markers']==[True] and z['source_market_x']==[0.] for z in r.contact_signal_diagnostics)
    s.market_marker[1]=True;s.market_x[1]=40;s.market_fatigue[1]=.1;s.t+=1;s.snapshot_market_strength();assert s.market_marker[1]

def test_actual_short_schedule_keeps_initial_full_zero_without_identity_lock():
    r=make();r.run()
    for s in r.sims.values():assert s.x[0]==0 and s.fatigue[0]==1 and s.market_x[0]==0 and s.market_fatigue[0]==1
