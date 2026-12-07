"""Market traditions tested through actual calendar scheduling and contact predicates."""
from pathlib import Path
from copy import deepcopy
import json
import numpy as np
import pytest
from .test_structural import tiny_world,chain_world,SPEC
from .structural import StructuralRun
from .worlds import Timeline
from .retained_history import historical_config, historical_operator_source, unit_config
ROOT=Path(__file__).resolve().parents[2]
def make(origins=True,months=6):
    g,state=tiny_world();cfg=unit_config('marker_gate_control')
    cfg['fixed'].pop('contact_market_readers',None)
    cfg['origin_markets']={good:['0'] if origins else [] for good in ('coffee','tea','tobacco')}
    for m in ('0','1'):state['markets'][m]['merchants']={'A':1.,'B':1.}
    r=StructuralRun(g,Timeline(g,[state],kind='R',faith_groups={'sunni':'muslim'}),cfg,SPEC,end_month=months,mechanics_only=True)
    for m in (0,1):r.state.markets[m]['merchants']={0:1.,1:1.}
    for s in r.sims.values():s.origin_node=None;s.origin_month=99999;s.open_wave();s.snapshot_market_strength()
    return r
class Always:
    def random(self):return 0.
class Never:
    def random(self):return 1.
@pytest.mark.parametrize('good',['coffee','tea','tobacco'])
def test_zero_source_flags_forward_reverse_and_origin_rejection(good):
    r=make();s=r.sims[good];s.contact_rng=Always();s.ownership_rng=Never()
    r.prepare_good(s)
    rows=r.contact_signal_diagnostics
    assert {v['reverse'] for v in rows}=={False,True}
    assert all(v['source_markers']==[True] and v['source_market_x']==[0.] and v['actual_delta']==28 for v in rows)
    assert s.x[1]==56 and s.x[0]==0 and s.fatigue[0]==1
    for kind in ('contact','ownership','event','source'):assert not s.inject(0,100,kind,{})
    assert s._push(0)!=s.price['push_rejected'] and s.edge_allowed(0,1) and s.edge_allowed(1,0)
    s.market_marker[0]=False;s.market_x[0]=99;r.contact_signal_diagnostics.clear();s.x[1]=0;r.prepare_good(s)
    assert r.contact_signal_diagnostics==[] # high raw x cannot replace a missing marker

def test_latch_threshold_cooling_owner_and_membership():
    r=make(False);s=r.sims['tea'];s.market_strength_month=None;s.market_x[1]=20.;s.market_fatigue[1]=.112
    s.snapshot_market_strength();assert s.market_marker[1] and s.market_x[1]==pytest.approx(20.)
    s.t+=1;s.market_x[1]=0;s.market_fatigue[1]=.9;s.snapshot_market_strength();assert s.market_marker[1] and s.market_fatigue[1]==.9
    r.state.owner[1]=r.state.owner[0];r.apply_state();assert s.market_marker.tolist()==[False,True,False]
    # Membership follows market ID, marker never follows the moving owner/node.
    s.origin_market_mask[0]=True;s.market_marker[0]=True;s.x[1]=12.;s.fatigue[1]=.4;r.state.market[1]=0;r.apply_state();assert s.x[1]==12 and s.fatigue[1]==.4
    r.state.market[1]=1;r.apply_state();assert not s.origin_node_mask[1] and s.fatigue[1]==.4 and s.market_marker[0]

@pytest.mark.parametrize('good',['coffee','tea','tobacco'])
def test_all_good_any_hot_no_donor_stacking_and_real_frontier(good):
    g,state=chain_world(5);cfg=unit_config('marker_gate_control');cfg['origin_markets']={}
    r=StructuralRun(g,Timeline(g,[state],kind='R',faith_groups={'sunni':'muslim'}),cfg,SPEC,end_month=4,mechanics_only=True);s=r.sims[good];s.open_wave();assert s.inject(0,28,'event',{})
    s.snapshot_market_strength();s.snapshot_any_hot_senders();p=s.local_terms(1,s.pp[1],1.,0)[0];one=s.any_hot_adjacency_input(1,p)
    assert s.inject(2,100,'event',{});s.snapshot_any_hot_senders();assert s.any_hot_adjacency_input(1,p)==one and one>0
    r.process_events=lambda month:None;r.prepare_good=lambda sim:None;r.run()
    assert s.x[1]>0 and len(s.calendar_service_audit)==4 and all(a==b for _,a,b in s.calendar_service_audit)
    if good!='coffee':assert s.coffee_hot_fatigue_multiplier==1.

def test_origin_survives_actual_scheduler_and_ordinary_ownership():
    r=make(months=12);s=r.sims['tea'];s.contact_rng=Always();s.ownership_rng=Always()
    # Ordinary hot source outside capital market remains an ownership source.
    r.state.owner[2]=0;s.inject(2,28,'event',{});s.ownership_source[0]=2;s.owned_hot_population[0]=1.;r.country_population[0]=2.
    # Origin receiver must reject ordinary ownership too.
    r.prepare_good(s);assert s.x[0]==0
    r.process_events=lambda month:None;r.run()
    for sim in r.sims.values():
        assert sim.x[0]==0 and sim.fatigue[0]==1 and sim.market_x[0]==0 and sim.market_fatigue[0]==1
        assert sim.market_hot_count[0]==0 and sim.market_strength[0]==0 and sim.market_marker[0]
        assert not sim.sender_snapshot[0]

def test_default_legacy_constructor_still_works():
    g,state=tiny_world();cfg=historical_config('obsession_spread080_full_20261115')
    r=StructuralRun(g,Timeline(g,[state],kind='R'),cfg,SPEC,end_month=2,mechanics_only=True);r.run()
    assert not any(s.market_tradition for s in r.sims.values())


def test_ordinary_ownership_and_snapshot_guard():
    r=make();s=r.sims['tea'];s.market_strength_month=None
    with pytest.raises(RuntimeError,match='snapshot'):r.prepare_good(s)
    s.snapshot_market_strength();r.disabled_rules.add('contact');r.state.owner[2]=1;s.inject(2,28,'event',{})
    s.x[1]=0;s.ownership_source[1]=2;s.owned_hot_population[1]=1.;r.country_population[1]=2.;s.ownership_rng=Always()
    r.prepare_good(s);assert s.x[1]==28 and s.x[0]==0


@pytest.mark.parametrize('good',['tea','tobacco'])
def test_constructor_starts_marker_sources_without_manual_open(good):
    g,state=tiny_world();cfg=unit_config('marker_gate_control');cfg['origin_markets']={good:['0']};cfg['fixed'].pop('contact_market_readers',None)
    r=StructuralRun(g,Timeline(g,[state],kind='R',faith_groups={'sunni':'muslim'}),cfg,SPEC,end_month=2,mechanics_only=True)
    for m in (0,1):r.state.markets[m]['merchants']={0:1.,1:1.}
    s=r.sims[good];s.contact_rng=Always();assert s.spreading
    r.process_events=lambda month:None;r.run()
    assert s.x[1]>0 and any(row['actual_delta']>0 for row in r.contact_signal_diagnostics if row['good']==good)

def test_cooled_ordinary_marker_still_supplies_real_contacts():
    r=make(False);s=r.sims['tea'];s.market_strength_month=None;s.market_x[0]=20.;s.market_fatigue[0]=.112;s.snapshot_market_strength();assert s.market_marker[0]
    s.market_x[0]=0.;s.market_fatigue[0]=.9;s.t+=1;s.snapshot_market_strength();s.contact_rng=Always();r.prepare_good(s)
    assert any(row['source_market_x']==[0.] and row['source_markers']==[True] and row['actual_delta']>0 for row in r.contact_signal_diagnostics)


def test_normal_marker_does_not_freeze_state_or_reject_inputs():
    r=make(False);s=r.sims['tea'];s.market_marker[1]=True;s.market_strength_month=None;s.market_x[1]=40.;s.market_fatigue[1]=.03
    s.snapshot_market_strength();assert s.market_marker[1] and s.market_x[1]!=40 and s.market_fatigue[1]>.03
    s.x[1]=0;assert s.inject(1,28,'event',{}) and s.x[1]==28


def test_reverse_destination_uses_marker_not_raw_heat():
    r=make();s=r.sims['tea'];s.contact_rng=Always();s.market_marker[1]=True;s.market_x[1]=0.;r.prepare_good(s)
    assert r.contact_signal_diagnostics and not any(row['reverse'] for row in r.contact_signal_diagnostics)
    r.contact_signal_diagnostics.clear();s.market_marker[1]=False;s.market_x[1]=99.;s.x[1]=99.;r.prepare_good(s)
    assert any(row['reverse'] and not row['target_marker'] for row in r.contact_signal_diagnostics)
