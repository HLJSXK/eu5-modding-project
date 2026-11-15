"""Topology-based cost budget for a proposed trade allocation kernel; not engine timing."""
import csv
import hashlib
import json
from pathlib import Path
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def budget(locations, countries):
    # Explicit full-path kernel, not counts of emitted Jomini script nodes.
    # Country: I,m,T,W,k writes; T=max(I/m-I,0), k=T/W: 4 arithmetic ops.
    # Pass 1: w=max(B*(1+L),0), W+=w: 4 ops, 2 getter reads, 2 writes.
    # Pass 2: cache 5 powers, sum from 0 (5 adds), q=w*k/s (2 ops),
    # cache 5 shares (5 multiplies), add to 5 existing incomes (5 adds).
    # Pass 2 writes: 5 temporary powers + sum + q + 5 share caches = 12.
    # Added income RHS operations reuse existing income assignments.
    return {
        "location_evaluations": locations,
        "country_refreshes": countries,
        "additional_location_visits": locations,
        "native_getter_reads": 7 * locations + 2 * countries,
        "arithmetic_including_max": 21 * locations + 4 * countries,
        "variable_assignments_and_accumulations": 14 * locations + 5 * countries,
        "guard_checks": 2 * locations + 2 * countries,
    }


def scenarios(human_locations, ai_locations, ai_countries):
    annual = budget(12 * human_locations + ai_locations, 12 + ai_countries)
    return {
        "human_month": budget(human_locations, 1),
        "ai_one_annual_round": budget(ai_locations, ai_countries),
        "default_full_year": annual,
        "default_monthly_average": {k: v / 12 for k, v in annual.items()},
        "all_monthly_or_one_global_initialization": budget(human_locations + ai_locations, ai_countries + 1),
        "proposed_persistent_value_slots": 6 * (human_locations + ai_locations) + 3 * (ai_countries + 1),
    }


def main():
    evidence = ROOT / "docs/analysis/sol_topbar_cost_20261018/counts.json"
    prior = json.loads(evidence.read_text(encoding="utf-8"))
    topology = prior["topology"]
    assert topology["humans"] == [{"tag": "HUN", "locations": 189}]
    result = {
        "analysis_date": "2026-11-14",
        "status": "Proposed algorithm cost budget, not implemented or engine-profiled",
        "primary_evidence": {
            "file": str(evidence.relative_to(ROOT)), "sha256": digest(evidence),
            "original_save": prior["save"], "save_date": prior["save_date"],
            "raw_save_present": Path(prior["save"]).exists(), "topology": topology,
        },
        "kernel": {
            "location_weight": "max(0, local_capacity * (1 + local_capacity_modifier))",
            "trade_pool": "max(0, monthly_trade_income / total_trade_income_coefficient - monthly_trade_income)",
            "local_stratum_income": "weight * (trade_pool / total_weight) * local_power / sum(five eligible non-crown powers)",
            "per_location": budget(1, 0), "per_country": budget(0, 1),
            "persistent_location_values": ["weight", "five trade income caches"],
            "persistent_country_values": ["trade pool", "weight sum", "allocation factor"],
            "scheduling": "One prepass per economic refresh; allocation merged into existing location-income pass. Player monthly, reduced-frequency AI yearly.",
        },
        "primary_scenarios": scenarios(189, topology["ai_locations"], topology["ai_countries"]),
        "export_cross_checks": [],
        "limitations": [
            "Original HUN raw saves absent: topology is retained historical extraction, not a fresh raw-save parse.",
            "CSV exports omit native trade capacity, local estate power and trade income coefficient: no claim about positive-capacity locations or actual branch counts.",
            "Counts describe specified full positive-denominator path. Zero denominator paths must reset income caches; short-circuit savings not assumed.",
            "Reads, arithmetic, assignments and guards are separate dimensions, not additive equivalent CPU costs or Jomini effect-node counts.",
            "Includes no new goods/building/trade-route scans. Native getter internal complexity and modifier cache behavior unknown.",
            "Monthly average is annual amortization, not a monthly peak prediction; native anniversary dates unavailable.",
            "Trade income can change existing solver classification and exact/sweep/fallback branches. 209-case sweep cost changes are excluded.",
            "No millisecond, FPS or overall-percent slowdown can be inferred without in-game A/B profiling.",
            "Value-slot estimate excludes serialization overhead and transient scratch storage; not a byte estimate.",
        ],
    }
    for folder in sorted((ROOT / "data/save_analysis").glob("*HUN*")):
        meta_path, loc_path = folder / "metadata.json", folder / "locations.csv"
        if not meta_path.exists() or not loc_path.exists():
            continue
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        with loc_path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        owned = [r for r in rows if r["owner_tag"] and r["owner_id"]]
        hun = [r for r in owned if r["owner_tag"] == "HUN"]
        if not hun:
            continue
        result["export_cross_checks"].append({
            "folder": folder.name, "date": meta["metadata"].get("date"),
            "version": meta["metadata"].get("version"),
            "original_save_present": Path(meta["source"]).exists(),
            "locations_csv_sha256": digest(loc_path),
            "exported_rows": len(rows), "owned_rows": len(owned),
            "hun_locations": len(hun), "hun_markets": len({r["market_id"] for r in hun}),
            "hun_ranks": {rank: sum(r["rank"] == rank for r in hun) for rank in sorted({r["rank"] for r in hun})},
            "trade_capacity_fields": [k for k in rows[0] if "capacity" in k or "merchant" in k],
        })
    # Baseline schedule and source fingerprints make reruns auditable.
    result["current_source_sha256"] = {
        path: digest(ROOT / path) for path in [
            "src/stable/in_game/common/on_action/SOL_economy_on_actions.txt",
            "scripts/sol_economy_effects_source.py",
            "scripts/sol_country_demand_solver_source.py",
        ]
    }
    (OUT / "counts.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"scenarios": result["primary_scenarios"], "exports": result["export_cross_checks"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
