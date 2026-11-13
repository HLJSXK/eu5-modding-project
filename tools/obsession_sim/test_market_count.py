"""Market-count inputs use current hot nodes without broadcasting a market frontier."""
from copy import deepcopy
from pathlib import Path
import json
import types
import numpy as np
import pytest
from .test_structural import chain_world, SPEC
from .worlds import Timeline
from .structural import StructuralRun, RuleSimulation
from .local_excitable import LocalExcitableSimulation

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / 'tmp/obsession_coffee_hot_duration_full_20261113'

def make(mode='count', months=6, fixed=None):
    graph, state = chain_world(6)
    state['markets']['other'] = dict(center='n5', merchants={'A': 1.})
    state['locations']['n5']['market'] = 'other'
    cfg = deepcopy(json.loads((PARENT/'run_started.json').read_text(encoding='utf-8'))['config'])
    if mode is not None: cfg['fixed']['market_internal_mode'] = mode
    cfg['fixed'].update(market_count_threshold=20., market_count_per_location=.001)
    cfg['fixed'].update(fixed or {})
    run = StructuralRun(graph, Timeline(graph, [state], kind='R', faith_groups={'sunni':'muslim'}),
                        cfg, SPEC, end_month=months, seed=0)
    return run, run.sims['coffee']

def amount(sim, node=1):
    return sim.local_terms(node, sim.pp[node], 1., sim.x[node])[2]

def test_count_absolute_not_population_or_intensity_mean_and_no_double_input():
    run, sim = make(); sim.x[:] = [20, 0, 100, 19.99, 0, 100]
    run.state.population[:] = [0, 10000, .001, 100, 1, 99999]
    sim.snapshot_market_strength()
    assert sim.market_hot_count.tolist() == [2, 1]
    assert sim.market_strength.tolist() == [.002, .001]
    sim.shared_open_market[:] = 100
    assert amount(sim) == pytest.approx(.004)  # Muslim affinity2, replaces legacy .168926.
    sim.x[0] = 40
    assert amount(sim) == pytest.approx(.004)

def test_snapshot_threshold_crossings_wait_next_month_and_count_can_fall():
    run, sim = make(); sim.x[:] = 0; sim.x[0] = 19.99
    sim.snapshot_market_strength(); assert amount(sim) == 0
    sim.x[0] = 20; sim.snapshot_market_strength(); assert amount(sim) == 0
    sim.t += 1; sim.snapshot_market_strength(); assert amount(sim) == pytest.approx(.002)
    sim.x[0] = 19.99; assert amount(sim) == pytest.approx(.002)
    sim.t += 1; sim.snapshot_market_strength(); assert amount(sim) == 0

def test_snapshot_precedes_source_preparation():
    run, sim = make(); sim.x[:] = 0
    def prepare(s):
        if s is sim: s.x[0] = 100
    run.prepare_good = prepare
    sim.begin_month()
    assert sim.market_hot_count.sum() == 0
    sim.t += 1; sim.snapshot_market_strength(); assert sim.market_hot_count.sum() == 1

def test_goods_isolated_and_current_market_ownership_and_zones():
    run, sim = make(); sim.x[:] = [20, 20, 100, 0, 0, 100]
    run.state.owner[0] = -1; sim.zone_mask[2] = True
    sim.snapshot_market_strength(); assert sim.market_hot_count.tolist() == [1, 1]
    tea = run.sims['tea']; tea.x[:] = 0; tea.snapshot_market_strength()
    assert tea.market_hot_count.sum() == 0
    run.state.market[1] = 1; run.state.owner[0] = 0
    sim.t += 1; sim.snapshot_market_strength(); assert sim.market_hot_count.tolist() == [1, 2]
    run.state.market[0] = -1; sim.t += 1; sim.snapshot_market_strength()
    assert sim.market_hot_count.tolist() == [0, 2]

@pytest.mark.parametrize('block', ['unowned', 'zone', 'market', 'disabled', 'policy'])
def test_receiver_gates(block):
    run, sim = make(); sim.x[:] = 0; sim.x[0] = 20; sim.snapshot_market_strength()
    if block == 'unowned': run.state.owner[1] = -1
    elif block == 'zone': sim.zone_mask[1] = True
    elif block == 'market': run.state.market[1] = -1
    elif block == 'disabled': run.disabled_rules.add('market')
    else: run.multiplier = lambda *args: 0.
    assert amount(sim) == 0

def test_policy_affinity_and_competition_are_applied_once():
    run, sim = make(); sim.x[:] = 0; sim.x[0] = 20; sim.snapshot_market_strength()
    run.state.religion_group[1] = 'christian'
    run.multiplier = lambda *args: .5
    run.preemption_load = lambda *args: 1.
    assert amount(sim) == pytest.approx(.001*.8*.5/2)

def isolated_run(mode='count', policy=1., count_rate=.001):
    run, sim = make(mode, fixed={'market_count_per_location': count_rate})
    run.prepare_good = lambda s: None
    run.process_events = lambda t: None
    run.multiplier = lambda *args: policy
    for s in run.sims.values():
        s.g.incoming = [()]*s.n; s.g.outgoing = [()]*s.n
        def maintain_frontier(s=s):
            # Isolate the physical reaction but retain its existing active-node scheduling.
            for v in np.flatnonzero(s.x > 0): s.U += s._push(int(v))
        s.local_reaction = maintain_frontier
    sim.open_wave(); sim.x[0] = 20
    sim.U += sim._push(0) + sim._push(1)
    rows = []
    observe = run.metrics.observe
    def record(t, r, diagnostic):
        observe(t, r, diagnostic)
        rows.append((float(sim.x[1]), float(sim.x[4]), tuple(sim.market_wake_until), tuple(sim._calendar_served)))
    run.metrics.observe = record
    run.run()
    return run, sim, rows

def test_real_calendar_cold_serviced_node_accumulates_subdelta_no_market_broadcast():
    run, sim, rows = isolated_run()
    np.testing.assert_allclose([r[0] for r in rows], np.arange(1, 7)*.002, atol=1e-15)
    assert all(r[1] == 0 and 4 not in r[3] for r in rows)
    assert all(all(v == -1 for v in r[2]) for r in rows)
    assert sim.P.delta == .01 and sim.P.eps == .00001

@pytest.mark.parametrize('policy,rate', [(0., .001), (1., 0.)])
def test_no_positive_input_keeps_original_delta_filter(policy, rate):
    run, sim, rows = isolated_run(policy=policy, count_rate=rate)
    assert all(r[0] == 0 for r in rows)
    assert not sim.shared_input_requires_write(1, 1., 1.005, 0.)
    assert not sim.shared_input_requires_write(1, 1., 1., .001)
    assert sim.shared_input_requires_write(1, 1., .999, .001)

def test_stale_market_wake_ignored_but_country_wake_remains():
    run, sim = make(); sim.open_wave(); sim.x[:] = 0; sim.x[4] = 1
    sim.market_wake_until[:] = [100, 100]; sim.refresh_aggregates()
    assert sim.length == 0
    sim.country_wake_until[:] = [100]*sim.ng; sim.refresh_aggregates()
    assert sim.length > 0

def legacy_trace():
    run, sim = make(None)
    for s in run.sims.values():
        s.open_wave(); s.inject(0, 80, 'event', {}); s.inject(2, 65, 'event', {})
    rows = []; observe = run.metrics.observe
    def record(t, r, d):
        observe(t, r, d); rows.append(np.concatenate([np.r_[s.x,s.fatigue,s.U] for s in r.sims.values()]))
    run.metrics.observe = record; run.run(); return np.array(rows)

def test_legacy_exact_against_real_archived_market_methods(monkeypatch):
    current = legacy_trace()
    bundle = json.loads((PARENT/'source_bundle.json').read_text(encoding='utf-8'))['files']
    ns = {'__name__':'tools.obsession_sim._archived_market', '__package__':'tools.obsession_sim'}
    exec(compile(bundle['tools/obsession_sim/structural.py']['source'], '<archived market>', 'exec'), ns)
    with monkeypatch.context() as patch:
        for method in ('local_terms', 'refresh_aggregates'):
            patch.setattr(RuleSimulation, method, getattr(ns['RuleSimulation'], method))
        np.testing.assert_array_equal(current, legacy_trace())

@pytest.mark.parametrize('fixed', [
    {'market_internal_mode':'bad'}, {'market_count_threshold':0},
    {'market_count_threshold':101}, {'market_count_per_location':-1},
    {'market_count_per_location':float('nan')}, {'execution_mode':'budgeted'}])
def test_invalid_count_configuration(fixed):
    with pytest.raises(ValueError): make(fixed=fixed)
