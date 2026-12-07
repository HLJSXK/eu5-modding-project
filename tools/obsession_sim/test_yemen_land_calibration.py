from .retained_history import unit_config, history_input
"""Focused current-prefix, source/offer neutrality and protocol-boundary checks."""
from copy import deepcopy
from pathlib import Path
import json
import numpy as np
import pytest
from . import yemen_land_calibration as study
from . import experiment as runtime
from .test_adjacency_boundary_world import state,same_state


def profile():
    targets=study.read(history_input('j1517_play_20261116','inputs/registered_world/regional_targets.json'))['targets']
    return dict(targets=[r for r in targets if r['id'] in study.TARGET_IDS],roles=study.ROLES)






def test_nonzero_source_adj_market_inject_observer_neutrality(tmp_path):
    from .test_structural import chain_world,SPEC
    from .worlds import Timeline
    from .structural import StructuralRun
    cfg=unit_config('j1517_s1_control');cfg['origin_markets']={};results=[];observer=None
    targets=[dict(id='fixture',good='coffee',where={'region':'chain'},threshold=20,target_year=1400,tolerance_months=180,grade='B',split='fit')]
    for enabled in (False,True):
        graph,snapshot=chain_world(5);graph.attrs['area']=['south_yemen_area']*5;graph.attrs['raw_material'][0]='coffee';snapshot['locations']['n0']['raw_material']='coffee';graph.meta['special_edges']=[dict(a=2,b=3,type='strait')]
        run=StructuralRun(graph,Timeline(graph,[snapshot],kind='R',faith_groups={'sunni':'muslim'}),deepcopy(cfg),SPEC,end_month=24,mechanics_only=True);sim=run.sims['coffee'];sim.open_wave();sim.origin_node=0;sim.origin_month=0;assert sim.inject(0,28,'event',{'fixture_only':True});sim.market_x[0]=28
        if enabled:
            observer=study.LandObserver(run,graph,24,targets)
            class Recorder:
                def observe(self,month,r,diagnostics):observer.observe(month,diagnostics)
            run.metrics=Recorder()
        prepare=run.prepare_good
        def seeded(s):
            prepare(s)
            if s is sim and s.t==1:assert s.inject(2,7,'event',{'fixture_only':True});assert not s.inject(2,0,'event',{'fixture_only':True})
        run.prepare_good=seeded;run.run();results.append(state(run))
    same_state(*results);assert observer is not None
    assert np.count_nonzero(observer.a['adj_offer']>0)>0;assert np.count_nonzero(observer.a['market_receiving_offer']>0)>0;assert np.count_nonzero(observer.a['source_receiving_offer']>0)>0
    assert any(e['accepted'] and e['actual_delta']>0 for e in observer.events);assert any(not e['accepted'] and e['actual_delta']==0 for e in observer.events)
    assert np.count_nonzero(observer.edge_first>=0)>0;assert study.bfs(graph,0,graph.meta['special_edges'])[4]==4;assert study.bfs(graph,0,graph.meta['special_edges'],True)[4]==-1
    study.write(tmp_path/'warm_receipt.json',dict(fixture_only=True,months=24,state_U_FIFO_RNG_marker_ledger_equal=True,positive_adj_services=int(np.count_nonzero(observer.a['adj_offer']>0)),positive_market_services=int(np.count_nonzero(observer.a['market_receiving_offer']>0)),positive_continuous_source_services=int(np.count_nonzero(observer.a['source_receiving_offer']>0)),actual_inject_accepted=sum(e['accepted'] for e in observer.events),actual_inject_rejected=sum(not e['accepted'] for e in observer.events),eligible_edges_recorded=int(np.count_nonzero(observer.edge_first>=0))))


def test_snapshot_half_is_noncumulative_and_hidden_raw_is_not_extinction():
    from .test_structural import chain_world,SPEC
    from .worlds import Timeline
    from .structural import StructuralRun
    cfg=unit_config('j1517_s1_control');cfg['origin_markets']={};cfg['disabled_rules']=study.ARMS['B']
    graph,snapshot=chain_world(4);graph.attrs['area']=['south_yemen_area']*4
    run=StructuralRun(graph,Timeline(graph,[snapshot],kind='R',faith_groups={'sunni':'muslim'}),cfg,SPEC,end_month=8,mechanics_only=True);sim=run.sims['coffee'];sim.origin_node=0;sim.origin_month=-300
    target=dict(id='fixture',good='coffee',where={'region':'chain'},threshold=20,target_year=1400,tolerance_months=180,grade='B',split='holdout')
    observer=study.LandObserver(run,graph,8,[target])
    for month in range(4):
        sim.x[:]=0;sim.x[month]=28;sim.snapshot_any_hot_senders();observer.observe(month,(None,None,None,{'coffee':sim.effective_values(0,sim.n)}))
    assert 'fixture' not in observer.first50
    sim.x[:]=[28,28,0,0];sim.snapshot_any_hot_senders();observer.observe(4,(None,None,None,{'coffee':sim.effective_values(0,sim.n)}));assert observer.first50['fixture']==4
    sim.x[:]=[0,0,0,1];run.state.owner[3]=-1;sim.owner[3]=-1;sim.snapshot_any_hot_senders();observer.observe(5,(None,None,None,{'coffee':sim.effective_values(0,sim.n)}));assert observer.extinction_month is None
    sim.x[:]=0;sim.market_x[:]=0;sim.snapshot_any_hot_senders();observer.observe(6,(None,None,None,{'coffee':sim.effective_values(0,sim.n)}));assert observer.extinction_month==6


def test_native_channel_ablations_have_real_zero_offers():
    from .test_structural import tiny_world,SPEC
    from .worlds import Timeline
    from .structural import StructuralRun
    outputs={}
    class Draw:
        def __init__(self,value):self.value=value
        def random(self):return self.value
    for arm,contact_draw in [('A_contact',0.),('A_ownership',1.),('B',0.),('C',0.)]:
        graph,snapshot=tiny_world();graph.attrs['area']=['south_yemen_area']*3;snapshot['locations']['c']['owner']='B'
        snapshot['markets']['0']['merchants']['B']=1.
        resident=dict(id='fixture_resident',fact='Fixture-only resident',goods=['coffee','tea','tobacco'],kind='residency',actor_country='B',location='a',start=1337,end=1400,grade='W-A',source='Fixture only')
        cfg=unit_config('j1517_s1_control');cfg['origin_markets']={};cfg['disabled_rules']=study.ARMS[arm if arm in study.ARMS else 'A']
        run=StructuralRun(graph,Timeline(graph,[snapshot],kind='R',facts=[resident],faith_groups={'sunni':'muslim'}),cfg,SPEC,end_month=4,mechanics_only=True);sim=run.sims['coffee'];sim.open_wave();sim.origin_node=0;sim.origin_month=0;sim.inject(0,28,'event',{'fixture_only':True});sim.inject(2,28,'event',{'fixture_only':True});sim.market_x[0]=28;sim.market_marker[0]=True;sim.contact_rng=Draw(contact_draw);sim.ownership_rng=Draw(0.)
        target=dict(id='fixture',good='coffee',nodes=[0,1,2],threshold=20,target_year=1400,tolerance_months=180,grade='B',split='fit');observer=study.LandObserver(run,graph,4,[target])
        class Recorder:
            def observe(self,month,r,diagnostics):observer.observe(month,diagnostics)
        run.metrics=Recorder();run.run();outputs[arm]=observer
    assert any(e['kind']=='contact' and e['accepted'] for e in outputs['A_contact'].events)
    assert any(e['kind']=='ownership' and e['accepted'] for e in outputs['A_ownership'].events)
    for arm in ('B','C'):assert not any(e['kind'] in ('contact','ownership') for e in outputs[arm].events)
    assert np.any(outputs['B'].a['market_receiving_offer']>0)
    assert not np.any(outputs['C'].a['market_receiving_offer'])
