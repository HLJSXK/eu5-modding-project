"""Unit and invariance tests for R-mode regional merchant network binding."""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from . import experiment as runtime
from .graph import load_json
from .regional_merchant_archive import FORMAT_VERSION, load_regional_merchant_archive
from .structural import StructuralRun
from .test_structural import CONFIG, SPEC, tiny_world
from .worlds import Timeline, religion_groups

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/design/obsession/experiments/regional_merchant_network_20261119"
PARENT_RUN = ROOT / "tmp/market_low_heat_fatigue_full_20261118"
ARCHIVE_PATH = DOCS / "regional_merchant_archive.json.gz"
SUMMARY_PATH = DOCS / "archive_extraction_summary.json"
PROTOCOL_PATH = DOCS / "protocol.json"

FROZEN_SHA256 = {
    "tools/obsession_sim/acceptance_spec.json": "274c3da3a874673ed41504a3c69bd39ff1c904f9e26d1b55beb97b980a913fa3",
    "tools/obsession_sim/regional_targets.json": "44efca22b948e05f5fe9fadb22ac0f92d5519f506ead5a11fde77fe711e88426",
    "tools/obsession_sim/world_facts.json": "b04deedd715ace31f5aa680c694275a6b54ebc53980cbf8cb40600e810d3dd5f",
    "tools/obsession_sim/structural_config.json": "58f5fe3f56fd9c539cbb49b8ff8ea6e9331236cb8ee75fc35267af3638b6ab8d",
    "tools/obsession_sim/world_priors.json": "67af8e32a6579af21cc30858cc0f5c4aa83c623a1a759601696f7df9042d164f",
    "tools/obsession_sim/frozen_manifest.json": "877942733a00454d9c0a3723f37594e36f55e47453abda768bdb7428de1b8254",
    "tools/obsession_sim/single_wave_fit.py": "87ff7fb98564cf24019be94541e22c5e7f50108ff2c87e8ce097013084ddae78",
    "tools/obsession_sim/round2.py": "40204b6976024b4f008b81673eeed99434579ddaed13700d4f6feb9236f3404f",
    "tools/obsession_sim/round3_workflow.py": "0bb4d62c05d245e714cc26ffe3e8c6fa5d4b442e4bcfeecbe98dd4eb4ab154b6",
    "docs/design/obsession/experiments/best_reference2.json": "0a0e8873e2722757fc2c5797d534bf97cb5eb7cf7589b43d44252e9b38b6a8ef",
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _r_inputs(with_archive: bool = True):
    graph = load_json(PARENT_RUN / "inputs/graph/eu5_1337.json")
    r_base = json.loads((PARENT_RUN / "inputs/R_base.json").read_text(encoding="utf-8"))["snapshot"]
    reg = PARENT_RUN / "inputs/registered_world"
    facts = json.loads((reg / "world_facts.json").read_text(encoding="utf-8"))["facts"]
    priors = json.loads((reg / "world_priors.json").read_text(encoding="utf-8"))
    faiths = religion_groups(ROOT / ".eu5-base/reference_game_files/game")
    share = priors["foreign_share_quantiles"][priors["r_common_share_quantile"]]
    arch = load_regional_merchant_archive(ARCHIVE_PATH) if with_archive else None
    return graph, r_base, facts, faiths, share, arch


def test_frozen_metadata_and_helpers_unchanged():
    for rel, expected in FROZEN_SHA256.items():
        assert _sha256(ROOT / rel) == expected, rel
    assert runtime.freeze_status()[0] is True


def test_default_timeline_backward_compatible():
    graph, r_base, facts, faiths, share, _ = _r_inputs(with_archive=False)
    tl = Timeline(
        graph, [r_base], kind="R", facts=facts, seed=0,
        faith_groups=faiths, omit_wc=True, residency_power=share,
    )
    parent_started = json.loads((PARENT_RUN / "run_started.json").read_text(encoding="utf-8"))
    assert tl.hash == parent_started["world_hash"]
    state, changed = tl.at((1698 - 1337) * 12)
    assert changed is True
    assert state.regional_merchants is None


def test_archive_metadata_and_north_germany_diagnostic_counts():
    arch = load_regional_merchant_archive(ARCHIVE_PATH)
    assert arch["format"] == FORMAT_VERSION
    assert arch["source_world_role"] == "prior_source_and_validation"
    assert arch["source_world_id"] == "c681faf6-91c6-45a9-bde4-9d8c22cd321e"
    assert len(arch["snapshots"]) == 51
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    for dt in ("1690.4.1", "1700.4.1"):
        ng = summary["north_germany_audit"][dt]
        assert ng["lubeck_cologne_positive_common"] == 30
        assert ng["lubeck_cologne_foreign_common"] == 18
        assert ng["lubeck_nuremberg_positive_common"] == 9
        assert ng["lubeck_nuremberg_foreign_common"] == 9
    assert any(
        row["c_o"] == "1790" and row["capital"] == "bremen" and row["r_market_id"] == "0"
        for row in summary["intra_r_north_germany_examples"]
    )
    protocol = json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))
    completed_run_started = json.loads((ROOT / "tmp/regional_merchant_network_full_20261119_run1/run_started.json").read_text(encoding="utf-8"))
    assert protocol["runtime_hash"] == completed_run_started["runtime_hash"] == "1368fe710bbad07258e398658c40231ac58d5796262fc1e41534de7f6286f853"


def test_mapping_invariants_at_1698():
    graph, r_base, facts, faiths, share, arch = _r_inputs(with_archive=True)
    tl = Timeline(
        graph, [r_base], kind="R", facts=facts, seed=0,
        faith_groups=faiths, omit_wc=True, residency_power=share,
        merchant_archive=arch,
    )
    state, _ = tl.at((1698 - 1337) * 12)
    reg = state.regional_merchants
    assert reg is not None
    assert reg["archive_date"] == "1690.4.1"
    name_to_idx = tl.names
    mid = tl.market_index

    # 1. Fixed 128 R markets and bounded weighted shares (splinter normalization)
    assert tl.market_names == arch["market_names"]
    assert all(0 <= e["m_act"] < 128 for e in reg["entries"])
    for rows in reg["by_market"]:
        assert sum(r["arch_share"] for r in rows) <= 1.0 + 1e-12

    # 2. Non-teleportation: NED/CAS@brussels in London (5) keeps v_home=brussels (m_home=8), not madrid
    london_rows = reg["by_market"][mid["5"]]
    brussels_rows = [r for r in london_rows if r["v_home"] == name_to_idx["brussels"]]
    assert len(brussels_rows) == 1
    assert tl.country_names[brussels_rows[0]["c_home"]] == "CAS"
    assert tl.market_names[brussels_rows[0]["m_home"]] == "8"
    assert brussels_rows[0] not in reg["reverse_by_market"][mid["5"]]

    # 3. Projection-port colonial/conquest spillover rejection (LAU in Colombia/Cuxhaven, AQU in Labrador, VER in Kongo)
    snap1690 = next(s for s in arch["snapshots"] if s["date"] == "1690.4.1")
    teyuna_entries = reg["by_market"][mid["102"]]
    assert all(tl.country_names[r["c_home"]] != "LAU" for r in teyuna_entries)
    assert all(tl.country_names[r["c_home"]] != "LAU" for r in reg["by_market"][mid["15"]])
    natsitok_m = str(tl.market_names[state.market[name_to_idx["natsitok"]]])
    assert all("AQU" != tl.country_names[r["c_home"]] for r in reg["by_market"][mid[natsitok_m]])

    # 4. Retained-population scaling: 0-land merchant houses stay 1.0, FRI ~0.975, FRA < 0.7
    fri_row = next(r for r in reg["by_market"][mid["0"]] if r["v_home"] == name_to_idx["groningen"])
    raw_fri = next(e for e in snap1690["entries"] if e["m_act"] == mid["0"] and e["v_home"] == name_to_idx["groningen"])
    assert fri_row["arch_share"] / raw_fri["w_share"] == pytest.approx(0.9749, abs=1e-3)
    fra_row = next(r for r in london_rows if r["v_home"] == name_to_idx["paris"])
    raw_fra = next(e for e in snap1690["entries"] if e["m_act"] == mid["5"] and e["v_home"] == name_to_idx["paris"])
    assert fra_row["arch_share"] / raw_fra["w_share"] < 0.7
    welse_row = next(r for r in reg["by_market"][mid["0"]] if r["v_home"] == name_to_idx["augsburg"])
    raw_welse = next(e for e in snap1690["entries"] if e["m_act"] == mid["0"] and e["v_home"] == name_to_idx["augsburg"])
    assert welse_row["arch_share"] == pytest.approx(raw_welse["w_share"], rel=1e-12)

    # 5. Deduplication with world_facts.json residency via max(res_share, arch_share)
    overlaps = [e for e in reg["entries"] if e["res_facts"] and e["arch_ids"]]
    assert len(overlaps) > 0
    for e in overlaps:
        assert e["share"] == pytest.approx(max(e["res_share"], e["arch_share"]), rel=1e-12)


def test_north_germany_four_directions_and_cold_gates():
    graph, r_base, facts, faiths, share, arch = _r_inputs(with_archive=True)
    tl = Timeline(
        graph, [r_base], kind="R", facts=facts, seed=0,
        faith_groups=faiths, omit_wc=True, residency_power=share,
        merchant_archive=arch,
    )
    cfg = json.loads((DOCS / "config.json").read_text(encoding="utf-8"))
    cfg["origin_markets"] = {"coffee": [], "tea": [], "tobacco": []}
    run = StructuralRun(graph, tl, cfg, SPEC, end_month=4500, seed=0, mechanics_only=True)
    run.state, _ = tl.at((1698 - 1337) * 12)
    run.apply_state()
    state = run.state
    mid = tl.market_index
    m_lub, m_col, m_nur = mid["0"], mid["15"], mid["32"]

    # Helper to probe eligible pairs given custom heat vector
    def probe_pairs(hot_markets):
        heat = np.zeros(len(state.markets))
        for m in hot_markets:
            heat[m] = 25.0
        return run._regional_contact_pairs(state, heat, run.config["params"])

    # (a) Lubeck hot -> Cologne cold & Nuremberg cold
    from_lub = probe_pairs([m_lub])
    lub_to_col = [p for p in from_lub if int(state.market[p[3]]) == m_col]
    lub_to_nur = [p for p in from_lub if int(state.market[p[3]]) == m_nur]
    assert {p[3] for p in lub_to_col} == {
        tl.names["groningen"], tl.names["cologne"]
    }
    assert any("O_arch:1690.4.1:0:lubeck:1566@groningen" in p[5] for p in lub_to_col)
    assert any("O_arch:1690.4.1:15:cologne:1782@lubeck" in p[5] and p[6] == [m_lub] for p in lub_to_col)
    assert len(lub_to_nur) == 1
    assert tl.graph.names[lub_to_nur[0][3]] == "augsburg"
    assert lub_to_nur[0][2] < 0.002  # sparse route

    # (b) Cologne cold vs Cologne hot -> Lubeck
    assert [p for p in probe_pairs([]) if p[0] == m_col] == []
    from_col = probe_pairs([m_col])
    col_to_lub = [p for p in from_col if int(state.market[p[3]]) == m_lub]
    assert any(tl.graph.names[p[3]] == "hamburg" for p in col_to_lub)

    # (c) Nuremberg cold vs Nuremberg hot -> Lubeck
    from_nur = probe_pairs([m_nur])
    nur_to_lub = [p for p in from_nur if int(state.market[p[3]]) == m_lub]
    assert len(nur_to_lub) == 1
    assert tl.graph.names[nur_to_lub[0][3]] == "hamburg"
    assert nur_to_lub[0][2] == pytest.approx(0.00604, abs=5e-4)

    # (d) Hot Sevilla (14) must NEVER let cold Brussels (8) relay Sevilla's heat in reverse to London (5),
    # while hot London (5) delivers Forward to brussels (8), NEVER teleported to madrid.
    from_sev = probe_pairs([mid["14"]])
    assert not any("O_arch:1690.4.1:5:london:1554@brussels" in p[5] for p in from_sev)
    assert not any(int(state.market[p[3]]) == mid["5"] and any(fid.startswith("O_arch:") for fid in p[5]) for p in from_sev)
    from_lon = probe_pairs([mid["5"]])
    brussels_hits = [p for p in from_lon if "O_arch:1690.4.1:5:london:1554@brussels" in p[5]]
    assert len(brussels_hits) == 1 and brussels_hits[0][3] == tl.names["brussels"]
    assert not any(p[3] == tl.names["madrid"] and "O_arch:1690.4.1:5:london:1554@brussels" in p[5] for p in from_lon)


def test_causal_step_hold_across_snapshots():
    graph, r_base, facts, faiths, share, arch = _r_inputs(with_archive=True)
    tl = Timeline(
        graph, [r_base], kind="R", facts=facts, seed=0,
        faith_groups=faiths, omit_wc=True, residency_power=share,
        merchant_archive=arch,
    )
    assert tl.at(0)[0].regional_merchants["archive_date"] == "1338.4.1"
    assert tl.at(4238)[0].regional_merchants["archive_date"] == "1680.4.1"  # 1690-03
    assert tl.at(4239)[0].regional_merchants["archive_date"] == "1690.4.1"  # 1690-04
    assert tl.at(4332)[0].regional_merchants["archive_date"] == "1690.4.1"  # 1698-01
    assert tl.at(4359)[0].regional_merchants["archive_date"] == "1700.4.1"  # 1700-04


def test_synthetic_residency_archive_max_dedup_and_single_pair():
    graph, r_base, facts, faiths, share, arch = _r_inputs(with_archive=True)
    extra_fact = dict(
        id="re_synthetic_fri_lubeck",
        kind="residency",
        actor_tag="FRI",
        location="lubeck",
        start=1685,
        end=1710,
        goods="all",
        fact="Synthetic residency overlap check",
        grade="W-A",
        source="synthetic",
    )
    tl = Timeline(
        graph, [r_base], kind="R", facts=[*facts, extra_fact], seed=0,
        faith_groups=faiths, omit_wc=True, residency_power=share,
        merchant_archive=arch,
    )
    cfg = json.loads((DOCS / "config.json").read_text(encoding="utf-8"))
    cfg["origin_markets"] = {"coffee": [], "tea": [], "tobacco": []}
    run = StructuralRun(graph, tl, cfg, SPEC, end_month=4500, seed=0, mechanics_only=True)
    run.state, _ = tl.at(4332)
    run.apply_state()
    heat = np.zeros(len(run.state.markets))
    heat[tl.market_index["0"]] = 25.0
    pairs = run._regional_contact_pairs(run.state, heat, run.config["params"])
    fri_pairs = [p for p in pairs if p[3] == tl.names["groningen"] and p[0] == tl.market_index["0"]]
    assert len(fri_pairs) == 1
    assert "re_synthetic_fri_lubeck" in fri_pairs[0][5]
    assert "O_arch:1690.4.1:0:lubeck:1566@groningen" in fri_pairs[0][5]
    assert fri_pairs[0][2] == pytest.approx(0.01934, abs=2e-4)
