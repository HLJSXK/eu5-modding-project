#!/usr/bin/env python3
"""Render the SOL substitute-group goods block shared by every SOL economy surface.

The surfaces show goods grouped by demand tier and demand group rather than as one
flat lattice: each F-route tier contains labelled group cards with member goods,
so a player reads a shortage straight off the row.

Three consumers rely on this module:

  scripts/gen_sol_ls_gui.py       builds both SOL economy surfaces
  scripts/gen_sol_pp_compat.py    rebuilds the block with silk added and lumber removed
  scripts/gen_sol_jtg_compat.py   rebuilds the block with the 30 JTG goods added

Keeping one renderer means all three agree on cell markup. That matters because the
compat submods re-render this exact block: a shape change here silently breaks them
otherwise.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from sol_engel_ui import TIERS  # noqa: E402
from sol_goods_order import GROUP_ORDER, GROUP_MEMBERS, GROUP_TIERS, PRIMARY_GROUP  # noqa: E402
from sol_substitution import CORE  # noqa: E402

# Goods use fixed-size DDS widgets; substitution levels use native inline icons
# in a separate row below them.
ICON_DIR = "gfx/interface/icons/trade_goods"

# Full and dim icons are mutually exclusive. A translucent copy drawn over an
# opaque original cannot dim it. Static alpha avoids an unverified numeric binding.
DIM_ALPHA = "0.3"
COUNTRY_GOODS_MARKER = "# SOL_UI_SECTION country_goods"

@dataclass(frozen=True)
class GoodsLayout:
    columns: int
    card_w: int
    header_h: int
    padding_x: int
    padding_y: int
    gap: int
    icon: int
    icon_gap: int
    arrow_h: int
    arrow_font: int
    tier_icon: int
    tier_font: int
    tier_h: int
    detail: bool = False

    @property
    def width(self):
        return self.columns * self.card_w + (self.columns - 1) * self.gap

    @property
    def cell_h(self):
        return self.icon + self.arrow_h

    @property
    def card_h(self):
        return 2 * self.padding_y + self.header_h + 1 + self.cell_h

    def height(self, count):
        # The kit inserts one unit of vertical spacing per additional hbox.
        return self.card_h + (self.cell_h + 1) * ((count - 1) // 6)


COMPACT = GoodsLayout(
    columns=4, card_w=122, header_h=18, padding_x=4, padding_y=2, gap=4,
    icon=18, icon_gap=1, arrow_h=18, arrow_font=16, tier_icon=18, tier_font=15, tier_h=24,
)
DETAIL = replace(COMPACT, detail=True)
GOODS_CONTENT_W = COMPACT.width
GOODS_MARGIN = 10
# JTG shows five complete card rows (four extra lines of goods) above the fold.
# Local tooltips use 1px gaps. Country and detail use 2px gaps and a 2px top inset.
LOCAL_SCROLL_HEIGHT = 529
COUNTRY_SCROLL_HEIGHT = 540
DETAIL_SCROLL_HEIGHT = COUNTRY_SCROLL_HEIGHT
SCROLL_GUTTER = 16  # native 12px scrollbar plus 4px clear of the cards
SCROLL_MARGIN = GOODS_MARGIN - SCROLL_GUTTER // 2

SUBSTITUTION_LEVEL_ICONS = (
    'arrow_malus_tier_3', 'arrow_malus_tier_2', 'arrow_malus_tier_1',
    'price_stable',
    'arrow_bonus_tier_1', 'arrow_bonus_tier_2', 'arrow_bonus_tier_3',
)

# Player-facing group names, [english, simp_chinese].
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

TIER_TEXTURES = {label.lower(): icon for _, label, icon, *_ in TIERS}
TIER_STYLES = {label.lower(): (f"bar_engel_{category}.dds", fmt)
               for category, label, _, _, _, fmt in TIERS}


def _consumed_expr(variable_map: str, good: str, scope: str) -> str:
    entry = f"GetVariableFromGlobalVariableMap('{variable_map}_{good}', {scope})"
    return (
        f"GreaterThan_CFixedPoint(Select_CFixedPoint({entry}.IsSet, "
        f"{entry}.GetValue, '(CFixedPoint)0'), '(CFixedPoint)0')"
    )


def substitution_color_conditions(value: str) -> tuple[str, str, str]:
    """Red, green and neutral predicates shared by L1 tints and L2 multipliers."""
    return (
        f"LessThan_CFixedPoint({value}, '(CFixedPoint)0.5')",
        f"GreaterThan_CFixedPoint({value}, '(CFixedPoint)2')",
        f"And(GreaterThanOrEqualTo_CFixedPoint({value}, '(CFixedPoint)0.5'), LessThanOrEqualTo_CFixedPoint({value}, '(CFixedPoint)2'))",
    )


def _substitution_level_conditions(value: str) -> tuple[str, ...]:
    """Classify unrounded country demand m with ties in the milder band.

    m < 0.125, [0.125, 0.25), [0.25, 0.5), neutral [0.5, 2],
    (2, 4], (4, 8], m > 8.
    """
    below, above, neutral = substitution_color_conditions(value)
    return (
        f"LessThan_CFixedPoint({value}, '(CFixedPoint)0.125')",
        f"And(GreaterThanOrEqualTo_CFixedPoint({value}, '(CFixedPoint)0.125'), LessThan_CFixedPoint({value}, '(CFixedPoint)0.25'))",
        f"And(GreaterThanOrEqualTo_CFixedPoint({value}, '(CFixedPoint)0.25'), {below})",
        neutral,
        f"And({above}, LessThanOrEqualTo_CFixedPoint({value}, '(CFixedPoint)4'))",
        f"And(GreaterThan_CFixedPoint({value}, '(CFixedPoint)4'), LessThanOrEqualTo_CFixedPoint({value}, '(CFixedPoint)8'))",
        f"GreaterThan_CFixedPoint({value}, '(CFixedPoint)8')",
    )


def _good_cell(indent: str, good: str, consumed: str, scope: str, profile=None, *, group, layout=COMPACT) -> list[str]:
    """Supply image, separate country substitution level, and contextual hover."""
    core = CORE if profile is None else profile.goods
    texture = f"{ICON_DIR}/icon_goods_{good}.dds"
    country = "Location.GetOwner.MakeScope" if scope.startswith("Location.") else scope
    context = {"Player.MakeScope": "hud", "Scope.GetCountry.MakeScope": "map",
               "Location.GetMarket.MakeScope": "local"}[scope]
    # The enclosing group is authoritative even when this good occurs in several rows.
    hover = (f"tooltipwidget = {{ sol_l2_{context}_{group}_{good} = {{ using = sol_l2_header_{good} }} }}"
             if group else f'tooltip = "{good}"')
    w = layout.icon
    passthrough = "alwaystransparent = yes " if layout.detail else ""
    hit = " alwaystransparent = no" if layout.detail else ""
    out = [
        f"{indent}widget = {{",
        f"{indent}\tsize = {{ {w} {layout.cell_h} }}{hit}",
        f'{indent}\t{hover}',
    ]
    if good in core:
        value = f"{country}.ScriptValue('sol_substitute_{good}_display')"
        ready = f"GreaterThan_CFixedPoint({country}.ScriptValue('sol_substitute_status_display'), '(CFixedPoint)1')"
        # Paint behind both rows. Disabled, pending and neutral cells have no tint.
        below, above, _ = substitution_color_conditions(value)
        for changed, color in ((below, "red"), (above, "light_green")):
            out.append(f'{indent}\twidget = {{ size = {{ {w} {layout.cell_h} }} alwaystransparent = yes '
                       f'visible = "[And({ready}, {changed})]" '
                       f'background = {{ using = color_{color}_texture alpha = 0.18 }} }}')
    out.extend([
        f'{indent}\ticon = {{ {passthrough}size = {{ {w} {w} }} visible = "[{consumed}]" texture = "{texture}" }}',
        f'{indent}\ticon = {{ {passthrough}size = {{ {w} {w} }} alpha = "{DIM_ALPHA}" '
        f'visible = "[Not({consumed})]" texture = "{texture}" }}',
    ])
    if good in core:
        for icon, condition in zip(SUBSTITUTION_LEVEL_ICONS, _substitution_level_conditions(value)):
            font, alpha = (12, 0.28) if icon == "price_stable" else (layout.arrow_font, 1)
            out.append(f'{indent}\ttext_single = {{ {passthrough}size = {{ {w} {layout.arrow_h} }} autoresize = no '
                       f'fontsize = {font} alpha = {alpha} position = {{ 0 {w} }} '
                       f'align = center|nobaseline raw_text = "@{icon}!" '
                       f'visible = "[And({ready}, {condition})]" }}')
    out.append(f"{indent}}}")
    return out


def _group_row(indent, group, goods, variable_map, scope, profile, layout, card_h):
    label = f"SOL_SUBGROUP_{group.upper()}" if group else "SOL_SUBGROUP_UNGROUPED"
    card_w = layout.card_w
    inner = card_w - 2 * layout.padding_x
    header_h = layout.header_h
    out = [
        f"{indent}sol_group_row = {{",
        f"{indent}\tsize = {{ {card_w} {card_h} }}",
        f"{indent}\tlayoutpolicy_horizontal = fixed",
        f'{indent}\tblockoverride "sol_group_style" {{ margin = {{ {layout.padding_x} {layout.padding_y} }} }}',
        f'{indent}\tblockoverride "sol_group_header" {{ size = {{ {inner} {header_h} }} layoutpolicy_horizontal = fixed }}',
        f'{indent}\tblockoverride "sol_group_label" {{ size = {{ {inner} {header_h} }} fontsize = 13 text = "{label}" }}',
        f'{indent}\tblockoverride "sol_group_icons" {{',
    ]
    for start in range(0, len(goods), 6):
        row = goods[start:start + 6]
        width = len(row) * (layout.icon + layout.icon_gap) - layout.icon_gap
        out.append(f"{indent}\t\thbox = {{ size = {{ {width} {layout.cell_h} }} layoutpolicy_horizontal = fixed spacing = {layout.icon_gap}")
        for good in row:
            out.extend(_good_cell(f"{indent}\t\t\t", good, _consumed_expr(variable_map, good, scope),
                                  scope, profile, group=group, layout=layout))
        out.append(f"{indent}\t\t}}")
    # Keep icons top-aligned when a neighbouring card needs more rows.
    if card_h > layout.height(len(goods)):
        out.append(f"{indent}\t\texpand = {{}}")
    out.append(f"{indent}\t}}")
    out.append(f"{indent}}}")
    return out


def _tier_header(indent: str, tier: str, layout: GoodsLayout) -> list[str]:
    label = f"SOL_SUBTIER_{tier.upper()}"
    fill, fmt = TIER_STYLES[tier]
    art = "gfx/interface/sol_proto"
    w, h, icon = layout.width, layout.tier_h, layout.tier_icon
    padding = 8
    text_x = padding + icon + 6
    return [
        f'{indent}widget = {{ name = "sol_tier_{tier}" size = {{ {w} {h} }} alwaystransparent = yes',
        f'{indent}\tbackground = {{ using = tooltip_table_field_texture alpha = 0.5 }}',
        f'{indent}\ticon = {{ size = {{ {w} {h} }} texture = "{art}/{fill}" alpha = 0.09 }}',
        f'{indent}\ticon = {{ position = {{ 0 {h - 1} }} size = {{ {w} 1 }} texture = "{art}/{fill}" alpha = 0.45 }}',
        f'{indent}\ticon = {{ position = {{ {padding} {(h - icon) // 2} }} size = {{ {icon} {icon} }} texture = "{art}/{TIER_TEXTURES[tier]}" texture_density = 2 }}',
        f'{indent}\ttext_single = {{ position = {{ {text_x} 0 }} size = {{ {w - text_x - padding} {h} }} autoresize = no '
        f'using = Font_Type_Headers fontsize = {layout.tier_font} align = left|nobaseline default_format = "#{fmt}" text = "{label}" }}',
        f"{indent}}}",
    ]


def render_group_columns(goods: list[str], variable_map: str, scope: str, indent: str, profile=None, *, layout=COMPACT) -> list[str]:
    """Render F-route groups in required, daily, and luxury tiers."""
    members_by_group = GROUP_MEMBERS if profile is None else profile.groups
    primary = PRIMARY_GROUP if profile is None else {good: group for group, members in profile.groups.items() for good in members}
    available = set(goods)
    out: list[str] = []
    def append_cards(rows):
        for start in range(0, len(rows), layout.columns):
            cards = rows[start:start + layout.columns]
            height = max(layout.height(len(members)) for _, members in cards)
            out.append(f"{indent}hbox = {{ layoutpolicy_horizontal = expanding spacing = {layout.gap}")
            for group, members in cards:
                out.extend(_group_row(f"{indent}\t", group, members, variable_map, scope,
                                      profile, layout, height))
            if len(cards) < layout.columns:
                out.append(f"{indent}\texpand = {{}}")
            out.append(f"{indent}}}")

    for tier, tier_groups in GROUP_TIERS:
        rows = [(group, [good for good in members_by_group[group] if good in available])
                for group in tier_groups]
        rows = [(group, members) for group, members in rows if members]
        if rows:
            if out:
                # With the vbox gaps on both sides, leave 4 px locally and 6 px on country pages.
                out.append(f"{indent}widget = {{ size = {{ 1 2 }} }}")
            out.extend(_tier_header(indent, tier, layout))
            append_cards(rows)
    ungrouped = list(dict.fromkeys(good for good in goods if good not in primary))
    append_cards([(None, ungrouped[start:start + 6]) for start in range(0, len(ungrouped), 6)])
    return out


def group_label_keys() -> list[str]:
    """Every group label key the block can emit, for loc generation."""
    return [f"SOL_SUBGROUP_{group.upper()}" for group in GROUP_ORDER] + ["SOL_SUBGROUP_UNGROUPED"]


def render_goods_vbox(goods: list[str], variable_map: str, scope: str, indent: str, profile=None, *, layout=COMPACT, tight=False) -> str:
    """The whole goods vbox, so the compat generators rebuild it instead of patching it.

    The compat submods each add goods (PP adds silk, JTG adds 30), and goods are now
    grouped, so a good cannot be inserted by line any more - the group it belongs to has
    to be recomputed. Both generators therefore replace the whole vbox with this
    rendering, which keeps all three surfaces identical in structure.
    """
    tight = tight or (scope.startswith("Location.") and not layout.detail)
    lines = [
        f"{indent}vbox = {{",
        f"{indent}\tlayoutpolicy_horizontal = expanding",
        f"{indent}\tmargin = {{ 0 {0 if tight else 2} }}",
        f"{indent}\tspacing = {1 if tight else 2}",
    ]
    lines.extend(render_group_columns(goods, variable_map, scope, f"{indent}\t", profile, layout=layout))
    lines.append(f"{indent}}}")
    return "\n".join(lines)


def replace_goods_vbox(
    text: str, section_marker: str, goods: list[str], variable_map: str, scope: str, *, profile=None, layout=COMPACT,
    scroll_height=None, tight=False,
) -> str:
    """Replace the vbox following `section_marker` with the grouped goods block."""
    if text.count(section_marker) != 1:
        raise ValueError(f"Expected one goods section marker: {section_marker}")
    marker_index = text.index(section_marker)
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
    indent = match.group("indent")
    prefix = text[:vbox_start]
    if scroll_height or tight:
        # Keep the native 20px horizontal budget, including any scroll gutter.
        local = scope.startswith("Location.")
        mx = SCROLL_MARGIN if scroll_height else GOODS_MARGIN
        my = 2 if local else (5 if tight else 10)
        margin = f'blockoverride "tooltip_content_margin" {{ margin = {{ {mx} {my} }} }}'
        header = prefix.rindex('blockoverride "tooltip_content"', 0, marker_index)
        if local:
            header = prefix.rindex('blockoverride "tooltip_content_margin"', 0, header)
            prefix = prefix[:header] + margin + prefix[prefix.index("\n", header):]
        else:
            prefix = prefix[:header] + margin + "\n\t\t" + prefix[header:]
    if scroll_height:
        # Keep the original marker followed by a vbox on all country pages.
        inner = render_goods_vbox(goods, variable_map, scope, indent + "\t\t\t", profile, layout=layout)
        rendered = (f'{indent}vbox = {{ layoutpolicy_horizontal = expanding\n'
                    f'{indent}\tscrollbox = {{ size = {{ {layout.width + SCROLL_GUTTER} {scroll_height} }}\n'
                    f'{indent}\t\tblockoverride "scrollbox_content" {{ margin_right = {SCROLL_GUTTER}\n'
                    f'{inner}\n{indent}\t\t}}\n{indent}\t}}\n{indent}}}')
    else:
        rendered = render_goods_vbox(goods, variable_map, scope, indent, profile, layout=layout, tight=tight)
    return prefix + rendered + text[vbox_end + 1 :]
