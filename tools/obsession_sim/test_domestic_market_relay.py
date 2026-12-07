"""Registered ownership relay, direction rules and historical compatibility."""
from __future__ import annotations

from hashlib import sha256
import json
import sys
from types import ModuleType

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import numpy as np
import pytest

from . import experiment as runtime
from .epsilon_experiment import DOMESTIC_RELAY_FIXED, DOMESTIC_RELAY_PARENT, registered_candidate
from .structural import StructuralRun
from .test_preemption_hysteresis import ROOT, _config
from .test_regional_merchant_network import FROZEN_SHA256
from .test_structural import SPEC, chain_world
from .worlds import Timeline

EXPERIMENTS = ROOT / "docs/design/obsession/experiments"
DOCS = EXPERIMENTS / "domestic_market_relay_20261121"
PARENT = ROOT / DOMESTIC_RELAY_PARENT
ARCHIVE = ROOT / "tmp/domestic_market_relay_full_20261121_run1"


def _relay_config():
    cfg = _config()
    cfg["fixed"].update(DOMESTIC_RELAY_FIXED)
    cfg["disabled_rules"] = []
    return cfg


def _world(*, contig=False, center_own=False):
    graph, snapshot = chain_world(8)
    snapshot["countries"]["B"] = {"capital": "n3", "tag": "B"}
    snapshot["markets"] = {
        "capital": {"center": "n0", "merchants": {}},
        "province": {"center": "n2", "merchants": {}},
        "boundary": {"center": "n3", "merchants": {}},
        "colony": {"center": "n4", "merchants": {}},
    }
    for i, (market, owner, pop) in enumerate((
        ("capital", "A", 10.), ("capital", "A", 5.), ("province", "A", 9.),
        ("boundary", "A" if contig else "B", 11.),
        ("colony", "A" if center_own else "B", 3.),
        ("colony", "A", 8.), ("colony", "A", 8.), ("colony", "B", 4.),
    )):
        snapshot["locations"][f"n{i}"].update(market=market, owner=owner, population=pop)
    return graph, Timeline(graph, [snapshot], kind="R", faith_groups={"sunni": "muslim"})


def _run(cfg=None, **world):
    graph, timeline = _world(**world)
    return StructuralRun(graph, timeline, cfg or _relay_config(), SPEC,
                         end_month=24, mechanics_only=True, frames_every=1)


def _source(run, kind, node=5):
    sim = run.sims["tea"]
    m = int(run.state.market[node])
    if kind == "origin":
        sim.origin_node_mask[run.state.market == m] = True
        sim.origin_market_mask[m] = True
    else:
        sim.x[node] = 30.
        sim.market_x[m] = 30.
    return sim


def _candidates(run, sim):
    heat = np.where(sim.origin_market_mask, 20., sim.market_x - sim.merchant_external_delta)
    return run._ownership_relay_candidates(sim, heat, 20.)


def _prepare(run, sim, *, opening=False):
    sim.market_strength_month = sim.t
    sim.ownership_rng.random = lambda: 0.
    run.prepare_good(sim, opening=opening)


def test_frozen_and_historical_controls_and_candidate_identity():
    assert len(FROZEN_SHA256) == 10
    for rel, expected in FROZEN_SHA256.items():
        assert sha256((ROOT / rel).read_bytes()).hexdigest() == expected, rel
    replay = EXPERIMENTS / "epsilon_slowdown/replay/domestic_market_relay"
    sovereign_docs = EXPERIMENTS / "sovereign_capital_relay_20261122"
    sovereign_replay = EXPERIMENTS / "epsilon_slowdown/replay/sovereign_capital_relay"
    enclave_docs = EXPERIMENTS / "intercontinental_enclave_relay_20261122"
    enclave_replay = EXPERIMENTS / "epsilon_slowdown/replay/intercontinental_enclave_relay"
    country_cap_docs = EXPERIMENTS / "country_incumbency_cap_20261124"
    country_cap_replay = EXPERIMENTS / "epsilon_slowdown/replay/country_incumbency_cap"
    historical = sorted(p for p in EXPERIMENTS.rglob("*") if p.name in ("config.json", "protocol.json")
                        and not {DOCS, replay, sovereign_docs, sovereign_replay,
                                 enclave_docs, enclave_replay, country_cap_docs, country_cap_replay}.intersection(p.parents))
    identities = "".join(f"{p.relative_to(EXPERIMENTS).as_posix()} {sha256(p.read_bytes()).hexdigest()}\n"
                         for p in historical)
    assert len(historical) == 66
    assert sha256(identities.encode()).hexdigest() == "5f9ecb0b81ebfdd37fbe0f45e4c5680991194c34b29e5cb934cdb108332feaf1"
    assert runtime.freeze_status()[0] is True
    parent = json.loads((PARENT / "run_started.json").read_bytes())
    cfg, protocol = registered_candidate(parent["config"], DOCS / "protocol.json")
    archive = json.loads((ARCHIVE / "run_started.json").read_bytes())
    assert protocol["runtime_hash"] == archive["runtime_hash"]
    assert protocol["source_runtime_hash"] == parent["runtime_hash"] == "5eda36ab86eab720bc343deb8c27c92e02a71ac4b6fc46c8f824ad3dc5a90cda"
    assert cfg["params"] == parent["config"]["params"]


@pytest.mark.parametrize("disabled", [False, True])
def test_legacy_and_disabled_relay_match_archived_physics_bit_for_bit(monkeypatch, disabled):
    bundle = json.loads((PARENT / "source_bundle.json").read_bytes())["files"]
    modules = {}
    with monkeypatch.context() as patch:
        for name in ("structural", "local_excitable"):
            key = f"{__package__}.{name}"
            module = ModuleType(key)
            module.__file__ = f"{PARENT}/source_bundle.json/{name}.py"
            patch.setitem(sys.modules, key, module)
            source = bundle[f"tools/obsession_sim/{name}.py"]["source"]
            exec(compile(source, module.__file__, "exec"), module.__dict__)
            modules[name] = module
        old_cfg = _config()
        old_cfg["disabled_rules"] = ["ownership"] if disabled else []
        graph, timeline = _world(contig=True, center_own=True)
        old = modules["structural"].StructuralRun(graph, timeline, old_cfg, SPEC,
                                                  end_month=24, mechanics_only=True, frames_every=1)
    current_cfg = _relay_config() if disabled else _config()
    current_cfg["disabled_rules"] = old_cfg["disabled_rules"]
    if not disabled:
        current_cfg["fixed"]["ownership_mode"] = "legacy"
    new = _run(current_cfg, contig=True, center_own=True)
    for run in (old, new):
        sim = _source(run, "hot")
        sim.ownership_source[0] = 5
        sim.owned_hot_population[0] = 8.
        _prepare(run, sim)
        sim.queue_merchant_market_receipt(0, int(run.state.market[5]), False, True, [int(run.state.market[5])], [], 0)
        assert any(row["type"] == "ownership" for row in sim.input_log) is not disabled
        run.run()
    assert new.capital_component == {}
    assert new.ledger == old.ledger
    for good in old.sims:
        now, then = new.sims[good], old.sims[good]
        for field in ("x", "fatigue", "market_x", "market_fatigue"):
            assert np.asarray(getattr(now, field)).tobytes() == np.asarray(getattr(then, field)).tobytes(), field
        for field in ("frames", "fatigue_frames", "U", "input_log", "merchant_market_ledger", "seen_ownership"):
            assert getattr(now, field) == getattr(then, field), field
        assert now.contact_rng.getstate() == then.contact_rng.getstate()


@pytest.mark.parametrize("source", ["hot", "origin"])
def test_noncontiguous_foreign_market_trading_post_has_zero_inbound(source):
    run = _run(contig=False, center_own=False)
    sim = _source(run, source)
    assert 5 not in run.capital_component[0]
    assert not [row for row in _candidates(run, sim) if row[0] == 0]
    _prepare(run, sim)
    assert not [row for row in sim.input_log if row["type"] == "ownership" and row["country"] == 0]


@pytest.mark.parametrize(("contig", "source", "scale"), [(False, "origin", .40), (True, "hot", 1.)])
def test_inbound_location_pulse_and_next_month_market_pulse(contig, source, scale):
    run = _run(contig=contig, center_own=True)
    sim = _source(run, source)
    rows = [row for row in _candidates(run, sim) if row[0] == 0]
    assert {row[1] for row in rows} == ({0, 2, 3} if contig else {0})
    _, target, market, witness, sources, effective, raw, direction = next(row for row in rows if row[1] == 0)
    assert (target, market, direction) == (0, int(run.state.market[0]), "domestic_inbound")
    assert witness == (5 if contig else 6)
    assert sources == [int(run.state.market[5])]
    assert raw == pytest.approx((8. if contig else 19.) / run.country_population[0])
    assert effective == pytest.approx(raw * scale)
    if source == "origin":
        assert sim.x[5] == sim.market_x[sources[0]] == 0.
    _prepare(run, sim, opening=True)
    assert (0, market, sources[0]) in sim.seen_ownership
    assert not sim.merchant_market_pending
    _prepare(run, sim)
    assert sim.eff(0) == 1.3 < 20.
    event = next(row for row in sim.merchant_market_ledger if row["target_node"] == 0)
    assert event["channel"] == "ownership" and event["requested"] == .25
    assert event["delivery_month"] == 1
    sim.consume_merchant_market_receipts()
    assert sim.market_x[market] == 0.
    sim.t += 1
    sim.consume_merchant_market_receipts()
    assert sim.market_x[market] == .25 < 20.
    assert sim.market_x[market] - sim.merchant_external_delta[market] == 0.


def test_hot_capital_reaches_land_center_and_largest_overseas_location():
    run = _run()
    sim = _source(run, "hot", node=0)
    cap_market = int(run.state.market[0])
    rows = [row for row in _candidates(run, sim) if row[0] == 0]
    assert [row[1] for row in rows] == [2, 5]
    for row, population, scale, direction in zip(
            rows, (10., 16.), (1., .15), ("domestic_inbound", "capital_to_enclave_outbound")):
        assert row[3:5] == (0, [cap_market])
        assert row[6] == pytest.approx(population / run.country_population[0])
        assert row[5] == pytest.approx(row[6] * scale)
        assert row[7] == direction
    sim.merchant_external_delta[cap_market] = 15.
    assert all(row[7] != "capital_to_enclave_outbound" for row in _candidates(run, sim))
    sim.merchant_external_delta[cap_market] = 0.
    _prepare(run, sim)
    assert sim.eff(2) == sim.eff(5) == 1.3 and sim.eff(6) == 0.
    sim.t += 1
    sim.consume_merchant_market_receipts()
    assert all(sim.market_x[row[2]] == .25 for row in rows)


def test_ownership_and_contact_share_next_month_merge_and_fatigue_gate():
    run = _run()
    sim = _source(run, "hot", node=0)
    target = 2
    market = int(run.state.market[target])
    source = int(run.state.market[0])
    sim.market_fatigue[market] = 1.
    _prepare(run, sim)
    sim.queue_merchant_market_receipt(target, source, False, True, [source], [], 0)
    events = [row for row in sim.merchant_market_ledger if row.get("target_market") == market]
    assert [row["channel"] for row in events] == ["ownership", "contact"]
    sim.t += 1
    sim.consume_merchant_market_receipts()
    batch = next(row for row in sim.merchant_market_ledger
                 if row["type"] == "merchant_market_consume" and row["market"] == market)
    assert batch["status"] == "market_full_fatigue"
    assert batch["requested"] == .5 and batch["actual_delta"] == sim.market_x[market] == 0.
    assert batch["event_ids"] == [row["id"] for row in events]


def test_component_updates_on_capture_and_capital_change():
    run = _run(center_own=True)
    assert run.capital_component[0] == {0, 1, 2}
    before = run.sims["coffee"].U
    run.state.owner[3] = 0
    run.apply_state()
    assert run.capital_component[0] == set(range(7))
    assert 1 not in run.capital_component
    assert run.sims["coffee"].U > before
    run.state.capitals[0] = 5
    run.state.owner[3] = 1
    run.apply_state()
    assert run.capital_component == {0: {4, 5, 6}, 1: {3}}


@pytest.mark.parametrize(("key", "value"), [
    ("ownership_location_pulse", 6.0), ("ownership_location_pulse", True),
    ("ownership_market_pulse", 0.), ("ownership_colonial_inbound_scale", float("nan")),
    ("ownership_enclave_outbound_scale", 1.01),
])
def test_invalid_parameters_rejected(key, value):
    cfg = _relay_config()
    cfg["fixed"][key] = value
    with pytest.raises(ValueError, match="Ownership|ownership"):
        _run(cfg)
