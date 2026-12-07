"""Offline invariants for Plan C and pre-change fingerprints for the existing modes."""
import hashlib
import math
from pathlib import Path

import numpy as np
import pytest

from . import local_excitable
from .epsilon_experiment import COUNTRY_CAP_FIXED, COUNTRY_CAP_PARENT, read, registered_candidate
from .test_preemption_hysteresis import SPEC, StructuralRun, _config, _local_config, _world
from .test_structural import chain_world
from .worlds import Timeline

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/design/obsession/experiments/country_incumbency_cap_20261124"


def legacy_fingerprint(config):
    graph, timeline = _world("great_britain_region")
    run = StructuralRun(graph, timeline, config, SPEC, end_month=72, mechanics_only=True, frames_every=1)
    for good, amount in (("coffee", 55.), ("tea", 12.)):
        sim = run.sims[good]
        sim.open_wave("test")
        sim.market_x[:] = 80.
        assert sim.inject(0, amount, "event")
    run.run()
    digest = hashlib.sha256()
    for sim in run.sims.values():
        for field in ("x", "fatigue", "market_x", "market_fatigue", "ever_stage3"):
            digest.update(getattr(sim, field).tobytes())
        digest.update(repr(sim.frames).encode())
    digest.update(repr((run.ledger, run.incumbent_good)).encode())
    return digest.hexdigest()


@pytest.mark.parametrize(("config", "expected"), [
    (_local_config(capacity_ceiling=False), "64bded26ea085d55df8065679b16fc86ef12fc1739cc958bdcdbe74c37a6d7db"),
    (_local_config(capacity_ceiling=True), "2f52d2126f8e6757f475047b0634d0b3cc7cf826ee6e63a0340bb41c3818ed52"),
    (_config(), "640296a299b9c551f33a2ba5570f45b6149ea1316c525fd2915879c7f036d232"),
])
def test_existing_modes_are_bit_identical(config, expected):
    assert legacy_fingerprint(config) == expected


def config():
    cfg = _config()
    cfg["fixed"].update(COUNTRY_CAP_FIXED)
    return cfg


def make_run(n=20, *, region="great_britain_region", cfg=None):
    graph, timeline = _world(region, n)
    return StructuralRun(graph, timeline, cfg or config(), SPEC, mechanics_only=True)


def test_registered_config_delta():
    parent = read(ROOT / COUNTRY_CAP_PARENT / "run_started.json")
    registered, protocol = registered_candidate(parent["config"], DOCS / "protocol.json")
    assert registered == {**parent["config"], "fixed": {**parent["config"]["fixed"], **COUNTRY_CAP_FIXED}}
    assert protocol["parent_run"] == COUNTRY_CAP_PARENT


@pytest.mark.parametrize("key", [key for key in COUNTRY_CAP_FIXED if key != "preemption_mode"])
@pytest.mark.parametrize("value", [None, math.nan, math.inf, True])
def test_rejects_missing_and_nonfinite_settings(key, value):
    cfg = config()
    if value is None:
        del cfg["fixed"][key]
    else:
        cfg["fixed"][key] = value
    with pytest.raises(ValueError, match=key):
        make_run(cfg=cfg)


@pytest.mark.parametrize(("key", "value"), [
    ("preemption_k_min", .45), ("preemption_subthreshold_cap", -.01),
    ("preemption_active_sub_cap", .57), ("incumbency_acquire_share", 1.2),
    ("incumbency_stage3_acquire_share", -.01), ("incumbency_capital_acquire_x", 101.),
    ("incumbency_capital_min_share", -1.), ("incumbency_active_share", -1.),
    ("tea_pivot_min_months", 600.5), ("tea_pivot_coffee_max_share", 1.1),
    ("tea_pivot_tea_min_share", 1.1), ("tea_pivot_coffee_retain", -1.),
    ("tea_pivot_tea_pulse", 101.), ("tea_pivot_multiplier", .9),
    ("tea_pivot_duration", 0),
])
def test_rejects_out_of_range_settings(key, value):
    cfg = config()
    cfg["fixed"][key] = value
    with pytest.raises(ValueError, match=key):
        make_run(cfg=cfg)


@pytest.mark.parametrize(("coffee_values", "tea_values", "winner"), [
    ([20.] * 4, [20.] * 4, "coffee"),  # exact share and exact tie
    ([20.] * 4, [45., 20., 20., 20.], "tea"),  # hot45 tie-break
    ([0., 45., 45.], [], "coffee"),  # hot45 share
    ([60.], [], "coffee"),  # capital and 5% exactly
    ([59.99], [], None),
    ([0., 60.], [], None),  # hot noncapital
])
def test_acquisition_thresholds_are_unweighted(coffee_values, tea_values, winner):
    run = make_run()
    coffee, tea = (run.sims[g] for g in ("coffee", "tea"))
    coffee.x[:len(coffee_values)] = coffee_values
    tea.x[:len(tea_values)] = tea_values
    run.state.population[:] = 0.
    before = coffee.U, tea.U
    run.update_incumbency_latches(15)
    assert run.incumbent_good == [winner]
    assert run.incumbent_since == [15 if winner else -1]
    assert (coffee.U - before[0], tea.U - before[1]) == (5, 5)


def test_latch_survives_decline_with_only_active_damping_removed():
    run = make_run(n=50)
    coffee, tea = (run.sims[g] for g in ("coffee", "tea"))
    coffee.x[:10] = 20.
    run.update_incumbency_latches(7)
    assert run.country_active_sub["tea"][0] == .20
    coffee.x[9] = 0.
    run.update_incumbency_latches(8)
    assert run.country_active_sub["tea"][0] == .20  # exact 18%
    coffee.x[8] = 0.
    tea.x[:] = 90.
    run.update_incumbency_latches(9)
    assert run.incumbent_good == ["coffee"]
    assert run.incumbent_since == [7]
    assert run.country_active_sub["tea"][0] == 0.
    assert run.country_cap["tea"][0] == .30
    assert run.country_f_scale["tea"][0] == .06
    run.state.owner[:] = -1
    run.update_incumbency_latches(10)
    assert run.incumbent_good == [None]
    assert run.incumbent_since == [-1]
    for good in ("coffee", "tea"):
        assert run.country_cap[good][0] == run.country_f_scale[good][0] == 1.
        assert run.country_active_sub[good][0] == 0.
        assert run._preemption_pair(good, 0) == (0., 0.)


def test_zones_and_unowned_excluded_from_acquisition():
    run = make_run()
    coffee, tea = (run.sims[g] for g in ("coffee", "tea"))
    for sim in (coffee, tea):
        sim.zone_mask[:5] = True
        sim.x[:6] = 100.
    run.state.owner[5] = -1
    run.update_incumbency_latches(4)
    assert run.incumbent_good == [None]
    for sim in (coffee, tea):
        sim.zone_mask[6:] = True
    run.update_incumbency_latches(5)
    assert run.incumbent_since == [-1]


def pivot_fixture():
    graph, snapshot = chain_world(24)
    graph.attrs["continent"][:] = ["europe"] * 20 + ["asia"] * 4
    snapshot["countries"]["B"] = {"capital": "n20", "tag": "B"}
    snapshot["markets"]["asian"] = {"center": "n20", "merchants": {"A": .2, "B": .8}}
    for i, row in enumerate(snapshot["locations"].values()):
        row["religion"] = "catholic"
        if i >= 20:
            row.update(owner="B", market="asian")
    timeline = Timeline(graph, [snapshot], kind="R", faith_groups={"catholic": "christian"})
    run = StructuralRun(graph, timeline, config(), SPEC, mechanics_only=True)
    coffee, tea = (run.sims[g] for g in ("coffee", "tea"))
    coffee.x[:7] = 25.  # exact 35%
    coffee.x[7:9] = [coffee.P.eps, 1.]
    tea.x[0:7] = [96., 23., 20., 20., 20., 20., 20.]  # exact 35%
    tea.x[9] = 12.
    tea.fatigue[1] = 1.
    market = int(run.state.market[20])
    run.state.markets[market]["merchants"] = {0: .2, 1: .8}
    tea.market_x[market] = 30.
    coffee.shared_country[0] = 10.
    run.incumbent_good[0], run.incumbent_since[0] = "coffee", 10
    return run, coffee, tea, market


@pytest.mark.parametrize("gate", [
    "opening", "early", "muslim", "wine", "no_capital", "foreign_capital", "negative_capital",
    "coffee_still_hot", "insufficient_tea", "receipt_only", "cold_marker", "non_asian",
    "indirect", "zero_share", "done", "preemption_disabled",
])
def test_all_pivot_gates(gate):
    run, coffee, tea, market = pivot_fixture()
    month, opening = 610, False
    if gate == "opening":
        opening = True
    elif gate == "early":
        month -= 1
    elif gate == "muslim":
        run.country_faith[0] = "muslim"
    elif gate == "wine":
        run.timeline.graph.attrs["region"][0] = "france_region"
    elif gate == "no_capital":
        del run.state.capitals[0]
    elif gate == "foreign_capital":
        run.state.capitals[0] = 20
    elif gate == "negative_capital":
        run.state.capitals[0] = -1
    elif gate == "coffee_still_hot":
        coffee.x[7] = 20.
    elif gate == "insufficient_tea":
        tea.x[6] = 19.99
    elif gate == "receipt_only":
        tea.merchant_external_delta[market] = 11.
    elif gate == "cold_marker":
        tea.market_marker[market], tea.market_x[market] = True, 19.99
    elif gate == "non_asian":
        run.timeline.graph.attrs["continent"][20] = "europe"
    elif gate in ("indirect", "zero_share"):
        # The domestic market may be hot and the foreign share positive in the
        # aggregate table, but neither establishes a direct archived residency.
        tea.market_x[int(run.state.market[0])] = 40.
        run.state.regional_merchants = {
            "by_market": [[] for _ in run.state.markets],
        }
        run.state.regional_merchants["by_market"][market].append(
            {"c_home": 1 if gate == "indirect" else 0, "share": .2 if gate == "indirect" else 0.})
    elif gate == "done":
        run.tea_pivot_done.add(0)
    elif gate == "preemption_disabled":
        run.disabled_rules.add("preemption")
    run.update_incumbency_latches(month, opening=opening)
    assert run.incumbent_good[0] == "coffee"
    assert not run.tea_pivot_log and not run.effects


@pytest.mark.parametrize("access", ["fallback", "archive", "enclave", "origin", "marker", "market_x", "shared_market"])
def test_pivot_updates_heat_queue_country_state_and_multiplier_once(access, monkeypatch):
    run, coffee, tea, market = pivot_fixture()
    if access == "archive":
        run.state.markets[market]["merchants"].pop(0)
        by_market = [[] for _ in run.state.markets]
        by_market[market] = [{"c_home": 0, "share": .01}]
        run.state.regional_merchants = {"by_market": by_market}
    elif access == "enclave":
        run.state.markets[market]["merchants"].pop(0)
        run.state.owner[23] = 0
        tea.x[10] = 20.  # preserve >= 35% of the now 21 owned locations
    elif access == "origin":
        tea.market_x[market] = 0.
        tea.origin_market_mask[market] = True
    elif access in ("marker", "market_x", "shared_market"):
        tea.merchant_market_live_source = False
        tea.market_tradition = access == "marker"
        tea.market_marker[market] = True
        tea.contact_market_reader = access
        tea.shared_market[market] = 30.

    # Recomputed tea share must activate damping in the very same update.
    run.incumbency_active_share = .40
    coffee_push, tea_push = [], []
    monkeypatch.setattr(coffee, "_push", lambda v: coffee_push.append(v) or 0)
    monkeypatch.setattr(tea, "_push", lambda v: tea_push.append(v) or 0)
    tea.t = coffee.t = 610
    run.update_incumbency_latches()
    assert run.incumbent_good[0] == "tea" and run.incumbent_since[0] == 610
    assert run.country_cap["coffee"][0] == .30 and run.country_cap["tea"][0] == 1.
    assert run.country_f_scale["coffee"][0] == .06 and run.country_f_scale["tea"][0] == 1.
    assert run.country_active_sub["coffee"][0] == .20 and run.country_active_sub["tea"][0] == 0.
    assert coffee.x[0] == 25. * .45 and coffee.x[7] == 0. and coffee.x[8] == .45
    assert coffee.shared_country[0] == 4.5 and coffee_push == [*range(7), 8]
    assert tea.x[0] == 100. and tea.x[1] == 23. and tea.x[8] == 0. and tea.x[9] == 20.
    assert tea.threshold_arrival[100][0] == tea.threshold_arrival[20][9] == 610
    assert {0, 1, 8, 9, 10}.issubset(tea_push)
    assert not hasattr(tea, "ever_stage3") and not hasattr(coffee, "ever_stage3")
    assert run.multiplier("tea", 0, 610) == run.multiplier("tea", 0, 669) == 1.25
    assert run.multiplier("tea", 0, 670) == run.multiplier("coffee", 0, 610) == 1.
    assert not run.inputs_this_month
    event, = run.tea_pivot_log
    assert event == dict(country=0, tag="A", month=610, year=1337 + 610 / 12.,
                         coffee_share_before=7 / (21 if access == "enclave" else 20),
                         tea_share_before=8 / 21 if access == "enclave" else .35,
                         affected_coffee_nodes=9, boosted_tea_nodes=8 if access == "enclave" else 7,
                         asian_tea_markets=[market])
    run.incumbent_good[0], run.incumbent_since[0] = "coffee", 10
    run.update_incumbency_latches(611)
    assert run.tea_pivot_done == {0} and run.tea_pivot_log == [event]
    assert len(run.effects["tea", 0]) == 1


@pytest.mark.parametrize(("good", "disabled", "locked", "capacity", "damping"), [
    ("tea", False, True, .30, .56),
    ("tea", False, False, None, .550538),
    ("tea", True, True, None, 0.),
    ("tobacco", False, True, None, 0.),
])
def test_receiver_paths_do_not_read_cross_good_state(monkeypatch, good, disabled, locked, capacity, damping):
    run = make_run(n=4, region="france_region")
    sim = run.sims[good]
    run.sims["coffee"] = object()
    run.country_cap["tea"][0] = .30 if locked else 1.
    run.country_f_scale["tea"][0] = .06 if locked else 1.
    run.country_active_sub["tea"][0] = .20 if locked else 0.
    if disabled:
        run.disabled_rules.add("preemption")
    assert run.preemption_subthreshold_load(good, 0) == damping
    assert run.preemption_load(good, 0) == (1. if capacity else damping)
    sim.x[0] = 28.
    sim.snapshot_any_hot_senders()
    sim.market_strength_month = sim.t
    sim.local_terms(1, sim.P.p, sim.P.rho)
    assert sim.any_hot_adjacency_input(1, sim.P.p) > 0.
    calls = []
    substep = local_excitable.excitable_substep

    def observe(z, f, **kwargs):
        calls.append(kwargs)
        return substep(z, f, **kwargs)

    monkeypatch.setattr(local_excitable, "excitable_substep", observe)
    sim.local_reaction()
    assert calls
    for call in calls:
        assert call["barrier"] == damping
        assert call.get("subthreshold_only_barrier", False) == (good == "tea" and not disabled)
        if capacity:
            assert call["capacity"] == capacity and call["capacity_fatigue_scale"] == .06
        else:
            assert call.get("capacity") is None and call.get("capacity_fatigue_scale") is None
    assert not hasattr(sim, "ever_stage3")


def test_merchant_contact_uses_damping_and_logs_capacity_separately():
    run, _, tea, market = pivot_fixture()
    run.sims["coffee"] = object()
    run.country_cap["tea"][0] = .30
    run.country_active_sub["tea"][0] = .20
    tea.x[0] = 0.
    tea.market_strength_month = tea.t
    tea.contact_rng.random = lambda: 0.
    run.prepare_good(tea)
    contact, = run.contact_signal_diagnostics
    assert contact["target_node"] == 0
    assert contact["source_markets"] == [market]
    assert contact["target_location_rival_barrier"] == 1.
    assert contact["target_location_subthreshold_barrier"] == .20
    profile = run.config["profiles"]["tea"]
    affinity = profile.get("affinity", 1.) * profile["religion_group"].get("christian", 1.)
    assert contact["probability"] == -math.expm1(-run.config["params"]["lambda_contact"] * .2 * affinity / (12 * 1.20))


@pytest.mark.parametrize(("hot45", "owner", "disabled", "gated"), [
    (0, 0, False, True), (1, 0, False, False), (0, -1, False, False), (0, 0, True, False),
])
def test_market_stage3_uses_only_center_owner(hot45, owner, disabled, gated):
    run = make_run(n=4)
    tea = run.sims["tea"]
    run.sims["coffee"] = object()
    run.market_members = None
    run.state.markets[0]["center"] = -1 if owner < 0 else 0
    run.country_cap["tea"][0] = .30
    if disabled:
        run.disabled_rules.add("preemption")
    tea.x[:] = 21.
    tea.x[-hot45:] = 45. if hot45 else 21.
    tea.market_x[:] = 30.
    tea.snapshot_market_strength()
    with_gate = tea.market_fatigue[0]
    tea.market_strength_month = None
    tea.market_x[:] = 30.
    tea.market_fatigue[:] = 0.
    run.country_cap["tea"][0] = 1.
    tea.snapshot_market_strength()
    assert with_gate == pytest.approx(tea.market_fatigue[0] * (.2 if gated else 1.))
