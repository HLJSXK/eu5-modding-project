"""Verify the generated Fashion DHE contracts in both deployment targets."""

import codecs
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from gen_sol_obsession_trial import ROOT
from test_sol_obsession_trial import parse


COMMON = "in_game/common"
STEM = "SOL_obs_historical_events"
EFFECT_LOC = f"{COMMON}/effect_localization/SOL_obs_historical_effect_loc.txt"
EFFECTS = f"{COMMON}/scripted_effects/SOL_obs_historical_effects.txt"
MODIFIERS = "main_menu/common/static_modifiers/SOL_obs_historical_modifiers.txt"
OBJECTS = {
    "estate_privilege": (f"{COMMON}/estate_privileges/SOL_obs_privileges.txt", 9),
    "government_reform": (f"{COMMON}/government_reforms/SOL_obs_reforms.txt", 2),
    "building": (f"{COMMON}/building_types/SOL_obs_buildings.txt", 3),
    "cabinet_action": (f"{COMMON}/cabinet_actions/SOL_obs_cabinet_actions.txt", 3),
    "parliament_issue": (f"{COMMON}/parliament_issues/SOL_obs_parliament_issues.txt", 1),
}
EVENT_SCHEDULES = (
    ("PAP", 1400, "coffee"), ("TUR", 1450, "coffee"), ("HOL NED", 1500, "coffee"),
    ("FRA", 1550, "coffee"), ("ENG GBR", 1480, "tea"), ("MOS RUS NOV", 1500, "tea"),
    ("MNG MCH CHI YUA", 1360, "tea"), ("ENG GBR NED HOL", 1550, "tea"), ("ENG GBR", 1480, "tobacco"),
    ("MNG MCH CHI", 1500, "tobacco"), ("FRA HAB PRU BRA", 1550, "tobacco"),
    ("MOS RUS NOV", 1500, "tobacco"), ("MOS RUS NOV", 1600, "tobacco"),
)
EVENT_REWARDS = (
    ("shift_catholic_coffee_stance blessed_beverage", "shift_catholic_coffee_stance infidel_drink_ban"),
    ("shift_dual_stance nocturnal_crackdown", "shift_dual_stance coffee_tobacco_tax_farm"),
    ("plant_java_coffee java_coffee_estate", "discover_mocha_route change_gold_effect"),
    ("enlightenment_coffeehouse change_societal_value", "salon_surveillance change_societal_value"),
    ("arrange_royal_tea_marriage royal_tea_charter", "change_stance_coffee change_societal_value"),
    ("discover_tea_road tea_road_caravanserai", "change_stance_tea dhe_move_mercantilist"),
    ("tea_horse_bureau dhe_move_mercantilist", "free_tea_trade_charter dhe_move_free_trade"),
    ("commutation_act dhe_move_free_trade", "change_gold_effect add_estate_satisfaction",
     "add_casus_belli change_societal_value"),
    ("plant_virginia_tobacco tobacco_currency_charter", "discover_virginia_interior change_societal_value"),
    ("change_stance_tobacco enforce_tobacco_ban", "change_stance_tobacco frontier_tobacco_levy"),
    ("royal_tobacco_monopoly change_gold_effect", "free_tobacco_market change_societal_value"),
    ("change_stance_tobacco grant_orthodox_tobacco_ban", "change_stance_tobacco add_estate_satisfaction"),
    ("overturn_tobacco_rejection change_gold_effect", "add_estate_satisfaction change_societal_value"),
)


def fields(nodes):
    return {key: value for key, _, value in nodes}


def walk(nodes):
    for key, op, rhs in nodes:
        yield key, op, rhs
        if isinstance(rhs, tuple):
            yield from walk(rhs)


@pytest.fixture(params=("stable", "sol_standalone"))
def source(request):
    return ROOT / "src" / request.param


def script(source, path):
    return parse((source / path).read_text(encoding="utf-8-sig"))


def event_options(event_body):
    return [fields(option) for key, _, option in event_body if key == "option"]


def events(source):
    definitions = fields(script(source, f"in_game/events/{STEM}.txt"))
    assert definitions.pop("namespace") == "sol_obs_dhe"
    assert list(definitions) == [f"sol_obs_dhe.{n}" for n in range(1, 14)]
    return list(definitions.values())


def test_native_dhe_options_and_schedules(source):
    metadata = {"name", "historical_option", "trigger", "ai_will_select"}
    for number, (event_body, schedule, rewards) in enumerate(
        zip(events(source), EVENT_SCHEDULES, EVENT_REWARDS, strict=True), 1
    ):
        tags, year, good = schedule
        event = fields(event_body)
        key = f"sol_obs_dhe.{number}"
        assert event["type"] == "country_event"
        assert event["fire_only_once"] == "yes"
        assert event["historical_info"] == f"{key}.historical_info"
        assert event["title"] == f"{key}.title"
        assert event["desc"] == f"{key}.desc"
        assert event["image"] == f'"gfx/interface/icons/trade_goods/illustrations/icon_goods_{good}.dds"'
        schedule = event["dynamic_historical_event"]
        assert [rhs for lhs, _, rhs in schedule if lhs == "tag"] == tags.split()
        assert fields(schedule) | {"tag": ""} == {
            "tag": "", "from": f"{year}.1.1", "to": "1836.1.1", "monthly_chance": "5"}

        options = [option for lhs, _, option in event_body if lhs == "option"]
        assert len(options) == len(rewards)
        for letter, option, expected in zip("abc", options, rewards):
            properties = fields(option)
            assert properties["name"] == f"{key}.{letter}"
            assert properties.get("historical_option") == ("yes" if letter == "a" else None)
            weight = {"a": "75", "b": "25", "c": "12.5"}[letter]
            ai = fields(properties["ai_will_select"])
            assert ai.pop("value") == weight
            if letter == "b" and len(options) == 3:
                assert fields(ai.pop("if")) == {"limit": fields(options[2])["trigger"], "subtract": "12.5"}
            assert not ai
            applied = [(lhs, rhs) for lhs, _, rhs in option if lhs not in metadata]
            assert len(applied) == 2
            actual = [fields(rhs)["type"] if lhs.startswith("unlock_") else lhs for lhs, rhs in applied]
            assert [name.removeprefix("sol_obs_") for name in actual] == expected.split()
            assert not any("pulse_capital" in name for name, _, _ in walk(option))


def test_event_balance_and_stateful_options(source):
    all_events = events(source)
    options = [event_options(event) for event in all_events]
    deltas = (
        (1, 0, "shift_catholic_coffee_stance", "25"), (1, 1, "shift_catholic_coffee_stance", "-25"),
        (2, 0, "shift_dual_stance", "-40"), (2, 1, "shift_dual_stance", "25"),
        (5, 1, "change_stance_coffee", "25"), (6, 1, "change_stance_tea", "-25"),
        (10, 0, "change_stance_tobacco", "-40"), (10, 1, "change_stance_tobacco", "25"),
        (12, 0, "change_stance_tobacco", "-40"), (12, 1, "change_stance_tobacco", "25"),
    )
    for event, option, name, amount in deltas:
        assert fields(options[event - 1][option][f"sol_obs_{name}"]) == {"value": amount}
    for event, option in ((3, 1), (8, 1), (11, 0), (13, 0)):
        assert fields(options[event - 1][option]["change_gold_effect"]) == {"scale": "6"}
    for event, option, estate, sign in ((8, 1, "burghers", "penalty"), (12, 1, "clergy", "penalty"),
                                        (13, 1, "clergy", "bonus")):
        assert fields(options[event - 1][option]["add_estate_satisfaction"]) == {
            "type": f"estate_type:{estate}_estate", "value": f"estate_satisfaction_severe_{sign}"}
    for event, option, axis, direction in (
        (4, 0, "traditionalist_vs_innovative", "right"), (4, 1, "traditionalist_vs_innovative", "left"),
        (5, 1, "traditionalist_vs_innovative", "left"), (8, 2, "outward_vs_inward", "left"),
        (9, 1, "traditionalist_vs_innovative", "left"), (11, 1, "mercantilism_vs_free_trade", "right"),
        (13, 1, "traditionalist_vs_innovative", "left"),
    ):
        assert fields(options[event - 1][option]["change_societal_value"]) == {
            "type": axis, "value": f"societal_value_move_to_{direction}"}
    assert fields(options[7][2]["add_casus_belli"]) == {
        "target": "scope:tea_rival", "type": "casus_belli:cb_trade_conflict"}
    assert options[7][2]["trigger"][0][:2] == ("scope:tea_rival", "?=")
    assert ("save_scope_as", "=", "tea_rival") in set(walk(fields(all_events[7])["immediate"]))

    qing = ("AND", "=", parse("has_or_had_tag = MCH dynamic_historical_event_fired = flavor_mch.17"))
    assert qing in set(walk(fields(all_events[6])["trigger"]))
    assert qing in set(walk(fields(all_events[9])["trigger"]))

    handlers = fields(script(source, EFFECTS))
    for name, direction, early in (("mercantilist", "left", "right"), ("free_trade", "right", "left")):
        body = fields(fields(handlers[f"sol_obs_dhe_move_{name}"])["custom_description"])
        later = fields(body["if"])
        assert fields(later["limit"]) == {"current_age_or_later": (("age", "=", "age_4_reformation"),)}
        assert fields(later["change_societal_value"]) == {
            "type": "mercantilism_vs_free_trade", "value": f"societal_value_move_to_{direction}"}
        assert fields(fields(body["else"])["change_societal_value"]) == {
            "type": "capital_economy_vs_traditional_economy", "value": f"societal_value_move_to_{early}"}

    marriage = set(walk(handlers["sol_obs_arrange_royal_tea_marriage"]))
    assert ("marry_character", "=", "scope:dowry_bride") in marriage
    assert ("is_married", "=", "no") in marriage
    assert {"ruler", "heir", "random_character", "create_character", "scope:dowry_partner"} <= {
        name for name, _, _ in marriage}
    assert ("female", "=", "yes") in marriage
    assert ("female", "=", "no") in marriage
    assert ("save_scope_as", "=", "dowry_partner") in set(walk(fields(all_events[4])["immediate"]))
    assert ("has_royal_marriage_with", "=", "scope:dowry_partner") not in set(
        walk(fields(all_events[4])["trigger"]))

    grant = set(walk(handlers["sol_obs_grant_orthodox_tobacco_ban"]))
    assert ("grant_estate_privilege", "=", "estate_privilege:sol_obs_orthodox_tobacco_ban") in grant
    assert ("name", "=", "sol_obs_rus_tobacco_banned") in grant
    lift = set(walk(handlers["sol_obs_overturn_tobacco_rejection"]))
    assert ("revoke_estate_privilege", "=", "estate_privilege:sol_obs_orthodox_tobacco_ban") in lift
    assert ("remove_country_modifier", "=", "sol_obs_tobacco_rejection_mod") in lift
    assert ("var:sol_obs_f_tobacco", "?=", "100") in lift
    assert ("sol_obs_clear_policy_tobacco", "=", "yes") in lift
    assert {rhs for key, _, rhs in lift if key == "remove_variable"} >= {
        "sol_obs_outcome_tobacco", "sol_obs_outcome_month_tobacco", "sol_obs_f_tobacco", "sol_obs_rus_tobacco_banned"}


def test_royal_tea_marriage_courtier_scope(source):
    marriage = fields(script(source, EFFECTS))["sol_obs_arrange_royal_tea_marriage"]
    description = fields(fields(marriage)["custom_description"])
    courtier_branch = next(
        fields(branch) for key, _, branch in description["if"]
        if key == "else_if" and "random_character" in fields(branch)
    )
    country_limit = courtier_branch["limit"]
    assert ("has_ruler", "=", "yes") in country_limit
    assert ("ruler", "?=", (("has_dynasty", "=", "yes"),)) in country_limit

    dynasty_match = ("dynasty", "?=", "root.ruler.dynasty")
    assert dynasty_match in walk(fields(country_limit)["any_character"])
    assert dynasty_match in walk(fields(courtier_branch["random_character"])["limit"])
    assert ("ruler", "?=", (("dynasty", "=", "prev.dynasty"),)) not in walk(marriage)


def test_plantation_eligibility_and_discovery_areas(source):
    map_path = ROOT / ".eu5-base/reference_game_files/game/in_game/map_data/definitions.txt"
    areas = set(re.findall(r"^\t{3}(\w+) = \{", map_path.read_text(encoding="utf-8-sig"), re.M))
    handlers = fields(script(source, EFFECTS))
    for number, good, location_scope, owner_regions, handler in (
        (3, "coffee", "region", {"region:indonesia_region"}, "plant_java_coffee"),
        (9, "tobacco", "sub_continent", {"region:east_coast_region", "region:caribbean_region"},
         "plant_virginia_tobacco"),
    ):
        trigger = set(walk(fields(events(source)[number - 1])["trigger"]))
        assert ("count", ">=", "2") in trigger
        assert any(lhs == f"any_location_in_{location_scope}" for lhs, _, _ in trigger)
        body = set(walk(handlers[f"sol_obs_{handler}"]))
        assert any(lhs == f"ordered_location_in_{location_scope}" for lhs, _, _ in body)
        assert {rhs for lhs, _, rhs in body if lhs == "region"} == owner_regions
        assert ("is_colonial_subject", "=", "yes") in body
        assert ("overlord", "?=", "root") in body
        assert ("max", "=", "3") in body
        assert ("change_raw_material", "=", f"goods:{good}") in body
        excluded = {f"goods:{good}"}
        if good == "coffee":
            excluded.update(("goods:goods_gold", "goods:silver", "goods:gems", "goods:pearls", "goods:amber"))
        assert {rhs for lhs, _, rhs in body if lhs == "raw_material"} == excluded
    for name, expected in (
        ("mocha_route", {"north_yemen_area", "south_yemen_area", "red_sea_area", "arabian_area"}),
        ("tea_road", {"irkutsk_area", "upper_selenga_area", "lower_selenga_area"}),
        ("virginia_interior", {"west_virginia_area", "westsylvania_area", "kentucky_area", "ohio_area"}),
    ):
        used = {rhs.removeprefix("area:") for lhs, _, rhs in walk(handlers[f"sol_obs_discover_{name}"])
                if lhs == "discover_area"}
        assert used == expected <= areas


def objects(source, kind):
    path, count = OBJECTS[kind]
    definitions = fields(script(source, path))
    assert len(definitions) == count
    return definitions


def test_privilege_and_reform_exact_modifiers(source):
    medium = "medium_privilege_target_satisfaction"
    large = "large_privilege_target_satisfaction"
    monthly = "societal_value_monthly_move"
    minor = "societal_value_minor_monthly_move"
    tax = "large_tax_income_efficiency_bonus"
    expected = {
        "blessed_beverage": ("clergy", "0.20", medium,
                             {"cultural_influence_modifier": "0.10", "monthly_towards_innovative": minor}),
        "infidel_drink_ban": ("clergy", "0.50", medium,
                             {"tolerance_own": "1", "monthly_towards_traditionalist": minor}),
        "orthodox_tobacco_ban": ("clergy", "1.0", large,
                                {"stability_investment": "0.05", "monthly_towards_traditionalist": monthly}),
        "coffee_tobacco_tax_farm": ("burghers", "1.0", large,
                                    {"tax_income_efficiency": tax, "global_merchant_capacity_modifier": "0.10"}),
        "royal_tea_charter": ("burghers", "0.50", medium,
                             {"trade_range_modifier": "0.25", "global_merchant_capacity_modifier": "0.10"}),
        "free_tea_trade_charter": ("burghers", "1.0", large,
                                  {"global_merchant_capacity_modifier": "0.15", "monthly_towards_free_trade": monthly}),
        "tobacco_currency_charter": ("burghers", "0.10", medium,
                                     {"colonial_migration_size_modifier": "0.25", "trade_sea_efficiency": "0.10"}),
        "frontier_tobacco_levy": ("burghers", "-0.25", f"{medium}_penalty",
                                 {"army_maintenance_efficiency": "0.10", "burghers_estate_max_tax": "0.10"}),
        "free_tobacco_market": ("burghers", "0.50", medium,
                               {"global_merchant_power": "0.30", "monthly_towards_free_trade": minor}),
    }
    privileges = objects(source, "estate_privilege")
    for name, (estate, power, target, signature) in expected.items():
        privilege = fields(privileges[f"sol_obs_{name}"])
        assert set(privilege) == {"estate", "potential", "country_modifier"}
        assert privilege["estate"] == f"{estate}_estate"
        assert fields(privilege["country_modifier"]) == {
            f"global_{estate}_estate_power": power, f"{estate}_estate_target_satisfaction": target, **signature}
        assert len(privilege["country_modifier"]) == 4
    reforms = objects(source, "government_reform")
    for name, age, modifiers in (
        ("tea_horse_bureau", None, {"monthly_towards_mercantilism": monthly, "army_light_cavalry_power": "0.15",
                                   "army_light_cavalry_maintenance_cost_modifier": "-0.15"}),
        ("royal_tobacco_monopoly", "age_4_reformation",
         {"monthly_towards_absolutism": monthly, "tax_income_efficiency": tax, "global_merchant_power": "-0.10"}),
    ):
        reform = fields(reforms[f"sol_obs_{name}"])
        assert reform.get("age") == age
        assert reform["years"] == "2"
        assert fields(reform["country_modifier"]) == modifiers
        assert len(reform["country_modifier"]) == 3


def test_building_production_and_modifier_separation(source):
    buildings = objects(source, "building")
    for name, category, pop, employment, levels, inputs, modifiers in (
        ("java_coffee_estate", "colonial", "laborers", "plantation", "plantation_cap",
         {"produced": "coffee", "output": "1.2", "tools": "0.05", "lumber": "0.05", "leather": "0.05"}, None),
        ("enlightenment_coffeehouse", "cultural", "burghers", "cultural", "1",
         {"coffee": "0.25", "paper": "0.10"}, {"local_burghers_max_literacy": "10", "local_cultural_influence": "0.30"}),
        ("tea_road_caravanserai", "trade", "burghers", "trade", "1",
         {"tea": "0.15", "lumber": "0.10"}, {"local_merchant_capacity": "2", "local_market_access": "0.10"}),
    ):
        key = f"sol_obs_{name}"
        building = fields(buildings[key])
        assert building["forbidden_for_estates"] == "yes"
        assert building["is_foreign"] == "no"
        assert building["category"] == f"{category}_category"
        assert building["pop_type"] == pop
        assert building["employment_size"] == f"{employment}_employment"
        assert building["max_levels"] == levels
        assert [building[rank] for rank in ("town", "city", "megalopolis")] == ["yes"] * 3
        assert building.get("rural_settlement") == ("yes" if modifiers is None else None)
        ((pm_key, _, pm_body),) = building["unique_production_methods"]
        assert pm_key == f"{key}_maintenance"
        pm = fields(pm_body)
        assert pm.pop("category") == "building_maintenance"
        assert pm.pop("icon_type") in {"goods", "building_type"}
        assert pm.pop("icon") in {"coffee", "university", "marketplace"}
        assert pm == inputs
        if modifiers is None:
            assert "modifier" not in building
            assert not any("modifier" in key for key in building)
        else:
            assert fields(building["modifier"]) == modifiers
            assert building["max_levels"] == "1"


def test_domestic_buildings_do_not_use_foreign_merchant_modifiers(source):
    foreign_modifiers = {"merchant_capacity_from_building", "merchant_power_from_building"}
    for name, body in objects(source, "building").items():
        if fields(body).get("is_foreign") != "yes":
            assert foreign_modifiers.isdisjoint(key for key, _, _ in walk(body)), name


def test_cabinet_and_parliament_effects(source):
    cabinets = objects(source, "cabinet_action")
    for name, ability, modifier, amount in (
        ("nocturnal_crackdown", "adm", "global_max_control", "0.05"),
        ("salon_surveillance", "dip", "counter_espionage", "0.75"),
        ("enforce_tobacco_ban", "adm", "stability_investment", "0.10"),
    ):
        action = fields(cabinets[f"sol_obs_{name}"])
        assert action["ability"] == ability
        assert action["allow_multiple"] == "no"
        assert action["country_modifier"] == ((modifier, "=", amount),)
        assert set(action) - {"ability", "allow_multiple", "icon", "potential", "country_modifier"} == (
            {"progress"} if name == "enforce_tobacco_ban" else set())
        if name == "enforce_tobacco_ban":
            assert action["icon"] == "sol_obs_enforce_tobacco_ban"
            assert action["progress"] == parse("scope:actor = { value = stability }")

    issue = fields(objects(source, "parliament_issue")["sol_obs_commutation_act"])
    assert issue["estate"] == "burghers_estate"
    assert issue["modifier_when_in_debate"] == parse("global_merchant_capacity_modifier = 0.05")
    assert issue["allow"] == parse("""
        has_unlocked_parliament_issue_trigger = { type = sol_obs_commutation_act }
        custom_tooltip = {
            text = sol_obs_commutation_act_not_passed_tt
            NOT = { has_variable = sol_obs_commutation_act_passed }
        }
    """)
    assert issue["on_debate_failed"] == parse("parliament_debate_failed_effect = yes")
    assert issue["on_debate_passed"] == parse("sol_obs_pass_commutation_act = yes")
    passage = fields(fields(fields(script(source, EFFECTS))["sol_obs_pass_commutation_act"])["custom_description"])
    assert fields(passage["set_variable"]) == {"name": "sol_obs_commutation_act_passed", "value": "1"}
    assert fields(passage["add_country_modifier"]) == {
        "modifier": "sol_obs_commutation_act_mod", "years": "25", "mode": "add_and_extend"}
    assert fields(passage["change_societal_value"]) == {
        "type": "mercantilism_vs_free_trade", "value": "societal_value_move_to_right"}
    assert fields(fields(script(source, MODIFIERS))["sol_obs_commutation_act_mod"]) == {
        "game_data": (("category", "=", "country"),), "trade_sea_efficiency": "0.10",
        "global_merchant_capacity_modifier": "0.10"}


def test_vanilla_unlock_helpers_already_localize_their_flags():
    game = ROOT / ".eu5-base/reference_game_files/game"
    helpers = (game / COMMON / "scripted_triggers/country_triggers.txt").read_text(encoding="utf-8-sig")
    registry = (game / COMMON / "trigger_localization/scripted_triggers.txt").read_text(encoding="utf-8-sig")
    required = set()
    for kind in OBJECTS:
        gate = f"has_unlocked_{kind}_trigger"
        body = re.search(rf"^{gate} = \{{.*?^\}}", helpers, re.M | re.S)[0]
        description = fields(fields(parse(body))[gate])["custom_description"]
        assert fields(description)["has_variable"] == f"unlocked_{kind}_$type$"
        key = fields(description)["text"]
        entry = re.search(rf"^{key} = \{{.*?^\}}", registry, re.M | re.S)[0]
        variants = fields(fields(parse(entry))[key])
        for role in ("none", "first", "third", "global"):
            required.add(variants[role])
            required.add(variants.get(f"{role}_not", f"NOT_{variants[role]}"))
    for language in ("english", "simp_chinese"):
        path = game / "main_menu/localization" / language / f"scripted_triggers_l_{language}.yml"
        keys = set(re.findall(r'^ (\w+): "[^"\n]+"', path.read_text(encoding="utf-8-sig"), re.M))
        assert required <= keys, (language, required - keys)


def test_unlocks_and_bilingual_localization(source):
    keys = {"sol_obs_commutation_act_not_passed_tt"}
    all_events = events(source)
    all_objects = set()
    for kind in OBJECTS:
        for key, obj in objects(source, kind).items():
            all_objects.add(key)
            gate = f"has_unlocked_{kind}_trigger"
            assert (gate, "=", (("type", "=", key),)) in set(walk(obj))
            keys.update((key, f"{key}_desc"))
    custom_effects = fields(script(source, EFFECTS))
    all_option_effects = tuple(node for event in all_events for key, _, opt in event if key == "option" for node in opt)
    all_unlocks = {fields(rhs)["type"] for key, _, rhs in walk((*all_option_effects, *script(source, EFFECTS)))
                   if re.fullmatch(r"unlock_\w+_effect", key)}
    assert all_unlocks == all_objects

    for event in all_events:
        entries = fields(event)
        keys.update(entries[key] for key in ("title", "desc", "historical_info"))
        keys.update(option["name"] for option in event_options(event))
    mappings = fields(script(source, EFFECT_LOC))
    assert mappings.keys() == custom_effects.keys()
    for effect, body in custom_effects.items():
        ((description, _, parameters),) = body
        assert description == "custom_description"
        assert fields(parameters)["text"] == effect
        perspectives = {"global", "first", "third", "global_past", "first_past", "third_past"}
        if "value" in fields(parameters):
            perspectives |= {f"{role}_neg" for role in perspectives}
        localized_effect = fields(mappings[effect])
        assert localized_effect.keys() == perspectives
        keys.update(localized_effect.values())
    keys.update(f"{prefix}_sol_obs_commutation_act_mod" for prefix in ("STATIC_MODIFIER_NAME", "STATIC_MODIFIER_DESC"))
    keys.update(f"{key}_maintenance" for key in objects(source, "building"))
    keys.update(f"{key}_{suffix}" for key in objects(source, "cabinet_action") for suffix in ("action", "active"))

    for language in ("english", "simp_chinese"):
        path = source / f"main_menu/localization/{language}/{STEM}_l_{language}.yml"
        raw = path.read_bytes()
        assert raw.startswith(codecs.BOM_UTF8)
        header, *lines = raw.decode("utf-8-sig").splitlines()
        assert header == f"l_{language}:"
        entries = {key: json.loads(value) for key, value in (line.strip().split(": ", 1) for line in lines)}
        assert len(entries) == len(lines)
        progress = "sol_obs_enforce_tobacco_ban_action_progress"
        for suffix in ("", "_wordier", "_long_wordier"):
            assert "GetCurrencyValue('stability')" in entries[progress + suffix]
        assert "GetCurrencyBalance('stability')" in entries[progress + "_tooltip"]
        assert "GetEffectiveSkillOnlyEffect" in entries[progress + "_tooltip"]
        assert keys <= entries.keys()
        assert all(entries[key].strip() for key in keys)
        for effect in ("shift_catholic_coffee_stance", "shift_dual_stance"):
            positive = entries[f"sol_obs_{effect}_tt"]
            negative = entries[f"sol_obs_{effect}_tt_neg"]
            assert positive != negative
            assert "$VALUE|0Y$" in positive and "$VALUE|0Y$" in negative
        if language == "simp_chinese":
            text = " ".join(entries.values())
            assert not re.search(r"商贾|公帑|烟课|坊市|厘金|恪守祖宗礼法", text)
            assert all(re.search(r"[\u4e00-\u9fff]", entries[key]) for key in keys)
