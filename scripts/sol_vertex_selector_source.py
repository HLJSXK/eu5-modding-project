"""Emit the strict no-worsen vertex selector for the country demand solver.

Objective, in priority order, over the scaled residual r_s / t_s:

  1. minimise mean_s |r_s| / t_s          (scaled L1)
  2. minimise max_s  |r_s| / t_s          (scaled L-infinity, tie-break)

subject to the hard constraint that NEITHER metric may exceed its raw value
(all factors = 1). If no candidate satisfies both, raw is kept.

Both scaled norms are piecewise linear, so the optimum sits at a vertex where
four conditions are active: a residual row pinned to zero, or a factor pinned
to zero. Enumerating every (exact-row set, zero-factor set) pair with
|E| + |Z| = 4 therefore reaches the optimum exactly.

The runtime primitives eliminate without row swaps. Humans enumerate every
row ordering. AI uses one diagonal-preferred ordering for each of the 70
subsets. Offline replay of the full sweep over 2,618 exact-failed
countries showed this recovers the partial-pivoting result in 100% of cases,
while fixed-order-only lost up to 13.9 percentage points of scaled L1 on 3.7%
of them.
"""

from __future__ import annotations

import itertools
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Row order is nobles, clergy, burghers, lower, matching the class matrix rows
# built by sol_country_demand_fill_class_column.
#
# These must be the ABSOLUTE country targets, because the vertex sweep solves
# M f = t directly rather than the exact path's delta form (M d = t - baseline).
# The lower row uses target_lower, which folds commoners and tribesmen together
# exactly as sol_country_class_baseline_lower_* does on the matrix side.
#
# Do NOT use sol_country_demand_rhs_*: those are only zeroed during setup and
# never receive a real value, so reading them makes every vertex solve M f = 0
# and the whole sweep collapses to raw_fallback.
TARGET_VARS = (
    "sol_country_demand_target_nobles",
    "sol_country_demand_target_clergy",
    "sol_country_demand_target_burghers",
    "sol_country_demand_target_lower",
)
TIE_FRACTION = "0.01"


def _set(name, value):
    return f"set_local_variable = {{ name = {name} value = {value} }}"


def _calc(first, op, second):
    return f"{{ value = {first} {op} = {second} }}"


def _abs(name, value):
    return [
        _set(name, value),
        f"if = {{ limit = {{ local_var:{name} < 0 }} change_local_variable = {{ name = {name} multiply = -1 }} }}",
    ]


def _subtract_product(dest, left, right):
    product = _calc(f"local_var:{left}", "multiply", f"local_var:{right}")
    return [
        _set("sol_v_term", product),
        f"change_local_variable = {{ name = {dest} subtract = local_var:sol_v_term }}",
    ]


def _metric_name(columns):
    if len(columns) == 4:
        return "sol_vertex_metrics"
    return "sol_vertex_metrics_" + ("".join(map(str, columns)) or "0")


def _emit_metric_helpers(columns) -> list[str]:
    lines = ["", _metric_name(columns) + " = {"]
    # Even pinned rows can retain a fixed-point residual. Only omit f=0 terms.
    for row, target in enumerate(TARGET_VARS, 1):
        rel = f"sol_vertex_rel_{row}"
        lines += ["\t" + _set(rel, "0"), "\tif = {", f"\t\tlimit = {{ local_var:sol_v_use_target_{row} = 1 }}",
                  "\t\t" + _set("sol_vertex_pred", "0")]
        for col in columns:
            term = _calc(f"var:sol_original_m_{row}_{col}", "multiply", f"local_var:sol_vertex_f_{col}")
            lines += ["\t\t" + _set("sol_vertex_term", term),
                      "\t\tchange_local_variable = { name = sol_vertex_pred add = local_var:sol_vertex_term }"]
        residual = _calc("local_var:sol_vertex_pred", "subtract", f"var:{target}")
        lines.extend("\t\t" + line for line in _abs("sol_vertex_resid_abs", residual))
        lines += ["\t\t" + _set(rel, _calc("local_var:sol_vertex_resid_abs", "divide", f"local_var:sol_v_abs_target_{row}")), "\t}"]
    lines.append("\t" + _set("sol_vertex_l1", "0"))
    for row in range(1, 5):
        lines.append(f"\tchange_local_variable = {{ name = sol_vertex_l1 add = local_var:sol_vertex_rel_{row} }}")
    lines += ["\t" + _set("sol_vertex_l1", _calc("local_var:sol_vertex_l1", "divide", "4")),
              "\t" + _set("sol_vertex_linf", "local_var:sol_vertex_rel_1")]
    for row in range(2, 5):
        rel = f"local_var:sol_vertex_rel_{row}"
        lines.append(f"\tif = {{ limit = {{ {rel} > local_var:sol_vertex_linf }} " + _set("sol_vertex_linf", rel) + " }")
    return lines + ["}", ""]


def _emit_baseline_and_accept() -> list[str]:
    """Raw baseline capture plus the two-level acceptance test."""

    lines = [
        "# Caches the raw (all factors = 1) metrics that form the hard constraint,",
        "# and seeds the incumbent with raw itself so a fallback is always available.",
        "sol_vertex_init = {",
    ]
    for column in range(1, 5):
        lines.append(f"\tset_local_variable = {{ name = sol_vertex_f_{column} value = 1 }}")
    lines.extend([
        "\tsol_vertex_metrics = yes",
        "\tset_local_variable = { name = sol_vertex_raw_l1 value = local_var:sol_vertex_l1 }",
        "\tset_local_variable = { name = sol_vertex_raw_linf value = local_var:sol_vertex_linf }",
        "\tset_local_variable = { name = sol_vertex_best_l1 value = local_var:sol_vertex_l1 }",
        "\tset_local_variable = { name = sol_vertex_best_linf value = local_var:sol_vertex_linf }",
    ])
    for column in range(1, 5):
        lines.append(f"\tset_local_variable = {{ name = sol_vertex_best_f_{column} value = 1 }}")
    lines.extend([
        "\tset_local_variable = { name = sol_vertex_found value = 0 }",
        "}",
        "",
        "# Evaluates sol_vertex_f_1..4 and adopts it when it beats the incumbent.",
        "# Hard constraint: neither scaled metric may exceed its raw value.",
        "# Primary: lower scaled L1. Tie band: within 1% of the incumbent L1,",
        "# decided on scaled L-infinity instead.",
        "sol_vertex_consider = {",
        "\tsol_vertex_metrics = yes",
        "\tsol_vertex_accept = yes",
        "}",
        "",
        "sol_vertex_accept = {",
        "\tset_local_variable = { name = sol_vertex_ok value = 1 }",
        "\tif = { limit = { local_var:sol_vertex_l1 > local_var:sol_vertex_raw_l1 } set_local_variable = { name = sol_vertex_ok value = 0 } }",
        "\tif = { limit = { local_var:sol_vertex_linf > local_var:sol_vertex_raw_linf } set_local_variable = { name = sol_vertex_ok value = 0 } }",
        "\tif = {",
        "\t\tlimit = { local_var:sol_vertex_ok = 1 }",
        f"\t\tset_local_variable = {{ name = sol_vertex_tie value = {{ value = local_var:sol_vertex_best_l1 multiply = {TIE_FRACTION} }} }}",
        "\t\tset_local_variable = { name = sol_vertex_take value = 0 }",
        "\t\tset_local_variable = { name = sol_vertex_l1_low value = { value = local_var:sol_vertex_best_l1 subtract = local_var:sol_vertex_tie } }",
        "\t\tset_local_variable = { name = sol_vertex_l1_high value = { value = local_var:sol_vertex_best_l1 add = local_var:sol_vertex_tie } }",
        "\t\tif = {",
        "\t\t\tlimit = { local_var:sol_vertex_l1 < local_var:sol_vertex_l1_low }",
        "\t\t\tset_local_variable = { name = sol_vertex_take value = 1 }",
        "\t\t}",
        "\t\telse_if = {",
        "\t\t\tlimit = { local_var:sol_vertex_l1 < local_var:sol_vertex_l1_high local_var:sol_vertex_linf < local_var:sol_vertex_best_linf }",
        "\t\t\tset_local_variable = { name = sol_vertex_take value = 1 }",
        "\t\t}",
        "\t\tif = {",
        "\t\t\tlimit = { local_var:sol_vertex_take = 1 }",
        "\t\t\tset_local_variable = { name = sol_vertex_best_l1 value = local_var:sol_vertex_l1 }",
        "\t\t\tset_local_variable = { name = sol_vertex_best_linf value = local_var:sol_vertex_linf }",
    ])
    for column in range(1, 5):
        lines.append(
            f"\t\t\tset_local_variable = {{ name = sol_vertex_best_f_{column} value = local_var:sol_vertex_f_{column} }}"
        )
    lines.extend([
        "\t\t\tset_local_variable = { name = sol_vertex_found value = 1 }",
        "\t\t\tif = { limit = { local_var:sol_vertex_best_l1 <= 0 local_var:sol_vertex_best_linf <= 0 } set_local_variable = { name = sol_v_exact_zero value = 1 } }",
        "\t\t}",
        "\t}",
        "}",
        "",
    ])
    return lines


def _vertex_cases() -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
    """All (row_order, free_columns) pairs with |rows| + |zeros| = 4.

    Every ordering of the exact-row set is emitted because the runtime
    eliminates without row swaps; the orderings jointly cover what partial
    pivoting would have found.
    """

    cases = []
    for zero_count in range(5):
        exact = 4 - zero_count
        for zeros in itertools.combinations(range(4), zero_count):
            free = tuple(c for c in range(4) if c not in zeros)
            if len(free) != exact:
                continue
            for rows in itertools.combinations(range(4), exact):
                if exact == 0:
                    cases.append(((), free))
                    continue
                for order in itertools.permutations(rows):
                    cases.append((order, free))
    return cases


def _diagonal_cases(cases):
    """Look up one existing helper per unordered row/zero-column subset."""
    indices = {case: index for index, case in enumerate(cases, 1)}
    diagonal = []
    for free, _ in itertools.groupby(cases, key=lambda case: case[1]):
        for rows in itertools.combinations(range(4), len(free)):
            remaining = iter(row for row in rows if row not in free)
            ordered = tuple(col if col in rows else next(remaining) for col in free)
            case = (ordered, free)
            diagonal.append((indices[case], case))
    assert len(indices) == 209 and len(diagonal) == 70
    return diagonal


def _emit_solve(size):
    """One local kernel per dimension; only the active submatrix is read."""
    lines = [f"sol_vertex_solve_{size} = {{", "\t" + _set("sol_v_ok", "1")]
    for pivot in range(1, size + 1):
        diag = f"local_var:sol_v_m_{pivot}_{pivot}"
        # The dispatcher already checked the untouched first pivot. Later
        # diagonals must be checked after elimination, in their original order.
        indent = "\t"
        if pivot > 1:
            lines += ["\tif = {", "\t\tlimit = { local_var:sol_v_ok = 1 }"]
            lines.extend("\t\t" + line for line in _abs("sol_v_pivot_abs", diag))
            lines.append("\t\tif = { limit = { local_var:sol_v_pivot_abs <= 0.00001 } " + _set("sol_v_ok", "0") + " }")
            if pivot < size:
                lines.append("\t\telse = {")
                indent = "\t\t\t"
        for row in range(pivot + 1, size + 1):
            factor = _calc(f"local_var:sol_v_m_{row}_{pivot}", "divide", diag)
            lines.append(indent + _set("sol_v_factor", factor))
            for col in range(pivot + 1, size + 1):
                cell = _subtract_product(f"sol_v_m_{row}_{col}", f"sol_v_m_{pivot}_{col}", "sol_v_factor")
                lines.extend(indent + line for line in cell)
            rhs = _subtract_product(f"sol_v_b_{row}", f"sol_v_b_{pivot}", "sol_v_factor")
            lines.extend(indent + line for line in rhs)
        if 1 < pivot < size:
            lines.append("\t\t}")
        if pivot > 1:
            lines.append("\t}")
    lines += ["\tif = {", "\t\tlimit = { local_var:sol_v_ok = 1 }"]
    for row in range(size, 0, -1):
        delta = f"sol_v_delta_{row}"
        lines.append("\t\t" + _set(delta, f"local_var:sol_v_b_{row}"))
        # The original vertex sweep subtracts each term in ascending column order.
        for col in range(row + 1, size + 1):
            term = _subtract_product(delta, f"sol_v_m_{row}_{col}", f"sol_v_delta_{col}")
            lines.extend("\t\t" + line for line in term)
        lines += ["\t\t" + _set(delta, _calc(f"local_var:{delta}", "divide", f"local_var:sol_v_m_{row}_{row}")),
                  f"\t\tif = {{ limit = {{ local_var:{delta} < 0 }} " + _set("sol_v_ok", "0") + " }"]
    return lines + ["\t}", "}", ""]


def _emit_one_vertex(index, rows, free):
    size = len(rows)
    lines = [f"sol_vertex_case_{index} = {{"]
    for r, source_row in enumerate(rows, 1):
        for c, source_col in enumerate(free, 1):
            lines.append("\t" + _set(f"sol_v_m_{r}_{c}", f"var:sol_original_m_{source_row + 1}_{source_col + 1}"))
        lines.append("\t" + _set(f"sol_v_b_{r}", f"var:{TARGET_VARS[source_row]}"))
    indent = "\t"
    if size:
        lines += [f"\tsol_vertex_solve_{size} = yes", "\tif = {", "\t\tlimit = { local_var:sol_v_ok = 1 }"]
        indent += "\t"
    for col in range(4):
        value = f"local_var:sol_v_delta_{free.index(col) + 1}" if col in free else "0"
        lines.append(indent + _set(f"sol_vertex_f_{col + 1}", value))
    if size == 4:
        lines.append(indent + "sol_vertex_consider = yes")
    else:
        columns = tuple(c + 1 for c in free)
        lines.extend([indent + _metric_name(columns) + " = yes", indent + "sol_vertex_accept = yes"])
    if size:
        lines.append("\t}")
    return lines + ["}", ""]


def emit_vertex_selector() -> list[str]:
    """Full emitter output: helpers, cases, driver."""

    cases = _vertex_cases()
    lines: list[str] = []
    for size in range(5):
        for columns in itertools.combinations(range(1, 5), size):
            lines.extend(_emit_metric_helpers(columns))
    lines.extend(_emit_baseline_and_accept())
    for size in range(1, 5):
        lines.extend(_emit_solve(size))
    for index, (rows, free) in enumerate(cases, start=1):
        lines.extend(_emit_one_vertex(index, rows, free))

    lines.extend([
        "# Reject a dead first pivot before copying the submatrix and RHS.",
        "sol_vertex_try = {",
        "\tif = {",
        "\t\tlimit = { local_var:sol_v_exact_zero = 0 OR = { var:sol_original_m_$pivot$ > 0.00001 var:sol_original_m_$pivot$ < -0.00001 } }",
        "\t\tsol_vertex_case_$case$ = yes",
        "\t}",
        "}",
        "",
        "# Humans retain the full sweep. AI tries one diagonal-preferred ordering per subset.",
        "sol_country_demand_run_vertex_selector = {",
    ])
    for row, target in enumerate(TARGET_VARS, 1):
        name = f"sol_v_abs_target_{row}"
        flag = f"sol_v_use_target_{row}"
        lines.extend("\t" + line for line in _abs(name, f"var:{target}"))
        lines += ["\t" + _set(flag, "0"),
                  f"\tif = {{ limit = {{ local_var:{name} > 0.00001 }} " + _set(flag, "1") + " }"]
    lines += ["\t" + _set("sol_v_exact_zero", "0"), "\tsol_vertex_init = yes"]
    # Elimination can amplify a tiny nonzero entry in a later column. Only a
    # literal zero column stays zero for every row ordering and numeric mode.
    for col in range(1, 5):
        flag = f"sol_v_col_active_{col}"
        cells = " ".join(f"var:sol_original_m_{row}_{col} != 0" for row in range(1, 5))
        lines += ["\t" + _set(flag, "0"),
                  f"\tif = {{ limit = {{ OR = {{ {cells} }} }} " + _set(flag, "1") + " }"]

    lines += ["\tif = { limit = { OR = { is_human = yes sol_solver_ai_full_sweep_is_on = yes } } sol_vertex_sweep_human = yes }",
              "\telse = { sol_vertex_sweep_ai = yes }"]
    sweeps = []
    for name, indexed in [("human", enumerate(cases, 1)), ("ai", _diagonal_cases(cases))]:
        sweeps += [f"sol_vertex_sweep_{name} = {{", *_emit_groups(indexed), "}", ""]
    lines.extend(_emit_result())
    # Every scratch name is literal after generation and owned by this driver.
    scratch = set(re.findall(r"set_local_variable = \{ name = (\w+)", "\n".join(lines)))
    for name in sorted(scratch):
        lines.append(f"\tremove_local_variable = {name}")
    return lines + ["}", ""] + sweeps


def _emit_groups(indexed):
    lines = []
    for free, group in itertools.groupby(indexed, key=lambda item: item[1][1]):
        limits = ["local_var:sol_v_exact_zero = 0"]
        limits.extend(f"local_var:sol_v_col_active_{col + 1} = 1" for col in free)
        if len(free) == 4:
            # The normalized, fixed-order exact solve can fail even if a
            # permutation wins (HAB, fixed-5 replay). A zero row, however,
            # proves all 24 full-size permutations fail. -9 means CMM skipped exact.
            rows_present = " ".join(
                "OR = { " + " ".join(f"var:sol_original_m_{r}_{c} != 0" for c in range(1, 5)) + " }"
                for r in range(1, 5)
            )
            limits.append(f"OR = {{ var:sol_country_demand_exact_status = -9 AND = {{ {rows_present} }} }}")
        lines.extend(["\tif = {", "\t\tlimit = { " + " ".join(limits) + " }"])
        for index, (rows, _) in group:
            if rows:
                lines.append(f"\t\tsol_vertex_try = {{ case = {index} pivot = {rows[0] + 1}_{free[0] + 1} }}")
            else:
                lines.append(f"\t\tsol_vertex_case_{index} = yes")
        lines.append("\t}")
    return lines


def _emit_result():
    lines = [
        "\tif = {",
        "\t\tlimit = { local_var:sol_vertex_found = 1 }",
    ]
    for column in range(1, 5):
        lines.append(
            f"\t\tset_variable = {{ name = sol_country_class_coefficient_{column} "
            f"value = local_var:sol_vertex_best_f_{column} }}"
        )
    lines.extend([
        "\t\tset_variable = { name = sol_country_demand_selected_strategy value = 8 }",
        "\t\tset_variable = { name = sol_country_demand_solve_status value = 1 }",
        "\t}",
        "\telse = {",
    ])
    for column in range(1, 5):
        lines.append(
            f"\t\tset_variable = {{ name = sol_country_class_coefficient_{column} value = 1 }}"
        )
    lines.extend([
        "\t\tset_variable = { name = sol_country_demand_selected_strategy value = 0 }",
        "\t\tset_variable = { name = sol_country_demand_solve_status value = -1 }",
        "\t}",
    ])
    return lines


if __name__ == "__main__":
    output = emit_vertex_selector()
    cases = _vertex_cases()
    print(f"vertex cases: {len(cases)}")
    print(f"emitted lines: {len(output)}")
