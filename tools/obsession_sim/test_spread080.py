"""Registered five-channel slowdown through real paths and every export."""
from pathlib import Path
import json,gzip,sys
import numpy as np
from . import epsilon_experiment as observer
from . import experiment as runtime
from .retained_history import historical_config, historical_operator_source
ROOT=Path(__file__).resolve().parents[2]



def test_same_state_actual_local_and_market_channels():
    from copy import deepcopy
    import pytest
    from .test_structural import chain_world,SPEC
    from .worlds import Timeline
    from .structural import StructuralRun
    parent=historical_config('obsession_market_cooling050_full_20261115')
    candidate=historical_config('obsession_spread080_full_20261115')
    runs=[]
    for cfg in (parent,candidate):
        graph,state=chain_world(5)
        run=StructuralRun(graph,Timeline(graph,[state],kind='R',faith_groups={'sunni':'muslim'}),deepcopy(cfg),SPEC,end_month=2,seed=0)
        for sim in run.sims.values():
            sim.x[:]=0;sim.x[0]=28;sim.market_x[:]=28;sim.market_fatigue[:]=0
            sim.snapshot_market_strength();sim.snapshot_any_hot_senders()
        runs.append(run)
    a,b=runs
    for good in ('coffee','tea','tobacco'):
        sa,sb=a.sims[good],b.sims[good]
        pa=sa.local_terms(1,sa.pp[1],1.,sa.x[1])[0];pb=sb.local_terms(1,sb.pp[1],1.,sb.x[1])[0]
        assert pb==pytest.approx(.8*pa)
        if good=='coffee':assert sb.any_hot_adjacency_input(1,pb)==pytest.approx(.8*sa.any_hot_adjacency_input(1,pa))
        np.testing.assert_array_equal(sa.market_x,sb.market_x);np.testing.assert_array_equal(sa.market_fatigue,sb.market_fatigue)
        np.testing.assert_allclose(sb.market_strength,.8*sa.market_strength,rtol=1e-14,atol=0)
        # Negative phase at identical state must be bit-exact, including natural cooling and fatigue.
        for sim in (sa,sb):sim.t=1;sim.x[:]=0;sim.market_x[:]=28;sim.market_fatigue[:]=.5;sim.snapshot_market_strength()
        assert np.any(sa.market_strength<0)
        np.testing.assert_array_equal(sa.market_strength,sb.market_strength)
        np.testing.assert_array_equal(sa.market_x,sb.market_x);np.testing.assert_array_equal(sa.market_fatigue,sb.market_fatigue)


def test_actual_contact_and_ownership_hazards(monkeypatch):
    from copy import deepcopy
    from .test_structural import tiny_world,SPEC
    from .worlds import Timeline
    from .structural import StructuralRun
    from . import structural
    original=structural.math.expm1;calls=[]
    monkeypatch.setattr(structural.math,'expm1',lambda value:(calls.append(value),original(value))[1])
    configs=[historical_config('obsession_market_cooling050_full_20261115'),historical_config('obsession_spread080_full_20261115')]
    evidence=[]
    for cfg in configs:
        graph,state=tiny_world();run=StructuralRun(graph,Timeline(graph,[state],kind='R',faith_groups={'sunni':'muslim'}),deepcopy(cfg),SPEC,end_month=2)
        for m in (0,1):run.state.markets[m]['merchants']={0:1.,1:1.}
        sim=run.sims['coffee'];sim.origin_node=None;sim.origin_month=99999;sim.open_wave();sim.market_strength_month=sim.t;sim.market_x[:]=[20,0,0]
        class Never:
            def random(self):return 1.
        sim.contact_rng=Never();sim.ownership_rng=Never()
        # Explicit ownership source, outside its owner's capital market.
        cap=run.state.capitals[0];source=next(v for v in range(sim.n) if run.state.market[v]!=run.state.market[cap])
        run.state.owner[source]=0;sim.x[source]=28;sim.ownership_source[0]=source;sim.owned_hot_population[0]=.1;run.country_population[0]=1.
        calls.clear();run.prepare_good(sim);evidence.append(list(calls))
    assert len(evidence[0])>=2 and len(evidence[0])==len(evidence[1])
    np.testing.assert_allclose(evidence[1],.8*np.array(evidence[0]),rtol=1e-14,atol=0)
