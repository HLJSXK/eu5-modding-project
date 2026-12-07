"""Calendar FIFO scheduling contracts, independent of reference-U capacity."""
from copy import deepcopy
import json
from pathlib import Path
import numpy as np
import pytest
from .test_structural import chain_world,SPEC
from .worlds import Timeline
from .structural import StructuralRun
ROOT=Path(__file__).resolve().parents[2]

def make(budget=1000,mode='calendar_fifo',months=36,custom=False):
    cfg=deepcopy(json.loads((Path(__file__).parent/'fixtures/calendar_fifo_legacy.json').read_text(encoding='utf-8'))['config'])
    cfg['fixed'].update(budget=budget,origin_start=[2500,2501]);cfg['initial_customs']={}
    if mode is not None:cfg['fixed'].update(execution_mode=mode,aggregate_slices=1,event_country_slice=1)
    g,s=chain_world(13)
    if custom:
        g.attrs['fixture_custom']=[i==1 for i in range(13)]
        cfg['initial_customs']={'coffee':[{'where':{'fixture_custom':True},'value':45}]}
    r=StructuralRun(g,Timeline(g,[s],kind='R',faith_groups={'sunni':'muslim'}),cfg,SPEC,end_month=months,mechanics_only=True)
    coffee=r.sims['coffee'];coffee.open_wave();coffee.inject(0,28,'event',{'fixture':'legacy'})
    return r

def test_reference_budget_does_not_change_calendar_states_or_U():
    a,b=make(1),make(100000000);a.run();b.run()
    assert a.ledger==b.ledger
    for good in a.sims:
        x,y=a.sims[good],b.sims[good]
        assert np.array_equal(x.x,y.x) and np.array_equal(x.fatigue,y.fatigue)
        assert x.calendar_service_audit==y.calendar_service_audit
        assert x.P.budget is None

def test_initial_frontier_is_completed_once_and_active_neighbors_are_present():
    r=make(1);s=r.sims['coffee'];seen=[];serve=s._serve
    def observed(t):seen.append((t,s.head));return serve(t)
    s._serve=observed
    month=s.serve_month
    def check():
        expected={v for v,x in enumerate(s.x) if x>0}|{u for v,x in enumerate(s.x) if x>0 for u in s.g.outgoing[v]}
        t=s.t;answer=month();actual=[v for m,v in seen if m==t]
        assert len(actual)==len(set(actual)) and expected<=set(actual)
        return answer
    s.serve_month=check;r.run()
    assert all(frontier==served for _,frontier,served in s.calendar_service_audit)
    assert s.peak_round_delay==0 and s.round_remaining==0

def test_newly_appended_nodes_wait_one_calendar_boundary_not_a_second_round():
    r=make(1,months=2);s=r.sims['coffee'];seen=[];serve=s._serve
    def observed(t):
        v=s.head;seen.append((t,v))
        if t==0 and v==0:s.inject(12,28,'event',{'fixture':'during_serve'})
        return serve(t)
    s._serve=observed;r.run()
    assert (0,12) not in seen and (1,12) in seen
    assert (0,2) not in seen and (1,2) in seen

def test_legacy_matches_prechange_state_fatigue_queue_and_U():
    golden=json.loads((Path(__file__).parent/'fixtures/calendar_fifo_legacy.json').read_text(encoding='utf-8'));r=make(mode=None,months=120);r.run()
    assert r.config['fixed'].get('execution_mode') is None
    assert r.ledger==golden['ledger']
    for good,s in r.sims.items():
        assert s.x.tolist()==golden['x'][good] and s.fatigue.tolist()==golden['f'][good]
        assert [s.head,s.tail,s.length,s.round_remaining]==golden['queue'][good]

def test_event_probe_has_no_reference_budget_rejection_in_calendar_mode():
    r=make(1);event=dict(pool='historical',condition='muslim_stage3',effect='boost',min_intensity=0)
    r.live_event_probe(event,'coffee',0)
    assert r.events_abandoned_budget==0
    old=make(1,mode='budgeted_fifo');assert not old.live_event_probe(event,'coffee',0)
    assert old.events_abandoned_budget==1

def test_execution_mode_typo_is_rejected():
    with pytest.raises(ValueError,match='execution_mode'):make(mode='calender')


def test_fixed_custom_receiver_is_exempt_from_monthly_service():
    r=make(1,months=3,custom=True);s=r.sims["coffee"];r.run()
    assert s.x[1]==45 and s.zone_values_constant
    assert 1 not in s._calendar_served
