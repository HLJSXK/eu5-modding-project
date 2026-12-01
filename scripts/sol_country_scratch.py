"""Country fields owned by one solve, old-save migration, and the human panel."""
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from sol_substitution_profile import load_jtg_profile


ESTATES = ("nobles", "clergy", "burghers", "commoners", "tribesmen")
ROWS = (*ESTATES[:3], "lower")
CLASSES = range(1, 5)
RAW_BASE_INPUTS = tuple(f"sol_country_base_spending_{e}" for e in (*ESTATES, "lower"))

SOLVER_SCRATCH = (
    *RAW_BASE_INPUTS,
    *(f"sol_{matrix}_{r}_{c}" for matrix in ("m", "original_m") for r in CLASSES for c in CLASSES),
    *(f"sol_{field}_{c}" for c in CLASSES for field in (
        "b", "pivot_abs", "country_class_count", "country_class_baseline_total",
        "country_class_target_capacity", "country_class_negative_pressure",
        "country_class_residual", "country_class_residual_abs", "country_class_residual_tolerance",
        "country_demand_lhs", "country_class_baseline_lower",
    )),
    *(f"sol_country_class_baseline_spending_{e}_{c}" for e in ESTATES[:3] for c in CLASSES),
    *(f"sol_country_{field}_{e}" for e in ROWS for field in ("share", "class_normalizer", "demand_rhs")),
    *(f"sol_country_demand_target_{e}" for e in (*ESTATES, "lower")),
    *(f"sol_country_baseline_spending_{e}" for e in (*ESTATES, "total")),
    "sol_country_baseline_lower", "sol_country_demand_gate_possible", "sol_country_demand_anchor_count",
    "sol_country_class_balance_weight", "sol_country_class_capacity_floor",
    "sol_country_class_negative_pool", "sol_country_class_negative_pressure_total",
    "sol_demand_scaled_tmp", "sol_demand_eq_tmp", "sol_demand_rhs_adjustment",
    "sol_demand_cell_adjustment", "sol_demand_elimination_factor",
)

RETIRED = (
    "sol_country_demand_selected_objective", "sol_country_demand_selected_average_ratio",
    "sol_country_demand_selected_average_absolute", "sol_country_demand_strategy_objective_6",
    "sol_approx_cached_worst_row", "sol_approx_cached_worst_raw_error", "sol_approx_total_target",
    "sol_approx_cached_total_tolerance", "gls_country_wealth", "gls_control_sum", "gls_pop_all",
    "sol_ls_above_2", "sol_ls_below_2",
    *(f"sol_{field}_{c}" for c in CLASSES for field in (
        "delta", "approx_total_col", "approx_target", "approx_raw", "approx_raw_abs",
        "approx_cached_raw_error", "approx_cached_gate_scale", "approx_cached_gate_tolerance",
    )),
)

# 346c3f0f wrote the approximation workspace; 54b58c45 assessed
# strategies 1..6, including the sixth raw candidate.
HISTORICAL_SOLVER_RETIRED = (
    *(f"sol_approx_{field}" for field in (
        "candidate_valid", "candidate_total_residual", "average_absolute", "average_ratio",
        "gate", "objective", "prediction_error", "total_actual", "total_tolerance",
        "worst_gate_margin", "worst_improvement", "worst_tolerance", "candidate_total_residual_abs",
        "gate_tolerance", "raw_total_actual", "reject_reason", "total_scale",
    )),
    *(f"sol_approx_{field}_{row}" for row in CLASSES for field in (
        "error_ratio", "improvement", "prediction", "ratio", "raw_error", "scale",
        "c", "p", "y", "candidate_abs_error", "target_abs",
    )),
    *(f"sol_approx_{matrix}_{row}_{col}" for matrix in ("a", "g") for row in CLASSES for col in CLASSES),
    *(f"sol_country_demand_strategy_{field}_{strategy}" for strategy in range(1, 7)
      for field in (
          "average_absolute", "average_ratio", "objective", "gate", "total_residual",
          "attempt_count", "candidate_count", "gate_count", "best_average_absolute",
          "best_average_ratio", "best_gate", "best_objective", "best_total_residual", "best_valid_count",
          "reject_kkt", "reject_minimax", "reject_negative", "reject_singular", "reject_total",
          *(f"{measure}_{row}" for row in CLASSES for measure in (
              "factor", "best_factor", "best_improvement", "best_prediction", "gate_fail")),
      )),
)

PANEL_INPUTS = (
    "gls_location_count", "gls_location_scale_sum", "gls_total_income",
    "gls_country_base_spending", "gls_country_liquid_funds",
    *(f"gls_{field}_{e}" for field in ("pop", "income", "building_maintenance") for e in ESTATES),
    *(f"gls_sol_{e}_{field}" for e in ESTATES for field in ("liquid", "base")),
)
PANEL_FIELDS = (*PANEL_INPUTS, "gls_country_location_avg_scale", "gls_country_final_demand_scale_avg")

# JTG includes all 56 base goods. PP additionally ships silk. A save may
# change stacks before migration, so retire the union even on a base target.
RETIRED_EXTERNAL_GOODS = (*load_jtg_profile().goods, "silk")


def render_country_cleanup():
    legacy = tuple(dict.fromkeys((*RETIRED, *HISTORICAL_SOLVER_RETIRED,
                                 *(f"sol_sub_external_{g}" for g in RETIRED_EXTERNAL_GOODS))))
    # Until the first world sweep, a partial save can contain any single field.
    # Afterwards current producers and controller handover have cheap sentinels.
    def admission(warm, complete):
        return [
            "\t\tOR = {",
            *(f"\t\t\thas_variable = {n}" for n in warm),
            "\t\t\tAND = { OR = { has_local_variable = sol_gc_migrating",
            "\t\t\t\tNOT = { has_global_variable = sol_sparse_maps_active_schema } }",
            "\t\t\t\tOR = {",
            *(f"\t\t\t\t\thas_variable = {n}" for n in complete if n not in warm),
            "\t\t\t\t}", "\t\t\t}", "\t\t}",
        ]

    return "\n".join([
        "sol_clear_country_solver_scratch = {",
        *(f"\tremove_variable = {name}" for name in SOLVER_SCRATCH),
        "}", "",
        "sol_clear_ai_panel_stats = {",
        "\tif = { limit = { is_human = no",
        *admission(("gls_location_count",), PANEL_FIELDS), "\t}",
        *(f"\t\tremove_variable = {name}" for name in PANEL_FIELDS),
        "\t}", "}", "",
        "sol_retire_country_scratch = {",
        "\tif = { limit = {",
        *admission(("sol_m_1_1", "sol_approx_candidate_valid", "sol_country_demand_selected_objective",
                    "gls_country_wealth", "sol_ls_above_2", "sol_ls_below_2",
                    "sol_sub_external_amber", "sol_sub_external_silk"), (*legacy, *SOLVER_SCRATCH)),
        "\t}",
        *(f"\t\tremove_variable = {name}" for name in legacy),
        "\t\tsol_clear_country_solver_scratch = yes",
        "\t}",
        "\tsol_clear_ai_panel_stats = yes", "}",
    ])
