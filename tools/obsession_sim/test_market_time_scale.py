from .retained_history import historical_config, historical_operator_source
"""Independent market time: old raw-archive regression and calendar/internal units."""
from pathlib import Path
import json
import sys
import types
import numpy as np
import pytest
from .test_market_count import make
from .test_late_market import envelope
from .local_excitable import excitable_substep
from .structural import RuleSimulation

ROOT=Path(__file__).resolve().parents[2]
PARENT='obsession_market_drive005_full_20261114'


def half(**extra):
    fixed=dict(market_time_scale=.5,market_count_per_location=.005,
               market_output_curve='phase_late_blend',market_phase_gain=.2,
               market_cooling_coefficient=96.,market_cooling_delta_scale=.01)
    fixed.update(extra)
    return make('dynamic',fixed=fixed)


@pytest.mark.parametrize('scale',[0.,-1.,float('inf'),float('nan')])
def test_invalid_market_time_rejected(scale):
    with pytest.raises(ValueError,match='time scale'):half(market_time_scale=scale)


def test_non_dynamic_time_rejected():
    with pytest.raises(ValueError,match='requires dynamic'):make('count',fixed={'market_time_scale':.5})


@pytest.mark.parametrize('initial,fatigue',[(0.,0.),(28.,0.),(90.,.2),(.01,.1)])
def test_half_one_real_substep_then_half_drive_and_signed_output(initial,fatigue):
    run,s=half();s.x[:]=[20,0,20,0,0,20];s.market_x[:]=initial;s.market_fatigue[:]=fatigue
    previous=s.market_x.copy()
    z,f,_=excitable_substep(previous/100.,s.market_fatigue.copy(),h=.5,
                          heps=.5*run.config['fixed']['local_excitable_eps'],
                          T=run.config['fixed']['local_excitable_T'],rule='retain')
    reaction=z*100.;reaction[reaction<s.P.eps]=0.
    D=.5*.005*np.array([2,1]);expected=np.minimum(100.,reaction+D);expected[expected<s.P.eps]=0.
    s.snapshot_market_strength()
    np.testing.assert_array_equal(s.market_drive,D)
    np.testing.assert_array_equal(s.market_x,expected);np.testing.assert_array_equal(s.market_fatigue,f)
    delta=expected-previous;q=np.minimum(1.,np.maximum(-delta/.5,0.)/.01)
    np.testing.assert_array_equal(s.market_strength,.2*np.maximum(delta,0.)-.5*envelope(expected/100.)*q)
    # The positive dose follows actual delta, without a second .5 factor.
    assert np.all(s.market_strength[delta>0]==.2*delta[delta>0])
    before=(s.market_x.copy(),s.market_fatigue.copy(),s.U,s.length,s.head)
    s.snapshot_market_strength()
    np.testing.assert_array_equal(before[0],s.market_x);np.testing.assert_array_equal(before[1],s.market_fatigue)
    assert before[2:]==(s.U,s.length,s.head)


def test_two_half_steps_equal_one_original_reaction_month_when_undriven():
    _,slow=half();_,fast=half(market_time_scale=1.)
    for s in (slow,fast):s.market_x[:]=[28.,90.];s.market_fatigue[:]=[.1,.2]
    fast.snapshot_market_strength();slow.snapshot_market_strength();slow.t+=1;slow.snapshot_market_strength()
    np.testing.assert_array_equal(slow.market_x,fast.market_x)
    np.testing.assert_array_equal(slow.market_fatigue,fast.market_fatigue)
    # This is the exact undriven/no-cutoff case; driven monthly kicks need not commute.


@pytest.mark.parametrize('mode,curve',[('legacy','level'),('count','level'),('dynamic','level'),
    ('dynamic','phase_delta'),('dynamic','phase_bounded'),('dynamic','phase_late_blend')])
def test_default_full_trajectory_exact_against_raw_D005_archive(mode,curve,monkeypatch):
    source=historical_operator_source(PARENT,'structural.py')
    module=types.ModuleType('tools.obsession_sim._time_parent');module.__package__='tools.obsession_sim';monkeypatch.setitem(sys.modules,module.__name__,module)
    exec(compile(source,'<D005 archived snapshot>','exec'),module.__dict__)
    def trajectory():
        run,_=make(mode,months=80,fixed={'market_output_curve':curve,'market_count_per_location':.005})
        for s in run.sims.values():s.open_wave();s.inject(0,28,'event',{})
        rows=[];months=[];observe=run.metrics.observe
        def record(t,r,d):
            months.append(t);observe(t,r,d);rows.append(np.concatenate([np.r_[s.x,s.fatigue,s.market_x,s.market_fatigue,s.market_strength,s.U,s.length,s.head] for s in r.sims.values()]))
        run.metrics.observe=record;run.run()
        assert months==list(range(80)) and all(s.t==80 for s in run.sims.values())
        return np.array(rows)
    current=trajectory()
    monkeypatch.setattr(RuleSimulation,'snapshot_market_strength',module.RuleSimulation.snapshot_market_strength)
    np.testing.assert_array_equal(current,trajectory())
