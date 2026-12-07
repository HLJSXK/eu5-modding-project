from .retained_history import historical_config, historical_operator_source
"""Single bounded cooling curve: values, quiet states, real queues and old phase compatibility."""
from pathlib import Path
import json
import numpy as np
import pytest
from .test_market_count import make,amount
from .test_market_phase import phase
ROOT=Path(__file__).resolve().parents[2]
PARENT='obsession_market_phase_full_20261114'

def bounded():
    return make('dynamic',fixed=dict(market_count_per_location=.003,market_output_curve='phase_bounded',market_phase_gain=.2,market_cooling_coefficient=96.,market_cooling_delta_scale=.01))

def test_bounded_formula_and_no_platform_or_cold_penalty():
    run,s=bounded();s.x[0]=20;s.snapshot_market_strength();assert s.market_strength[0]==pytest.approx(.0006)
    previous=s.market_x.copy();s.market_x[:]=28;s.market_fatigue[:]=.5;s.t+=1;previous=s.market_x.copy();s.snapshot_market_strength()
    z=s.market_x/100.;d=s.market_x-previous;np.testing.assert_array_equal(s.market_strength,.2*np.maximum(d,0)-96*z*z*(1-z)*np.minimum(1,np.maximum(-d,0)/.01))
    assert np.all(s.market_strength<=0) and s.market_strength.min()>=-96*4/27
    s.market_x[:]=0;s.x[:]=0;s.t+=1;s.snapshot_market_strength();assert np.all(s.market_strength==0)
    saved=s.market_strength.copy();u=s.U;s.snapshot_market_strength();np.testing.assert_array_equal(s.market_strength,saved);assert s.U==u

def test_cooling_speed_zero_limit_and_low_state_envelope():
    z=np.array([0.,.001,.05,.5,2/3,1.]);d=-1e-12
    I=-96*z*z*(1-z)*min(1,-d/.01)
    assert np.max(np.abs(I))<1e-8 and I[0]==I[-1]==0
    full=-96*z*z*(1-z);assert abs(full[1])<abs(full[2])<abs(full[3])

def test_negative_bounded_never_positive_evidence_and_same_receiver_gates():
    run,s=bounded();s.market_x[:]=28;s.market_fatigue[:]=.5;s.snapshot_market_strength();assert amount(s)<0
    assert not run.inputs_this_month and not s.internal_logged
    run.state.owner[1]=-1;assert amount(s)==0
    run.state.owner[1]=0;s.zone_mask[1]=True;assert amount(s)==0

def test_old_signed_snapshot_exact_to_real18c_archive():
    source=historical_operator_source(PARENT,'structural.py');ns={'__name__':'tools.obsession_sim._before_bounded','__package__':'tools.obsession_sim'};exec(compile(source,'<18c archived signed snapshot>','exec'),ns);old=ns['RuleSimulation'].snapshot_market_strength
    _,a=phase();_,b=phase()
    for t in range(1000):
        for s in (a,b):s.t=t;s.x[:]=28 if t<400 else 0
        a.snapshot_market_strength();old(b)
        for key in ('market_x','market_fatigue','market_delta','market_strength'):np.testing.assert_array_equal(getattr(a,key),getattr(b,key))
        assert a.U==b.U


def test_low_declining_market_does_not_permanently_lock_fresh_neighbor():
    run,s=bounded();run.end=900;
    for sim in run.sims.values():sim.P.max_months=900
    run.prepare_good=lambda sim:sim.inject(0,28,'event',{}) if sim is s else None;run.process_events=lambda t:None
    s.open_wave();s.inject(0,28,'event',{});snapshot=s.snapshot_market_strength
    def forced_tail():
        snapshot();x=max(0.,5.-s.t/48.);prev=max(0.,5.-(s.t-1)/48.);d=x-prev if s.t else -1/48.;z=x/100.;s.market_strength[:]=.2*max(d,0)-96*z*z*(1-z)*min(1,max(-d,0)/.01)
    s.snapshot_market_strength=forced_tail;rows=[];observe=run.metrics.observe
    def record(t,r,d):observe(t,r,d);rows.append(float(s.x[1]))
    run.metrics.observe=record;run.run();assert len(rows)==900 and max(rows[240:])>=20


def test_old_phase_full80_exact_to18c_archive(monkeypatch):
    import sys,types
    from .core import Simulation
    from .local_excitable import LocalExcitableSimulation
    from .structural import RuleSimulation
    def cls(file,name):
        src=historical_operator_source(PARENT,file);module=types.ModuleType('tools.obsession_sim._precal_'+file.replace('.','_'));module.__package__='tools.obsession_sim';sys.modules[module.__name__]=module;exec(compile(src,'<18c complete old phase>','exec'),module.__dict__);return getattr(module,name)
    oldrule=cls('structural.py','RuleSimulation');oldcore=cls('core.py','Simulation');oldlocal=cls('local_excitable.py','LocalExcitableSimulation')
    def trace():
        run,s=make('dynamic',months=80,fixed=dict(market_count_per_location=.01,market_output_curve='phase_delta',market_phase_gain=.2))
        for sim in run.sims.values():sim.open_wave();sim.inject(0,28,'event',{});sim.market_x[:]=28;sim.market_fatigue[:]=.5
        rows=[];observe=run.metrics.observe
        def record(t,r,d):observe(t,r,d);rows.append(np.concatenate([np.r_[sim.x,sim.fatigue,sim.market_x,sim.market_fatigue,sim.market_strength,sim.U,sim.length] for sim in r.sims.values()]))
        run.metrics.observe=record;run.run();assert len(rows)==80;return np.array(rows)
    now=trace()
    with monkeypatch.context() as patch:
        for name in ('snapshot_market_strength','local_terms','shared_input_requires_write'):patch.setattr(RuleSimulation,name,getattr(oldrule,name))
        patch.setattr(Simulation,'_serve',oldcore._serve);patch.setattr(LocalExcitableSimulation,'local_reaction',oldlocal.local_reaction)
        np.testing.assert_array_equal(now,trace())

@pytest.mark.parametrize('cohort_size',[3,11,31])
def test_native_cold_cohort_warms_and_cools_without_market_broadcast(cohort_size):
    """Explicit synthetic star; no old city/raw-N trajectory is substituted."""
    from copy import deepcopy
    from .test_structural import chain_world,SPEC
    from .graph import from_adjacency
    from .structural import StructuralRun
    from .worlds import Timeline
    template,snapshot=chain_world(cohort_size+2)
    graph=from_adjacency([tuple(range(1,cohort_size+1))]+[(0,)]*cohort_size+[()],
        names=template.names,owner=template.owner,group_names=template.group_names,attrs=template.attrs)
    snapshot['markets']['donor']=dict(center='n0',merchants={})
    snapshot['locations']['n0']['market']='donor';snapshot['markets']['m']['center']='n1'
    config=historical_config(PARENT);config['disabled_rules']=['contact','ownership']
    config['fixed'].update(market_internal_mode='dynamic',market_count_per_location=.003,
        market_output_curve='phase_bounded',market_phase_gain=.2,
        market_cooling_coefficient=96.,market_cooling_delta_scale=.01)
    run=StructuralRun(graph,Timeline(graph,[snapshot],kind='R',faith_groups={'sunni':'muslim'}),config,SPEC,end_month=2400,seed=0)
    sim=run.sims['coffee'];sim.open_wave();assert sim.inject(0,28.,'event',{'fixture_only':True})
    rows=[];observe=run.metrics.observe
    def record(month,r,diagnostics):
        observe(month,r,diagnostics)
        rows.append((float(np.mean(sim.x[1:cohort_size+1]>=20)),sim.x.copy(),sim.fatigue.copy(),set(sim._calendar_served)))
    run.metrics.observe=record;run.run()
    assert len(rows)==2400 and sim.reaction_passes==2400
    assert rows[0][0]==0 and max(row[0] for row in rows)>=.9
    assert all(cohort_size+1 not in row[3] for row in rows)
    assert all(row[1][cohort_size+1]==0 for row in rows)
    assert len(sim.calendar_service_audit)==2400 and all(frontier==served for _,frontier,served in sim.calendar_service_audit)
    assert all(len(row[3])==len(set(row[3])) for row in rows)
    assert np.all(sim.x==0) and np.all(sim.market_x==0)
    assert not run.contact_signal_diagnostics
