"""Execute the generated M0 math against the frozen simulator operators."""

import codecs
from decimal import Decimal, ROUND_DOWN
import json
import operator
import re
import struct
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import numpy as np
import pytest

import gen_sol_obsession_trial as trial
from tools.obsession_sim.local_excitable import excitable_substep
from tools.obsession_sim.structural import StructuralRun
from tools.obsession_sim.test_structural import SPEC, chain_world
from tools.obsession_sim.worlds import Timeline


TOKEN = re.compile(r'"[^"\n]*"|#[^\n]*|rgb[ \t]*\{[^{}\n]*\}|[?<>!]?=|[<>{}]|[^\s{}?<>!=]+')
ARITHMETIC = {
    "add": operator.add, "subtract": operator.sub, "multiply": operator.mul,
    "divide": operator.truediv, "min": max, "max": min,
}
COMPARE = {
    "=": operator.eq, "?=": operator.eq, "!=": operator.ne, "<": operator.lt,
    ">": operator.gt, "<=": operator.le, ">=": operator.ge,
}
TOLERANCE = 0.00001
COMMON = "in_game/common"


def parse(text):
    """Retain operator order and repeated keys in the generated subset of Jomini."""
    tokens = [token for token in TOKEN.findall(text) if not token.startswith("#")]
    position = 0

    def statements(nested):
        nonlocal position
        result = []
        while position < len(tokens):
            key = tokens[position]
            position += 1
            if key == "}" and nested:
                return tuple(result)
            assert key not in ("{", "}") and key not in COMPARE
            if tokens[position] not in COMPARE:
                assert nested, key
                result.append((key, "", ""))
                continue
            op, rhs = tokens[position:position + 2]
            position += 2
            result.append((key, op, statements(True) if rhs == "{" else rhs))
        assert not nested, "Unclosed block"
        return tuple(result)

    return statements(False)


def definitions(path):
    return {key: rhs for key, _, rhs in parse((trial.TRIAL / path).read_text(encoding="utf-8-sig"))}


class Scope:
    def __init__(self, **links):
        self.links = links
        self.variables = {}
        self.modifiers = {}
        self.other_modifiers = {}
        self.temporary_demands = {}


class Mirror:
    """Evaluate ordered numeric instructions and the trial's scope and list operations."""

    def __init__(self, *, fixed_point=False, random_choice=0):
        self.values = definitions(f"{COMMON}/script_values/SOL_obs_values.txt")
        self.triggers = definitions(f"{COMMON}/scripted_triggers/SOL_obs_triggers.txt")
        self.effects = definitions(f"{COMMON}/scripted_effects/SOL_obs_effects.txt")
        self.static_modifiers = {}
        self.local = {}
        self.globals = {"sol_obs_month": 0, "sol_obs_tea_pivot_total": 0, "sol_obs_coffee_pivot_total": 0}
        self.global_maps = {}
        self.scopes = {}
        self.named_scopes = {}
        self.lists = {}
        self.parameters = {}
        self.fixed_point = fixed_point
        self.random_choice = random_choice
        self.random_rolls = 0
        self.random_chances = []
        self.queued_events = []

    def arithmetic(self, operation, left, right):
        apply = ARITHMETIC[operation]
        if self.fixed_point:
            # Decimal avoids binary-float errors at exact five-decimal boundaries.
            result = apply(Decimal(str(left)), Decimal(str(right)))
            return int(result * 100_000) / 100_000
        return apply(left, right)

    def resolve(self, token, scope, prev):
        if token in self.parameters:
            return self.resolve(self.parameters[token], scope, prev)
        if token.startswith('"global_variable_map('):
            name, key = token.removeprefix('"global_variable_map(').removesuffix(')"').split("|", 1)
            return self.global_maps[name].get(self.resolve(key, scope, prev))
        if "." in token:
            try:
                return float(token)
            except ValueError:
                first, rest = token.split(".", 1)
                next_scope = self.resolve(first, scope, prev)
                return None if next_scope is None else self.resolve(rest, next_scope, scope)
        if token == "this":
            return scope
        if token == "prev":
            return prev
        if token in self.values:
            return self.value(self.values[token], scope, prev)
        if token.startswith("var:"):
            return scope.variables.get(token.removeprefix("var:"))
        if token.startswith("modifier:"):
            field = token.removeprefix("modifier:")
            return scope.other_modifiers.get(field, 0) + sum(
                self.static_modifiers[modifier].get(field, 0) * size
                for modifier, size in scope.modifiers.items()
            )
        for prefix, table in (("local_var:", self.local), ("global_var:", self.globals),
                              ("scope:", self.scopes)):
            if token.startswith(prefix):
                return table.get(token.removeprefix(prefix))
        if scope is not None and token in scope.links:
            return scope.links[token]
        if token in self.named_scopes:
            return self.named_scopes[token]
        if token == "current_year":
            return 1337
        if token in ("yes", "no"):
            return token
        try:
            return float(token)
        except ValueError:
            if ":" in token:
                return token
            return None

    def value(self, expr, scope, prev, current=0):
        if isinstance(expr, str):
            result = self.resolve(expr, scope, prev)
            if result is None:
                raise AssertionError(f"Missing numeric value {expr}")
            return result
        matched = False
        for key, op, rhs in expr:
            if key == "value":
                current = self.value(rhs, scope, prev)
            elif key in ARITHMETIC:
                current = self.arithmetic(key, current, self.value(rhs, scope, prev))
            elif key in ("if", "else_if", "else"):
                matched, body = self.branch(key, rhs, scope, prev, matched)
                if body is not None:
                    current = self.value(body, scope, prev, current)
            else:
                target = self.resolve(key, scope, prev)
                if op == "?=" and target is None:
                    continue
                assert isinstance(target, Scope), key
                current = self.value(rhs, target, scope, current)
        return current

    def branch(self, key, rhs, scope, prev, matched):
        if key == "else":
            return True, None if matched else rhs
        if key == "if":
            matched = False
        assert rhs[0][0] == "limit"
        if not matched and self.conditions(rhs[0][2], scope, prev):
            return True, rhs[1:]
        return matched, None

    def conditions(self, items, scope, prev):
        return all(self.condition(item, scope, prev) for item in items)

    def condition(self, item, scope, prev):
        key, op, rhs = item
        if key == "OR":
            return any(self.condition(child, scope, prev) for child in rhs)
        if key == "AND":
            return self.conditions(rhs, scope, prev)
        if key in ("NOT", "NOR"):
            return not any(self.condition(child, scope, prev) for child in rhs)
        if key == "exists":
            return self.resolve(rhs, scope, prev) is not None
        if key == "has_variable":
            return rhs in scope.variables
        if key == "has_country_modifier":
            return rhs in scope.modifiers
        if key == "has_temporary_demand":
            return rhs in scope.temporary_demands
        if key == "tag":
            return scope.links.get("tag") == rhs
        if key == "has_culture_group":
            return rhs in scope.links.get("groups", ())
        if key == "has_owner":
            return ("owner" in scope.links) == (rhs == "yes")
        if key == "has_global_variable":
            return rhs in self.globals
        if key == "has_global_variable_map":
            return rhs in self.global_maps
        if key == "is_key_in_global_variable_map":
            args = {arg: expr for arg, _, expr in rhs}
            return self.resolve(args["target"], scope, prev) in self.global_maps[args["name"]]
        if key in ("has_local_variable_list", "has_global_variable_list"):
            return bool(self.lists.get(rhs))
        if key in ("is_target_in_global_variable_list", "is_target_in_local_variable_list"):
            arguments = {arg: expr for arg, _, expr in rhs}
            target = self.resolve(arguments["target"], scope, prev)
            return target in self.lists.get(arguments["name"], [])
        if key in self.triggers:
            return self.conditions(self.triggers[key], scope, prev) == (rhs == "yes")
        if key.startswith("any_"):
            targets = scope.links.get(key, scope.links.get(key.replace("any_", "every_", 1), []))
            return any(self.conditions(rhs, target, scope) for target in targets)
        lhs = self.resolve(key, scope, prev)
        if isinstance(rhs, tuple):
            return lhs is not None and self.conditions(rhs, lhs, scope)
        return COMPARE[op](lhs, self.resolve(rhs, scope, prev))

    def effect(self, name, scope, prev=None):
        self.run(self.effects[name], scope, prev)

    def run(self, statements, scope, prev):
        matched = False
        for key, op, rhs in statements:
            if key in ("if", "else_if", "else"):
                matched, body = self.branch(key, rhs, scope, prev, matched)
                if body is not None:
                    self.run(body, scope, prev)
            elif key == "random_list":
                self.random_rolls += 1
                assert all(weight == "1" and operator == "=" for weight, operator, _ in rhs)
                self.run(rhs[self.random_choice][2], scope, prev)
            elif key == "random":
                (chance, op, value), *body = rhs
                assert (chance, op) == ("chance", "=")
                self.random_chances.append(self.value(value, scope, prev))
                if self.random_choice < self.random_chances[-1]:
                    self.run(body, scope, prev)
            elif key in ("random_in_local_list", "random_market_in_world", "random_location_in_region"):
                selector, _, arg = rhs[0]
                if selector == "variable":
                    targets = self.lists[arg]
                else:
                    assert selector == "limit"
                    targets = [target for target in scope.links.get(key.replace("random_", "every_", 1), ())
                               if self.conditions(arg, target, scope)]
                if targets:
                    self.run(rhs[1:], targets[self.random_choice], scope)
            elif key == "hidden_effect":
                self.run(rhs, scope, prev)
            elif key == "custom_tooltip" and isinstance(rhs, str):
                continue  # A localization key alone has no executable effects.
            elif key == "trigger_event_non_silently":
                self.queued_events.append((scope, {key: value for key, _, value in rhs}))
            elif key == "add_country_modifier":
                args = {field: value for field, _, value in rhs}
                modifier = args["modifier"]
                assert modifier not in scope.modifiers or args["mode"] == "replace"
                scope.modifiers[modifier] = self.value(args.get("size", "1"), scope, prev)
            elif key == "remove_country_modifier":
                scope.modifiers.pop(rhs, None)
            elif key == "add_temporary_demand":
                args = {field: value for field, _, value in rhs}
                assert args["type"] not in scope.temporary_demands
                scope.temporary_demands[args["type"]] = int(args["months"])
            elif (key.startswith(("set_", "change_", "remove_")) and key.endswith("variable")
                  and key != "remove_list_global_variable"):
                target = self.local if "_local_" in key else self.globals if "_global_" in key else scope.variables
                if key.startswith("remove_"):
                    target.pop(rhs, None)
                else:
                    arguments = {arg: expr for arg, _, expr in rhs}
                    name = arguments.pop("name")
                    operation, expression = arguments.popitem()
                    val = self.value(expression, scope, prev)
                    target[name] = val if operation == "value" else self.arithmetic(operation, target[name], val)
            elif key in ("add_to_global_variable_map", "remove_from_global_variable_map"):
                arguments = {arg: expr for arg, _, expr in rhs}
                entries = self.global_maps.setdefault(arguments["name"], {})
                entry = self.resolve(arguments["key"], scope, prev)
                if key == "add_to_global_variable_map":
                    entries[entry] = self.resolve(arguments["value"], scope, prev)
                else:
                    entries.pop(entry, None)
            elif key in self.effects:
                prior = self.parameters
                if isinstance(rhs, tuple):
                    self.parameters = {f"${k}$": v for k, _, v in rhs}
                self.effect(key, scope, prev)
                self.parameters = prior
            elif key.startswith("every_"):
                body = rhs
                targets = scope.links.get(key, [])
                if key in ("every_in_global_list", "every_in_local_list"):
                    assert body[0][0] == "variable"
                    targets = self.lists.get(body[0][2], [])
                    body = body[1:]
                limit = ()
                if body and body[0][0] == "limit":
                    limit, body = body[0][2], body[1:]
                # Global-list iteration reads the live list, so removing the current item skips its successor.
                for target in targets if key == "every_in_global_list" else list(targets):
                    if self.conditions(limit, target, scope):
                        self.run(body, target, scope)
            elif key in ("add_to_local_variable_list", "add_to_global_variable_list", "remove_list_global_variable"):
                arguments = {arg: expr for arg, _, expr in rhs}
                targets = self.lists.setdefault(arguments["name"], [])
                target = self.resolve(arguments["target"], scope, prev)
                if key.startswith("add_") and target not in targets:
                    targets.append(target)
                if key.startswith("remove_") and target in targets:
                    targets.remove(target)
            elif key in ("clear_local_variable_list", "clear_global_variable_list"):
                del self.lists[rhs]
            elif key == "save_temporary_scope_as":
                self.scopes[rhs] = scope
            elif key not in ("debug_log", "debug_log_scopes"):
                target = self.resolve(key, scope, prev)
                if target is not None:
                    self.run(rhs, target, scope)
                else:
                    assert op == "?=", key


@pytest.mark.parametrize("line_ending", (b"\n", b"\r\n"), ids=("lf", "crlf"))
def test_baseline_accepts_config_line_endings(tmp_path, monkeypatch, line_ending):
    canonical = trial.CONFIG.read_bytes().replace(b"\r\n", b"\n")
    config_path = tmp_path / trial.CONFIG.name
    config_path.write_bytes(canonical.replace(b"\n", line_ending))
    monkeypatch.setattr(trial, "CONFIG", config_path)

    assert trial.baseline() == json.loads(canonical)


def test_christian_coffee_affinity_matches_manual_constant():
    config = trial.baseline()
    affinity = config["profiles"]["coffee"]["religion_group"]["christian"]
    recorded = [entry["value"] for entry in config["manual_constants"]
                if entry["path"] == "profiles.coffee.religion_group.christian"]
    assert recorded == [affinity] == [.75]
    christian = Scope(group="religion_group:christian")
    node = Scope(dominant_religion=christian, owner=Scope(religion=christian))
    mirror = Mirror()
    assert mirror.resolve("sol_obs_affinity_coffee", node, None) == .75
    assert mirror.resolve("sol_obs_remote_affinity_coffee", node, None) == .75


@pytest.mark.slow
def test_generated_files_and_check_are_idempotent():
    expected = trial.generated_files()
    before = {path: (trial.TRIAL / path).read_bytes() for path in expected}
    paths = {path.relative_to(trial.TRIAL).as_posix() for path in trial.TRIAL.rglob("*") if path.is_file()}
    assert paths == set(expected)
    check = subprocess.run([sys.executable, str(trial.ROOT / "scripts/gen_sol_obsession_trial.py"), "--check"],
                           cwd=trial.ROOT, capture_output=True, text=True, check=True)
    assert check.stdout.strip() == f"Verified {len(expected)} SOL Obsession Trial files."
    assert check.stderr == ""
    assert {path: (trial.TRIAL / path).read_bytes() for path in paths} == before == expected


@pytest.mark.slow
@pytest.mark.parametrize("target", ("stable", "sol_standalone"))
def test_main_runtime_has_distinct_files_and_symbols(target):
    root = trial.ROOT / "src" / target
    runtime = trial.generated_files(include_trial=False)
    assert len(runtime) == 10
    assert not (root / f"{COMMON}/scripted_effects/Z_SOL_obs_p0_probe.txt").exists()
    metadata = json.loads((root / ".metadata/metadata.json").read_text(encoding="utf-8-sig"))
    assert metadata["id"] != "hades.sol_obsession_trial"
    native_hooks = {"on_game_start", "on_location_changed_owner", "weather_monthly_pulse"}
    for name, expected in runtime.items():
        path = root / name
        assert path.read_bytes() == expected
        if path.suffix == ".dds":
            # Situation and map-mode icons have independent key-based lookup paths.
            situation_icon = root / "main_menu/gfx/interface/icons/situations" / path.name
            banner = root / "main_menu/gfx/interface/illustrations/situation" / path.name
            assert set(root.rglob(path.name)) == {path, situation_icon, banner}
            assert situation_icon.read_bytes() == expected != banner.read_bytes()
            continue
        assert list(root.rglob(path.name)) == [path]
        assert expected.startswith(b"\xef\xbb\xbf")
        source = expected.decode("utf-8-sig")
        pattern = (r"^[ \t]+([^:\s]+):" if path.suffix == ".yml"
                   else r"^(?:[A-Z_]+:)?(\w+)\s*=\s*\{")
        keys = set(re.findall(pattern, source, re.M))
        if path.parent.name == "on_action":
            # Native registrations append named delegates to the shared hook.
            for hook in native_hooks:
                assert re.search(rf"^{hook} = \{{\s+on_actions = \{{ sol_obs_\w+ \}}\s+\}}", source, re.M)
            keys -= native_hooks
        peers = (root.rglob(f"*_l_{path.parent.name}.yml") if path.suffix == ".yml"
                 else root.rglob(f"{path.parent.name}/*.txt"))
        for other in peers:
            if other != path:
                assert keys.isdisjoint(re.findall(pattern, other.read_text(encoding="utf-8-sig"), re.M)), other


@pytest.mark.slow
def test_encoding_and_generated_contract():
    all_text = []
    for filename, content in trial.generated_files().items():
        if filename.endswith(".dds"):
            assert content[:4] == b"DDS " and content[84:88] == b"DXT5"
            height, width, _, depth, mips = struct.unpack_from("<5I", content, 12)
            assert depth == 1 and width == height and mips == width.bit_length()
            assert len(content) == 128 + sum(16 * max(1, (width >> i) // 4) ** 2 for i in range(mips))
            continue
        assert content.startswith(codecs.BOM_UTF8), filename
        source = content.decode("utf-8-sig")
        assert not re.search(r"[“”‘’]", source), filename
        assert not re.search(r"\b\d+\.\d{6,}\b", source), filename
        assert not re.search(r"\bchange_variable\s*=\s*\{[^{}]*\bdivide\s*=", source), filename
        assert not re.search(r"\b(?:birth_idx|bucket\w*)\b", source, re.I), filename
        assert not re.search(r"\?=\s*=", source), filename
        if filename.endswith(".txt"):
            all_text.append(source)
    metadata = json.loads((trial.TRIAL / ".metadata/metadata.json").read_text(encoding="utf-8-sig"))
    assert metadata["short_description"].strip()
    assert metadata["tags"] == ["Balance", "Trade and Economics"]
    assert metadata["relationships"] == []
    assert metadata["game_custom_data"] == {"multiplayer_synchronized": True}
    actions = definitions(f"{COMMON}/on_action/SOL_obs_on_actions.txt")
    for hook in ("on_game_start", "on_location_changed_owner", "weather_monthly_pulse"):
        assert len(actions[hook]) == 1 and actions[hook][0][0] == "on_actions"
    text = "\n".join(all_text)
    assert not re.search(r"\.merchant_power_in_market\s*\(", text)
    assert not re.search(r"\bsol_obs_\w*(?:wave_demand|outcome_demand|rejection_mod|tradition_mod|obsession_mod)\w*", text)
    assert not re.search(r"\bglobal_(coffee|tea|tobacco)_pop_demand\b", text)
    registered = set(re.findall(r"set_local_variable\s*=\s*\{\s*name\s*=\s*(\w+)", text))
    cleaned = set(re.findall(r"remove_local_variable\s*=\s*(\w+)", text))
    used = set(re.findall(r"local_var:(\w+)", text))
    assert used <= registered == cleaned
    assert set(re.findall(r"^\s*variable = (sol_obs_active_\w+)", text, re.M)) == {
        f"sol_obs_active_{good}" for good in trial.GOODS
    }
    effects = Mirror().effects
    for good in trial.GOODS:
        service = repr(effects[f"sol_obs_service_node_{good}"])
        substep = "tobacco" if good == "tobacco" else "capped"
        assert service.count(f"'sol_obs_node_substep_{substep}'") == 2


@pytest.mark.parametrize("target", ("stable", "sol_obsession_trial"))
def test_generated_effects_have_no_unused_capacity_helper(target):
    source = (trial.ROOT / "src" / target / COMMON / "scripted_effects/SOL_obs_effects.txt").read_text(
        encoding="utf-8-sig",
    )
    assert "sol_obs_capacity" not in source
    assert {name for name, _, _ in parse(source) if name.startswith("sol_obs_node_substep")} == {
        "sol_obs_node_substep_capped", "sol_obs_node_substep_tobacco",
    }


def test_global_variable_list_size_uses_value_key():
    checked = 0
    for path in trial.TRIAL.rglob("*.txt"):
        tokens = [token for token in TOKEN.findall(path.read_text(encoding="utf-8-sig"))
                  if not token.startswith("#")]
        for i, token in enumerate(tokens):
            if token != "global_variable_list_size" or tokens[i + 1:i + 3] != ["=", "{"]:
                continue
            depth = 1
            keys = set()
            for j in range(i + 3, len(tokens)):
                if tokens[j] == "{":
                    depth += 1
                elif tokens[j] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                elif depth == 1 and j + 1 < len(tokens) and tokens[j + 1] in COMPARE:
                    keys.add(tokens[j])
            assert "target" not in keys and "value" in keys, path
            checked += 1
    assert checked >= len(trial.GOODS)


def test_merchant_probe_rechecks_read_flag_inside_iterator():
    probe = definitions(f"{COMMON}/scripted_effects/Z_SOL_obs_p0_probe.txt")["sol_obs_probe_merchant"]
    market, = (body for key, _, body in probe if key == "random_market_in_world")
    merchants, = (body for key, _, body in market if key == "every_merchant_in_market")
    guard, = (body for key, _, body in merchants if key == "if")
    assert guard[0] == ("limit", "=", (("local_var:sol_obs_p0_merchant_read", "=", "0"),))
    assert ("set_local_variable", "=", (
        ("name", "=", "sol_obs_p0_merchant_read"), ("value", "=", "1"),
    )) in guard


def test_generated_scripts_have_no_territorial_relay():
    for filename in (f"{COMMON}/scripted_effects/SOL_obs_effects.txt",
                     f"{COMMON}/script_values/SOL_obs_values.txt"):
        source = (trial.TRIAL / filename).read_text(encoding="utf-8-sig")
        for prefix in ("sol_obs_outbound_", "sol_obs_inbound_", "sol_obs_inb_buf_", "sol_obs_inb_caps_"):
            assert prefix not in source, filename


@pytest.mark.parametrize("good,rate,dose,receipt", [
    ("coffee", .035, 1.0, .25),
    ("tea", .060, 1.5, .75),
    ("tobacco", .75, 5.0, 2.0),
])
def test_export_contact_scales_with_absolute_trade_capacity_and_guards_destination(good, rate, dose, receipt):
    mirror = Mirror()
    effect = f"sol_obs_export_contact_{good}"
    step = repr(mirror.effects["sol_obs_month_step"])
    assert step.count(repr((effect, "=", "yes"))) == 1
    assert f"sol_obs_owns_hot_mkt_{good}" not in step
    assert f"sol_obs_owns_hot_mkt_{good}" not in repr(mirror.effects[f"sol_obs_update_market_{good}"])
    assert f"sol_obs_merchant_contact_{good}" not in mirror.effects

    heat, fatigue, contact, pending = (f"sol_obs_{field}_{good}"
                                      for field in ("x", "f", "mkt_contact", "mkt_pending"))
    owner = Scope()
    source = Scope(location=Scope(owner=owner))
    cold = Scope(location=Scope(owner=owner))
    missing_center = Scope()
    source.links["location"].variables[contact] = 20
    cold.links["location"].variables[contact] = 19.99999
    valid = [Scope(location=Scope(owner=owner)) for _ in range(4)]
    blocked = [Scope(location=Scope(owner=owner)) for _ in range(4)]
    blocked[0].links["location"].variables[fatigue] = 100
    unowned = Scope(location=Scope())

    def trade(destination, capacity):
        return Scope(to_market=destination, trade_capacity=capacity, goods=f"goods:{good}")

    capacities = (1, 3, 6, 8)
    source.links["every_export"] = [
        *(trade(market, capacity) for market, capacity in zip(valid, capacities)),
        trade(source, 8), trade(blocked[0], 8), trade(blocked[1], 0), trade(blocked[2], -1),
        trade(unowned, 8), trade(missing_center, 8), trade(None, 8),
    ]
    cold.links["every_export"] = [trade(blocked[3], 8)]
    missing_center.links["every_export"] = [trade(blocked[3], 8)]
    world = Scope(every_market_in_world=[source, cold, missing_center])

    mirror.effect(effect, world)

    center = valid[0].links["location"]
    affinity = mirror.resolve(f"sol_obs_remote_affinity_{good}", center, None)
    denominator = mirror.resolve(f"sol_obs_denominator_{good}", center, None)
    efforts = [capacity * rate * affinity / denominator for capacity in capacities]
    assert mirror.random_chances == pytest.approx([min(100, 100 * e / (1 + .5 * e)) for e in efforts])
    assert mirror.lists[f"sol_obs_active_{good}"] == [market.links["location"] for market in valid]
    for market in valid:
        assert market.links["location"].variables == {heat: dose, pending: receipt}
    for market in (source, cold, unowned, *blocked):
        assert {heat, pending}.isdisjoint(market.links["location"].variables)
    assert not mirror.local


@pytest.mark.parametrize("good,receipt", [("coffee", .25), ("tea", .75), ("tobacco", 2)])
def test_export_sources_follow_current_production_and_obsessed_market_owners(good, receipt):
    mirror = Mirror()
    effect = f"sol_obs_export_contact_{good}"
    pending = f"sol_obs_mkt_pending_{good}"
    outcome = f"sol_obs_outcome_{good}"
    producer = Scope(location=Scope(owner=Scope()), is_produced_in_market=f"goods:{good}")
    origin_market = Scope(location=Scope(owner=Scope()))
    hub = Scope(location=Scope(owner=Scope()))
    owner = hub.links["location"].links["owner"]
    sources = [producer, origin_market, hub]
    world = Scope(every_market_in_world=sources)

    def contact():
        destinations = [Scope(location=Scope(owner=Scope())) for _ in sources]
        for source, destination in zip(sources, destinations):
            source.links["every_export"] = [Scope(to_market=destination, trade_capacity=8, goods=f"goods:{good}")]
        mirror.effect(effect, world)
        return tuple(market.links["location"].variables.get(pending, 0) for market in destinations)

    if good == "coffee":
        assert contact() == (0, 0, 0)
        owner.variables[outcome] = 1
        assert contact() == (0, 0, .25)
        del owner.variables[outcome]
        mirror.globals["sol_obs_coffee_origin_loc"] = Scope(market=origin_market)
        assert contact() == (.25, 0, 0)
    owner.variables[outcome] = 1
    assert contact() == (receipt, 0, receipt)

    if good == "coffee":
        del mirror.globals["sol_obs_coffee_origin_loc"]
        mirror.globals["sol_obs_coffee_origin_done"] = 1
    for rejected_or_traditional in (-1, 0):
        owner.variables[outcome] = rejected_or_traditional
        assert contact() == (receipt, 0, 0)
    del producer.links["is_produced_in_market"]
    assert contact() == (0, 0, 0)


@pytest.mark.parametrize("good,rate,dose,receipt", [
    ("coffee", .035, 1.0, .25),
    ("tea", .060, 1.5, .75),
    ("tobacco", .75, 5.0, 2.0),
])
def test_only_same_good_routes_roll_and_multiple_direct_hits_accumulate(good, rate, dose, receipt):
    mirror = Mirror()
    center = Scope(owner=Scope())
    destination = Scope(location=center)
    contact, pending = (f"sol_obs_mkt_{field}_{good}" for field in ("contact", "pending"))

    def trade(capacity, goods):
        return Scope(to_market=destination, trade_capacity=capacity, goods=f"goods:{goods}")

    sources = [Scope(location=Scope(owner=Scope()), every_export=exports) for exports in (
        [trade(1, "beer"), trade(8, "wine")],
        [trade(8, "wine"), trade(8, "beer")],
        [trade(8, "beer"), trade(8, good), trade(8, good)],
    )]
    for source in sources:
        source.links["location"].variables[contact] = 20
    world = Scope(every_market_in_world=sources)
    affinity = mirror.resolve(f"sol_obs_remote_affinity_{good}", center, None)
    denominator = mirror.resolve(f"sol_obs_denominator_{good}", center, None)

    def chance(capacity, rate):
        effort = capacity * rate * affinity / denominator
        return min(100, 100 * effort / (1 + .5 * effort))

    expected = [chance(8, rate)] * 2
    for quarter in (1, 2):
        mirror.random_chances.clear()
        mirror.effect(f"sol_obs_export_contact_{good}", world)
        assert mirror.random_chances == pytest.approx(expected)
        assert center.variables[pending] == pytest.approx(quarter * 2 * receipt)
        assert center.variables[f"sol_obs_x_{good}"] == pytest.approx(quarter * 2 * dose)
        assert mirror.lists == {f"sol_obs_active_{good}": [center]}
        assert not mirror.local
    assert "spill" not in repr(mirror.effects[f"sol_obs_export_contact_{good}"])
    assert "pair_seen" not in repr(mirror.effects[f"sol_obs_export_contact_{good}"])


@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("year", [1599, 1600])
def test_export_contact_tea_destination_guard(good, year):
    mirror = Mirror()
    mirror.globals["sol_obs_tea_fb_nl_done"] = 1  # Isolate exports from the 1600 fallback.
    regions = ("western_europe", "eastern_europe", "middle_east", "east_asia")
    centers = [Scope(owner=Scope(), sub_continent=f"sub_continent:{region}", current_year=year)
               for region in regions]
    source_center = Scope(owner=Scope())
    source_center.variables[f"sol_obs_mkt_contact_{good}"] = 20
    source = Scope(location=source_center, every_export=[
        Scope(to_market=Scope(location=center), trade_capacity=8, goods=f"goods:{good}") for center in centers
    ])
    mirror.effect(f"sol_obs_export_contact_{good}", Scope(every_market_in_world=[source], current_year=year))
    allowed = centers[3:] if good == "tea" and year < 1600 else centers
    assert len(mirror.random_chances) == len(allowed)
    assert mirror.lists[f"sol_obs_active_{good}"] == allowed


def bootstrap_market(**center_links):
    center = Scope(**center_links)
    market = Scope(location=center)
    center.links["market"] = market
    return market, center


@pytest.mark.parametrize("recipient_block", (None, "marker", "trade", "contact", "demand", "center"))
def test_tobacco_atlantic_uses_old_world_capital_market_once(recipient_block):
    mirror = Mirror()
    demand = "demand:sol_obs_tobacco_bootstrap"
    mother_market, mother_center = bootstrap_market()
    own_market, own_center = bootstrap_market()
    old_world = Scope(capital=Scope(continent="continent:europe", market=mother_market))
    owner = Scope(capital=Scope(continent="continent:africa", market=own_market),
                  is_subject="yes", overlord=old_world)
    colony = Scope(capital=Scope(continent="continent:america"), is_subject="yes", overlord=old_world)
    independent = Scope(capital=Scope(continent="continent:america"), is_subject="no", overlord=old_world)
    ignored_market, ignored_center = bootstrap_market()
    ignored_owner = Scope(capital=Scope(continent="continent:asia", market=ignored_market))
    producing = Scope(location=Scope(continent="continent:america"), is_produced_in_market="goods:tobacco",
                      every_location_in_market=[
                          Scope(raw_material="goods:tobacco", owner=owner),
                          Scope(raw_material="goods:tobacco", owner=colony),
                          Scope(raw_material="goods:tobacco", owner=colony),
                          Scope(raw_material="goods:tobacco", owner=independent),
                          Scope(raw_material="goods:tea", owner=ignored_owner),
                          Scope(raw_material="goods:tobacco"),
                      ])
    abroad = Scope(location=Scope(continent="continent:asia"), is_produced_in_market="goods:tobacco",
                   every_location_in_market=[Scope(raw_material="goods:tobacco", owner=ignored_owner)])
    if recipient_block == "marker":
        mother_center.variables["sol_obs_tob_boot"] = 1
    elif recipient_block == "trade":
        mother_market.links["is_traded_in_market"] = "goods:tobacco"
    elif recipient_block == "contact":
        mother_center.variables["sol_obs_mkt_contact_tobacco"] = 20
    elif recipient_block == "demand":
        mother_market.temporary_demands[demand] = 17
    elif recipient_block == "center":
        del mother_market.links["location"]

    world = Scope(current_year=1519, every_market_in_world=[producing, abroad])
    mirror.effect("sol_obs_tobacco_bootstrap_check", world)
    assert not own_market.temporary_demands and not own_center.variables
    world.links["current_year"] = 1520
    mirror.effect("sol_obs_tobacco_bootstrap_check", world)
    assert own_market.temporary_demands == {demand: 240}
    assert own_center.variables == {"sol_obs_tob_boot": 1}
    if recipient_block is None:
        assert mother_market.temporary_demands == {demand: 240}
        assert mother_center.variables == {"sol_obs_tob_boot": 1}
    else:
        assert mother_market.temporary_demands == ({demand: 17} if recipient_block == "demand" else {})
    assert not ignored_center.variables and not ignored_market.temporary_demands
    own_market.temporary_demands.clear()
    world.links["current_year"] = 1541
    mirror.effect("sol_obs_tobacco_bootstrap_check", world)
    assert not own_market.temporary_demands


def test_tobacco_east_asia_skips_warm_region_prefers_trade_and_retries_missing_hub():
    mirror = Mirror()
    demand = "demand:sol_obs_tobacco_bootstrap"
    warm = Scope()
    warm.variables["sol_obs_x_tobacco"] = 20
    china_region = Scope(every_location_in_region=[warm])
    japan_region = Scope()
    mirror.named_scopes.update({
        "region:south_china_region": china_region,
        "region:japan_region": japan_region,
    })
    south_china, sc = bootstrap_market(region=china_region, is_coastal="yes")
    cold_japan, cold = bootstrap_market(region=japan_region, is_coastal="yes")
    trade_japan, trade = bootstrap_market(region=japan_region, is_coastal="yes")
    inland, _ = bootstrap_market(region=japan_region, is_coastal="no")
    hot_japan, hot = bootstrap_market(region=japan_region, is_coastal="yes")
    hot.variables["sol_obs_mkt_contact_tobacco"] = 20
    already_trading, _ = bootstrap_market(region=japan_region, is_coastal="yes")
    already_trading.links["is_traded_in_market"] = "goods:tobacco"
    trade_japan.links["any_import"] = [Scope(from_market=south_china, trade_capacity=1)]
    world = Scope(current_year=1600, every_market_in_world=[south_china, inland, hot_japan, already_trading])
    check = "sol_obs_tobacco_bootstrap_check"
    mirror.effect(check, world)
    assert "sol_obs_tob_ea_sc_done" not in mirror.globals
    mirror.globals["sol_obs_tobacco_old_world_reached"] = 1
    mirror.effect(check, world)
    assert mirror.globals["sol_obs_tob_ea_sc_done"] == 1
    assert "sol_obs_tob_ea_jp_done" not in mirror.globals
    assert "sol_obs_tob_ea_boot_done" not in mirror.globals
    assert not sc.variables
    world.links["every_market_in_world"] += [cold_japan, trade_japan]
    mirror.effect(check, world)
    assert mirror.globals["sol_obs_tob_ea_jp_done"] == mirror.globals["sol_obs_tob_ea_boot_done"] == 1
    assert trade.variables == {"sol_obs_tob_boot": 1}
    assert trade_japan.temporary_demands == {demand: 240}
    assert not cold.variables
    trade_japan.temporary_demands.clear()
    mirror.effect(check, world)
    assert not trade_japan.temporary_demands and not cold_japan.temporary_demands


def test_tobacco_east_asia_can_bootstrap_exactly_one_cold_hub_per_region_without_trade():
    mirror = Mirror()
    mirror.globals["sol_obs_tobacco_old_world_reached"] = 1
    markets = []
    for key in ("region:south_china_region", "region:japan_region"):
        mirror.named_scopes[key] = region = Scope()
        markets.extend(bootstrap_market(region=region, is_coastal="yes")[0] for _ in range(2))
    world = Scope(current_year=1600, every_market_in_world=markets)
    mirror.effect("sol_obs_tobacco_bootstrap_check", world)
    assert [market.temporary_demands for market in markets] == [
        {"demand:sol_obs_tobacco_bootstrap": 240}, {}, {"demand:sol_obs_tobacco_bootstrap": 240}, {},
    ]
    assert mirror.globals["sol_obs_tob_ea_boot_done"] == 1


def test_tobacco_bootstrap_marker_moves_with_market_center():
    mirror = Mirror()
    market, old_center = bootstrap_market()
    other, new_center = bootstrap_market()
    mirror.global_maps["sol_obs_mkt_center"] = {market: old_center, other: new_center}
    mirror.effect("sol_obs_tobacco_bootstrap_market", market)
    market.links["location"], other.links["location"] = new_center, old_center
    mirror.effect("sol_obs_sync_centers", Scope(every_market_in_world=[market, other]))
    assert new_center.variables == {"sol_obs_tob_boot": 1}
    assert not old_center.variables
    assert mirror.global_maps["sol_obs_mkt_center"] == {market: new_center, other: old_center}


@pytest.mark.parametrize("year,last,flag,geo,preferred", [
    (1600, 1640, "nl", ("area:holland_area", "area:brabant_area", "area:flanders_area"),
     ("amsterdam", "antwerp", "bruges")),
    (1645, 1685, "gb", ("region:great_britain_region",), ("london",)),
])
@pytest.mark.parametrize("case", ("warm", "preferred", "preferred_fallback", "coastal", "unavailable"))
def test_tea_fallback_repeats_until_regional_ignition_or_window_end(year, last, flag, geo, preferred, case):
    mirror = Mirror(fixed_point=True)
    owner = Scope()
    owner.variables.update(sol_obs_mult_cached_tea=1, sol_obs_cap_x_tea=100,
                           sol_obs_fscale_tea=1, sol_obs_sub_tea=0)
    market, center = bootstrap_market(owner=owner)
    preferred_nodes = [Scope(owner=owner, market=market) for _ in preferred]
    nodes = [Scope(owner=owner, market=market, is_coastal="no"),
             Scope(owner=owner, market=market, is_coastal="yes")]
    market.links["market_location_count"] = 1 + len(nodes) + len(preferred_nodes)
    for port, node in zip(preferred, preferred_nodes):
        mirror.named_scopes[f"location:{port}"] = node
    for division in geo:
        kind = division.split(":")[0]
        mirror.named_scopes[division] = Scope(**{f"every_location_in_{kind}": []})
    mirror.named_scopes[geo[-1]].links[f"every_location_in_{kind}"] = nodes + preferred_nodes
    marker = f"sol_obs_tea_fb_{flag}_done"
    heat = "sol_obs_x_tea"
    pending = "sol_obs_mkt_pending_tea"
    if case == "warm":
        nodes[0].variables[heat] = 20
    elif case == "preferred_fallback":
        del preferred_nodes[0].links["owner"]
    elif case in ("coastal", "unavailable"):
        for node in preferred_nodes:
            node.variables["sol_obs_f_tea"] = 100
        if case == "unavailable":
            del nodes[1].links["owner"]
    world = Scope(current_year=year - 1)
    mirror.effect("sol_obs_export_contact_tea", world)
    world.links["current_year"] = last
    mirror.effect("sol_obs_export_contact_tea", world)
    assert marker not in mirror.globals and pending not in center.variables
    world.links["current_year"] = year
    if case == "unavailable":
        mirror.effect("sol_obs_export_contact_tea", world)
        assert marker not in mirror.globals and pending not in center.variables
        nodes[1].links["owner"] = owner
    if case == "warm":
        mirror.effect("sol_obs_export_contact_tea", world)
        assert mirror.globals[marker] == 1
        nodes[0].variables.pop(heat)
        mirror.effect("sol_obs_export_contact_tea", world)
        assert pending not in center.variables
    else:
        if case == "preferred":
            target = preferred_nodes[0]
        elif case == "preferred_fallback" and len(preferred_nodes) > 1:
            target = preferred_nodes[1]
        else:
            target = nodes[1]
        pre_service_heat = []
        for quarter in range(20):
            world.links["current_year"] = year + quarter // 4
            mirror.effect("sol_obs_update_market_tea", center, market)
            before = target.variables.get(heat, 0)
            mirror.effect("sol_obs_export_contact_tea", world)
            assert marker not in mirror.globals
            assert center.variables[pending] == 2.0
            pre_service_heat.append(target.variables[heat])
            assert pre_service_heat[-1] == pytest.approx(before + 1.2)
            mirror.effect("sol_obs_service_tea", world)
            if target.variables.get(heat, 0) >= 20:
                break
        assert pre_service_heat[0] == 1.2
        assert len(pre_service_heat) > 1 and max(pre_service_heat) > 6
        assert target.variables[heat] >= 20
        world.links["current_year"] = year + (quarter + 1) // 4
        mirror.effect("sol_obs_update_market_tea", center, market)
        ignited = target.variables[heat]
        mirror.effect("sol_obs_export_contact_tea", world)
        assert mirror.globals[marker] == 1
        assert target.variables[heat] == ignited and center.variables[pending] == 0
        target.variables.pop(heat)
        world.links["current_year"] = year + (quarter + 2) // 4
        mirror.effect("sol_obs_export_contact_tea", world)
        assert heat not in target.variables and center.variables[pending] == 0
    assert not mirror.local and "sol_obs_tea_fb_candidates" not in mirror.lists


def test_economy_map_mode_columns():
    path = trial.TRIAL / "in_game/gfx/map/map_modes/SOL_obs_map_modes.txt"
    source = path.read_text(encoding="utf-8-sig")
    modes = re.split(r"^(sol_obs_\w+)\s*=\s*\{", source, flags=re.M)
    assert modes[1::2] == [f"sol_obs_{good}" for good in trial.GOODS]
    for mode in modes[2::2]:
        assert re.findall(r"^\s*category\s*=\s*(\w+)\s*$", mode, re.M) == ["economy"]
        index, = map(int, re.findall(r"^\s*index\s*=\s*(\d+)\s*$", mode, re.M))
        assert index in (0, 1, 2, 3)
        assert index == 3


@pytest.mark.parametrize("good", trial.GOODS)
def test_heat_map_uses_vanilla_peak_and_stone_grey_baseline(good):
    maps = definitions("in_game/gfx/map/map_modes/SOL_obs_map_modes.txt")
    mode = maps[f"sol_obs_{good}"]
    primary = next(body for key, _, body in mode if key == "map_color")
    assert primary == parse(f"""
        if = {{
            limit = {{ is_land = yes has_owner = yes has_variable = sol_obs_x_{good} }}
            lerp = {{
                min_color = rgb {{ 156 154 148 }}
                max_color = goods_{good}
                factor = {{ value = sol_obs_x_{good} multiply = 0.01 }}
            }}
        }}
        else_if = {{
            limit = {{ is_land = yes has_owner = yes }}
            value = rgb {{ 156 154 148 }}
        }}
        else = {{ value = define:NMapColors|DEFAULT_COLOR }}
    """)
    legends = tuple(node for node in mode if node[0] == "legend_key")
    assert legends == parse(f"""
        legend_key = {{ desc = "SOL_OBS_MAP_{good.upper()}_HIGH" color = goods_{good} }}
        legend_key = {{ desc = "SOL_OBS_MAP_ZERO" color = rgb {{ 156 154 148 }} }}
        legend_key = {{
            desc = "SOL_OBS_MAP_LEGEND_OBSESSION"
            color = rgb {{ 235 190 65 }}
            require_color_on_map = yes
        }}
        legend_key = {{
            desc = "SOL_OBS_MAP_LEGEND_REJECTION"
            color = rgb {{ 196 58 58 }}
            require_color_on_map = yes
        }}
    """)


@pytest.mark.parametrize("good", trial.GOODS)
def test_heat_map_stripes_only_owned_land_with_obsession_or_rejection(good):
    maps = definitions("in_game/gfx/map/map_modes/SOL_obs_map_modes.txt")
    stripes = next(body for key, _, body in maps[f"sol_obs_{good}"] if key == "secondary_map_color")
    outcome = f"sol_obs_outcome_{good}"
    # These are the only color-producing branches. Tradition, an unset outcome,
    # water and unowned locations match neither.
    assert stripes == parse(f"""
        if = {{
            limit = {{ is_land = yes has_owner = yes }}
            if = {{
                limit = {{ owner ?= {{ has_variable = {outcome} var:{outcome} = 1 }} }}
                value = rgb {{ 235 190 65 }}
            }}
            else_if = {{
                limit = {{ owner ?= {{ has_variable = {outcome} var:{outcome} = -1 }} }}
                value = rgb {{ 196 58 58 }}
            }}
        }}
    """)


@pytest.mark.parametrize("target", ("stable", "sol_obsession_trial"))
@pytest.mark.parametrize("lang,obsession,rejection", [
    ("english", "Obsession (Striped)", "Rejection (Striped)"),
    ("simp_chinese", "痴迷（条纹）", "排斥（条纹）"),
])
def test_outcome_stripe_legends_are_localized(target, lang, obsession, rejection):
    path = trial.ROOT / "src" / target / f"main_menu/localization/{lang}/SOL_obs_l_{lang}.yml"
    content = path.read_bytes()
    assert content.startswith(codecs.BOM_UTF8)
    lines = content.decode("utf-8-sig").splitlines()
    assert f' SOL_OBS_MAP_LEGEND_OBSESSION: "{obsession}"' in lines
    assert f' SOL_OBS_MAP_LEGEND_REJECTION: "{rejection}"' in lines


def test_location_owner_comparisons_are_guarded():
    def check_block(statements, path):
        has_owner = False
        for key, op, rhs in statements:
            if key == "has_owner" and op == "=" and rhs == "yes":
                has_owner = True
            if key == "owner" and isinstance(rhs, str) and op in ("=", "!="):
                assert has_owner, path
            if isinstance(rhs, tuple):
                check_block(rhs, (*path, key))

    for path in (f"{COMMON}/scripted_effects/SOL_obs_effects.txt",
                 f"{COMMON}/scripted_effects/Z_SOL_obs_p0_probe.txt",
                 f"{COMMON}/scripted_triggers/SOL_obs_triggers.txt"):
        for name, body in definitions(path).items():
            check_block(body, (name,))


@pytest.mark.parametrize("good", trial.GOODS)
def test_service_retires_after_iteration_and_preserves_reignited_members(good):
    mirror = Mirror()
    service_node = mirror.effects[f"sol_obs_service_node_{good}"]
    assert "'remove_list_global_variable'" not in repr(service_node)

    heat, active = f"sol_obs_x_{good}", f"sol_obs_active_{good}"
    owner = Scope()
    owner.variables.update({f"sol_obs_hot{threshold}_{good}": 3 for threshold in (20, 45)})
    retired, reignited, sender, tail = (Scope(owner=owner) for _ in range(4))
    stale = Scope()
    for node in (retired, reignited, sender, stale):
        node.variables[heat] = 55
    spread_done = f"sol_obs_spread_done_{good}"
    for node in (retired, reignited, stale):
        node.variables[spread_done] = 1
    retired.variables["retire_for_test"] = reignited.variables["retire_for_test"] = 1
    sender.links["every_neighbor_location"] = [reignited, tail]
    mirror.lists[active] = [retired, reignited, stale, sender]
    substep = "tobacco" if good == "tobacco" else "capped"
    mirror.effects[f"sol_obs_node_substep_{substep}"] = parse("""
        if = {
            limit = { has_variable = retire_for_test }
            set_local_variable = { name = sol_obs_x value = 0 }
        }
    """)

    mirror.effect(f"sol_obs_service_{good}", Scope())

    assert heat not in retired.variables and heat not in stale.variables
    assert all(spread_done not in node.variables for node in (retired, reignited, stale))
    assert float(trial.EPS) <= reignited.variables[heat] < 20
    assert tail.variables[heat] == reignited.variables[heat]
    assert sender.variables[heat] == pytest.approx(55)
    assert owner.variables[f"sol_obs_hot20_{good}"] == owner.variables[f"sol_obs_hot45_{good}"] == 1
    assert mirror.lists == {active: [reignited, sender, tail]}
    assert not mirror.local


@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("deferred", (False, True))
def test_heat_commit_updates_only_crossed_thresholds(monkeypatch, good, deferred):
    mirror = Mirror(fixed_point=True)
    effect = trial.obs(f"commit_heat_{'deferred_' if deferred else ''}{good}")
    heat, active, retire = (trial.obs(f"{field}_{good}") for field in ("x", "active", "retire"))
    counts = [trial.obs(f"hot{threshold}_{good}") for threshold in (20, 45)]
    owner_visits = []
    resolve = mirror.resolve

    def record_owner(token, scope, prev):
        if token == "owner":
            owner_visits.append(scope)
        return resolve(token, scope, prev)

    monkeypatch.setattr(mirror, "resolve", record_owner)
    for old_heat, new_heat, crossed in (
        (None, "0.00499", (0, 0)),
        (None, "0.005", (0, 0)),
        ("0.005", "0.00499", (0, 0)),
        ("19.99999", "20", (1, 0)),
        ("20", "44.99999", (0, 0)),
        ("44.99999", "45", (0, 1)),
        ("45", "44.99999", (0, -1)),
        ("20", "19.99999", (-1, 0)),
        ("19.99999", "45", (1, 1)),
        ("45", "0", (-1, -1)),
    ):
        owner = Scope()
        owner.variables.update(dict.fromkeys(counts, 2))
        node = Scope(owner=owner)
        spread_done = trial.obs(f"spread_done_{good}")
        if old_heat is not None:
            node.variables[heat] = float(old_heat)
            node.variables[spread_done] = 1
        mirror.lists = {active: [node] if old_heat is not None else []}
        owner_visits.clear()
        arguments = f"heat = {new_heat}" + (f" old_heat = {old_heat or 0}" if deferred else "")
        mirror.run(parse(f"{effect} = {{ {arguments} }}"), node, None)

        assert [owner.variables[count] for count in counts] == [2 + change for change in crossed]
        assert len(owner_visits) == sum(map(abs, crossed))
        if Decimal(new_heat) < Decimal(trial.EPS):
            assert heat not in node.variables and spread_done not in node.variables
            assert (node in mirror.lists.get(retire, [])) == (deferred and old_heat is not None)
            assert (node in mirror.lists[active]) == (deferred and old_heat is not None)
        else:
            assert node.variables[heat] == float(new_heat)
            assert (spread_done in node.variables) == (old_heat is not None)
        assert not mirror.local


@pytest.mark.parametrize("continent,old_world", [
    ("europe", True), ("asia", True), ("africa", True),
    ("north_america", False), ("south_america", False),
])
def test_tobacco_service_records_old_world_reach_at_committed_heat_threshold(continent, old_world):
    mirror = Mirror()
    node = Scope(owner=Scope(), continent=f"continent:{continent}")
    heat = "sol_obs_x_tobacco"
    reached = "sol_obs_tobacco_old_world_reached"
    clocks = {"sol_obs_sit_quiet_months_tobacco": 24, "sol_obs_sit_age_tobacco": 240}
    for old_heat, new_heat in ((20, 19.99999), (19, 20)):
        node.variables[heat] = old_heat
        mirror.effects["sol_obs_node_substep_tobacco"] = parse(f"""
            set_local_variable = {{ name = sol_obs_x value = {new_heat} }}
        """)
        mirror.effect("sol_obs_service_node_tobacco", node)
        assert node.variables[heat] == new_heat
        assert mirror.globals.get(reached) == (1 if old_world and new_heat >= 20 else None)
        assert clocks.keys().isdisjoint(mirror.globals)

    mirror.globals[reached] = 2
    mirror.globals.update(clocks)
    mirror.effect("sol_obs_service_node_tobacco", node)
    assert mirror.globals[reached] == 2
    assert {name: mirror.globals[name] for name in clocks} == clocks


def test_reset_clears_cycle_origin_milestones_and_caches():
    mirror = Mirror()
    owner = Scope()
    node = Scope(owner=owner)
    world = Scope(every_country=[owner])
    mirror.globals.update(sol_obs_cycle=2, sol_obs_coffee_origin_done=1, sol_obs_tobacco_old_world_reached=1)
    flags = ["sol_obs_tea_fb_nl_done", "sol_obs_tea_fb_gb_done", "sol_obs_tob_ea_sc_done",
             "sol_obs_tob_ea_jp_done", "sol_obs_tob_ea_boot_done"]
    mirror.globals.update(dict.fromkeys(flags, 1))
    for good in trial.GOODS:
        mirror.lists[f"sol_obs_active_{good}"] = [node]
        node.variables.update({f"sol_obs_x_{good}": 45, f"sol_obs_spread_done_{good}": 1})
        owner.variables.update({f"sol_obs_{field}_{good}": 1
                                for field in ("mult_cached", "hot20", "hot45", "owns_hot_mkt")})
        if good in trial.DRINKS:
            owner.variables[f"sol_obs_cap_x_{good}"] = 100
    for _ in range(2):
        mirror.effect("sol_obs_reset", world)
        assert "sol_obs_cycle" not in mirror.globals
        assert "sol_obs_coffee_origin_done" not in mirror.globals
        assert "sol_obs_tobacco_old_world_reached" not in mirror.globals
        assert not set(flags) & mirror.globals.keys()
        assert not node.variables and not owner.variables and not mirror.lists


@pytest.mark.parametrize("old_save", (False, True))
def test_month_step_staggers_good_phases_and_preserves_monthly_work(monkeypatch, old_save):
    mirror = Mirror()
    country = Scope(num_locations=100)
    market = Scope(location=Scope())
    world = Scope(every_country=[country], every_market_in_world=[market])
    start = 338 if old_save else 0
    country.variables["sol_obs_tea_pivot_done"] = 1  # Trace the quarterly phases with a settled pivot.
    mirror.globals["sol_obs_month"] = start
    if not old_save:
        mirror.globals["sol_obs_cycle"] = 0
    for good in trial.GOODS:
        country.variables[f"sol_obs_hot20_{good}"] = 20
        country.variables[f"sol_obs_wave_seen_{good}"] = 1
        mirror.globals[f"sol_obs_world_hot20_{good}"] = 99
    phases = ("update_country", "update_market", "export_contact", "service")
    trace = []
    original = mirror.effect

    def trace_effect(name, scope, prev=None):
        symbol = name.removeprefix(trial.PREFIX)
        if symbol == "month_step":
            return original(name, scope, prev)
        trace.append((symbol, mirror.globals["sol_obs_month"]))
        if symbol.startswith("update_country_"):
            original(name, scope, prev)
        if symbol.startswith("service_"):
            assert f"sol_obs_mult_cached_{symbol.removeprefix('service_')}" in country.variables

    monkeypatch.setattr(mirror, "effect", trace_effect)
    totals = dict.fromkeys(trial.GOODS, 99)
    months = dict.fromkeys(trial.GOODS, 0)
    for offset, good in enumerate((*trial.GOODS, "coffee"), 1):
        # January can fall on a non-coffee pass.
        world.links["current_month"] = 1 if offset == 2 else 2
        expected = ["sync_centers", *(f"{phase}_{good}" for phase in phases)]
        if good == "coffee":
            expected.insert(3, "coffee_origin")
        if offset == 2:
            expected.extend(("tobacco_bootstrap_check", "annual_telemetry"))
        trace.clear()
        mirror.effect("sol_obs_month_step", world)
        assert trace == [(phase, start + offset) for phase in expected]
        assert mirror.globals["sol_obs_cycle"] == offset % 3
        assert mirror.globals["sol_obs_month"] == start + offset
        totals[good] = 20
        months[good] += 3
        for checked in trial.GOODS:
            assert mirror.globals[f"sol_obs_world_hot20_{checked}"] == totals[checked]
            assert country.variables.get(f"sol_obs_wave_months_{checked}", 0) == months[checked]


def test_coffee_origin_uses_quarterly_dose():
    mirror = Mirror(fixed_point=True)
    origin = Scope(raw_material="goods:coffee", owner=Scope(religion=Scope(group="religion_group:muslim")))
    mirror.globals.update(sol_obs_coffee_origin_loc=origin, sol_obs_coffee_origin_month=100, sol_obs_month=103)
    mirror.effect("sol_obs_coffee_origin", Scope())
    assert origin.variables["sol_obs_x_coffee"] == 4.8
    assert not mirror.local


def test_neighbor_heat_uses_direct_variable_access():
    source = (trial.TRIAL / f"{COMMON}/scripted_effects/SOL_obs_effects.txt").read_text(encoding="utf-8-sig")
    assert "sol_obs_senders_" not in source
    effects = definitions(f"{COMMON}/scripted_effects/SOL_obs_effects.txt")
    for good in trial.GOODS:
        adjacency_limit = (
            ("local_var:sol_obs_node_old", "<", "20"),
            ("local_var:sol_obs_f", "<", "100"),
            ("any_neighbor_location", "=", (
                ("has_owner", "=", "yes"),
                ("has_variable", "=", f"sol_obs_x_{good}"),
                (f"var:sol_obs_x_{good}", ">=", "20"),
            )),
        )
        service = effects[f"sol_obs_service_node_{good}"][0][2]
        assert "is_target_in_local_variable_list" not in repr(service)
        limits = [body[0][2] for key, _, body in service if key == "if"]
        assert adjacency_limit in limits


@pytest.mark.parametrize("heat,fatigue,scan", ((19, 99, True), (20, 99, False), (19, 100, False)))
def test_adjacency_scan_only_visits_cold_receivers(monkeypatch, heat, fatigue, scan):
    mirror = Mirror(fixed_point=True)
    owner = Scope()
    source = Scope(owner=owner)
    source.variables["sol_obs_x_tobacco"] = 20
    node = Scope(owner=owner, any_neighbor_location=[source])
    node.variables.update(sol_obs_x_tobacco=heat, sol_obs_f_tobacco=fatigue)
    mirror.effects["sol_obs_node_substep_tobacco"] = ()
    original = mirror.condition
    scans = []

    def record(condition, scope, prev):
        if condition[0] == "any_neighbor_location":
            scans.append(scope)
        return original(condition, scope, prev)

    monkeypatch.setattr(mirror, "condition", record)
    mirror.effect("sol_obs_service_node_tobacco", node)
    assert scans == ([node] if scan else [])
    affinity = mirror.resolve("sol_obs_affinity_tobacco", node, None)
    assert node.variables["sol_obs_x_tobacco"] == pytest.approx(heat + (.36408 * affinity if scan else 0))


@pytest.mark.parametrize("good", trial.GOODS)
def test_frontier_marks_first_empty_pass_and_never_rescans(good):
    mirror = Mirror(fixed_point=True)
    heat, fatigue, active, done = (f"sol_obs_{field}_{good}" for field in ("x", "f", "active", "spread_done"))
    cached = Scope()
    cached.variables[f"sol_obs_mult_cached_{good}"] = 2
    if good in trial.DRINKS:
        cached.variables.update({f"sol_obs_cap_x_{good}": 100, f"sol_obs_fscale_{good}": 1,
                                 f"sol_obs_sub_{good}": 0})
    source, uncached_neighbor, exhausted = (Scope(owner=Scope()) for _ in range(3))
    cached_neighbor = Scope(owner=cached)
    source.links["every_neighbor_location"] = [cached_neighbor, uncached_neighbor, exhausted]
    source.variables[heat] = 20
    exhausted.variables[fatigue] = 100
    mirror.lists[active] = [source]
    mirror.effects["sol_obs_node_substep_capped"] = mirror.effects["sol_obs_node_substep_tobacco"] = ()

    mirror.effect(f"sol_obs_service_{good}", Scope())
    assert done not in source.variables
    affinity = mirror.resolve(f"sol_obs_affinity_{good}", uncached_neighbor, None)
    assert uncached_neighbor.variables[heat] == mirror.arithmetic("multiply", .36408, affinity)
    assert cached_neighbor.variables[heat] == mirror.arithmetic("multiply", uncached_neighbor.variables[heat], 2)
    assert mirror.lists[active] == [source, cached_neighbor, uncached_neighbor]

    mirror.effect(f"sol_obs_service_{good}", Scope())
    assert source.variables[done] == 1
    exhausted.variables.pop(fatigue)
    mirror.effect(f"sol_obs_service_{good}", Scope())
    assert heat not in exhausted.variables
    assert not mirror.local


def test_drink_barriers_use_guarded_owner_script_values():
    source = (trial.TRIAL / f"{COMMON}/script_values/SOL_obs_values.txt").read_text(encoding="utf-8-sig")
    assert not re.search(r"\bowner\s*=\s*\{\s*add\s*=", source)
    mirror = Mirror()
    owner = Scope()
    node = Scope(owner=owner)
    wine_node = Scope(owner=owner, region="region:italy_region",
                      dominant_religion=Scope(group="religion_group:christian"))
    for good in trial.DRINKS:
        barrier = f"sol_obs_barrier_{good}"
        owner.variables[f"sol_obs_sub_{good}"] = 0.25
        assert mirror.resolve(barrier, Scope(), None) == 0
        assert mirror.resolve(barrier, node, None) == 0.25
        assert mirror.resolve(barrier, wine_node, None) == (.56 if good == "tea" else .25)


def test_p2_identity_logs_use_current_scope():
    effects = Mirror().effects
    coffee_start = effects["sol_obs_coffee_origin"][0][2]
    candidate_selection = coffee_start[-1][2][1][2]
    assert candidate_selection[-2:] == (
        ("debug_log", "=", '"SOL_OBS_COFFEE_ORIGIN;[GetDateString]"'),
        ("debug_log_scopes", "=", "no"),
    )
    for good in trial.DRINKS:
        pivot = effects[f"sol_obs_{good}_trade_pivot"][0][2]
        assert pivot[-2:] == (
            ("debug_log", "=", f'"SOL_OBS_{good.upper()}_PIVOT;[GetDateString]"'),
            ("debug_log_scopes", "=", "no"),
        )


@pytest.mark.parametrize("good", trial.GOODS)
def test_pulse_only_activates_new_heat_at_epsilon(good):
    mirror = Mirror()
    node = Scope(owner=Scope())
    heat, active = f"sol_obs_x_{good}", f"sol_obs_active_{good}"
    _, compute_heat, activate, *_ = mirror.effects[f"sol_obs_pulse_{good}"][0][2]
    assert compute_heat[:2] == ("set_local_variable", "=")
    assert ("name", "=", "sol_obs_new_x") in compute_heat[2]
    assert activate == ("if", "=", (
        ("limit", "=", (
            ("NOT", "=", (("has_variable", "=", heat),)),
            ("local_var:sol_obs_new_x", ">=", trial.EPS),
        )),
        ("add_to_global_variable_list", "=", (("name", "=", active), ("target", "=", "this"))),
    ))

    epsilon = float(trial.EPS)
    mirror.local["sol_obs_dose"] = epsilon / 2
    mirror.effect(f"sol_obs_pulse_{good}", node)
    assert heat not in node.variables
    assert not mirror.lists.get(active)

    mirror.local["sol_obs_dose"] = epsilon
    mirror.effect(f"sol_obs_pulse_{good}", node)
    assert node.variables[heat] == epsilon
    assert mirror.lists[active] == [node]


@pytest.mark.parametrize("z,f,capacity,barrier,gain,scale", [
    (0.000001, .01, 1, 0, 2, 1),
    (.03, .005, 1, .55054, .8 / 1.55054, .4),
    (.06, .01, .3, .2, 1.5 / 1.2, .06),
    (.20, .15, 1, 0, .8, .28),
    (.30, .05, .3, .56, 2 / 1.56, .06),
    (.45, .10, .3, .56, .8 / 1.56, .0168),
    (.65, 1., 1, 0, 2.6, 1),
    (1., 0., .3, 0, 1, 1),
    (.09, 0, None, 0, 1, None),
    (.78, .8, None, 0, 1.3, None),
])
def test_emitted_two_quarterly_substeps(z, f, capacity, barrier, gain, scale):
    mirror = Mirror()
    node = Scope()
    mirror.local.update(sol_obs_x=z * 100, sol_obs_f=f * 100, sol_obs_gain=gain)
    if capacity is None:
        effect = "sol_obs_node_substep_tobacco"
    else:
        effect = "sol_obs_node_substep_capped"
        mirror.local.update(sol_obs_cap_x=capacity * 100, sol_obs_barrier=barrier, sol_obs_fatigue_scale=scale)
    fixed = trial.baseline()["fixed"]
    dt = fixed["local_excitable_h"] * fixed["endogenous_time_scale"] * trial.QUARTER_MONTHS
    reference_z, reference_f = np.array([z]), np.array([f])
    for _ in range(2):
        mirror.effect(effect, node)
        reference_z, reference_f, _ = excitable_substep(
            reference_z, reference_f, h=dt, heps=dt * fixed["local_excitable_eps"],
            T=fixed["local_excitable_T"], A=gain, barrier=barrier, capacity=capacity,
            subthreshold_only_barrier=True, fatigue_scale=scale,
        )
        assert mirror.local["sol_obs_x"] == pytest.approx(reference_z[0] * 100, abs=1e-12, rel=0)
        assert mirror.local["sol_obs_f"] == pytest.approx(reference_f[0] * 100, abs=1e-12, rel=0)


def fixed5(value):
    return value.quantize(Decimal("0.00001"), rounding=ROUND_DOWN)


def fixed_product(*factors):
    product = factors[0]
    for factor in factors[1:]:
        product = fixed5(product * factor)
    return product


def legacy_node_substep(x, f, capacity, barrier, gain, fatigue_scale, threshold, dt, heps):
    """Reference the original capped substep, including truncation after each operation."""
    cap_x = fixed5(capacity * 100)
    cap_term = (1 - fixed5(x / cap_x) if x <= cap_x
                else fixed5((cap_x - x) * Decimal("0.01")))
    dx = fixed_product(x, cap_term, x - threshold, Decimal("0.01"))
    if dx >= 0:
        dx = fixed5(dx * gain)
    dx -= fixed_product(f, x, Decimal("0.01"))
    dx -= fixed_product(min(x, threshold), barrier, Decimal("0.01"))
    next_x = min(100, max(0, x + fixed5(dx * dt)))
    next_f = min(100, max(f, f + fixed_product(max(x - f, 0), fatigue_scale, heps)))
    return Decimal(next_x), Decimal(next_f)


@pytest.mark.parametrize("good,initial,capacity,sub,scale", [
    ("coffee", "9", "1", "0", "1"),
    ("tea", "9", "1", "0", "1"),
    ("tea", "15", ".3", ".2", ".06"),
    ("tobacco", "9", "1", "0", "1"),
])
def test_quarterly_node_ode_tracks_monthly_baseline_for_thirty_years(good, initial, capacity, sub, scale):
    mirror = Mirror(fixed_point=True)
    owner = Scope()
    religion = Scope(group="religion_group:christian")
    node = Scope(owner=owner, dominant_religion=religion)
    heat, fatigue = f"sol_obs_x_{good}", f"sol_obs_f_{good}"
    node.variables[heat] = float(initial)
    x, cap, barrier, base_scale = map(Decimal, (initial, capacity, sub, scale))
    for field, value in (("cap", cap), ("sub", barrier), ("fscale", base_scale)):
        owner.variables[f"sol_obs_{field}_{good}"] = float(value)
    affinity = Decimal(str(mirror.resolve(f"sol_obs_affinity_{good}", node, None)))
    gain = fixed5(affinity / (1 + barrier))
    f = Decimal(0)
    monthly, quarterly = [float(x)], [float(x)]
    for month in range(1, 361):
        fatigue_scale = base_scale
        if good == "coffee":
            faith_norm = fixed5(affinity / 2)
            fatigue_scale = fixed_product(fatigue_scale, faith_norm)
            if x >= 20 and faith_norm < 1:
                fatigue_scale = fixed_product(fatigue_scale, Decimal(".7"))
        for _ in range(2):
            x, f = legacy_node_substep(x, f, cap, barrier, gain, fatigue_scale,
                                       Decimal(6), Decimal(".4"), Decimal(".0007"))
        if x < Decimal(trial.EPS):
            x = Decimal(0)
        monthly.append(float(x))
        if month % 3 == 0:
            mirror.effect(f"sol_obs_service_node_{good}", node)
            quarterly.append(node.variables.get(heat, 0))
    assert max(quarterly) == pytest.approx(max(monthly), abs=1.5)
    assert quarterly[-1] == pytest.approx(monthly[-1], abs=.5)
    assert node.variables.get(fatigue, 0) == pytest.approx(float(f), abs=.5)
    for threshold in (20, 45):
        arrival = next((month for month, value in enumerate(monthly) if value >= threshold), None)
        quarterly_arrival = next((3 * step for step, value in enumerate(quarterly) if value >= threshold), None)
        if arrival is None:
            assert quarterly_arrival is None
        else:
            assert quarterly_arrival == pytest.approx(arrival, abs=6)


@pytest.mark.parametrize("good", trial.GOODS)
def test_node_reads_country_cache_and_evaluates_fatigue_once(monkeypatch, good):
    mirror = Mirror(fixed_point=True)
    country, (node,) = mirror_country([0], [0], incumbent="coffee")
    country.variables["sol_obs_tea_mult_until"] = 20
    mirror.globals["sol_obs_month"] = 19
    mirror.effect(f"sol_obs_update_country_{good}", country)
    key = f"sol_obs_mult_cached_{good}"
    assert country.variables[key] == mirror.resolve(f"sol_obs_mult_{good}", node, None)
    if good in trial.DRINKS:
        for field in ("sub", "fscale"):
            assert country.variables[f"sol_obs_{field}_{good}"] == mirror.resolve(f"sol_obs_{field}_{good}", country, None)
        cap = mirror.resolve(f"sol_obs_cap_{good}", country, None)
        assert country.variables[f"sol_obs_cap_x_{good}"] == cap * 100
        assert cap == (.3 if good == "tea" else 1)

    heat = f"sol_obs_x_{good}"
    fatigue = f"sol_obs_f_{good}"
    fallback = Scope(**node.links)
    fallback.variables[heat] = node.variables[heat] = 9
    resolve = mirror.resolve
    reads = []

    def trace_values(token, scope, prev):
        if token.startswith("sol_obs_") or token.startswith("owner."):
            reads.append(token)
        return resolve(token, scope, prev)

    monkeypatch.setattr(mirror, "resolve", trace_values)
    mirror.effect(f"sol_obs_service_node_{good}", node)
    assert reads.count(fatigue) == 1
    assert f"owner.var:{key}" in reads
    assert f"sol_obs_mult_{good}" not in reads
    if good in trial.DRINKS:
        for field in ("cap_x", "fscale", "sub"):
            assert f"owner.var:sol_obs_{field}_{good}" in reads
        assert f"sol_obs_barrier_{good}" not in reads

    country.variables.pop(key)
    reads.clear()
    mirror.effect(f"sol_obs_service_node_{good}", fallback)
    assert reads.count(fatigue) == 1 and f"sol_obs_mult_{good}" in reads
    assert fallback.variables == node.variables
    assert not mirror.local

    mirror.effect(f"sol_obs_update_country_{good}", country)
    country.links["num_locations"] = 0
    mirror.effect(f"sol_obs_update_country_{good}", country)
    assert key not in country.variables
    assert f"sol_obs_cap_x_{good}" not in country.variables
    assert "sol_obs_incumbent" not in country.variables
    assert "sol_obs_tea_mult_until" not in country.variables


def test_standalone_tea_service_can_precede_calendar_initialization():
    mirror = Mirror(fixed_point=True)
    del mirror.globals["sol_obs_month"]
    node = Scope(owner=Scope())
    node.variables["sol_obs_x_tea"] = 9
    mirror.effect("sol_obs_service_node_tea", node)
    assert node.variables["sol_obs_x_tea"] > 9
    assert not mirror.local


@pytest.mark.parametrize("include_policy", (False, True), ids=("trial", "stable"))
@pytest.mark.parametrize("good,religion,wine,policy,pivot,cap,sub,scale,heat,fatigue", [
    pytest.param("coffee", "muslim", False, None, False, 1, 0, 1, "5.99999", "0.23567", id="muslim-below-cubic"),
    pytest.param("coffee", "muslim", False, 1, False, 1, 0, 1, "19.99999", None, id="muslim-promote"),
    pytest.param("coffee", "muslim", False, 1, True, 1, 0, 1, "19.99999", None, id="coffee-pivot-promote"),
    pytest.param("coffee", "christian", False, 0, False, 1, 0, 1, "20", "0.00001", id="christian-ignore"),
    pytest.param("coffee", "christian", True, -1, False, 1, 0, 1, "6", "0.00001", id="coffee-wine"),
    pytest.param("coffee", "christian", True, 1, False, .3, .2, .06, "30", "1.23567", id="coffee-preempted-at-cap"),
    pytest.param("coffee", "other", False, None, False, .3, .2, .06, "45.00001", "0", id="coffee-above-cap"),
    pytest.param("tea", "buddhist", False, 1, True, 1, 0, 1, "19.99999", None, id="buddhist-pivot-promote"),
    pytest.param("tea", "buddhist", False, -1, True, .3, .2, .06, "29.99999", "4", id="tea-pivot-restrict"),
    pytest.param("tea", "christian", True, None, False, .3, .2, .06, "45.00001", "12", id="tea-wine-preempted"),
    pytest.param("tea", "other", False, 0, False, 1, 0, 1, "6.00001", "0", id="tea-expired-pivot"),
    pytest.param("tobacco", "other", False, None, False, 1, 0, 1, "0.00502", "100", id="tobacco-retire"),
    pytest.param("tobacco", "other", False, None, False, 1, 0, 1, "3.23457", None, id="tobacco-low"),
    pytest.param("tobacco", "other", False, -1, False, 1, 0, 1, "45.12345", "20.98765", id="tobacco-mid"),
    pytest.param("tobacco", "other", False, 1, False, 1, 0, 1, "99.99998", "0.00001", id="tobacco-high"),
    pytest.param("tobacco", "other", False, None, False, 1, 0, 1, "78.98765", "100", id="tobacco-full-fatigue"),
    pytest.param("tobacco", "other", False, 0, False, 1, 0, 1, "100", "99.99999", id="tobacco-near-full-fatigue"),
])
def test_fixed_point_quarterly_node_service_preserves_operator_order(
        monkeypatch, include_policy, good, religion, wine, policy, pivot, cap, sub, scale, heat, fatigue):
    mirror = Mirror(fixed_point=True)
    if include_policy:
        root = trial.ROOT / "src/stable" / COMMON
        for field, path in (("effects", "scripted_effects/SOL_obs_effects.txt"),
                            ("values", "script_values/SOL_obs_values.txt")):
            setattr(mirror, field, {name: body for name, _, body in parse((root / path).read_text(encoding="utf-8-sig"))})
    config = trial.baseline()
    fixed = config["fixed"]
    profile = config["profiles"][good]
    number = lambda value: Decimal(str(value))
    cap, barrier, scale = map(number, (cap, sub, scale))
    heat_key, fatigue_key = trial.obs(f"x_{good}"), trial.obs(f"f_{good}")
    owner = Scope()
    if good in trial.DRINKS:
        owner.variables.update({trial.obs(f"{field}_{good}"): float(value)
                                for field, value in (("cap", cap), ("sub", barrier), ("fscale", scale))})
    if policy is not None:
        owner.variables[trial.obs(f"policy_{good}")] = policy
    mirror.globals["sol_obs_month"] = 20
    owner.variables[f"sol_obs_{good}_mult_until"] = 21 if pivot else 20
    center = Scope()
    net, negative = Decimal("0.34567"), Decimal("-0.23456")
    center.variables.update({trial.obs(f"mkt_{field}_{good}"): float(value)
                             for field, value in (("net", net), ("neg", negative), ("hot", 0), ("hot45", 0))})
    neighbor = Scope(owner=owner)
    neighbor.variables[heat_key] = 20
    node = Scope(owner=owner, dominant_religion=Scope(group=f"religion_group:{religion}"),
                 region=f"region:{config['wine_background']['regions'][0] if wine else 'other'}",
                 market=Scope(location=center), any_neighbor_location=[neighbor])
    node.variables[heat_key] = float(heat)
    if fatigue is not None:
        node.variables[fatigue_key] = float(fatigue)

    x, f = old_x, old_f = Decimal(heat), Decimal(fatigue or "0")
    affinity = number(profile.get("religion_group", {}).get(religion, profile.get("affinity", 1)))
    mult = number(fixed["tea_pivot_multiplier"] if pivot else 1)
    if include_policy:
        mult = fixed_product(mult, {-1: Decimal("0.65"), 1: Decimal("1.35")}.get(policy, 1))
    if wine and good == "tea":
        wine_load = number(config["params"]["preemption"]) * (number(config["wine_background"]["value"]) - 20)
        barrier += wine_load.quantize(Decimal("0.00001"))
    barrier = min(barrier, number(fixed["preemption_subthreshold_cap"]))
    gain = fixed5(fixed_product(affinity, mult) / (1 + barrier))
    if good == "coffee":
        faith_norm = fixed5(affinity / 2)
        scale = fixed_product(scale, faith_norm)
        if x >= 20 and faith_norm < 1:
            scale = fixed_product(scale, number(fixed["coffee_hot_fatigue_multiplier"]))
    adjacency = fixed_product(Decimal(".36408"), affinity, mult) if old_x < 20 and f < 100 else Decimal(0)
    threshold = number(fixed["local_excitable_T"]) * 100
    dt, heps = Decimal("1.2"), Decimal(".0021")
    expected_substeps = []
    for _ in range(2):
        x, f = legacy_node_substep(x, f, cap, barrier, gain, scale, threshold, dt, heps)
        expected_substeps.append((x, f))
    x = min(100, max(0, x + fixed_product(gain, negative if f >= 100 else net)
                     + (0 if f >= 100 else adjacency)))

    calls = []
    original_effect = mirror.effect

    def record_substep(name, scope, prev=None):
        original_effect(name, scope, prev)
        if name.startswith("sol_obs_node_substep_"):
            calls.append(tuple(number(mirror.local[trial.obs(field)]) for field in ("x", "f")))

    monkeypatch.setattr(mirror, "effect", record_substep)
    for threshold in (20, 45):
        owner.variables[trial.obs(f"hot{threshold}_{good}")] = 2
    mirror.effect(trial.obs(f"service_node_{good}"), node)

    assert calls == expected_substeps
    if x < Decimal(trial.EPS):
        assert heat_key not in node.variables
        assert mirror.lists[trial.obs(f"retire_{good}")] == [node]
    else:
        assert number(node.variables[heat_key]) == x
    if f > old_f or fatigue is not None:
        assert number(node.variables[fatigue_key]) == f
    else:
        assert fatigue_key not in node.variables
    for threshold in (20, 45):
        assert owner.variables[trial.obs(f"hot{threshold}_{good}")] == 2 + (x >= threshold) - (old_x >= threshold)
    assert center.variables[trial.obs(f"mkt_hot_{good}")] == (x >= 20)
    assert center.variables[trial.obs(f"mkt_hot45_{good}")] == (good in trial.DRINKS and x >= 45)
    assert not mirror.local


def test_fixed_point_capped_christian_coffee_gains_fatigue_and_retires():
    mirror = Mirror(fixed_point=True)
    float_mirror = Mirror()
    heat, fatigue, active = "sol_obs_x_coffee", "sol_obs_f_coffee", "sol_obs_active_coffee"
    religion = Scope(group="religion_group:christian")
    world = Scope()
    nodes = []
    for runner in (mirror, float_mirror):
        owner = Scope()
        owner.variables.update(sol_obs_cap_coffee=.30, sol_obs_fscale_coffee=.06)
        node = Scope(owner=owner, dominant_religion=religion)
        node.variables[heat] = 30
        runner.lists[active] = [node]
        nodes.append(node)
    fixed_node, float_node = nodes
    reference_z, reference_f = np.array([.30]), np.array([0.])
    for _ in range(1200):
        previous_fatigue = fixed_node.variables.get(fatigue, 0)
        scale = .06 * (.75 / 2) * (.7 if reference_z[0] >= .20 else 1.)
        for _ in range(2):
            reference_z, reference_f, _ = excitable_substep(
                reference_z, reference_f, h=1.2, heps=.0021, T=.06, A=.75,
                capacity=.30, fatigue_scale=scale, subthreshold_only_barrier=True,
            )
        mirror.effect("sol_obs_service_coffee", world)
        float_mirror.effect("sol_obs_service_coffee", world)
        assert float_node.variables[fatigue] == pytest.approx(reference_f[0] * 100, abs=1e-12, rel=0)
        assert float_node.variables[heat] == pytest.approx(reference_z[0] * 100, abs=1e-12, rel=0)
        assert fixed_node.variables[fatigue] > previous_fatigue
        assert fixed_node.variables[fatigue] == pytest.approx(float_node.variables[fatigue], abs=.025)
        assert fixed_node.variables[heat] == pytest.approx(float_node.variables[heat], abs=.03)
        assert not mirror.local and not float_mirror.local
    assert fixed_node.variables[fatigue] > .5

    for _ in range(10_000):
        mirror.effect("sol_obs_service_coffee", world)
        assert not mirror.local
        if heat not in fixed_node.variables:
            break
    assert fixed_node.variables.get(heat, 0) == 0
    assert not mirror.lists[active]


@pytest.mark.parametrize("good", ["tea", "tobacco"])
def test_fixed_point_cooling_nodes_and_markets_pass_epsilon_and_retire(good):
    mirror = Mirror(fixed_point=True)
    node = Scope(owner=Scope())
    center = Scope()
    market = Scope(location=center, market_location_count=1)
    heat, fatigue, active = (trial.obs(f"{field}_{good}") for field in ("x", "f", "active"))
    market_heat, market_fatigue = (trial.obs(f"mkt_{field}_{good}") for field in ("x", "f"))
    node.variables.update({heat: .05, fatigue: 31})
    center.variables.update({market_heat: .05, market_fatigue: 31})
    mirror.lists[active] = [node]

    for scope, key, service in (
        (node, heat, lambda: mirror.effect(f"sol_obs_service_{good}", Scope())),
        (center, market_heat, lambda: mirror.effect(f"sol_obs_update_market_{good}", center, market)),
    ):
        while scope.variables.get(key, 0):
            previous = scope.variables[key]
            service()
            current = scope.variables.get(key, 0)
            assert current < previous
            assert current == 0 or current >= float(trial.EPS)
            assert not mirror.local
    assert heat not in node.variables and not mirror.lists[active]
    assert center.variables[market_heat] == 0
    assert node.variables[fatigue] == center.variables[market_fatigue] == 31
    mirror.effect(f"sol_obs_update_market_{good}", center, market)
    assert trial.obs(f"mkt_native_{good}") not in center.variables
    assert not mirror.local


def test_fixed_point_suppressed_market_accumulates_small_fatigue():
    mirror = Mirror(fixed_point=True)
    mirror.local.update(sol_obs_x=20, sol_obs_f=0, sol_obs_fatigue_scale=.05)
    market = Scope()
    for _ in range(24):
        old = mirror.local["sol_obs_f"]
        mirror.effect("sol_obs_market_substep", market)
        assert mirror.local["sol_obs_f"] > old
        assert set(mirror.local) == {"sol_obs_x", "sol_obs_f", "sol_obs_fatigue_scale"}
    assert mirror.local["sol_obs_f"] > .008


def test_fixed_point_late_market_envelope_survives_small_stage():
    mirror = Mirror(fixed_point=True)
    center = Scope()
    center.variables.update(sol_obs_mkt_x_tobacco=4, sol_obs_mkt_f_tobacco=31)
    mirror.effect("sol_obs_update_market_tobacco", center, Scope(location=center))
    assert center.variables["sol_obs_mkt_neg_tobacco"] < 0
    assert not mirror.local


@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("old,fatigue,receipt,wakes", [
    (0, 0, 59, False),
    (0, 0, 60, True),
    (60, 0, 0, False),
    (59, 75, 20, False),
])
def test_market_wakes_only_cold_owned_locations_on_noncooling_rising_edge(good, old, fatigue, receipt, wakes):
    mirror = Mirror(fixed_point=True)
    owner = Scope()
    market, center = bootstrap_market(owner=owner)
    cold, warm, saturated, unowned = Scope(owner=owner), Scope(owner=owner), Scope(owner=owner), Scope()
    members = [center, cold, warm, saturated, unowned]
    market.links.update(every_location_in_market=members, market_location_count=len(members))
    heat = f"sol_obs_x_{good}"
    warm.variables[heat] = .01
    saturated.variables[f"sol_obs_f_{good}"] = 100
    center.variables.update({f"sol_obs_mkt_{field}_{good}": value
                             for field, value in (("x", old), ("f", fatigue), ("pending", receipt))})
    update = f"sol_obs_update_market_{good}"
    world = Scope(every_market_in_world=[market])
    dispatch = parse(f"every_market_in_world = {{ location ?= {{ {update} = yes }} }}")
    mirror.run(dispatch, world, None)

    assert (center.variables[f"sol_obs_mkt_x_{good}"] >= 60) == (receipt >= 60 or old >= 59)
    assert (center.variables[f"sol_obs_mkt_neg_{good}"] < 0) == (fatigue > 0)
    assert [node.variables.get(heat, 0) for node in members] == [
        .05 if wakes else 0, .05 if wakes else 0, .01, 0, 0,
    ]
    assert mirror.lists.get(f"sol_obs_active_{good}", []) == ([center, cold] if wakes else [])
    assert not mirror.local
    if wakes:
        # A fresh cold location stays cold when the market is already above the threshold.
        later = Scope(owner=owner)
        members.append(later)
        mirror.run(dispatch, world, None)
        assert heat not in later.variables
        assert not mirror.local


def reference_run(count, asian=0):
    graph, snapshot = chain_world(count + asian)
    graph.attrs["continent"][:] = ["europe"] * count + ["asia"] * asian
    graph.attrs["region"][:] = ["great_britain_region"] * (count + asian)
    snapshot["countries"]["A"]["religion"] = "catholic"
    if asian:
        snapshot["countries"]["B"] = {"capital": f"n{count}", "tag": "B"}
        snapshot["markets"]["asian"] = {"center": f"n{count}", "merchants": {"A": .2, "B": .8}}
        for i in range(count, count + asian):
            snapshot["locations"][f"n{i}"].update(owner="B", market="asian")
    for row in snapshot["locations"].values():
        row["religion"] = "catholic"
    config = trial.baseline()
    # Synthetic fixtures use their own market participants.
    config["fixed"].pop("regional_merchant_archive")
    config["fixed"].pop("regional_merchant_archive_sha256")
    config["origin_markets"] = {"tea": [], "tobacco": []}
    return StructuralRun(graph, Timeline(graph, [snapshot], kind="R", faith_groups={"catholic": "christian"}),
                         config, SPEC, mechanics_only=True)


@pytest.mark.parametrize("old_x,fatigue,stages,capacity,pending,origin", [
    (7., .14, [0] * 12, 1., 0., False),
    (18., .22, [0] * 12, 1., .25, False),
    (25., .31, [21] * 6 + [45] * 2 + [0] * 4, .3, 0., False),
    (32., .61, [21] * 6 + [45] * 3 + [0] * 3, .3, 0., False),
    (70., .005, [21] * 12, 1., 0., False),
    (90., 1., [45] * 12, .3, .25, False),
    (99., .005, [45] * 12, 1., 3., False),
    (0., 1., [0] * 12, 1., .25, True),
])
def test_emitted_phase_late_blend(old_x, fatigue, stages, capacity, pending, origin):
    run = reference_run(len(stages))
    sim = run.sims["tea"]
    sim.x[:] = stages
    sim.market_x[0], sim.market_fatigue[0] = old_x, fatigue
    sim.origin_market_mask[0] = origin
    run.country_cap["tea"][0] = capacity
    # Integrate three monthly ODE steps before applying the bundled quarterly inputs.
    sim.market_count_per_location = 0
    for month in range(3):
        sim.t = month
        sim.snapshot_market_strength()
    mirror = Mirror()
    owner = Scope()
    owner.variables["sol_obs_cap_tea"] = capacity
    center = Scope(owner=owner)
    market = Scope(location=center, market_location_count=len(stages))
    center.variables.update(sol_obs_mkt_x_tea=old_x, sol_obs_mkt_f_tea=fatigue * 100,
                            sol_obs_mkt_hot_tea=sum(x >= 20 for x in stages),
                            sol_obs_mkt_hot45_tea=sum(x >= 45 for x in stages),
                            sol_obs_mkt_pending_tea=pending, sol_obs_mkt_origin_tea=int(origin))
    mirror.effect("sol_obs_update_market_tea", center, market)
    native = min(100, sim.market_x[0] + (.003 * sum(x >= 20 for x in stages) if sim.market_fatigue[0] < 1 else 0))
    accepted = min(pending, 100 - native) if sim.market_fatigue[0] < 1 else 0
    fixed = trial.baseline()["fixed"]
    stage = native / 100
    early = fixed["market_cooling_coefficient"] * stage**2 * (1 - stage)
    late = fixed["market_cooling_coefficient"] * (19683 / 64) * stage**4 * (1 - stage)**8
    blend = min(1, max(0, (stage - .2) / .1))
    blend = blend**2 * (3 - 2 * blend)
    cooling_speed = min(1, max(0, (old_x - native) / (.2 * fixed["market_cooling_delta_scale"])))
    neg = -.6 * cooling_speed * ((1 - blend) * min(early, late) + blend * late)
    progress = min(1, max(0, (native - 20) / 80))
    net = .72 * progress**2 * (3 - 2 * progress) + neg + .008 * accepted
    for field, expected in (("native", native), ("x", native + accepted),
                            ("f", sim.market_fatigue[0] * 100), ("neg", neg), ("net", net),
                            ("contact", 20 if origin else native), ("pending", 0)):
        assert center.variables[f"sol_obs_mkt_{field}_tea"] == pytest.approx(expected, abs=1e-12, rel=0), field
    assert not mirror.local


@pytest.mark.parametrize("cap", (.3, 1))
def test_quarterly_market_ode_tracks_monthly_baseline_for_thirty_years(cap):
    run = reference_run(1)
    sim = run.sims["tea"]
    run.country_cap["tea"][0] = cap
    sim.market_x[0] = 18
    owner = Scope()
    owner.variables["sol_obs_cap_tea"] = cap
    center = Scope(owner=owner)
    center.variables["sol_obs_mkt_x_tea"] = 18
    market = Scope(location=center, market_location_count=1)
    mirror = Mirror(fixed_point=True)
    monthly, quarterly = [18], [18]
    for month in range(1, 361):
        sim.t = month
        sim.snapshot_market_strength()
        monthly.append(sim.market_x[0])
        if month % 3 == 0:
            mirror.effect("sol_obs_update_market_tea", center, market)
            quarterly.append(center.variables["sol_obs_mkt_x_tea"])
    assert max(quarterly) == pytest.approx(max(monthly), abs=.05)
    assert quarterly[-1] == pytest.approx(monthly[-1], abs=.05)
    assert center.variables["sol_obs_mkt_f_tea"] == pytest.approx(sim.market_fatigue[0] * 100, abs=.05)
    for threshold in (20, 45):
        arrival = next(month for month, value in enumerate(monthly) if value >= threshold)
        quarterly_arrival = next(3 * step for step, value in enumerate(quarterly) if value >= threshold)
        assert arrival <= quarterly_arrival <= arrival + 3


def mirror_country(coffee_heat, tea_heat, incumbent=None, since=0):
    religion = Scope(group="religion_group:christian")
    country = Scope(num_locations=len(coffee_heat), religion=religion)
    nodes = [Scope(owner=country, continent="continent:europe", region="region:great_britain_region",
                   dominant_religion=religion) for _ in coffee_heat]
    country.links.update(capital=nodes[0], every_owned_location=nodes)
    for good, heat in zip(trial.DRINKS, (coffee_heat, tea_heat)):
        for node, x in zip(nodes, heat):
            if x:
                node.variables[f"sol_obs_x_{good}"] = x
        for threshold in (20, 45):
            country.variables[f"sol_obs_hot{threshold}_{good}"] = sum(x >= threshold for x in heat)
    if incumbent:
        country.variables.update(sol_obs_incumbent=trial.DRINKS.index(incumbent) + 1, sol_obs_incumbent_since=since)
    return country, nodes


def compare_country(run, country, *, capped_incumbent=None):
    expected = run.incumbent_good[0]
    assert country.variables.get("sol_obs_incumbent", 0) == (trial.DRINKS.index(expected) + 1 if expected else 0)
    for good in trial.DRINKS:
        cap = .3 if capped_incumbent == good else run.country_cap[good][0]
        assert country.variables[f"sol_obs_cap_{good}"] == cap
        assert country.variables[f"sol_obs_sub_{good}"] == run.country_active_sub[good][0]
        assert country.variables[f"sol_obs_fscale_{good}"] == run.country_f_scale[good][0]


@pytest.mark.parametrize("coffee,tea,incumbent,capped", [
    ([19] * 20, [19] * 20, None, None),
    ([20] * 4 + [0] * 16, [20] * 4 + [0] * 16, None, None),
    ([20] * 4 + [0] * 16, [45] * 2 + [20] * 2 + [0] * 16, None, None),
    ([45] * 2 + [0] * 18, [20] * 1 + [0] * 19, None, None),
    ([60] + [0] * 19, [0] * 20, None, None),
    ([20] * 3 + [0] * 17, [20] * 4 + [0] * 16, "coffee", "coffee"),
    ([20] * 4 + [0] * 16, [20] * 3 + [0] * 17, "tea", "tea"),
    ([20] * 4 + [0] * 16, [20] * 4 + [0] * 16, "coffee", None),
])
def test_emitted_country_acquisition_and_guard(coffee, tea, incumbent, capped):
    run = reference_run(20)
    run.sims["coffee"].x[:], run.sims["tea"].x[:] = coffee, tea
    run.incumbent_good[0], run.incumbent_since[0] = incumbent, 0
    run.update_incumbency_latches(100)
    mirror = Mirror()
    mirror.globals["sol_obs_month"] = 100
    country, _ = mirror_country(coffee, tea, incumbent)
    country.variables["sol_obs_tea_pivot_done"] = 1  # Isolate acquisition and preemption from the new pivot.
    mirror.effect("sol_obs_update_country", country)
    compare_country(run, country, capped_incumbent=capped)
    assert not mirror.local


def test_initialize_grants_incumbency_to_countries_in_tea_origin_markets():
    mirror = Mirror()
    tea_center, secondary_capital, tobacco_center = Scope(), Scope(), Scope()
    tea_market = Scope(location=tea_center, is_produced_in_market="goods:tea",
                       every_location_in_market=[tea_center, secondary_capital])
    tobacco_market = Scope(location=tobacco_center, is_produced_in_market="goods:tobacco",
                           every_location_in_market=[tobacco_center])
    tea_center.links["market"] = secondary_capital.links["market"] = tea_market
    tobacco_center.links["market"] = tobacco_market
    tea_countries = [Scope(capital=capital) for capital in (tea_center, secondary_capital)]
    rejected = Scope(capital=secondary_capital)
    rejected.variables["sol_obs_outcome_tea"] = -1
    other_countries = [Scope(capital=tobacco_center), Scope(capital=Scope()),
                       Scope(capital=Scope(market=Scope())), Scope()]
    world = Scope(every_market_in_world=[tea_market, tobacco_market],
                  every_country=tea_countries + [rejected] + other_countries)
    mirror.globals["sol_obs_tobacco_old_world_reached"] = 1

    mirror.effect("sol_obs_initialize", world)

    assert mirror.globals["sol_obs_cycle"] == mirror.globals["sol_obs_month"] == 0
    assert all(mirror.globals[f"sol_obs_{good}_pivot_total"] == 0 for good in trial.DRINKS)
    assert "sol_obs_tobacco_old_world_reached" not in mirror.globals
    assert tea_center.variables["sol_obs_mkt_origin_tea"] == 1
    assert "sol_obs_mkt_origin_tea" not in secondary_capital.variables
    assert tobacco_center.variables["sol_obs_mkt_origin_tobacco"] == 1
    for country in tea_countries:
        assert country.variables == {"sol_obs_incumbent": 2, "sol_obs_incumbent_since": 0}
    assert rejected.variables == {"sol_obs_outcome_tea": -1}
    for country in other_countries:
        assert not country.variables


@pytest.mark.parametrize("dominant,rival", [("coffee", "tea"), ("tea", "coffee")])
@pytest.mark.parametrize("rival_months,dominant_outcome,rival_outcome,expected_scale", [
    (None, None, None, .06),
    (239, None, None, .06),
    (240, None, None, 1),
    (None, -1, None, 1),
    (None, 0, None, .06),
    (None, 1, None, 1),
    (None, None, -1, 1),
    (None, None, 0, 1),
    (None, None, 1, 1),
])
def test_preempted_fatigue_scale_releases(dominant, rival, rival_months, dominant_outcome, rival_outcome, expected_scale):
    mirror = Mirror()
    country, _ = mirror_country([30] * 5, [30] * 5, incumbent=dominant)
    country.variables["sol_obs_tea_pivot_done"] = 1
    scale = f"sol_obs_fscale_{rival}"
    mirror.effect("sol_obs_update_country", country)
    assert country.variables[scale] == .06

    for field, value in ((f"wave_months_{rival}", rival_months),
                         (f"outcome_{dominant}", dominant_outcome),
                         (f"outcome_{rival}", rival_outcome)):
        if value is not None:
            country.variables[f"sol_obs_{field}"] = value
    mirror.effect("sol_obs_update_country", country)
    assert country.variables[scale] == expected_scale
    expected_cap = 1 if dominant_outcome == -1 else .30
    assert country.variables[f"sol_obs_cap_{rival}"] == expected_cap
    assert country.variables[f"sol_obs_fscale_{dominant}"] == 1


@pytest.mark.parametrize("good", trial.GOODS)
def test_wave_latches_at_five_percent_only_with_hot_owned_capital(good):
    mirror = Mirror(fixed_point=True)
    country, locations = mirror_country([0] * 100, [0] * 100)
    capital = locations[0]
    heat, hot, seen = (f"sol_obs_{field}_{good}" for field in ("x", "hot20", "wave_seen"))
    for count, capital_heat, owner, latched in (
        (4, 20, country, False),
        (5, 19.99999, country, False),
        (5, 20, Scope(), False),
        (5, 20, country, True),
    ):
        country.variables[hot] = count
        capital.variables[heat] = capital_heat
        capital.links["owner"] = owner
        mirror.effect(f"sol_obs_update_country_{good}", country)
        assert (seen in country.variables) == latched
        assert not mirror.local


@pytest.mark.parametrize("good", trial.GOODS)
def test_wave_latches_at_twenty_percent_and_settles_as_tradition_after_minimum_wave_age(good):
    mirror = Mirror()
    country, _ = mirror_country([0] * 20, [0] * 20)
    hot, seen, result = [f"sol_obs_{field}_{good}" for field in ("hot20", "wave_seen", "outcome")]
    assert mirror.resolve(result, country, None) == 0

    for count, latched in ((3, False), (4, True), (1, True)):
        country.variables[hot] = count
        mirror.effect("sol_obs_update_country", country)
        assert (seen in country.variables) == latched
        assert result not in country.variables
        assert mirror.random_rolls == 0
        assert not mirror.local

    country.variables[hot] = 0
    months = f"sol_obs_wave_months_{good}"
    while country.variables[months] < 21:
        mirror.effect("sol_obs_update_country", country)
        assert result not in country.variables
        assert mirror.random_rolls == 0
    assert country.variables[months] == 21
    mirror.globals["sol_obs_month"] = 100
    mirror.effect("sol_obs_update_country", country)
    stamped = f"sol_obs_outcome_month_{good}"
    assert country.variables[result] == 0
    assert country.variables[stamped] == 100
    assert mirror.random_rolls == 0
    assert not mirror.local

    # A second wave cannot reopen a resolved outcome, including explicit zero.
    for count in (20, 0):
        mirror.globals["sol_obs_month"] += 1
        country.variables[hot] = count
        mirror.effect("sol_obs_update_country", country)
        assert country.variables[result] == 0
        assert country.variables[stamped] == 100
        assert mirror.random_rolls == 0

    stance = f"sol_obs_stance_{good}"
    policy = f"sol_obs_policy_{good}"
    country.variables.update({stance: 5, policy: 1, "sol_obs_tea_pivot_done": 1,
                              "sol_obs_tea_mult_until": 670, "sol_obs_coffee_mult_until": 670})
    country.links["num_locations"] = 0
    mirror.effect("sol_obs_update_country", country)
    assert seen not in country.variables
    assert country.variables[result] == 0
    assert not {months, stance, policy} & country.variables.keys()
    assert "sol_obs_tea_pivot_done" not in country.variables
    assert all(f"sol_obs_{drink}_mult_until" not in country.variables for drink in trial.DRINKS)
    assert mirror.resolve(result, country, None) == 0
    assert not mirror.local


@pytest.mark.slow
@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("latched,hot,months,ended,settles", [
    (False, 0, 0, False, False),
    (False, 0, 24, True, False),
    (True, 1, 24, False, False),
    (True, 1, 24, True, False),
    (True, 0, 18, False, False),
    (True, 0, 21, False, True),
    (True, 0, 3, True, True),
])
def test_ebb_settlement_requires_a_latched_cold_wave_and_age_or_global_end(good, latched, hot, months, ended, settles):
    mirror = Mirror()
    country = Scope(num_locations=100)
    hot20, wave, age, stance, outcome = (
        f"sol_obs_{field}_{good}" for field in ("hot20", "wave_seen", "wave_months", "stance", "outcome")
    )
    country.variables.update({hot20: hot, age: months, stance: -45})
    if latched:
        country.variables[wave] = 1
    if ended:
        mirror.globals[f"sol_obs_sit_ended_{good}"] = 1

    mirror.effect(f"sol_obs_update_country_{good}", country)

    assert (wave in country.variables) == latched
    assert country.variables[age] == months + (trial.QUARTER_MONTHS if latched else 0)
    assert country.variables.get(outcome) == (0 if settles else None)
    assert country.variables[stance] == -45


@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("policy", [None, 0, 2, -1, 1])
def test_observer_trial_ignores_policy_drift_and_keeps_legacy_cleanup(good, policy):
    mirror = Mirror()
    country, _ = mirror_country([0], [0])
    key = f"sol_obs_policy_{good}"
    stance = f"sol_obs_stance_{good}"
    country.variables[stance] = 5
    if policy is not None:
        country.variables[key] = policy
    mirror.effect("sol_obs_update_country", country)
    assert country.variables[stance] == 5
    clear = f"sol_obs_clear_policy_{good}"
    assert mirror.effects[clear] == (("if", "=", (
        ("limit", "=", (("has_variable", "=", key),)),
        ("remove_variable", "=", key),
    )),)
    mirror.effect(clear, country)
    assert key not in country.variables
    assert country.variables[stance] == 5


@pytest.mark.parametrize("good", trial.GOODS)
@pytest.mark.parametrize("preempted", [False, True])
@pytest.mark.parametrize("stance,expected", [
    (-101, -1), (-100, -1), (-99, 0), (-25, 0), (0, 0),
    (25, 0), (99, 0), (100, 1), (101, 1),
])
def test_resolver_sets_outcome_and_saturates_fatigue_on_settlement(good, preempted, stance, expected):
    mirror = Mirror()
    fresh, low, full = Scope(), Scope(), Scope()
    country = Scope(every_owned_location=[fresh, low, full])
    fatigue = f"sol_obs_f_{good}"
    low.variables[fatigue] = 7
    full.variables[fatigue] = 100
    mirror.globals["sol_obs_month"] = 123
    country.variables[f"sol_obs_stance_{good}"] = stance
    if preempted and good in trial.DRINKS:
        country.variables[f"sol_obs_cap_{good}"] = .30
    resolver = f"sol_obs_resolve_outcome_{good}"
    assert "random_list" not in repr(mirror.effects[resolver])
    mirror.effect(resolver, country)
    assert country.variables[f"sol_obs_outcome_{good}"] == expected
    assert country.variables[f"sol_obs_outcome_month_{good}"] == 123
    saturates = expected != 1 or (preempted and good in trial.DRINKS)
    assert [node.variables.get(fatigue) for node in (fresh, low, full)] == (
        [100, 100, 100] if saturates else [None, 7, 100]
    )
    assert mirror.random_rolls == 0

    acquired_later = Scope()
    country.links["every_owned_location"].append(acquired_later)
    mirror.globals["sol_obs_month"] += 1
    mirror.effect(resolver, country)
    assert country.variables[f"sol_obs_outcome_month_{good}"] == 123
    assert fatigue not in acquired_later.variables


@pytest.mark.parametrize("outcome", [None, 0])
def test_headless_trial_retains_cooled_incumbent(outcome):
    country, _ = mirror_country([0], [0], "tea", 90)
    if outcome is not None:
        country.variables["sol_obs_outcome_tea"] = outcome
    Mirror().effect("sol_obs_update_country_coffee", country)
    assert country.variables["sol_obs_incumbent"] == 2
    assert country.variables["sol_obs_incumbent_since"] == 90
    assert country.variables["sol_obs_cap_coffee"] == .3


@pytest.mark.parametrize("good,rival", [("coffee", "tea"), ("tea", "coffee")])
def test_rejected_incumbent_releases_rival_caps_and_cannot_reacquire(good, rival):
    mirror = Mirror()
    mirror.globals["sol_obs_month"] = 120
    heat = {good: [50] * 8 + [0] * 12, rival: [0] * 20}
    country, locations = mirror_country(*(heat[drink] for drink in trial.DRINKS), good, 90)
    incumbent_keys = {"sol_obs_incumbent", "sol_obs_incumbent_since"}

    def rival_caps():
        return tuple(country.variables[f"sol_obs_{field}_{rival}"] for field in ("cap", "sub", "fscale", "cap_x"))

    mirror.effect(f"sol_obs_update_country_{rival}", country)
    assert rival_caps() == (0.3, 0.2, 0.06, 30)

    country.variables[f"sol_obs_stance_{good}"] = -100
    mirror.effect(f"sol_obs_resolve_outcome_{good}", country)
    assert country.variables[f"sol_obs_outcome_{good}"] == -1
    assert incumbent_keys.isdisjoint(country.variables)

    mirror.effect(f"sol_obs_update_country_{rival}", country)
    assert rival_caps() == (1, 0, 1, 100)
    assert incumbent_keys.isdisjoint(country.variables)  # The rejected drink still has qualifying heat.

    locations[0].variables[f"sol_obs_x_{rival}"] = 60
    country.variables.update({f"sol_obs_hot20_{rival}": 1, f"sol_obs_hot45_{rival}": 1})
    mirror.effect(f"sol_obs_update_country_{rival}", country)
    assert country.variables["sol_obs_incumbent"] == trial.DRINKS.index(rival) + 1
    assert country.variables["sol_obs_incumbent_since"] == 120
    assert rival_caps() == (1, 0, 1, 100)  # Residual rejected heat cannot cap a fledgling incumbent.

    before = country.variables.copy()
    mirror.effect(f"sol_obs_{good}_trade_pivot", country)
    assert country.variables == before
    assert mirror.globals[f"sol_obs_{good}_pivot_total"] == 0


@pytest.mark.parametrize("rival,good", [("coffee", "tea"), ("tea", "coffee")])
@pytest.mark.parametrize("capital_heat,other_hot,incumbent_hot,tea_origin,pivots", [
    (0, 8, 16, False, True),              # 20% without capital heat; incumbent above the old 35% ceiling.
    (20, 1, 8, False, True),             # Capital at 20 and exactly 5% nationally.
    (19.99999, 2, 8, False, False),      # 5% nationally with insufficient capital heat.
    (20, 0, 8, False, False),            # Capital hot with less than 5% nationally.
    (0, 7, 8, False, False),             # Below 20% nationally and no hot capital.
    (20, 1, 7, False, False),            # Below 20% for the incumbent.
    (20, 1, 0, True, True),              # A tea-origin market qualifies a tea incumbent alone.
])
def test_trial_pivot_checks_both_drinks_domestic_strength(rival, good, capital_heat, other_hot,
                                                         incumbent_hot, tea_origin, pivots):
    heat = {rival: [50] * incumbent_hot + [0] * (40 - incumbent_hot),
            good: [capital_heat] + [20] * other_hot + [0] * (39 - other_hot)}
    mirror = Mirror()
    mirror.globals["sol_obs_month"] = 10
    country, nodes = mirror_country(*[heat[drink] for drink in trial.DRINKS], rival, 10)
    country.links["religion"].links["group"] = "religion_group:muslim"
    nodes[0].links.update(continent="continent:asia", region="region:italy_region",
                          dominant_religion=Scope(group="religion_group:christian"))
    if tea_origin:
        center = Scope()
        center.variables["sol_obs_mkt_origin_tea"] = 1
        nodes[0].links["market"] = Scope(location=center)
        pivots = rival == "tea"
    country.variables[f"sol_obs_outcome_{rival}"] = 1  # Outcomes do not qualify the incumbent in trial.

    mirror.effect("sol_obs_update_country", country)
    assert not mirror.queued_events
    assert mirror.globals[f"sol_obs_{good}_pivot_total"] == int(pivots)
    assert bool(country.variables.get("sol_obs_tea_pivot_done")) == pivots
    assert country.variables["sol_obs_incumbent"] == trial.DRINKS.index(good if pivots else rival) + 1
    assert not mirror.local


@pytest.mark.parametrize("rival,good", [("coffee", "tea"), ("tea", "coffee")])
def test_trial_pivot_transfers_heat_and_boost_once(rival, good):
    heat = {rival: [50] * 8 + [float(trial.EPS)] + [0] * 11,
            good: [96, 27, 24, 21, 12, 11] + [0] * 14}
    mirror = Mirror()
    mirror.globals["sol_obs_month"] = 9
    del mirror.globals[f"sol_obs_{good}_pivot_total"]  # Existing save without the counter.
    country, nodes = mirror_country(*[heat[drink] for drink in trial.DRINKS], rival)
    nodes[1].variables[f"sol_obs_f_{good}"] = 100
    nodes[4].links["every_neighbor_location"] = [nodes[6]]
    nodes[5].links["every_neighbor_location"] = [nodes[7]]

    mirror.effect("sol_obs_update_country", country)
    assert country.variables["sol_obs_incumbent_since"] == 9
    assert country.variables[f"sol_obs_{good}_mult_until"] == 69
    assert f"sol_obs_{rival}_mult_until" not in country.variables
    assert country.variables[f"sol_obs_cap_{rival}"] == .30
    assert [node.variables[f"sol_obs_x_{rival}"] for node in nodes[:8]] == [22.5] * 8
    assert f"sol_obs_x_{rival}" not in nodes[8].variables
    assert [node.variables[f"sol_obs_x_{good}"] for node in nodes[:6]] == [100, 27, 32, 29, 20, 19]
    assert nodes[6].variables[f"sol_obs_x_{good}"] > 0
    assert f"sol_obs_x_{good}" not in nodes[7].variables
    assert country.variables[f"sol_obs_hot20_{good}"] == 5
    assert country.variables[f"sol_obs_hot20_{rival}"] == 8
    assert country.variables[f"sol_obs_hot45_{rival}"] == 0
    assert not mirror.local and not mirror.lists.get(f"sol_obs_pivot_{good}_nodes")

    for month, multiplier in ((68, 1.25), (69, 1)):
        mirror.globals["sol_obs_month"] = month
        mirror.effect("sol_obs_update_country", country)
        assert mirror.resolve(f"sol_obs_mult_{good}", nodes[0], None) == multiplier
        assert country.variables[f"sol_obs_mult_cached_{good}"] == multiplier
        assert country.variables["sol_obs_incumbent"] == trial.DRINKS.index(good) + 1
        assert mirror.globals[f"sol_obs_{good}_pivot_total"] == 1
        assert mirror.globals[f"sol_obs_{rival}_pivot_total"] == 0


def test_annual_telemetry_backfills_and_logs_both_pivot_counters():
    mirror = Mirror()
    del mirror.globals["sol_obs_coffee_pivot_total"]
    mirror.globals["sol_obs_tea_pivot_total"] = 4
    effect = "sol_obs_annual_telemetry"
    mirror.effect(effect, Scope(current_year=1338))
    assert mirror.globals["sol_obs_coffee_pivot_total"] == 0
    assert mirror.globals["sol_obs_tea_pivot_total"] == 4
    logs = [rhs for key, _, rhs in mirror.effects[effect] if key == "debug_log"]
    assert len(logs) == 3
    assert all("tea_pivots=[GetGlobalVariable('sol_obs_tea_pivot_total').GetValue|0];"
               "coffee_pivots=[GetGlobalVariable('sol_obs_coffee_pivot_total').GetValue|0]" in log for log in logs)
