"""Preemption hysteresis mechanics and experiment identity."""
from __future__ import annotations

import hashlib
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import numpy as np
import pytest

from . import experiment as runtime
from .epsilon_experiment import HYSTERESIS_FIXED, registered_candidate
from .structural import StructuralRun
from .test_capacity_ceiling_preemption import ROOT, _local_config
from .test_regional_merchant_network import FROZEN_SHA256
from .test_structural import SPEC, chain_world
from .worlds import Timeline

DOCS = ROOT / "docs/design/obsession/experiments/preemption_hysteresis_20261120"


def _world(region, count=4):
    graph, snapshot = chain_world(count)
    graph.attrs["region"][:] = [region] * graph.n
    for row in snapshot["locations"].values():
        row["religion"] = "catholic"
    return graph, Timeline(graph, [snapshot], kind="R", faith_groups={"catholic": "christian"})


def _config():
    cfg = _local_config(capacity_ceiling=True)
    cfg["fixed"].update(HYSTERESIS_FIXED)
    return cfg


def test_frozen_files_and_registered_runtime():
    assert len(FROZEN_SHA256) == 10
    for path, expected in FROZEN_SHA256.items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
    assert runtime.freeze_status()[0] is True
    protocol_path = DOCS / "protocol.json"
    protocol = json.loads(protocol_path.read_text(encoding="utf-8"))
    parent = json.loads((ROOT / protocol["parent_run"] / "run_started.json").read_text(encoding="utf-8"))
    assert protocol["runtime_hash"] == json.loads((ROOT / "tmp/preemption_hysteresis_full_20261120_run1/run_started.json").read_text(encoding="utf-8"))["runtime_hash"]
    assert protocol["source_runtime_hash"] == parent["runtime_hash"]
    assert protocol["source_runtime_hash"] == "edbbefcfc8100853168cbc93812e0ef210cb794d2734f0ab6ec4f9c072fca89b"
    candidate, _ = registered_candidate(parent["config"], protocol_path)
    assert candidate["params"] == parent["config"]["params"]


def test_wine_only_is_bit_identical_for_all_modes():
    states = []
    for cfg in (_local_config(capacity_ceiling=False), _local_config(capacity_ceiling=True), _config()):
        graph, timeline = _world("france_region")
        run = StructuralRun(graph, timeline, cfg, SPEC, end_month=72, mechanics_only=True, frames_every=1)
        tea = run.sims["tea"]
        assert run.preemption_load("tea", 0) == run.preemption_subthreshold_load("tea", 0) == 0.550538
        tea.open_wave("test")
        tea.market_x[:] = 80.
        assert tea.inject(0, 12., "contact", {"market": 0})
        run.run()
        states.append(tea)
    for sim in states[1:]:
        for field in ("x", "fatigue", "market_x", "market_fatigue"):
            assert getattr(sim, field).tobytes() == getattr(states[0], field).tobytes(), field
        assert sim.frames == states[0].frames
        assert sim.fatigue_frames == states[0].fatigue_frames


def test_only_local_stage3_habit_contributes_to_capacity():
    graph, timeline = _world("france_region")
    run = StructuralRun(graph, timeline, _config(), SPEC, end_month=180, mechanics_only=True)
    coffee, tea = run.sims["coffee"], run.sims["tea"]
    coffee.open_wave("test")
    assert coffee.inject(0, 25., "event")
    coffee.fatigue[:] = .12
    coffee.shared_country_fatigue[:] = .12
    assert not coffee.ever_stage3.any()
    assert run.preemption_load("tea", 0) == .550538 < run.preemption_subthreshold_cap

    assert coffee.inject(0, 20., "event")
    assert coffee.ever_stage3.tolist() == [True, False, False, False]
    coffee.x[:] = 0.
    coffee.fatigue[0] = .08
    assert run.preemption_load("tea", 0) == 1.101076
    assert run.preemption_load("tea", 1) == .550538
    assert run.preemption_subthreshold_load("tea", 0) == run.preemption_subthreshold_load("tea", 1) == .550538
    tea.open_wave("test")
    tea.market_x[:] = 85.
    assert tea.inject(0, 12., "contact", {"market": 0})
    run.run()
    assert 20. <= tea.peak_x[0] < 45.
    assert coffee.ever_stage3[0]


def test_monthly_latch_protects_downslope_and_releases_to_tea():
    graph, timeline = _world("great_britain_region")
    run = StructuralRun(graph, timeline, _config(), SPEC, end_month=240, mechanics_only=True)
    coffee, tea = run.sims["coffee"], run.sims["tea"]
    coffee.open_wave("test")
    for v in range(graph.n):
        assert coffee.inject(v, 55., "event")
    tea.open_wave("test")
    for v in range(graph.n):
        assert tea.inject(v, 12., "contact", {"market": 0})
    original_coffee_service = coffee.serve_month
    original_tea_begin = tea.begin_month
    observed = {}

    def coffee_service():
        # Isolate the requested incumbent decline from the challenger's trajectory.
        original_coffee_service()
        phase = {20: 38., 40: 25., 60: 20., 80: 18., 100: 17.}.get(coffee.t)
        if phase is not None:
            coffee.x[:] = phase

    def tea_begin():
        if tea.t in (0, 20, 40, 60, 80, 100):
            observed[tea.t] = (run.incumbent_good[0], float(tea.x[0]), run.preemption_load("tea", 0))
            if tea.t < 100:
                assert run.preemption_subthreshold_load("tea", 0) == .20
                assert run.preemption_load("coffee", 0) == 0.
        return original_tea_begin()

    coffee.serve_month = coffee_service
    tea.begin_month = tea_begin
    run.run()
    assert observed[0][0] == "coffee"
    for month in (20, 40, 60, 80):
        incumbent, level, barrier = observed[month]
        assert incumbent == "coffee"
        assert 20. <= level < 45.
        assert barrier >= 22. * run.config["params"]["preemption"]
    assert observed[100][0] == "tea"
    assert observed[100][2] <= run.preemption_subthreshold_cap
    assert 100 <= tea.threshold_arrival[45][0] <= tea.threshold_arrival[70][0] < 120


def test_opening_heat_initializes_non_zone_history_and_latch():
    graph, timeline = _world("great_britain_region")
    cfg = _config()
    cfg["fixed"].update(market_tradition=False, merchant_market_live_source=False, merchant_market_pulse=0.)
    cfg["initial_customs"] = {"tea": [{"where": {"region": "great_britain_region"}, "value": 45.}]}
    static = StructuralRun(graph, timeline, cfg, SPEC, mechanics_only=True)
    assert static.sims["tea"].zone_mask.all()
    assert not static.sims["tea"].ever_stage3.any()
    assert static.incumbent_good == ["tea"]

    cfg["rollbacks"] = ["R1"]
    opened = StructuralRun(graph, timeline, cfg, SPEC, mechanics_only=True)
    assert not opened.sims["tea"].zone_mask.any()
    assert opened.sims["tea"].ever_stage3.all()
    assert opened.incumbent_good == ["tea"]


def test_latch_uses_weighted_values_breaks_ties_and_clears_empty_countries():
    graph, timeline = _world("great_britain_region")
    run = StructuralRun(graph, timeline, _config(), SPEC, mechanics_only=True)
    coffee, tea = run.sims["coffee"], run.sims["tea"]
    coffee.x[:] = [60., 10., 10., 10.]
    tea.x[:] = 24.
    run.state.population[:] = [1., 4., 1., 1.]
    run.update_incumbency_latches()
    assert run.incumbent_good == ["tea"]
    tea.x[:] = 17.
    coffee.x[:] = 20.
    run.update_incumbency_latches()
    assert run.incumbent_good == ["coffee"]
    run.state.population[:] = 0.
    run.update_incumbency_latches()
    assert run.incumbent_good == [None]
    run.state.population[:] = 1.
    tea.x[:] = 20.
    run.update_incumbency_latches()
    assert run.incumbent_good == ["coffee"]
    run.incumbent_good[0] = None
    run.disabled_rules.add("preemption")
    run.update_incumbency_latches()
    assert run.incumbent_good == [None]
    assert run.preemption_load("tea", 0) == run.preemption_subthreshold_load("tea", 0) == 0.


def test_local_reaction_marks_history_at_custom_threshold():
    graph, timeline = _world("great_britain_region")
    cfg = _config()
    cfg["fixed"]["habit_stage3_threshold"] = 22.
    run = StructuralRun(graph, timeline, cfg, SPEC, mechanics_only=True)
    coffee = run.sims["coffee"]
    coffee.x[:] = [21., 0., 0., 0.]
    coffee.snapshot_any_hot_senders()
    coffee.local_reaction()
    assert coffee.x[0] >= 22.
    assert coffee.ever_stage3.tolist() == [True, False, False, False]


@pytest.mark.parametrize(("key", "value"), [
    ("preemption_active_sub_cap", .57),
    ("incumbency_release_threshold", 21.),
    ("incumbency_acquire_threshold", 45.),
    ("incumbency_active_floor", 35.),
    ("habit_stage3_threshold", 20.),
    ("habit_fatigue_min", .06),
    ("habit_fatigue_ref", float("nan")),
    ("preemption_b_mid", float("inf")),
    ("capacity_fatigue_floor", 0.),
    ("market_stage3_fatigue_floor", 1.01),
])
def test_rejects_invalid_hysteresis_parameters(key, value):
    graph, timeline = _world("france_region")
    cfg = _config()
    cfg["fixed"][key] = value
    with pytest.raises(ValueError):
        StructuralRun(graph, timeline, cfg, SPEC, mechanics_only=True)
