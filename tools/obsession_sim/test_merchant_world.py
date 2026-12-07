"""Registered marker-model full candidate through every real export."""
from pathlib import Path
import json,gzip,sys
import numpy as np
from . import epsilon_experiment as observer
from . import experiment as runtime
from .retained_history import unit_config
ROOT=Path(__file__).resolve().parents[2]

def test_observer_preserves_actual_state_U_queue_and_RNG():
    from copy import deepcopy
    from .test_structural import chain_world,SPEC
    from .worlds import Timeline
    from .structural import StructuralRun
    from .tradition_observer import TraditionObserver
    results=[]
    cfg=unit_config('merchant_observer_control');cfg['origin_markets']={}
    for enabled in (False,True):
        graph,state=chain_world(5);names=['lisbon','n1','madrid','n3','n4'];old=graph.names;graph.names=names;state['locations']={new:state['locations'][before] for new,before in zip(names,old)};state['countries']['A']['capital']='lisbon';state['markets']['m']['center']='lisbon'
        run=StructuralRun(graph,Timeline(graph,[state],kind='R',faith_groups={'sunni':'muslim'}),deepcopy(cfg),SPEC,end_month=24,mechanics_only=True);sim=run.sims['coffee'];sim.open_wave();sim.inject(0,28,'event',{})
        if enabled:
            observer=TraditionObserver(run,graph,24);original=sim.serve_month
            def monthly():
                out=original();observer.observe(sim.t-1);return out
            sim.serve_month=monthly
        run.run();results.append({g:(s.x.copy(),s.fatigue.copy(),s.U,list(s.q),s.head,s.tail,s.length,s.contact_rng.getstate(),s.ownership_rng.getstate(),s.calendar_service_audit) for g,s in run.sims.items()})
    for g in results[0]:
        a,b=results[0][g],results[1][g];np.testing.assert_array_equal(a[0],b[0]);np.testing.assert_array_equal(a[1],b[1]);assert a[2:]==b[2:]



def test_saved_manifest_is_bound_to_original_run(tmp_path):
    from types import SimpleNamespace
    from .registered_world import bind
    import pytest
    parent=tmp_path/'parent';archive=parent/'inputs/registered_world';archive.mkdir(parents=True)
    (parent/'run_started.json').write_text(json.dumps({'saved_world_inputs':{'world_facts.json':'original'}}),encoding='utf-8')
    (archive/'manifest.json').write_text(json.dumps({'world_facts.json':'changed'}),encoding='utf-8')
    with pytest.raises(ValueError,match='original run binding'):bind(SimpleNamespace(),tmp_path/'out',parent,None)

def test_welser_actor_and_windows_are_separate():
    from .graph import load_json
    from .worlds import Timeline,religion_groups
    facts=json.loads((ROOT/'tools/obsession_sim/world_facts.json').read_text(encoding='utf-8'))['facts'];by={z['id']:z for z in facts}
    assert 'ra_nur_welser_caribbean' not in by and 'rw_upper_german_lisbon' not in by
    assert by['ra_welser_augsburg_caribbean']['actor_location']=='augsburg'
    assert (by['rw_welser_augsburg_lisbon']['start'],by['rw_welser_augsburg_lisbon']['end'])==(1503,1522)
    assert (by['rw_welser_nuremberg_lisbon']['start'],by['rw_welser_nuremberg_lisbon']['end'])==(1530,1550)
    parent=ROOT/'tmp/land080_full_20261117';graph=load_json(parent/'inputs/graph/eu5_1337.json');base=json.loads((parent/'inputs/R_base.json').read_text(encoding='utf-8'))['snapshot'];priors=json.loads((ROOT/'tools/obsession_sim/world_priors.json').read_text(encoding='utf-8'))
    tl=Timeline(graph,[base],kind='R',facts=facts,seed=0,faith_groups=religion_groups(ROOT/'.eu5-base/reference_game_files/game'),omit_wc=True,residency_power=priors['foreign_share_quantiles'][priors['r_common_share_quantile']]);state,_=tl.at((1528-1337)*12)
    assert tl.resolve_actor(by['ra_welser_augsburg_caribbean'],state.owner,state.countries)==tl.country_index['AGC']
    assert tl.resolve_actor(by['rw_welser_nuremberg_lisbon'],state.owner,state.countries)==tl.country_index['NUR']
