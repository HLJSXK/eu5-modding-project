from .retained_history import unit_config, history_input
"""Focused binding, real-prefix, and nonzero neutral-observer checks."""
from copy import deepcopy
from pathlib import Path
import json
import shutil
import numpy as np
import pytest
from . import adjacency_boundary_world as candidate
from . import experiment as runtime


def state(run):
    return {g:dict(x=s.x.copy(),f=s.fatigue.copy(),U=s.U,q=list(s.q),head=s.head,tail=s.tail,length=s.length,
                   contact=s.contact_rng.getstate(),ownership=s.ownership_rng.getstate(),origin=s.origin_rng.getstate(),marker=s.market_marker.copy(),event_RNG={k:r.getstate() for k,r in run.event_rng.items()},
                   ledger=list(run.ledger),calendar=deepcopy(s.calendar_service_audit),market_x=s.market_x.copy(),market_f=s.market_fatigue.copy())
            for g,s in run.sims.items()}


def same_state(a,b):
    for good in a:
        for name in a[good]:
            if isinstance(a[good][name],np.ndarray):np.testing.assert_array_equal(a[good][name],b[good][name])
            else:assert a[good][name]==b[good][name],(good,name)








def test_nonzero_fixture_observer_neutrality(tmp_path):
    from .test_structural import chain_world,SPEC
    from .worlds import Timeline
    from .structural import StructuralRun
    cfg=unit_config('j1517_s1_control');cfg['origin_markets']={}
    results=[];probe=None
    for enabled in (False,True):
        graph,snapshot=chain_world(5);old_names=graph.names;graph.names=['lisbon','n1','madrid','n3','n4']
        snapshot['locations']={new:snapshot['locations'][old] for new,old in zip(graph.names,old_names)}
        snapshot['countries']['A']['capital']='lisbon';snapshot['markets']['m']['center']='lisbon'
        run=StructuralRun(graph,Timeline(graph,[snapshot],kind='R',faith_groups={'sunni':'muslim'}),deepcopy(cfg),SPEC,end_month=24,mechanics_only=True)
        for sim in run.sims.values():
            sim.open_wave();assert sim.inject(0,28,'event',{'fixture_only':True});sim.market_x[0]=28
        if enabled:
            probe=candidate.Probe(run,graph,24,centers=('lisbon','madrid'))
            # mechanics_only has no formal metrics; lightweight recorder uses the
            # standard metrics callback position, without touching physics.
            class Recorder:
                def observe(self,month,r,diagnostics):probe.observe(month,diagnostics)
            run.metrics=Recorder()
        prepare=run.prepare_good
        def inject_fixture(sim):
            prepare(sim)
            if sim.t==1:
                assert sim.inject(2,7,'event',{'fixture_only':True})
                assert not sim.inject(2,0,'event',{'fixture_only':True})
        run.prepare_good=inject_fixture
        run.run();results.append(state(run))
    same_state(*results)
    assert probe is not None
    assert any(e['accepted'] and e['actual_delta']>0 for e in probe.inject_events)
    assert any(not e['accepted'] and e['actual_delta']==0 for e in probe.inject_events)
    assert sum(np.count_nonzero(a['served']) for a in probe.arrays.values())>0
    assert sum(np.count_nonzero(a['adj_received_offer']>0) for a in probe.arrays.values())>0
    assert sum(np.count_nonzero(a['market_receiving_offer']>0) for a in probe.arrays.values())>0
    assert sum(np.count_nonzero(a['post_reaction_x']!=a['pre_reaction_x']) for a in probe.arrays.values())>0
    assert sum(np.count_nonzero(a['sender_eligible']) for a in probe.arrays.values())>0

    candidate.write(tmp_path/'warm_neutrality_receipt.json',dict(fixture_only=True,months=24,goods=list(probe.arrays),state_U_FIFO_RNG_ledger_exact=True,served=sum(np.count_nonzero(a['served']) for a in probe.arrays.values()),positive_adjacency_services=sum(np.count_nonzero(a['adj_received_offer']>0) for a in probe.arrays.values()),positive_market_services=sum(np.count_nonzero(a['market_receiving_offer']>0) for a in probe.arrays.values()),reaction_changes=sum(np.count_nonzero(a['post_reaction_x']!=a['pre_reaction_x']) for a in probe.arrays.values()),inject_accepted=sum(e['accepted'] for e in probe.inject_events),inject_rejected=sum(not e['accepted'] for e in probe.inject_events)))
