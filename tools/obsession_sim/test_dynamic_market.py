from .retained_history import historical_config, historical_operator_source
"""Independent excitable market state, frozen monthly output and old-mode compatibility."""
from copy import deepcopy
from pathlib import Path
import json
import numpy as np
import pytest
from .test_market_count import make
from .local_excitable import LocalExcitableSimulation
from .structural import RuleSimulation
ROOT=Path(__file__).resolve().parents[2]
PARENT='obsession_market_count_full_20261114_retry1'

def archived_class(file, name):
    source=historical_operator_source(PARENT,file)
    ns={'__name__':'tools.obsession_sim._checkpoint_dynamic_control','__package__':'tools.obsession_sim'}
    exec(compile(source,'<checkpoint raw operator>','exec'),ns)
    return ns[name]

def dynamic(months=8):
    return make('dynamic',months=months)

def test_neutral_market_matches_checkpoint_location_reaction_exactly():
    from .test_fatigue_affinity import trajectory
    old=archived_class('local_excitable.py','LocalExcitableSimulation').local_reaction
    expected=trajectory('dharmic',False,initial=28,months=1200,reaction=old)
    run,sim=dynamic();sim.market_x[:]=28
    got=[]
    for t in range(1200):
        sim.t=t;sim.snapshot_market_strength();got.append([sim.market_x[0],sim.market_fatigue[0]])
    np.testing.assert_array_equal(got,expected)

def trace(mode, archived=False):
    run,sim=make(mode,months=80)
    if archived:
        original=archived_class('local_excitable.py','LocalExcitableSimulation').local_reaction
        for s in run.sims.values():s.local_reaction=lambda s=s:original(s)
    for s in run.sims.values():s.open_wave();s.inject(0,28,'event',{})
    rows=[];observe=run.metrics.observe
    def record(t,r,d):
        observe(t,r,d);rows.append(np.concatenate([np.r_[s.x,s.fatigue,s.U] for s in r.sims.values()]))
    run.metrics.observe=record;run.run();assert len(rows)==80
    return rows

@pytest.mark.parametrize('mode',['legacy','count'])
def test_old_modes_bit_exact_to_checkpoint_operator(mode):
    np.testing.assert_array_equal(trace(mode),trace(mode,True))

def test_reaction_then_drive_units_and_frozen_output_no_same_month_feedback():
    run,s=dynamic();s.x[0]=20;s.snapshot_market_strength()
    assert s.market_x[0]==pytest.approx(.001) and s.market_fatigue[0]==0
    assert s.market_strength[0]==pytest.approx(run.config['params']['internal_rate']*.001)
    x=s.market_x.copy();f=s.market_fatigue.copy();u=s.U
    s.x[1]=100;s.snapshot_market_strength()
    np.testing.assert_array_equal(s.market_x,x);np.testing.assert_array_equal(s.market_fatigue,f);assert s.U==u
    s.t+=1;s.snapshot_market_strength();assert s.market_hot_count[0]==2
    assert 0<s.market_fatigue[0] and s.market_drive[0]==pytest.approx(.002)

def test_neutral_ignores_coffee_religion_policy_and_h_and_goods_are_independent():
    run,s=dynamic();s.x[0]=100;s.market_x[:]=28
    tea=run.sims['tea'];tea.x[0]=100;tea.market_x[:]=28
    run.multiplier=lambda *args: .2;run.preemption_load=lambda *args:100.
    s.snapshot_market_strength();tea.snapshot_market_strength()
    np.testing.assert_array_equal(s.market_x,tea.market_x);np.testing.assert_array_equal(s.market_fatigue,tea.market_fatigue)
    tea.x[:]=0;s.t+=1;tea.t+=1;s.snapshot_market_strength();tea.snapshot_market_strength()
    assert s.market_drive[0]>.0 and tea.market_drive[0]==0

def test_output_receiver_gates_and_no_mean_double_add():
    from .test_market_count import amount
    run,s=dynamic();s.x[0]=20;s.market_x[0]=20;s.snapshot_market_strength();s.shared_open_market[:]=100
    assert amount(s)==pytest.approx(s.market_strength[0]*2)
    assert s.shared_input_requires_write(1,0,.0001,.0001)
    run.state.owner[1]=-1;assert amount(s)==0
    run.state.owner[1]=0;s.zone_mask[1]=True;assert amount(s)==0
    s.zone_mask[1]=False;run.disabled_rules.add('market');assert amount(s)==0

def test_fatigue_retained_after_no_members_and_old_market_wake_ignored():
    run,s=dynamic();s.open_wave();s.market_x[:]=28
    s.snapshot_market_strength();f=s.market_fatigue.copy();run.state.market[:]=-1
    s.t+=1;s.snapshot_market_strength();assert np.all(s.market_hot_count==0);assert np.all(s.market_fatigue>=f)
    s.market_wake_until[:]=[100]*len(s.market_wake_until);s.refresh_aggregates();assert s.length==0

@pytest.mark.parametrize('saturation',[False,True])
def test_actual_drive_is_separate_from_offered_and_state_bounds(saturation):
    run,s=dynamic();s.x[:]=100
    if saturation:s.market_count_per_location=100.;s.market_x[:]=100
    s.snapshot_market_strength();assert np.all((s.market_x>=0)&(s.market_x<=100));assert np.all((s.market_fatigue>=0)&(s.market_fatigue<=1))
    if saturation:assert np.any(s.market_actual_drive<s.market_drive)

def test_two_layer_real_schedule_has_no_market_broadcast_and_cools_when_forcing_ends():
    run,s=dynamic(months=2000)
    # Closed two-layer loop: no external source after an initial market pulse.
    run.prepare_good=lambda sim:None;run.process_events=lambda t:None
    for sim in run.sims.values():sim.g.incoming=[()]*sim.n;sim.g.outgoing=[()]*sim.n
    s.open_wave();s.market_x[0]=80;s.U+=s._push(1)
    rows=[];observe=run.metrics.observe
    def record(t,r,d):
        observe(t,r,d);rows.append((float(s.x[1]),float(s.market_x[0]),float(s.market_fatigue[0]),4 in s._calendar_served))
    run.metrics.observe=record;run.run()
    assert len(rows)==2000 and rows[0][0]>0 and not any(r[3] for r in rows)
    assert all(rows[i+1][2]>=rows[i][2] for i in range(len(rows)-1))
    assert s.x[1]==s.market_x[0]==0


def test_tiny_reaction_cutoff_precedes_drive_and_accepted_drive_nonnegative():
    run,s=dynamic();s.market_x[:]=.000005;s.snapshot_market_strength()
    assert np.all(s.market_x==0) and np.all(s.market_actual_drive==0)
    s.t+=1;s.market_x[:]=.000005;s.x[0]=20;s.snapshot_market_strength()
    assert s.market_x[0]==pytest.approx(.001) and s.market_actual_drive[0]==pytest.approx(.001)


def test_large_market_real_closed_loop_retires_after_initial_hot_state():
    from .test_structural import chain_world,SPEC
    from .worlds import Timeline
    from .structural import StructuralRun
    graph,state=chain_world(337);config=deepcopy(historical_config(PARENT));config['fixed']['market_internal_mode']='dynamic'
    run=StructuralRun(graph,Timeline(graph,[state],kind='R',faith_groups={'sunni':'muslim'}),config,SPEC,end_month=2400,seed=0)
    run.prepare_good=lambda sim:None;run.process_events=lambda month:None
    for sim in run.sims.values():sim.g.incoming=[()]*sim.n;sim.g.outgoing=[()]*sim.n
    s=run.sims['coffee'];s.open_wave();s.x[:336]=28
    for v in range(336):s.U+=s._push(v)
    rows=[];observe=run.metrics.observe;last_f=s.fatigue.copy()
    def record(t,r,d):
        nonlocal last_f
        observe(t,r,d);assert np.all(s.fatigue>=last_f);last_f=s.fatigue.copy()
        rows.append((t,float(s.x.max()),float(s.market_x[0]),int(s.market_hot_count[0]),float(s.market_fatigue[0]),336 in s._calendar_served))
    run.metrics.observe=record;run.run()
    assert [r[0] for r in rows]==list(range(2400))
    assert max(r[3] for r in rows)==336 and max(r[2] for r in rows)>=20
    assert not any(r[5] for r in rows)
    assert all(rows[i+1][4]>=rows[i][4] for i in range(len(rows)-1))
    assert s.x.max()==s.market_x.max()==0 and s.market_hot_count.sum()==0
