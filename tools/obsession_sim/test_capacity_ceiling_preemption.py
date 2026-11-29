"""Unit and invariant tests for capacity-ceiling preemption and settled habit memory."""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from . import experiment as runtime
from .local_excitable import excitable_substep
from .structural import StructuralRun
from .test_regional_merchant_network import FROZEN_SHA256
from .test_structural import CONFIG, SPEC, chain_world
from .worlds import Timeline

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/design/obsession/experiments/capacity_ceiling_preemption_20261119"
PROTOCOL_PATH = DOCS / "protocol.json"


def _local_config(*, capacity_ceiling: bool) -> dict:
    base_cfg = json.loads((DOCS / "config.json").read_text(encoding="utf-8"))
    cfg = deepcopy(CONFIG)
    cfg["params"] = deepcopy(base_cfg["params"])
    cfg["profiles"] = deepcopy(base_cfg["profiles"])
    cfg["wine_background"] = deepcopy(base_cfg["wine_background"])
    cfg["origin_markets"] = {"coffee": [], "tea": [], "tobacco": []}
    for key in (
        "execution_mode",
        "local_excitable",
        "local_excitable_T",
        "local_excitable_eps",
        "local_excitable_h",
        "fatigue_rule",
        "coffee_fatigue_affinity_normalization",
        "coffee_hot_fatigue_multiplier",
        "market_internal_mode",
        "market_count_threshold",
        "market_count_per_location",
        "market_output_curve",
        "market_phase_gain",
        "market_cooling_coefficient",
        "market_cooling_delta_scale",
        "market_time_scale",
        "market_natural_cooling_scale",
        "any_hot_adjacency",
        "any_hot_J",
        "market_tradition",
        "full_fatigue_receiving_gate",
        "endogenous_time_scale",
        "merchant_market_pulse",
        "merchant_market_wake",
        "merchant_market_receipt_gain",
        "market_positive_output",
        "market_heat_level_rate",
        "merchant_market_live_source",
        "merchant_location_pulse",
        "market_low_heat_fatigue_floor",
    ):
        cfg["fixed"][key] = deepcopy(base_cfg["fixed"][key])
    cfg["fixed"]["origin_start"] = [1440, 1441]
    if capacity_ceiling:
        for key in (
            "preemption_mode",
            "preemption_k_min",
            "preemption_b_mid",
            "preemption_power",
            "preemption_subthreshold_cap",
            "habit_fatigue_ref",
            "capacity_fatigue_floor",
            "market_stage3_fatigue_floor",
        ):
            cfg["fixed"][key] = deepcopy(base_cfg["fixed"][key])
    return cfg


def test_frozen_files_and_live_protocol_hash():
    for rel, expected in FROZEN_SHA256.items():
        actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        assert actual == expected, rel
    assert runtime.freeze_status()[0] is True
    protocol = json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))
    historical = ROOT / "tmp/capacity_ceiling_preemption_full_20261119_run2/run_started.json"
    assert protocol["runtime_hash"] == json.loads(historical.read_text(encoding="utf-8"))["runtime_hash"]
    assert protocol["config_sha256"] == hashlib.sha256((DOCS / "config.json").read_bytes()).hexdigest()


def test_legacy_preemption_equivalence():
    g, snap = chain_world(4)
    g.attrs["region"][:] = ["france_region"] * 4
    for name in snap["locations"]:
        snap["locations"][name]["religion"] = "catholic"
    faiths = {"catholic": "christian", "sunni": "muslim"}

    cfg_omitted = _local_config(capacity_ceiling=False)
    cfg_explicit = _local_config(capacity_ceiling=False)
    cfg_explicit["fixed"]["preemption_mode"] = "legacy"

    r1 = StructuralRun(g, Timeline(g, [snap], kind="R", faith_groups=faiths), cfg_omitted, SPEC, end_month=36, mechanics_only=True)
    r2 = StructuralRun(g, Timeline(g, [snap], kind="R", faith_groups=faiths), cfg_explicit, SPEC, end_month=36, mechanics_only=True)
    for r in (r1, r2):
        r.sims["coffee"].open_wave("test")
        r.sims["coffee"].inject(0, 35.0, "event", {})
        r.sims["tea"].open_wave("test")
        r.sims["tea"].inject(0, 35.0, "event", {})
    r1.run()
    r2.run()

    for good in ("coffee", "tea", "tobacco"):
        assert np.array_equal(r1.sims[good].x, r2.sims[good].x)
        assert np.array_equal(r1.sims[good].fatigue, r2.sims[good].fatigue)
        assert np.array_equal(r1.sims[good].market_x, r2.sims[good].market_x)
        assert r1.sims[good].U == r2.sims[good].U


def test_excitable_substep_capacity_domain_invariance():
    T = 0.06
    zs = np.linspace(0.0, 1.0, 101)[:, None, None]
    fs = np.linspace(0.0, 0.50, 26)[None, :, None]
    Ks = np.linspace(0.30, 1.0, 36)[None, None, :]
    for ban in (1.0, 1.5):
        for A in (0.0, 1.0, 2.0):
            for b_sub in (0.0, 0.55):
                nz, nf, _ = excitable_substep(
                    zs, fs, h=0.4, heps=0.4 * 0.00175, T=T, A=A, ban=ban, barrier=b_sub,
                    rule="retain", capacity=Ks, subthreshold_only_barrier=True, capacity_fatigue_scale=0.06,
                )
                assert np.all(np.isfinite(nz)) and np.all(np.isfinite(nf))
                assert np.min(nz) >= -1e-12 and np.max(nz) <= 1.0 + 1e-12
                assert np.min(nf) >= -1e-12 and np.max(nf) <= 1.0 + 1e-12


def _run_coupled_tea_case(*, region: str, religion: str, active_coffee: bool, post_coffee_fatigue: float) -> tuple[float, float, int, int, int]:
    g, snap = chain_world(3)
    g.attrs["region"][:] = [region] * 3
    for name in snap["locations"]:
        snap["locations"][name]["religion"] = religion
    faiths = {"catholic": "christian", "sunni": "muslim"}
    cfg = _local_config(capacity_ceiling=True)
    run = StructuralRun(g, Timeline(g, [snap], kind="R", faith_groups=faiths), cfg, SPEC, end_month=180, mechanics_only=True)
    cof = run.sims["coffee"]
    tea = run.sims["tea"]
    cof.open_wave("test")
    tea.open_wave("test")
    if active_coffee:
        cof.x[:] = 55.0
        cof.shared_country[:] = 55.0
        cof.market_x[:] = 90.0
    elif post_coffee_fatigue > 0.0:
        cof.x[:] = 0.0
        cof.shared_country[:] = 0.0
        cof.fatigue[:] = post_coffee_fatigue
        cof.shared_country_fatigue[:] = post_coffee_fatigue
    cof.refresh_aggregates()
    # Provide an active tea market + initial push (mirroring 5:london tea market)
    tea.market_x[:] = 85.0
    tea.inject(0, 12.0, "contact", {"market": 0, "facts": []})
    run.run()
    return (
        float(cof.x[0]),
        float(tea.x[0]),
        int(tea.threshold_arrival[20][0]),
        int(tea.threshold_arrival[45][0]),
        int(tea.threshold_arrival[70][0]),
    )


def test_capacity_ceiling_active_rival_and_settled_habit_differentiation():
    # 1. Active coffee in non-wine Christian region (England-like): tea reaches Stage 2 (>= 20) but stays < 45 and leaves coffee uncrushed
    eng_cof, eng_x, t20, t45, _ = _run_coupled_tea_case(region="great_britain_region", religion="catholic", active_coffee=True, post_coffee_fatigue=0.0)
    assert eng_cof >= 70.0 and 25.0 <= eng_x < 40.0 and t20 >= 0 and t45 == -1

    # 1b. Active coffee + wine_background=30 (France-like): Stage-2 tea does not crush coffee either
    fra_cof, fra_x, t20_fw, t45_fw, _ = _run_coupled_tea_case(region="france_region", religion="catholic", active_coffee=True, post_coffee_fatigue=0.0)
    assert fra_cof >= 70.0 and 25.0 <= fra_x < 40.0 and t20_fw >= 0 and t45_fw == -1

    # 2. Settled coffee fatigue in non-wine Christian region (18c England/N.Germany): single habit B<=0.56 opens K=100 and surges >= 70
    _, _, t20_p, _, t70_p = _run_coupled_tea_case(region="great_britain_region", religion="catholic", active_coffee=False, post_coffee_fatigue=0.08)
    assert t20_p >= 0 and t70_p >= 0

    # 3. Settled coffee fatigue (Christian ~0.075) + wine_background=30 (post-coffee France/Italy): held strictly < 45
    _, _, t20_f, t45_f, _ = _run_coupled_tea_case(region="france_region", religion="catholic", active_coffee=False, post_coffee_fatigue=0.075)
    assert t20_f >= 0 and t45_f == -1

    # 4. Settled Muslim coffee fatigue (Anatolia/Persia): held strictly < 45 forever
    _, _, t20_m, t45_m, _ = _run_coupled_tea_case(region="anatolia_region", religion="sunni", active_coffee=False, post_coffee_fatigue=0.35)
    assert t20_m >= 0 and t45_m == -1


def test_single_habit_wine_bit_identical_to_legacy():
    g, snap = chain_world(4)
    g.attrs["region"][:] = ["france_region"] * 4
    for name in snap["locations"]:
        snap["locations"][name]["religion"] = "catholic"
    faiths = {"catholic": "christian", "sunni": "muslim"}

    cfg_leg = _local_config(capacity_ceiling=False)
    cfg_cap = _local_config(capacity_ceiling=True)
    r_leg = StructuralRun(g, Timeline(g, [snap], kind="R", faith_groups=faiths), cfg_leg, SPEC, end_month=72, mechanics_only=True)
    r_cap = StructuralRun(g, Timeline(g, [snap], kind="R", faith_groups=faiths), cfg_cap, SPEC, end_month=72, mechanics_only=True)
    for r in (r_leg, r_cap):
        r.sims["tea"].open_wave("test")
        r.sims["tea"].market_x[:] = 80.0
        r.sims["tea"].inject(0, 12.0, "contact", {"market": 0, "facts": []})
    r_leg.run()
    r_cap.run()

    for good in ("coffee", "tea", "tobacco"):
        assert np.array_equal(r_leg.sims[good].x, r_cap.sims[good].x)
        assert np.array_equal(r_leg.sims[good].fatigue, r_cap.sims[good].fatigue)
        assert np.array_equal(r_leg.sims[good].market_x, r_cap.sims[good].market_x)
        assert np.array_equal(r_leg.sims[good].market_fatigue, r_cap.sims[good].market_fatigue)
