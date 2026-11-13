"""Accepted remote arrivals must drive real scheduled neighbor propagation."""
from copy import deepcopy
from pathlib import Path
import json,sys,types
import numpy as np
import pytest
from .test_structural import chain_world,SPEC
from .structural import StructuralRun
from .worlds import Timeline

ROOT=Path(__file__).resolve().parents[2]
_ARCHIVED_EXPOSURE=None

def archived_exposure():
    global _ARCHIVED_EXPOSURE
    if _ARCHIVED_EXPOSURE is None:
        bundle=json.loads((ROOT/'tmp/obsession_coffee_any_hot_full_20261113/source_bundle.json').read_text(encoding='utf-8'))
        module=types.ModuleType('tools.obsession_sim._archived_v1_structural');module.__package__='tools.obsession_sim';sys.modules[module.__name__]=module
        exec(compile(bundle['files']['tools/obsession_sim/structural.py']['source'],'<actual archived v1 exposure>','exec'),module.__dict__)
        _ARCHIVED_EXPOSURE=module.RuleSimulation.any_hot_adjacency_input
    return _ARCHIVED_EXPOSURE

def remote_case(kind='contact',wine=False,legacy_exposure=False,months=360,pump_months=None,n=3,faith='catholic',blocked=None,birth_month=None,policy=1.,hot_multiplier=None):
    graph,snapshot=chain_world(n)
    for name,location in snapshot['locations'].items():location['religion']=faith;location['population']=.05 if name=='n0' else 1.
    if wine:graph.attrs['region']=['france_region']*n
    cfg=deepcopy(json.loads((ROOT/'tmp/obsession_coffee_any_hot_full_20261113/run_started.json').read_text(encoding='utf-8'))['config'])
    if hot_multiplier is not None:cfg['fixed']['coffee_hot_fatigue_multiplier']=hot_multiplier
    if blocked=='unowned' or birth_month is not None:snapshot['locations']['n1']['owner']=None
    if blocked=='custom':
        graph.attrs['region'][1]='test_custom';cfg['initial_customs']['coffee']=[dict(where={'region':'test_custom'},value=25)]
    snapshots=[snapshot];world_kind='R'
    if birth_month is not None:
        world_kind='O';born=deepcopy(snapshot);born['metadata']['date']=f'{1337+birth_month//12}.{birth_month%12+1}.1';born['locations']['n1']['owner']='A'
        end=deepcopy(born);end['metadata']['date']=f'{1337+(months-1)//12}.{(months-1)%12+1}.1';snapshots.extend([born,end])
    run=StructuralRun(graph,Timeline(graph,snapshots,kind=world_kind,faith_groups={'catholic':'christian','sunni':'muslim','hindu':'dharmic'}),cfg,SPEC,end_month=months,seed=0)
    if policy!=1:run.multiplier=lambda *args:policy
    sim=run.sims['coffee'];trace=[];delivered=[];pending={};internal={};reaction={}
    prepare=run.prepare_good
    def prepare_remote(s):
        prepare(s)
        if s is sim and (pump_months is None or s.t<pump_months):
            s.open_wave();source={'market':0} if kind=='contact' else {'node':0,'population_share':.1}
            accepted=s.inject(0,28,kind,source);delivered.append((s.t,accepted))
    run.prepare_good=prepare_remote
    adjacency=types.MethodType(archived_exposure(),sim) if legacy_exposure else sim.any_hot_adjacency_input
    def observed_adjacency(v,p):
        amount=adjacency(v,p)
        pending[(sim.t,v)]=amount
        return amount
    sim.any_hot_adjacency_input=observed_adjacency
    terms=sim.local_terms
    def observed_terms(v,p,retention,old=None):
        result=terms(v,p,retention,old);internal[(sim.t,v)]=result[2];return result
    sim.local_terms=observed_terms
    react=sim.local_reaction
    def observed_reaction():
        old=sim.x.copy();react();reaction[sim.t]=sim.x-old
    sim.local_reaction=observed_reaction
    observe=run.metrics.observe
    def observed_month(t,r,d):
        observe(t,r,d);trace.append(dict(month=t,donor_x=float(sim.x[0]),receiver_x=float(sim.x[1]),receiver_f=float(sim.fatigue[1]),donor_snapshot=bool(sim.sender_snapshot[0]),receiver_snapshot=bool(sim.sender_snapshot[1]),receiver_served=(t,1) in pending,adjacency=pending.get((t,1),0.),internal=internal.get((t,1),0.),local_delta=float(reaction[t][1]),B=float(run.preemption_load('coffee',1)),second_neighbor_x=float(sim.x[2]) if n>2 else None))
    run.metrics.observe=observed_month;run.run()
    assert [row['month'] for row in trace]==list(range(months)), 'Fixture must execute the entire requested monthly window'
    values=np.array([r['receiver_x'] for r in trace]);first=lambda threshold:int(np.flatnonzero(values>=threshold)[0]) if np.any(values>=threshold) else None
    return dict(kind=kind,wine=wine,legacy_exposure=legacy_exposure,effective_hot_multiplier=sim.coffee_hot_fatigue_multiplier,first_positive=next((r['month'] for r in trace if r['receiver_x']>0),None),first6=first(6),first20=first(20),peak=float(values.max()),donor_hot_months=sum(r['donor_x']>=20 for r in trace),trace=trace,deliveries=delivered)

@pytest.mark.parametrize('kind',['contact','ownership'])
def test_remote_arrival_next_month_drives_sustained_neighbor_service(kind):
    result=remote_case(kind)
    assert result['trace'][0]['adjacency']==0 and result['first_positive']==1
    assert all(r['receiver_served'] and r['adjacency']>0 for r in result['trace'][1:120])
    assert result['first6'] is not None and result['first6']<180
    assert result['first20'] is not None and result['first20']<240
    assert result['trace'][1]['second_neighbor_x']==0

@pytest.mark.parametrize('kind',['contact','ownership'])
def test_remote_hot_donor_must_eventually_ignite_owned_wine_neighbor(kind):
    result=remote_case(kind,wine=True)
    assert result['donor_hot_months']>=240
    assert result['first_positive']==1 and all(r['receiver_served'] for r in result['trace'][1:120])
    assert result['first6'] is not None, 'Hot donor is serviced and gives positive dose, but recipient never crosses excitation threshold'
    assert result['first20'] is not None and result['first20']<360

@pytest.mark.parametrize('kind',['contact','ownership'])
def test_single_remote_arrival_ignites_before_donor_first_heat_ends_and_stops_after_cooling(kind):
    result=remote_case(kind,wine=True,months=900,pump_months=1,n=2);rows=result['trace']
    assert len(result['deliveries'])==1 and result['deliveries'][0]==(0,True)
    assert result['first6'] is not None and result['first20'] is not None
    assert all(row['donor_x']>=20 for row in rows[:result['first20']+1])
    assert any(not row['donor_snapshot'] for row in rows[2:])
    assert all(row['adjacency']==0 for row in rows if not row['donor_snapshot'])
    assert rows[-1]['receiver_x']==0

def test_no_same_month_second_hop_cascade():
    result=remote_case('contact',wine=True,pump_months=1,months=360);hot=result['first20'];assert hot is not None
    assert all(r['second_neighbor_x']==0 for r in result['trace'][:hot+1])
    assert result['trace'][hot+1]['second_neighbor_x']>0

@pytest.mark.parametrize('blocked',['unowned','custom'])
def test_remote_donor_does_not_override_receiver_or_custom_boundaries(blocked):
    result=remote_case(blocked=blocked,months=120)
    assert all(row['adjacency']==0 for row in result['trace'])
    assert all(row['receiver_x']==(25 if blocked=='custom' else 0) for row in result['trace'])
    assert all(row['second_neighbor_x']==0 for row in result['trace'])

def test_owner_birth_is_woken_and_receives_from_existing_hot_donor():
    result=remote_case(birth_month=12,months=180)
    assert all(row['receiver_x']==0 for row in result['trace'][:12])
    assert result['first_positive']==12 and result['first6'] is not None

@pytest.mark.parametrize('faith',['catholic','sunni'])
def test_no_competition_entire_trace_exact_to_legacy_exposure(faith):
    current=remote_case(faith=faith,months=360,pump_months=1);old=remote_case(faith=faith,months=360,pump_months=1,legacy_exposure=True)
    np.testing.assert_array_equal([[r['donor_x'],r['receiver_x'],r['receiver_f']] for r in current['trace']],[[r['donor_x'],r['receiver_x'],r['receiver_f']] for r in old['trace']])

def test_policy_multiplier_still_limits_exposure_with_wine():
    result=remote_case(wine=True,policy=.2,months=120)
    assert all(r['adjacency']==pytest.approx(.18*.8*.2) for r in result['trace'][1:])
    assert all(r['B']==pytest.approx(.550538) for r in result['trace'])
