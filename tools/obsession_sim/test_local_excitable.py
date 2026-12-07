"""Calendar reaction contract; no global fitting or world runs."""
import numpy as np
import pytest
from .test_structural import uniform_world,SPEC,Timeline,StructuralRun

def make(h=.5):
    g,s,c=uniform_world(wave_months=1200)
    c['fixed'].update(local_excitable=True,local_excitable_h=h,local_excitable_T=.2,local_excitable_eps=.002,diagnostic_reaction_overrun=True,uniform_ebb=False,allow_wave_reopen=False,disable_wave_expiry=True)
    return StructuralRun(g,Timeline(g,[s]),c,SPEC,end_month=1)

def test_default_off_and_clock_replaced_only_for_experiment():
    r=make();assert not r.sims['coffee'].clock
    g,s,c=uniform_world();old=StructuralRun(g,Timeline(g,[s]),c,SPEC,end_month=1)
    assert old.sims['coffee'].clock and not hasattr(old.sims['coffee'],'fatigue')

def test_once_month_microchanges_and_fatigue_only():
    r=make();sim=r.sims['coffee'];sim.x[:]=0;sim.x[0]=.001;sim.fatigue[1]=.1
    sim.local_reaction();assert 0<sim.x[0]<.001 and sim.fatigue[1]<.1
    assert sim.reaction_month_U>0 and sim.reaction_passes==1
    with pytest.raises(RuntimeError):sim.local_reaction()

def test_customs_constant_and_reject_inputs():
    r=make();sim=r.sims['tea'];before={v:sim.x[v] for v in sim.zones}
    sim.local_reaction();assert all(sim.x[v]==x for v,x in before.items())
    if before:assert not sim.inject(next(iter(before)),7,'contact',{})

def test_no_clock_rejection_and_external_retention_one():
    r=make();sim=r.sims['coffee'];sim.t=0;sim.open_wave();sim.decaying[:]=[True]*sim.ng
    assert sim.inject(0,7,'event',{})
    _,retention,_=sim.local_terms(0,sim.P.p,sim.P.rho,sim.x[0]);assert retention==1

def test_half_step_preserves_domain_at_max_affinity():
    for h in (.5,.1):
        r=make(h);sim=r.sims['coffee'];sim.x[:]=85.
        for t in range(250):sim.t=t;sim.local_reaction()
        assert np.all((sim.x>=0)&(sim.x<=100)) and np.all(np.isfinite(sim.fatigue))

def test_diagnostic_cost_is_not_removed_from_ledger():
    r=make();r.run();sim=r.sims['coffee'];assert sim.reaction_passes==1
    assert r.ledger[0]>=sum(s.reaction_month_U for s in r.sims.values())


def test_live_micro_fatigue_accumulates_and_neighbors_wake_without_delta():
    r=make();s=r.sims['coffee'];s.t=0;s.open_wave();s.x[:]=0;s.x[0]=.001
    s.local_reaction();first=s.fatigue[0]
    assert 0<first<s.P.eps
    s.t=1;s.local_reaction();assert s.fatigue[0]>first
    assert s.length>=1+len(s.g.outgoing[0])

def test_fatigue_export_last_frame_and_holdout_mask():
    import base64
    from .export import mask_holdout_playback
    r=make();s=r.sims['coffee'];s.fatigue[:]=.5;s.frames=[(5999,'a'*s.n)]
    rows=s.fatigue_payload();assert rows[-1]['month']==5999
    payload={'frames':[],'fatigue_frames':rows,'structural':{}}
    mask_holdout_playback(payload,[0])
    assert base64.b64decode(rows[-1]['values_b64'])[0]==0


def rate_fixture(beta=None,h=.5):
    r=make(h)
    if beta is not None:r.config['fixed']['local_rate_beta']=beta
    original=r.sims['coffee']
    from .local_excitable import LocalExcitableSimulation
    s=LocalExcitableSimulation(original.g,original.P,'coffee',r);r.sims['coffee']=s
    s.x[:]=0
    return r,s

def test_rate_beta_zero_is_identical_to_absent_in_state_and_U():
    _,a=rate_fixture();_,b=rate_fixture(0)
    a.x[0]=b.x[0]=60;a.fatigue[0]=b.fatigue[0]=.1
    a.local_reaction();b.local_reaction()
    assert np.array_equal(a.x,b.x) and np.array_equal(a.fatigue,b.fatigue)
    assert a.reaction_month_U==b.reaction_month_U

def test_rate_below_threshold_unchanged_but_cost_counted():
    _,a=rate_fixture(0);_,b=rate_fixture(2)
    a.x[0]=b.x[0]=10;a.fatigue[0]=b.fatigue[0]=.01
    a.local_reaction();b.local_reaction()
    assert np.array_equal(a.x,b.x) and np.array_equal(a.fatigue,b.fatigue)
    assert b.reaction_month_U-a.reaction_month_U==2*(8+1)

def test_rate_uses_same_old_z_for_both_substep_derivatives():
    _,s=rate_fixture(2);s.x[0]=60;s.fatigue[0]=.1
    z=.6;f=.1
    for _ in range(2):
        rate=1/(1+2*max(0,(z-.2)/.8));dz=z*(1-z)*(z-.2)-f*z
        z,f=z+.5*dz*rate,f+.5*.002*(z-f)*rate
    s.local_reaction()
    assert s.x[0]==pytest.approx(z*100,abs=1e-12)
    assert s.fatigue[0]==pytest.approx(f,abs=1e-12)

def test_rate_does_not_scale_external_terms_or_injection():
    _,a=rate_fixture(0);_,b=rate_fixture(2)
    for s in (a,b):s.t=0;s.open_wave();s.x[0]=0
    assert a.local_terms(0,a.P.p,a.P.rho,0)==b.local_terms(0,b.P.p,b.P.rho,0)
    assert a.inject(0,28,'event',{}) and b.inject(0,28,'event',{})
    assert a.x[0]==b.x[0]==28

def test_rate_pulse_peak_converges_and_delays_peak():
    output=[]
    for beta,h in [(0,.1),(2,.5),(2,.1)]:
        _,s=rate_fixture(beta,h);s.x[0]=28;peak=28;pt=0
        for t in range(500):
            s.t=t;s.local_reaction()
            if s.x[0]>peak:peak=float(s.x[0]);pt=t+1
        output.append((peak,pt))
    assert abs(output[1][0]-output[2][0])<.5
    assert abs(output[0][0]-output[2][0])<.5
    assert output[2][1]>output[0][1]
