"""Exercise the shipped lifecycle and compare active market tables with Round 5.3."""
from functools import lru_cache
from pathlib import Path
import re
import subprocess
import sys
import unittest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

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


class StateGCTests(unittest.TestCase):
    def test_all_deployed_readers(self):
        goods_counts = {"sol_jtg_compatibility_submod": 86, "sol_pp_compatibility_submod": 57}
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
                            guarded = re.sub(r'is_key_in_global_variable_map = \{ name = (gls_country_consumes_\w+) target = ([\w:]+) \}\s*'
                                             r'"global_variable_map\(\1\|\2\)" > 0', '', s)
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
                                     for n in gc), goods_counts.get(target, 56))

    def test_population_admission_matches_native_resolution(self):
        for base in ("stable", "sol_standalone"):
            path = ROOT / "src" / base / COMMON / "resolutions/SOL_economy_resolution.txt"
            self.assertRegex(path.read_text(encoding="utf-8-sig"),
                             r"limit = \{ total_population > 0 \}\s+gls_full_refresh_country = yes")

    def test_owner_change_and_annexation_dispatch(self):
        for target in TARGET_NAMES:
            with self.subTest(target=target):
                base = target if target in ("stable", "sol_standalone") else "stable"
                hooks = ROOT / "src" / base / COMMON / "on_action/SOL_state_gc_on_actions.txt"
                actions = {n.key: n.value for n in parse(hooks.read_text(encoding="utf-8-sig"))}
                rt = fixture(target, baseline(target)[2], [])
                def dispatch(name, scope):
                    for section in actions[name]:
                        if section.key == "effect":
                            rt.execute(section.value, scope)
                        elif section.key == "on_actions":
                            for child in section.value:
                                dispatch(child.key, scope)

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
