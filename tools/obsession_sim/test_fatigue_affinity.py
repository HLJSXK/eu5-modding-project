"""Exact archived-default compatibility and isolated fatigue lifetime checks."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace as S
import json
import numpy as np
from .local_excitable import LocalExcitableSimulation

ROOT=Path(__file__).resolve().parents[2]
PARENT=ROOT/'tmp/obsession_p003_full_20261113'

def archived_reaction():
    source=json.loads((PARENT/'source_bundle.json').read_text(encoding='utf-8'))['files']['tools/obsession_sim/local_excitable.py']['source']
    namespace={'__name__':'tools.obsession_sim._archived_local','__package__':'tools.obsession_sim'}
    exec(compile(source,'<p003 archived reaction>','exec'),namespace)
    return namespace['LocalExcitableSimulation'].local_reaction

def trajectory(group='christian',enabled=False,good='coffee',initial=28.,monthly_input=0.,months=1200,reaction=None,religion=None,barrier=0.,policy=1.,hot_multiplier=1.):
    cfg=deepcopy(json.loads((PARENT/'run_started.json').read_text(encoding='utf-8'))['config'])
    religion=religion or {'christian':'catholic','muslim':'sunni','dharmic':'hindu','buddhist':'tibetan_buddhism'}.get(group,'test')
    state=S(owner=np.array([0]),religion_group=[group],religion=[religion],culture=['test'])
    controller=S(config=cfg,state=state,effects={},preemption_load=lambda *args:barrier,multiplier=lambda *args:policy)
    sim=S(controller=controller,n=1,zone_mask=np.array([False]),good=good,fatigue_rule='retain',fatigue_affinity_normalization=enabled,coffee_hot_fatigue_multiplier=hot_multiplier,local_rate_beta=0.,x=np.array([float(initial)]),fatigue=np.array([0.]),U=0,reaction_last_month=None,reaction_passes=0,reaction_total_U=0,P=S(eps=1e-5),fact_ancestry={},g=S(outgoing=[[]]),_push=lambda v:0,_note=lambda *args:None,owned_transmission=lambda:True)
    values=[];reaction=reaction or LocalExcitableSimulation.local_reaction
    for month in range(months):
        sim.t=month;sim.sender_snapshot=np.array([month>0 and sim.x[0]>=20]);sim.sender_snapshot_month=month;reaction(sim);target=min(100.,float(sim.x[0])+monthly_input)
        if abs(target-sim.x[0])>cfg['fixed']['delta'] or (target==0 and sim.x[0]!=0):sim.x[0]=target
        values.append([float(sim.x[0]),float(sim.fatigue[0])])
    return np.array(values)

def test_disabled_exact_to_archived_default():
    old=archived_reaction()
    for good,group in [('coffee','christian'),('coffee','muslim'),('coffee','dharmic'),('tea','buddhist'),('tobacco','christian')]:
        np.testing.assert_array_equal(trajectory(group,False,good),trajectory(group,False,good,reaction=old))

def test_sunni_and_other_goods_are_exact_when_enabled():
    for good,group in [('coffee','muslim'),('tea','christian'),('tea','buddhist'),('tobacco','christian')]:
        np.testing.assert_array_equal(trajectory(group,False,good),trajectory(group,True,good))

def test_fatigue_remains_retained_and_pulses_eventually_die():
    for group,expected in [('christian',413),('dharmic',423),('muslim',558)]:
        before=trajectory(group,False);after=trajectory(group,True)
        assert int(np.count_nonzero(after[:,0]>=20))==expected
        assert np.count_nonzero(after[:,0]>=20)>=np.count_nonzero(before[:,0]>=20)
        assert np.all(np.diff(after[:,1])>=0) and after[-1,0]==0
    np.testing.assert_array_equal(trajectory('christian',True,religion='catholic'),trajectory('christian',True,religion='orthodox'))

def test_small_front_effect_is_measured_not_claimed_zero():
    before=trajectory('christian',False,initial=0,monthly_input=.24,months=120)
    after=trajectory('christian',True,initial=0,monthly_input=.24,months=120)
    assert np.flatnonzero(before[:,0]>=20)[0]==57
    assert np.flatnonzero(after[:,0]>=20)[0]==56
