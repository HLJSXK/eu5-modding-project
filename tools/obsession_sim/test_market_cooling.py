from .retained_history import historical_config, historical_operator_source
"""Only market natural-negative cubic cooling changes;511e raw arithmetic is the control."""
from pathlib import Path
import json,sys,types
import numpy as np
import pytest
from .test_market_count import make
from .structural import RuleSimulation,StructuralRun
from .local_excitable import LocalExcitableSimulation,excitable_substep
from . import local_excitable as local_module
from .core import Simulation
ROOT=Path(__file__).resolve().parents[2];PARENT='obsession_market_half_contact_full_20261115'

def settings(c=.5):return dict(market_natural_cooling_scale=c,market_time_scale=.5,market_count_per_location=.005,market_output_curve='phase_late_blend',market_phase_gain=.2,market_cooling_coefficient=96.,market_cooling_delta_scale=.01)

@pytest.mark.parametrize('c',[-.1,1.1,float('inf'),float('nan')])
def test_invalid_natural_cooling(c):
    with pytest.raises(ValueError,match='cooling scale'):make('dynamic',fixed=settings(c))


def test_retired_T_knob_and_wrong_mode_rejected():
    with pytest.raises(ValueError,match='Retired'):make('dynamic',fixed={'market_excitable_T':.03})
    with pytest.raises(ValueError,match='dynamic'):make('count',fixed={'market_natural_cooling_scale':.5})


def test_same_state_only_negative_g_scales_fatigue_and_positive_growth_do_not():
    z=np.array([0.,.01,.03,.06,.09,.5,1.]);f=np.array([0.,.002,.002,.03,.7,.9,.1]);h=.5;heps=.000875;g=z*(1-z)*(z-.06)
    old=excitable_substep(z,f,h=h,heps=heps,T=.06,rule='retain');new=excitable_substep(z,f,h=h,heps=heps,T=.06,rule='retain',natural_cooling_scale=.5)
    np.testing.assert_array_equal(new[0],z+h*(np.maximum(g,0)+.5*np.minimum(g,0)-f*z))
    np.testing.assert_array_equal(new[1],old[1]);np.testing.assert_array_equal(new[0][g>=0],old[0][g>=0])
    assert np.all(new[0][g<0]>old[0][g<0])
    zero_f=np.zeros(3);x=np.array([.03,.06,.09]);y=excitable_substep(x,zero_f,h=h,heps=heps,T=.06,rule='retain',natural_cooling_scale=.5)[0]
    assert y[0]<x[0] and y[1]==x[1] and y[2]>x[2] # natural zero remains x6, not x3.


def test_market_uses_c_only_location_and_same_state_df_are_unchanged():
    a,sa=make('dynamic',fixed=settings());b,sb=make('dynamic',fixed=settings(1.))
    for s in (sa,sb):s.x[:]=[28,10,0,0,0,0];s.market_x[:]=3.;s.market_fatigue[:]=.002
    sa.snapshot_market_strength();sb.snapshot_market_strength();assert np.all(sa.market_x>sb.market_x);np.testing.assert_array_equal(sa.market_fatigue,sb.market_fatigue)
    assert a.config['fixed']['local_excitable_T']==b.config['fixed']['local_excitable_T']==.06
    for s in (sa,sb):s.snapshot_any_hot_senders();s.local_reaction()
    np.testing.assert_array_equal(sa.x,sb.x);np.testing.assert_array_equal(sa.fatigue,sb.fatigue)

@pytest.mark.parametrize('N',[0,1,5])
def test_constant_sparse_N_not_forced_hot(N):
    r,s=make('dynamic',fixed=settings());peak=0.
    for t in range(2000):
        s.t=t;s.x[:]=0;s.x[:N]=20;s.snapshot_market_strength();peak=max(peak,float(s.market_x[0]))
    assert peak<20
    if N==0:assert np.all(s.market_x==0) and np.all(s.market_fatigue==0)


def test_true_fifo_frontier_no_market_broadcast():
    r,s=make('dynamic',months=600,fixed=settings());r.prepare_good=lambda sim:None;r.process_events=lambda t:None
    for sim in r.sims.values():
        sim.g.incoming=[tuple(u for u in us if u!=4) if v!=4 else () for v,us in enumerate(sim.g.incoming)]
        sim.g.outgoing=[tuple(u for u in us if u!=4) if v!=4 else () for v,us in enumerate(sim.g.outgoing)]
    s.open_wave();s.inject(0,28,'event',{});rows=[];observe=r.metrics.observe
    def record(t,run,d):observe(t,run,d);rows.append((t,4 in s._calendar_served,float(s.market_x[0])))
    r.metrics.observe=record;r.run();assert [v[0] for v in rows]==list(range(600)) and s.t==600
    assert not any(v[1] for v in rows) and s.x[4]==0 and max(v[2] for v in rows)>0

@pytest.mark.parametrize('mode,curve,explicit',[('legacy','level',False),('count','level',False),('dynamic','level',False),('dynamic','phase_delta',False),('dynamic','phase_bounded',False),('dynamic','phase_late_blend',False),('dynamic','phase_late_blend',True)])
def test_default_and_unit_c_full_operators_exact_to511e_raw(mode,curve,explicit,monkeypatch):
    def module(file):
        m=types.ModuleType('tools.obsession_sim._cool_parent_'+file.replace('.','_'));m.__package__='tools.obsession_sim';monkeypatch.setitem(sys.modules,m.__name__,m);exec(compile(historical_operator_source(PARENT,file),'<511e raw control>','exec'),m.__dict__);return m
    oldrule=module('structural.py');oldlocal=module('local_excitable.py');oldcore=module('core.py')
    def trace():
        fixed={'market_output_curve':curve}
        if curve=='phase_late_blend':fixed.update(market_time_scale=.5,contact_market_readers={'coffee':'market_x','tea':'shared_market','tobacco':'market_x'})
        if explicit:fixed['market_natural_cooling_scale']=1.
        r,_=make(mode,months=80,fixed=fixed)
        for s in r.sims.values():s.open_wave();s.inject(0,28,'event',{});s.market_x[:]=28;s.market_fatigue[:]=[.02,.2]
        rows=[];months=[];observe=r.metrics.observe
        def record(t,run,d):observe(t,run,d);months.append(t);rows.append(np.concatenate([np.r_[s.x,s.fatigue,s.market_x,s.market_fatigue,s.market_strength,s.U,s.length,s.head] for s in run.sims.values()]))
        r.metrics.observe=record;r.run();assert months==list(range(80)) and all(s.t==80 for s in r.sims.values());return np.array(rows)
    expected=trace()
    with monkeypatch.context() as patch:
        for name in ('snapshot_market_strength','local_terms','shared_input_requires_write'):patch.setattr(RuleSimulation,name,getattr(oldrule.RuleSimulation,name))
        patch.setattr(StructuralRun,'prepare_good',oldrule.StructuralRun.prepare_good);patch.setattr(local_module,'excitable_substep',oldlocal.excitable_substep);patch.setattr(LocalExcitableSimulation,'local_reaction',oldlocal.LocalExcitableSimulation.local_reaction);patch.setattr(Simulation,'_serve',oldcore.Simulation._serve)
        np.testing.assert_array_equal(expected,trace())


@pytest.mark.parametrize('x', [5.,6.,12.,20.,70.])
def test_low_heat_fatigue_scales_only_new_positive_market_gain(x):
    control = settings(.2)
    control.update(market_time_scale=.2, market_positive_output='heat_level')
    _, baseline = make('dynamic',fixed=control)
    _, candidate = make('dynamic',fixed=dict(control,market_low_heat_fatigue_floor=.25))
    for sim in (baseline,candidate):
        sim.market_x[:] = x
        sim.market_fatigue[:] = [min(x/400.,.05),1.]
        sim.x[:] = [28,10,0,0,0,0]
        sim.snapshot_market_strength()
    np.testing.assert_array_equal(baseline.market_x,candidate.market_x)
    np.testing.assert_array_equal(baseline.market_native_cooling,candidate.market_native_cooling)
    np.testing.assert_array_equal(baseline.market_native_positive,candidate.market_native_positive)
    old_fatigue = min(x/400.,.05)
    z = np.clip((x-6.)/14.,0.,1.)
    scale = .25+.75*z*z*(3.-2.*z)
    assert candidate.market_fatigue[0] == pytest.approx(old_fatigue+scale*(baseline.market_fatigue[0]-old_fatigue))
    assert baseline.market_fatigue[1] == candidate.market_fatigue[1] == 1.
    if x >= 20.:
        np.testing.assert_array_equal(baseline.market_fatigue,candidate.market_fatigue)
    for sim in (baseline,candidate):
        sim.snapshot_any_hot_senders()
        sim.local_reaction()
    np.testing.assert_array_equal(baseline.x,candidate.x)
    np.testing.assert_array_equal(baseline.fatigue,candidate.fatigue)


@pytest.mark.parametrize('floor',[False,0.,-1.,1.01,float('nan')])
def test_low_heat_fatigue_rejects_invalid_floor(floor):
    with pytest.raises(ValueError,match='fatigue floor'):
        make('dynamic',fixed={'market_low_heat_fatigue_floor':floor})


def test_low_heat_fatigue_requires_dynamic_market():
    with pytest.raises(ValueError,match='dynamic market thresholds'):
        make('count',fixed={'market_low_heat_fatigue_floor':.25})
