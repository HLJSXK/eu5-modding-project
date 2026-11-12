import numpy as np
import pytest
from .test_local_excitable import make
from .local_excitable import LocalExcitableSimulation

def fixture(rule):
    run=make();run.config['fixed']['fatigue_rule']=rule;old=run.sims['coffee'];sim=LocalExcitableSimulation(old.g,old.P,'coffee',run);run.sims['coffee']=sim;return run,sim

@pytest.mark.parametrize('rule',['retain','accumulate'])
def test_zero_strength_freezes_same_f_and_input_wakes_it(rule):
    run,sim=fixture(rule);sim.x[:]=0;sim.fatigue[:]=.3;before=sim.fatigue.copy();sim.local_reaction();np.testing.assert_array_equal(sim.fatigue,before)
    sim.t=1;sim.open_wave();assert sim.inject(0,28,'event',{});sim.local_reaction();assert 0<sim.x[0]<28 and sim.fatigue[0]>=.3

def test_retained_update_non_decreasing_without_another_array():
    run,sim=fixture('retain');_,old=fixture('recovering');assert {k for k,v in vars(sim).items() if isinstance(v,np.ndarray)}=={k for k,v in vars(old).items() if isinstance(v,np.ndarray)}
    sim.x[:]=80
    for month in range(300):
        before=sim.fatigue.copy();sim.t=month;sim.local_reaction();assert np.all(sim.fatigue>=before)
    assert np.all((sim.fatigue>=0)&(sim.fatigue<=1))

def test_default_recovers_and_unknown_rule_rejected():
    run,sim=fixture('recovering');sim.x[:]=0;sim.fatigue[:]=.3;sim.local_reaction();assert np.all(sim.fatigue<.3)
    with pytest.raises(ValueError):fixture('invalid')


def test_readonly_monthly_hot_observer_preserves_retained_trajectory():
    from copy import deepcopy
    from .test_structural import chain_world,CONFIG,SPEC
    from .structural import StructuralRun
    from .worlds import Timeline
    trajectories=[];logs=[]
    for enabled in (False,True):
        g,state=chain_world();cfg=deepcopy(CONFIG);cfg['fixed'].update(local_excitable=True,local_excitable_h=.5,local_excitable_T=.06,local_excitable_eps=.002,fatigue_rule='retain',uniform_ebb=False,allow_wave_reopen=False,disable_wave_expiry=True,require_owned_transmission=True)
        run=StructuralRun(g,Timeline(g,[state]),cfg,SPEC,end_month=120,seed=4);run.sims['coffee'].open_wave();run.sims['coffee'].inject(0,28,'event',{})
        original=run.metrics.observe;trace=[]
        def observed(month,r,diagnostics):
            original(month,r,diagnostics)
            if enabled:
                hot=np.asarray(diagnostics[3]['coffee'])[[0,1,2]]>=20;np.packbits(hot,bitorder='little');np.rint(np.clip(diagnostics[3]['coffee'],0,100)*65535/100).astype('<u2')
            trace.append(np.concatenate([np.r_[r.sims[good].x,r.sims[good].fatigue] for good in ('coffee','tea','tobacco')]))
        run.metrics.observe=observed;run.run();trajectories.append(np.asarray(trace));logs.append(run.event_log)
    np.testing.assert_array_equal(*trajectories);assert logs[0]==logs[1]
