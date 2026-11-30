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
    # Each sentinel is written unconditionally by the old producer, except for
    # the two directional rank links, which can occur independently at the ends.
    return "\n".join([
        "sol_clear_country_solver_scratch = {",
        *(f"\tremove_variable = {name}" for name in SOLVER_SCRATCH),
        "}", "",
        "sol_clear_ai_panel_stats = {",
        "\tif = { limit = { is_human = no has_variable = gls_location_count }",
        *(f"\t\tremove_variable = {name}" for name in PANEL_FIELDS),
        "\t}", "}", "",
        "sol_retire_country_scratch = {",
        "\tif = { limit = { OR = { has_variable = sol_sub_external_amber has_variable = sol_sub_external_aromatics "
        "has_variable = sol_sub_external_silk has_variable = sol_m_1_1 "
        "has_variable = sol_country_demand_selected_objective has_variable = gls_country_wealth "
        "has_variable = sol_ls_above_2 has_variable = sol_ls_below_2 } }",
        *(f"\t\tremove_variable = sol_sub_external_{good}" for good in RETIRED_EXTERNAL_GOODS),
        *(f"\t\tremove_variable = {name}" for name in RETIRED),
        "\t\tsol_clear_country_solver_scratch = yes",
        "\t}",
        "\tsol_clear_ai_panel_stats = yes", "}",
    ])
