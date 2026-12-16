"""Execute real pulse/apply control flow with the expensive solve boundary stubbed."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import json
import sys
import unittest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from gen_market_unit_consumption import _load_good_rows
from test_sol_substitution import Runtime, Scope, parse

ROOT = Path(__file__).resolve().parent.parent
SIZE = 'sol_location_pop_demand_modifier_size'
STATUS = 'sol_country_demand_solve_status'
MARKER = 'sol_ai_long_mod_applied'
MAINTENANCE = 'sol_estate_building_maintenance_initialized'
MONTHLY = 'sol_local_pop_demand_monthly_pulse'
YEARLY = 'sol_ai_yearly_pop_demand_pulse'
REPAIR = 'sol_repair_location_modifiers_on_owner_change'
TARGETS = ('stable', 'sol_standalone')


def block(nodes, key):
    return next(n.value for n in nodes if n.key == key)


def read_nodes(path):
    return parse(path.read_text(encoding='utf-8-sig'))


def dispatch_cmf_callback(rt, actions, setting, enabled):
    flag = sys.intern('sol__' + setting)
    actor = Scope('country', variables={'cmf_callback': flag})
    rt.scoped_maps[id(actor), 'cmm_is_global'] = {flag: 1}
    rt.maps['cmm', id(flag)] = int(enabled)
    for action in block(block(actions, 'cmf_on_callback'), 'on_actions'):
        rt.execute(block(block(actions, action.key), 'effect'), actor)


class CadenceRuntime(Runtime):
    def __init__(self, target, reduced=True, enabled=True):
        super().__init__(_load_good_rows(), enabled=enabled)
        # File-only tracing is disabled in normal builds and does not participate
        # in this economy fixture; its generated bodies are checked in test_sol_oos.
        self.effects['sol_oos_trace_country'] = []
        self.effects['sol_oos_trace_global'] = []
        self.target = target
        self.reduced = reduced
        self.master = True
        self.calls = Counter()
        self.native_writes = []
        self.month = 0  # May 1337 is month zero.
        self.expiry = {}
        self.countries = []
        self.native_definitions = {}
        self.script_values.update({n.key: n.value for n in read_nodes(
            ROOT/'src'/target/'in_game/common/script_values/SOL_living_standard_values.txt')})
        if target == 'stable':
            path = ROOT/'src/stable/in_game/common/scripted_effects/SOL_cmm_effects.txt'
            self.cmm_effects = {n.key: n.value for n in read_nodes(path)}
            self.effects['sol_invalidate_reduced_ai_modifier_markers'] = self.cmm_effects['sol_invalidate_reduced_ai_modifier_markers']
            aliases = ROOT/'.eu5-base/reference_mods/3692202776/in_game/common/scripted_effects/cmm_core_alias_effects.txt'
            self.effects['cmm_sync_bool_alias'] = block(read_nodes(aliases), 'cmm_sync_bool_alias')
            self.cmm_actions = read_nodes(ROOT/'src/stable/in_game/common/on_action/SOL_cmm_on_actions.txt')
        self.actions = {n.key:n.value for n in read_nodes(
            ROOT/'src'/target/'in_game/common/on_action/SOL_economy_on_actions.txt')}
        economy = {n.key:n.value for n in read_nodes(
            ROOT/'src'/target/'in_game/common/scripted_effects/A_SOL_economy_effects.txt')}
        for name in ('sol_apply_cached_location_modifiers', 'sol_apply_local_pop_demand_modifiers','sol_update_local_pop_demand_modifiers',
                     'sol_apply_location_living_standard_modifiers', 'sol_clear_location_living_standard_modifiers'):
            self.effects[name] = deepcopy(economy[name])
        # Record durations at the native modifier boundary; execute the original
        # write so size, replacement and removal still come from the packaged script.
        def adapt(nodes):
            for node in nodes:
                if node.key == 'add_location_modifier':
                    fields = {n.key: n.value for n in node.value}
                    name = 'fixture_write_' + fields['modifier']
                    self.native_definitions[name] = fields
                    self.effects[name] = [deepcopy(node)]
                    node.key, node.value = name, 'yes'
                elif isinstance(node.value, list):
                    adapt(node.value)
        adapt(self.effects['sol_apply_cached_location_modifiers'])
        adapt(self.effects['sol_apply_location_living_standard_modifiers'])
        self.effects['sol_count_location_estate_buildings'] = economy['sol_count_location_estate_buildings']
        self.effects['sol_update_estate_building_maintenance'] = []
        # The actual numerical solver is covered separately. This boundary stub
        # makes every recomputation visible and supplies a fresh location result.
        self.effects['sol_solve_country_pop_demand'] = parse('''
            set_variable = { name = sol_country_demand_solve_status value = 1 }
            every_owned_location = {
                set_variable = { name = sol_location_final_demand_scale value = 1.25 }
                set_variable = { name = sol_location_pop_demand_modifier_size value = 0.25 }
                set_variable = { name = sol_location_sol value = 12 }
            }
        ''')

    def value(self,node,scope,initial=0.):
        if node == 'current_date':
            return self.month
        if node == '1337.5.1':
            return 0
        if isinstance(node, str) and node.startswith('owner.'):
            return self.value(node[6:], scope.owner)
        if node == 'total_population' and not scope.pops and not any(loc.pops for loc in scope.locations):
            return int(bool(scope.locations))
        return super().value(node,scope,initial)

    def test(self,node,scope):
        if getattr(self, 'cmm_installed', False):
            aliases = {'sol_sol_is_on': 'sol_sol_on_enabled',
                       'sol_ai_reduced_freq_is_on': 'sol_ai_reduced_freq_enabled',
                       'sol_substitution_is_on': 'sol_substitution_enabled'}
            if node.key == 'has_global_variable' and node.value in aliases.values():
                return node.value in self.globals
            if node.key in aliases:
                enabled = aliases[node.key] in self.globals and 'sol_sol_on_enabled' in self.globals
                return enabled == (node.value == 'yes')
        if node.key == 'estate_type':
            return scope.identity == node.value
        if node.key == 'any_owned_location':
            return any(self.condition(node.value, loc) for loc in scope.locations)
        if node.key == 'has_global_variable' and node.value == 'sol_sol_on_enabled':
            return self.master
        if node.key == 'sol_ai_reduced_freq_is_on':
            return self.reduced == (node.value == 'yes')
        if node.key == 'sol_sol_is_on':
            return self.master == (node.value == 'yes')
        return super().test(node,scope)

    def run(self,name,scope):
        self.calls[name] += 1
        if name == 'sol_check_substitution_snapshot':
            raise AssertionError('Monthly cadence must never poll the snapshot')
        if name in self.native_definitions:
            fields = self.native_definitions[name]
            assert fields['mode'] == 'replace'
            self.expiry[scope, fields['modifier']] = self.month + self.value(fields['months'], scope)
            if fields['modifier'] == 'sol_local_pop_demand_modifier':
                self.native_writes.append((scope, self.value(fields['size'], scope)))
        return super().run(name,scope)

    def pulse(self,name,country):
        action=self.actions[name]
        conditions=next((n.value for n in action if n.key=='trigger'),[])
        if self.condition(conditions,country):
            self.execute(block(action,'effect'),country)
            return True
        return False

    def advance_month(self):
        self.month += 1
        for (loc, modifier), until in list(self.expiry.items()):
            if until <= self.month:
                loc.modifiers.pop(modifier, None)
                del self.expiry[loc, modifier]

    def callback(self, setting, compat=None, *, enabled=None):
        effects = self.cmm_effects
        if compat:
            path = next((ROOT/'src'/compat/'in_game/common/scripted_effects').glob('*cmm_effects.txt'))
            effects = {n.key.removeprefix('REPLACE:'): n.value for n in read_nodes(path)}
        self.effects['sol_handle_cmf_callback'] = effects['sol_handle_cmf_callback']
        settings = {'sol_on': self.master, 'ai_reduced_freq': self.reduced, 'substitution': self.enabled}
        if not getattr(self, 'cmm_installed', False):
            self.cmm_installed = True
            for key, state in settings.items():
                if state:
                    self.globals['sol_' + key + '_enabled'] = 1
        dispatch_cmf_callback(self, self.cmm_actions, setting, settings[setting] if enabled is None else enabled)



def country(human=False,cached=True):
    c=Scope('country',human=human)
    if cached:
        c.variables[STATUS]=1
    c.locations=[Scope('location',owner=c,variables={SIZE:0.6})]
    return c


class LifecycleRuntime(Runtime):
    """Execute real lifecycle dispatch; economic pulse bodies have separate tests."""
    def __init__(self, target):
        self.actions = {}
        folder = ROOT/'src'/target/'in_game/common/on_action'
        for filename in ('SOL_economy_on_actions.txt', 'SOL_migration_on_actions.txt'):
            if (folder/filename).exists():
                for node in read_nodes(folder/filename):
                    self.actions.setdefault(node.key, []).extend(node.value)
        self.migration_marker = None
        if 'sol_migration_stamp_new_game' in self.actions:
            stamp = block(self.actions['sol_migration_stamp_new_game'], 'effect')
            self.migration_marker = next(n.value for n in stamp if n.key == 'set_global_variable')
        self.effects = {'gls_recalculate_global_living_standard': []}
        self.flags = set()
        self.countries = [country(human=True), country(), country(human=True)]
        self.notifications = []
        self.calls = Counter()
        self.operations = Counter()
        self.local_context = {}
        self.master = True

    def test(self, node, scope):
        if node.key == 'has_global_variable':
            return node.value in self.flags
        if node.key == 'sol_sol_is_on':
            return self.master == (node.value == 'yes')
        return super().test(node, scope)

    def dispatch(self, name, scope):
        # These unrelated boundaries are exercised by CadenceTests or their
        # own feature tests, not by this migration/startup fixture.
        if name in {'sol_initialize_cmm_alias_defaults_game_start', 'sol_ae_game_start',
                    'sol_substitution_cleanup_monthly_pulse', 'sol_local_pop_demand_monthly_pulse'}:
            return
        nodes = self.actions.get(name, [])
        conditions = [n for section in nodes if section.key == 'trigger' for n in section.value]
        if not self.condition(conditions, scope):
            return
        for section in nodes:
            if section.key == 'effect':
                self.execute(section.value, scope)
            elif section.key == 'on_actions':
                for child in section.value:
                    self.dispatch(child.key, scope)

    def execute(self, nodes, scope):
        for node in nodes:
            if node.key == 'set_global_variable':
                self.flags.add(node.value if isinstance(node.value, str) else
                               next(n.value for n in node.value if n.key == 'name'))
            elif node.key == 'trigger_event_silently':
                self.dispatch(next(n.value for n in node.value if n.key == 'on_action'), scope)
            elif node.key == 'trigger_event_non_silently':
                # All recipients must observe the global stamp before any event.
                assert self.migration_marker in self.flags
                self.notifications.append((node.value, scope))
            elif node.key == 'every_country':
                conditions = next((n.value for n in node.value if n.key == 'limit'), [])
                for recipient in self.countries:
                    if self.condition(conditions, recipient):
                        self.execute(node.value, recipient)
            else:
                super().execute([node], scope)

    def run(self, name, scope):
        self.calls[name] += 1
        super().run(name, scope)


class CadenceTests(unittest.TestCase):
    def test_yearly_gdp_development_uses_one_owned_location_pass(self):
        actions = read_nodes(ROOT / 'src/stable/in_game/common/on_action/SOL_economy_on_actions.txt')
        yearly = block(block(actions, 'yearly_country_pulse'), 'on_actions')
        self.assertEqual([n.key for n in yearly].count('gdp_to_development_pulse'), 1)
        pulse = block(actions, 'gdp_to_development_pulse')
        self.assertCountEqual([(n.key, n.op, n.value) for n in block(pulse, 'trigger')], [
            ('num_locations', '>', '0'), ('sol_as_is_on', '=', 'yes'), ('sol_gdp_dev_is_on', '=', 'yes'),
        ])
        effect = block(pulse, 'effect')
        self.assertEqual([n.key for n in effect], ['every_owned_location'])
        locations = block(effect, 'every_owned_location')
        self.assertCountEqual([n.key for n in locations], ['limit', 'add_location_modifier'])
        self.assertCountEqual([(n.key, n.op, n.value) for n in block(locations, 'limit')], [
            ('is_land', '=', 'yes'), ('location_potential_tax_base', '>', '0'),
        ])
        modifier = block(locations, 'add_location_modifier')
        self.assertCountEqual([(n.key, n.value) for n in modifier], [
            ('modifier', 'gdp_to_development_modifier'), ('size', 'location_potential_tax_base'),
            ('years', '1'), ('mode', 'replace'),
        ])

    @pytest.mark.slow
    def test_recolonization_coalesces_monthly_repair(self):
        for target in TARGETS:
            rt, c = CadenceRuntime(target), country()
            rt.load_gc(target)
            hooks = ROOT / "src" / target / "in_game/common/on_action/SOL_state_gc_on_actions.txt"
            rt.actions.update({n.key: n.value for n in read_nodes(hooks) if n.key.startswith("sol_gc_")})
            # A zero-population owner may never receive an eligible solve. Native
            # expiry is a backstop, while normal monthly consumption is immediate.
            repair = block(rt.actions[REPAIR], "effect")
            owner_branch = block(block(block(repair, "else_if"), "if"), "owner")
            self.assertEqual(block(block(owner_branch, "set_variable"), "days"), "62")
            c.variables.update({MARKER: 1, MAINTENANCE: 1})
            for _ in range(2):
                loc = Scope("location", variables={"sol_location_final_demand_scale": 4,
                            "sol_location_estate_building_maintenance_clergy": 9}, modifiers={"sol_local_pop_demand_modifier": 3})
                loc.buildings = ["estate_type:clergy_estate"] * 2
                rt.pulse(REPAIR, loc)
                rt.pulse("sol_gc_owner_change", loc)
                self.assertFalse(loc.variables or loc.modifiers)
                loc.owner = c
                c.locations.append(loc)
                rt.pulse(REPAIR, loc)
                self.assertEqual(loc.variables["sol_location_estate_building_maintenance_clergy"], 2)
            self.assertEqual(c.variables["sol_needs_monthly_recalc"], 1)
            self.assertTrue(rt.pulse(MONTHLY, c))
            self.assertFalse(rt.pulse(MONTHLY, c))
            self.assertEqual(rt.calls["sol_solve_country_pop_demand"], 1)
            self.assertNotIn("sol_needs_monthly_recalc", c.variables)
            for loc in c.locations[1:]:
                self.assertEqual(loc.modifiers["sol_local_pop_demand_modifier"], .25)
                self.assertIn("sol_living_standard_high_growth_modifier", loc.modifiers)
                self.assertEqual(loc.variables["sol_location_estate_building_maintenance_clergy"], 2)
        mnt = ROOT / "src/sol_mnt_compatibility_submod/in_game/common/scripted_effects/zz_SOL_MnT_compat_effects.txt"
        self.assertEqual(dict((n.key, n.value) for n in read_nodes(mnt))["REPLACE:sol_count_location_estate_buildings"], [])

    @pytest.mark.slow
    def test_resolution_completion_after_cmm_disable_and_populated_landless_pulse(self):
        for target in TARGETS:
            rt = CadenceRuntime(target)
            resolution = read_nodes(ROOT / "src" / target / "in_game/common/resolutions/SOL_economy_resolution.txt")[0].value
            final = block(resolution, "effect")
            self.assertEqual(block(resolution, "days"), "1")
            rt.saved["recipient"] = Scope("situation")
            rt.effects["sol_ls_recalculate_world_ranking"] = []
            path = ROOT / "src" / target / "in_game/common/scripted_effects/A_SOL_economy_effects.txt"
            rt.effects["gls_full_refresh_country"] = block(read_nodes(path), "gls_full_refresh_country")
            rt.effects["gls_accumulate_panel_stats"] = []
            rt.effects["sol_solve_country_pop_demand"] += parse("set_variable = { name = sol_substitute_initialized value = 1 }")
            bank = Scope("country", human=False, pops={"burghers": 5})
            rt.countries = [bank]
            rt.execute(final, Scope("resolution"))
            self.assertFalse(rt.pulse("sol_substitution_cleanup_monthly_pulse", bank))
            self.assertEqual(bank.variables["sol_substitute_initialized"], 1)
            if target == "stable":
                c = country()
                rt.countries.append(c)
                rt.pulse(MONTHLY, c)
                self.assertTrue(c.locations[0].modifiers)
                c.variables["sol_needs_monthly_recalc"] = 1
                rt.callback("sol_on", enabled=False)
                self.assertNotIn("sol_sol_on_enabled", rt.globals)
                self.assertFalse(c.locations[0].modifiers)
                self.assertNotIn("sol_needs_monthly_recalc", c.variables)
                before = rt.operations.copy()
                rt.execute(final, Scope("resolution"))
                self.assertEqual(rt.operations, before)
                self.assertFalse(c.locations[0].modifiers)

    @pytest.mark.slow
    def test_feedback_survives_skipped_months_and_refreshes_on_anniversary(self):
        for target in TARGETS:
            rt, c = CadenceRuntime(target), country()
            place = c.locations[0]
            place.variables['sol_location_sol'] = 2
            self.assertTrue(rt.pulse(MONTHLY, c))
            for _ in range(12):
                rt.advance_month()
                self.assertFalse(rt.pulse(MONTHLY, c))
                self.assertAlmostEqual(place.modifiers['sol_living_standard_migration_modifier'], .04)
                self.assertNotIn('sol_living_standard_high_growth_modifier', place.modifiers)
            self.assertEqual(rt.calls['sol_solve_country_pop_demand'], 0)
            rt.pulse('sol_ai_yearly_pop_demand_pulse', c)
            self.assertEqual(rt.calls['sol_solve_country_pop_demand'], 1)
            self.assertAlmostEqual(place.modifiers['sol_living_standard_migration_modifier'], .24)
            self.assertEqual(place.modifiers['sol_living_standard_high_growth_modifier'], 1)
            self.assertEqual(c.variables[MARKER], 1)
            self.assertTrue(all(rt.expiry[place, mod] == 27 for mod in place.modifiers))

    @pytest.mark.slow
    def test_feedback_and_demand_clear_on_disabled_monthly_pulse(self):
        rt, c = CadenceRuntime('stable'), country()
        place = c.locations[0]
        place.variables['sol_location_sol'] = 0
        rt.pulse('sol_local_pop_demand_monthly_pulse', c)
        self.assertIn('sol_living_standard_low_growth_modifier', place.modifiers)
        rt.master = False
        rt.pulse('sol_substitution_cleanup_monthly_pulse', c)
        self.assertFalse(place.modifiers)
        self.assertNotIn(MARKER, c.variables)
        self.assertEqual(rt.calls['sol_solve_country_pop_demand'], 0)

    @pytest.mark.slow
    def test_ai_cached_months_ignore_all_snapshot_changes_and_substitution_modes(self):
        for target in TARGETS:
            for enabled in (False,True):
                with self.subTest(target=target,enabled=enabled):
                    rt=CadenceRuntime(target,enabled=enabled);c=country()
                    c.variables.update(sol_demand_snapshot_locations=999,sol_substitute_dirty=1)
                    c.external['cloth']=0.3
                    c.locations[0].market=Scope('market')
                    c.locations.append(Scope('location',owner=c,variables={SIZE:-0.4}))
                    for _ in range(12):
                        rt.pulse('sol_local_pop_demand_monthly_pulse',c)
                    self.assertEqual(rt.calls['sol_solve_country_pop_demand'],0)
                    self.assertEqual(rt.calls['sol_check_substitution_snapshot'],0)
                    self.assertEqual(len(rt.native_writes),2)
                    self.assertEqual([l.variables[SIZE] for l in c.locations],[0.6,-0.4])

    @pytest.mark.slow
    def test_humans_recompute_each_month(self):
        for target in TARGETS:
            with self.subTest(target=target):
                rt=CadenceRuntime(target);c=country(human=True)
                for _ in range(3):rt.pulse('sol_local_pop_demand_monthly_pulse',c)
                self.assertEqual(rt.calls['sol_solve_country_pop_demand'],3)
                self.assertEqual(c.locations[0].variables[SIZE],0.25)

    @pytest.mark.slow
    def test_ai_annual_pulse_recomputes_and_applies_immediately(self):
        for target in TARGETS:
            with self.subTest(target=target):
                rt=CadenceRuntime(target);c=country()
                rt.pulse('sol_ai_yearly_pop_demand_pulse',c)
                self.assertEqual(rt.calls['sol_solve_country_pop_demand'],1)
                self.assertEqual(rt.native_writes[-1][1],0.25)
                rt.pulse('sol_ai_yearly_pop_demand_pulse',country(human=True))
                self.assertEqual(rt.calls['sol_solve_country_pop_demand'],1)

    @pytest.mark.slow
    def test_new_country_initializes_once(self):
        for target in TARGETS:
            with self.subTest(target=target):
                rt=CadenceRuntime(target);c=country(cached=False)
                c.locations[0].variables.clear()
                for _ in range(2):rt.pulse('sol_local_pop_demand_monthly_pulse',c)
                self.assertEqual(rt.calls['sol_solve_country_pop_demand'],1)
                self.assertEqual([v for _,v in rt.native_writes],[0.25])

    @pytest.mark.slow
    def test_missing_location_is_neutral_until_annual_update(self):
        for target in TARGETS:
            with self.subTest(target=target):
                rt=CadenceRuntime(target);c=country()
                acquired=Scope('location',owner=c)
                c.locations.append(acquired)
                rt.pulse('sol_local_pop_demand_monthly_pulse',c)
                self.assertEqual(rt.calls['sol_solve_country_pop_demand'],0)
                self.assertEqual(acquired.variables[SIZE],0)
                self.assertEqual(c.locations[0].variables[SIZE],0.6)
                rt.pulse('sol_ai_yearly_pop_demand_pulse',c)
                self.assertEqual(acquired.variables[SIZE],0.25)

    @pytest.mark.slow
    def test_existing_zero_and_negative_coefficients_are_preserved(self):
        for target in TARGETS:
            with self.subTest(target=target):
                rt=CadenceRuntime(target);c=country()
                c.locations=[Scope('location',owner=c,variables={SIZE:v}) for v in (0,-1,-0.4,2)]
                rt.pulse('sol_local_pop_demand_monthly_pulse',c)
                self.assertEqual([v for _,v in rt.native_writes],[0,-1,-0.4,2])

    @pytest.mark.slow
    def test_control_changes_follow_current_controller_without_polling(self):
        for target in TARGETS:
            with self.subTest(target=target):
                rt=CadenceRuntime(target);c=country()
                rt.pulse('sol_local_pop_demand_monthly_pulse',c)
                c.human=True
                rt.pulse('sol_local_pop_demand_monthly_pulse',c)
                c.human=False
                rt.pulse('sol_local_pop_demand_monthly_pulse',c)
                self.assertEqual(rt.calls['sol_solve_country_pop_demand'],1)

    @pytest.mark.slow
    def test_old_save_and_date_gated_bootstrap(self):
        for target in TARGETS:
            rt, c = CadenceRuntime(target), country()
            rt.month = -2
            self.assertTrue(rt.pulse(MONTHLY, c))
            self.assertEqual(c.variables[MARKER], 1)
            self.assertNotIn(MAINTENANCE, c.variables)
            rt.advance_month()
            self.assertFalse(rt.pulse(MONTHLY, c))
            rt.advance_month()
            self.assertTrue(rt.pulse(MONTHLY, c))
            self.assertEqual(c.variables[MAINTENANCE], 1)
            self.assertFalse(rt.pulse(MONTHLY, c))
            self.assertEqual(rt.calls['sol_update_estate_building_maintenance'], 1)
            self.assertEqual(rt.calls['sol_solve_country_pop_demand'], 0)

    @pytest.mark.slow
    def test_ineligible_country_reenters_after_a_long_gap(self):
        for target in TARGETS:
            rt, c = CadenceRuntime(target), country()
            rt.pulse(MONTHLY, c)
            loc = c.locations.pop()
            rt.pulse('sol_substitution_cleanup_monthly_pulse', c)
            self.assertNotIn(MARKER, c.variables)
            for _ in range(16):
                rt.advance_month()
            c.locations.append(loc)
            self.assertTrue(rt.pulse(MONTHLY, c))
            self.assertEqual(rt.expiry[loc, 'sol_local_pop_demand_modifier'], rt.month + 15)

            sea = Scope('sea', owner=c)
            c.locations = [sea]
            rt.pulse(REPAIR, sea)
            rt.run('sol_apply_local_pop_demand_modifiers', c)
            self.assertFalse(sea.modifiers)
            self.assertNotIn(MARKER, c.variables)

    @pytest.mark.slow
    def test_takeover_replaces_durations_and_country_marker(self):
        for target in TARGETS:
            rt, c = CadenceRuntime(target), country()
            for human, months in [(False, 15), (True, 1), (False, 15)]:
                c.human = human
                self.assertTrue(rt.pulse(MONTHLY, c))
                place = c.locations[0]
                self.assertTrue(all(rt.expiry[place, m] == months for m in place.modifiers))
                self.assertEqual(MARKER in c.variables, not human)
            self.assertFalse(rt.pulse(MONTHLY, c))

    @pytest.mark.slow
    def test_owner_change_resets_country_multiplier_before_applying_modifier(self):
        raw = 'sol_location_raw_demand_scale'
        final = 'sol_location_final_demand_scale'
        modifier = 'sol_local_pop_demand_modifier'
        for target in TARGETS:
            rt = CadenceRuntime(target)
            hook = block(rt.actions['on_location_changed_owner'], 'on_actions')
            for cache, expected_size in [
                ({raw: 0.78135, final: 7.21451, SIZE: 6.21451}, -0.21865),
                ({final: 7.21451, SIZE: 6.21451}, 6.21451),
                ({}, 0),
            ]:
                with self.subTest(target=target, cache=cache):
                    owner = country()
                    site = Scope('location', owner=owner, variables=cache.copy(),
                                 modifiers={modifier: 6.21451})
                    owner.locations.append(site)
                    site.buildings = ['estate_type:clergy_estate'] * 2
                    for action in hook:
                        rt.pulse(action.key, site)
                    self.assertAlmostEqual(site.variables[SIZE], expected_size)
                    self.assertAlmostEqual(site.modifiers[modifier], expected_size)
                    if final in cache:
                        self.assertEqual(site.variables[final], cache.get(raw, cache[final]))
                        self.assertNotIn('sol_needs_monthly_recalc', owner.variables)
                        self.assertNotIn('sol_location_estate_building_maintenance_clergy', site.variables)
                    else:
                        self.assertEqual(site.variables['sol_location_estate_building_maintenance_clergy'], 2)
                        self.assertEqual(owner.variables['sol_needs_monthly_recalc'], 1)
                    self.assertFalse(rt.local_context)

    @pytest.mark.slow
    def test_owner_change_only_repairs_transferred_land(self):
        for target in TARGETS:
            rt = CadenceRuntime(target)
            hook = block(rt.actions['on_location_changed_owner'], 'on_actions')
            self.assertEqual([n.key for n in hook], [REPAIR])
            place = Scope('location')
            for human, size, sol, growth, months in [
                (False, None, 0, 'low', 15), (True, -0.25, 12, 'high', 1),
                (False, -0.25, None, None, 15),
            ]:
                owner = country(human)
                place.owner = owner
                if size is not None:
                    place.variables[SIZE] = size
                if sol is None:
                    place.variables.pop('sol_location_sol')
                else:
                    place.variables['sol_location_sol'] = sol
                rt.pulse(REPAIR, place)
                expected = {'sol_local_pop_demand_modifier'}
                if growth:
                    expected.update({'sol_living_standard_migration_modifier', f'sol_living_standard_{growth}_growth_modifier'})
                self.assertEqual(set(place.modifiers), expected)
                self.assertEqual(place.modifiers['sol_local_pop_demand_modifier'], size or 0)
                self.assertTrue(all(rt.expiry[place, m] == months for m in expected))
                self.assertNotIn(MARKER, owner.variables)
            place.owner = None
            rt.pulse(REPAIR, place)
            self.assertFalse(place.modifiers)
            self.assertEqual(rt.operations['every_owned_location'], 0)
            self.assertEqual(rt.calls['sol_solve_country_pop_demand'], 0)
            if target == 'stable':
                place.owner = country()
                rt.reduced = False
                rt.pulse(REPAIR, place)
                self.assertEqual(rt.expiry[place, 'sol_local_pop_demand_modifier'], 1)
                rt.master = False
                rt.pulse(REPAIR, place)
                self.assertFalse(place.modifiers)

    @pytest.mark.slow
    def test_cmm_callbacks_in_base_and_overrides(self):
        for compat in (None, 'sol_pp_compatibility_submod', 'sol_mnt_compatibility_submod'):
            rt, c = CadenceRuntime('stable'), country()
            rt.countries = [c]
            rt.pulse(MONTHLY, c)
            # Toggle twice before a tick: the old marker must not survive.
            rt.reduced = False
            rt.callback('ai_reduced_freq', compat)
            rt.reduced = True
            rt.callback('ai_reduced_freq', compat)
            self.assertNotIn(MARKER, c.variables)
            self.assertTrue(rt.pulse(MONTHLY, c))
            self.assertFalse(rt.pulse(MONTHLY, c))
            rt.reduced = False
            rt.callback('ai_reduced_freq', compat)
            self.assertTrue(rt.pulse(MONTHLY, c))
            self.assertNotIn(MARKER, c.variables)
            place = c.locations[0]
            self.assertTrue(all(rt.expiry[place, m] == 1 for m in place.modifiers))
            rt.reduced = True
            rt.callback('ai_reduced_freq', compat)
            self.assertTrue(rt.pulse(MONTHLY, c))
            self.assertTrue(all(rt.expiry[place, m] == 15 for m in place.modifiers))
            rt.master = False
            rt.callback('sol_on', compat)
            self.assertNotIn(MARKER, c.variables)
            self.assertFalse(place.modifiers)

    @pytest.mark.slow
    def test_performance_callbacks_target_only_eligible_microstates(self):
        for compat in (None, 'sol_pp_compatibility_submod', 'sol_mnt_compatibility_submod'):
            rt = CadenceRuntime('stable')
            rt.effects['gls_recalculate_global_living_standard'] = []
            eligible, large, human, empty, landless = [country() for _ in range(5)]
            human.human = True
            for c, size in ((eligible, 4), (large, 5), (human, 1), (empty, 1), (landless, 0)):
                c.locations = [Scope('location', owner=c, pops={'nobles': int(c is not empty)}) for _ in range(size)]
                c.variables.update(sol_substitute_initialized=1, sol_sub_size_cloth=2)
            rt.countries = [eligible, large, human, empty, landless]
            a, b = 'ai_microstate_substitution', 'solver_ai_full_sweep'
            for setting, enabled in ((b, True), (b, False), (a, True)):
                rt.callback(setting, compat, enabled=enabled)
                self.assertEqual('sol_' + setting + '_enabled' in rt.globals, enabled)
                self.assertEqual(rt.operations['every_country'], 0)
            rt.callback(a, compat, enabled=False)
            self.assertEqual(rt.operations['every_country'], 2)
            self.assertEqual(rt.calls['sol_update_local_pop_demand_modifiers'], 1)
            self.assertEqual(rt.calls['sol_clear_country_substitution'], 2)
            for loc in eligible.locations:
                self.assertEqual(loc.modifiers['sol_local_pop_demand_modifier'], .25)
            for c in (large, human):
                self.assertEqual(c.variables['sol_sub_size_cloth'], 2)
                self.assertFalse(any(loc.modifiers for loc in c.locations))
            for c in (landless, empty):
                self.assertNotIn('sol_sub_size_cloth', c.variables)
                self.assertNotIn('sol_substitute_initialized', c.variables)

            for master in ('substitution', 'sol_on'):
                rt.callback(a, compat, enabled=True)
                rt.callback(master, compat, enabled=False)
                self.assertIn('sol_ai_microstate_substitution_enabled', rt.globals)
                self.assertTrue(rt.condition(parse('sol_ai_microstate_skips_substitution = yes'), eligible))
                self.assertNotIn('sol_sub_size_cloth', large.variables)
                visits = rt.operations['every_country']
                rt.callback(a, compat, enabled=False)
                self.assertEqual(rt.operations['every_country'], visits)
                rt.callback(master, compat, enabled=True)

    @pytest.mark.slow
    def test_explicit_full_mod_monthly_ai_option_is_preserved(self):
        rt=CadenceRuntime('stable',reduced=False);c=country()
        for _ in range(2):rt.pulse('sol_local_pop_demand_monthly_pulse',c)
        rt.pulse('sol_ai_yearly_pop_demand_pulse',c)
        self.assertEqual(rt.calls['sol_solve_country_pop_demand'],2)

    @pytest.mark.slow
    def test_master_off_and_empty_countries_do_not_enter_monthly_solve(self):
        rt=CadenceRuntime('stable');rt.master=False
        rt.pulse('sol_local_pop_demand_monthly_pulse',country())
        self.assertEqual(rt.calls['sol_solve_country_pop_demand'],0)
        for target in TARGETS:
            rt=CadenceRuntime(target);c=Scope('country',human=False)
            rt.pulse('sol_local_pop_demand_monthly_pulse',c)
            self.assertEqual(rt.calls['sol_solve_country_pop_demand'],0)

    @pytest.mark.slow
    def test_yearly_registration_and_native_post_lobby_refresh_are_present(self):
        for target in TARGETS:
            with self.subTest(target=target):
                rt=CadenceRuntime(target)
                entries=block(rt.actions['yearly_country_pulse'],'on_actions')
                self.assertTrue(any(n.key=='sol_ai_yearly_pop_demand_pulse' for n in entries))
                startup=block(rt.actions['on_game_started_after_lobby'],'on_actions')
                self.assertEqual(sum(n.key=='gls_init_on_game_started_after_lobby' for n in startup),1)
                rt.effects['gls_recalculate_global_living_standard']=[]
                rt.pulse('gls_init_on_game_started_after_lobby',Scope('global'))
                self.assertEqual(rt.calls['gls_recalculate_global_living_standard'],1)
                if target=='stable':
                    rt.master=False
                    rt.pulse('gls_init_on_game_started_after_lobby',Scope('global'))
                    self.assertEqual(rt.calls['gls_recalculate_global_living_standard'],1)


class LifecycleTests(unittest.TestCase):
    def test_economics_waits_for_country_selection_and_respects_master(self):
        for target in TARGETS:
            with self.subTest(target=target):
                rt = LifecycleRuntime(target)
                rt.dispatch('on_game_start', Scope('global'))
                self.assertEqual(rt.calls['gls_recalculate_global_living_standard'], 0)
                rt.dispatch('on_game_started_after_lobby', Scope('global'))
                self.assertEqual(rt.calls['gls_recalculate_global_living_standard'], 1)
                if target == 'stable':
                    rt.master = False
                    rt.dispatch('on_game_started_after_lobby', Scope('global'))
                    self.assertEqual(rt.calls['gls_recalculate_global_living_standard'], 1)

    def test_native_new_game_stamp_prevents_migration_notice(self):
        rt = LifecycleRuntime('stable')
        metadata = json.loads((ROOT/'src/stable/.metadata/metadata.json').read_text(encoding='utf-8'))
        self.assertEqual(rt.migration_marker, f"SOL_migration_{metadata['version']}_seen")
        rt.dispatch('on_game_start', Scope('global'))
        self.assertIn(rt.migration_marker, rt.flags)
        for _ in range(2):
            for c in rt.countries:
                rt.dispatch('monthly_country_pulse', c)
        self.assertFalse(rt.notifications)

    def test_old_save_notifies_all_humans_once_even_with_legacy_flags(self):
        rt = LifecycleRuntime('stable')
        rt.flags.update({'sol_game_started_after_lobby', 'sol_is_new_game',
                         'SOL_migration_v3_seen', 'SOL_migration_260101_seen'})
        # Loading while paused dispatches no native monthly tick.
        self.assertFalse(rt.notifications)
        rt.dispatch('monthly_country_pulse', rt.countries[1])
        self.assertNotIn(rt.migration_marker, rt.flags)
        for _ in range(2):
            for c in rt.countries:
                rt.dispatch('monthly_country_pulse', c)
        self.assertEqual(rt.notifications, [('sol_migration.1', rt.countries[0]),
                                            ('sol_migration.1', rt.countries[2])])
        rt.dispatch('SOL_migration_fire_event', Scope('global'))
        self.assertEqual(len(rt.notifications), 2)
        self.assertEqual(rt.calls['gls_recalculate_global_living_standard'], 0)
        loaded = LifecycleRuntime('stable')
        loaded.flags = rt.flags.copy()
        for c in loaded.countries:
            loaded.dispatch('monthly_country_pulse', c)
        self.assertFalse(loaded.notifications)

    def test_already_migrated_save_skips_notice_with_sol_disabled(self):
        rt = LifecycleRuntime('stable')
        rt.master = False
        rt.flags.add(rt.migration_marker)
        for c in rt.countries:
            rt.dispatch('monthly_country_pulse', c)
        self.assertFalse(rt.notifications)
        rt.flags.clear()
        rt.dispatch('monthly_country_pulse', rt.countries[0])
        self.assertEqual(len(rt.notifications), 2)

    def test_legacy_gui_entrypoints_and_registrations_are_absent(self):
        names = ('sol_after_lobby_caller', 'sol_load_after_lobby_caller', 'sol_gls_init_caller')
        for target in TARGETS:
            root = ROOT/'src'/target
            for folder in ('in_game/gui', 'in_game/common/scripted_guis'):
                for path in (root/folder).rglob('*'):
                    if path.suffix in {'.txt', '.gui'}:
                        content = path.read_text(encoding='utf-8-sig')
                        for name in names:
                            self.assertNotIn(name, content, str(path))


if __name__ == '__main__':
    unittest.main()
