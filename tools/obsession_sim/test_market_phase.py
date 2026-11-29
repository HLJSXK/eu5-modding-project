from .retained_history import historical_config, historical_operator_source
"""Signed market-phase output changes only drive/output curves and normal writes."""
from pathlib import Path
from copy import deepcopy
import json
import numpy as np
import pytest
from .test_market_count import make, amount
from .test_dynamic_market import archived_class
from .structural import RuleSimulation
ROOT=Path(__file__).resolve().parents[2]
PARENT='obsession_market_dynamic_full_20261114'

def phase():
    return make('dynamic',fixed={'market_count_per_location':.01,'market_output_curve':'phase_delta','market_phase_gain':.20})

def test_curve_exact_delta_and_platform_cold_stop():
    run,s=phase();s.x[0]=20;s.snapshot_market_strength()
    assert s.market_x[0]==pytest.approx(.01) and s.market_strength[0]==pytest.approx(.002)
    first=s.market_x.copy();s.t+=1;s.x[:]=0;s.snapshot_market_strength()
    np.testing.assert_array_equal(s.market_strength,.20*(s.market_x-first));assert s.market_strength[0]<0
    s.market_x[:]=0;s.t+=1;s.snapshot_market_strength();assert np.all(s.market_strength==0)
    old=s.market_x.copy();s.snapshot_market_strength();np.testing.assert_array_equal(s.market_x,old)

def test_negative_offer_never_enters_positive_evidence():
    run,s=phase();s.open_wave();s.market_x[:]=28;s.market_fatigue[:]=.5;s.snapshot_market_strength();assert amount(s)<0
    assert not run.inputs_this_month and not s.internal_logged
    s.market_strength[:]=.01;assert amount(s)>0
    assert len(run.inputs_this_month)==1 and run.inputs_this_month[0]['type']=='market'

@pytest.mark.parametrize('sign',[-1,1])
@pytest.mark.parametrize('gate',['unowned','zone','nomarket','disabled','policy'])
def test_receiver_signs_have_same_gates(sign,gate):
    run,s=phase();s.snapshot_market_strength();s.market_strength[:]=sign*.1
    if gate=='unowned':run.state.owner[1]=-1
    elif gate=='zone':s.zone_mask[1]=True
    elif gate=='nomarket':run.state.market[1]=-1
    elif gate=='disabled':run.disabled_rules.add('market')
    else:run.multiplier=lambda *args:0.
    assert amount(s)==0

def serve_fixture(initial,offered):
    run,s=phase();s.open_wave();s.x[1]=initial;s.snapshot_market_strength();s.market_strength[:]=offered/2
    s.g.incoming=[()]*s.n;s.g.outgoing=[()]*s.n;s.snapshot_any_hot_senders();s.U+=s._push(1)
    s._serve(s.t)
    return run,s

@pytest.mark.parametrize('initial,offered,expected',[(1.,-.001,.999),(.0001,-.001,0.),(99.999,.01,100.),(1.,0.,1.)])
def test_signed_subdelta_and_zero_hundred_clip(initial,offered,expected):
    run,s=serve_fixture(initial,offered);assert s.x[1]==pytest.approx(expected)
    assert s.x[4]==0 and not s.inq[4] if hasattr(s,'inq') else s.x[4]==0
    if offered<0:assert not run.inputs_this_month

def test_no_negative_subdelta_hook_in_old_modes():
    for mode in ('legacy','count','dynamic'):
        run,s=make(mode);assert not s.shared_input_requires_write(1,1,.999,-.001)
    run,s=phase();assert s.shared_input_requires_write(1,1,.999,-.001)
    assert not s.shared_input_requires_write(1,1,1,-.001)

def test_old_dynamic_snapshot_exact_to_archived50c_operator():
    bundle=historical_operator_source(PARENT,'structural.py')
    ns={'__name__':'tools.obsession_sim._archive_phase','__package__':'tools.obsession_sim'};exec(compile(bundle,'<real dynamic archive>','exec'),ns)
    old=ns['RuleSimulation'].snapshot_market_strength
    _,a=make('dynamic');_,b=make('dynamic')
    for t in range(1000):
        for s in (a,b):s.t=t;s.x[:]=28 if t<400 else 0
        a.snapshot_market_strength();old(b)
        for key in ('market_x','market_fatigue','market_strength','market_hot_count'):
            np.testing.assert_array_equal(getattr(a,key),getattr(b,key))
        assert a.U==b.U


def test_negative_and_positive_channels_sum_before_clip():
    run,s=phase();s.open_wave();s.x[1]=1.;s.snapshot_market_strength();s.market_strength[:]=-2./2
    s.g.incoming=[()]*s.n;s.g.outgoing=[()]*s.n;s.sources={1:3.};s.snapshot_any_hot_senders();s.U+=s._push(1)
    s._serve(s.t)
    assert s.x[1]==pytest.approx(2.)  # 1-2+3, not floor(1-2)+3.
    assert not run.inputs_this_month


@pytest.mark.parametrize('mode',['legacy','count','dynamic'])
def test_complete_old_modes_match_independent50c_structural_and_core(mode,monkeypatch):
    from .core import Simulation
    from .local_excitable import LocalExcitableSimulation
    def cls(file,name):
        source=historical_operator_source(PARENT,file)
        import sys,types
        module=types.ModuleType('tools.obsession_sim._old_phase_trace_'+file.replace('.','_'));module.__package__='tools.obsession_sim';sys.modules[module.__name__]=module
        exec(compile(source,'<50c independent complete trace>','exec'),module.__dict__);return getattr(module,name)
    old_rule=cls('structural.py','RuleSimulation');old_local=cls('local_excitable.py','LocalExcitableSimulation');old_core=cls('core.py','Simulation')
    def record():
        run,s=make(mode,months=80)
        for sim in run.sims.values():sim.open_wave();sim.inject(0,28,'event',{})
        rows=[];observe=run.metrics.observe
        def observe_month(t,r,d):
            observe(t,r,d);rows.append(np.concatenate([np.r_[sim.x,sim.fatigue,sim.market_x,sim.market_fatigue,sim.market_strength,sim.U,sim.length,sim.head] for sim in r.sims.values()]))
        run.metrics.observe=observe_month;run.run();assert len(rows)==80
        return np.array(rows)
    current=record()
    with monkeypatch.context() as patch:
        for method in ('snapshot_market_strength','local_terms','shared_input_requires_write'):patch.setattr(RuleSimulation,method,getattr(old_rule,method))
        patch.setattr(LocalExcitableSimulation,'local_reaction',old_local.local_reaction)
        patch.setattr(Simulation,'_serve',old_core._serve)
        np.testing.assert_array_equal(current,record())
