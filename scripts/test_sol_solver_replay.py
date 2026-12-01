"""Differential execution of the packaged solvers on saved and adversarial matrices."""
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

from test_sol_substitution import ROOT, Runtime, Scope, parse
from pdx import Node

BASELINE = "48aa4c8484223138305c474b0e1d70347e039a22"
EFFECTS = Path("src/stable/in_game/common/scripted_effects")
WORLD = Path("tmp/tooltip-world-cost-audit-20261116/solver_world.json")
UNIT = 100000
ESTATES = ("nobles", "clergy", "burghers", "lower")


@lru_cache(maxsize=4096)
def units(value):
    return int(Decimal(str(value)) * UNIT)


def quotient(a, b):
    return (abs(a) // abs(b)) * (-1 if (a < 0) != (b < 0) else 1)


def load_effects(revision):
    result = {}
    for name in ("A_SOL_economy_effects.txt", "B_SOL_country_demand_solver.txt"):
        path = EFFECTS / name
        data = (subprocess.check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=ROOT)
                if revision else (ROOT / path).read_bytes())
        result.update((n.key, n.value) for n in parse(data.decode("utf-8-sig")))
    return result


class SolverRuntime(Runtime):
    """Use the shared fixture for control flow, with five-place integer arithmetic."""

    def __init__(self, revision, *, fixed=True, exact=True):
        self.number = units if fixed else float
        self.one = UNIT if fixed else 1.
        self.multiply = (lambda a, b: quotient(a * b, UNIT)) if fixed else operator.mul
        self.divide = (lambda a, b: quotient(a * UNIT, b)) if fixed else operator.truediv
        self.source = load_effects(revision)
        self.effects = {}
        self.local_context = {}
        self.maps = {} if exact else {("cmm", 0): 1}
        self.exact = exact
        self.operations = Counter()
        self.cases = 0
        self.found = None
        # Start at the matrix boundary. The data contains no individual locations.
        driver = self.source["sol_solve_country_pop_demand_solver"]
        start = max(i for i, n in enumerate(driver) if n.key == "set_variable"
                    and n.value[0].value == "sol_country_demand_anchor_count")
        assert driver[-1].key == "sol_country_demand_log_refresh"
        assert any(n.key == "every_owned_location" for n in driver[-2].value)
        self.source["replay_matrix"] = driver[start:-2]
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
            if op.key == "value": value = rhs
            elif op.key == "add": value += rhs
            elif op.key == "subtract": value -= rhs
            elif op.key == "multiply": value = self.multiply(value, rhs)
            elif op.key == "divide": value = self.divide(value, rhs)
            else: raise AssertionError(op.key)
        return value

    def run(self, effect, scope):
        if effect.startswith("sol_vertex_case_"):
            self.cases += 1
            self.visited.append(int(effect.removeprefix("sol_vertex_case_")))
        super().run(effect, scope)

    def test(self, node, scope):
        if node.key == "has_global_variable" and node.value.endswith("_exact_enabled"):
            return self.exact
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


class SolverReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = SolverRuntime(BASELINE)
        cls.after = SolverRuntime(None)

    def test_exact_zero_tie_and_raw_incumbent(self):
        matrix = [[int(r == c) for c in range(4)] for r in range(4)]
        for target, expected_cases in [([2]*4, 1), ([1]*4, 53)]:
            record = dict(L=5, matrix=matrix, target=target)
            self.assertEqual(self.before.replay(record, True), self.after.replay(record, True))
            self.assertEqual(self.before.cases, 209)
            self.assertEqual(self.after.cases, expected_cases)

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

    def test_ordered_subsystems_and_local_cleanup(self):
        def walk(nodes):
            for node in nodes:
                yield node
                if node.is_block():
                    yield from walk(node.value)
        driver = "sol_country_demand_run_vertex_selector"
        drivers = [rt.source[driver] for rt in (self.before, self.after)]
        visits = [[n.key if n.key != "sol_vertex_try" else
                   "sol_vertex_case_" + next(a.value for a in n.value if a.key == "case")
                   for n in walk(body) if n.key.startswith("sol_vertex_case_") or n.key == "sol_vertex_try"]
                  for body in drivers]
        self.assertEqual(visits[0], visits[1])
        self.assertEqual(len(set(visits[0])), 209)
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
                    self.assertEqual(removed, {n.value for n in drivers[1] if n.key == "remove_local_variable"})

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
            strategies = Counter()
            factor_differences = residual_differences = 0
            skipped = 0
            for record in records:
                with self.subTest(mode=mode, country=record["id"], tag=record["tag"]):
                    expected = before.replay(record)
                    actual = after.replay(record)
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


if __name__ == "__main__":
    unittest.main()
