"""Exercise the shipped lifecycle and compare active market tables with Round 5.3."""
from functools import lru_cache
from pathlib import Path
from itertools import product
import re
import subprocess
import sys
import unittest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from gen_market_unit_consumption import _find_effect_block, _load_good_rows
from gen_sol_chain import TARGET_NAMES
from gen_sol_state_gc import COMMON
from test_sol_substitution import ROOT, POPS, Runtime, Scope, parse, shipped_market_refresh
from data import Evaluator

BASELINE = "fbd2b0bd"
RETIRED = r"sol_market_(?:price_suppressed_\w+|unit_spending_\w+|base_spending_tribesmen)"
GUI_GET = r"GetVariableFromGlobalVariableMap\('gls_country_consumes_\w+', [\w.]+\)"
GUI_ZERO = re.compile(r"Select_CFixedPoint\((" + GUI_GET + r")\.IsSet, \1\.GetValue, '\(CFixedPoint\)0'\)")
OLD_COUNTS = (64, 64, 64, 64, 94)


@lru_cache(None)
def baseline(target):
    name = {"sol_pp_compatibility_submod": "zz_A_SOL_economy_effects.txt",
            "sol_mnt_compatibility_submod": "zz_SOL_MnT_compat_effects.txt",
            "sol_jtg_compatibility_submod": "zz_A_SOL_economy_effects.txt"}.get(target, "A_SOL_economy_effects.txt")
    file = Path("src") / target / COMMON / "scripted_effects" / name
    s = subprocess.check_output(["git", "show", f"{BASELINE}:{file.as_posix()}"], cwd=ROOT).decode("utf-8-sig")
    a, b = _find_effect_block(s)
    names = re.findall(r"add_to_global_variable_map = \{ name = (\w+) key = scope:sol_market_cache", s[a:b])
    return parse(s[a:b])[0].value, set(names), s[a:b]


def fixture(target, source, live_markets):
    rt = Runtime(_load_good_rows())
    rt.load_gc(target)
    rt.effects["sol_oos_trace_global"] = []
    name = "sol_clear_location_living_standard_modifiers"
    path = ROOT / "src/stable" / COMMON / "scripted_effects/A_SOL_economy_effects.txt"
    rt.effects[name] = next(n.value for n in parse(path.read_text(encoding="utf-8-sig")) if n.key == name)
    keys = sorted(set(re.findall(r"market_price\(goods:(\w+)\)", source)))
    rt.prices = {g: 3 + i / 5 for i, g in enumerate(keys)}
    values = sorted(set(re.findall(r"value = (sol_unit_consumption_\w+)", source)))
    rt.quantities = {v: (i % 13 + 1) / 37 for i, v in enumerate(values)}
    for i, market in enumerate(live_markets):
        market.prices = {g: rt.prices[g] * (0.4 if (i+j) % 2 else 2.1) for j, g in enumerate(keys)}
        market.supply = {g: j % 4 for j, g in enumerate(keys)}
    rt.world_markets = live_markets
    rt.countries = []
    rt.world_locations = []
    return rt


def gc_dispatcher(rt, base):
    hooks = ROOT / "src" / base / COMMON / "on_action/SOL_state_gc_on_actions.txt"
    actions = {n.key: n.value for n in parse(hooks.read_text(encoding="utf-8-sig"))}

    def dispatch(name, scope):
        for section in actions[name]:
            if section.key == "effect":
                rt.execute(section.value, scope)
            elif section.key == "on_actions":
                for child in section.value:
                    dispatch(child.key, scope)

    return dispatch


class StateGCTests(unittest.TestCase):
    @pytest.mark.slow
    def test_all_deployed_readers(self):
        for target, count in zip(TARGET_NAMES, OLD_COUNTS):
            with self.subTest(target=target):
                _, old_names, _ = baseline(target)
                retired = {n for n in old_names if re.fullmatch(RETIRED, n)}
                self.assertEqual(len(retired), count)
                body = shipped_market_refresh(target)
                loop = next(n.value for n in body if n.key == "every_market_in_world")
                writes = {n.value[0].value for n in loop if n.key == "add_to_global_variable_map"}
                self.assertEqual(writes, old_names - retired)
                self.assertEqual({n.value for n in body[:next(i for i,n in enumerate(body) if n.key == "every_market_in_world")]
                                  if n.key == "clear_global_variable_map"}, writes)
                seen = set()
                roots = [ROOT / "src" / target]
                if target not in ("stable", "sol_standalone"):
                    roots.insert(0, ROOT / "src/stable")
                for root in roots:
                    for p in root.rglob("*"):
                        if p.suffix not in {".gui", ".yml", ".txt"}: continue
                        s = p.read_text(encoding="utf-8-sig")
                        self.assertNotRegex(s, r"(?:global_variable_map\(|GetVariableFromGlobalVariableMap\(')" + RETIRED)
                        self.assertNotRegex(s, r"add_to_global_variable_map\s*=\s*\{\s*name\s*=\s*" + RETIRED)
                        if "gls_country_consumes_" not in s: continue
                        if p.suffix == ".gui":
                            self.assertNotIn("gls_country_consumes_", GUI_ZERO.sub("", s), str(p))
                            for match in GUI_ZERO.finditer(s):
                                seen.add(match[0])
                        else:
                            guarded = re.sub(r'has_global_variable_map = (gls_country_consumes_\w+)\s+'
                                             r'is_key_in_global_variable_map = \{ name = \1 target = ([\w:]+) \}\s*'
                                             r'(?:\}\s*if = \{ limit = \{ )?"global_variable_map\(\1\|\2\)" (?:> 0|!= 1)', '', s)
                            self.assertNotIn('global_variable_map(gls_country_consumes_', guarded, str(p))
                            self.assertNotRegex(s, r'add_to_global_variable_map = \{ name = gls_country_consumes_\w+ key = \S+ value = (?!1 \})')
                self.assertTrue(seen)
                # Exercise the real renderer expression evaluator with an unset
                # value, an explicit old zero, and a positive entry.
                for isset, value, expected in [(False, 97, 0), (True, 0, 0), (True, 1, 1)]:
                    evaluator = Evaluator([(r".*\.IsSet", isset), (r".*\.GetValue", value)], None, [])
                    for expr in seen:
                        self.assertEqual(evaluator.eval_str("[" + expr + "]"), expected)
                rt = Runtime(_load_good_rows())
                rt.load_gc(target)
                gc = rt.effects["sol_compact_country_goods"]
                self.assertEqual(sum(n.key == "if" and n.value[0].value[0].key == "has_global_variable_map"
                                     for n in gc), 87)

    @pytest.mark.slow
    def test_key_triggers_distinguish_missing_map_from_missing_key(self):
        country = Scope("country")
        for kind in ("global_", "", "local_"):
            with self.subTest(kind=kind):
                rt = Runtime(_load_good_rows())
                probe = f"is_key_in_{kind}variable_map = {{ name = sparse target = this }}"
                guard = f"has_{kind}variable_map = sparse"
                for condition in (probe, "NOT = { " + probe + " }"):
                    with self.assertRaisesRegex(AssertionError, "does not have the map under sparse"):
                        rt.condition(parse(condition), country)
                self.assertFalse(rt.condition(parse(guard + " " + probe), country))
                missing = f"OR = {{ NOT = {{ {guard} }} NOT = {{ {probe} }} }}"
                self.assertTrue(rt.condition(parse(missing), country))
                rt.execute(parse(f"add_to_{kind}variable_map = {{ name = sparse key = this value = 0 }}"), country)
                self.assertTrue(rt.condition(parse(probe), country))
                if kind:
                    self.assertFalse(rt.condition(parse(probe), Scope("country")))
                else:
                    with self.assertRaisesRegex(AssertionError, "does not have the map under sparse"):
                        rt.condition(parse(probe), Scope("country"))

    @pytest.mark.slow
    def test_compactor_land_population_truth_table(self):
        for target in TARGET_NAMES:
            with self.subTest(target=target):
                rt = fixture(target, baseline(target)[2], [])
                countries = [Scope("country", locations=[Scope("location")] if land else [],
                                   pops={"nobles": pop}) for land, pop in ((1, 1), (0, 1), (1, 0), (0, 0))]
                rt.countries = countries
                for c in countries:
                    rt.maps["gls_country_consumes_wheat", id(c)] = 1
                world = Scope("global")
                rt.run("sol_compact_country_goods", world)
                rt.run("sol_sweep_landless_country_state", world)
                for name in ("gls_goods_countries", "gls_country_consumes_wheat"):
                    self.assertEqual({key for (table, key) in rt.maps if table == name},
                                     {id(c) for c in countries[:3]})
                self.assertEqual(rt.operations["sol_compact_country_goods"], 0)
                for land, pop in ((1, 1), (1, 0), (0, 1), (0, 0)):
                    c = Scope("country", locations=[Scope("location")] * land, pops={"nobles": pop})
                    predicate = parse("NOT = { num_locations < 1 total_population <= 0 }")
                    self.assertEqual(rt.condition(predicate, c), bool(land and pop))

    @pytest.mark.slow
    def test_historical_solver_retirement_and_teardown(self):
        from sol_country_scratch import HISTORICAL_SOLVER_RETIRED, RETIRED
        path = "src/stable/in_game/common/scripted_effects/B_SOL_country_demand_solver.txt"
        def history(rev):
            return subprocess.check_output(["git", "show", f"{rev}:{path}"], cwd=ROOT).decode("utf-8-sig")
        audited = set(re.findall(r"set_variable = \{ name = (sol_approx_\w+) ", history("346c3f0f"))) - set(RETIRED)
        audited.add("sol_country_demand_strategy_factor_1_6")
        self.assertEqual(len(audited), 37)
        old = history("54b58c45")
        fields = re.findall(r"(?:name|target) = (sol_(?:approx_|country_demand_strategy_)[\w$]+)", old)
        expected = {field.replace("$strategy$", str(i)) for field in fields for i in range(1, 7)} - set(RETIRED)
        self.assertLessEqual(expected | audited, set(HISTORICAL_SOLVER_RETIRED))
        for target in TARGET_NAMES:
            rt = fixture(target, baseline(target)[2], [])
            for effect in ("sol_retire_country_scratch", "sol_clear_landless_country_state"):
                for fields in (audited, expected):
                    c = Scope("country", variables=dict.fromkeys(fields, 19) | {"keep": 3})
                    rt.run(effect, c)
                    self.assertEqual(c.variables, {"keep": 3}, (target, effect))

    @pytest.mark.slow
    def test_empty_callbacks_do_no_scalar_removals(self):
        for target in TARGET_NAMES:
            rt = fixture(target, baseline(target)[2], [])
            for effect, scope, field in (
                ("sol_gc_if_landless", Scope("country"), "sol_country_demand_solve_status"),
                ("sol_gc_unowned_location", Scope("location"), "sol_location_final_demand_scale"),
            ):
                scope.variables[field] = 1
                rt.run(effect, scope)
                self.assertFalse(scope.variables)
                before = rt.operations["remove_variable"]
                rt.run(effect, scope)
                self.assertEqual(rt.operations["remove_variable"], before, (target, effect))

    @pytest.mark.slow
    def test_partial_migration_master_off_and_target_switch(self):
        monthly_file = ROOT / "src/stable" / COMMON / "on_action/SOL_economy_on_actions.txt"
        action = next(n for n in parse(monthly_file.read_text(encoding="utf-8-sig"))
                      if n.key == "sol_economy_global_monthly_pulse")
        monthly = next(n.value for n in action.value if n.key == "effect")
        for target in TARGET_NAMES:
            with self.subTest(target=target):
                rt = fixture(target, baseline(target)[2], [])
                rt.master = False
                rt.globals["sol_sparse_maps_4201"] = 1  # Already visited by 5.4.
                active = Scope("country", human=False, pops={"clergy": 2}, variables={
                    "sol_sub_external_wheat": 1, "sol_original_m_4_4": 2, "gls_total_income": 3})
                historical = Scope("country", pops={"clergy": 1}, variables={"sol_country_demand_strategy_factor_1_6": 7})
                dead = Scope("country", variables={"sol_ls_sol_sample_12_day": 9})
                sites = [Scope("location", variables={field: 4}) for field in
                         ("sol_location_total_income", "sol_location_estate_buildings_clergy")]
                rt.world_locations, rt.countries, rt.all_countries = sites, [active, historical], [active, historical, dead]
                for g in ("jade", "silk"):
                    rt.maps["sol_market_price_suppressed_" + g, id(dead)] = 99
                    rt.maps["gls_country_consumes_" + g, id(dead)] = 1
                    rt.maps["gls_country_consumes_" + g, id(active)] = 1
                if target != "sol_jtg_compatibility_submod":
                    rt.maps["sol_market_consumes_jade", id(dead)] = 9
                if target == "sol_standalone":
                    # Standalone has no master switch.
                    dispatch = shipped_market_refresh(target)
                else:
                    dispatch = monthly
                rt.execute(dispatch, Scope("global"))
                self.assertFalse(any(scope.variables for scope in (active, historical, dead, *sites)))
                self.assertEqual(rt.maps, {("gls_country_consumes_"+g, id(active)): 1 for g in ("silk", "jade")}
                                 | {("gls_goods_countries", id(active)): 1})
                if target != "sol_standalone":
                    self.assertEqual(rt.operations["every_market_in_world"], 0)
                rt.execute(dispatch, Scope("global"))
                self.assertEqual(rt.operations["every_location_in_the_world"], 1)
                # Re-enter a previously certified target after another stack.
                rt.globals["sol_sparse_maps_active_schema"] = -1
                rt.maps["sol_market_price_suppressed_silk", id(dead)] = 1
                rt.execute(dispatch, Scope("global"))
                self.assertNotIn(("sol_market_price_suppressed_silk", id(dead)), rt.maps)
                self.assertEqual(rt.operations["every_location_in_the_world"], 2)

    @pytest.mark.slow
    def test_sparse_country_publication_churn_and_market_rebuild(self):
        from gen_market_unit_consumption import render_country_goods
        rt = Runtime(_load_good_rows())
        publish = parse("\n".join(render_country_goods(["wheat", "silk"])))
        c, m1, m2 = Scope("country"), Scope("market"), Scope("market")
        c.locations = [Scope("location", market=m) for m in (m1, m2)]
        rt.maps["sol_market_consumes_wheat", id(m2)] = 1
        rt.maps["gls_country_consumes_wheat", id(c)] = 0
        rt.maps["gls_country_consumes_silk", id(c)] = 1
        for expected in ((2, 2), (0, 0)):
            rt.operations.clear()
            rt.execute(publish, c)
            self.assertEqual((rt.operations["remove_from_global_variable_map"],
                              rt.operations["add_to_global_variable_map"]), expected)
            self.assertEqual(rt.maps["gls_country_consumes_wheat", id(c)], 1)
            self.assertNotIn(("gls_country_consumes_silk", id(c)), rt.maps)
        rt.maps.pop(("gls_country_consumes_wheat", id(c)))
        rt.operations.clear()
        rt.execute(publish, c)
        self.assertEqual(rt.operations["remove_from_global_variable_map"], 0)
        self.assertEqual(rt.operations["add_to_global_variable_map"], 1)
        for target, count in zip(TARGET_NAMES, (445, 445, 442, 445, 665)):
            body = shipped_market_refresh(target)
            cleared = {n.value for n in body if n.key == "clear_global_variable_map"}
            self.assertEqual(len(cleared), count)
            loop = next(n.value for n in body if n.key == "every_market_in_world")
            removes = {n.value[0].value for n in loop if n.key == "remove_from_global_variable_map"}
            self.assertFalse(cleared & removes, target)

    def test_inactive_positive_population_bank_and_missed_owner_event(self):
        for target in TARGET_NAMES:
            rt = fixture(target, "", [])
            fields = dict(sol_ls_rank=558, sol_ls_above_1=1, sol_ls_percentile_clergy=1,
                          sol_ls_rank_nobles=1, sol_ls_below_1=1, sol_ls_sol=16.63656,
                          sol_sub_multiplier_fruit=3, sol_engel_ready=1, keep=7)
            dead = Scope("country", active=False, pops={"nobles":53.55}, variables=fields.copy())
            bank = Scope("country", pops={"burghers":2}, variables=fields.copy())
            rt.countries, rt.all_countries = [bank], [dead, bank]
            for c in rt.all_countries:
                rt.maps["gls_country_consumes_wheat", id(c)] = 1
            site = Scope("location", variables={"sol_location_sol": 5, "keep": 3})
            owned = Scope("location", owner=bank, variables=site.variables.copy())
            rt.world_locations = [site, owned]
            rt.globals["sol_gc_next_location_year"] = 1347
            rt.run("sol_sweep_landless_country_state", Scope("global"))
            self.assertEqual(rt.operations["every_location_in_the_world"], 0)
            self.assertEqual(dead.variables, {"keep":7})
            self.assertNotIn(("gls_country_consumes_wheat", id(dead)), rt.maps)
            self.assertIn(("gls_country_consumes_wheat", id(bank)), rt.maps)
            self.assertEqual(bank.variables, {k:v for k,v in fields.items()
                                             if not k.startswith("sol_ls_") or k == "sol_ls_sol"})
            rt.year = 1347
            for _ in range(2):
                rt.run("sol_sweep_landless_country_state", Scope("global"))
            self.assertEqual(rt.operations["every_location_in_the_world"], 1)
            self.assertEqual(rt.globals["sol_gc_next_location_year"], 1357)
            self.assertEqual(site.variables, {"keep":3})
            self.assertEqual(owned.variables["sol_location_sol"], 5)

    @pytest.mark.slow
    def test_population_admission_preserves_landless_humans(self):
        def predicates(nodes):
            for node in nodes:
                if isinstance(node.value, list):
                    yield from predicates(node.value)
                else:
                    yield node.key, node.op, node.value

        for base in ("stable", "sol_standalone"):
            path = ROOT / "src" / base / COMMON / "on_action/SOL_economy_on_actions.txt"
            pulse = next(n for n in parse(path.read_text(encoding="utf-8-sig"))
                         if n.key == "sol_economy_global_monthly_pulse")
            checks = list(predicates(pulse.value))
            self.assertIn(("total_population", ">", "0"), checks)
            self.assertIn(("is_human", "=", "yes"), checks)
            self.assertNotIn("num_locations", [key for key, _, _ in checks])

    @pytest.mark.slow
    def test_unowned_location_with_isolated_engel_marker(self):
        for target, opt_in in product(TARGET_NAMES, (False, True)):
            base = target if target in ("stable", "sol_standalone") else "stable"
            rt = fixture(target, "", [])
            rt.target = target
            rt.maps['cmm', 0] = 1
            if opt_in:
                rt.globals['sol_ai_microstate_substitution_enabled'] = 1
            dispatch = gc_dispatcher(rt, base)
            for marker in ("sol_engel_factor_nobles_need", "sol_engel_funds_prepared", "sol_engel_ready",
                           "sol_engel_budget_v2_ready", "sol_engel_ui_schema"):
                with self.subTest(target=target, marker=marker, opt_in=opt_in):
                    loc = Scope("location", owner=None, variables={marker: 1, "keep": 1})
                    dispatch("on_location_changed_owner", loc)
                    self.assertEqual(loc.variables, {"keep": 1})
                    self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_owner_change_and_annexation_dispatch(self):
        for target in TARGET_NAMES:
            with self.subTest(target=target):
                base = target if target in ("stable", "sol_standalone") else "stable"
                rt = fixture(target, baseline(target)[2], [])
                dispatch = gc_dispatcher(rt, base)

                old = Scope("country", human=False)
                owner = Scope("country")
                loc = Scope("location", owner=owner)
                other = Scope("location", owner=old)
                old.locations = [other]
                owner.locations = [loc]
                for c in (old, owner):
                    c.variables = {"sol_ls_rank": 4, "keep": 1}
                    c.lists["sol_engel_nobles_goods_order"] = [Scope("goods")]
                    rt.scoped_maps[id(c), "sol_engel_nobles_goods_amounts"] = {Scope("goods"): 7}
                    rt.maps["gls_country_consumes_wheat", id(c)] = 1
                loc.variables = {"sol_engel_local_goods_retired_v2": 2, "sol_pp_ready": 1,
                                 "sol_location_trade_weight": 7, "keep": 1}
                rt.saved["loser"] = old
                dispatch("on_location_changed_owner", loc)
                self.assertIn("sol_location_trade_weight", loc.variables)
                self.assertIn("sol_ls_rank", old.variables)
                # The receiving microstate can be clean while its new location
                # still has the previous owner's Engel snapshot.
                owner.human = False
                loc.variables.update(sol_engel_factor_nobles_need=2, sol_engel_funds_prepared=1)
                dispatch("on_location_changed_owner", loc)
                self.assertNotIn("sol_engel_factor_nobles_need", loc.variables)
                self.assertNotIn("sol_engel_funds_prepared", loc.variables)
                self.assertIn("sol_pp_ready", loc.variables)
                old.locations = []
                dispatch("on_location_changed_owner", loc)
                self.assertEqual(old.variables, {"keep": 1})
                self.assertFalse(old.lists)
                self.assertFalse(rt.scoped_maps[id(old), "sol_engel_nobles_goods_amounts"])
                self.assertNotIn(("gls_country_consumes_wheat", id(old)), rt.maps)
                loc.owner = None
                rt.saved.pop("loser")
                dispatch("on_location_changed_owner", loc)
                self.assertEqual(loc.variables, {"keep": 1})
                rt.saved["target"] = owner
                dispatch("on_annexed", old)
                self.assertEqual(owner.variables["sol_ls_rank"], 4)
                owner.locations.clear()
                dispatch("on_annexed", old)
                self.assertEqual(owner.variables, {"keep": 1})

    @pytest.mark.slow
    def test_full_world_refresh_and_old_save_migration(self):
        for target in TARGET_NAMES:
            for enabled in (True, False):
                with self.subTest(target=target, enabled=enabled):
                    old_body, old_names, source = baseline(target)
                    retired = {n for n in old_names if re.fullmatch(RETIRED, n)}
                    live = [Scope("market"), Scope("market")]
                    dead = Scope("market")
                    world = Scope("global")
                    old, rt = [fixture(target, source, live) for _ in range(2)]
                    old.enabled = rt.enabled = enabled
                    landed = Scope("country", human=False, locations=[Scope("location")])
                    player = Scope("country", pops={"nobles": 5})
                    bank = Scope("country", human=False, pops={"burghers": 2})
                    landless = Scope("country", human=False)
                    inactive = Scope("country", human=False)
                    deleted = Scope("country")
                    unowned = Scope("location")
                    owned = landed.locations[0]
                    owned.owner = landed
                    rt.countries = [landed, player, bank, landless]
                    rt.all_countries = [*rt.countries, inactive]
                    rt.world_locations = [owned, unowned]
                    rt.globals["sol_market_pop_demand_maps_initialized"] = 1
                    for n in old_names:
                        for m in [*live, dead]:
                            rt.maps[n, id(m)] = -123
                    for county in [landed, player, bank, landless, inactive, deleted]:
                        county.variables = {"sol_country_demand_solve_status": 2, "sol_ls_sol_sample_12_day": 17,
                                            "sol_pp_ready": 1, "sol_engel_active": 1, "unrelated": 71}
                        for good, val in [("wheat",1), ("fish",0)]:
                            rt.maps["gls_country_consumes_"+good, id(county)] = val
                    for loc in [unowned, owned]:
                        loc.variables = {"sol_location_sol": 7, "sol_pp_ready": 1, "unrelated": 13}
                    # Leave a partial legacy country with no warm sentinel.
                    inactive.variables.pop("sol_country_demand_solve_status")
                    lazy = "sol_country_market_spending_nobles"
                    rt.maps[lazy, id(live[0])] = 0
                    rt.maps[lazy, id(dead)] = 77
                    rt.maps["sol_country_market_spending_owner",id(dead)] = landed
                    other = ("third_party_market", id(dead))
                    rt.maps[other] = 83
                    old.execute(old_body, world)
                    rt.execute(shipped_market_refresh(target), world)
                    for n in old_names - retired:
                        for m in live:
                            self.assertEqual(rt.maps[n,id(m)], old.maps[n,id(m)], n)
                    self.assertFalse(any(n in retired for n,_ in rt.maps))
                    self.assertEqual([(n,v) for (n,k),v in rt.maps.items() if k == id(dead)], [(other[0],83)])
                    self.assertEqual({k:v for (n,k),v in rt.maps.items() if n == lazy}, {id(live[0]):0})
                    self.assertEqual({k:v for (n,k),v in rt.maps.items() if n == "gls_country_consumes_wheat"},
                                     {id(landed):1,id(player):1,id(bank):1})
                    self.assertFalse(any(n == "gls_country_consumes_fish" for n,_ in rt.maps))
                    self.assertEqual(landless.variables, {"unrelated":71})
                    self.assertEqual(inactive.variables, {"unrelated":71})
                    self.assertEqual(unowned.variables, {"unrelated":13})
                    self.assertEqual(owned.variables["sol_location_sol"], 7)
                    self.assertEqual(landed.variables["sol_ls_sol_sample_12_day"],17)
                    self.assertEqual(player.variables["sol_country_demand_solve_status"],2)
                    self.assertEqual(bank.variables["sol_country_demand_solve_status"],2)
                    self.assertFalse(rt.local_context or rt.local_lists)
                    # A later complete deletion can bypass both native callbacks.
                    rt.countries.remove(landed)
                    rt.all_countries.remove(landed)
                    rt.globals["sol_state_gc_year"] -= 1
                    rt.execute(shipped_market_refresh(target), world)
                    self.assertNotIn(("gls_country_consumes_wheat",id(landed)),rt.maps)
                    self.assertEqual(rt.maps["gls_country_consumes_wheat",id(player)],1)
                    scans = rt.operations["every_country_including_inactive"]
                    rt.execute(shipped_market_refresh(target), world)
                    self.assertEqual(rt.operations["every_country_including_inactive"], scans)
                    self.assertEqual(rt.operations["every_location_in_the_world"],1)


if __name__ == "__main__":
    unittest.main()
