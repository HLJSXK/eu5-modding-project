from .retained_history import unit_config, history_input
from .retained_history import historical_config, historical_operator_source
"""Late peak envelope proof, old C96 compatibility, finite actual bridge and observer purity."""
from pathlib import Path
import json
import numpy as np
import pytest
from .test_market_count import make
from .test_bounded_market import bounded
ROOT=Path(__file__).resolve().parents[2];PARENT='obsession_market_calibration_full_20261114'

def late():return make('dynamic',fixed=dict(market_count_per_location=.003,market_output_curve='phase_late_blend',market_phase_gain=.2,market_cooling_coefficient=96.,market_cooling_delta_scale=.01))
def envelope(z):
    e0=96*z*z*(1-z);L=29524.5*z**4*(1-z)**8;t=np.clip((z-.2)/.1,0,1);w=t*t*(3-2*t)
    return (1-w)*np.minimum(e0,L)+w*L

def test_global_peak_low_protection_quiet_and_continuity():
    z=np.unique(np.r_[np.linspace(0,1,100001),1/3,.2,.3]);E=envelope(z);old=96*z*z*(1-z)
    assert np.all(E>=0) and np.all(E<=128/9+1e-12)
    assert np.all(E[z<=.2]<=old[z<=.2]+1e-12)
    assert envelope(np.array([1/3]))[0]==pytest.approx(128/9)
    assert E[0]==E[-1]==0 and np.max(E)*1e-12/.01<1e-8
    for boundary in [.2,.3]:assert abs(envelope(np.array([boundary-1e-9]))[0]-envelope(np.array([boundary+1e-9]))[0])<1e-5

@pytest.mark.parametrize('initial',[.001,1.,10.,20.,50.,80.,100.])
def test_production_curve_exact_with_gates(initial):
    run,s=late();s.market_x[:]=initial;s.market_fatigue[:]=.5;s.snapshot_market_strength();z=s.market_x/100.;d=s.market_delta
    np.testing.assert_array_equal(s.market_strength,.2*np.maximum(d,0)-envelope(z)*np.minimum(1,np.maximum(-d,0)/.01))
    assert s.shared_input_requires_write(1,1,.999,-.001)
    s.x[:]=0;s.market_x[:]=0;s.t+=1;s.snapshot_market_strength();assert np.all(s.market_strength==0)

def test_old_C96_snapshot_precise_to_real_badaa_archive():
    source=historical_operator_source(PARENT,'structural.py');ns={'__name__':'tools.obsession_sim._before_late','__package__':'tools.obsession_sim'};exec(compile(source,'<badaa old C96>','exec'),ns);old=ns['RuleSimulation'].snapshot_market_strength
    _,a=bounded();_,b=bounded()
    for t in range(1000):
        for s in (a,b):s.t=t;s.x[:]=28 if t<400 else 0
        a.snapshot_market_strength();old(b)
        for key in ('market_x','market_fatigue','market_strength'):np.testing.assert_array_equal(getattr(a,key),getattr(b,key))
        assert a.U==b.U



def test_nonzero_bridge_observer_keeps_native_state_U_FIFO_RNG_exact():
    """Synthetic named chain verifies the observer, not a historical route."""
    from copy import deepcopy
    from .test_structural import chain_world,SPEC
    from .test_adjacency_boundary_world import state,same_state
    from .structural import StructuralRun
    from .worlds import Timeline
    from .bridge_observer import BridgeObserver,NAMES
    config=unit_config('j1517_s1_control')
    config['origin_markets']={};results=[];probe=None
    for enabled in (False,True):
        graph,snapshot=chain_world(len(NAMES));rename=dict(zip(graph.names,NAMES));graph.names=list(NAMES)
        snapshot['locations']={rename[k]:v for k,v in snapshot['locations'].items()}
        snapshot['countries']['A']['capital']=NAMES[0];snapshot['markets']['m']['center']=NAMES[0]
        run=StructuralRun(graph,Timeline(graph,[snapshot],kind='R',faith_groups={'sunni':'muslim'}),deepcopy(config),SPEC,end_month=120,mechanics_only=True)
        sim=run.sims['coffee'];sim.open_wave();assert sim.inject(0,28.,'event',{'fixture_only':True});sim.market_x[0]=28.
        if enabled:probe=BridgeObserver(run,graph,120)
        run.run();assert all(s.reaction_passes==120 for s in run.sims.values());results.append(state(run))
    same_state(*results)
    assert probe is not None and np.any(probe.a['served'])
    assert np.any(probe.a['adj_offer']>0) and np.any(probe.a['market_offer']>0)
    assert np.any(probe.a['x_post_reaction']!=probe.a['x_pre_reaction'])
