"""Check generated situation packages and execute their lifecycle and policy scripts."""

import codecs
from decimal import Decimal
from functools import cache
from itertools import product
import json
import re
import struct
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from gen_sol_loc_fallbacks import LANGUAGES as FALLBACK_LANGUAGES
import gen_sol_obsession_situations as situations
import gen_sol_obsession_trial as trial
from dds_image_lib import flatten_rgba, read_dds, read_image_rgba
from icon_keying import alpha_bbox
from test_sol_obsession_trial import COMPARE, Mirror, Scope, fixed5, mirror_country, parse
from validate import parse_script


COMMON = "in_game/common"
SITUATIONS = f"{COMMON}/situations/SOL_obs_situations.txt"
ACTIONS = f"{COMMON}/generic_actions/SOL_obs_situation_actions.txt"
AI_LISTS = f"{COMMON}/generic_action_ai_lists/SOL_obs_action_ai_lists.txt"
PRICES = f"{COMMON}/prices/SOL_obs_prices.txt"
GOODS_DEMAND = f"{COMMON}/goods_demand/SOL_obs_goods_demand.txt"
PRICE_MODIFIER_TYPES = "main_menu/common/modifier_type_definitions/SOL_obs_price_modifiers.txt"
PRICE_MODIFIER_ICONS = "main_menu/common/modifier_icons/SOL_obs_price_modifiers.txt"
POLICY_MODIFIER_TYPES = "main_menu/common/modifier_type_definitions/SOL_obs_policy_modifiers.txt"
EFFECTS = f"{COMMON}/scripted_effects/SOL_obs_effects.txt"
SITUATION_EFFECTS = f"{COMMON}/scripted_effects/SOL_obs_situation_effects.txt"
EFFECT_LOCALIZATION = f"{COMMON}/effect_localization/SOL_obs_effect_loc.txt"
VALUES = f"{COMMON}/script_values/SOL_obs_situation_values.txt"
RUNTIME_VALUES = f"{COMMON}/script_values/SOL_obs_values.txt"
TRIGGERS = f"{COMMON}/scripted_triggers/SOL_obs_situation_triggers.txt"
RUNTIME_TRIGGERS = f"{COMMON}/scripted_triggers/SOL_obs_triggers.txt"
EVENTS = "in_game/events/SOL_obs_events.txt"
HISTORICAL_EVENTS = "in_game/events/SOL_obs_historical_events.txt"
HISTORICAL_EVENTS = "in_game/events/SOL_obs_historical_events.txt"
GENERIC_EVENTS = "in_game/events/SOL_obs_generic_events.txt"
LEGACY_EVENTS = "in_game/events/SOL_obs_legacy_events.txt"
LEGACY_ON_ACTIONS = f"{COMMON}/on_action/SOL_obs_legacy_on_actions.txt"
EVENT_OFFSETS = {"coffee": 0, "tea": 100, "tobacco": 200}
MODIFIERS = "main_menu/common/static_modifiers/SOL_obs_modifiers.txt"
CONCEPTS = "main_menu/common/game_concepts/SOL_obs_game_concepts.txt"
MESSAGES = "main_menu/gui/messagetypes/SOL_obs_messages.txt"
MAPS = "in_game/gfx/map/map_modes/SOL_obs_map_modes.txt"
POLICIES = ("restrict", "ignore", "promote")
POLICY_TEXTURES = {
    policy: f"gfx/interface/icons/generic_actions/sol_obs_policy_{policy}.dds"
    for policy in POLICIES
}
PLAQUE_TEXTURES = {
    policy: f"gfx/interface/sol_obs/sol_obs_btn_{policy}.dds"
    for policy in POLICIES
}
MEDALLION_STATES = ("rejection", "tradition", "obsession")
GLOW_TEXTURE = "gfx/interface/sol_obs/sol_obs_medal_glow.dds"
VANILLA = trial.ROOT / ".eu5-base/reference_game_files/game"
AGE_NUMBERS = {"age_3_discovery": 3, "age_4_reformation": 4, "age_5_absolutism": 5}


def read(target, path):
    return (trial.ROOT / "src" / target / path).read_text(encoding="utf-8-sig")


def fields(nodes):
    return {key: value for key, _, value in nodes}


def localized(target, language, file="SOL_obs_situations"):
    source = read(target, f"main_menu/localization/{language}/{file}_l_{language}.yml")
    return dict(re.findall(r'^ (\S+): "([^"\n]+)"$', source, re.M))


@pytest.mark.parametrize("target", trial.TARGETS)
@pytest.mark.parametrize("language", ("english", "simp_chinese"))
def test_fashion_titles_and_heat_maps(target, language):
    zh = language == "simp_chinese"
    maps = localized(target, language, "SOL_obs")
    strings = localized(target, language) if target in situations.TARGETS else None
    for good, en, cn in (
        ("coffee", "Age of Coffeehouses", "咖啡馆时代"),
        ("tea", "The Great Tea Trade", "万里茶路"),
        ("tobacco", "The Tobacco Craze", "烟草狂潮"),
    ):
        key = f"sol_obs_{good}"
        title = cn if zh else en
        assert maps[f"mapmode_{key}_name"] == title
        if strings is None:
            continue
        assert strings[key] == title
        base = en.removeprefix("The ")
        assert strings[f"{key}_requires_ended"] == (
            f"「{cn}」已在全球结束" if zh else f"The {base} has ended worldwide"
        )
        assert (cn if zh else f"the {base}") in strings[f"{key}_requires_started"]
        assert (cn if zh else f"the {base}") in strings[f"STATIC_MODIFIER_NAME_{key}_wave_demand_mod"]
        assert strings[f"{key}_wave_subsides"] == ("热潮消退" if zh else "The Wave Subsides")


def prose_key(body):
    text = fields(fields(body)["blockoverride:text"])
    assert text["align"] == "left|nobaseline" and int(text["max_width"]) > 0
    return text["text"]


@cache
def vanilla_societal_values():
    axes = fields(parse((VANILLA / COMMON / "societal_values/00_default.txt").read_text(encoding="utf-8-sig")))
    values = (VANILLA / "main_menu/common/script_values/default_values.txt").read_text(encoding="utf-8-sig")
    constants = dict(re.findall(r"^\s*(societal_value_(?:monthly_move|(?:minor|tiny)_move_to_\w+)) = (\S+)", values, re.M))
    return {axis: fields(body).get("age") for axis, body in axes.items()}, constants


class SituationMirror(Mirror):
    def __init__(self, *, age=1, **kwargs):
        super().__init__(**kwargs)
        self.age = age
        self.societal_value_ages, constants = vanilla_societal_values()
        self.values.update(constants)
        self.societal_value_changes = []

    def resolve(self, token, scope, prev):
        if token.startswith("societal_value:"):
            axis = token.removeprefix("societal_value:")
            unlock = self.societal_value_ages[axis]
            assert scope is not None, f"Missing country for {axis}"
            assert unlock is None or self.age >= AGE_NUMBERS[unlock], f"{axis} is locked in age {self.age}"
            return scope.links.get(token, 0)
        return super().resolve(token, scope, prev)

    def condition(self, item, scope, prev):
        key, op, rhs = item
        if key == "custom_tooltip":
            label, predicate = rhs
            assert label[:2] == ("text", "=")
            return self.condition(predicate, scope, prev)
        if op in ("<", "<=", ">", ">=") and isinstance(rhs, tuple):
            return COMPARE[op](self.value(key, scope, prev), self.value(rhs, scope, prev))
        if key == "current_age_or_later":
            assert op == "="
            ((parameter, assignment, age),) = rhs
            assert (parameter, assignment) == ("age", "=")
            return self.age >= AGE_NUMBERS[age]
        return super().condition(item, scope, prev)

    def effect(self, name, scope, prev=None):
        if name == "change_societal_value":
            axis = self.parameters["$type$"]
            constant = self.parameters["$value$"]
            assert constant in vanilla_societal_values()[1]
            token = f"societal_value:{axis}"
            delta = self.resolve(constant, scope, prev)
            scope.links[token] = self.resolve(token, scope, prev) + delta
            self.societal_value_changes.append((axis, delta))
            return
        body = self.effects[name]
        if len(body) == 1 and body[0][0] == "custom_description":
            effects = (node for node in body[0][2] if node[0] not in ("text", "value"))
            self.run(effects, scope, prev)
        else:
            super().effect(name, scope, prev)


def situation_mirror(target="stable", **kwargs):
    mirror = SituationMirror(**kwargs)
    mirror.effects = fields(parse(read(target, EFFECTS)))
    mirror.effects.update(fields(parse(read(target, SITUATION_EFFECTS))))
    mirror.effects["change_societal_value"] = ()
    for path in (RUNTIME_VALUES, VALUES):
        mirror.values.update(fields(parse(read(target, path))))
    for path in (RUNTIME_TRIGGERS, TRIGGERS):
        mirror.triggers.update(fields(parse(read(target, path))))
    mirror.static_modifiers = {
        modifier: {field: mirror.value(value, None, None) for field, _, value in effects if field != "game_data"}
        for modifier, _, effects in parse(read(target, MODIFIERS))
    }
    return mirror


def vector(props, key):
    return tuple(int(item) for item, _, _ in props[key])


def shape(node):
    value = tuple(map(shape, node.value)) if node.is_block() else node.value
    return node.key, node.op, value


def walk(node):
    yield node
    if node.is_block():
        for child in node.value:
            yield from walk(child)


def country_cards(main_content):
    return [body for key, _, body in fields(main_content)["vbox"] if key == "situation_card_common"]


RAW_CONDITION = re.compile(
    r"(?:^|\.)(?:has_(?:global_)?variable$|(?:global_)?var:|sol_obs_|country_named_script_value_equal)"
)


def assert_localized_conditions(nodes, triggers, descriptions, *, wrapped=False, negated=False):
    """Follow scripted predicates, including the shared country gate used by potential and visible."""
    for key, op, rhs in nodes:
        if key in ("custom_tooltip", "custom_description"):
            assert not wrapped and not negated, (key, rhs)
            assert isinstance(rhs, tuple) and len(rhs) == 2, ("one condition per row", rhs)
            label, predicate = rhs
            assert label[:2] == ("text", "=") and label[2]
            if key == "custom_description":
                assert label[2] in descriptions, label
            assert_localized_conditions((predicate,), triggers, descriptions, wrapped=True)
        elif key in triggers:
            assert rhs == "yes" and not wrapped, (key, rhs)
            assert_localized_conditions(triggers[key], triggers, descriptions, negated=negated)
        else:
            # An unlock helper's type parameter is an object ID, not a value comparison.
            if RAW_CONDITION.search(key) or (key != "type" and isinstance(rhs, str) and RAW_CONDITION.search(rhs)):
                assert wrapped, ("raw player condition", key, op, rhs)
            if isinstance(rhs, tuple):
                if wrapped:
                    assert key == "NOT" and len(rhs) == 1, ("one condition per row", key, rhs)
                assert_localized_conditions(rhs, triggers, descriptions, wrapped=wrapped,
                                            negated=negated or key in ("NOT", "NOR", "NAND"))


@pytest.mark.parametrize("target", situations.TARGETS)
def test_player_conditions_and_all_tooltip_keys(target):
    root = trial.ROOT / "src" / target
    scripts = {path: parse(path.read_text(encoding="utf-8-sig"))
               for path in (root / "in_game").rglob("SOL_obs*.txt")}
    triggers = {key: body for path, nodes in scripts.items() if path.parent.name == "scripted_triggers"
                for key, _, body in nodes}
    descriptions = {key: fields(body) for path, nodes in scripts.items() if path.parent.name == "trigger_localization"
                    for key, _, body in nodes}
    required = set()
    for variants in descriptions.values():
        assert {"none", "first", "third", "global"} <= variants.keys()
        required.update(variants.values())
        for role in ("first", "third", "global"):
            required.add(variants.get(f"{role}_not", f"NOT_{variants[role]}"))

    def scan(nodes, parent):
        for key, _, rhs in nodes:
            if key == "custom_tooltip":
                label = rhs if isinstance(rhs, str) else fields(rhs)["text"]
                required.add(label.strip('"'))
            if key in {"allow", "potential", "country_potential", "location_potential", "visible",
                       "enabled", "selectable_for", "can_start", "start", "can_end"} or (
                    key == "trigger" and parent in {"option", "outcome"}):
                assert_localized_conditions(rhs, triggers, descriptions)
            if isinstance(rhs, tuple):
                scan(rhs, key)

    for path, nodes in scripts.items():
        scan(nodes, path.stem)
    assert "sol_obs_tea_requires_ignore" in required
    for language in ("english", "simp_chinese"):
        translations = {}
        for path in (root / "main_menu/localization" / language).glob("SOL_obs*.yml"):
            translations.update(re.findall(r'^ (\S+): "([^"\n]+)"$', path.read_text(encoding="utf-8-sig"), re.M))
        assert required <= translations.keys(), (target, language, required - translations.keys())
        for label in required:
            text = translations[label]
            assert text.strip() and not re.search(r"拥有变量|没有变量|has no localization|\b(?:has_)?(?:global_)?variable\b", text)


@pytest.mark.parametrize("raw", (
    "NOT = { has_variable = sol_obs_outcome_tea }", "has_global_variable = sol_obs_sit_age_tea",
    "scope:actor ?= { sol_obs_display_policy_tea = 0 }", "global_var:sol_obs_sit_age_tea >= 240",
    "var:sol_obs_policy_tea ?= -1", "sol_obs_country_visible_tea = yes",
    "trigger_if = { limit = { has_variable = sol_obs_outcome_tea } }",
    "trigger_else = { country_named_script_value_equal = 0 }",
    "custom_tooltip = { text = a has_variable = x has_variable = y }",
    "custom_tooltip = { text = a AND = { has_variable = x has_variable = y } }",
    "NOT = { custom_tooltip = { text = a has_variable = x } }",
))
def test_player_condition_audit_rejects_leaks_and_collapsed_rows(raw):
    with pytest.raises(AssertionError):
        assert_localized_conditions(parse(raw), {"sol_obs_country_visible_tea": parse("sol_obs_hot20_tea > 0")}, {})


@pytest.mark.parametrize("target", situations.TARGETS)
def test_policy_requirements_match_each_checkmark(target):
    actions = fields(parse(read(target, ACTIONS)))
    mirror = situation_mirror(target)
    actor = Scope()
    for good, (policy, code) in product(trial.GOODS, zip(POLICIES, (-1, 0, 1))):
        key = f"sol_obs_{good}"
        allow = fields(actions[f"{key}_{policy}"])["allow"]
        assert allow == parse(f"""
            scope:actor ?= {{
                custom_tooltip = {{ text = {key}_requires_unsettled NOT = {{ has_variable = sol_obs_outcome_{good} }} }}
                custom_tooltip = {{ text = {key}_requires_{policy} NOT = {{ sol_obs_display_policy_{good} = {code} }} }}
            }}
        """)
        for settled, current in product((False, True), (None, -1, 0, 1)):
            actor.variables.clear()
            if settled:
                actor.variables[f"sol_obs_outcome_{good}"] = 0
            if current is not None:
                actor.variables[f"sol_obs_policy_{good}"] = current
            checks = [mirror.condition(row, actor, None) for row in fields(allow)["scope:actor"]]
            assert checks == [not settled, (current or 0) != code]


def test_stable_and_sol_standalone_obsession_assets_match_byte_for_byte():
    stable, standalone = (trial.ROOT / "src" / target for target in situations.TARGETS)
    stable_paths = {
        path.relative_to(stable).as_posix() for path in stable.rglob("*")
        if path.name.casefold().startswith("sol_obs") and path.is_file()
    }
    standalone_paths = {
        path.relative_to(standalone).as_posix() for path in standalone.rglob("*")
        if path.name.casefold().startswith("sol_obs") and path.is_file()
    }
    assert stable_paths == standalone_paths
    fallback_paths = {
        f"main_menu/localization/{lang}/{stem}_l_{lang}.yml"
        for lang in FALLBACK_LANGUAGES
        for stem in ("SOL_obs", "SOL_obs_effects", "SOL_obs_generic_events",
                     "SOL_obs_historical_events", "SOL_obs_legacy_events", "SOL_obs_situations")
    }
    assert fallback_paths <= stable_paths
    assert len(stable_paths - fallback_paths) == 91
    for path in sorted(stable_paths):
        assert (stable / path).read_bytes() == (standalone / path).read_bytes(), path


@pytest.mark.slow
def test_generated_bytes_and_cli_check():
    expected = situations.generated_files()
    assert len(expected) == 81
    roots = [trial.ROOT / "src" / target for target in situations.TARGETS]
    for root in roots:
        assert {name: (root / name).read_bytes() for name in expected} == expected
    result = subprocess.run(
        [sys.executable, "scripts/gen_sol_obsession_situations.py", "--target", "all", "--check"],
        cwd=trial.ROOT, capture_output=True, text=True, check=True,
    )
    assert result.stderr == ""
    assert result.stdout.splitlines() == [
        f"Checked {len(expected)} SOL Obsession situation files in {target}."
        for target in situations.TARGETS
    ]
    for root in roots:
        assert {name: (root / name).read_bytes() for name in expected} == expected


@pytest.mark.parametrize("target", ("stable", "sol_obsession_trial"))
def test_generated_obsession_scripts_use_optional_raw_material_checks(target):
    root = trial.ROOT / "src" / target
    for path in root.rglob("*SOL_obs*.txt"):
        assert not re.search(r"\braw_material\s*=\s*goods:", path.read_text(encoding="utf-8-sig")), path


@pytest.mark.parametrize("target", ("stable",))
def test_native_game_concepts_and_links(target):
    names = {
        "wave": ("game_concepts/sol_obs_concept_wave", "Fashion Wave", "风尚热潮"),
        "heat": ("game_concepts/sol_obs_concept_heat", "Fashion Heat", "风尚热度"),
        "stance": ("generic_actions/sol_obs_policy_ignore", "Fashion Stance", "风尚立场"),
        "outcome": ("disasters/end_requirements_green", "Fashion Outcome", "风尚结局"),
        "rejection": ("generic_actions/sol_obs_policy_restrict", "Rejection", "排斥"),
        "tradition": ("generic_actions/sol_obs_policy_ignore", "Tradition", "传统"),
        "obsession": ("game_concepts/sol_obs_concept_obsession", "Obsession", "痴迷"),
        "policy": ("generic_actions/sol_obs_policy_promote", "Fashion Policy", "风尚政策"),
        "incumbency": ("game_concepts/sol_obs_concept_incumbency", "Drink Incumbency", "饮品先占"),
    }
    definitions = parse_script(read(target, CONCEPTS))
    assert len(definitions) == len(names)
    assert fields(map(shape, definitions)) == {
        f"sol_obs_{name}": (("texture", "=", texture),)
        for name, (texture, _, _) in names.items()
    }
    icons = trial.ROOT / "src" / target / "main_menu/gfx/interface/icons"
    for texture, _, _ in names.values():
        if texture.startswith(("game_concepts/", "generic_actions/")):
            assert (icons / f"{texture}.dds").read_bytes()[:4] == b"DDS "

    reference = VANILLA / "main_menu/common/game_concepts/00_game_concepts.txt"
    vanilla = {node.key for node in parse_script(reference.read_text(encoding="utf-8-sig"))}
    for index, language in enumerate(("english", "simp_chinese"), 1):
        strings = localized(target, language)
        runtime = localized(target, language, "SOL_obs")
        for name, concept in names.items():
            key = f"game_concept_sol_obs_{name}"
            assert strings[key] == concept[index]
            assert strings[f"{key}_desc"]
        links = set(re.findall(r"\[(\w+)\|e\]", "\n".join((*strings.values(), *runtime.values()))))
        custom = {f"sol_obs_{name}" for name in names}
        assert custom <= links <= custom | vanilla
        for event_id in trial.PIVOT_EVENTS.values():
            assert "[sol_obs_incumbency|e]" in strings[f"{event_id}.desc"]
        assert "[sol_obs_heat|e]" in runtime["SOL_OBS_MAP_COFFEE_TT"]
        assert "[sol_obs_heat|e]" in strings["SOL_OBS_MAP_COFFEE_HEAT"]
        assert strings["SOL_OBS_MAP_OUTCOME_OBSESSION"] == "[sol_obs_obsession|e]"
        assert "[societal_value|e]" in strings["game_concept_sol_obs_stance_desc"]
        policy_desc = strings["game_concept_sol_obs_policy_desc"]
        assert "[societal_value|e]" in policy_desc and "0.10" in policy_desc
        terms = ("每月", "守旧", "创新") if language == "simp_chinese" else ("Each month", "Traditionalist", "Innovative")
        assert all(term in policy_desc for term in terms)
        assert policy_desc.count("10%") == policy_desc.count("5%") == 2
        for state in ("rejection", "obsession"):
            desc = strings[f"game_concept_sol_obs_{state}_desc"]
            assert all(term in desc for term in ("10%", "5%", "50%" if state == "rejection" else "100%"))
        assert "5%" in strings["game_concept_sol_obs_tradition_desc"]
        for good, name in (("coffee", "咖啡"), ("tea", "茶叶"), ("tobacco", "烟草")):
            title = name + "传统" if language == "simp_chinese" else good.title() + " Tradition"
            assert strings[f"STATIC_MODIFIER_NAME_sol_obs_{good}_tradition_mod"] == title


@pytest.mark.slow
@pytest.mark.parametrize("policy", POLICIES)
def test_policy_artwork_source_is_transparent_rgba(policy):
    source = trial.ROOT / f"assets/icons/obsession/sol_obs_policy_{policy}.png"
    image = read_image_rgba(source)
    assert (image.width, image.height) == (256, 256)
    assert source.read_bytes()[24:26] == bytes((8, 6))  # 8-bit RGBA PNG
    assert {0, 255} <= set(image.rgba[3::4])


@pytest.mark.parametrize("policy", POLICIES)
def test_policy_plaque_source_is_full_bleed_rgba(policy):
    source = trial.ROOT / f"assets/icons/obsession/sol_obs_btn_{policy}.png"
    image = read_image_rgba(source)
    assert (image.width, image.height) == (296, 120)
    assert source.read_bytes()[24:26] == bytes((8, 6))
    assert set(image.rgba[3::4]) == {255}


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("policy", POLICIES)
def test_policy_plaque_dds_has_full_dxt5_mip_chain(target, policy):
    path = trial.ROOT / "src" / target / "in_game" / PLAQUE_TEXTURES[policy]
    data = path.read_bytes()
    assert data[:4] == b"DDS " and data[84:88] == b"DXT5"
    height, width, linear_size, _, mips = struct.unpack_from("<5I", data, 12)
    assert (width, height, linear_size, mips) == (296, 120, 35_520, 9)
    mip_sizes = [
        ((max(1, width >> level) + 3) // 4) * ((max(1, height >> level) + 3) // 4) * 16
        for level in range(mips)
    ]
    assert len(data) == 128 + sum(mip_sizes)
    image = read_dds(path)
    assert (image.width, image.height) == (width, height)
    assert set(image.rgba[3::4]) == {255}


@pytest.mark.slow
@pytest.mark.parametrize("state", MEDALLION_STATES)
def test_medallion_source_preserves_silhouette_and_enamel(state):
    path = trial.ROOT / f"assets/icons/obsession/sol_obs_medal_{state}.png"
    image = read_image_rgba(path)
    assert (image.width, image.height) == (256, 256)
    assert path.read_bytes()[24:26] == bytes((8, 6))
    left, top, right, bottom = alpha_bbox(image)
    assert all(4 <= padding <= 6 for padding in (left, top, 256 - right, 256 - bottom))
    assert abs(left + right - 256) <= 1 and abs(top + bottom - 256) <= 1
    alpha = image.rgba[3::4]
    assert any(0 < value < 255 for value in alpha)
    assert all(alpha[y * 256 + x] == 255 for y in range(48, 208) for x in range(48, 208)
               if (x - 127.5) ** 2 + (y - 127.5) ** 2 <= 80 ** 2)
    for clasp in ((128, 8), (8, 128), (247, 128), (128, 247)):
        x, y = clasp
        assert max(alpha[y * 256 + x - 4:y * 256 + x + 5]) == 255


@pytest.mark.slow
def test_medallion_glow_source_is_white_and_radial():
    path = trial.ROOT / "assets/icons/obsession/sol_obs_medal_glow.png"
    image = read_image_rgba(path)
    assert (image.width, image.height) == (256, 256)
    assert path.read_bytes()[24:26] == bytes((8, 6))
    assert all(set(image.rgba[channel::4]) == {255} for channel in range(3))
    alpha = image.rgba[3::4]
    for y in range(256):
        row = alpha[y * 256:(y + 1) * 256]
        assert row == row[::-1]
        assert row == alpha[(255 - y) * 256:(256 - y) * 256]
        for x, value in enumerate(row):
            if (x - 127.5) ** 2 + (y - 127.5) ** 2 >= (0.97 * 128) ** 2:
                assert value == 0
    profile = alpha[128 * 256 + 128:129 * 256]
    peak = profile.index(max(profile))
    assert 0.68 < peak / 128 < 0.78
    assert list(profile[:peak]) == sorted(profile[:peak])
    assert list(profile[peak:]) == sorted(profile[peak:], reverse=True)


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("state", (*MEDALLION_STATES, "glow"))
def test_medallion_dds_keeps_transparency_and_full_mip_chain(target, state):
    path = trial.ROOT / f"src/{target}/in_game/gfx/interface/sol_obs/sol_obs_medal_{state}.dds"
    data = path.read_bytes()
    assert data[:4] == b"DDS " and data[84:88] == b"DXT5"
    assert struct.unpack_from("<5I", data, 12) == (128, 128, 16_384, 1, 8)
    assert len(data) == 128 + 16 * (32**2 + 16**2 + 8**2 + 4**2 + 2**2 + 3)
    image = read_dds(path)
    assert (image.width, image.height) == (128, 128)
    alpha = image.rgba[3::4]
    assert alpha[0] == 0 and any(0 < value < 255 for value in alpha)
    if state == "glow":
        assert alpha[64 * 128 + 64] == 0
        assert 150 <= max(alpha) <= 190
    else:
        assert all(alpha[y * 128 + x] == 255 for y in range(40, 88) for x in range(40, 88))
        # Low-alpha JPEG noise must not introduce bright red endpoints in the DDS bezel blocks.
        for index, coverage in enumerate(alpha):
            y, x = divmod(index, 128)
            if coverage > 10 and (x - 63.5) ** 2 + (y - 63.5) ** 2 > 55 ** 2:
                red, green = image.rgba[index * 4:index * 4 + 2]
                assert red <= 120 or green >= 0.45 * red


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("policy, holes, highlight", [
    ("restrict", ((102, 67), (102, 68)), (70, 82)),
    ("ignore", ((21, 74), (33, 75), (56, 70), (71, 70), (94, 75), (106, 74), (26, 41), (100, 41)),
     (57, 57)),
    ("promote", ((42, 37), (85, 37), (58, 34), (69, 34), (50, 107), (76, 107)), (59, 63)),
])
def test_policy_dds_padding_holes_and_edges(target, policy, holes, highlight):
    path = trial.ROOT / "src" / target / "main_menu" / POLICY_TEXTURES[policy]
    data = path.read_bytes()
    assert len(data) == 22_000
    assert data[:4] == b"DDS " and data[84:88] == b"DXT5"
    assert struct.unpack_from("<II", data, 12) == (128, 128)
    assert struct.unpack_from("<I", data, 28) == (8,)  # Full mip chain through 1x1

    image = read_dds(path)
    alpha = image.rgba[3::4]
    assert all(alpha.count(value) > 1000 for value in (0, 255))
    assert sum(0 < value < 255 for value in alpha) > 100
    left, top, right, bottom = alpha_bbox(image, threshold=63)
    padding = (left, top, 128 - right, 128 - bottom)
    assert 6 <= min(padding) <= 8
    assert abs(padding[0] - padding[2]) <= 1 and abs(padding[1] - padding[3]) <= 1
    for x, y in holes:
        assert alpha[y * 128 + x] <= 8
    x, y = highlight
    index = y * 128 + x
    assert alpha[index] == 255 and image.rgba[index * 4] >= 160

    composite = flatten_rgba(image, (22, 42, 62)).rgba
    # Check the one-pixel contour beside transparent pixels, including enclosed holes.
    for y in range(1, 127):
        for x in range(1, 127):
            index = y * 128 + x
            if alpha[index] and any(alpha[index + step] == 0 for step in (-128, -1, 1, 128)):
                assert min(composite[index * 4:index * 4 + 3]) < 200, (policy, x, y)


@pytest.mark.parametrize("target", ("stable",))
def test_situations_have_native_hooks_and_share_heat_and_outcome_stripes(target):
    generated = fields(parse(read(target, SITUATIONS)))
    map_modes = fields(parse(read(target, MAPS)))
    assert set(generated) == {f"sol_obs_{good}" for good in trial.GOODS}
    mirror = Mirror()
    mirror.values.update({"rgb { 235 190 65 }": "1", "rgb { 196 58 58 }": "-1"})
    for good in trial.GOODS:
        key = f"sol_obs_{good}"
        situation = fields(generated[key])
        assert {"can_start", "outcome", "visible", "on_start", "on_monthly", "on_ended", "tooltip"} <= situation.keys()
        assert "is_data_map" not in situation
        assert situation["monthly_spawn_chance"] == "monthly_spawn_chance_unique"
        assert fields(situation["outcome"])["name"] == f'"{key}_wave_subsides"'
        shared_keys = {"map_color", "secondary_map_color", "legend_key"}
        assert shared_keys <= situation.keys()
        assert [node for node in generated[key] if node[0] in shared_keys] == [
            node for node in map_modes[key] if node[0] in shared_keys
        ]
        stripe = situation["secondary_map_color"]
        ((branch, op, body),) = stripe
        assert (branch, op, body[0]) == ("if", "=", ("limit", "=", (
            ("is_land", "=", "yes"), ("has_owner", "=", "yes"),
        )))
        for is_land, has_owner, outcome in product((False, True), (False, True), (None, -1, 0, 1)):
            location = Scope(is_land=is_land, yes=True)
            if has_owner:
                location.links["owner"] = Scope()
                if outcome is not None:
                    location.links["owner"].variables[f"sol_obs_outcome_{good}"] = outcome
            expected = (outcome or 0) if is_land and has_owner else 0
            assert mirror.value(stripe, location, None) == expected


@pytest.mark.slow
@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good", trial.GOODS)
def test_generic_events_dispatch_from_each_goods_native_monthly_hook(target, good):
    situation = fields(fields(parse(read(target, SITUATIONS)))[f"sol_obs_{good}"])
    monthly = situation["on_monthly"]
    dispatch, = (body for key, op, body in monthly if key == "every_country" and op == "=")
    limit = f"""limit = {{
        is_human = yes
        sol_obs_country_visible_{good} = yes
        NOT = {{ has_variable = sol_obs_outcome_{good} }}
        NOT = {{ has_variable = sol_obs_ev_cd_{good} }}
    }}"""
    offset = EVENT_OFFSETS[good]
    branches = "\n".join(
        f"10 = {{ trigger_event_non_silently = {{ id = sol_obs_gen.{offset + number} days = 1 }} }}"
        for number in range(1, 12)
    )
    assert dispatch == parse(f"{limit} random_list = {{ 260 = {{ }} {branches} }}")

    mirror = situation_mirror(target)
    country = Scope(num_locations=5, is_human=True, yes=True)
    assert not mirror.conditions(fields(dispatch)["limit"], country, None)
    country.variables[f"sol_obs_hot20_{good}"] = 1
    country.variables.update({f"sol_obs_ev_cd_{other}": 1 for other in trial.GOODS if other != good})
    assert mirror.conditions(fields(dispatch)["limit"], country, None)
    country.links["is_human"] = False
    assert not mirror.conditions(fields(dispatch)["limit"], country, None)
    country.links["is_human"] = True
    country.variables[f"sol_obs_ev_cd_{good}"] = 1
    assert not mirror.conditions(fields(dispatch)["limit"], country, None)
    del country.variables[f"sol_obs_ev_cd_{good}"]
    country.variables[f"sol_obs_outcome_{good}"] = 0
    assert not mirror.conditions(fields(dispatch)["limit"], country, None)


@pytest.mark.parametrize("target", ("stable",))
def test_generic_event_namespace_and_static_modifier_inventory(target):
    assert parse(read(target, GENERIC_EVENTS))[0] == ("namespace", "=", "sol_obs_gen")
    assert [key for key, _, _ in parse(read(target, GENERIC_EVENTS))[1:]] == [
        f"sol_obs_gen.{offset + number}" for offset in EVENT_OFFSETS.values() for number in range(1, 12)
    ]
    assert [key for key, _, _ in parse(read(target, EVENTS))] == ["namespace", "sol_obs_tea_pivot.1", "sol_obs_tea_pivot.2"]
    suffixes = ("restrict", "promote", "wave_demand", *MEDALLION_STATES)
    assert set(fields(parse(read(target, MODIFIERS)))) == {
        f"sol_obs_{good}_{suffix}_mod" for good in trial.GOODS for suffix in suffixes
    }


@pytest.mark.parametrize("target", ("stable",))
def test_market_surge_goods_demands(target):
    demands = "\n".join(
        f"sol_obs_{good}_market_surge = {{ {good} = 10 hidden = yes category = special_demands }}"
        for good in trial.GOODS
    )
    assert parse(read(target, GOODS_DEMAND)) == parse(
        demands + "\nsol_obs_tobacco_bootstrap = { tobacco = 20 category = special_demands }")


@pytest.mark.parametrize("target", ("stable", "sol_obsession_trial"))
def test_tobacco_bootstrap_is_packaged_with_runtime_and_bilingual_demand(target):
    demand = fields(parse(read(target, GOODS_DEMAND)))["sol_obs_tobacco_bootstrap"]
    assert fields(demand) == {"tobacco": "20", "category": "special_demands"}
    runtime = fields(parse(read(target, EFFECTS)))
    assert fields(fields(runtime["sol_obs_tobacco_bootstrap_market"])["add_temporary_demand"]) == {
        "type": "demand:sol_obs_tobacco_bootstrap", "months": "240",
    }
    for language, name in (("english", "Colonial Tobacco Demand"), ("simp_chinese", "烟草试销需求")):
        assert localized(target, language, file="SOL_obs")["sol_obs_tobacco_bootstrap"] == name


def assert_option_societal_shifts(mirror, actual, original, changes):
    assert actual[:2] == original[:2]
    original_body = original[2]
    assert actual[2][:len(original_body)] == original_body
    effects = actual[2][len(original_body):]
    assert bool(effects) == bool(changes)
    for age in range(1, 7):
        mirror.age = age
        mirror.societal_value_changes.clear()
        country = Scope()
        mirror.run(effects, country, None)
        expected = [(axis, delta) for ages, axis, delta in changes if age in ages]
        assert mirror.societal_value_changes == expected


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good", trial.GOODS)
def test_all_generic_event_triggers_illustrations_and_options(target, good):
    hot = f"sol_obs_display_hot20_share_{good}"
    producing = f"any_owned_location = {{ raw_material ?= goods:{good} }}"
    world_hot = f"sol_obs_world_hot_countries_{good}"
    triggers = (
        f"has_ports = yes {hot} < 0.45 capital ?= {{ is_land = yes has_owner = yes }}",
        f"{hot} < 0.45",
        f"{hot} < 0.50",
        f"{hot} >= 0.25 NOT = {{ {producing} }}",
        f"sol_obs_display_market_demand_{good} > 0 sol_obs_display_market_fulfillment_{good} < 0.45 {hot} >= 0.15",
        f"{producing} has_global_variable = {world_hot} global_var:{world_hot} >= 3",
        f"{hot} >= 0.20",
        f"{hot} >= 0.30",
        f"sol_obs_display_policy_{good} = -1 {hot} >= 0.15",
        f"sol_obs_display_hot45_share_{good} >= 0.20",
        "any_owned_location = { is_market_center = yes }",
    )

    def stance(amount):
        return f"sol_obs_change_stance_{good} = {{ value = {amount} }}"

    def satisfaction(estate, direction):
        return f"add_estate_satisfaction = {{ type = estate_type:{estate}_estate value = estate_satisfaction_mild_{direction} }}"

    up, down = stance(15), stance(-15)
    gold, cost = "change_gold_effect = { scale = 2 }", "change_gold_effect = { scale = -2 }"
    power_loss = "add_government_power = government_power_extreme_penalty"
    merchants_down = satisfaction("burghers", "penalty")
    merchants_up = satisfaction("burghers", "bonus")
    clergy_down = satisfaction("clergy", "penalty")
    options = (
        (f"sol_obs_pulse_capital_{good} = {{ value = 12 }}",),
        (up, f"add_government_power = government_power_extreme_bonus {satisfaction('nobles', 'penalty')}"),
        (up, down),
        (f"{gold} {merchants_down}", down, f"{merchants_up} {cost}"),
        (cost, f"{down} {satisfaction('peasants', 'penalty')}"),
        (f"{gold} {merchants_down}", up),
        (up, f"{gold} {power_loss}", f"add_stability = stability_mild_bonus {merchants_down}"),
        (f"{satisfaction('clergy', 'bonus')} {merchants_down}", f"{merchants_up} {clergy_down}", down),
        (f"sol_obs_switch_policy_ignore_{good} = yes {power_loss}",
         f"{down} add_stability = stability_mild_penalty", f"{gold} add_prestige = prestige_mild_penalty"),
        (f"add_prestige = prestige_mild_bonus {clergy_down}",),
        (f"""if = {{
            limit = {{ exists = scope:target_market }}
            scope:target_market = {{
                add_temporary_demand = {{ type = demand:sol_obs_{good}_market_surge years = 10 }}
            }}
        }}""",),
    )
    estates = ("burghers", "nobles", "clergy", "burghers", "peasants", "burghers", "burghers", "clergy",
               "burghers", "burghers", "burghers")
    all_ages = range(1, 7)
    changes = {
        (2, "a"): ((all_ages, "traditionalist_vs_innovative", 5),),
        (2, "b"): ((all_ages, "traditionalist_vs_innovative", -5),),
        (4, "a"): ((range(1, 4), "capital_economy_vs_traditional_economy", 5),
                   (range(4, 7), "mercantilism_vs_free_trade", -5)),
        (4, "c"): ((range(1, 4), "capital_economy_vs_traditional_economy", -5),
                   (range(4, 7), "mercantilism_vs_free_trade", 5)),
        (7, "a"): ((all_ages, "traditionalist_vs_innovative", 5),),
        (7, "c"): ((all_ages, "traditionalist_vs_innovative", -5),),
        (8, "a"): ((all_ages, "spiritualist_vs_humanist", -5),),
        (8, "b"): ((all_ages, "spiritualist_vs_humanist", 5),),
    }
    events = fields(parse(read(target, GENERIC_EVENTS)))
    mirror = situation_mirror(target)
    for number, (extra, estate, choices) in enumerate(zip(triggers, estates, options), start=1):
        key = f"sol_obs_gen.{EVENT_OFFSETS[good] + number}"
        dedup = f"sol_obs_seen_{good}_{number}"
        seen_years = {5: 15, 9: 15, 11: 10}.get(number)
        flag = f"{{ name = {dedup} value = yes years = {seen_years} }}" if seen_years is not None else dedup
        select_market = """
            random_owned_location = {
                limit = { is_market_center = yes exists = market }
                market = { save_scope_as = target_market }
            }
        """ if number == 11 else ""
        expected = parse(f"""
            type = country_event
            category = situation_event
            title = {key}.title
            desc = {key}.desc
            outcome = neutral
            illustration_tags = {{ 10 = regular 10 = interior }}
            trigger = {{
                sol_obs_country_visible_{good} = yes
                NOT = {{ has_variable = sol_obs_outcome_{good} }}
                NOT = {{ has_variable = {dedup} }}
                {extra}
            }}
            immediate = {{
                event_illustration_estate_effect = {{
                    foreground = estate_type:{estate}_estate
                    background = estate_type:{estate}_estate
                }}
                set_variable = {{ name = sol_obs_ev_cd_{good} value = yes months = 18 }}
                set_variable = {flag}
                {select_market}
            }}
        """)
        assert events[key][:-len(choices)] == expected, key
        for letter, effects, option in zip("abc", choices, events[key][-len(choices):]):
            original, = parse(f"option = {{ name = {key}.{letter} {effects} }}")
            assert_option_societal_shifts(mirror, option, original, changes.get((number, letter), ()))


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("language", ("english", "simp_chinese"))
def test_generic_event_localization_covers_every_reference(target, language):
    file = "SOL_obs_generic_events"
    path = trial.ROOT / "src" / target / f"main_menu/localization/{language}/{file}_l_{language}.yml"
    data = path.read_bytes()
    assert data.startswith(codecs.BOM_UTF8)
    header, *lines = data.decode("utf-8-sig").splitlines()
    assert header == f"l_{language}:"
    assert all(re.fullmatch(r' [\w.]+: "[^"\n]+"', line) for line in lines)
    loc = localized(target, language, file)
    assert len(lines) == len(loc)

    required = set()
    for key, _, event in parse(read(target, GENERIC_EVENTS))[1:]:
        props = fields(event)
        required.update((props["title"], props["desc"]))
        assert props["title"] == f"{key}.title" and props["desc"] == f"{key}.desc"
        for field, _, body in event:
            if field == "option":
                option = fields(body)
                required.add(option["name"])
    assert len(required) == 135
    chinese = language == "simp_chinese"
    venues = ("咖啡馆", "茶馆", "烟馆") if chinese else ("Coffeehouses", "Teahouses", "Smoking Parlors")
    names = ("咖啡", "茶叶", "烟草") if chinese else ("Coffee", "Tea", "Tobacco")
    for (good, offset), venue, name in zip(EVENT_OFFSETS.items(), venues, names):
        assert venue.lower() in loc[f"sol_obs_gen.{offset + 7}.desc"].lower()
        desc = loc[f"sol_obs_gen.{offset + 11}.desc"]
        assert "[target_market.GetName]" in desc and name.lower() in desc.lower()
        demand = f"sol_obs_{good}_market_surge"
        assert loc[demand] == (f"{name}集中采购" if chinese else f"{name} Bulk Demand")
        required.add(demand)
    assert loc.keys() == required


@pytest.mark.parametrize("target", ("stable",))
def test_legacy_pulse_delegates_to_independent_human_country_rolls(target):
    source = parse(read(target, LEGACY_ON_ACTIONS))
    assert source[:1] == parse("four_yearly_country_pulse = { on_actions = { sol_obs_legacy_pulse } }")
    assert [key for key, _, _ in source] == ["four_yearly_country_pulse", "sol_obs_legacy_pulse"]
    pulse = fields(source[1][2])
    assert pulse.keys() == {"trigger", "effect"}
    assert pulse["trigger"] == parse("is_human = yes")
    assert len(pulse["effect"]) == 3

    events = fields(parse(read(target, LEGACY_EVENTS)))
    mirror = situation_mirror(target)
    country = Scope(num_locations=5, is_human=False, yes=True)
    assert not mirror.conditions(pulse["trigger"], country, None)
    country.links["is_human"] = True
    assert mirror.conditions(pulse["trigger"], country, None)

    for (good, offset), (key, op, check) in zip(EVENT_OFFSETS.items(), pulse["effect"]):
        assert (key, op) == ("if", "=")
        limit = fields(check)["limit"]
        positive, negative = f"sol_obs_legacy.{offset + 1}", f"sol_obs_legacy.{offset + 2}"
        assert check == parse(f"""
            limit = {{
                has_variable = sol_obs_outcome_{good}
                var:sol_obs_outcome_{good} = 1
                NOT = {{ sol_obs_country_visible_{good} = yes }}
                NOT = {{ has_variable = sol_obs_legacy_cd_{good} }}
            }}
            random_list = {{
                60 = {{ }}
                20 = {{ trigger_event_non_silently = {{ id = {positive} days = 1 }} }}
                20 = {{ trigger_event_non_silently = {{ id = {negative} days = 1 }} }}
            }}
        """)
        for event_id in (positive, negative):
            assert fields(events[event_id])["trigger"] == limit

        assert not mirror.conditions(limit, country, None)
        for outcome in (-1, 0):
            country.variables[f"sol_obs_outcome_{good}"] = outcome
            assert not mirror.conditions(limit, country, None)
        country.variables[f"sol_obs_outcome_{good}"] = 1
        country.variables[f"sol_obs_outcome_month_{good}"] = 100
        mirror.globals["sol_obs_month"] = 123
        assert not mirror.conditions(limit, country, None)
        mirror.globals["sol_obs_month"] = 124
        assert mirror.conditions(limit, country, None)
        country.variables[f"sol_obs_hot20_{good}"] = 1
        assert not mirror.conditions(limit, country, None)
        del country.variables[f"sol_obs_hot20_{good}"]
        country.variables[f"sol_obs_legacy_cd_{good}"] = 1
        assert not mirror.conditions(limit, country, None)
        # Keep this cooldown active while checking the other goods.


@pytest.mark.parametrize("target", ("stable",))
def test_legacy_event_types_illustrations_cooldowns_and_options(target):
    def satisfaction(estate, constant):
        return f"add_estate_satisfaction = {{ type = estate_type:{estate}_estate value = {constant} }}"

    gold_cost = "change_gold_effect = { scale = -2 }"
    prestige = "add_prestige = prestige_mild_bonus"
    burgher_bonus = satisfaction("burghers", "estate_satisfaction_mild_bonus")
    expected = {
        1: ("coffee", "positive", "happy", "burghers", prestige, burgher_bonus),
        2: ("coffee", "negative", "angry", "burghers",
            gold_cost, "add_government_power = government_power_extreme_penalty"),
        101: ("tea", "positive", "happy", "nobles", "add_stability = stability_mild_bonus", prestige),
        102: ("tea", "negative", "regular", "peasants", gold_cost,
              satisfaction("peasants", "estate_satisfaction_mild_penalty")),
        201: ("tobacco", "positive", "happy", "burghers", "change_gold_effect = { scale = 2 }", burgher_bonus),
        202: ("tobacco", "negative", "angry", "burghers", gold_cost,
              satisfaction("burghers", "estate_satisfaction_mild_penalty")),
    }
    all_ages = range(1, 7)
    changes = {
        (1, "a"): ((all_ages, "traditionalist_vs_innovative", 2),),
        (2, "a"): ((range(1, 5), "traditionalist_vs_innovative", -2),
                   (range(5, 7), "absolutism_vs_liberalism", -2)),
        (2, "b"): ((range(1, 5), "spiritualist_vs_humanist", 2),
                   (range(5, 7), "absolutism_vs_liberalism", 2)),
        (101, "a"): ((all_ages, "individualism_vs_communalism", 2),),
        (101, "b"): ((range(3, 7), "outward_vs_inward", -2),),
        (201, "b"): ((all_ages, "capital_economy_vs_traditional_economy", -2),),
        (202, "b"): ((all_ages, "traditionalist_vs_innovative", -2),),
    }
    namespace, *events = parse(read(target, LEGACY_EVENTS))
    assert namespace == ("namespace", "=", "sol_obs_legacy")
    assert [key for key, _, _ in events] == [f"sol_obs_legacy.{n}" for n in expected]
    mirror = situation_mirror(target)
    for key, op, event in events:
        number = int(key.rsplit(".", 1)[1])
        good, outcome, mood, estate, option_a, option_b = expected[number]
        assert op == "="
        original = parse(f"""
            type = country_event
            title = {key}.title
            desc = {key}.desc
            outcome = {outcome}
            illustration_tags = {{ 10 = {mood} 10 = interior }}
            immediate = {{
                event_illustration_estate_effect = {{
                    foreground = estate_type:{estate}_estate
                    background = estate_type:{estate}_estate
                }}
                set_variable = {{ name = sol_obs_legacy_cd_{good} value = yes years = 20 }}
            }}
            option = {{ name = {key}.a {option_a} }}
            option = {{ name = {key}.b {option_b} }}
        """)
        actual = tuple(node for node in event if node[0] != "trigger")
        assert actual[:-2] == original[:-2]
        for letter, option, original_option in zip("ab", actual[-2:], original[-2:]):
            assert_option_societal_shifts(mirror, option, original_option, changes.get((number, letter), ()))
    assert all("sol_obs_legacy" not in name for name in fields(parse(read(target, MODIFIERS))))


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("language", ("english", "simp_chinese"))
def test_legacy_localization_covers_every_event_and_option(target, language):
    file = "SOL_obs_legacy_events"
    path = trial.ROOT / "src" / target / f"main_menu/localization/{language}/{file}_l_{language}.yml"
    data = path.read_bytes()
    assert data.startswith(codecs.BOM_UTF8)
    header, *lines = data.decode("utf-8-sig").splitlines()
    assert header == f"l_{language}:"
    assert all(re.fullmatch(r' [\w.]+: "[^"“”\n]+"', line) for line in lines)
    loc = localized(target, language, file)
    required = set()
    for _, _, event in parse(read(target, LEGACY_EVENTS))[1:]:
        props = fields(event)
        required.update((props["title"], props["desc"]))
        required.update(fields(body)["name"] for key, _, body in event if key == "option")
    assert len(lines) == len(loc) == len(required) == 24
    assert loc.keys() == required
    assert all(bool(re.search(r"[\u4e00-\u9fff]", value)) == (language == "simp_chinese") for value in loc.values())


@pytest.mark.parametrize("target", ("stable",))
def test_situation_effects_and_localization_registrations(target):
    effects = parse(read(target, SITUATION_EFFECTS))
    registrations = parse(read(target, EFFECT_LOCALIZATION))
    expected = {}
    for good in trial.GOODS:
        stance = f"sol_obs_change_stance_{good}"
        heat = f"sol_obs_pulse_capital_{good}"
        ignore = f"sol_obs_switch_policy_ignore_{good}"
        expected.update(fields(parse(f"""
            {stance} = {{
                custom_description = {{
                    text = {stance}
                    value = $value$
                    if = {{
                        limit = {{ NOT = {{ has_variable = sol_obs_outcome_{good} }} }}
                        set_variable = {{
                            name = sol_obs_stance_{good}
                            value = {{ value = sol_obs_stance_{good} add = $value$ min = -100 max = 100 }}
                        }}
                    }}
                }}
            }}
            {heat} = {{
                custom_description = {{
                    text = {heat}
                    value = $value$
                    capital ?= {{
                        set_local_variable = {{ name = sol_obs_dose value = $value$ }}
                        sol_obs_pulse_{good} = yes
                        remove_local_variable = sol_obs_dose
                    }}
                }}
            }}
            {ignore} = {{ custom_description = {{ text = {ignore} sol_obs_clear_policy_{good} = yes }} }}
        """)))
    previews = {f"sol_obs_{good}_{state}_preview" for good in trial.GOODS for state in MEDALLION_STATES}
    assert len(previews) == len(registrations) == 9
    assert len(effects) == len(expected) + len(previews)
    assert fields(effects).keys() == expected.keys() | previews
    assert {key: body for key, _, body in effects if key not in previews} == expected
    assert fields(registrations).keys() == expected.keys()

    perspectives = {"global", "first", "third", "global_past", "first_past", "third_past"}
    keys = {}
    for effect, _, mappings in registrations:
        variants = fields(mappings)
        stance = effect.startswith("sol_obs_change_stance_")
        expected_variants = perspectives | {f"{p}_neg" for p in perspectives} if stance else perspectives
        assert len(mappings) == len(expected_variants)
        assert variants.keys() == expected_variants
        for variant, key in variants.items():
            assert key not in keys
            keys[key] = (effect, variant)

    for language in ("english", "simp_chinese"):
        filename = f"SOL_obs_effects_l_{language}.yml"
        data = (trial.ROOT / "src" / target / f"main_menu/localization/{language}" / filename).read_bytes()
        assert data.startswith(codecs.BOM_UTF8)
        header, *lines = data.decode("utf-8-sig").splitlines()
        assert header == f"l_{language}:"
        assert len(lines) == len(keys) == 72
        assert all(re.fullmatch(r' [\w]+: "[^"“”\n]+"', line) for line in lines)
        strings = localized(target, language, "SOL_obs_effects")
        assert strings.keys() == keys.keys()
        for key, (effect, variant) in keys.items():
            text = strings[key]
            if effect.startswith("sol_obs_switch_policy_ignore_"):
                assert "[sol_obs_policy|e]" in text and "$VALUE" not in text
            else:
                assert re.findall(r"\$VALUE[^$]*\$", text) == ["$VALUE|0Y$"]
                if effect.startswith("sol_obs_change_stance_"):
                    negative = variant.endswith("_neg")
                    verbs = ("decrease", "降低") if negative else ("increase", "提高")
                    assert verbs[language == "simp_chinese"] in text.lower()


@pytest.mark.parametrize("target", ("stable",))
def test_event_files_have_no_inline_stance_pulse_or_policy_clear(target):
    obsolete = r"SOL_OBS_EV_TT_(?:STANCE_UP|STANCE_DOWN|CAPITAL_HEAT|IGNORE)"
    for path in (EVENTS, GENERIC_EVENTS):
        text = read(target, path)
        assert not re.search(obsolete, text)
        assert not re.search(r"\bsol_obs_(?:stance|pulse|clear_policy)_(?:coffee|tea|tobacco)\b", text)
    for language in ("english", "simp_chinese"):
        translations = localized(target, language)
        for event_id in trial.PIVOT_EVENTS.values():
            for choice in ("a", "b"):
                assert "[sol_obs_stance|e]" not in translations[f"{event_id}.{choice}.tt"]


@pytest.mark.slow
@pytest.mark.parametrize(("args", "expected"), [
    (("--task", "Refactor Obsession event effects"), 1),
    (("--task", "Adjust post-settlement Obsession legacy events"), 1),
    (("--task", "Add an Obsession historical event"), 1),
    (("--task", "Localize a reusable scripted effect"), 1),
    (("--files", f"src/stable/{GENERIC_EVENTS}"), 1),
    (("--files", "scripts/sol_obsession_historical_events.py"), 1),
    (("--files", f"src/sol_standalone/{LEGACY_ON_ACTIONS}"), 1),
    (("--files", f"src/sol_standalone/{SITUATIONS}"), 1),
    (("--files", f"src/stable/{SITUATION_EFFECTS}"), 1),
    (("--files", f"src/sol_standalone/{EFFECT_LOCALIZATION}"), 1),
    (("--files", "src/stable/main_menu/localization/english/SOL_obs_effects_l_english.yml"), 1),
    (("--task", "Register effect_localization", "--files", f"src/stable/{EFFECT_LOCALIZATION}"), 1),
    (("--task", "Adjust market cache storage"), 0),
])
def test_custom_effect_localization_context_route(args, expected):
    result = subprocess.run(
        [sys.executable, "scripts/ai_context.py", *args, "--json"],
        cwd=trial.ROOT, capture_output=True, encoding="utf-8", check=True,
    )
    cards = json.loads(result.stdout)["cards"]
    assert sum(card["path"] == "docs/knowledge/risk_cards/sol_custom_effect_localization.md"
               for card in cards) == expected


@pytest.mark.parametrize("good", trial.GOODS)
def test_generic_event_delayed_trigger_and_shared_effects(good):
    events = fields(parse(read("stable", GENERIC_EVENTS)))
    mirror = situation_mirror()
    offset = EVENT_OFFSETS[good]
    country = Scope(num_locations=1)
    capital = Scope(owner=country)
    capital.variables[f"sol_obs_x_{good}"] = 20
    country.links["capital"] = capital

    def run_first_option_effect(number):
        event = events[f"sol_obs_gen.{offset + number}"]
        first = next(body for key, _, body in event if key == "option")
        mirror.run(first[1:2], country, None)

    court = fields(events[f"sol_obs_gen.{offset + 2}"])
    assert mirror.conditions(court["trigger"], country, None)
    capital.variables[f"sol_obs_x_{good}"] = 10
    assert not mirror.conditions(court["trigger"], country, None)
    capital.variables[f"sol_obs_x_{good}"] = 20
    country.variables[f"sol_obs_outcome_{good}"] = 0
    assert not mirror.conditions(court["trigger"], country, None)
    del country.variables[f"sol_obs_outcome_{good}"]
    country.variables[f"sol_obs_seen_{good}_2"] = 1
    assert not mirror.conditions(court["trigger"], country, None)

    run_first_option_effect(1)
    assert capital.variables[f"sol_obs_x_{good}"] == 32
    assert "sol_obs_dose" not in mirror.local
    run_first_option_effect(2)
    assert country.variables[f"sol_obs_stance_{good}"] == 15
    country.variables[f"sol_obs_policy_{good}"] = -1
    country.modifiers[f"sol_obs_{good}_restrict_mod"] = 1
    run_first_option_effect(9)
    assert f"sol_obs_policy_{good}" not in country.variables
    assert not country.modifiers

    stance = f"sol_obs_stance_{good}"
    for start, amount, end in ((93, 21, 100), (-93, -21, -100)):
        country.variables[stance] = start
        mirror.run(parse(f"sol_obs_change_stance_{good} = {{ value = {amount} }}"), country, None)
        assert country.variables[stance] == end
    country.variables[f"sol_obs_outcome_{good}"] = 0
    run_first_option_effect(2)
    assert country.variables[stance] == -100
    del country.links["capital"]
    run_first_option_effect(1)
    assert capital.variables[f"sol_obs_x_{good}"] == 32
    assert "sol_obs_dose" not in mirror.local


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("language", ("english", "simp_chinese"))
def test_policy_action_and_modifier_names(target, language):
    strings = localized(target, language)
    chinese = language == "simp_chinese"
    for good, en, zh in (("coffee", "Coffee", "咖啡"), ("tea", "Tea", "茶叶"), ("tobacco", "Tobacco", "烟草")):
        for policy, english, chinese_name in (
            ("restrict", f"Restrict {en} Consumption", f"限制{zh}消费"),
            ("ignore", f"Leave {en} Unregulated", f"放任{zh}消费"),
            ("promote", f"Promote {en} Consumption", f"推广{zh}消费"),
        ):
            action = f"sol_obs_{good}_{policy}"
            assert strings[action] == (chinese_name if chinese else english)
            assert not re.search(r"[·()]", strings[action]), action
            for suffix in ("TITLE", "MAP"):
                assert strings[f"PERFORM_{action}_ACTION_{suffix}"] == f"${action}$"
            if policy != "ignore":
                modifier = strings[f"STATIC_MODIFIER_NAME_{action}_mod"]
                assert modifier == f"${action}$"
                assert not re.search(r"[·()]", strings[modifier.strip("$")]), modifier


@pytest.mark.parametrize("target", situations.TARGETS)
def test_policy_modifier_types_and_tooltips(target):
    definition = parse("color = neutral percent = yes decimals = 0 game_data = { category = country }")
    titles = {"spread_speed": ("Spread Speed", "传播速度"), "stance_attitude": ("Stance Attitude", "立场态度")}
    assert fields(parse(read(target, POLICY_MODIFIER_TYPES))) == {
        f"sol_obs_{good}_{suffix}": definition for good in trial.GOODS for suffix in titles
    }
    for language in ("english", "simp_chinese"):
        chinese = language == "simp_chinese"
        strings = localized(target, language)
        assert strings["sol_obs_policy_duration_desc"] == (
            "直到切换政策、本国结局定型或该局势结束" if chinese else
            "until we change policy, settle our outcome, or the situation ends"
        )
        assert "+25%" in strings["game_concept_sol_obs_stance_desc"]
        for key, text in strings.items():
            if re.search(r"_(policy|stance|restrict|promote|ignore)(_|$)", key, re.I):
                assert not re.search(r"[−-]200%|\+100%", text), key
        for good in trial.GOODS:
            name = situations.GOOD_NAMES[good][chinese]
            assert strings[f"sol_obs_{good}_ignore_effect_tt"] == (
                f"移除当前{name}政策及其修正效果，传播速度与[sol_obs_stance|e]恢复为无政策修正状态。" if chinese else
                f"Removes the active {name} policy and its modifier. Spread speed and [sol_obs_stance|e] "
                "return to their unmodified policy values."
            )
            for suffix, (en, zh) in titles.items():
                key = f"sol_obs_{good}_{suffix}"
                assert strings[f"MODIFIER_TYPE_NAME_{key}"] == (f"{name}风尚{zh}" if chinese else f"{name} Fashion {en}")
                assert name.lower() in strings[f"MODIFIER_TYPE_DESC_{key}"].lower()


@pytest.mark.parametrize("target", situations.TARGETS)
def test_policy_modifiers_mirror_the_policy_variable(target):
    mirror = situation_mirror(target)
    mirror.globals["sol_obs_month"] = 50
    for good in trial.GOODS:
        owner = Scope(num_locations=1)
        site = Scope(owner=owner)
        owner.variables[f"sol_obs_hot20_{good}"] = 1
        for policy, code in (("restrict", -1), ("promote", 1)):
            modifier = f"sol_obs_{good}_{policy}_mod"
            rows = mirror.static_modifiers[modifier]
            spread = rows[f"sol_obs_{good}_spread_speed"]
            attitude = rows[f"sol_obs_{good}_stance_attitude"]
            label = f"SOL_OBS_POLICY_EFFECT_{policy.upper()}"
            percent = f"{spread:+.0%}".replace("-", "−")
            assert localized(target, "english")[label] == f"{percent} Spread"
            assert localized(target, "simp_chinese")[label] == f"传播 {percent}"
            owner.variables[f"sol_obs_policy_{good}"] = code
            for modifiers in ({}, {modifier: 1}):
                owner.modifiers = modifiers
                assert mirror.resolve(f"sol_obs_mult_{good}", site, None) == pytest.approx(1 + spread)
                assert mirror.resolve(f"sol_obs_display_stance_base_{good}", owner, None) == 0.25
                assert mirror.resolve(f"sol_obs_display_stance_policy_{good}", owner, None) == attitude


@pytest.mark.parametrize("target", situations.TARGETS)
def test_actions_have_complete_registrations_and_localization(target):
    actions = fields(parse(read(target, ACTIONS)))
    lists = fields(parse(read(target, AI_LISTS)))
    messages = fields(parse(read(target, MESSAGES)))
    modifiers = fields(parse(read(target, MODIFIERS)))
    prices = fields(parse(read(target, PRICES)))
    expected = {
        f"sol_obs_{good}_{policy}" for good in trial.GOODS for policy in POLICIES
    }
    assert len(actions) == 9 and actions.keys() == expected
    assert len(messages) == 9 and messages.keys() == {f"PERFORM_{action}_ACTION" for action in expected}
    policy_modifiers = {f"{action}_mod" for action in expected if not action.endswith("_ignore")}
    # Also catch policy applications introduced in events or scripted effects.
    for path in (trial.ROOT / "src" / target / "in_game").rglob("*SOL_obs*.txt"):
        source = path.read_text(encoding="utf-8-sig")
        if "add_country_modifier" not in source:
            continue
        for root in parse_script(source):
            for node in walk(root):
                if node.key == "add_country_modifier":
                    args = fields(shape(node)[2])
                    if args.get("modifier") in policy_modifiers:
                        assert args.get("desc") == "sol_obs_policy_duration_desc", path
    wave_and_outcomes = {}
    for good in trial.GOODS:
        demand = f"global_{good}_pop_demand"
        wave_and_outcomes[f"sol_obs_{good}_wave_demand_mod"] = {demand: "1"}
        wave_and_outcomes[f"sol_obs_{good}_rejection_mod"] = {
            demand: "-0.5", "cultural_tradition_modifier": "0.10", "global_institution_growth_modifier": "-0.05",
        }
        wave_and_outcomes[f"sol_obs_{good}_tradition_mod"] = {"stability_cost_efficiency": "0.05"}
        wave_and_outcomes[f"sol_obs_{good}_obsession_mod"] = {
            demand: "1.0", "global_institution_growth_modifier": "0.10", "cultural_tradition_modifier": "-0.05",
        }
    assert modifiers.keys() == policy_modifiers | wave_and_outcomes.keys()
    policy_drift = "societal_value_monthly_move"
    for key, definition in modifiers.items():
        props = fields(definition)
        assert fields(props.pop("game_data")) == {"category": "country"}
        if key in wave_and_outcomes:
            assert props == wave_and_outcomes[key]
        else:
            good = key.split("_")[2]
            assert props == (
                {f"sol_obs_{good}_spread_speed": "-0.35", f"sol_obs_{good}_stance_attitude": "-2.8",
                 "import_efficiency": "-0.05", "stability_cost_efficiency": "0.10",
                 "monthly_towards_traditionalist": policy_drift} if key.endswith("_restrict_mod")
                else {f"sol_obs_{good}_spread_speed": "0.35", f"sol_obs_{good}_stance_attitude": "2.6",
                      "import_efficiency": "0.05", "stability_cost_efficiency": "-0.10",
                      "monthly_towards_innovative": policy_drift}
            )
    assert {key: fields(value) for key, value in prices.items()} == {
        "sol_obs_action_policy": {"political_influence": "20"},
    }
    cost_modifier = "sol_obs_action_policy_cost_modifier"
    assert fields(parse(read(target, PRICE_MODIFIER_TYPES))) == {
        cost_modifier: (("color", "=", "bad"), ("percent", "=", "yes"),
                        ("game_data", "=", (("category", "=", "country"),))),
    }
    assert fields(map(shape, parse_script(read(target, PRICE_MODIFIER_ICONS)))) == {
        cost_modifier: (("positive", "=", "gfx/interface/icons/modifier_types/sol_obs_action_policy_cost_modifier.dds"),),
    }
    assert len(lists) == 3
    for good in trial.GOODS:
        ai = fields(lists[f"sol_obs_{good}_actions"])
        assert fields(ai["potential"])["can_see_situation"] == f"situation:sol_obs_{good}"
        assert [key for key, _, _ in ai["actions"]] == [f"sol_obs_{good}_{policy}" for policy in POLICIES]
        for (key, _, _), policy in zip(ai["actions"], POLICIES):
            action = fields(actions[key])
            assert (action["type"], action["icon"]) == ("situation", f"sol_obs_policy_{policy}")
            assert (action["ai_tick"], action["ai_tick_frequency"]) == ("monthly", "12")
            assert fields(action["ai_will_do"])["add"] == "-100"
            assert action["price"] == "price:sol_obs_action_policy"
            ((scope, op, effects),) = action["effect"]
            assert (scope, op) == ("scope:actor", "?=")
            if policy == "ignore":
                assert effects == parse(f"""
                    hidden_effect = {{ sol_obs_clear_policy_{good} = yes }}
                    custom_tooltip = {key}_effect_tt
                """)
            else:
                assert fields(effects)["add_country_modifier"] == parse(f"""
                    modifier = {key}_mod
                    years = -1
                    mode = add_and_extend
                    desc = sol_obs_policy_duration_desc
                """)
            selector = fields(action["select_trigger"])
            assert selector["target_flag"] == "recipient"
            assert selector["looking_for_a"] == "situation"
            assert fields(selector["visible"]) == {f"situation:sol_obs_{good}": "this", "situation_is_active": "yes"}

    required = expected | {f"{action}_desc" for action in expected}
    required |= {f"{key}_{suffix}" for key in messages for suffix in ("HEADER", "TITLE", "SETUP", "LOG", "MAP")}
    required |= {f"STATIC_MODIFIER_{suffix}_{key}" for key in modifiers for suffix in ("NAME", "DESC")}
    required |= prices.keys() | {f"MODIFIER_TYPE_{suffix}_{cost_modifier}" for suffix in ("NAME", "DESC")}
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
        keys = [re.fullmatch(r' ([\w.]+): "[^"]+"', line)[1] for line in lines]
        assert len(set(keys)) == len(keys)
        assert required <= set(keys)
        assert len([key for key in keys if key.startswith("PERFORM_sol_obs_")]) == 45


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("language", ("english", "simp_chinese"))
@pytest.mark.parametrize("good,english,chinese", [
    ("coffee", ("Red Sea", "coffeehouses", "magistrates"), ("红海", "咖啡馆", "聚众议政")),
    ("tea", ("pressed bricks", "porcelain", "silver flows"), ("茶砖", "瓷器", "白银流向")),
    ("tobacco", ("Atlantic", "fire hazard", "monopolies"), ("烟叶", "火灾", "专卖")),
])
def test_situation_descriptions_and_outcomes(target, language, good, english, chinese):
    strings = localized(target, language)
    description = strings[f"sol_obs_{good}_desc"]
    outcome = strings[f"sol_obs_{good}_wave_subsides_desc"]
    for text in (description, outcome):
        assert text.count("[sol_obs_wave|e]") == 1
        assert text.count("[sol_obs_outcome|e]") == 1

    if language == "english":
        assert len(description.split()) >= 50
        assert all(phrase in description for phrase in english)
        assert good in outcome
    else:
        assert len(re.findall(r"[\u4e00-\u9fff]", description)) >= 90
        assert all(phrase in description for phrase in chinese)
        assert situations.GOOD_NAMES[good][1] in outcome


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("good", trial.GOODS)
def test_panels_use_native_read_only_widgets(target, good):
    source = read(target, f"in_game/gui/panels/situation/sol_obs_{good}.gui")
    assert not re.search(r"ScriptedGui|\bExecute\b", source, re.I)
    assert not re.search(r"situation_side_cards|SOL_OBS_DRINK_COMPETITION|SOL_OBS_WAVE_PROGRESS", source)
    assert not re.search(r'\\[nt]', source)
    depth = 0
    for brace in re.findall(r"[{}]", source):
        depth += 1 if brace == "{" else -1
        assert depth >= 0
    assert depth == 0
    panel, = parse_script(source)
    assert panel.key == "situation_panel"
    assert {node.key for node in panel.value} == {
        "blockoverride:situation_header_left", "blockoverride:situation_header_right",
        "blockoverride:situation_panel_image", "blockoverride:situation_subheader_content",
        "blockoverride:situation_panel_main_content", "blockoverride:situation_panel_main_actions",
    }
    overrides = fields(map(shape, panel.value))
    assert not overrides["blockoverride:situation_panel_main_actions"]
    for side, field in (("left", "world_hot_countries"), ("right", "world_resolved_countries")):
        header = fields(overrides[f"blockoverride:situation_header_{side}"])
        readouts = [fields(value)["raw_text"] for key, _, value in header["vbox"]
                    if key == "text_single" and "raw_text" in fields(value)]
        assert readouts == [situations.display_text(field, good)]
    assert source.count("ScriptValue(") == 34  # Spread base and five attitudes live in tooltip localization.
    player_bindings = set(re.findall(r"Player\.MakeScope\.ScriptValue\('(\w+)'\)", source))
    expected = {
        f"sol_obs_display_{field}_{good}" for field in (
            "hot45", "hot20_only", "cold_locations", "hot20_share", "hot45_share",
            "market_supply", "market_demand", "market_idle", "sub_multiplier",
            "stance", "stance_drift", "policy", "active_node", "track_left", "track_right",
        )
    }
    assert player_bindings == expected

    nodes = list(walk(panel))
    for node in nodes:
        if not node.is_block():
            continue
        props = fields(map(shape, node.value))
        names = [name.value for child in node.value if child.is_block()
                 for name in child.value if name.key == "name"]
        assert len(names) == len(set(names))
        if node.key == "text_multi":
            assert props["autoresize"] == "yes" and int(props["max_width"]) > 0
        if node.key == "text_single" and "size" in props:
            assert props["autoresize"] == "no"
        if node.key in {"hbox", "vbox"}:
            for child in node.value:
                if child.is_block():
                    child_props = fields(map(shape, child.value))
                    assert "parentanchor" not in child_props
                    assert "%" not in str(child_props.get("size", ""))

    title_keys = [
        fields(fields(card)["blockoverride:common_header_text"])["text"]
        for card in country_cards(overrides["blockoverride:situation_panel_main_content"])
    ]
    for language, labels in (
        ("english", ("Hot Spread", "Established", "Supply", "Demand", "Fashion Mult.")),
        ("simp_chinese", ("热潮普及", "深入流行", "市场供应", "市场需求", "风尚倍率")),
    ):
        strings = localized(target, language)
        assert set(re.findall(r'\btext = "(SOL_OBS_\w+)"', source)) <= strings.keys()
        assert tuple(strings[f"SOL_OBS_{key}_LABEL"] for key in (
            "SPREAD_HOT", "SPREAD_DEEP", "MARKET_SUPPLY", "MARKET_DEMAND", "MARKET_MULT",
        )) == labels
        assert not any(key.startswith(("SOL_OBS_SPREAD_COUNTS_", "SOL_OBS_PIE_COUNTS_")) for key in strings)
        assert {"SOL_OBS_DRINK_COMPETITION", "SOL_OBS_WAVE_PROGRESS"}.isdisjoint(strings)
        titles = tuple(strings[key] for key in title_keys)
        assert all("与" not in title and "&" not in title for title in titles)
        assert titles == (("本国概况", "本国立场", "国家政策") if language == "simp_chinese" else (
            "Domestic Overview", "National Stance", "National Policy",
        ))
        policy_labels = ("严管", "忽视", "促进") if language == "simp_chinese" else (
            "Restrict", "Ignore", "Promote",
        )
        policy_keys = ("RESTRICT", "IGNORE", "PROMOTE")
        assert tuple(strings[f"SOL_OBS_POLICY_{key}"] for key in policy_keys) == policy_labels
        assert "SOL_OBS_TT_STANCE_DECAY" not in strings
        assert strings["SOL_OBS_TT_STANCE_MODIFIED"] == (
            "随后受到如下修正" if language == "simp_chinese" else "Modified by"
        )
        assert strings["SOL_OBS_TT_STANCE_BASE"] == (
            "自然态度基线" if language == "simp_chinese" else "Base Attitude"
        )
        assert strings["SOL_OBS_TT_STANCE_VALUES"] == (
            "社会价值观" if language == "simp_chinese" else "Societal Values"
        )
        value_bindings = set(re.findall(r"\.ScriptValue\('(sol_obs_display_\w+)'\)", "\n".join((source, *strings.values()))))
        assert value_bindings <= fields(parse(read(target, VALUES))).keys()
    icon = trial.ROOT / "src" / target / f"main_menu/gfx/interface/icons/situations/sol_obs_{good}.dds"
    assert icon.read_bytes()[:4] == b"DDS "
    assert f'texture = "gfx/interface/illustrations/situation/sol_obs_{good}.dds"' in source


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("good", trial.GOODS)
def test_observer_panel_uses_situation_scope_and_gates_country_bindings(target, good):
    source = read(target, f"in_game/gui/panels/situation/sol_obs_{good}.gui")
    panel, = parse_script(source)
    main = next(node for node in panel.value if node.key == "blockoverride:situation_panel_main_content")
    country, observer = main.value
    assert country.key == "vbox"
    assert {node.key: node.value for node in country.value if not node.is_block()} == {
        "layoutpolicy_horizontal": "expanding", "spacing": "10", "visible": "[GetPlayer.IsValid]",
    }
    cards = [node for node in country.value if node.is_block()]
    assert [card.key for card in cards] == ["situation_card_common"] * 3
    assert [fields(shape(card)[2])["name"] for card in cards] == [
        f"sol_obs_{kind}_card_{good}" for kind in ("spread_market", "stance", "policy")
    ]

    assert observer.key == "situation_card_common"
    props = fields(shape(observer)[2])
    assert props["visible"] == "[Not(GetPlayer.IsValid)]"
    assert fields(props["blockoverride:common_header_icon_texture"])["texture"] == (
        f"gfx/interface/icons/trade_goods/icon_goods_{good}.dds"
    )
    assert fields(props["blockoverride:common_header_text"])["text"] == "SOL_OBS_OBSERVER_CARD_TITLE"
    description = fields(fields(props["blockoverride:common_bottom_content"])["text_multi"])
    assert description["align"] == "center|nobaseline"
    assert description["text"] == "SOL_OBS_OBSERVER_CARD_DESC"

    guarded = {id(node) for card in cards for node in walk(card)}
    unguarded = [node for node in walk(panel) if not node.is_block() and id(node) not in guarded]
    player_scope = re.compile(r"\b(?:(?:Get)?Player\s*\.\s*MakeScope|PlayerScope\s*\.\s*Self)\b")
    assert source.count("PlayerScope.Self") == 2 * len(MEDALLION_STATES)
    assert source.count("ShowTriggerConditions(") == len(MEDALLION_STATES)
    assert source.count("ShowScriptedEffect(") == len(MEDALLION_STATES)
    assert all(not player_scope.search(node.value) for node in unguarded)
    unguarded_loc_keys = {key for node in unguarded for key in re.findall(r"\b\w+\b", node.value)}
    situation_values = re.compile(r"SituationView\.GetActiveSituation\.GetSituation\.MakeScope\.ScriptValue\('(\w+)'\)")
    assert set(situation_values.findall(source)) == {
        f"sol_obs_display_{field}_{good}" for field in ("world_hot_countries", "world_hot20", "world_resolved_countries")
    }
    for language, title, prompt in (
        ("english", "Observer Mode", "Select a country to view its domestic spread, stance, and fashion policy."),
        ("simp_chinese", "观战模式", "观战模式：选择任意国家以查看本国普及、立场走向与风尚政策。"),
    ):
        strings = localized(target, language)
        assert strings["SOL_OBS_OBSERVER_CARD_TITLE"] == title
        assert strings["SOL_OBS_OBSERVER_CARD_DESC"] == prompt
        assert all(not player_scope.search(strings[key]) for key in unguarded_loc_keys & strings.keys())
        for commodity in trial.GOODS:
            years = strings[f"SOL_OBS_TT_WORLD_YEARS_{commodity.upper()}"]
            assert not player_scope.search(years)
            assert situation_values.findall(years) == [f"sol_obs_display_sit_years_{commodity}"]


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("good", trial.GOODS)
def test_all_panel_tooltips_have_concept_subtitles_and_native_content(target, good):
    panel, = parse_script(read(target, f"in_game/gui/panels/situation/sol_obs_{good}.gui"))
    tooltips = [node for node in walk(panel) if node.key == "ContextualTooltipType"]
    assert len(tooltips) == 9
    upper = good.upper()
    subsides = f"SOL_OBS_{upper}_WAVE_SUBSIDES_TT"
    world_years = f"SOL_OBS_TT_WORLD_YEARS_{upper}"

    def display(field, fmt="0"):
        return situations.display_text(field, good, fmt)

    expected = {
        "SOL_OBS_HDR_WORLD_HOT": ("sol_obs_wave", "SOL_OBS_TT_WORLD_HEADER", (
            ("SOL_OBS_TT_WORLD_DURATION", f"[Localize('{world_years}')]"),
            ("SOL_OBS_TT_WORLD_COUNTRIES", display("world_hot_countries")),
            ("SOL_OBS_TT_WORLD_LOCATIONS", display("world_hot20")),
        ), ()),
        "SOL_OBS_HDR_RESOLVED": ("sol_obs_wave", None, (), ("SOL_OBS_RESOLVED_TT", subsides)),
    }
    medals = {f"SOL_OBS_OUTCOME_{state.upper()}": state.upper() for state in MEDALLION_STATES}
    prose_keys = {key for _, _, _, prose in expected.values() for key in prose}
    policy_prose = {f"sol_obs_{good}_{policy}_desc" for policy in POLICIES}
    for node in tooltips:
        assert all(child.key != "divider_solid_gold" for child in walk(node))
        tooltip = fields(map(shape, node.value))
        title = fields(tooltip["blockoverride:title_text"])["text"]
        content = tooltip["blockoverride:tooltip_content"]
        concept_link = fields(tooltip["blockoverride:concept_link"])["text"]
        if title in medals:
            state = medals.pop(title)
            assert concept_link == "[sol_obs_outcome|e]"
            assert "ScriptValue(" not in str(tooltip)
            blocks = ("TooltipRequirementsList", "TooltipTextBlock", "TooltipTextBlock")
            assert tuple(key for key, _, _ in content) == blocks
            medal = f"sol_obs_{good}_{state.lower()}"
            assert fields(content[0][2]) == {
                "textcontext": f"[ShowTriggerConditions('{medal}_conditions', PlayerScope.Self)]",
                "blockoverride:block_title": (("text", "=", "SOL_OBS_TT_SETTLEMENT"),),
            }
            assert fields(content[1][2]) == {
                "blockoverride:block_title": (("text", "=", "SOL_OBS_TT_LASTING_EFFECT"),),
                "blockoverride:text": (
                    ("text", "=", f"[ShowScriptedEffect('{medal}_preview', PlayerScope.Self)]"),
                    ("align", "=", "left|nobaseline"), ("max_width", "=", "400"),
                ),
            }
            assert "maximumsize" not in str(content)
            flavor = content[-1][2]
            assert prose_key(flavor) == f"SOL_OBS_TT_{state}_FLAVOR"
            assert fields(fields(flavor)["blockoverride:text"])["max_width"] == "400"
            assert "blockoverride:block_title" not in fields(flavor)
            continue
        if title == "SOL_OBS_TT_STANCE_TITLE":
            assert concept_link == "[sol_obs_stance|e]"
            assert tuple(key for key, _, _ in content) == ("TooltipStringPairList",) * 3 + ("TooltipTextBlock",)
            for (_, _, body), (context, heading) in zip(content[:3], (
                ("NET", "CHANGE"), ("SPREAD", "DOMESTIC"), ("FACTORS", "MODIFIED"),
            )):
                assert fields(body) == {
                    "textcontext": f"SOL_OBS_TT_STANCE_{context}_{upper}",
                    "blockoverride:block_title": (("text", "=", f"SOL_OBS_TT_STANCE_{heading}"),),
                }
            flavor = content[-1][2]
            assert prose_key(flavor) == "SOL_OBS_TT_STANCE_FLAVOR"
            assert fields(fields(flavor)["blockoverride:text"])["max_width"] == "400"
            assert "blockoverride:block_title" not in fields(flavor)
            assert situations.display_binding("stance", good) not in str(tooltip)
            assert " / 100" not in str(tooltip)
            continue
        if title == "[GenericAction.GetNameWithNoTooltip]":
            assert concept_link == "[sol_obs_policy|e]"
            assert tuple(key for key, _, _ in content) == (
                "TooltipTextBlock", "using", "blockoverride:description",
            )
            policy_prose.remove(prose_key(content[0][2]))
            assert "visible" not in fields(content[0][2])
            assert fields(content)["using"] == "action_tooltip_inner_content"
            assert not fields(content)["blockoverride:description"]
            assert "blockoverride:description" not in tooltip
            continue
        concept, header, rows, prose = expected.pop(title)
        assert concept_link == f"[{concept}|e]"
        assert tuple(key for key, _, _ in content) == (
            ("TooltipListBase",) * bool(rows) + ("TooltipTextBlock",) * len(prose)
        )
        text_blocks = [value for key, _, value in content if key == "TooltipTextBlock"]
        assert tuple(map(prose_key, text_blocks)) == prose
        for body, key in zip(text_blocks, prose):
            props = fields(body)
            if key == subsides:
                assert fields(props["blockoverride:block_title"]) == {"text": "SOL_OBS_TT_SUBSIDES_HEADER"}
            else:
                assert "blockoverride:block_title" not in props
        if not rows:
            continue
        table = fields(content)["TooltipListBase"]
        assert tuple(key for key, _, _ in table) == ("blockoverride:block_title",) + (
            "TooltipManualTableField",
        ) * len(rows)
        assert fields(table[0][2]) == {"text": header}
        for (_, _, row), (label, value) in zip(table[1:], rows):
            assert tuple(key for key, _, _ in row) == ("text_single", "text_single")
            left, right = (fields(cell) for _, _, cell in row)
            assert left == {"layoutpolicy_horizontal": "expanding", "autoresize": "no", "text": label}
            assert right == {"autoresize": "yes", "raw_text": value}
    assert not expected and not policy_prose and not medals

    for language, unit, period in (
        ("english", "years", "."),
        ("simp_chinese", "年", "。"),
    ):
        strings = localized(target, language)
        assert strings[world_years] == f'{display("sit_years")} {unit}'
        chinese = language == "simp_chinese"
        assert "SOL_OBS_COUNTRY_STANCE" not in strings
        assert strings["SOL_OBS_TT_STANCE_TITLE"] == ("每月立场变化明细" if chinese else "Monthly Stance Breakdown")
        assert strings["SOL_OBS_TT_STANCE_FLAVOR"].endswith("[sol_obs_outcome|e]" + period)
        assert f"SOL_OBS_TT_STANCE_HEADER_{upper}" not in strings
        for key, en, zh in (
            ("SOL_OBS_TT_STANCE_CHANGE", "Stance Change", "立场变化"),
            ("SOL_OBS_TT_STANCE_NET_LABEL", "Monthly Net Change", "每月净变化"),
            ("SOL_OBS_TT_STANCE_DOMESTIC", "Domestic Spread", "本国普及情况"),
            ("SOL_OBS_SPREAD_HOT_LABEL", "Hot Spread", "热潮普及"),
            ("SOL_OBS_SPREAD_DEEP_LABEL", "Established", "深入流行"),
            ("SOL_OBS_TT_STANCE_SPREAD_BASE", "Domestic Spread Base", "国内普及基础"),
            ("SOL_OBS_TT_STANCE_MODIFIED", "Modified by", "随后受到如下修正"),
        ):
            assert strings[key] == (zh if chinese else en)
        separator = "：" if chinese else ": "

        def pair(label, field, fmt):
            return f"${label}${separator}[Player.MakeScope.ScriptValue('sol_obs_display_{field}_{good}')|{fmt}]"

        assert strings[f"SOL_OBS_TT_STANCE_NET_{upper}"] == (
            pair("SOL_OBS_TT_STANCE_NET_LABEL", "stance_drift", "+=2")
        )
        assert strings[f"SOL_OBS_TT_STANCE_SPREAD_{upper}"].split("\\n") == [
            pair("SOL_OBS_SPREAD_HOT_LABEL", "hot20_share", "0%"),
            pair("SOL_OBS_SPREAD_DEEP_LABEL", "hot45_share", "0%"),
            pair("SOL_OBS_TT_STANCE_SPREAD_BASE", "stance_spread", "+=2"),
        ]
        culture = "INCUMBENCY" if good in trial.DRINKS else "AFFINITY"
        rows = strings[f"SOL_OBS_TT_STANCE_FACTORS_{upper}"].split("\\n")
        assert all(strings[row.split("$")[1]] for row in rows)
        assert rows == [
            pair(f"SOL_OBS_TT_STANCE_{label}", "stance_" + component, "+=0%")
            for label, component in (("BASE", "base"), ("POLICY", "policy"), ("MARKET", "market"),
                                     (culture, "culture"), ("VALUES", "values"))
        ]
        for key, value in strings.items():
            if key.startswith("SOL_OBS_TT_STANCE_"):
                assert situations.display_binding("stance", good) not in value and " / 100" not in value
        for place in ("Yemen", "也门"):
            assert (place in strings[subsides]) == (good == "coffee" and (place == "Yemen") == (language == "english"))
        for policy in POLICIES:
            action_id = f"sol_obs_{good}_{policy}"
            desc = f"{action_id}_desc"
            setup = f"PERFORM_{action_id}_ACTION_SETUP"
            modifier = f"STATIC_MODIFIER_DESC_{action_id}_mod"
            assert strings[setup] == strings[desc]
            assert policy == "ignore" or strings[modifier] == strings[desc]
            assert strings[desc].endswith(period) and "\\n" not in strings[desc]
            assert not re.search(r"[\d%]", strings[desc])
        for key in prose_keys:
            assert strings[key].endswith(period) and "\\n" not in strings[key]


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("language", ("english", "simp_chinese"))
def test_medallion_localization(target, language):
    strings = localized(target, language)
    zh = language == "simp_chinese"
    assert strings.keys() == localized(target, "english" if zh else "simp_chinese").keys()
    assert strings["SOL_OBS_TT_SETTLEMENT"] == ("定型条件" if zh else "Settlement Condition")
    assert strings["SOL_OBS_TT_LASTING_EFFECT"] == ("长期效果" if zh else "Lasting Effect")
    for state in MEDALLION_STATES:
        flavor = strings[f"SOL_OBS_TT_{state.upper()}_FLAVOR"]
        assert flavor.endswith("。" if zh else ".") and "\\n" not in flavor
        assert "[" not in flavor and "$" not in flavor
    assert not any(re.match(r"SOL_OBS_(?:NODE_TT_|TT_OUTCOME_|TT_(REJECTION|TRADITION|OBSESSION)_(CONDITION|EFFECT))",
                            key) for key in strings)
    # Bidirectional check for all situation requirements and custom effect lines.
    scripts = "\n".join(read(target, path) for path in (TRIGGERS, SITUATION_EFFECTS, ACTIONS, SITUATIONS))
    labels = set(re.findall(r"custom_tooltip\s*=\s*(?:\{\s*text\s*=\s*)?(\w+)", scripts))
    owned = {key for key in strings if key.startswith("sol_obs_") and ("_requires_" in key or key.endswith("_tt"))}
    assert labels <= strings.keys() | localized(target, language, "SOL_obs").keys()
    assert {key for key in labels if key.startswith("sol_obs_")} == owned
    for key in owned:
        assert bool(re.search(r"[\u4e00-\u9fff]", strings[key])) == zh
        assert not re.search(r"has_(?:global_)?variable|var:|country_named_script_value_equal", strings[key])
    assert strings.keys().isdisjoint({
        "sol_obs_wave_bonus_ends_tt", "sol_obs_no_permanent_modifier_tt",
        "sol_obs_policy_ends_and_locks_tt", "sol_obs_legacy_eligible_tt",
    })


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("good", trial.GOODS)
def test_medallion_previews_match_resolver(target, good):
    mirror = situation_mirror(target)
    runtime = mirror.effects[f"sol_obs_apply_outcome_demand_{good}"]
    additions = {fields(body)["limit"][0]: fields(body)["add_country_modifier"]
                 for _, _, body in runtime if "add_country_modifier" in fields(body)}
    assert set(additions) == {(f"var:sol_obs_outcome_{good}", "=", code) for code in ("-1", "0", "1")}
    for code, state in enumerate(MEDALLION_STATES, -1):
        modifier = f"sol_obs_{good}_{state}_mod"
        actual = additions[(f"var:sol_obs_outcome_{good}", "=", str(code))]
        assert fields(actual) == {"modifier": modifier, "years": "-1", "mode": "add_and_extend"}
        assert modifier in mirror.static_modifiers
        assert mirror.effects[f"sol_obs_{good}_{state}_preview"] == (
            ("show_as_tooltip", "=", (("add_country_modifier", "=", actual),)),
        )


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("good", trial.GOODS)
def test_medallion_conditions_match_settlement_snapshot(target, good):
    mirror = situation_mirror(target)
    triggers = parse(read(target, TRIGGERS))
    assert len(triggers) == len(fields(triggers)) == 12
    branches = {}
    for code, state in enumerate(MEDALLION_STATES, -1):
        trigger = mirror.triggers[f"sol_obs_{good}_{state}_conditions"]
        assert_localized_conditions(trigger, mirror.triggers, {})
        settled, pending = trigger
        assert settled[:2] == ("trigger_if", "=") and pending[:2] == ("trigger_else", "=")
        limit, status = settled[2]
        assert limit[:2] == ("limit", "=") and status[:2] == ("custom_tooltip", "=")
        assert fields(status[2])["text"] == f"sol_obs_{good}_requires_settled_{state}"
        rows = pending[2]
        if code == 0:
            assert rows[-1][:2] == ("OR", "=")
            rows = rows[:-1] + rows[-1][2]
            names = ("unsettled", "seen", "cooled", "above_rejection", "below_obsession", "elapsed", "ended")
        else:
            names = ("unsettled", state)
        assert all(row[:2] == ("custom_tooltip", "=") for row in rows)
        assert [fields(row[2])["text"] for row in rows] == [f"sol_obs_{good}_requires_{key}" for key in names]
        assert rows[0][2][1:] == parse(f"NOT = {{ has_variable = sol_obs_outcome_{good} }}")
        branches[code] = (limit[2], (status,), pending[2])

    # Run the emitted settlement gate at the same instant as the tooltip, after
    # recognition, the quarterly counter increment and any stance drift.
    resolver = f"sol_obs_resolve_outcome_{good}"
    landed = fields(mirror.effects[f"sol_obs_update_country_{good}"])["else"]
    gate, = (body for key, _, body in landed if key == "if" and
             any(k == "if" and resolver in fields(branch) for k, _, branch in body))
    decisions = tuple(node for node in gate if node[0] == "limit" or resolver in fields(node[2]))
    assert [key for key, _, _ in decisions] == ["limit", "if", "else_if"]
    outcome = f"sol_obs_outcome_{good}"
    ended_key = f"sol_obs_sit_ended_{good}"
    for stored, stance, seen, hot, months, ended in product(
            (None, -1, 0, 1), (-101, -100, -99.99, 0, 99.99, 100, 101),
            (False, True), (0, 1), (23, 24, 25), (False, True)):
        country, _ = mirror_country([0], [0])
        country.variables.update({f"sol_obs_stance_{good}": stance, f"sol_obs_hot20_{good}": hot,
                                  f"sol_obs_wave_months_{good}": months})
        if stored is not None:
            country.variables[outcome] = stored
        if seen:
            country.variables[f"sol_obs_wave_seen_{good}"] = 1
        if ended:
            mirror.globals[ended_key] = 1
        else:
            mirror.globals.pop(ended_key, None)
        passed = []
        for code, (limit, settled, pending) in branches.items():
            is_settled = mirror.conditions(limit, country, None)
            assert is_settled == (stored is not None)
            if mirror.conditions(settled if is_settled else pending, country, None):
                passed.append(code)
        mirror.run((("if", "=", decisions),), country, None)
        expected = stored
        if expected is None:
            if stance <= -100:
                expected = -1
            elif stance >= 100:
                expected = 1
            elif seen and hot <= 0 and (months >= 24 or ended):
                expected = 0
        assert country.variables.get(outcome) == expected
        assert passed == ([] if expected is None else [expected]), (stored, stance, seen, hot, months, ended)


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good", trial.GOODS)
def test_situation_cards_center_the_same_content_width(target, good):
    panel, = parse_script(read(target, f"in_game/gui/panels/situation/sol_obs_{good}.gui"))
    main_content = fields(map(shape, panel.value))["blockoverride:situation_panel_main_content"]
    for card in country_cards(main_content):
        props = fields(card)
        margin = vector(fields(props["blockoverride:card_common_bottom_margin"]), "margin")
        assert margin[0] == 8
        left, content, right = props["blockoverride:common_bottom_content"]
        assert left == right == ("expand", "=", ())
        assert content[0] == "widget"
        content_props = fields(content[2])
        assert vector(content_props, "size")[0] == 468
        if props["name"] == f"sol_obs_stance_card_{good}":
            assert margin == (8, 12)
            assert content_props["name"] == f"sol_obs_outcome_track_{good}"


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good", trial.GOODS)
def test_horizontal_policy_card_uses_native_action_buttons(target, good):
    panel, = parse_script(read(target, f"in_game/gui/panels/situation/sol_obs_{good}.gui"))
    main_content = fields(map(shape, panel.value))["blockoverride:situation_panel_main_content"]
    card = fields(country_cards(main_content)[2])
    assert card["name"] == f"sol_obs_policy_card_{good}"
    assert fields(card["blockoverride:common_header_text"])["text"] == "SOL_OBS_POLICY_CARD_TITLE"
    goods_icon = f"gfx/interface/icons/trade_goods/icon_goods_{good}.dds"
    assert fields(card["blockoverride:common_header_icon_texture"])["texture"] == goods_icon
    contents = fields(card["blockoverride:common_bottom_content"])["widget"]
    row = fields(contents)
    assert vector(row, "size") == (468, 60)
    slots = [fields(body) for kind, _, body in contents if kind == "widget"]
    assert len(slots) == 3
    for code, policy, x, slot in zip((-1, 0, 1), POLICIES, (0, 160, 320), slots):
        assert vector(slot, "size") == (148, 60)
        assert vector(slot, "position") == (x, 0)
        assert "parentanchor" not in slot
        assert slot["datacontext"] == f"[GetGenericAction('sol_obs_{good}_{policy}')]"
        body = slot["targetted_button_regular"]
        button = fields(body)
        assert vector(button, "size") == (148, 60)
        assert button["enabled"] == "[PdxGuiWidget.IsUberButtonEnabled]"
        assert [fields(value) for key, _, value in body if key == "scripted_action_tooltip"] == [{
            "click_type": "left", "click_mode": mode,
            "action_name": f"[GenericAction.{action_key}]", "actor": "[SituationView.GetPlayer]",
            "parameter": (("parameter_name", "=", "recipient"), (
                "parameter_value", "=", "[SituationView.GetActiveSituation.GetSituation]",
            )),
        } for mode, action_key in (("single", "GetLeftClickKey"), ("confirm", "GetLeftClickAndHoldKey"))]
        tooltip_widget = fields(fields(button["blockoverride:tooltip"])["tooltipwidget"])
        tooltip = fields(tooltip_widget["ContextualTooltipType"])
        assert fields(tooltip["blockoverride:tooltip_content"])["using"] == "action_tooltip_inner_content"
        title_icon = fields(fields(tooltip["blockoverride:title_icon"])["icon"])
        assert title_icon["texture"] == POLICY_TEXTURES[policy]
        layers = [(key, fields(value)) for key, _, value in body if key in {"icon", "widget", "text_single"}]
        assert [kind for kind, _ in layers] == ["icon", "icon", "widget", "icon", "text_single", "text_single"]
        plaque, veil, highlight, emblem, *labels = [props for _, props in layers]
        assert len({layer["name"] for _, layer in layers}) == len(layers)
        assert all(layer["alwaystransparent"] == "yes" for _, layer in layers)
        assert all(vector(layer, "size") == (148, 60) for layer in (plaque, veil, highlight))
        assert plaque["texture"] == PLAQUE_TEXTURES[policy] and plaque["texture_density"] == "2"
        assert "visible" not in plaque
        active = situations.matches("policy", code, good)
        assert veil["using"] == "color_black_texture" and veil["alpha"] == "0.34"
        assert veil["visible"] == f"[Not({active})]"
        assert highlight["visible"] == f"[{active}]"
        highlight_node, = (value for key, _, value in body if key == "widget")
        edges = [fields(value) for key, _, value in highlight_node if key == "icon"]
        assert [(edge["name"], vector(edge, "position"), vector(edge, "size")) for edge in edges] == [
            ("border_top", (0, 0), (148, 2)),
            ("border_bottom", (0, 58), (148, 2)),
            ("border_left", (0, 2), (2, 56)),
            ("border_right", (146, 2), (2, 56)),
        ]
        assert all(
            edge["alwaystransparent"] == "yes" and edge["using"] == "color_white_texture" for edge in edges
        )
        assert all(edge["alpha"] == "0.85" and fields(edge["modify_texture"])["blend_mode"] == "multiply"
                   for edge in edges)
        assert vector(emblem, "size") == (34, 34) and emblem["texture"] == POLICY_TEXTURES[policy]
        icon_x, icon_y = vector(emblem, "position")
        assert icon_x >= 12 and icon_y * 2 + 34 == 60
        assert all(label["autoresize"] == "no" for label in labels)
        assert all(icon_x + 34 <= vector(label, "position")[0] for label in labels)
        assert [label["text"] for label in labels] == [
            f"SOL_OBS_POLICY_{policy.upper()}", f"SOL_OBS_POLICY_EFFECT_{policy.upper()}",
        ]
        assert labels[0]["default_format"] == "#tooltip_label"


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("good", trial.GOODS)
def test_spread_market_card_twin_rings_and_legends(target, good):
    panel, = parse_script(read(target, f"in_game/gui/panels/situation/sol_obs_{good}.gui"))
    named = {name.value: node for node in walk(panel) if node.is_block()
             for name in node.value if name.key == "name"}

    def props(node):
        return fields(map(shape, node.value))

    def children(node, key):
        return [child for child in node.value if child.key == key]

    card = named[f"sol_obs_spread_market_card_{good}"]
    assert card.key == "situation_card_common"
    assert not any(node.key == "tooltipwidget" for node in walk(card))
    assert fields(props(card)["blockoverride:common_header_text"])["text"] == "SOL_OBS_CARD_SPREAD_MARKET"
    content = children(card, "blockoverride:common_bottom_content")[0]
    interior, = children(content, "widget")
    assert vector(props(interior), "size") == (468, 70)
    spread, divider, market = children(interior, "widget")
    assert spread is named[f"sol_obs_spread_wrap_{good}"]
    assert market is named[f"sol_obs_market_wrap_{good}"]
    assert vector(props(divider), "size") == (1, 62)
    assert vector(props(divider), "position") == (233, 4)
    assert vector(props(market), "position") == (242, 0)
    assert vector(props(spread), "position") == (0, 0)
    assert not any(node.key == "progressbar" for node in walk(card))

    gold = ("0.85", "0.76", "0.30", "1")
    amber = ("0.90", "0.54", "0.16", "1")
    green = ("0.34", "0.74", "0.42", "1")
    coral = ("0.84", "0.34", "0.30", "1")
    slate = ("0.22", "0.24", "0.29", "1")
    specifications = (
        (spread, "spread", f"gfx/interface/icons/trade_goods/icon_goods_{good}.dds",
         (("hot45", amber), ("hot20_only", gold), ("cold_locations", slate)),
         ((11, "SPREAD_HOT", "hot20_share", "0%", "", "hot20_only"),
          (37, "SPREAD_DEEP", "hot45_share", "0%", "", "hot45"))),
        (market, "market", "gfx/interface/icons/flat_icons/trade_market/demand.dds",
         (("market_supply", green), ("market_demand", coral), ("market_idle", slate)),
         ((2, "MARKET_SUPPLY", "market_supply", "1", "", "market_supply"),
          (24, "MARKET_DEMAND", "market_demand", "1", "", "market_demand"),
          (46, "MARKET_MULT", "sub_multiplier", "2", "x", None))),
    )
    for column, kind, icon, slices, readouts in specifications:
        assert vector(props(column), "size") == (226, 70)
        wrap, = children(column, "widget")
        assert wrap is named[f"sol_obs_{kind}_pie_wrap_{good}"]
        assert vector(props(wrap), "size") == (70, 70)
        assert vector(props(wrap), "position") == (0, 0)
        backdrop, center = map(props, children(wrap, "icon"))
        assert vector(backdrop, "size") == (70, 70)
        assert backdrop["texture"] == "gfx/interface/component_tiles/hud_corners/circle_background.dds"
        assert vector(center, "size") == (28, 28)
        assert vector(center, "position") == (21, 21)
        assert center["texture"] == icon
        chart, = children(wrap, "piechart")
        assert chart is named[f"sol_obs_{kind}_pie_{good}"]
        assert vector(props(chart), "size") == (66, 66)
        assert vector(props(chart), "position") == (2, 2)
        assert props(chart)["using"] == "piechart_angles"
        pie_slices = children(chart, "pieslice_no_highlight")
        assert len(pie_slices) == len(slices)
        colors = {}
        for node, (field, color) in zip(pie_slices, slices):
            spec = props(node)
            colors[field] = tuple(part[0] for part in spec["color"])
            assert colors[field] == color
            assert spec["texture"] == "gfx/interface/pie_charts/pie_chart_alpha_80.dds"
            assert spec["value"] == f"[FixedPointToFloat({situations.display_binding(field, good)})]"

        assert not children(column, "vbox") and not children(column, "hbox")
        swatches = {vector(props(node), "position"): props(node) for node in children(column, "icon")}
        cells = children(column, "text_single")
        assert len(cells) == 2 * len(readouts)
        for index, (y, key, field, fmt, suffix, slice_field) in enumerate(readouts):
            label, value = map(props, cells[2 * index:2 * index + 2])
            if slice_field:
                swatch = swatches.pop((78, y + 7))
                assert vector(swatch, "size") == (8, 8)
                assert swatch["using"] == "color_white_texture" and swatch["alwaystransparent"] == "yes"
                tint = fields(swatch["modify_texture"])
                assert tuple(part[0] for part in tint["color"]) == colors[slice_field]
                assert tint["blend_mode"] == "multiply"
            else:
                assert label["default_format"] == "#subtle_name"
            assert vector(label, "position") == (91, y)
            assert vector(label, "size") == vector(label, "maximumsize") == (82, 22)
            assert label["text"] == f"SOL_OBS_{key}_LABEL"
            assert label["align"] == "left|nobaseline"
            assert vector(value, "position") == (174, y)
            assert vector(value, "size") == vector(value, "maximumsize") == (50, 22)
            assert value["align"] == "right|nobaseline"
            assert label["autoresize"] == value["autoresize"] == "no"
            assert label["fontsize"] == value["fontsize"] == "13"
            assert label["alwaystransparent"] == value["alwaystransparent"] == "yes"
            assert value["raw_text"] == situations.display_text(field, good, fmt) + suffix
        assert not swatches
        assert props(column)["alwaystransparent"] == "no"
        assert props(wrap)["alwaystransparent"] == "yes"


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("good", trial.GOODS)
def test_stance_track_layers_bipolar_bars_behind_medallions(target, good):
    source = read(target, f"in_game/gui/panels/situation/sol_obs_{good}.gui")
    assert source.count(f"ScriptValue('sol_obs_display_active_node_{good}')") == 6
    drift = f"Player.MakeScope.ScriptValue('sol_obs_display_stance_drift_{good}')"
    assert source.count(drift) == 4  # One predicate and one signed readout per side.
    panel, = parse_script(source)
    main = fields(map(shape, panel.value))["blockoverride:situation_panel_main_content"]
    card = fields(country_cards(main)[1])
    assert card["name"] == f"sol_obs_stance_card_{good}"
    assert fields(card["blockoverride:common_header_text"])["text"] == "SOL_OBS_STANCE_CARD_TITLE"
    readout = fields(fields(card["blockoverride:common_header_extra_right"])["text_single"])
    assert readout["alwaystransparent"] == "yes"
    assert readout["raw_text"] == f"[Player.MakeScope.ScriptValue('sol_obs_display_stance_{good}')|+=0] / 100"
    assert source.count(situations.display_binding("stance", good)) == 1
    track_node = next(node for node in walk(panel) if node.is_block()
                      and any(prop.key == "name" and prop.value == f"sol_obs_outcome_track_{good}"
                              for prop in node.value))
    track = tuple(map(shape, track_node.value))
    track_props = fields(track)
    assert "position" not in track_props
    assert vector(track_props, "size") == (468, 100)
    assert track_props["alwaystransparent"] == "no"
    stance_tooltip = fields(fields(track_props["tooltipwidget"])["ContextualTooltipType"])
    assert fields(stance_tooltip["blockoverride:title_text"])["text"] == "SOL_OBS_TT_STANCE_TITLE"
    stance_icon = fields(fields(stance_tooltip["blockoverride:title_icon"])["icon"])
    assert stance_icon["texture"] == f"gfx/interface/icons/trade_goods/icon_goods_{good}.dds"
    assert not re.search(r"sol_obs_(coverage|spread)_|SOL_OBS_SPREAD_COVERAGE|bar_gold\.dds", str(track))
    visual_layers = [(key, body) for key, _, body in track
                     if key not in {"name", "size", "alwaystransparent", "tooltipwidget"}]
    layers = [(key, fields(body)) for key, body in visual_layers]
    assert [key for key, _ in layers] == ["widget", "progressbar", "progressbar"] + ["widget"] * 11
    sibling_names = [props["name"] for _, props in layers]
    assert len(set(sibling_names)) == len(sibling_names)
    rail = layers[0][1]
    assert vector(rail, "position") == (74, 29)
    assert vector(rail, "size") == (320, 18)
    assert rail["alwaystransparent"] == "yes"
    for (_, bar), (name, field, color, x, invert) in zip(layers[1:3], (
        ("stance_neg", "track_left", "red", 74, "yes"),
        ("stance_pos", "track_right", "green", 234, None),
    )):
        assert bar["name"] == f"sol_obs_{name}_{good}"
        assert vector(bar, "position") == (x, 31)
        assert vector(bar, "size") == (160, 14)
        assert bar["alwaystransparent"] == "yes"
        assert bar.get("invertprogress") == invert
        assert bar["value"] == f"[FixedPointToFloat(Player.MakeScope.ScriptValue('sol_obs_display_{field}_{good}'))]"
        assert (bar["min"], bar["max"]) == ("0", "1")
        assert bar["progresstexture"] == f"gfx/interface/sol_proto/bar_{color}.dds"
        assert bar["noprogresstexture"] == "gfx/interface/sol_proto/bar_track.dds"
        assert (bar["texture_density"], bar["spriteType"]) == ("2", "Corneredstretched")
        assert vector(bar, "spriteborder") == (12, 0)
    for index, (state, center, width, color, texture, tint) in enumerate((
        ("rejection", 74, 84, "#R", POLICY_TEXTURES["restrict"], ("0.98", "0.44", "0.34")),
        ("tradition", 234, 100, "#Y", POLICY_TEXTURES["ignore"], ("1.00", "0.82", "0.42")),
        ("obsession", 394, 84, "#G", f"gfx/interface/icons/trade_goods/icon_goods_{good}.dds", ("0.48", "0.94", "0.56")),
    )):
        active = situations.matches("active_node", index - 1, good)
        name = f"sol_obs_node_{state}_{good}"
        start = 3 + 3 * index
        node = layers[start + 2][1]
        assert node["name"] == name
        assert node["alwaystransparent"] == "no"
        assert "visible" not in node
        assert vector(node, "position") == (center - 32, 6)
        assert vector(node, "size") == (64, 64)
        tooltip = fields(fields(node["tooltipwidget"])["ContextualTooltipType"])
        title_icon = fields(fields(tooltip["blockoverride:title_icon"])["icon"])
        assert title_icon["texture"] == texture
        assert fields(tooltip["blockoverride:title_text"])["text"] == f"SOL_OBS_OUTCOME_{state.upper()}"
        assert prose_key(fields(tooltip["blockoverride:tooltip_content"])["TooltipTextBlock"]) == (
            f"SOL_OBS_TT_{state.upper()}_FLAVOR"
        )
        for offset, (state_suffix, style, condition, icons) in enumerate((
            ("active", color, active, ["icon"] * 3),
            ("inactive", "#subtle_name", f"Not({active})", ["icon"] * 2),
        )):
            group = layers[start + offset][1]
            assert group["name"] == f"{name}_{state_suffix}"
            assert group["visible"] == f"[{condition}]"
            assert group["alwaystransparent"] == "yes"
            assert vector(group, "size") == (width, 100)
            origin = vector(group, "position")
            assert origin == (center - width // 2, -4)
            visuals = [(key, fields(body)) for key, _, body in visual_layers[start + offset][1]
                       if key in {"icon", "text_single"}]
            assert [key for key, _ in visuals] == [*icons, "text_single"]
            for _, visual in visuals:
                assert "visible" not in visual
                assert visual["alwaystransparent"] == "yes"

            def position(visual):
                x, y = vector(visual, "position")
                return origin[0] + x, origin[1] + y

            if state_suffix == "active":
                _, glow = visuals[0]
                assert glow["name"] == f"sol_obs_medal_glow_{state}_{good}"
                assert (glow["texture"], glow["texture_density"], glow["alpha"]) == (GLOW_TEXTURE, "2", "0.80")
                assert position(glow) == (center - 42, -4)
                assert vector(glow, "size") == (84, 84)
                glow_tint = fields(glow["modify_texture"])
                assert glow_tint["blend_mode"] == "multiply"
                assert tuple(item for item, _, _ in glow_tint["color"]) == (*tint, "1")

            (_, disc), (_, emblem), (_, label) = visuals[-3:]
            assert disc["texture"] == f"gfx/interface/sol_obs/sol_obs_medal_{state}.dds"
            assert vector(disc, "size") == (64, 64)
            assert position(disc) == (center - 32, 6)
            assert disc["texture_density"] == "2"
            assert "alpha" not in disc
            if state_suffix == "inactive":
                dim_tint = fields(disc["modify_texture"])
                assert dim_tint["blend_mode"] == "multiply"
                assert tuple(item for item, _, _ in dim_tint["color"]) == ("0.54", "0.52", "0.52", "1")
                assert emblem["alpha"] == "0.50"
            else:
                assert "modify_texture" not in disc
                assert "alpha" not in emblem
            assert emblem["texture"] == texture and vector(emblem, "size") == (32, 32)
            assert position(emblem) == (center - 16, 22)
            assert position(label) == (center - width // 2, 74)
            assert vector(label, "size") == (width, 22)
            assert label["text"] == f"SOL_OBS_NODE_{state.upper()}"
            assert label["default_format"] == style

    for (_, arrow), (side, op, center, inset) in zip(layers[-2:], (
        ("left", "LessThan", 154, 16), ("right", "GreaterThan", 314, 6),
    )):
        assert arrow["name"] == f"sol_obs_drift_{side}_{good}"
        assert arrow["visible"] == f"[{op}_CFixedPoint({drift}, '(CFixedPoint)0')]"
        x, y = vector(arrow, "position")
        w, h = vector(arrow, "size")
        assert (w, h) == (84, 26) and x + w // 2 == center
        assert 0 <= y and y + h < vector(rail, "position")[1] < 74  # above rail and labels
        for node in (layers[i][1] for i in (5, 8, 11)):
            disc_x, _ = vector(node, "position")
            assert x + w < disc_x or x > disc_x + 64
        icon, number = fields(arrow["icon"]), fields(arrow["text_single"])
        for item in (arrow, icon, number):
            assert item["alwaystransparent"] == "yes" and "tooltipwidget" not in item
        assert icon["texture"] == f"gfx/interface/sol_obs/sol_obs_drift_{side}.dds"
        assert icon["texture_density"] == "2" and vector(icon, "size") == (w, h)
        assert number["raw_text"] == f"[{drift}|=2]"
        assert number["align"] == "center|nobaseline" and number["autoresize"] == "no"
        assert vector(number, "position") == (inset, 0) and vector(number, "size") == (62, h)


@pytest.mark.parametrize("target", situations.TARGETS)
@pytest.mark.parametrize("good", trial.GOODS)
def test_stance_arrow_direction_requires_movable_unsettled_country(target, good):
    mirror = situation_mirror(target, fixed_point=True)
    drift = f"sol_obs_display_stance_drift_{good}"
    for policy, stance, hot, outcome in product((-1, 1), (-100, -40, 0, 40, 100), (0, 1), (None, -1, 0, 1)):
        country = Scope(num_locations=1)
        country.variables.update({f"sol_obs_policy_{good}": policy, f"sol_obs_stance_{good}": stance,
                                  f"sol_obs_hot20_{good}": hot})
        if outcome is not None:
            country.variables[f"sol_obs_outcome_{good}"] = outcome
        delta = mirror.resolve(drift, country, None)
        movable = outcome is None and hot > 0 and -100 < stance < 100
        assert (delta < 0, delta > 0) == (movable and policy == -1, movable and policy == 1)

    # An active country can also have exactly balanced attitudes.
    country = Scope(num_locations=1)
    country.variables[f"sol_obs_hot20_{good}"] = 1
    country.links["societal_value:traditionalist_vs_innovative"] = -62.5
    assert mirror.resolve(drift, country, None) == 0


@pytest.mark.parametrize("target", ("stable", "sol_obsession_trial"))
@pytest.mark.parametrize("good", trial.GOODS)
def test_policy_cleanup_is_self_contained(target, good):
    mirror = Mirror()
    mirror.effects = fields(parse(read(target, EFFECTS)))
    clear = mirror.effects[f"sol_obs_clear_policy_{good}"]
    assert f"sol_obs_resolve_outcome_{good}" in mirror.effects
    registered = set(fields(parse(read(target, MODIFIERS)))) if target in situations.TARGETS else set()
    referenced = set(re.findall(r"sol_obs_\w+_mod", repr(clear)))
    assert referenced == registered & {f"sol_obs_{good}_{policy}_mod" for policy in POLICIES}
    country = Scope(num_locations=0)
    country.variables.update({
        f"sol_obs_{field}_{good}": 1 for field in ("wave_seen", "wave_months", "stance", "policy", "outcome")
    })
    country.modifiers.update(dict.fromkeys(referenced, 1))
    mirror.effect("sol_obs_update_country", country)
    assert not country.modifiers
    assert all(f"sol_obs_{field}_{good}" not in country.variables for field in ("wave_seen", "wave_months", "stance", "policy"))
    assert country.variables[f"sol_obs_outcome_{good}"] == 1


@pytest.mark.parametrize("good", trial.GOODS)
def test_global_wave_ends_after_consecutive_quiet_months_and_resolves_stragglers(good):
    situation = fields(fields(parse(situations.situation(good)))[f"sol_obs_{good}"])
    mirror = situation_mirror()
    country = Scope(is_human=False, yes=True)
    policy = f"sol_obs_policy_{good}"
    temporary_modifiers = {f"sol_obs_{good}_{suffix}_mod": 1 for suffix in ("restrict", "promote", "wave_demand")}
    country.variables.update({f"sol_obs_wave_seen_{good}": 1, f"sol_obs_stance_{good}": 25, policy: -1})
    never_latched = Scope(is_human=False, yes=True)
    never_latched.variables[policy] = -1
    warm = Scope(is_human=False, yes=True, num_locations=100)
    warm.variables.update({f"sol_obs_wave_seen_{good}": 1, f"sol_obs_hot20_{good}": 1})
    settled = Scope(is_human=False, yes=True)
    settled.variables[f"sol_obs_outcome_{good}"] = 1
    permanent = {f"sol_obs_{good}_obsession_mod": 1}
    settled.modifiers.update(permanent)
    for participant in (country, never_latched, settled):
        participant.modifiers.update(temporary_modifiers)
    world = Scope(every_country=[country, never_latched, warm, settled])
    hot = f"sol_obs_world_hot_countries_{good}"
    assert not mirror.conditions(situation["can_start"], world, None)
    mirror.globals[hot] = 1
    assert mirror.conditions(situation["can_start"], world, None)
    mirror.run(situation["on_start"], world, None)
    assert f"sol_obs_sit_started_{good}" not in mirror.globals
    outcome_trigger = fields(situation["outcome"])["trigger"]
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
    elif good == "tobacco":
        assert not mirror.conditions(outcome_trigger, world, None)
        mirror.globals["sol_obs_tobacco_old_world_reached"] = 1
    assert mirror.conditions(outcome_trigger, world, None)
    mirror.run(situation["on_ended"], world, None)
    assert country.variables[f"sol_obs_outcome_{good}"] == 0
    assert policy not in country.variables and country.modifiers == {f"sol_obs_{good}_tradition_mod": 1}
    assert f"sol_obs_outcome_{good}" not in never_latched.variables
    assert policy not in never_latched.variables and not never_latched.modifiers
    assert f"sol_obs_outcome_{good}" not in warm.variables
    warm.variables[f"sol_obs_hot20_{good}"] = 0
    mirror.effect(f"sol_obs_update_country_{good}", warm)
    assert warm.variables[f"sol_obs_outcome_{good}"] == 0
    assert warm.modifiers == country.modifiers
    assert settled.variables[f"sol_obs_outcome_{good}"] == 1
    assert settled.modifiers == permanent
    mirror.globals[hot] = 1
    assert not mirror.conditions(situation["can_start"], world, None)


@pytest.mark.parametrize("target", ("stable",))
def test_tobacco_old_world_arrival_restarts_the_situation_clocks(target):
    mirror = situation_mirror(target)
    situation = fields(fields(parse(read(target, SITUATIONS)))["sol_obs_tobacco"])
    outcome_trigger = fields(situation["outcome"])["trigger"]
    age = "sol_obs_sit_age_tobacco"
    quiet = "sol_obs_sit_quiet_months_tobacco"
    reached = "sol_obs_tobacco_old_world_reached"
    mirror.globals.update({age: 2088, quiet: 2088, "sol_obs_world_hot_countries_tobacco": 0})
    country = Scope(is_human=False)
    world = Scope(every_country=[country])
    node = Scope(owner=country, continent="continent:europe")
    node.variables["sol_obs_x_tobacco"] = 19

    assert not mirror.conditions(outcome_trigger, world, None)
    mirror.effect("sol_obs_service_node_tobacco", node)
    assert node.variables["sol_obs_x_tobacco"] >= 20
    assert mirror.globals[reached] == 1
    assert mirror.globals[age] == mirror.globals[quiet] == 0
    assert not mirror.conditions(outcome_trigger, world, None)

    for _ in range(239):
        mirror.run(situation["on_monthly"], world, None)
    assert mirror.globals[age] == mirror.globals[quiet] == 239
    assert not mirror.conditions(outcome_trigger, world, None)
    mirror.run(situation["on_monthly"], world, None)
    assert mirror.conditions(outcome_trigger, world, None)


@pytest.mark.parametrize("target", ("stable",))
def test_tobacco_wave_subsides_tooltip_describes_the_old_world_gate(target):
    key = "SOL_OBS_TOBACCO_WAVE_SUBSIDES_TT"
    assert localized(target, "english")[key] == (
        "The [sol_obs_wave|e] has reached the Old World, lasted at least 20 years, "
        "and no location worldwide has had active heat for 24 consecutive months."
    )
    assert localized(target, "simp_chinese")[key] == (
        "烟草[sol_obs_wave|e]已传入旧世界，且已持续至少20年，连续24个月全球没有热潮活跃地点。"
    )


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good", trial.GOODS)
def test_policy_switches_apply_only_state_and_modifiers(target, good):
    mirror = situation_mirror(target)
    actions = fields(parse(read(target, ACTIONS)))
    actor, _ = mirror_country([0], [0])
    mirror.scopes["actor"] = actor
    stance, policy, hot, result, wave = [
        f"sol_obs_{field}_{good}" for field in ("stance", "policy", "hot20", "outcome", "wave_seen")
    ]
    actions = {key: fields(actions[f"sol_obs_{good}_{key}"]) for key in POLICIES}
    recipient = Scope()

    def available():
        return {key for key, action in actions.items()
                if all(mirror.conditions(action[gate], recipient, None) for gate in ("potential", "allow"))}

    def perform(key):
        assert key in available()
        mirror.run(actions[key]["effect"], recipient, None)

    def societal_drift():
        return tuple(mirror.resolve(f"modifier:monthly_towards_{direction}", actor, None)
                     for direction in ("traditionalist", "innovative"))

    assert not available()
    actor.variables[wave] = 1
    assert available() == {"restrict", "promote"}
    del actor.variables[wave]
    capital = actor.links["capital"]
    for spark in (0.65, 1.07, 19.99999):
        capital.variables[f"sol_obs_x_{good}"] = spark
        assert not available()
    capital.variables[f"sol_obs_x_{good}"] = 20
    assert available() == {"restrict", "promote"}
    actor.links["num_locations"] = 0
    assert not available()
    actor.links["num_locations"] = 1

    actor.variables[stance] = 10
    perform("promote")
    assert (actor.variables[stance], actor.variables[policy]) == (10, 1)
    assert actor.modifiers == {f"sol_obs_{good}_promote_mod": 1}
    assert societal_drift() == (0, 0.10)
    assert available() == {"restrict", "ignore"}
    actor.variables[hot] = 1
    mirror.values[f"sol_obs_affinity_{good}"] = "1"
    promoted_stance = 10 + 3 * (0.12 * (0.25 + 2.6))
    mirror.effect("sol_obs_update_country", actor)
    assert actor.variables[stance] == pytest.approx(promoted_stance)
    demand = f"sol_obs_{good}_wave_demand_mod"
    perform("restrict")
    assert actor.variables[stance] == pytest.approx(promoted_stance)
    assert actor.variables[policy] == -1
    assert actor.modifiers == {f"sol_obs_{good}_restrict_mod": 1, demand: 1}
    assert societal_drift() == (0.10, 0)
    assert available() == {"ignore", "promote"}
    perform("ignore")
    assert policy not in actor.variables and actor.modifiers == {demand: 1}
    assert societal_drift() == (0, 0)
    assert available() == {"restrict", "promote"}
    assert actor.variables[stance] == pytest.approx(promoted_stance)

    for outcome in (-1, 0, 1):
        actor.variables[result] = outcome
        assert all(mirror.conditions(action["potential"], recipient, None) for action in actions.values())
        assert not any(mirror.conditions(action["allow"], recipient, None) for action in actions.values())


@pytest.mark.parametrize("good", trial.GOODS)
def test_unlatched_policy_retires_when_capital_heat_falls_below_visibility(good):
    mirror = situation_mirror()
    country, _ = mirror_country([0], [0])
    country.links["capital"].variables[f"sol_obs_x_{good}"] = 1.07
    country.variables[f"sol_obs_policy_{good}"] = -1
    country.modifiers[f"sol_obs_{good}_restrict_mod"] = 1
    visibility = mirror.triggers[f"sol_obs_country_visible_{good}"]
    assert not mirror.conditions(visibility, country, None)
    mirror.effect("sol_obs_update_country", country)
    assert f"sol_obs_policy_{good}" not in country.variables and not country.modifiers
    assert f"sol_obs_stance_{good}" not in country.variables
    assert f"sol_obs_outcome_{good}" not in country.variables


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("policy,monthly", [(None, 0.00004), (0, 0.00004), (-1, -0.00045), (1, 0.00051)])
def test_tiny_border_spark_moves_stance_without_latching_or_settling(target, good, policy, monthly):
    mirror = situation_mirror(target, fixed_point=True)
    country = Scope(num_locations=1000)
    wave, months, stance, hot20, hot45, policy_key, outcome = (
        f"sol_obs_{field}_{good}"
        for field in ("wave_seen", "wave_months", "stance", "hot20", "hot45", "policy", "outcome")
    )
    country.variables.update({hot20: 1, hot45: 1, stance: 40})
    if policy is not None:
        country.variables[policy_key] = policy

    drift = f"sol_obs_display_stance_drift_{good}"
    update = f"sol_obs_update_country_{good}"
    assert mirror.resolve(drift, country, None) == monthly
    mirror.effect(update, country)
    expected_stance = 40 + trial.QUARTER_MONTHS * monthly
    assert country.variables[stance] == pytest.approx(expected_stance)
    assert country.variables.get(policy_key) == policy
    assert {wave, months, outcome}.isdisjoint(country.variables)

    country.variables.update({hot20: 0, hot45: 0})
    assert mirror.resolve(drift, country, None) == 0
    mirror.effect(update, country)
    assert country.variables[stance] == pytest.approx(expected_stance)
    assert {wave, months, outcome}.isdisjoint(country.variables)


@pytest.mark.slow
@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("code", [-1, 1])
@pytest.mark.parametrize("already_at_threshold", [False, True])
def test_stance_settles_at_threshold_without_a_latched_domestic_wave(good, code, already_at_threshold):
    mirror = situation_mirror()
    country, locations = mirror_country([0] * 100, [0] * 100)
    stance, policy, hot, wave, outcome, month = (
        f"sol_obs_{field}_{good}" for field in ("stance", "policy", "hot20", "wave_seen", "outcome", "outcome_month")
    )
    heat = f"sol_obs_x_{good}"
    fatigue = f"sol_obs_f_{good}"
    locations[0].variables[heat] = 1.07
    locations[0].variables[fatigue] = 42
    locations[-1].variables[heat] = 20
    start, direction = (100, -code) if already_at_threshold else (99.995, code)
    country.variables.update({stance: start * code, policy: direction, hot: 1})

    mirror.effect(f"sol_obs_update_country_{good}", country)

    assert country.variables[stance] == 100 * code
    assert wave not in country.variables
    assert country.variables[outcome] == code
    assert country.variables[month] == 0
    expected_fatigue = [100] * 100 if code == -1 else [42] + [0] * 99
    assert [loc.variables.get(fatigue, 0) for loc in locations] == expected_fatigue


@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("code", [-1, 1])
def test_threshold_settles_and_removes_temporary_modifiers_with_heat(good, code):
    mirror = situation_mirror()
    country, _ = mirror_country([0] * 10, [0] * 10)
    stance, policy, hot, outcome, month = (
        f"sol_obs_{field}_{good}" for field in ("stance", "policy", "hot20", "outcome", "outcome_month")
    )
    modifier = f"sol_obs_{good}_{'restrict' if code == -1 else 'promote'}_mod"
    demand = f"sol_obs_{good}_{'rejection' if code == -1 else 'obsession'}_mod"
    country.variables.update({stance: 99.9 * code, policy: code, hot: 2})
    country.modifiers.update({modifier: 1, f"sol_obs_{good}_wave_demand_mod": 0.5})
    mirror.globals["sol_obs_month"] = 150
    resolver = mirror.effects[f"sol_obs_resolve_outcome_{good}"]
    assert "random_list" not in repr(resolver)

    mirror.effect("sol_obs_update_country", country)
    assert (country.variables[stance], country.variables[outcome], country.variables[month]) == (100 * code, code, 150)
    assert country.variables[hot] == 2
    assert policy not in country.variables and country.modifiers == {demand: 1}


@pytest.mark.parametrize("target", ("stable",))
def test_baptism_of_coffee_requires_rome_market_stock_or_european_catholic_heat(target):
    mirror = situation_mirror(target)
    baptism = fields(fields(parse(read(target, HISTORICAL_EVENTS)))["sol_obs_dhe.1"])["trigger"]
    catholic = Scope(group="religion_group:christian")
    rome_market = Scope()
    catholic_country = Scope(religion=catholic, capital=Scope(continent="continent:europe"),
                             **{"religion:catholic": catholic})
    yemen = Scope(religion=Scope(group="religion_group:muslim"))
    papacy = Scope(**{
        "location:rome": Scope(market=rome_market),
        "situation:sol_obs_coffee": Scope(situation_is_active="yes", yes="yes"),
        "any_country": [yemen, catholic_country],
    })
    yemen.variables["sol_obs_hot20_coffee"] = 1
    assert not mirror.conditions(baptism, papacy, None)

    for stock in ("is_produced_in_market", "is_traded_in_market"):
        rome_market.links[stock] = "goods:coffee"
        assert mirror.conditions(baptism, papacy, None)
        del rome_market.links[stock]

    catholic_country.variables["sol_obs_hot20_coffee"] = 1
    assert mirror.conditions(baptism, papacy, None)
    catholic_country.links["capital"].links["continent"] = "continent:asia"
    assert not mirror.conditions(baptism, papacy, None)
    catholic_country.links["capital"].links["continent"] = "continent:europe"
    del yemen.variables["sol_obs_hot20_coffee"]
    assert not mirror.conditions(baptism, papacy, None)
    yemen.variables["sol_obs_outcome_coffee"] = 1
    assert mirror.conditions(baptism, papacy, None)


@pytest.mark.slow
@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("outcome_month", [None, 20])
@pytest.mark.parametrize("residue", ["policy", "promote_mod", "restrict_mod", "wave_demand_mod"])
def test_settled_country_update_scrubs_copied_state_with_heat(good, outcome_month, residue):
    mirror = situation_mirror()
    country, _ = mirror_country([0], [0])
    policy = f"sol_obs_policy_{good}"
    country.variables.update({f"sol_obs_outcome_{good}": 0, f"sol_obs_hot20_{good}": 1})
    if residue == "policy":
        country.variables[policy] = 1
    else:
        country.modifiers[f"sol_obs_{good}_{residue}"] = 1
    if outcome_month is not None:
        country.variables[f"sol_obs_outcome_month_{good}"] = outcome_month
    mirror.globals["sol_obs_month"] = 21
    mirror.effect("sol_obs_update_country", country)
    assert policy not in country.variables and country.modifiers == {f"sol_obs_{good}_tradition_mod": 1}
    assert country.variables[f"sol_obs_outcome_{good}"] == 0
    assert country.variables.get(f"sol_obs_outcome_month_{good}") == outcome_month


@pytest.mark.parametrize("good", trial.GOODS)
def test_country_visibility_and_action_potential_use_same_local_window(good):
    mirror = situation_mirror()
    capital = Scope()
    country = Scope(num_locations=1, capital=capital)
    mirror.scopes["actor"] = country
    root = Scope()
    visible, = (node.value for node in parse_script(situations.situation(good))[0].value if node.key == "visible")
    visible = tuple(map(shape, visible))
    potentials = [fields(parse(situations.action(good, policy))[0][2])["potential"] for policy in situations.POLICIES]

    def expect(result):
        assert mirror.conditions(visible, country, None) == result
        assert [mirror.conditions(potential, root, None) for potential in potentials] == [result] * 3

    expect(False)
    country.variables[f"sol_obs_policy_{good}"] = -1
    expect(False)
    capital.variables[f"sol_obs_x_{good}"] = 0.01
    expect(False)
    capital.variables[f"sol_obs_x_{good}"] = 20
    expect(True)
    capital.variables.clear()
    country.variables[f"sol_obs_wave_seen_{good}"] = 1
    expect(True)
    country.variables[f"sol_obs_outcome_{good}"] = 0
    expect(False)
    assert mirror.resolve(f"sol_obs_outcome_age_{good}", country, None) == 0
    country.variables[f"sol_obs_outcome_month_{good}"] = 150
    mirror.globals["sol_obs_month"] = 173
    expect(True)
    mirror.globals["sol_obs_month"] = 174
    expect(False)
    country.variables[f"sol_obs_hot20_{good}"] = 1
    expect(True)


@pytest.mark.slow
@pytest.mark.parametrize("good", trial.GOODS)
def test_policy_spread_multipliers_compose_with_drink_pivots_and_stay_out_of_trial(good):
    mirror = situation_mirror()
    observer = Mirror()
    owner = Scope(num_locations=100)
    site = Scope(owner=owner)
    owner.variables[f"sol_obs_hot20_{good}"] = 1
    mult = f"sol_obs_mult_{good}"
    pivot = 1.25 if good in trial.DRINKS else 1
    for runtime in (mirror, observer):
        runtime.globals["sol_obs_month"] = 50
    for until, base in ((49, 1), (50, 1), (51, pivot)):
        owner.variables[f"sol_obs_{good}_mult_until"] = until
        policy_var = f"sol_obs_policy_{good}"
        owner.variables.pop(policy_var, None)
        assert mirror.resolve(mult, site, None) == pytest.approx(base)
        for policy, expected in ((-1, 0.65), (0, 1), (1, 1.35)):
            owner.variables[policy_var] = policy
            assert mirror.resolve(mult, site, None) == pytest.approx(base * expected)
            assert observer.resolve(mult, site, None) == pytest.approx(base)
            mirror.effect(f"sol_obs_update_country_{good}", owner)
            assert owner.variables[f"sol_obs_mult_cached_{good}"] == pytest.approx(base * expected)
    assert mirror.resolve(mult, Scope(), None) == 1
    assert mult in repr(mirror.values[f"sol_obs_gain_{good}"])
    service = repr(mirror.effects[f"sol_obs_service_node_{good}"])
    assert f"('value', '=', 'owner.var:sol_obs_mult_cached_{good}')" in service
    assert f"('value', '=', '{mult}')" in service
    assert "('multiply', '=', 'local_var:sol_obs_ignition_mult')" in service
    assert "('multiply', '=', 'local_var:sol_obs_mult')" in service


@pytest.mark.parametrize("hot,deep,policy,supply,demand,affinity,wine,incumbent,market,culture", [
    (40, 40, None, 85, 100, 1.4, True, 0, 0.3, 0.5),
    (35, 20, 1, 34, 100, 1, True, 2, -0.6, -1.0),
    (35, 19, None, 35, 100, 0.89, False, 0, 0, -0.6),
    (34, 19, -1, 84, 100, 0.9, False, 0, 0, 0),
    (9, 0, 0, 0, 0, 1, False, 2, 0, -1),
    (9, 0, -1, 3, 0, 1.4, False, 2, 0.3, -0.5),
    (18, 0, 1, 0, 0, 1, False, 1, 0, 0),
])
def test_stance_drift_multiplies_spread_by_the_sum_of_attitude_rows(
        hot, deep, policy, supply, demand, affinity, wine, incumbent, market, culture):
    mirror = situation_mirror(fixed_point=True)
    tea_hot = 18 if incumbent == 2 else 0
    country, _ = mirror_country([0] * 100, [20] * tea_hot + [0] * (100 - tea_hot))
    capital = country.links["capital"]
    capital.links.update(market=Scope(**{'"goods_supply_in_market(goods:coffee)"': supply,
                                         '"goods_demand_in_market(goods:coffee)"': demand}),
                         test_affinity=affinity, test_wine=float(wine))
    mirror.values["sol_obs_affinity_coffee"] = "test_affinity"
    mirror.triggers["sol_obs_wine_background"] = (("test_wine", "=", "1"),)
    country.variables.update(sol_obs_hot20_coffee=hot, sol_obs_hot45_coffee=deep, sol_obs_incumbent=incumbent)
    if policy is not None:
        country.variables["sol_obs_policy_coffee"] = policy
    spread = (0.12 * hot + 0.06 * deep) / 100
    policy_modifier = {-1: -2.8, 1: 2.6}.get(policy, 0)
    for stance, traditionalism, values in ((40, 0, 0), (-40, 0, 0), (40, 100, 0.4)):
        country.variables["sol_obs_stance_coffee"] = stance
        country.links["societal_value:traditionalist_vs_innovative"] = traditionalism
        drift = spread * (0.25 + policy_modifier + market + culture + values)
        for field, expected in {
            "spread": spread, "base": 0.25, "policy": policy_modifier, "market": market,
            "culture": culture, "values": values, "drift": drift,
        }.items():
            assert mirror.resolve(f"sol_obs_display_stance_{field}_coffee", country, None) == pytest.approx(
                expected, abs=1e-10
            )
        mirror.effect("sol_obs_update_country_coffee", country)
        assert country.variables["sol_obs_stance_coffee"] == pytest.approx(stance + 3 * drift)


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good", trial.GOODS)
def test_wine_background_only_affects_tea_culture_resistance(target, good):
    mirror = situation_mirror(target=target)
    capital = Scope(dominant_religion=Scope(group="religion_group:christian"), region="region:italy_region")
    country = Scope(capital=capital)
    mirror.values[f"sol_obs_affinity_{good}"] = "1"
    assert mirror.resolve(f"sol_obs_stance_culture_{good}", country, None) == (-.6 if good == "tea" else 0)
    capital.links["region"] = "region:other"
    assert mirror.resolve(f"sol_obs_stance_culture_{good}", country, None) == 0


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good", trial.GOODS)
def test_stance_display_components_require_land_heat_and_an_unsettled_outcome(target, good):
    mirror = situation_mirror(target, fixed_point=True, age=3)
    country = Scope(num_locations=100, capital=Scope(
        test_affinity=0.8, market=Scope(**{
            f'"goods_supply_in_market(goods:{good})"': 0,
            f'"goods_demand_in_market(goods:{good})"': 10,
        }),
    ), **{"societal_value:traditionalist_vs_innovative": 50, "societal_value:outward_vs_inward": -75})
    mirror.values[f"sol_obs_affinity_{good}"] = "test_affinity"
    country.variables.update({
        f"sol_obs_hot20_{good}": 35, f"sol_obs_hot45_{good}": 19,
        f"sol_obs_stance_{good}": -22, f"sol_obs_policy_{good}": 1,
        "sol_obs_incumbent": 2 if good == "coffee" else 1,
    })
    parts = ("spread", "market", "culture", "values")
    expected = (0.0534, -0.6, -1.6 if good in trial.DRINKS else -0.6, 0.425)
    for part, value in zip(parts, expected):
        assert mirror.resolve(f"sol_obs_stance_{part}_{good}", country, None) == pytest.approx(value)
        assert mirror.resolve(f"sol_obs_display_stance_{part}_{good}", country, None) == pytest.approx(value)
    assert not any("stance_decay" in name for name in mirror.values)
    assert f"sol_obs_wave_seen_{good}" not in country.variables
    country.variables[f"sol_obs_wave_seen_{good}"] = 1
    hot = f"sol_obs_hot20_{good}"
    outcome = f"sol_obs_outcome_{good}"
    for scope, locations, heat, result in (
        (None, 100, 35, None), (country, 0, 35, None), (country, 100, None, None),
        (country, 100, 0, None), *((country, 100, 35, result) for result in (-1, 0, 1)),
    ):
        country.links["num_locations"] = locations
        for key, value in ((hot, heat), (outcome, result)):
            if value is None:
                country.variables.pop(key, None)
            else:
                country.variables[key] = value
        for part in (*parts, "base", "policy", "drift"):
            assert mirror.resolve(f"sol_obs_display_stance_{part}_{good}", scope, None) == 0


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good", trial.GOODS)
def test_societal_value_stance_and_ai_score(target, good):
    mirror = situation_mirror(target, fixed_point=True)
    country = Scope(culture=Scope(), religion=Scope(group="religion_group:christian"))
    stance = f"sol_obs_stance_values_{good}"
    score = f"sol_obs_ai_score_{good}"
    roll = f"sol_obs_ai_roll_{good}"
    ai_target = f"sol_obs_ai_target_{good}"
    base, historical, societal = mirror.values[score]
    assert base == ("value", "=", roll)
    assert all(term[:2] == ("add", "=") for term in (historical, societal))
    for body, low, high in ((historical[2], -35, 45), (societal[2], -25, 25), (mirror.values[stance], -0.6, 0.6)):
        assert body[-2:] == (("min", "=", str(low)), ("max", "=", str(high)))
    assert mirror.resolve(stance, None, None) == 0
    assert mirror.value(societal[2], None, None) == 0
    country.variables[roll] = 50
    for age, tradition, outward, spirituality, expected_stance, expected_bias in (
        (1, 0, 0, 0, 0, 0),
        (2, 100, -100, 0, 0.4, 12),
        (2, -100, 100, 0, -0.4, -12),
        (2, 0, 0, 100, 0, 5),
        (3, 0, -100, 0, 0.3, 8),
        (3, 0, 100, 0, -0.3, -8),
        (3, 0, 0, -100, 0, -5),
        (3, 100, -100, 100, 0.6, 25),
        (4, -100, 100, -100, -0.6, -25),
        (5, 40, 60, 25, -0.02, 1.25),
        # Deliberately exceed vanilla's axes to exercise both clamps.
        (6, 200, -200, 200, 0.6, 25),
        (6, -200, 200, -200, -0.6, -25),
    ):
        mirror.age = age
        country.links.update({
            "societal_value:traditionalist_vs_innovative": tradition,
            "societal_value:outward_vs_inward": outward,
            "societal_value:spiritualist_vs_humanist": spirituality,
        })
        assert mirror.resolve(stance, country, None) == pytest.approx(expected_stance)
        assert mirror.resolve(score, country, None) == pytest.approx(50 + expected_bias)
        assert mirror.resolve(ai_target, country, None) == 0


@pytest.mark.parametrize("good", trial.GOODS)
def test_ai_roll_uses_ten_equal_buckets_and_persists_after_visibility_gap(good):
    mirror = situation_mirror(random_choice=7)
    country, _ = mirror_country([0] * 10, [0] * 10)
    roll, heat = (f"sol_obs_{field}_{good}" for field in ("ai_roll", "x"))
    capital = country.links["capital"]
    mirror.effect("sol_obs_update_country", country)
    assert roll not in country.variables and mirror.random_rolls == 0
    capital.variables[heat] = 0.1
    mirror.effect("sol_obs_update_country", country)
    assert roll not in country.variables and mirror.random_rolls == 0
    capital.variables[heat] = 20
    mirror.effect("sol_obs_update_country", country)
    assert country.variables[roll] == 75 and mirror.random_rolls == 1
    del capital.variables[heat]
    mirror.effect("sol_obs_update_country", country)
    capital.variables[heat] = 20
    mirror.effect("sol_obs_update_country", country)
    assert country.variables[roll] == 75 and mirror.random_rolls == 1
    update = mirror.effects[f"sol_obs_update_country_{good}"]
    land_update = update[-1][2]
    for _, _, body in (entry for entry in land_update if entry[0] == "if"):
        for key, _, buckets in body:
            if key == "random_list" and f"'{roll}'" in repr(buckets):
                assert [fields(bucket[0][2])["value"] for _, _, bucket in buckets] == [str(n) for n in range(5, 100, 10)]
                return
    pytest.fail(f"Missing AI roll for {good}")


@pytest.mark.slow
@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good,tag,culture,incumbent,muslim,producer,wine,bias", [
    ("coffee", "MAM", None, 0, False, False, False, 40),
    ("coffee", "YEM", "arabic", 0, False, False, False, 40),
    ("coffee", None, "german", 0, False, False, False, 15),
    *(("coffee", None, group, 0, False, False, False, 0) for group in ("iranian", "netherlandish")),
    ("coffee", "PAP", None, 2, False, False, False, -25),
    ("coffee", "FRA", "french", 2, False, False, False, 15),
    ("tea", "KOR", None, 0, False, False, False, 45),
    *(("tea", tag, None, 0, False, False, False, 45) for tag in ("GBR", "QNG", "RUS", "NED", "MOR")),
    ("tea", "QNG", "jurchen", 1, False, False, True, 25),
    ("tea", None, "jurchen", 1, False, False, False, 15),
    ("tea", None, "iranian", 0, False, False, False, 35),
    ("tea", None, None, 0, False, False, True, -20),
    ("tobacco", "ENG", "british", 0, False, False, False, -10),
    *(("tobacco", tag, None, 0, False, False, False, -10) for tag in ("GBR", "QNG", "RUS")),
    ("tobacco", "TUR", None, 0, True, False, False, -20),
    ("tobacco", None, None, 0, True, False, False, -10),
    *(("tobacco", tag, None, 0, False, False, False, 40) for tag in ("SPA", "NED")),
    ("tobacco", "POR", "iberian", 0, True, True, False, 30),
    ("tobacco", None, "iberian", 0, False, True, False, 20),
    ("tobacco", None, "iberian", 0, False, False, False, 20),
    ("tobacco", None, "japanese", 0, False, True, False, 10),
    ("tobacco", None, None, 0, False, True, False, 20),
])
def test_ai_score_uses_historical_bias_and_persistent_roll(
        target, good, tag, culture, incumbent, muslim, producer, wine, bias):
    mirror = situation_mirror(target)
    country = Scope(tag=tag,
                    culture=Scope(groups=[f"culture_group:{culture}_group"] if culture else []),
                    religion=Scope(group="religion_group:muslim" if muslim else "religion_group:christian"),
                    capital=Scope(region="region:italy_region", dominant_religion=Scope(group="religion_group:christian"))
                    if wine else None,
                    every_owned_location=[Scope(raw_material="goods:tobacco" if producer else None)])
    country.variables["sol_obs_incumbent"] = incumbent
    assert mirror.resolve(f"sol_obs_ai_score_{good}", country, None) == 50 + bias
    country.variables[f"sol_obs_ai_roll_{good}"] = 15
    assert mirror.resolve(f"sol_obs_ai_score_{good}", country, None) == 15 + bias
    mirror.age = 3
    country.links.update({
        "societal_value:traditionalist_vs_innovative": 100,
        "societal_value:outward_vs_inward": -100,
        "societal_value:spiritualist_vs_humanist": 100,
    })
    assert mirror.resolve(f"sol_obs_ai_score_{good}", country, None) == 15 + bias + 25


@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("score,target", [(14, -1), (15, 0), (80, 0), (81, 1)])
def test_ai_only_favors_its_target_policy_with_influence_before_settlement(good, score, target):
    mirror = situation_mirror()
    root = Scope()
    actor = Scope(political_influence=34)
    actor.variables[f"sol_obs_ai_roll_{good}"] = score
    mirror.scopes["actor"] = actor
    weights = {policy.code: fields(parse(situations.action(good, policy))[0][2])["ai_will_do"]
               for policy in situations.POLICIES}

    def ai_weights():
        return {policy: mirror.value(weight, root, None) for policy, weight in weights.items()}

    assert mirror.resolve(f"sol_obs_ai_target_{good}", actor, None) == target
    assert ai_weights() == dict.fromkeys(weights, -100)
    actor.links["political_influence"] = 35
    assert ai_weights() == dict.fromkeys(weights, -100) | {target: 100}
    actor.variables[f"sol_obs_outcome_{good}"] = 0
    assert ai_weights() == dict.fromkeys(weights, -100)


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good,rival,event_id", [("tea", "coffee", "sol_obs_tea_pivot.1"),
                                                 ("coffee", "tea", "sol_obs_tea_pivot.2")])
@pytest.mark.parametrize("choice", ["a", "b"])
def test_drink_pivot_offers_one_delayed_event_and_applies_only_the_chosen_option(target, good, rival, event_id, choice):
    mirror = situation_mirror(target)
    mirror.globals["sol_obs_month"] = 10
    heat = [50] * 8 + [0] * 12
    country, nodes = mirror_country(heat, heat, rival, 10)
    incumbent = trial.DRINKS.index(rival) + 1

    for _ in range(2):
        mirror.effect("sol_obs_update_country", country)
    assert mirror.queued_events == [(country, {"id": event_id, "days": "1"})]
    assert country.variables["sol_obs_tea_pivot_offered"] == 1
    assert country.variables["sol_obs_incumbent"] == incumbent and nodes[0].variables[f"sol_obs_x_{rival}"] == 50
    assert mirror.globals[f"sol_obs_{good}_pivot_total"] == 0

    country.variables["sol_obs_incumbent"] = 3 - incumbent
    mirror.effect(f"sol_obs_update_country_{rival}", country)
    assert len(mirror.queued_events) == 1  # The pending offer also blocks the opposite direction.
    country.variables["sol_obs_incumbent"] = incumbent

    events = fields(parse(read(target, EVENTS)))
    assert events["namespace"] == "sol_obs_tea_pivot"
    event = events[event_id]
    props = fields(event)
    assert (props["type"], props["category"], props["outcome"], props["image"].strip('"')) == (
        "country_event", "situation_event", "neutral", "gfx/interface/illustrations/situation/sol_obs_tea_pivot.dds",
    )
    options = {fields(rhs)["name"]: rhs for key, _, rhs in event if key == "option"}
    assert list(options) == [f"{event_id}.a", f"{event_id}.b"]
    option = options[f"{event_id}.{choice}"]
    chance = fields(fields(option)["ai_chance"])
    favored, other = (good, rival) if choice == "a" else (rival, good)
    pivot_effect = (f"sol_obs_{good}_trade_pivot = yes" if choice == "a"
                    else "set_variable = { name = sol_obs_tea_pivot_done value = 1 }")
    effects = tuple(node for node in option if node[0] not in ("name", "custom_tooltip", "ai_chance"))
    assert effects == parse(f"""
        hidden_effect = {{ {pivot_effect} }}
        sol_obs_change_stance_{favored} = {{ value = 15 }}
        sol_obs_change_stance_{other} = {{ value = -15 }}
    """)
    tags = {"tea": ("ENG", "GBR", "HOL", "NED", "POR", "MOS", "RUS"),
            "coffee": ("FRA", "HAB", "VEN", "TUR", "MAM", "YEM")}
    groups = {"tea": ("british", "netherlandish", "russian", "chinese", "japanese"),
              "coffee": ("french", "german", "italian", "iberian")}
    religions = {"tea": "buddhist", "coffee": "muslim"}
    assert chance["factor"] == "1"
    assert sum(key == "modifier" for key, _, _ in fields(option)["ai_chance"]) == 1
    modifier = chance["modifier"]
    assert modifier[0] == ("factor", "=", "3")
    for drink in trial.DRINKS:
        scopes = [Scope(tag=tag) for tag in tags[drink]]
        scopes.extend(Scope(culture=Scope(groups=[f"culture_group:{group}_group"])) for group in groups[drink])
        scopes.append(Scope(religion=Scope(group=f"religion_group:{religions[drink]}")))
        assert all(mirror.conditions(modifier[1:], scope, None) == (drink == favored) for scope in scopes)
    korean = Scope()
    assert mirror.conditions(modifier[1:], Scope(culture=korean, **{"culture:korean_culture": korean}), None) == (favored == "tea")
    assert not mirror.conditions(modifier[1:], Scope(tag="SWE"), None)

    mirror.run(effects, country, None)
    assert country.variables["sol_obs_tea_pivot_done"] == 1
    assert mirror.globals[f"sol_obs_{good}_pivot_total"] == int(choice == "a")
    assert country.variables["sol_obs_incumbent"] == trial.DRINKS.index(favored) + 1
    del country.variables["sol_obs_tea_pivot_offered"]
    mirror.effect("sol_obs_update_country", country)
    assert len(mirror.queued_events) == 1  # The done guard is sufficient in either direction.

    for resolved in trial.DRINKS:
        sample, _ = mirror_country([0], [0], rival)
        if resolved:
            sample.variables[f"sol_obs_outcome_{resolved}"] = 1
            sample.modifiers[f"sol_obs_{resolved}_obsession_mod"] = 1
        before = sample.modifiers.copy()
        mirror.run(effects, sample, None)
        assert sample.modifiers == before
        if resolved:
            assert sample.variables[f"sol_obs_outcome_{resolved}"] == 1
        assert sample.variables["sol_obs_tea_pivot_done"] == 1
        assert sample.variables["sol_obs_incumbent"] == trial.DRINKS.index(favored) + 1
        for drink, delta in ((favored, 15), (other, -15)):
            assert sample.variables.get(f"sol_obs_stance_{drink}") == (None if drink == resolved else delta)

    for language in ("english", "simp_chinese"):
        localized = read(target, f"main_menu/localization/{language}/SOL_obs_situations_l_{language}.yml")
        tooltips = (fields(o)["custom_tooltip"] for o in options.values())
        for key in (props["title"], props["desc"], *options, *tooltips):
            assert re.search(rf'^ {re.escape(key)}: "[^"\n]+"$', localized, re.M)

    country.variables["sol_obs_tea_pivot_offered"] = 1
    country.links["num_locations"] = 0
    mirror.effect("sol_obs_update_country", country)
    assert "sol_obs_tea_pivot_offered" not in country.variables


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good,rival", [("tea", "coffee"), ("coffee", "tea")])
@pytest.mark.parametrize("incumbent_strength,outcome,pivots", [
    ("obsession", None, True), ("tradition", None, False),
    ("origin", None, True), ("share", -1, False), ("share", 0, False), ("share", 1, False),
])
def test_pivot_offer_accepts_incumbent_strength_and_respects_challenger_outcome(
        target, good, rival, incumbent_strength, outcome, pivots):
    mirror = situation_mirror(target)
    heat = {good: [20] + [0] * 19, rival: [0] * 20}
    if incumbent_strength == "share":
        heat[rival][:4] = [20] * 4
    country, nodes = mirror_country(*[heat[drink] for drink in trial.DRINKS], rival)
    if incumbent_strength == "origin":
        center = Scope()
        center.variables["sol_obs_mkt_origin_tea"] = 1
        nodes[0].links["market"] = Scope(location=center, **{
            f'"goods_supply_in_market(goods:{good})"': 0,
            f'"goods_demand_in_market(goods:{good})"': 0,
        })
        pivots = rival == "tea"
    elif incumbent_strength in ("obsession", "tradition"):
        country.variables[f"sol_obs_outcome_{rival}"] = int(incumbent_strength == "obsession")
    if outcome is not None:
        country.variables[f"sol_obs_outcome_{good}"] = outcome
    mirror.effect(f"sol_obs_update_country_{good}", country)
    assert bool(mirror.queued_events) == pivots


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("rejected,rival", [("coffee", "tea"), ("tea", "coffee")])
@pytest.mark.parametrize("update_rejected", [False, True])
def test_drink_update_heals_rejected_incumbent_before_pivot_and_acquisition(
        target, rejected, rival, update_rejected):
    mirror = situation_mirror(target)
    mirror.globals["sol_obs_month"] = 121
    heat = [50] * 8 + [0] * 12
    country, _ = mirror_country(heat, heat, rejected, 90)
    country.variables[f"sol_obs_outcome_{rejected}"] = -1
    good = rejected if update_rejected else rival

    mirror.effect(f"sol_obs_update_country_{good}", country)

    assert not mirror.queued_events
    assert "sol_obs_tea_pivot_offered" not in country.variables
    assert country.variables["sol_obs_incumbent"] == trial.DRINKS.index(rival) + 1
    assert country.variables["sol_obs_incumbent_since"] == 121


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("hot,outcome,rival_outcome,origin,keeps_tea", [
    (3, None, None, False, False),
    (4, None, None, False, True),
    (8, 0, None, False, False),
    (8, None, 1, False, False),
    (0, 1, 1, False, True),
    (0, None, 1, True, True),
    (0, 0, None, True, True),
    (8, -1, None, True, False),
])
def test_drink_update_clears_only_invalid_incumbents(target, hot, outcome, rival_outcome, origin, keeps_tea):
    mirror = situation_mirror(target)
    mirror.globals["sol_obs_month"] = 120
    country, nodes = mirror_country([0] * 20, [50] * hot + [0] * (20 - hot), "tea", 90)
    if origin:
        center = Scope()
        center.variables["sol_obs_mkt_origin_tea"] = 1
        nodes[0].links["market"] = Scope(location=center)
    if outcome is not None:
        country.variables["sol_obs_outcome_tea"] = outcome
    if rival_outcome is not None:
        country.variables["sol_obs_outcome_coffee"] = rival_outcome

    mirror.effect("sol_obs_update_country_coffee", country)

    assert country.variables.get("sol_obs_incumbent") == (2 if keeps_tea else None)
    assert country.variables.get("sol_obs_incumbent_since") == (90 if keeps_tea else None)
    assert country.variables["sol_obs_cap_coffee"] == (.3 if keeps_tea else 1)


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good,origin,stance,keeps_incumbent", [
    ("coffee", True, 0, False),
    ("tea", False, 0, False),
    ("tea", True, 0, True),
    ("tea", True, -100, False),
])
def test_resolving_tradition_or_rejection_updates_incumbent(target, good, origin, stance, keeps_incumbent):
    mirror = situation_mirror(target)
    country, nodes = mirror_country([0], [0], good, 90)
    if origin:
        center = Scope()
        center.variables["sol_obs_mkt_origin_tea"] = 1
        nodes[0].links["market"] = Scope(location=center)
    country.variables[f"sol_obs_stance_{good}"] = stance

    mirror.effect(f"sol_obs_resolve_outcome_{good}", country)

    assert country.variables[f"sol_obs_outcome_{good}"] == (-1 if stance < 0 else 0)
    assert country.variables.get("sol_obs_incumbent") == (2 if keeps_incumbent else None)
    assert country.variables.get("sol_obs_incumbent_since") == (90 if keeps_incumbent else None)
    if not keeps_incumbent:
        nodes[0].variables[f"sol_obs_x_{good}"] = 60
        country.variables[f"sol_obs_hot20_{good}"] = country.variables[f"sol_obs_hot45_{good}"] = 1
        mirror.effect(f"sol_obs_update_country_{good}", country)
        assert "sol_obs_incumbent" not in country.variables


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("rival_outcome,origin,promotes", [(None, False, True), (1, False, False), (0, True, False)])
def test_coffee_obsession_promotes_before_fatigue_saturation(target, rival_outcome, origin, promotes):
    mirror = situation_mirror(target)
    mirror.globals["sol_obs_month"] = 120
    country, (capital,) = mirror_country([55], [25], "tea", 90)
    if origin:
        center = Scope()
        center.variables["sol_obs_mkt_origin_tea"] = 1
        capital.links["market"] = Scope(location=center)
    if rival_outcome is not None:
        country.variables["sol_obs_outcome_tea"] = rival_outcome
    country.variables.update(sol_obs_stance_coffee=100, sol_obs_cap_coffee=.3, sol_obs_cap_x_coffee=30)
    capital.variables["sol_obs_f_coffee"] = 7

    mirror.effect("sol_obs_resolve_outcome_coffee", country)

    assert country.variables["sol_obs_outcome_coffee"] == 1
    assert country.variables["sol_obs_incumbent"] == (1 if promotes else 2)
    assert country.variables["sol_obs_incumbent_since"] == (120 if promotes else 90)
    assert country.variables["sol_obs_cap_coffee"] == (1 if promotes else .3)
    assert country.variables["sol_obs_cap_x_coffee"] == (100 if promotes else 30)
    assert capital.variables["sol_obs_f_coffee"] == (7 if promotes else 100)


@pytest.mark.slow
def test_observer_package_has_no_situation_symbols_or_event_dependency():
    files = trial.generated_files()
    observer_code = "\n".join(data.decode("utf-8-sig") for path, data in files.items() if path.endswith(".txt"))
    situation_symbols = set(fields(parse(read("stable", VALUES)))) | set(fields(parse(read("stable", TRIGGERS))))
    assert situation_symbols.isdisjoint(re.findall(r"\bsol_obs_\w+\b", observer_code))
    assert "trigger_event_non_silently" not in observer_code and "sol_obs_tea_pivot_offered" not in observer_code
    assert "sol_obs_legacy" not in observer_code
    observer_root = trial.ROOT / "src" / "sol_obsession_trial"
    assert not any(observer_root.rglob("SOL_obs_legacy_*"))
    assert all(f"sol_obs_{good}_trade_pivot = yes" in observer_code for good in trial.DRINKS)


@pytest.mark.parametrize("has_origin", (False, True))
def test_quarterly_totals_reset_and_coffee_origin_flag_requires_active_origin(has_origin):
    mirror = Mirror()
    for effect in (
        "sync_centers", "coffee_origin",
        *(f"{phase}_{good}" for good in trial.GOODS for phase in ("update_country", "export_contact", "service")),
    ):
        mirror.effects[f"sol_obs_{effect}"] = ()
    first, second = Scope(), Scope()
    world = Scope(every_country=[first, second])
    mirror.globals.update(sol_obs_month=336, sol_obs_coffee_origin_month=100)
    if has_origin:
        mirror.globals["sol_obs_coffee_origin_loc"] = Scope()
    for good in trial.GOODS:
        first.variables[f"sol_obs_hot20_{good}"] = 3
        second.variables.update({f"sol_obs_hot20_{good}": 2, f"sol_obs_outcome_{good}": 0})
    for good in trial.GOODS:
        mirror.effect("sol_obs_month_step", world)
        assert [mirror.globals[f"sol_obs_{field}_{good}"] for field in trial.WORLD_COUNTERS] == [5, 2, 1]
        assert "sol_obs_coffee_origin_done" not in mirror.globals
    for good in trial.GOODS:
        first.variables[f"sol_obs_hot20_{good}"] = 0
    for good in trial.GOODS:
        mirror.effect("sol_obs_month_step", world)
        assert mirror.globals.get("sol_obs_coffee_origin_done") == (1 if has_origin else None)
        assert [mirror.globals[f"sol_obs_{field}_{good}"] for field in trial.WORLD_COUNTERS] == [2, 1, 1]


@pytest.mark.slow
@pytest.mark.parametrize("good", trial.GOODS)
def test_display_values_distinguish_pending_from_tradition(good):
    mirror = Mirror()
    mirror.values.update(fields(parse(read("stable", VALUES))))
    country = Scope()
    for field in ("stance", "policy"):
        assert mirror.resolve(f"sol_obs_display_{field}_{good}", country, None) == 0
    outcome = f"sol_obs_display_outcome_{good}"
    assert mirror.resolve(outcome, country, None) == 3
    country.variables[f"sol_obs_outcome_{good}"] = 0
    assert mirror.resolve(outcome, country, None) == 0


@pytest.mark.parametrize("target", situations.TARGETS)
def test_display_value_limits_guard_country_scope(target):
    def unguarded_limits(node, guarded=False):
        for child in node.value:
            if not child.is_block():
                continue
            if child.key == "limit":
                guarded = guarded or bool(child.value and shape(child.value[0]) == ("exists", "=", "this"))
                if not guarded:
                    yield child.line
            # A guarded branch or an optional scope supplies a valid current scope.
            safe_scope = child.op == "?=" or (guarded and child.key in {"if", "else_if", "else", "limit"})
            yield from unguarded_limits(child, safe_scope)

    missing = []
    for path in (trial.ROOT / "src" / target / COMMON / "script_values").glob("*.txt"):
        source = path.read_text(encoding="utf-8-sig")
        if "sol_obs_display_" not in source:
            continue
        for node in parse_script(source):
            if node.key.startswith("sol_obs_display_") and node.is_block():
                missing.extend(f"{path.name}:{line} ({node.key})" for line in unguarded_limits(node))
    assert not missing, "Limits without an exists = this guard:\n" + "\n".join(missing)


@pytest.mark.parametrize("good", trial.GOODS)
def test_country_display_values_keep_defensive_defaults(good, monkeypatch):
    mirror = situation_mirror()
    condition = mirror.condition

    def check_global_trigger_scope(item, scope, prev):
        if item[0] == "has_global_variable":
            assert scope is not None, item
        return condition(item, scope, prev)

    monkeypatch.setattr(mirror, "condition", check_global_trigger_scope)
    mirror.globals.update({f"sol_obs_{field}_{good}": 24 for field in (*trial.WORLD_COUNTERS, "sit_age")})
    defaults = {
        f"sol_obs_display_{field}_{good}": value
        for field, value in (("outcome", 3), ("cold_locations", 1), ("market_idle", 1), ("sub_multiplier", 1))
    }
    definitions = fields(parse(read("stable", VALUES)))
    world_names = {f"sol_obs_display_{field}_{good}" for field in (*trial.WORLD_COUNTERS, "sit_years")}
    # The mirror checks the scripted fallback only. The GUI gate handles invalid engine roots.
    for name in definitions:
        if name.startswith("sol_obs_display_") and name.endswith(f"_{good}") and name not in world_names:
            assert mirror.resolve(name, None, None) == defaults.get(name, 0), name


@pytest.mark.parametrize("target", ("stable",))
@pytest.mark.parametrize("good", trial.GOODS)
def test_world_display_values_read_globals_from_situation_scope(target, good):
    mirror = situation_mirror(target)
    situation = Scope()
    for field, variable, expected in (
        ("world_hot_countries", "world_hot_countries", 24),
        ("world_resolved_countries", "world_resolved_countries", 18),
        ("world_hot20", "world_hot20", 120),
        ("sit_years", "sit_age", 2.5),
    ):
        value_key = f"sol_obs_display_{field}_{good}"
        global_key = f"sol_obs_{variable}_{good}"
        assert mirror.resolve(value_key, situation, None) == 0
        mirror.globals[global_key] = 30 if field == "sit_years" else expected
        assert mirror.resolve(value_key, situation, None) == expected


@pytest.mark.parametrize("good", trial.GOODS)
def test_display_values_guard_reads_and_normalize_spread(good):
    mirror = situation_mirror()
    country = Scope(num_locations=0)

    def display(field):
        return mirror.resolve(f"sol_obs_display_{field}_{good}", country, None)

    for field in ("hot45", "hot20_share", "hot45_share"):
        assert display(field) == 0
    assert display("hot20_only") == 0
    assert display("cold_locations") == 1
    assert display("sub_multiplier") == 1

    country.variables.update({
        f"sol_obs_hot20_{good}": 12,
        f"sol_obs_hot45_{good}": 5,
        f"sol_sub_multiplier_{good}": 1.85,
    })
    assert display("hot20_share") == 0
    assert display("hot45_share") == 0
    assert (display("hot45"), display("hot20_only"), display("cold_locations")) == (0, 0, 1)
    assert display("sub_multiplier") == 1
    country.links["num_locations"] = 40
    country.other_modifiers[f"global_{good}_pop_demand"] = .55
    assert display("hot20_share") == pytest.approx(0.30)
    assert display("hot45_share") == pytest.approx(0.125)
    assert display("hot45") == 5
    assert (display("hot20_only"), display("cold_locations")) == (7, 28)
    assert display("sub_multiplier") == pytest.approx(1 + .30 + 1.5 * .125)

    country.variables[f"sol_obs_hot20_{good}"] = 50
    assert display("hot20_share") == 1
    assert (display("hot45"), display("hot20_only"), display("cold_locations")) == (5, 35, 0)
    country.variables[f"sol_obs_hot45_{good}"] = 50
    assert display("hot45_share") == 1
    assert display("sub_multiplier") == 3.5
    assert (display("hot45"), display("hot20_only"), display("cold_locations")) == (40, 0, 0)
    country.variables[f"sol_obs_hot45_{good}"] = -1
    assert display("hot45_share") == 0
    country.variables[f"sol_obs_hot45_{good}"] = 50
    country.variables[f"sol_obs_hot20_{good}"] = -1
    assert display("hot20_share") == 0
    assert display("hot45_share") == 0
    assert (display("hot45"), display("hot20_only"), display("cold_locations")) == (0, 0, 40)
    country.links["num_locations"] = -1
    assert display("hot20_share") == 0
    assert display("hot45_share") == 0


@pytest.mark.parametrize("target", ("stable",))
def test_stance_spread_guards_and_clamps_counts_before_dividing(target):
    source = read(target, VALUES)
    assert not re.search(r"sol_obs_spread_\d+_threshold", source)
    definitions = fields(parse(source))
    for good in trial.GOODS:
        _, conditional = definitions[f"sol_obs_stance_spread_{good}"]
        guard, *shallow, deep = conditional[2]
        assert guard[2] == (("exists", "=", "this"), ("num_locations", ">", "0"),
                            ("has_variable", "=", f"sol_obs_hot20_{good}"))
        assert deep[2][0][2] == (("has_variable", "=", f"sol_obs_hot45_{good}"),)
        for ops, heat, weight in ((shallow, 20, "0.12"), (deep[2][1][2], 45, "0.06")):
            assert tuple(ops) == (("value", "=", f"var:sol_obs_hot{heat}_{good}"),
                                  ("min", "=", "0"), ("max", "=", "num_locations"),
                                  ("divide", "=", "num_locations"), ("multiply", "=", weight))


@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("target", ("stable",))
def test_spread_and_fashion_multiplier_fixed_point_boundaries(target, good):
    mirror = situation_mirror(target, fixed_point=True)
    hot20_var, hot45_var, outcome_var = (f"sol_obs_{field}_{good}" for field in ("hot20", "hot45", "outcome"))
    counts = (
        (0, None, None), (0, 60, 30), (100, None, 60), (100, 34, None),
        (100, 35, None), (100, -1, 50), (100, 50, -1),
        (100, 19.99999, 60), (100, 20, 60), (100, 39.99999, 60), (100, 40, 60),
        (100, 34.99999, 19), (100, 35, 19), (100, 90, 19.99999), (100, 90, 20),
        (100, 90, 39.99999), (100, 90, 40), (40, 60, 50),
        (3, 1, 1), (7, 3, 2), (101, 42, 41), (1, 10**12, 10**12),
    )
    for (locations, raw20, raw45), outcome in product(counts, (None, -1, 0, 1)):
        country = Scope(num_locations=locations)
        country.variables.update({name: value for name, value in
                                  ((hot20_var, raw20), (hot45_var, raw45), (outcome_var, outcome))
                                  if value is not None})
        hot20 = min(max(Decimal(str(raw20 or 0)), 0), locations)
        hot45 = min(max(Decimal(str(raw45 or 0)), 0), hot20)
        share20 = fixed5(Decimal(hot20) / locations) if locations else Decimal(0)
        share45 = fixed5(Decimal(hot45) / locations) if locations else Decimal(0)
        spread = fixed5(share20 * Decimal("0.12"))
        if locations and raw20 is not None and raw45 is not None:
            deep_count = min(max(Decimal(str(raw45)), 0), locations)
            deep_share = fixed5(Decimal(deep_count) / locations)
            spread += fixed5(deep_share * Decimal("0.06"))
        wave_size = share20 + fixed5(share45 * Decimal("1.5"))
        multiplier = {-1: 0.5, 0: 1, 1: 2, None: 1 + wave_size}[outcome]
        for field, expected in {
            "hot45": hot45, "hot20_only": hot20 - hot45,
            "cold_locations": locations - hot20 if locations else 1,
            "hot20_share": share20, "hot45_share": share45, "sub_multiplier": multiplier,
        }.items():
            assert mirror.resolve(f"sol_obs_display_{field}_{good}", country, None) == float(expected), (
                field, locations, raw20, raw45, outcome,
            )
        assert mirror.resolve(f"sol_obs_stance_spread_{good}", country, None) == float(spread)


@pytest.mark.slow
@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("target", ("stable",))
def test_capital_market_values_guard_scopes_and_fill_idle_slice(target, good, monkeypatch):
    mirror = Mirror(fixed_point=True)
    source = read(target, VALUES)
    mirror.values.update(fields(parse(source)))
    arithmetic = mirror.arithmetic

    def bounded_arithmetic(operation, left, right):
        if operation == "divide":
            # Check the operands before the fixed-point mirror computes the quotient.
            # This bounds the intermediate at 1 independently of the storage limit.
            assert right > 0 and 0 <= left <= right
        return arithmetic(operation, left, right)

    monkeypatch.setattr(mirror, "arithmetic", bounded_arithmetic)
    country = Scope()
    capital = Scope()
    market = Scope()
    accessors = {
        "supply": f'"goods_supply_in_market(goods:{good})"',
        "demand": f'"goods_demand_in_market(goods:{good})"',
    }
    assert mirror.values[f"sol_obs_market_positive_demand_fulfillment_{good}"] == (
        ("value", "=", accessors["supply"]),
        ("min", "=", "0"),
        ("max", "=", accessors["demand"]),
        ("divide", "=", accessors["demand"]),
        ("min", "=", "0"),
        ("max", "=", "1"),
    )
    for field, accessor in accessors.items():
        assert mirror.values[f"sol_obs_display_market_{field}_{good}"] == (
            ("value", "=", "0"),
            ("if", "=", (
                ("limit", "=", (("exists", "=", "this"),)),
                ("capital", "?=", (("market", "?=", (("value", "=", accessor),)),)),
            )),
            ("min", "=", "0"),
        )
    for name in (f"sol_obs_display_market_idle_{good}", f"sol_obs_stance_market_{good}",
                 f"sol_obs_display_market_fulfillment_{good}"):
        definition, = (node for node in parse_script(source) if node.key == name)
        links = [(node.key, node.op) for node in walk(definition) if node.key in {"capital", "market"}]
        assert links == [("capital", "?="), ("market", "?=")]
        assert not any(isinstance(node.value, str) and node.value.startswith("sol_obs_display_market_")
                       for node in walk(definition))

    def market_values():
        values = tuple(mirror.resolve(f"sol_obs_display_market_{field}_{good}", country, None)
                       for field in ("supply", "demand", "idle", "fulfillment"))
        assert sum(values[:3]) > 0
        return (*values, mirror.resolve(f"sol_obs_stance_market_{good}", country, None))

    assert market_values() == (0, 0, 1, 0, 0)
    country.links["capital"] = capital
    assert market_values() == (0, 0, 1, 0, 0)
    capital.links["market"] = market
    for supply, demand, expected in (
        (-1, -2, (0, 0, 1, 0, 0)),
        (-1, 4, (0, 4, 0, 0, -0.6)),
        (0, 0, (0, 0, 1, 0, 0)),
        (3, 0, (3, 0, 0, 1, 0.3)),
        (3, -1, (3, 0, 0, 1, 0.3)),
        (0, 4, (0, 4, 0, 0, -0.6)),
        (34, 100, (34, 100, 0, 0.34, -0.6)),
        (35, 100, (35, 100, 0, 0.35, 0)),
        (84, 100, (84, 100, 0, 0.84, 0)),
        (85, 100, (85, 100, 0, 0.85, 0.3)),
        (0.34999, 1, (0.34999, 1, 0, 0.34999, -0.6)),
        (0.84999, 1, (0.84999, 1, 0, 0.84999, 0)),
        (11.5, 16, (11.5, 16, 0, 0.71875, 0)),
        (4, 4, (4, 4, 0, 1, 0.3)),
        (24.8, 18.2, (24.8, 18.2, 0, 1, 0.3)),
        (100_000, 0.001, (100_000, 0.001, 0, 1.0, 0.3)),
    ):
        market.links.update({accessors["supply"]: supply, accessors["demand"]: demand})
        assert market_values() == expected


@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("target", ("stable",))
def test_display_stance_thresholds_and_bar_clamps(target, good):
    mirror = Mirror(fixed_point=True)
    mirror.values.update(fields(parse(read(target, VALUES))))
    country = Scope()
    cases = (
        (None, 0, 0, 0), (-120, 1, 0, -1), (-100, 1, 0, -1), (-99, 0.99, 0, 0),
        (-55, 0.55, 0, 0), (0, 0, 0, 0), (55, 0, 0.55, 0), (99, 0, 0.99, 0),
        (100, 0, 1, 1), (120, 0, 1, 1),
    )

    def display(field):
        return mirror.resolve(f"sol_obs_display_{field}_{good}", country, None)

    stance_var = f"sol_obs_stance_{good}"
    outcome_var = f"sol_obs_outcome_{good}"
    active = mirror.values[f"sol_obs_display_active_node_{good}"]
    assert [key for key, _, _ in active] == ["value", "if", "else_if", "else_if"]
    assert active[1][2][-1] == ("value", "=", f"var:{outcome_var}")
    assert f"sol_obs_display_projected_outcome_{good}" not in str(active)
    for (stance, negative, positive, projected), outcome in product(cases, (None, -1, 0, 1)):
        country.variables.clear()
        if stance is not None:
            country.variables[stance_var] = stance
        if outcome is not None:
            country.variables[outcome_var] = outcome
            negative, positive = int(outcome == -1), int(outcome == 1)
        assert display("projected_outcome") == projected
        assert display("active_node") == (outcome if outcome is not None else projected)
        assert display("track_left") == negative
        assert display("track_right") == positive
