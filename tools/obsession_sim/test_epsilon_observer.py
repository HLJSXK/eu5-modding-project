from copy import deepcopy
import numpy as np
from .epsilon_experiment import scope_sample

def test_scope_sample_is_exact_and_does_not_mutate_inputs():
    x=np.array([20.,19.999,0.]);w=np.array([1.,8.,1.]);a=x.copy();b=w.copy();hot,attained,total,met=scope_sample(x,w)
    assert hot.tolist()==[True,False,False] and attained==1 and total==10 and not met
    np.testing.assert_array_equal(x,a);np.testing.assert_array_equal(w,b)

def test_monthly_scope_observer_does_not_change_calendar_trajectory():
    from .test_structural import chain_world,CONFIG,SPEC
    from .structural import StructuralRun
    from .worlds import Timeline
    trajectories=[];arrivals=[]
    for enabled in (False,True):
        g,state=chain_world();cfg=deepcopy(CONFIG);cfg['fixed'].update(local_excitable=True,local_excitable_h=.5,local_excitable_T=.06,local_excitable_eps=.00175,fatigue_rule='retain',uniform_ebb=False,allow_wave_reopen=False,disable_wave_expiry=True,require_owned_transmission=True);cfg['params']['p']=.00375
        run=StructuralRun(g,Timeline(g,[state]),cfg,SPEC,end_month=120,seed=0);run.sims['coffee'].open_wave();run.sims['coffee'].inject(0,28,'event',{});original=run.metrics.observe;trace=[]
        def observed(month,r,diagnostics):
            original(month,r,diagnostics)
            if enabled:
                hot,a,total,met=scope_sample(diagnostics[3]['coffee'],r.state.population);np.packbits(hot,bitorder='little')
            trace.append(np.concatenate([np.r_[r.sims[k].x,r.sims[k].fatigue] for k in ('coffee','tea','tobacco')]))
        run.metrics.observe=observed;run.run();trajectories.append(np.asarray(trace));arrivals.append(run.metrics.arrivals)
    np.testing.assert_array_equal(*trajectories);assert arrivals[0]==arrivals[1]
