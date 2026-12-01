"""Check generated situation packages and execute their lifecycle and policy scripts."""

import codecs
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

import gen_sol_obsession_situations as situations
import gen_sol_obsession_trial as trial
from test_sol_obsession_trial import Mirror, Scope, mirror_country, parse
from validate import parse_script


COMMON = "in_game/common"
SITUATIONS = f"{COMMON}/situations/SOL_obs_situations.txt"
ACTIONS = f"{COMMON}/generic_actions/SOL_obs_situation_actions.txt"
AI_LISTS = f"{COMMON}/generic_action_ai_lists/SOL_obs_action_ai_lists.txt"
EFFECTS = f"{COMMON}/scripted_effects/SOL_obs_effects.txt"
VALUES = f"{COMMON}/script_values/SOL_obs_situation_values.txt"
MODIFIERS = "main_menu/common/static_modifiers/SOL_obs_modifiers.txt"
MESSAGES = "main_menu/gui/messagetypes/SOL_obs_messages.txt"
MAPS = "in_game/gfx/map/map_modes/SOL_obs_map_modes.txt"


def read(target, path):
    return (trial.ROOT / "src" / target / path).read_text(encoding="utf-8-sig")


def fields(nodes):
    return {key: value for key, _, value in nodes}


def shape(node):
    value = tuple(map(shape, node.value)) if node.is_block() else node.value
    return node.key, node.op, value


@pytest.mark.parametrize("target", situations.TARGETS)
def test_generated_bytes_and_cli_check(target):
    expected = situations.generated_files()
    assert len(expected) == 15
    assert expected == situations.generated_files()
    root = trial.ROOT / "src" / target
    before = {name: (root / name).read_bytes() for name in expected}
    assert before == expected
    result = subprocess.run(
        [sys.executable, "scripts/gen_sol_obsession_situations.py", "--target", target, "--check"],
        cwd=trial.ROOT, capture_output=True, text=True, check=True,
    )
    assert result.stderr == ""
    assert result.stdout.strip() == f"Checked 15 SOL Obsession situation files in {target}."
    assert {name: (root / name).read_bytes() for name in expected} == before


@pytest.mark.parametrize("target", situations.TARGETS)
def test_situations_have_native_hooks_and_share_map_heat_scale(target):
    generated = fields(map(shape, parse_script(read(target, SITUATIONS))))
    map_modes = fields(map(shape, parse_script(read(target, MAPS))))
    assert set(generated) == {f"sol_obs_{good}" for good in trial.GOODS}
    for good in trial.GOODS:
        key = f"sol_obs_{good}"
        situation = fields(generated[key])
        assert {"can_start", "outcome", "visible", "on_start", "on_monthly", "on_ended", "tooltip"} <= situation.keys()
        assert situation["is_data_map"] == "yes"
        assert situation["monthly_spawn_chance"] == "monthly_spawn_chance_unique"
        assert fields(situation["outcome"])["name"] == f"{key}_wave_subsides"
        shared_keys = {"map_color", "legend_key"}
        assert [node for node in generated[key] if node[0] in shared_keys] == [
            node for node in map_modes[key] if node[0] in shared_keys
        ]


@pytest.mark.parametrize("target", situations.TARGETS)
def test_actions_have_complete_registrations_and_localization(target):
    actions = fields(parse(read(target, ACTIONS)))
    lists = fields(parse(read(target, AI_LISTS)))
    messages = fields(parse(read(target, MESSAGES)))
    modifiers = fields(parse(read(target, MODIFIERS)))
    expected = {
        f"sol_obs_{good}_{policy}" for good in trial.GOODS
        for policy in ("patronage", "excise", "prohibition", "repeal")
    }
    assert len(actions) == 12 and actions.keys() == expected
    assert messages.keys() == {f"PERFORM_{action}_ACTION" for action in expected}
    assert modifiers.keys() == {f"{action}_mod" for action in expected if not action.endswith("_repeal")}
    assert len(lists) == 3
    for good in trial.GOODS:
        ai = fields(lists[f"sol_obs_{good}_actions"])
        assert fields(ai["potential"])["can_see_situation"] == f"situation:sol_obs_{good}"
        assert {key for key, _, _ in ai["actions"]} == {
            key for key in expected if key.startswith(f"sol_obs_{good}_")
        }
        for key, _, _ in ai["actions"]:
            action = fields(actions[key])
            assert action["type"] == "situation"
            assert (action["ai_tick"], action["ai_tick_frequency"]) == ("monthly", "12")
            selector = fields(action["select_trigger"])
            assert selector["target_flag"] == "recipient"
            assert selector["looking_for_a"] == "situation"
            assert fields(selector["visible"]) == {f"situation:sol_obs_{good}": "this", "situation_is_active": "yes"}

    required = expected | {f"{action}_desc" for action in expected}
    required |= {f"{key}_{suffix}" for key in messages for suffix in ("HEADER", "TITLE", "SETUP", "LOG", "MAP")}
    required |= {f"STATIC_MODIFIER_{suffix}_{key}" for key in modifiers for suffix in ("NAME", "DESC")}
    required |= {
        f"sol_obs_{good}{suffix}" for good in trial.GOODS
        for suffix in ("", "_desc", "_wave_subsides", "_wave_subsides_desc")
    }
    for language in ("english", "simp_chinese"):
        path = trial.ROOT / "src" / target / f"main_menu/localization/{language}/SOL_obs_situations_l_{language}.yml"
        data = path.read_bytes()
        assert data.startswith(codecs.BOM_UTF8)
        header, *lines = data.decode("utf-8-sig").splitlines()
        assert header == f"l_{language}:"
        keys = [re.fullmatch(r' (\w+): "[^"]+"', line)[1] for line in lines]
        assert len(set(keys)) == len(keys)
        assert required <= set(keys)


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("good", trial.GOODS)
def test_panels_use_native_read_only_widgets(target, good):
    source = read(target, f"in_game/gui/panels/situation/sol_obs_{good}.gui")
    assert not re.search(r"ScriptedGui|\bExecute\b", source, re.I)
    depth = 0
    for brace in re.findall(r"[{}]", source):
        depth += 1 if brace == "{" else -1
        assert depth >= 0
    assert depth == 0
    panel, = parse_script(source)
    assert panel.key == "situation_panel"
    assert {node.key for node in panel.value} == {
        "blockoverride:situation_panel_image", "blockoverride:situation_subheader_content",
        "blockoverride:situation_panel_main_content",
    }
    assert "situation_card_common = {" in source
    assert set(re.findall(r"Player\.MakeScope\.ScriptValue\('(\w+)'\)", source)) == {
        f"sol_obs_display_{field}_{good}" for field in (*trial.WORLD_COUNTERS, "hot20", "stance", "policy", "outcome")
    }
    icon = trial.ROOT / "src" / target / f"main_menu/gfx/interface/icons/situations/sol_obs_{good}.dds"
    assert icon.read_bytes()[:4] == b"DDS "


@pytest.mark.parametrize("target", trial.TARGETS)
@pytest.mark.parametrize("good", trial.GOODS)
def test_policy_cleanup_is_self_contained(target, good):
    mirror = Mirror()
    mirror.effects = fields(parse(read(target, EFFECTS)))
    clear = mirror.effects[f"sol_obs_clear_policy_{good}"]
    assert f"sol_obs_resolve_outcome_{good}" in mirror.effects
    registered = set(fields(parse(read(target, MODIFIERS)))) if target in situations.TARGETS else set()
    referenced = set(re.findall(r"sol_obs_\w+_mod", repr(clear)))
    assert referenced == {name for name in registered if name.startswith(f"sol_obs_{good}_")}
    country = Scope(num_locations=0)
    country.variables.update({
        f"sol_obs_{field}_{good}": 1 for field in ("wave_seen", "wave_months", "stance", "policy", "outcome")
    })
    country.modifiers.update(referenced)
    mirror.effect("sol_obs_update_country", country)
    assert not country.modifiers
    assert all(f"sol_obs_{field}_{good}" not in country.variables for field in ("wave_seen", "wave_months", "stance", "policy"))
    assert country.variables[f"sol_obs_outcome_{good}"] == 1


@pytest.mark.parametrize("good", trial.GOODS)
def test_global_wave_ends_after_consecutive_quiet_months_and_resolves_stragglers(good):
    # The map properties use color syntax beyond the numeric mirror's grammar.
    source = situations.situation(good).split("\n\tis_data_map = yes")[0] + "\n}"
    situation = fields(fields(parse(source))[f"sol_obs_{good}"])
    mirror = Mirror()
    country = Scope()
    country.variables.update({f"sol_obs_wave_seen_{good}": 1, f"sol_obs_stance_{good}": 25})
    world = Scope(every_country=[country])
    hot = f"sol_obs_world_hot_countries_{good}"
    assert not mirror.conditions(situation["can_start"], world, None)
    mirror.globals[hot] = 1
    assert mirror.conditions(situation["can_start"], world, None)
    mirror.run(situation["on_start"], world, None)
    outcome_trigger = fields(fields(situation["outcome"])["trigger"])["custom_tooltip"][1:]
    mirror.globals[hot] = 0
    for _ in range(24):
        mirror.run(situation["on_monthly"], world, None)
    assert not mirror.conditions(outcome_trigger, world, None)
    mirror.globals[f"sol_obs_sit_age_{good}"] = 239
    mirror.globals[hot] = 1
    mirror.run(situation["on_monthly"], world, None)
    assert mirror.globals[f"sol_obs_sit_quiet_months_{good}"] == 0
    mirror.globals[hot] = 0
    for _ in range(23):
        mirror.run(situation["on_monthly"], world, None)
    assert not mirror.conditions(outcome_trigger, world, None)
    mirror.run(situation["on_monthly"], world, None)
    if good == "coffee":
        assert not mirror.conditions(outcome_trigger, world, None)
        mirror.globals["sol_obs_coffee_origin_done"] = 1
    assert mirror.conditions(outcome_trigger, world, None)
    mirror.run(situation["on_ended"], world, None)
    assert country.variables[f"sol_obs_outcome_{good}"] == 1
    mirror.globals[hot] = 1
    assert not mirror.conditions(situation["can_start"], world, None)


@pytest.mark.parametrize("good", trial.GOODS)
def test_policy_actions_apply_shift_drift_clear_and_resolve(good):
    mirror = Mirror()
    mirror.effects = fields(parse(read("stable", EFFECTS)))
    actions = fields(parse(read("stable", ACTIONS)))
    actor, _ = mirror_country([0], [0])
    mirror.scopes["actor"] = actor
    stance, policy, hot, result = [f"sol_obs_{field}_{good}" for field in ("stance", "policy", "hot20", "outcome")]

    def perform(key):
        effect = fields(actions[f"sol_obs_{good}_{key}"])["effect"]
        mirror.run(effect, Scope(), None)

    actor.variables[hot] = 1
    perform("patronage")
    assert (actor.variables[stance], actor.variables[policy]) == (25, 1)
    assert actor.modifiers == {f"sol_obs_{good}_patronage_mod"}
    mirror.effect("sol_obs_update_country", actor)
    assert actor.variables[stance] == 26.5
    perform("excise")
    assert (actor.variables[stance], actor.variables[policy]) == (11.5, 2)
    assert actor.modifiers == {f"sol_obs_{good}_excise_mod"}
    for _ in range(13):
        mirror.effect("sol_obs_update_country", actor)
    assert actor.variables[stance] == 0
    perform("repeal")
    assert policy not in actor.variables and not actor.modifiers

    perform("prohibition")
    assert (actor.variables[stance], actor.variables[policy]) == (-25, -1)
    mirror.effect("sol_obs_update_country", actor)
    assert actor.variables[stance] == -26.5
    actor.variables[stance] = -99
    mirror.effect("sol_obs_update_country", actor)
    assert actor.variables[stance] == -100
    actor.variables[hot] = 0
    mirror.globals[f"sol_obs_sit_ended_{good}"] = 1
    mirror.effect("sol_obs_update_country", actor)
    assert actor.variables[result] == -1
    assert policy not in actor.variables and not actor.modifiers and mirror.random_rolls == 0


def test_monthly_totals_reset_and_coffee_origin_flag_uses_its_clock():
    mirror = Mirror()
    for effect in (
        "sync_centers", "update_country", "coffee_origin",
        *(f"{phase}_{good}" for good in trial.GOODS for phase in ("merchant_contact", "service")),
    ):
        mirror.effects[f"sol_obs_{effect}"] = ()
    first, second = Scope(), Scope()
    world = Scope(every_country=[first, second])
    mirror.globals.update(sol_obs_month=338, sol_obs_coffee_origin_month=100)
    for good in trial.GOODS:
        first.variables[f"sol_obs_hot20_{good}"] = 3
        second.variables.update({f"sol_obs_hot20_{good}": 2, f"sol_obs_outcome_{good}": 0})
    mirror.effect("sol_obs_month_step", world)
    assert "sol_obs_coffee_origin_done" not in mirror.globals
    for good in trial.GOODS:
        assert [mirror.globals[f"sol_obs_{field}_{good}"] for field in trial.WORLD_COUNTERS] == [5, 2, 1]
        first.variables[f"sol_obs_hot20_{good}"] = 0
    mirror.effect("sol_obs_month_step", world)
    assert mirror.globals["sol_obs_coffee_origin_done"] == 1
    for good in trial.GOODS:
        assert [mirror.globals[f"sol_obs_{field}_{good}"] for field in trial.WORLD_COUNTERS] == [2, 1, 1]


@pytest.mark.parametrize("good", trial.GOODS)
def test_display_values_distinguish_pending_from_tradition(good):
    mirror = Mirror()
    mirror.values.update(fields(parse(read("stable", VALUES))))
    country = Scope()
    for field in (*trial.WORLD_COUNTERS, "hot20", "stance", "policy"):
        assert mirror.resolve(f"sol_obs_display_{field}_{good}", country, None) == 0
    outcome = f"sol_obs_display_outcome_{good}"
    assert mirror.resolve(outcome, country, None) == 3
    country.variables[f"sol_obs_outcome_{good}"] = 0
    assert mirror.resolve(outcome, country, None) == 0
