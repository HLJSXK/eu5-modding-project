"""Sovereign relay physics and immutable experiment controls."""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
import json
import sys
from types import ModuleType

import numpy as np
import pytest

from . import experiment as runtime
from .epsilon_experiment import (
    SOVEREIGN_CAPITAL_RELAY_FIXED, SOVEREIGN_CAPITAL_RELAY_PARENT,
    SOVEREIGN_CAPITAL_RELAY_PROTOCOL, registered_candidate,
)
from .test_domestic_market_relay import ARCHIVE, EXPERIMENTS, _prepare, _relay_config, _run, _source, _world
from .test_preemption_hysteresis import ROOT, _config
from .test_regional_merchant_network import FROZEN_SHA256
from .test_structural import SPEC

DOCS = EXPERIMENTS / "sovereign_capital_relay_20261122"
REPLAY = EXPERIMENTS / "epsilon_slowdown/replay/sovereign_capital_relay"
PARENT = ROOT / SOVEREIGN_CAPITAL_RELAY_PARENT


def _sovereign_config():
    cfg = _config()
    cfg["fixed"].update(SOVEREIGN_CAPITAL_RELAY_FIXED)
    cfg["disabled_rules"] = []
    return cfg


def _candidates(run, sim):
    native = sim.market_x - sim.merchant_external_delta
    heat = np.where(sim.origin_market_mask, 20., native)
    return [row for row in run._sovereign_capital_relay_candidates(sim, heat, native, 20.)
            if row[0] == 0]


def test_frozen_files_historical_controls_and_candidate_identity():
    assert len(FROZEN_SHA256) == 10
    for rel, digest in FROZEN_SHA256.items():
        assert sha256((ROOT / rel).read_bytes()).hexdigest() == digest, rel
    assert runtime.freeze_status()[0] is True
    enclave_docs = EXPERIMENTS / "intercontinental_enclave_relay_20261122"
    enclave_replay = EXPERIMENTS / "epsilon_slowdown/replay/intercontinental_enclave_relay"
    country_cap_docs = EXPERIMENTS / "country_incumbency_cap_20261124"
    country_cap_replay = EXPERIMENTS / "epsilon_slowdown/replay/country_incumbency_cap"
    newer = {enclave_docs, enclave_replay, country_cap_docs, country_cap_replay}
    historical = sorted(p for p in EXPERIMENTS.rglob("*") if p.name in ("config.json", "protocol.json")
                        and not ({DOCS, REPLAY} | newer).intersection(p.parents))
    identities = "".join(f"{p.relative_to(EXPERIMENTS).as_posix()} {sha256(p.read_bytes()).hexdigest()}\n"
                         for p in historical)
    # Includes the 68 registered controls and the pre-existing Plan B replay config copy.
    assert len(historical) == 69
    assert sha256(identities.encode()).hexdigest() == "8128ca5a94552ab5e959957b17df2e6ce94274400d0606649704bab0fb0734f5"
    parent = json.loads((PARENT / "run_started.json").read_bytes())
    cfg, protocol = registered_candidate(parent["config"], DOCS / "protocol.json")
    assert protocol["version"] == SOVEREIGN_CAPITAL_RELAY_PROTOCOL
    archived = ROOT / "tmp/sovereign_capital_relay_full_20261122_run1/run_started.json"
    assert protocol["runtime_hash"] == json.loads(archived.read_bytes())["runtime_hash"]
    assert protocol["source_runtime_hash"] == parent["runtime_hash"]
    assert cfg == {**parent["config"], "fixed": {**parent["config"]["fixed"], **SOVEREIGN_CAPITAL_RELAY_FIXED},
                   "disabled_rules": []}


@pytest.mark.parametrize(("archive", "mode", "disabled"), [
    (PARENT, "legacy", True),
    (PARENT, "sovereign_capital_relay", True),
    (ARCHIVE, "domestic_market_relay", False),
])
def test_compatibility_with_archived_runtime_bit_for_bit(monkeypatch, archive, mode, disabled):
    source_bundle = json.loads((archive / "source_bundle.json").read_bytes())
    manifest = json.loads((archive / "run_started.json").read_bytes())
    assert source_bundle["runtime_hash"] == manifest["runtime_hash"]
    with monkeypatch.context() as patch:
        for name in ("structural", "local_excitable"):
            key = f"{__package__}.{name}"
            module = ModuleType(key)
            module.__file__ = f"{archive}/source_bundle.json/{name}.py"
            patch.setitem(sys.modules, key, module)
            saved = source_bundle["files"][f"tools/obsession_sim/{name}.py"]
            assert sha256(saved["source"].encode()).hexdigest() == saved["sha256"]
            exec(compile(saved["source"], module.__file__, "exec"), module.__dict__)
            if name == "structural":
                archived_class = module.StructuralRun
        old_cfg = _relay_config() if archive == ARCHIVE else _config()
        old_cfg["disabled_rules"] = ["ownership"] if disabled else []
        graph, timeline = _world(center_own=True)
        old = archived_class(graph, timeline, old_cfg, SPEC,
                             end_month=24, mechanics_only=True, frames_every=1)
    new_cfg = _sovereign_config() if mode == "sovereign_capital_relay" else deepcopy(old_cfg)
    new_cfg["disabled_rules"] = old_cfg["disabled_rules"]
    new_cfg["fixed"]["ownership_mode"] = mode
    new = _run(new_cfg, center_own=True)
    for run in (old, new):
        tea = _source(run, "origin")
        _prepare(run, tea)
        coffee = run.sims["coffee"]
        coffee.x[0] = 30.
        coffee.market_x[run.state.market[0]] = 30.
        _prepare(run, coffee)
        directions = {row["source"]["direction"] for sim in (tea, coffee) for row in sim.input_log
                      if row["type"] == "ownership"}
        assert directions == (set() if disabled else {"domestic_inbound", "capital_to_enclave_outbound"})
        run.run()
    assert new.ledger == old.ledger
    for good, now in new.sims.items():
        then = old.sims[good]
        for field in ("x", "fatigue", "market_x", "market_fatigue", "market_strength"):
            assert np.asarray(getattr(now, field)).tobytes() == np.asarray(getattr(then, field)).tobytes(), field
        for field in ("frames", "fatigue_frames", "U", "nonlocal_log", "input_log",
                      "merchant_market_ledger", "merchant_market_pending", "seen_ownership"):
            assert getattr(now, field) == getattr(then, field), field
        assert type(now.U) is int
        assert now.contact_rng.getstate() == then.contact_rng.getstate()
        assert now.ownership_rng.getstate() == then.ownership_rng.getstate()


def test_contiguous_customs_require_live_location_heat():
    run = _run(_sovereign_config(), contig=True, center_own=True)
    sim = _source(run, "origin")
    assert run._capital_connected[5]
    assert not _candidates(run, sim)
    sim.x[5] = 20.
    sim.origin_market_mask[:] = False
    rows = _candidates(run, sim)
    assert len(rows) == 1
    _, cap, _, witness, sources, effective, raw, direction = rows[0]
    assert (cap, witness, sources, direction) == (0, 5, [int(run.state.market[5])], "domestic_inbound")
    assert raw == pytest.approx(8. / run.country_population[0])
    assert effective == pytest.approx(.04 * raw)


def test_colonial_customs_and_live_land_share_one_capital_target_with_no_market_pulse():
    run = _run(_sovereign_config(), center_own=True)
    sim = _source(run, "origin")
    assert not run._capital_connected[5] and sim.eff(5) == 0.
    sim.x[2] = 20.
    rows = _candidates(run, sim)
    assert len(rows) == 1
    _, cap, market, witness, sources, effective, raw, direction = rows[0]
    assert (cap, market, witness, direction) == (0, int(run.state.market[0]), 6, "domestic_inbound")
    assert sources == sorted(map(int, run.state.market[[2, 5]]))
    assert raw == pytest.approx((9. + 19.) / run.country_population[0])
    assert effective == pytest.approx((.04 * 9. + .25 * 19.) / run.country_population[0])
    sim.zone_mask[cap] = True
    assert not _candidates(run, sim)
    sim.zone_mask[cap] = False
    _prepare(run, sim)
    assert sim.eff(cap) == 1.3
    assert not sim.merchant_market_pending
    assert not sim.merchant_market_ledger
    assert sim.ownership_calls == sim.ownership_acceptances == {("domestic_inbound", 0, 0): 1}
    sim.x[cap] = 20.
    assert not _candidates(run, sim)


@pytest.mark.parametrize("source", ["origin", "hot"])
def test_single_port_in_foreign_market_cannot_send_inbound(source):
    run = _run(_sovereign_config())
    sim = _source(run, source)
    assert not run._capital_connected[5]
    assert run._ownership_center_owner[run.state.market[5]] != run.state.owner[5]
    assert not _candidates(run, sim)


def test_outbound_requires_live_capital_and_native_home_market_and_uses_largest_enclave():
    run = _run(_sovereign_config(), center_own=True)
    sim = _source(run, "origin", node=0)
    cap_market = int(run.state.market[0])
    colony_market = int(run.state.market[5])
    assert run._capital_connected[2]
    assert run._ownership_group_index[2] not in sim.ownership_outbound
    sim.x[0] = 20.
    assert not _candidates(run, sim)
    sim.market_x[cap_market] = 20.
    sim.merchant_external_delta[cap_market] = .01
    assert not _candidates(run, sim)
    sim.merchant_external_delta[cap_market] = 0.
    sim.x[0] = 19.99
    assert not _candidates(run, sim)
    sim.x[0] = 20.
    sim.market_x[colony_market] = 20.
    assert not _candidates(run, sim)
    sim.market_x[colony_market] = 0.
    rows = _candidates(run, sim)
    assert len(rows) == 1
    _, target, market, witness, sources, effective, raw, direction = rows[0]
    assert (target, market, witness, sources, direction) == (
        5, colony_market, 0, [cap_market], "capital_to_enclave_outbound")
    assert not run._capital_connected[target]
    assert raw == pytest.approx(19. / run.country_population[0])
    assert effective == pytest.approx(.20 * raw)
    _prepare(run, sim)
    assert sim.eff(5) == 1.3 and sim.eff(6) == sim.eff(4) == sim.eff(2) == 0.
    assert len(sim.merchant_market_ledger) == 1
    event = sim.merchant_market_ledger[0]
    assert (event["channel"], event["requested"], event["delivery_month"]) == ("ownership", .15, 1)
    sim.consume_merchant_market_receipts()
    assert sim.market_x[market] == 0.
    sim.t += 1
    sim.consume_merchant_market_receipts()
    assert sim.market_x[market] == .15
    assert sim.market_x[market] - sim.merchant_external_delta[market] == 0.
    assert type(sim.U) is int


def test_zero_enclave_pulse_keeps_location_delivery():
    cfg = _sovereign_config()
    cfg["fixed"]["ownership_enclave_market_pulse"] = 0
    run = _run(cfg)
    sim = _source(run, "hot", node=0)
    _prepare(run, sim)
    assert sim.eff(5) == 1.3
    assert not sim.merchant_market_pending


@pytest.mark.parametrize("key", tuple(k for k in SOVEREIGN_CAPITAL_RELAY_FIXED if k != "ownership_mode"))
@pytest.mark.parametrize("value", [True, float("nan"), float("inf"), float("-inf"), "0.1", None, -1])
def test_invalid_numeric_parameters_rejected(key, value):
    cfg = _sovereign_config()
    cfg["fixed"][key] = value
    with pytest.raises(ValueError, match="Ownership|ownership"):
        _run(cfg)


@pytest.mark.parametrize(("key", "value"), [
    ("ownership_location_pulse", 0), ("ownership_location_pulse", 6),
    ("ownership_enclave_market_pulse", 6), ("ownership_land_inbound_scale", 1.01),
    ("ownership_colonial_inbound_scale", 1.01), ("ownership_enclave_outbound_scale", 1.01),
])
def test_parameters_above_bounds_rejected(key, value):
    cfg = _sovereign_config()
    cfg["fixed"][key] = value
    with pytest.raises(ValueError, match="Ownership|ownership"):
        _run(cfg)
