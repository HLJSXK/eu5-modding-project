"""Differential execution of the packaged solvers on saved and adversarial matrices."""
import csv
import json
import operator
import re
import subprocess
import sys
import unittest
from collections import Counter
from decimal import Decimal
from functools import lru_cache
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from test_sol_substitution import ROOT, Runtime, Scope, parse
from pdx import Node
from gen_sol_chain import TARGET_NAMES

BASELINE = "48aa4c8484223138305c474b0e1d70347e039a22"
ROUND_61 = "85c786c5"
ROUND_62 = "8954f364"
EFFECTS = Path("src/stable/in_game/common/scripted_effects")
WORLD = Path("tmp/tooltip-world-cost-audit-20261116/solver_world.json")
UNIT = 100000
ESTATES = ("nobles", "clergy", "burghers", "lower")


@lru_cache(maxsize=4096)
def units(value):
    return int(Decimal(str(value)) * UNIT)


def quotient(a, b):
    return (abs(a) // abs(b)) * (-1 if (a < 0) != (b < 0) else 1)


def load_effects(revision, target="stable"):
    result = {}
    folder = Path("src/sol_standalone/in_game/common/scripted_effects") if target == "sol_standalone" else EFFECTS
    for name in ("A_SOL_economy_effects.txt", "B_SOL_country_demand_solver.txt"):
        path = folder / name
        data = (subprocess.check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=ROOT)
                if revision else (ROOT / path).read_bytes())
        result.update((n.key, n.value) for n in parse(data.decode("utf-8-sig")))
    return result


class SolverRuntime(Runtime):
    """Use the shared fixture for control flow, with five-place integer arithmetic."""

    def __init__(self, revision, *, fixed=True, exact=True, approx=True, full_sweep=False, target="stable"):
        self.number = units if fixed else float
        self.one = UNIT if fixed else 1.
        self.multiply = (lambda a, b: quotient(a * b, UNIT)) if fixed else operator.mul
        self.divide = (lambda a, b: quotient(a * UNIT, b)) if fixed else operator.truediv
        self.target = target
        self.source = load_effects(revision, target)
        self.effects = {}
        self.local_context = {}
        self.maps = {("cmm", 0): 1} if full_sweep or not exact or not approx else {}
        self.globals = {"sol_solver_ai_full_sweep_enabled": 1} if full_sweep else {}
        self.approx = approx
        self.exact = exact
        self.operations = Counter()
        self.arithmetic = 0
        self.scoring_arithmetic = 0
        self.selector_arithmetic = 0
        self.in_metrics = False
        self.cases = 0
        self.found = None
        # Start at the matrix boundary. The data contains no individual locations.
        driver = self.source["sol_solve_country_pop_demand_solver"]
        start = max(i for i, n in enumerate(driver) if n.key == "set_variable"
                    and n.value[0].value == "sol_country_demand_anchor_count")
        # Sample the published matrix at the kernel boundary. The complete
        # driver releases it after applying the result and logging the strategy.
        assert driver[-1].key in ("sol_country_demand_log_refresh", "sol_clear_country_solver_scratch")
        apply = next(i for i in range(start, len(driver)) if driver[i].key == "if" and
                     any(n.key == "every_owned_location" for n in driver[i].value))
        self.source["replay_matrix"] = driver[start:apply]
        dispatch = next(n for n in self.source["sol_solve_country_pop_demand"] if n.key == "if" and any(
            child.key == "sol_solve_country_pop_demand_raw_only" for child in n.value))
        self.size_gate = next(n.value for n in dispatch.value if n.key == "limit")
        assert any(n.key == "sol_solve_country_pop_demand_raw_only" for n in dispatch.value)
        raw = self.source["sol_solve_country_pop_demand_raw_only"]
        self.source["replay_raw"] = [n for n in raw if n.key != "if"]
        for name in ("replay_matrix", "replay_raw", "sol_country_demand_run_vertex_selector"):
            self.bind(name, ())

    def bind(self, effect, arguments):
        # Specialize each literal scripted-effect call once, outside the timed sweep.
        key = effect + "".join(f"/{k}={v}" for k, v in arguments)
        if key in self.effects:
            return key
        params = dict(arguments)

        def expand(value):
            return re.sub(r"\$(\w+)\$", lambda m: params[m[1]], value)

        def nodes(body):
            result = []
            for n in body:
                k = expand(n.key)
                if k in self.source:
                    args = tuple((x.key, expand(x.value)) for x in n.value) if n.is_block() else ()
                    result.append(Node(self.bind(k, args), "=", "yes"))
                    continue
                value = nodes(n.value) if n.is_block() else expand(n.value)
                # Apply identical fixed-point rounding to both arithmetic spellings.
                if k in ("change_variable", "change_local_variable"):
                    name, op = value
                    prefix = "local_var:" if k == "change_local_variable" else "var:"
                    value = [name, Node("value", "=", [Node("value", "=", prefix + name.value), op])]
                    k = k.replace("change_", "set_")
                result.append(Node(k, n.op, value))
            return result

        self.effects[key] = nodes(self.source[effect])
        return key

    def value(self, node, scope, initial=0):
        if isinstance(node, str):
            if node.startswith("owner.var:"):
                return self.value(node[6:], scope.owner)
            if node.startswith("var:"):
                return scope.variables[node[4:]]
            if node.startswith("local_var:"):
                return self.local_context[node[10:]]
            if node == "num_locations":
                return self.number(self.size)
            return self.number(node)
        value = initial
        for op in node:
            rhs = self.value(op.value, scope)
            if op.key in ("add", "subtract", "multiply", "divide"):
                self.arithmetic += 1
                self.scoring_arithmetic += self.in_metrics
            if op.key == "value": value = rhs
            elif op.key == "add": value += rhs
            elif op.key == "subtract": value -= rhs
            elif op.key == "multiply": value = self.multiply(value, rhs)
            elif op.key == "divide": value = self.divide(value, rhs)
            elif op.key == "min": value = max(value, rhs)
            elif op.key == "max": value = min(value, rhs)
            else: raise AssertionError(op.key)
        return value

    def run(self, effect, scope):
        if effect.startswith("sol_vertex_case_"):
            self.cases += 1
            self.visited.append(int(effect.removeprefix("sol_vertex_case_")))
        if effect == "sol_country_demand_run_vertex_selector":
            before = self.arithmetic
            super().run(effect, scope)
            self.selector_arithmetic += self.arithmetic - before
        elif effect.startswith("sol_vertex_metrics"):
            self.in_metrics = True
            try:
                super().run(effect, scope)
            finally:
                self.in_metrics = False
        else:
            super().run(effect, scope)

    def test(self, node, scope):
        if node.key == "has_global_variable" and node.value.endswith("_exact_enabled"):
            return self.exact
        if node.key == "has_global_variable" and node.value.endswith("_approx_enabled"):
            return self.approx
        result = super().test(node, scope)
        if node.key in ("var:sol_vertex_found", "local_var:sol_vertex_found"):
            self.found = result
        return result

    def replay(self, record, force_vertex=False, direct_exact=False):
        self.size = record["L"]
        self.found = None
        self.cases = 0
        self.visited = []
        m = [[self.number(x) for x in row] for row in record["matrix"]]
        t = [self.number(x) for x in record["target"]]
        scope = Scope("country", human=record.get("human", True))
        v = scope.variables
        for r, estate in enumerate(ESTATES):
            for c, x in enumerate(m[r], 1):
                prefix = "sol_country_class_baseline_" + ("spending_" if r < 3 else "")
                v[f"{prefix}{estate}_{c}"] = x
                v[f"sol_original_m_{r+1}_{c}"] = x
            v["sol_country_demand_target_" + estate] = t[r]
            v["sol_country_baseline_spending_" + estate] = sum(m[r])
        for col in range(4):
            v[f"sol_country_class_count_{col+1}"] = self.one if any(row[col] for row in m) else 0
        # Lower is already folded in this export. Its two inputs only occur as a sum.
        v.update(sol_country_demand_target_commoners=t[3], sol_country_demand_target_tribesmen=0,
                 sol_country_baseline_spending_commoners=sum(m[3]), sol_country_baseline_spending_tribesmen=0,
                 sol_country_base_spending_total=sum(map(sum, m)), sol_country_baseline_lower=sum(m[3]))
        if force_vertex:
            v["sol_country_demand_exact_status"] = -9 * self.one
            self.run("sol_country_demand_run_vertex_selector", scope)
        elif direct_exact:
            self.run("sol_country_demand_solve_classes", scope)
        else:
            self.run("replay_raw" if self.condition(self.size_gate, scope) else "replay_matrix", scope)
        assert not self.local_context, self.local_context
        # Raw-only does not write class coefficients. Compare their presence too.
        factors = tuple(v.get(f"sol_country_class_coefficient_{c}") for c in range(1, 5))
        residuals = []
        for row, target in zip(m, t):
            prediction = sum(self.multiply(x, self.one if f is None else f) for x, f in zip(row, factors))
            residuals.append(self.divide(abs(prediction - target), abs(target))
                             if abs(target) > self.number("0.00001") else 0)
        status = tuple(v.get("sol_country_demand_" + key) for key in ("selected_strategy", "solve_status", "exact_status"))
        original = tuple(v[f"sol_original_m_{r}_{c}"] for r in range(1, 5) for c in range(1, 5))
        assert original == tuple(x for row in m for x in row)
        return factors, status, self.found, self.divide(sum(residuals), 4*self.one), max(residuals), original, tuple(residuals)


@pytest.mark.slow
class SolverReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = SolverRuntime(BASELINE)
        cls.after = SolverRuntime(None)

    def test_r51_location_order_confidence_and_assignment_at_five_decimals(self):
        old = SolverRuntime("7e4bafdb")
        new = SolverRuntime(None)
        demand = old.source["sol_compute_location_pop_demand"]
        start = next(i for i, n in enumerate(demand) if n.key == "set_variable"
                     and n.value[0].value == "sol_location_baseline_total_spending")
        end = next(i for i in range(start, len(demand)) if demand[i].key == "remove_local_variable")
        old.source["r51_shares"] = demand[start:end]
        for rt, preparation in ((old, ("r51_shares", "sol_location_prepare_demand_class_scores")),
                                (new, ("sol_location_prepare_demand_confidence",))):
            for name in (*preparation, "sol_location_assign_demand_class"):
                rt.bind(name, ())
        # Identical scores, clipped scores, tiny positive weights, a large
        # commoner/tribesmen pool, and both sides of the eligibility thresholds.
        rows = [(17001, 17002, 17003, 33000, 77, 150001),
                (15000, 15000, 15000, 10000, 5000, UNIT),
                (1100000, 0, 0, 3, 5, 12345), (0, 0, 0, 1, 0, UNIT * 2),
                (2, 1, 7, 409876, 36891, 69601), (0, 0, 0, 0, 0, UNIT),
                (0, 1, 0, 0, 0, UNIT), (1, 10, 100, 1000, 5, 0)]
        def classify(rt):
            country = Scope("country")
            for c, (basis, share) in enumerate(zip(ESTATES, (14003, 1000, 8906, 76091)), 1):
                country.variables["sol_country_share_" + basis] = share
                country.variables["sol_country_class_normalizer_" + basis] = max(2000, share)
                country.variables[f"sol_country_class_target_capacity_{c}"] = c * 33107
                country.variables[f"sol_country_class_baseline_total_{c}"] = 0
            country.variables["sol_country_class_balance_weight"] = 7109
            eligible = []
            for index, (*spending, raw) in enumerate(rows):
                site = Scope("location", owner=country)
                for basis, amount in zip((*ESTATES[:3], "commoners", "tribesmen"), spending):
                    site.variables[f"sol_location_{basis}_base_spending"] = amount
                site.variables.update(sol_location_raw_demand_scale=raw, sol_location_base_total_spending=sum(spending))
                if rt is old:
                    rt.local_context["sol_location_lower_base_spending"] = sum(spending[-2:])
                    rt.run("r51_shares", site)
                    rt.local_context.clear()
                    rt.run("sol_location_prepare_demand_class_scores", site)
                else:
                    rt.run("sol_location_prepare_demand_confidence", site)
                weight = site.variables.get("sol_location_baseline_total_spending", 0)
                if weight > 1:
                    eligible.append((index, site.variables["sol_location_demand_class_confidence"], weight, site))
                self.assertFalse(rt.local_context)
            result = []
            for index, confidence, weight, site in sorted(eligible, key=lambda item: -item[1]):
                rt.run("sol_location_assign_demand_class", site)
                cls = site.variables["sol_location_demand_class"] // UNIT
                if cls:
                    country.variables[f"sol_country_class_baseline_total_{cls}"] += weight
                result.append((index, confidence, weight, cls))
                self.assertFalse(rt.local_context)
            return result
        expected = classify(old)
        self.assertEqual(len(expected), 5)
        self.assertEqual(classify(new), expected)

    def test_exact_zero_tie_and_raw_incumbent(self):
        matrix = [[int(r == c) for c in range(4)] for r in range(4)]
        for target, expected_cases in [([2]*4, 1), ([1]*4, 53)]:
            record = dict(L=5, matrix=matrix, target=target)
            self.assertEqual(self.before.replay(record, True), self.after.replay(record, True))
            self.assertEqual(self.before.cases, 209)
            self.assertEqual(self.after.cases, expected_cases)

    def test_sparse_metrics_skip_only_zero_columns_at_five_decimals(self):
        from sol_vertex_selector_source import TARGET_VARS, _vertex_cases
        before, after = SolverRuntime(ROUND_61), SolverRuntime(None)
        scope = Scope("country")
        for r, target in enumerate(TARGET_VARS, 1):
            scope.variables[target] = units("0.33333") * r
            for c in range(1, 5):
                scope.variables[f"sol_original_m_{r}_{c}"] = units("0.33334") * (r + c)
        for columns in sorted({cols for _, cols in _vertex_cases()}):
            suffix = "".join(str(c + 1) for c in columns) or "0"
            actual = "sol_vertex_metrics" if len(columns) == 4 else "sol_vertex_metrics_" + suffix
            scores = []
            costs = []
            for rt, name in ((before, "sol_vertex_metrics"), (after, actual)):
                for r, target in enumerate(TARGET_VARS, 1):
                    rt.local_context[f"sol_v_abs_target_{r}"] = scope.variables[target]
                    rt.local_context[f"sol_v_use_target_{r}"] = UNIT
                    rt.local_context[f"sol_vertex_f_{r}"] = units("0.77777") if r-1 in columns else 0
                rt.scoring_arithmetic = 0
                rt.run(rt.bind(name, ()), scope)
                scores.append([rt.local_context["sol_vertex_" + k] for k in
                               ("rel_1", "rel_2", "rel_3", "rel_4", "l1", "linf")])
                costs.append(rt.scoring_arithmetic)
            self.assertEqual(*scores, msg=columns)
            self.assertEqual(costs[0] - costs[1], 2 * 4 * (4 - len(columns)), columns)

    def test_rounded_l1_zero_alone_runs_all_cases(self):
        record = dict(L=5, matrix=[[1,0,0,0], [0,1,0,0], [0,0,1,0], [1,0,0,0]],
                      target=[2, 2, 2, 2.00004])
        result = self.after.replay(record, True)
        self.assertEqual(result, self.before.replay(record, True))
        self.assertEqual(result[3], 0)
        self.assertGreater(result[4], 0)
        self.assertIn(209, self.after.visited)  # The final zero-factor candidate still ran.

    def test_exact_failure_can_need_a_full_permutation(self):
        record = dict(L=5, matrix=[[0,1,0,0], [1,0,0,0], [0,0,1,0], [0,0,0,1]], target=[2]*4)
        for fixed in (True, False):
            for exact in (True, False):
                before, after = (SolverRuntime(rev, fixed=fixed, exact=exact) for rev in (BASELINE, None))
                self.assertEqual(before.replay(record), after.replay(record))
                factors, status, _, _, worst, _, _ = after.replay(record)
                self.assertEqual(status[-1], (-1 if exact else -9) * after.one)
                self.assertEqual(factors, (2 * after.one,) * 4)
                self.assertEqual(worst, 0)
                self.assertTrue(any(case <= 24 for case in after.visited))
                after.operations.clear()
                after.replay(record)
                self.assertEqual(after.operations["sol_country_demand_fill_class_matrix"], 1)
                self.assertEqual(after.operations["sol_country_demand_cache_original_matrix"], 1)
                self.assertEqual(before.replay(record, direct_exact=True), after.replay(record, direct_exact=True))

    def test_zero_row_skips_full_group_after_exact_attempt(self):
        record = dict(L=5, matrix=[[1,0,0,1], [0,1,0,0], [0,0,1,0], [0,0,0,0]], target=[2]*4)
        for exact in (True, False):
            before, after = (SolverRuntime(rev, exact=exact) for rev in (BASELINE, None))
            self.assertEqual(before.replay(record), after.replay(record))
            self.assertEqual(any(i <= 24 for i in after.visited), not exact)

    def test_zero_columns_and_first_pivots_skip_before_case_setup(self):
        from sol_vertex_selector_source import _vertex_cases
        matrix = [[0,0,0,0], [2,0,0,0], [-1,0,0,0], [0.00001,0,0,0]]
        record = dict(L=5, matrix=matrix, target=[1]*4)
        self.assertEqual(self.before.replay(record, True), self.after.replay(record, True))
        live = [i for i, (rows, cols) in enumerate(_vertex_cases(), 1)
                if not cols or (cols == (0,) and rows[0] in (1, 2))]
        self.assertEqual(self.after.visited, live)

    def test_elimination_can_amplify_a_small_nonzero_column(self):
        record = dict(L=5, matrix=[[0.1,0.00001,0,0], [1,0,0,0], [0,0,1,0], [0,0,0,1]],
                      target=[1.2,2,2,2])
        for fixed in (True, False):
            before, after = (SolverRuntime(rev, fixed=fixed) for rev in (BASELINE, None))
            result = after.replay(record, True)
            self.assertEqual(result, before.replay(record, True))
            self.assertGreater(result[0][1], after.one)

    def test_full_human_and_ai_sweeps_release_local_variables(self):
        # Identical rows cannot meet four different targets. Nonzero entries
        # keep every first pivot eligible and prevent an exact-zero early exit.
        record = dict(L=5, matrix=[[1] * 4 for _ in range(4)], target=[1, 2, 3, 4])
        for fixed in (True, False):
            reference = SolverRuntime(None, fixed=fixed, exact=False)
            expected = reference.replay(dict(record, human=True))
            self.assertEqual(len(set(reference.visited)), 209)
            for full_sweep in (False, True):
                rt = SolverRuntime(None, fixed=fixed, exact=False, full_sweep=full_sweep)
                for human in (False, True):
                    with self.subTest(fixed=fixed, full_sweep=full_sweep, human=human):
                        result = rt.replay(dict(record, human=human))
                        count = 209 if human or full_sweep else 70
                        self.assertEqual(rt.cases, count)
                        self.assertEqual(len(set(rt.visited)), count)
                        if count == 209:
                            self.assertEqual(result, expected)
                            self.assertEqual(rt.visited, reference.visited)
                        self.assertFalse(rt.local_context)
                disabled = SolverRuntime(None, fixed=fixed, approx=False, full_sweep=full_sweep)
                disabled.replay(dict(record, human=False))
                self.assertEqual(disabled.cases, 0)
                self.assertFalse(disabled.local_context)

    def test_standalone_ignores_saved_framework_solver_settings(self):
        default = SolverRuntime(None)
        standalone = SolverRuntime(None, target="sol_standalone", exact=False, approx=False)
        for human in (False, True):
            for matrix in ([[int(i == j) for i in range(4)] for j in range(4)], [[1] * 4 for _ in range(4)]):
                with self.subTest(human=human, matrix=matrix):
                    record = dict(L=5, matrix=matrix, target=[1, 2, 3, 4], human=human)
                    self.assertEqual(standalone.replay(record), default.replay(record))
                    self.assertEqual(standalone.cases, default.cases)

    def test_packaged_full_sweep_with_remembered_alias(self):
        record = dict(L=5, matrix=[[1] * 4 for _ in range(4)], target=[1, 2, 3, 4], human=False)
        for target in TARGET_NAMES:
            with self.subTest(target=target):
                rt = SolverRuntime(None, exact=False, full_sweep=True, target=target)
                rt.replay(record)
                self.assertEqual(rt.cases, 70 if target == "sol_standalone" else 209)
                self.assertFalse(rt.local_context)

    def test_ordered_subsystems_and_local_cleanup(self):
        def walk(nodes):
            for node in nodes:
                yield node
                if node.is_block():
                    yield from walk(node.value)
        driver = "sol_country_demand_run_vertex_selector"
        drivers = [rt.source[driver] for rt in (self.before, self.after)]
        dispatch = self.after.source
        sweeps = [drivers[0], dispatch["sol_vertex_sweep_human"], dispatch["sol_vertex_sweep_ai"]]
        visits = [[n.key if n.key != "sol_vertex_try" else
                   "sol_vertex_case_" + next(a.value for a in n.value if a.key == "case")
                   for n in walk(body) if n.key.startswith("sol_vertex_case_") or n.key == "sol_vertex_try"]
                  for body in sweeps]
        self.assertEqual(visits[0], visits[1])
        self.assertEqual(len(set(visits[0])), 209)
        from sol_vertex_selector_source import _vertex_cases
        cases = _vertex_cases()
        ai = [cases[int(name.removeprefix("sol_vertex_case_")) - 1] for name in visits[2]]
        self.assertEqual(len(ai), 70)
        self.assertEqual([(tuple(sorted(rows)), free) for rows, free in ai],
                         list(dict.fromkeys((tuple(sorted(rows)), free) for rows, free in cases)))
        for rows, free in ai:
            self.assertTrue(all(rows[i] == col for i, col in enumerate(free) if col in rows))
            self.assertEqual([r for r in rows if r not in free], sorted(set(rows) - set(free)))
        for case in visits[0]:
            inputs = [[n.value for n in walk(rt.source[case]) if n.key == "value" and
                       isinstance(n.value, str) and n.value.startswith(("var:sol_original_m_", "var:sol_country_demand_target_"))]
                      for rt in (self.before, self.after)]
            self.assertEqual(*inputs, case)

        vertex = [body for key, body in self.after.source.items()
                  if key == driver or key.startswith("sol_vertex_")]
        writes = {next(field.value for field in n.value if field.key == "name")
                  for body in vertex for n in walk(body) if n.key in ("set_variable", "change_variable")}
        public = {"sol_country_demand_selected_strategy", "sol_country_demand_solve_status"}
        public.update(f"sol_country_class_coefficient_{c}" for c in range(1, 5))
        self.assertEqual(writes, public)

        for target in ("stable", "sol_standalone", "sol_pp_compatibility_submod",
                       "sol_mnt_compatibility_submod", "sol_jtg_compatibility_submod"):
            for path in (ROOT / "src" / target).rglob("*.txt"):
                script = path.read_text(encoding="utf-8-sig")
                if "local_variable" not in script:
                    continue
                written, removed = set(), set()
                for node in walk(parse(script)):
                    if node.key in ("set_local_variable", "change_local_variable"):
                        written.add(next(field.value for field in node.value if field.key == "name"))
                    if node.key == "remove_local_variable":
                        removed.add(node.value)
                self.assertEqual(written, removed, path)
                if path.name == "B_SOL_country_demand_solver.txt":
                    self.assertEqual(written, set(re.findall(r"\blocal_var:(\w+)", script)))
                    owners = [drivers[1], self.after.source["sol_country_demand_approx_prepare_country"]]
                    self.assertEqual(removed, {n.value for body in owners for n in body if n.key == "remove_local_variable"})

    def test_saved_country_matrices(self):
        world = next((p / WORLD for p in (ROOT, *ROOT.parents) if (p / WORLD).is_file()), None)
        if world is None:
            self.skipTest(f"Missing replay input {WORLD}")
        records = json.loads(world.read_text(encoding="utf-8"))["countries"]
        self.assertEqual(len(records), 1395)
        for mode, before, after in [
            ("fixed-5", self.before, self.after),
            ("binary64", SolverRuntime(BASELINE, fixed=False), SolverRuntime(None, fixed=False)),
        ]:
            round_52 = SolverRuntime("d9835ae6", fixed=mode == "fixed-5")
            round_61 = SolverRuntime(ROUND_61) if mode == "fixed-5" else None
            after.arithmetic = after.scoring_arithmetic = 0
            strategies = Counter()
            factor_differences = residual_differences = 0
            skipped = 0
            for record in records:
                record = dict(record, human=True)
                with self.subTest(mode=mode, country=record["id"], tag=record["tag"]):
                    expected = before.replay(record)
                    actual = after.replay(record)
                    if round_61:
                        self.assertEqual(round_61.replay(record), actual)
                        self.assertEqual(round_61.visited, after.visited)
                    self.assertEqual(json.dumps(round_52.replay(record)), json.dumps(actual))
                    factor_differences += json.dumps(expected[0]) != json.dumps(actual[0])
                    residual_differences += json.dumps(expected[-1]) != json.dumps(actual[-1])
                    # Round-trip float representations also distinguish signed zero.
                    self.assertEqual(json.dumps(expected), json.dumps(actual))
                    if before.found is not None:
                        self.assertEqual(before.cases, 209)
                        skipped += before.cases - after.cases
                    strategies[int(actual[1][0] / after.one)] += 1
            print(f"{mode}: {len(records)} countries; factor differences {factor_differences}; "
                  f"residual differences {residual_differences}; strategies {dict(strategies)}; skipped cases {skipped}")
            if round_61:
                self.assertLess(after.scoring_arithmetic, round_61.scoring_arithmetic)
                self.assertLess(after.arithmetic, round_61.arithmetic)
                print(f"R6.1 -> R6.2 fixed-5 scoring arithmetic {round_61.scoring_arithmetic} -> "
                      f"{after.scoring_arithmetic}; matrix replay arithmetic {round_61.arithmetic} -> {after.arithmetic}")

    def test_ai_saved_country_matrices(self):
        world = ROOT / WORLD
        if not world.is_file():
            self.skipTest(f"Missing replay input {WORLD}")
        records = json.loads(world.read_bytes())["countries"]
        # Five-decimal pop_size from the same 1352.4.1 audit's country_inputs.json.
        with (ROOT / "scripts/fixtures/solver_population_1352.csv").open(encoding="utf-8", newline="") as stream:
            populations = {(int(r["id"]), r["tag"]): float(r["pop_size"]) for r in csv.DictReader(stream)}
        self.assertEqual(len(records), 1395)
        self.assertEqual(populations.keys(), {(r["id"], r["tag"]) for r in records})
        older, baseline, ai = (SolverRuntime(rev) for rev in (ROUND_61, ROUND_62, None))
        full_ai = SolverRuntime(None, full_sweep=True)
        human = SolverRuntime(None)
        total_pop = baseline_sum = ai_sum = 0.
        for row in records:
            record = dict(row, human=False)
            older.replay(record)
            reference = baseline.replay(record)
            result = ai.replay(record)
            self.assertEqual(full_ai.replay(record), human.replay(dict(record, human=True)), row["id"])
            self.assertEqual(full_ai.visited, human.visited, row["id"])
            # Reuse the fixed-point residual calculation with the raw factors.
            raw = ai.replay(dict(record, L=1))
            self.assertLessEqual(result[3], raw[3], row["id"])
            self.assertLessEqual(result[4], raw[4], row["id"])
            weight = populations[row["id"], row["tag"]]
            total_pop += weight
            baseline_sum += weight * reference[3]
            ai_sum += weight * result[3]
        l1 = [100 * value / (UNIT * total_pop) for value in (baseline_sum, ai_sum)]
        print(f"AI fixed-5 selector arithmetic R6.1/R6.2/R6.3: "
              f"{older.selector_arithmetic}/{baseline.selector_arithmetic}/{ai.selector_arithmetic}; "
              f"population-weighted scaled L1: {l1[0]:.6f}% -> {l1[1]:.6f}%", flush=True)
        self.assertLess(abs(l1[1] - l1[0]), .05)
        self.assertAlmostEqual(l1[0], 14.435107, delta=.00001)
        self.assertAlmostEqual(l1[1], 14.437675, delta=.00001)
        self.assertLess(ai.selector_arithmetic, .45 * baseline.selector_arithmetic)
        self.assertLess(ai.selector_arithmetic, .35 * older.selector_arithmetic)


if __name__ == "__main__":
    unittest.main()
