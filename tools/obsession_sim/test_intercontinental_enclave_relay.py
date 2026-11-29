"""Registered Plan B2.1 physics and archive compatibility."""
from hashlib import sha256
import json
import sys
from types import ModuleType

import numpy as np
import pytest

from . import experiment as runtime
from .epsilon_experiment import (
    INTERCONTINENTAL_ENCLAVE_RELAY_FIXED as FIXED,
    INTERCONTINENTAL_ENCLAVE_RELAY_PARENT,
    INTERCONTINENTAL_ENCLAVE_RELAY_PROTOCOL,
    registered_candidate,
)
from .publish_merchant_replay import intercontinental_enclave_promotion
from .structural import StructuralRun
from .test_domestic_market_relay import ARCHIVE, EXPERIMENTS, _prepare, _source, _world
from .test_preemption_hysteresis import ROOT, _config
from .test_regional_merchant_network import FROZEN_SHA256
from .test_sovereign_capital_relay import _candidates
from .test_structural import SPEC

MODE = FIXED["ownership_mode"]
DOCS = EXPERIMENTS / "intercontinental_enclave_relay_20261122"
REPLAY = EXPERIMENTS / "epsilon_slowdown/replay" / MODE
COUNTRY_CAP_DOCS = EXPERIMENTS / "country_incumbency_cap_20261124"
COUNTRY_CAP_REPLAY = EXPERIMENTS / "epsilon_slowdown/replay/country_incumbency_cap"
RUN = "tmp/intercontinental_enclave_relay_full_20261122_run1"
PARENT = ROOT / INTERCONTINENTAL_ENCLAVE_RELAY_PARENT
SOVEREIGN = ROOT / "tmp/sovereign_capital_relay_full_20261122_run1"
OUTBOUND = "capital_to_enclave_outbound"


def _candidate_config():
    cfg = _config()
    cfg["fixed"].update(FIXED)
    cfg["disabled_rules"] = []
    return cfg


def _run(cfg=None, *, continent="africa", **world):
    graph, timeline = _world(**world)
    graph.attrs["continent"][:] = ["europe"] * 5 + [continent] * 3
    return StructuralRun(graph, timeline, cfg or _candidate_config(), SPEC,
                         end_month=24, mechanics_only=True, frames_every=1)


def test_frozen_controls_and_candidate_identity():
    assert len(FROZEN_SHA256) == 10
    for rel, digest in FROZEN_SHA256.items():
        assert sha256((ROOT / rel).read_bytes()).hexdigest() == digest, rel
    assert runtime.freeze_status()[0] is True
    historical = sorted(p for p in EXPERIMENTS.rglob("*") if p.name in ("config.json", "protocol.json")
                        and not {DOCS, REPLAY, COUNTRY_CAP_DOCS, COUNTRY_CAP_REPLAY}.intersection(p.parents))
    identities = "".join(f"{p.relative_to(EXPERIMENTS).as_posix()} {sha256(p.read_bytes()).hexdigest()}\n"
                         for p in historical)
    assert len(historical) == 72
    assert sha256(identities.encode()).hexdigest() == "00f52618a0bfc5d376d3c9967fc8599db599c008b84a3758768b447519703361"
    parent = json.loads((PARENT / "run_started.json").read_bytes())
    cfg, protocol = registered_candidate(parent["config"], DOCS / "protocol.json")
    assert protocol["version"] == INTERCONTINENTAL_ENCLAVE_RELAY_PROTOCOL
    assert protocol["runtime_hash"] == json.loads((ROOT / RUN / "run_started.json").read_bytes())["runtime_hash"]
    assert protocol["source_runtime_hash"] == parent["runtime_hash"]
    assert cfg == {**parent["config"], "fixed": {**parent["config"]["fixed"], **FIXED}, "disabled_rules": []}


@pytest.mark.parametrize(("archive", "mode"), [
    (PARENT, "legacy"), (PARENT, MODE), (ARCHIVE, "domestic_market_relay"),
    (SOVEREIGN, "sovereign_capital_relay"),
])
def test_archive_compatibility_bit_for_bit(monkeypatch, archive, mode):
    bundle = json.loads((archive / "source_bundle.json").read_bytes())
    manifest = json.loads((archive / "run_started.json").read_bytes())
    assert bundle["runtime_hash"] == manifest["runtime_hash"]
    fixture = _config()
    old_cfg = {**manifest["config"], **{key: fixture[key] for key in ("origin_markets", "initial_customs")}}
    with monkeypatch.context() as patch:
        for name in ("structural", "local_excitable"):
            key = f"{__package__}.{name}"
            module = ModuleType(key)
            module.__file__ = f"{archive}/source_bundle.json/{name}.py"
            patch.setitem(sys.modules, key, module)
            saved = bundle["files"][f"tools/obsession_sim/{name}.py"]
            assert sha256(saved["source"].encode()).hexdigest() == saved["sha256"]
            exec(compile(saved["source"], module.__file__, "exec"), module.__dict__)
            if name == "structural":
                archived_class = module.StructuralRun
        graph, timeline = _world(center_own=True)
        graph.attrs["continent"][:] = ["europe"] * 5 + ["africa"] * 3
        old = archived_class(graph, timeline, old_cfg, SPEC,
                             end_month=24, mechanics_only=True, frames_every=1)
    new_cfg = old_cfg
    if mode == MODE:
        new_cfg = {**new_cfg, "fixed": {**new_cfg["fixed"], **FIXED}}
    new = _run(new_cfg, center_own=True)
    for run in (old, new):
        _prepare(run, _source(run, "origin"))
        coffee = run.sims["coffee"]
        coffee.x[0] = 30.
        coffee.market_x[run.state.market[0]] = 30.
        _prepare(run, coffee)
        directions = {row["source"]["direction"] for sim in run.sims.values() for row in sim.input_log
                      if row["type"] == "ownership"}
        assert directions == (set() if archive == PARENT else {"domestic_inbound", OUTBOUND})
        run.run()
    assert new.ledger == old.ledger
    for good, now in new.sims.items():
        then = old.sims[good]
        for field in ("x", "fatigue", "market_x", "market_fatigue", "market_strength"):
            assert np.asarray(getattr(now, field)).tobytes() == np.asarray(getattr(then, field)).tobytes(), field
        for field in ("frames", "fatigue_frames", "U", "input_log", "nonlocal_log", "merchant_market_ledger",
                      "merchant_market_pending", "seen_ownership"):
            assert getattr(now, field) == getattr(then, field), field
        assert type(now.U) is int
        assert now.contact_rng.getstate() == then.contact_rng.getstate()
        assert now.ownership_rng.getstate() == then.ownership_rng.getstate()
        if archive == SOVEREIGN:
            assert now.ownership_calls == then.ownership_calls
            assert now.ownership_acceptances == then.ownership_acceptances


@pytest.mark.parametrize("continent", ["europe", "africa", "asia"])
def test_outbound_requires_an_intercontinental_enclave_and_live_capital(continent):
    run = _run(continent=continent, center_own=True)
    sim = _source(run, "origin", node=0)
    assert not run._capital_connected[5]
    assert not _candidates(run, sim)
    sim.x[0] = 20.
    assert not _candidates(run, sim)
    cap_market = run.state.market[0]
    sim.market_x[cap_market] = 20.
    sim.merchant_external_delta[cap_market] = .01
    assert not _candidates(run, sim)
    sim.merchant_external_delta[cap_market] = 0.
    rows = _candidates(run, sim)
    if continent == "europe":
        assert not rows
        assert run._ownership_group_index[5] not in sim.ownership_outbound
    else:
        [row] = rows
        c, target, market, witness, sources, effective, raw, direction = row
        assert (c, target, market, witness, sources, direction) == (
            0, 5, int(run.state.market[5]), 0, [int(cap_market)], OUTBOUND)
        assert raw == pytest.approx(16. / run.country_population[0])
        assert effective == pytest.approx(.20 * raw)
        _prepare(run, sim)
        assert sim.eff(target) == 1.3
    assert type(sim.U) is int


@pytest.mark.parametrize("capital", [-1, 3])
def test_outbound_index_omits_groups_without_a_valid_owned_capital(capital):
    run = _run()
    run.state.capitals[0] = capital
    run._apply_ownership_relay_state(component_changed=True)
    for sim in run.sims.values():
        assert run._ownership_group_index[5] not in sim.ownership_outbound


def test_outbound_caps_location_pulse_and_keeps_market_receipts_until_contact_is_hot(monkeypatch):
    run = _run(center_own=True)
    sim = _source(run, "hot", node=0)
    market = int(run.state.market[5])
    _prepare(run, sim)
    assert sim.eff(5) == 1.3
    sim.t += 1
    sim.consume_merchant_market_receipts()
    assert sim.market_x[market] == .15

    def unexpected_injection(*args, **kwargs):
        pytest.fail("Stage-2 enclave received a location injection")

    monkeypatch.setattr(sim, "inject", unexpected_injection)
    sim.x[5] = 20.
    _prepare(run, sim)
    assert sim.eff(5) == 20.
    queued = [row for row in sim.merchant_market_ledger if row["type"] == "merchant_market_queue"]
    assert [(row["requested"], row["location_accepted"], row["delivery_month"]) for row in queued] == [
        (.15, True, 1), (.15, False, 2)]
    key = (OUTBOUND, 0, 5)
    assert sim.ownership_calls[key] == 2 and sim.ownership_acceptances[key] == 1
    sim.t += 1
    sim.consume_merchant_market_receipts()
    sim.fatigue[5] = 1.
    _prepare(run, sim)
    assert not sim.merchant_market_pending
    assert sim.ownership_calls[key] == 3 and sim.ownership_acceptances[key] == 1
    sim.fatigue[5] = 0.
    sim.market_x[market] = 20. + sim.merchant_external_delta[market]
    assert not _candidates(run, sim)


def test_contiguous_custom_needs_live_location_heat():
    run = _run(contig=True, center_own=True)
    sim = _source(run, "origin")
    assert run._capital_connected[5] and not _candidates(run, sim)
    sim.x[5] = 20.
    [row] = _candidates(run, sim)
    assert row[1] == 0
    assert row[5] == pytest.approx(.04 * row[6])


def test_colonial_inbound_only_heats_capital_below_stage2():
    run = _run(center_own=True)
    sim = _source(run, "origin")
    [row] = _candidates(run, sim)
    assert row[1] == 0
    assert row[5] == pytest.approx(.32 * row[6])
    _prepare(run, sim)
    assert sim.eff(0) == 1.3
    assert not sim.merchant_market_ledger
    sim.x[0] = 20.
    assert not _candidates(run, sim)


@pytest.mark.parametrize("source", ["origin", "hot"])
def test_single_port_in_a_foreign_market_cannot_send_inbound(source):
    run = _run()
    sim = _source(run, source)
    assert not run._capital_connected[5]
    assert run._ownership_center_owner[run.state.market[5]] != run.state.owner[5]
    assert not _candidates(run, sim)


@pytest.mark.parametrize("key", [key for key in FIXED if key != "ownership_mode"])
@pytest.mark.parametrize("value", [True, float("nan"), float("inf"), float("-inf"), "0.1", None, -1])
def test_invalid_numeric_parameters_rejected(key, value):
    cfg = _candidate_config()
    cfg["fixed"][key] = value
    with pytest.raises(ValueError, match="Ownership|ownership"):
        _run(cfg)


@pytest.mark.parametrize(("key", "value"), [
    ("ownership_location_pulse", 0), ("ownership_location_pulse", 6),
    ("ownership_enclave_market_pulse", 6), ("ownership_land_inbound_scale", 1.01),
    ("ownership_colonial_inbound_scale", 1.01), ("ownership_enclave_outbound_scale", 1.01),
])
def test_invalid_parameter_bounds_rejected(key, value):
    cfg = _candidate_config()
    cfg["fixed"][key] = value
    with pytest.raises(ValueError, match="Ownership|ownership"):
        _run(cfg)


@pytest.mark.parametrize(("strict", "cumulative", "negatives", "k2_status", "case", "eligible"), [
    (11, 18, 0, "pass", "pass", True),
    (12, 19, 0, "pass", "pass", True),
    (10, 18, 0, "pass", "pass", False),
    (11, 17, 0, "pass", "pass", False),
    (11, 18, 1, "pass", "pass", False),
    (11, 18, 0, "fail", "fail", False),
    (11, 18, 0, "pass", "fail", False),
    (11, 18, 0, "untriggered", "untriggered", False),
])
def test_promotion_requires_all_four_gates(strict, cumulative, negatives, k2_status, case, eligible):
    result = {
        "fit_within_tol": strict / 24, "fit_within_2tol": cumulative / 24, "violations": [None] * negatives,
        "K": [{"id": "K2", "status": k2_status, "pass": k2_status == "pass", "cases": [{"status": case}]}],
    }
    score = dict(strict=strict, cumulative_2tol=cumulative, negative_violations=negatives, K2_status=k2_status)
    assert intercontinental_enclave_promotion(result, score)["eligible"] is eligible


def test_promoted_run_binds_current_selectors_and_default_replay():
    manifest = json.loads((ROOT / RUN / "run_started.json").read_bytes())
    config = (EXPERIMENTS / "current_working_config.json").read_bytes()
    config_hash = sha256(config).hexdigest()
    protocol = json.loads((DOCS / "protocol.json").read_bytes())
    assert config == (DOCS / "config.json").read_bytes()
    assert config_hash == protocol["config_sha256"]
    assert json.loads(config) == manifest["config"]

    baseline = json.loads((EXPERIMENTS / "current_working_baseline.json").read_bytes())
    published = json.loads((EXPERIMENTS / "current_published_run.json").read_bytes())
    pending = json.loads((EXPERIMENTS / "pending_working_candidate.json").read_bytes())
    assert baseline["run"] == published["run"] == published["working_reproduction_run"] == RUN
    assert pending["started_run"] == pending["completed_run"] == RUN
    assert pending["promoted_to_current_working"] is True
    for selector in (baseline, published, pending):
        assert selector["promoted"] is True
        assert selector["config_sha256"] == config_hash
        assert selector["runtime_hash"] == manifest["runtime_hash"] == protocol["runtime_hash"]
        assert f"/{MODE}/?" in selector["animation_url"]
    for selector in (baseline, published):
        assert selector["disabled_rules"] == []
        assert all(selector[key] == value for key, value in FIXED.items())
        assert selector["promotion"]["eligible"] is True
    landing = (REPLAY.parent / "index.html").read_text(encoding="utf-8")
    assert f'url={MODE}/?v={published["animation_version"]}&autoplay=1' in landing

    receipt = json.loads((DOCS / "web_publication/receipt.json").read_bytes())
    assert receipt == json.loads((REPLAY / "publication.json").read_bytes())
    assert receipt["run"] == receipt["current_working_run"] == RUN
    assert receipt["promoted"] is True and receipt["promotion"]["eligible"] is True


def test_plan_a_promotion_backup_is_intact():
    backup = DOCS / "web_publication/promotion_before"
    plan_a = EXPERIMENTS / "domestic_market_relay_20261121/web_publication/promotion_before"
    for name in ("current_working_baseline.json", "current_working_config.json", "current_published_run.json",
                 "pending_working_candidate.json", "index.html"):
        assert (backup / name).read_bytes() == (plan_a / name).read_bytes(), name
    baseline = json.loads((backup / "current_working_baseline.json").read_bytes())
    assert ROOT / baseline["run"] == PARENT
    assert b'url=preemption_hysteresis/?' in (backup / "index.html").read_bytes()
