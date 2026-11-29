"""Generate finite native-identity diet profiles and zero-only native overrides.

Multiplication is SOL's preference composition rule, not a claim about native
cross-layer demand precedence. Native zero precedence still needs engine QA.
"""
from __future__ import annotations

import math
from itertools import combinations
import re
import sys
from dataclasses import dataclass
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
REFERENCE = ROOT / ".eu5-base/reference_game_files/game/in_game/common"
KINDS = ("culture_groups", "cultures", "religion_groups", "religions")
DEMAND_KEYS = ("goods_demand_modifier", "clergy_goods_demand_modifier")
TOKEN = re.compile(r'#[^\n]*|"(?:\\.|[^"\\])*"|[{}=]|[^\s{}=#"]+')


@dataclass(frozen=True)
class Field:
    key: str
    start: int
    end: int
    value_start: int
    value_end: int
    block: bool


def fields(text: str) -> list[Field]:
    """Direct assignments, with byte-preserving spans and lexical brace matching."""
    tokens = [m for m in TOKEN.finditer(text) if not m[0].startswith("#")]
    result = []
    i = 0
    while i < len(tokens):
        if i + 2 >= len(tokens) or tokens[i + 1][0] != "=":
            raise ValueError(f"Expected assignment near {tokens[i][0]!r}")
        key, eq, value = tokens[i:i + 3]
        tagged = i + 3 < len(tokens) and tokens[i + 3][0] == "{"
        if value[0] == "{" or tagged:
            opening = tokens[i + 3] if tagged else value
            depth = 1
            j = i + 4 if tagged else i + 3
            while j < len(tokens) and depth:
                depth += (tokens[j][0] == "{") - (tokens[j][0] == "}")
                j += 1
            if depth:
                raise ValueError(f"Unclosed block: {key[0]}")
            result.append(Field(key[0], key.start(), tokens[j - 1].end(), opening.end(), tokens[j - 1].start(), True))
            i = j
        else:
            result.append(Field(key[0], key.start(), value.end(), value.start(), value.end(), False))
            i += 3
    return result


def product(*vectors: dict[str, float]) -> dict[str, float]:
    result: dict[str, float] = {}
    for vector in vectors:
        for good, value in vector.items():
            result[good] = result.get(good, 1.) * value
    return {good: value for good, value in sorted(result.items()) if value != 1.}


def signature(vector: dict[str, float]) -> tuple:
    return tuple(sorted(vector.items()))


@dataclass
class Definition:
    name: str
    kind: str
    path: Path
    text: str
    parents: tuple[str, ...]
    general: dict[str, float]
    clergy: dict[str, float]


def read_definition(kind: str, path: Path, name: str, text: str) -> Definition:
    body = text[text.index("{") + 1:text.rindex("}")]
    parents = ()
    demands = {key: {} for key in DEMAND_KEYS}
    for field in fields(body):
        raw = body[field.value_start:field.value_end]
        if field.key == "culture_groups":
            parents = tuple(m[0] for m in TOKEN.finditer(raw) if not m[0].startswith("#"))
        elif field.key == "group" and kind == "religions":
            parents = (raw,)
        elif field.key in DEMAND_KEYS:
            if not field.block:
                raise ValueError(f"Duplicate/scalar demand block: {name}.{field.key}")
            for item in fields(raw):
                if item.key in demands[field.key] or item.block:
                    raise ValueError(f"Duplicate/block demand entry: {name}.{item.key}")
                value = float(raw[item.value_start:item.value_end])
                if not math.isfinite(value) or value < 0:
                    raise ValueError(f"Invalid demand factor: {name}.{item.key}")
                demands[field.key][item.key] = value
    return Definition(name, kind, path, text, parents, demands[DEMAND_KEYS[0]], demands[DEMAND_KEYS[1]])


def zero_only_definition(definition: Definition) -> str:
    """Keep all unrelated source bytes; retain each zero at its original layer."""
    text = definition.text
    offset = text.index("{") + 1
    body = text[offset:text.rindex("}")]
    for field in reversed(fields(body)):
        if field.key not in DEMAND_KEYS:
            continue
        raw = body[field.value_start:field.value_end]
        zeros = [item.key for item in fields(raw) if float(raw[item.value_start:item.value_end]) == 0.]
        replacement = field.key + " = { " + " ".join(f"{good} = 0" for good in zeros) + " }" if zeros else ""
        text = text[:offset + field.start] + replacement + text[offset + field.end:]
    return "REPLACE:" + text


def merge_injection(base: str, injection: str) -> str:
    """INJECT appends top-level content; preserve unrelated fields verbatim.

    Demand blocks are read as goods entries by this compiler. Repeated goods
    across appended blocks fail closed rather than assume override precedence.
    """
    return base + "\n" + injection


class DietProfiles:
    """Finite table; absent goods always have factor 1, zero means ineligible."""

    def __init__(self, reference: Path = REFERENCE, *, overlays=()):
        self.definitions: dict[str, dict[str, Definition]] = {kind: {} for kind in KINDS}
        for kind in KINDS:
            for path in sorted((reference / kind).glob("*.txt")):
                text = path.read_text(encoding="utf-8-sig")
                for field in fields(text):
                    if not field.block:
                        continue  # file-local scalar constants
                    if field.key in self.definitions[kind]:
                        raise ValueError(f"Duplicate native definition {kind}/{field.key}")
                    self.definitions[kind][field.key] = read_definition(kind, path, field.key, text[field.start:field.end])
        self.overlay_audit = []
        for overlay in overlays:
            for kind in KINDS:
                for path in sorted((Path(overlay) / kind).glob("*.txt")):
                    text = path.read_text(encoding="utf-8-sig")
                    for field in fields(text):
                        if not field.block:
                            continue
                        directive, separator, name = field.key.partition(":")
                        if not separator:
                            name, directive = directive, "REPLACE"
                        if directive not in ("REPLACE", "INJECT", "TRY_INJECT"):
                            raise ValueError(f"Unsupported diet overlay operation: {field.key}")
                        original = self.definitions[kind].get(name)
                        if directive == "TRY_INJECT" and original is None:
                            self.overlay_audit.append((kind, name, directive, "skipped_missing"))
                            continue
                        raw = text[field.start:field.end]
                        body = raw[raw.index("{") + 1:raw.rindex("}")]
                        if directive in ("INJECT", "TRY_INJECT"):
                            if original is None:
                                raise ValueError(f"Missing INJECT definition: {name}")
                            old = original.text
                            body = merge_injection(old[old.index("{") + 1:old.rindex("}")], body)
                        source = original.path if original else path
                        self.definitions[kind][name] = read_definition(kind, source, name, name + " = {" + body + "}")
                        self.overlay_audit.append((kind, name, directive, str(path)))
        self.culture_vectors = {clergy: self._vectors("cultures", "culture_groups", clergy) for clergy in (False, True)}
        self.religion_vectors = {clergy: self._vectors("religions", "religion_groups", clergy) for clergy in (False, True)}
        self.demand_groups = {name: d for name, d in self.definitions["culture_groups"].items() if d.general or d.clergy}
        self.fallback_vectors = {}
        for clergy in (False, True):
            groups = {name: product(d.general, d.clergy) if clergy else d.general for name, d in self.demand_groups.items()}
            zero_groups = {name: {g: 0. for g, v in vector.items() if v == 0.} for name, vector in groups.items() if 0. in vector.values()}
            masks = {(): {}}
            for vector in zero_groups.values():
                for existing in list(masks.values()):
                    combined = product(existing, vector)
                    masks[tuple(sorted(combined))] = combined
            self.fallback_vectors[clergy] = (groups, zero_groups, masks)
        # Unknown single-group cultures inherit that group. Unknown compound
        # preferences fall back to neutral positives while preserving all zeros.
        # This deliberately avoids thousands of hypothetical profile combinations.
        # Include neutral fallback for unknown identities; deterministic IDs start at 0.
        self.culture_signatures = sorted({(), *(signature(v) for vectors in self.culture_vectors.values() for v in vectors.values()), *(signature(v) for groups, zeros, masks in self.fallback_vectors.values() for v in (*groups.values(), *masks.values()))})
        self.religion_signatures = sorted({(), *(signature(v) for vectors in self.religion_vectors.values() for v in vectors.values())})
        final = {signature(product(dict(c), dict(r))) for c in self.culture_signatures for r in self.religion_signatures}
        self.profiles = {i: dict(sig) for i, sig in enumerate(sorted(final))}
        self._ids = {signature(v): i for i, v in self.profiles.items()}

    def _vectors(self, kind: str, parent_kind: str, clergy: bool) -> dict[str, dict[str, float]]:
        result = {}
        for name, definition in self.definitions[kind].items():
            layers = []
            for parent in definition.parents:
                if parent not in self.definitions[parent_kind]:
                    raise ValueError(f"Unknown {parent_kind} {parent!r} on {name}")
                layers.append(self.definitions[parent_kind][parent])
            layers.append(definition)
            result[name] = product(*(vector for layer in layers for vector in ((layer.general, layer.clergy) if clergy else (layer.general,))))
        return result

    def culture_vector_for(self, culture: str, clergy: bool = False, culture_groups=None) -> dict[str, float]:
        if culture_groups is None:
            return self.culture_vectors[clergy].get(culture, {})
        active = set(culture_groups) & self.demand_groups.keys()
        definition = self.definitions["cultures"].get(culture)
        if definition is not None and active == set(definition.parents) & self.demand_groups.keys():
            return self.culture_vectors[clergy][culture]
        groups, zero_groups, masks = self.fallback_vectors[clergy]
        if len(active) == 1:
            return groups[next(iter(active))]
        return product(*(zero_groups.get(name, {}) for name in active))

    def profile_for(self, culture: str, religion: str, clergy: bool = False, *, culture_groups=None) -> int:
        return self._ids[signature(product(self.culture_vector_for(culture, clergy, culture_groups), self.religion_vectors[clergy].get(religion, {})))]

    def _render_culture_value(self) -> list[str]:
        ids = {sig: i for i, sig in enumerate(self.culture_signatures)}
        lines = ["sol_diet_culture_id = {", "\tvalue = 0"]
        for clergy in (False, True):
            gate = "pop_type = pop_type:clergy" if clergy else "NOT = { pop_type = pop_type:clergy }"
            lines.append(f"\tif = {{ limit = {{ {gate} }}")
            groups, zero_groups, masks = self.fallback_vectors[clergy]
            for name, vector in groups.items():
                lines.append(f"\t\tif = {{ limit = {{ culture = {{ has_culture_group = culture_group:{name} }} }} value = {ids[signature(vector)]} }}")
            pairs = list(combinations(sorted(groups), 2))
            if pairs:
                compound = "OR = { " + " ".join("AND = { " + " ".join(f"has_culture_group = culture_group:{name}" for name in pair) + " }" for pair in pairs) + " }"
                lines.append(f"\t\tif = {{ limit = {{ culture = {{ {compound} }} }}")
                for subset, vector in masks.items():
                    zero_goods = sorted({good for vector in zero_groups.values() for good in vector})
                    terms = []
                    for good in zero_goods:
                        origin = "OR = { " + " ".join(f"has_culture_group = culture_group:{name}" for name, vector in zero_groups.items() if good in vector) + " }"
                        terms.append(origin if good in subset else "NOT = { " + origin + " }")
                    condition = "culture = { " + " ".join(terms) + " }" if terms else "always = yes"
                    lines.append(f"\t\t\tif = {{ limit = {{ {condition} }} value = {ids[signature(vector)]} }}")
                lines.append("\t\t}")
            # Exact original identities only win when their relevant group
            # membership is unchanged, so a newly inherited taboo cannot vanish.
            by_sig = {}
            for name, vector in self.culture_vectors[clergy].items():
                definition = self.definitions["cultures"][name]
                parents = set(definition.parents)
                inherited = product(*(groups[parent] for parent in parents if parent in groups))
                if vector == inherited and len(parents & groups.keys()) <= 1:
                    continue  # group resolver already handles unmodified cultures
                terms = " ".join(f"has_culture_group = culture_group:{group}" if group in parents else f"NOT = {{ has_culture_group = culture_group:{group} }}" for group in groups)
                by_sig.setdefault(signature(vector), []).append(f"AND = {{ culture = culture:{name} culture = {{ {terms} }} }}")
            for sig, terms in by_sig.items():
                lines.append(f"\t\tif = {{ limit = {{ OR = {{ {' '.join(terms)} }} }} value = {ids[sig]} }}")
            lines.append("\t}")
        return lines + ["}", ""]

    def render_profile_value(self, *, cached: bool = False) -> str:
        lines = ["# Generated by scripts/sol_diet_profiles.py; pop scope.", "# SOL composition: multiply independent relative preferences; any zero masks."]
        lines += self._render_culture_value()
        for domain, signatures in (("religion", self.religion_signatures),):
            lines += [f"sol_diet_{domain}_id = {{", "\tvalue = 0"]
            for index, sig in enumerate(signatures):
                if not sig:
                    continue
                branches = []
                domain_vectors = self.culture_vectors if domain == "culture" else self.religion_vectors
                for clergy, vectors in domain_vectors.items():
                    names = [name for name, vector in sorted(vectors.items()) if signature(vector) == sig]
                    if names:
                        gate = "pop_type = pop_type:clergy" if clergy else "NOT = { pop_type = pop_type:clergy }"
                        branches.append("AND = { " + gate + " OR = { " + " ".join(f"{domain} = {domain}:{name}" for name in names) + " } }")
                condition = "OR = { " + " ".join(branches) + " }"
                lines.append(f"\tif = {{ limit = {{ {condition} }} value = {index} }}")
            lines += ["}", ""]
        lines += ["sol_diet_profile_id = {", "\tvalue = 0"]
        prefix = "local_var:" if cached else ""
        for ci, c in enumerate(self.culture_signatures):
            branch = "if" if ci == 0 else "else_if"
            lines.append(f"\t{branch} = {{ limit = {{ {prefix}sol_diet_culture_id = {ci} }}")
            for ri, r in enumerate(self.religion_signatures):
                profile = self._ids[signature(product(dict(c), dict(r)))]
                branch = "if" if ri == 0 else "else_if"
                lines.append(f"\t\t{branch} = {{ limit = {{ {prefix}sol_diet_religion_id = {ri} }} value = {profile} }}")
            lines.append("\t}")
        lines += ["}", ""]
        return "\n".join(lines)

    def render_native_overrides(self) -> dict[str, str]:
        outputs: dict[str, list[str]] = {}
        for kind, definitions in self.definitions.items():
            for definition in definitions.values():
                if not any(value != 0. for vector in (definition.general, definition.clergy) for value in vector.values()):
                    continue
                path = f"{kind}/z_SOL_diet_{definition.path.name}"
                outputs.setdefault(path, []).append(zero_only_definition(definition))
        header = "# Generated by scripts/sol_diet_profiles.py. Nonzero preferences moved to SOL weights.\n# Original zero demand masks and unrelated native fields are retained.\n"
        return {path: header + "\n\n".join(blocks) + "\n" for path, blocks in outputs.items()}


def load_profiles(reference: Path = REFERENCE, *, overlays=()) -> DietProfiles:
    return DietProfiles(reference, overlays=overlays)


TARGET_OVERLAYS = {
    "stable": (),
    "sol_standalone": (),
    "sol_pp_compatibility_submod": ("3613232232",),
    "sol_mnt_compatibility_submod": ("3735059838",),
    "sol_jtg_compatibility_submod": ("3785316314",),
}


def load_target_profiles(target: str = "stable") -> DietProfiles:
    if target not in TARGET_OVERLAYS:
        raise ValueError(f"Unknown diet target: {target}")
    overlays = [ROOT / ".eu5-base/reference_mods" / workshop / "in_game/common" for workshop in TARGET_OVERLAYS[target]]
    for overlay in overlays:
        if not overlay.is_dir():
            raise FileNotFoundError(f"Missing diet overlay reference: {overlay}")
    return load_profiles(overlays=overlays)
