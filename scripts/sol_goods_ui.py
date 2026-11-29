#!/usr/bin/env python3
"""Render the SOL substitute-group goods block shared by every SOL economy surface.

The surfaces show goods grouped by demand tier and demand group rather than as one
flat lattice: each F-route tier contains labelled group cards with member goods,
so a player reads a shortage straight off the row.

Three consumers rely on this module:

  scripts/gen_sol_ls_gui.py       builds both SOL economy surfaces
  scripts/gen_sol_pp_compat.py    rebuilds the block with its victuals good added
  scripts/gen_sol_jtg_compat.py   rebuilds the block with the 30 JTG goods added

Keeping one renderer means all three agree on cell markup. That matters because the
compat submods re-render this exact block: a shape change here silently breaks them
otherwise.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from sol_goods_order import GROUP_ORDER, GROUP_MEMBERS, GROUP_TIERS, PRIMARY_GROUP  # noqa: E402
from sol_substitution import CORE  # noqa: E402

# Goods use fixed-size DDS widgets; substitution levels use native inline icons
# in a separate row below them.
ICON_DIR = "gfx/interface/icons/trade_goods"

# Full and dim icons are mutually exclusive. A translucent copy drawn over an
# opaque original cannot dim it. Static alpha avoids an unverified numeric binding.
DIM_ALPHA = "0.3"

# Six 18px icons + five 1px gaps + two 4px margins fit a 122px card.
# Four cards + three 4px gaps give a 500px content column on both surfaces.
ICON_W = 18
GOOD_CELL_H = 36
GROUP_CARD_H = 66
LOCATION_CARD_W = 122
COUNTRY_CARD_W = 122
LOCATION_ICONS_PER_ROW = 6
COUNTRY_ICONS_PER_ROW = 6
GOODS_CONTENT_W = 500

SUBSTITUTION_LEVEL_ICONS = (
    'arrow_malus_tier_3', 'arrow_malus_tier_2', 'arrow_malus_tier_1',
    'price_stable',
    'arrow_bonus_tier_1', 'arrow_bonus_tier_2', 'arrow_bonus_tier_3',
)

# Player-facing group names, [english, simp_chinese]. Kept short: the label column is
# 80px and a long name would shrink to fontsize_min and look broken.
GROUP_LABELS: dict[str, tuple[str, str]] = {
    "basic_clothing": ("Clothing", "基本衣物"),
    "standard_clothing": ("Fine cloth", "体面衣物"),
    "crude_goods": ("Crude", "粗制品"),
    "household": ("Household", "家用"),
    "heating": ("Heating", "取暖"),
    "staple": ("Staple", "主粮"),
    "luxury_food": ("Delicacy", "珍馐"),
    "condiments": ("Seasoning", "调味"),
    "protein": ("Protein", "蛋白质"),
    "intoxicants": ("Drink", "酒与烟草"),
    "luxury_drinks": ("Fine drink", "奢侈饮品"),
    "luxury_goods": ("Luxury", "奢侈品"),
    "spices": ("Spice", "香料"),
    "precious": ("Precious", "贵金属"),
    "treasures": ("Treasure", "珍宝"),
    "medicine": ("Medicine", "药材"),
    "ritual": ("Ritual", "祭祀"),
    "knowledge": ("Knowledge", "书写"),
    "weapons": ("Weapons", "武器"),
    "mounts": ("Mounts", "坐骑"),
}

TIER_LABELS: dict[str, tuple[str, str]] = {
    "required": ("Required", "必需"),
    "daily": ("Daily", "日用"),
    "luxury": ("Luxury", "奢侈"),
}

TIER_TEXTURES = {
    "required": "tier_need.dds",
    "daily": "tier_daily.dds",
    "luxury": "tier_lux.dds",
}


def _consumed_expr(variable_map: str, good: str, scope: str) -> str:
    entry = f"GetVariableFromGlobalVariableMap('{variable_map}_{good}', {scope})"
    return (
        f"GreaterThan_CFixedPoint(Select_CFixedPoint({entry}.IsSet, "
        f"{entry}.GetValue, '(CFixedPoint)0'), '(CFixedPoint)0')"
    )


def _substitution_level_conditions(value: str) -> tuple[str, ...]:
    """Three decreases, unchanged, three increases of the allocation-only display.

    Downward thresholds are 0.5 and 0.75, and upward thresholds are 1.5 and 2.
    Exact threshold values stay in the lower-magnitude tier. Only 1 is neutral.
    """
    return (
        f"LessThan_CFixedPoint({value}, '(CFixedPoint)0.5')",
        f"And(GreaterThanOrEqualTo_CFixedPoint({value}, '(CFixedPoint)0.5'), LessThan_CFixedPoint({value}, '(CFixedPoint)0.75'))",
        f"And(GreaterThanOrEqualTo_CFixedPoint({value}, '(CFixedPoint)0.75'), LessThan_CFixedPoint({value}, '(CFixedPoint)1'))",
        f"EqualTo_CFixedPoint({value}, '(CFixedPoint)1')",
        f"And(GreaterThan_CFixedPoint({value}, '(CFixedPoint)1'), LessThanOrEqualTo_CFixedPoint({value}, '(CFixedPoint)1.5'))",
        f"And(GreaterThan_CFixedPoint({value}, '(CFixedPoint)1.5'), LessThanOrEqualTo_CFixedPoint({value}, '(CFixedPoint)2'))",
        f"GreaterThan_CFixedPoint({value}, '(CFixedPoint)2')",
    )


def _good_cell(indent: str, good: str, consumed: str, scope: str, profile=None) -> list[str]:
    # TEMPORARY DIAGNOSTIC ROUND 5: beta UI chain only; backend values remain current.
    """Supply image, separate country substitution level, and contextual hover."""
    core = CORE if profile is None else profile.goods
    texture = f"{ICON_DIR}/icon_goods_{good}.dds"
    country = "Location.GetOwner.MakeScope" if scope.startswith("Location.") else scope
    multiplier = f"[{country}.ScriptValue('sol_substitute_{good}_display')|2]" if good in core else "1.00"
    tooltip_lines = [f"@{good}! [Localize('{good}')]",
                     f"[Localize('SOL_GOOD_SUB_{good}')]",
                     f"[Localize('SOL_SUB_MULTIPLIER')] {multiplier}",
                     substitution_status(country)]
    if scope.startswith("Location."):
        weight = f"GetVariableFromGlobalVariableMap('sol_market_substitute_weight_{good}', {scope})"
        tooltip_lines.append(f"[SelectLocalization({weight}.IsSet, 'SOL_SUB_PRICE_{good}', 'SOL_SUB_PRICE_PENDING')]")
    # GUI quoted strings cannot escape newlines; the vanilla localization can.
    tooltip = "[Localize('NEWLINE_BREAK')]".join(tooltip_lines)
    out = [
        f"{indent}widget = {{",
        f"{indent}\tsize = {{ {ICON_W} {GOOD_CELL_H} }}",
        f'{indent}\ttooltip = "{tooltip}"',
        f'{indent}\ticon = {{ size = {{ {ICON_W} 18 }} visible = "[{consumed}]" texture = "{texture}" }}',
        f'{indent}\ticon = {{ size = {{ {ICON_W} 18 }} alpha = "{DIM_ALPHA}" '
        f'visible = "[Not({consumed})]" texture = "{texture}" }}',
    ]
    if good in core:
        value = f"{country}.ScriptValue('sol_substitute_{good}_display')"
        ready = f"GreaterThan_CFixedPoint({country}.ScriptValue('sol_substitute_status_display'), '(CFixedPoint)1')"
        for icon, condition in zip(SUBSTITUTION_LEVEL_ICONS, _substitution_level_conditions(value)):
            out.append(f'{indent}\ttext_single = {{ size = {{ {ICON_W} 18 }} autoresize = no fontsize = 14 '
                       f'position = {{ 0 18 }} align = center|nobaseline raw_text = "@{icon}!" '
                       f'visible = "[And({ready}, {condition})]" }}')
    out.append(f"{indent}}}")
    return out


def component_localization(language, goods, *, include_labels=True):
    """Literal GUI scopes keep pending and foreign-country hovers truthful."""
    english=language=='english'
    values={}
    if include_labels:
        values={
            'SOL_SUB_FACTOR_ENGEL':'Engel factor' if english else '恩格尔因子',
            'SOL_SUB_FACTOR_ALLOCATION':'Substitution / price adjustment' if english else '替代／价格调整因子',
            'SOL_SUB_COMPONENT_PENDING':'Components pending / no reference —' if english else '拆分未就绪／无对照金额 —',
            'SOL_SUB_COMPONENT_NOTE':'Engel × substitution/price adjustment = combined factor.\\nBefore the location solver; not actual purchases.' if english else '恩格尔 × 替代／价格调整＝合计需求倍率。\\n地点求解前的统计，不代表实际成交。',
        }
    for context,scope in (('LOCAL','Location.GetOwner.MakeScope'),('PLAYER','Player.MakeScope'),('MAP','Scope.GetCountry.MakeScope')):
        for good in goods:
            values[f'SOL_SUB_COMPONENT_VALUES_{context}_{good}']=(
                f"$SOL_SUB_FACTOR_ENGEL$ [{scope}.ScriptValue('sol_substitute_{good}_engel_display')|2]\\n"
                f"$SOL_SUB_FACTOR_ALLOCATION$ [{scope}.ScriptValue('sol_substitute_{good}_allocation_display')|2]")
    return f'l_{language}:\n'+''.join(f' {key}: "{value}"\n' for key,value in values.items())


def substitution_status(country: str) -> str:
    value = f"{country}.ScriptValue('sol_substitute_status_display')"
    return (f"[SelectLocalization(GreaterThan_CFixedPoint({value}, '(CFixedPoint)1'), "
            f"'SOL_SUB_ACTIVE', SelectLocalization(GreaterThan_CFixedPoint({value}, "
            "'(CFixedPoint)0'), 'SOL_SUB_PENDING', 'SOL_SUB_DISABLED'))]")


def _group_row(indent: str, group: str | None, goods: list[str], variable_map: str, scope: str, profile=None, card_height=None) -> list[str]:
    label = f"SOL_SUBGROUP_{group.upper()}" if group else "SOL_SUBGROUP_UNGROUPED"
    location = scope.startswith("Location.")
    card_w = LOCATION_CARD_W if location else COUNTRY_CARD_W
    icons_per_row = LOCATION_ICONS_PER_ROW if location else COUNTRY_ICONS_PER_ROW
    card_h = GROUP_CARD_H + (GOOD_CELL_H + 1) * ((len(goods) - 1) // icons_per_row)
    if card_height is not None:
        card_h = card_height
    count = "'(int32)0'"
    for good in goods:
        count = f"Add_int32({count}, Select_int32({_consumed_expr(variable_map, good, scope)}, '(int32)1', '(int32)0'))"
    out = [
        f"{indent}sol_group_row = {{",
        f"{indent}\tsize = {{ {card_w} {card_h} }}",
        f"{indent}\tlayoutpolicy_horizontal = fixed",
        f'{indent}\tblockoverride "sol_group_header" {{ size = {{ {card_w - 8} 17 }} layoutpolicy_horizontal = fixed }}',
        f'{indent}\tblockoverride "sol_group_label" {{ size = {{ {card_w - 38} 17 }} text = "{label}" tooltip = "{label}" }}',
        f'{indent}\tblockoverride "sol_group_count" {{ raw_text = "[{count}]/{len(goods)}" }}',
        f'{indent}\tblockoverride "sol_group_progress" {{ size = {{ {card_w - 8} 3 }} max = {len(goods)} value = "[{count}]" }}',
        f'{indent}\tblockoverride "sol_group_icons" {{',
    ]
    for start in range(0, len(goods), icons_per_row):
        row = goods[start : start + icons_per_row]
        out.append(f"{indent}\t\thbox = {{ size = {{ {len(row) * 19 - 1} {GOOD_CELL_H} }} layoutpolicy_horizontal = fixed spacing = 1")
        for good in goods[start : start + icons_per_row]:
            out.extend(_good_cell(f"{indent}\t\t\t", good, _consumed_expr(variable_map, good, scope), scope, profile))
        out.append(f"{indent}\t\t}}")
    out.append(f"{indent}\t}}")
    out.append(f"{indent}}}")
    return out


def _tier_header(indent: str, tier: str) -> list[str]:
    label = f"SOL_SUBTIER_{tier.upper()}"
    texture = TIER_TEXTURES[tier]
    return [
        f"{indent}hbox = {{ size = {{ -1 16 }} layoutpolicy_horizontal = expanding spacing = 5 margin = {{ 0 1 }}",
        f'{indent}\ticon = {{ size = {{ 16 16 }} texture = "gfx/interface/sol_proto/{texture}" texture_density = 2 }}',
        f'{indent}\ttext_single = {{ autoresize = yes fontsize = 11 align = left|nobaseline text = "{label}" }}',
        f"{indent}\texpand = {{}}",
        f"{indent}}}",
    ]


def render_group_columns(goods: list[str], variable_map: str, scope: str, indent: str, profile=None) -> list[str]:
    """Render F-route groups in required, daily, and luxury tiers."""
    members_by_group = GROUP_MEMBERS if profile is None else profile.groups
    primary = PRIMARY_GROUP if profile is None else {good: group for group, members in profile.groups.items() for good in members}
    available = set(goods)
    out: list[str] = []
    for tier, tier_groups in GROUP_TIERS:
        rows = [(group, [good for good in members_by_group[group] if good in available])
                for group in tier_groups]
        rows = [(group, members) for group, members in rows if members]
        if not rows:
            continue
        out.extend(_tier_header(indent, tier))
        for start in range(0, len(rows), 4):
            out.append(f"{indent}hbox = {{")
            out.append(f"{indent}\tlayoutpolicy_horizontal = expanding")
            out.append(f"{indent}\tspacing = 4")
            cards = rows[start : start + 4]
            height = max(GROUP_CARD_H + (GOOD_CELL_H + 1) * ((len(members) - 1) // 6) for _, members in cards) if profile is not None else None
            for group, members in cards:
                out.extend(_group_row(f"{indent}\t", group, members, variable_map, scope, profile, height))
            if len(rows[start : start + 4]) < 4:
                out.append(f"{indent}\texpand = {{}}")
            out.append(f"{indent}}}")
    # Compatibility-only goods have no F group; keep them in a final card row.
    ungrouped = list(dict.fromkeys(good for good in goods if good not in primary))
    if ungrouped:
        cards = [ungrouped[start:start + 6] for start in range(0, len(ungrouped), 6)]
        for start in range(0, len(cards), 4):
            out.append(f"{indent}hbox = {{")
            out.append(f"{indent}\tlayoutpolicy_horizontal = expanding")
            out.append(f"{indent}\tspacing = 4")
            for members in cards[start:start + 4]:
                out.extend(_group_row(f"{indent}\t", None, members, variable_map, scope, profile))
            if len(cards[start:start + 4]) < 4:
                out.append(f"{indent}\texpand = {{}}")
            out.append(f"{indent}}}")
    return out


def group_label_keys() -> list[str]:
    """Every group label key the block can emit, for loc generation."""
    return [f"SOL_SUBGROUP_{group.upper()}" for group in GROUP_ORDER] + ["SOL_SUBGROUP_UNGROUPED"]


def render_goods_vbox(goods: list[str], variable_map: str, scope: str, indent: str, profile=None) -> str:
    """The whole goods vbox, so the compat generators rebuild it instead of patching it.

    The compat submods each add goods (PP adds victuals, JTG adds 30), and goods are now
    grouped, so a good cannot be inserted by line any more - the group it belongs to has
    to be recomputed. Both generators therefore replace the whole vbox with this
    rendering, which keeps all three surfaces identical in structure.
    """
    lines = [
        f"{indent}vbox = {{",
        f"{indent}\tlayoutpolicy_horizontal = expanding",
        f"{indent}\tmargin = {{ 0 2 }}",
        f"{indent}\tspacing = 4",
    ]
    lines.extend(render_group_columns(goods, variable_map, scope, f"{indent}\t", profile))
    lines.append(f"{indent}}}")
    return "\n".join(lines)


def replace_goods_vbox(
    text: str, section_marker: str, goods: list[str], variable_map: str, scope: str, *, profile=None
) -> str:
    """Replace the vbox following `section_marker` with the grouped goods block."""
    marker_index = text.find(section_marker)
    if marker_index < 0:
        raise ValueError(f"Section marker not found: {section_marker}")
    line_end = text.find("\n", marker_index)
    match = re.search(r"(?m)^(?P<indent>[\t ]*)vbox\s*=\s*\{", text[line_end + 1 :])
    if not match:
        raise ValueError(f"Goods vbox not found after {section_marker}")
    vbox_start = line_end + 1 + match.start()
    brace_start = text.index("{", vbox_start)
    depth = 0
    vbox_end = -1
    for index in range(brace_start, len(text)):
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                vbox_end = index
                break
    if vbox_end < 0:
        raise ValueError(f"Unbalanced braces in the goods vbox after {section_marker}")
    rendered = render_goods_vbox(goods, variable_map, scope, match.group("indent"), profile)
    return text[:vbox_start] + rendered + text[vbox_end + 1 :]
