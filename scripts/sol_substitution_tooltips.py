"""Read-only, group-specific second-level tooltips for the four SOL goods grids."""
from __future__ import annotations

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from sol_goods_order import GROUP_MEMBERS, GROUP_TIERS
from sol_goods_ui import ICON_DIR, _consumed_expr, substitution_color_conditions

SCOPES = {
    "hud": "Player.MakeScope",
    "map": "Scope.GetCountry.MakeScope",
    "local": "Location.GetOwner.MakeScope",
}
LABELS = {
    "STATE": ("Consumption", "消费状态"),
    "FACTOR": ("Country Demand Multiplier", "国家需求倍率"),
    "WEIGHT": ("Price Weight", "价格权重"),
    "DEMAND": ("Country Mult.", "国家倍率"),
    "PEERS": ("Substitutes", "同组替代"),
    "CURRENT": ("Current", "当前"),
    "ON": ("#color_green Consumed Nationally#!", "#color_green 本国消费中#!"),
    "OFF": ("#color_gray Not Consumed#!", "#color_gray 本国未消费#!"),
    "MON": ("#color_green Consumed Locally#!", "#color_green 本地市场消费中#!"),
    "MOFF": ("#color_gray Not Consumed#!", "#color_gray 本地市场未消费#!"),
    "WAIT": ("Pending", "替代待刷新"),
    "DISABLED": ("Disabled", "替代已关闭"),
    "PENDING": ("Pending", "待刷新"),
    "HINT": ("Country multipliers will appear after the next update.", "刷新后将显示各商品的国家需求倍率。"),
    "STOP": ("Substitution is off. Country multipliers are hidden.", "替代已关闭，暂不显示国家需求倍率。"),
}


# Membership is determined by the cached weight. Never infer a live market quote.
PRICE_BANDS = (
    (2, "{p} < 0.4×"), (1.5, "0.4 ≤ {p} < 0.65×"), (1.25, "0.65 ≤ {p} < 0.85×"),
    (1, "0.85 ≤ {p} ≤ 1.3×"), (0.75, "1.3 < {p} ≤ 1.7×"),
    (0.5, "1.7 < {p} ≤ 2.3×"), (0.25, "{p} > 2.3×"),
)
for i, (_, band) in enumerate(PRICE_BANDS):
    LABELS[f"BAND_{i}"] = tuple("(" + band.format(p=p) + ")" for p in ("price", "现价"))


def price_band(entry):
    value = entry + ".GetValue"
    choice = "''"
    for i, (weight, _) in reversed(list(enumerate(PRICE_BANDS))):
        test = _compare("EqualTo", value, weight)
        choice = f"Select_CString({test}, Localize('SOL_L2_BAND_{i}'), {choice})"
    return _text(f"[{choice}]", 118, "right", 12, "weak", entry + ".IsSet")


def localization(language):
    index = 0 if language == "english" else 1
    labels = {f"SOL_L2_{key}": pair[index] for key, pair in LABELS.items()}
    for tier, groups in GROUP_TIERS:
        for group in groups:
            category = f"$SOL_SUBTIER_{tier.upper()}$"
            name = f"$SOL_SUBGROUP_{group.upper()}$"
            # Resolve subgroup names after compatibility overrides. Avoid "Luxury (Luxury)".
            caption = name if group == "luxury_goods" else (
                f"{category} ({name})" if language == "english" else f"{category}（{name}）"
            )
            labels[f"SOL_L2_CAPTION_{group.upper()}"] = caption
    for sign in ("malus", "bonus"):
        for level in (1, 2, 3):
            labels[f"SOL_L2_{sign}{level}"] = f"@arrow_{sign}_tier_{level}!"
    return labels


def _title(good):
    return f'''blockoverride "title_icon" {{ icon = {{ size = {{ 36 36 }} texture = "{ICON_DIR}/icon_goods_{good}.dds" }} }}
 blockoverride "tooltip_title_size" {{ minimumsize = {{ 380 -1 }} }}
 blockoverride "title_text" {{ fontsize = 16 text = "{good}" }}'''


def _headers(goods):
    # Instance overrides shield the card from its parent's title, subtitle and margins.
    nested = '''template sol_l2_nested {
 blockoverride "tooltip_content_margin" { margin = { 10 10 } }
 blockoverride "concept_link_obj" {
  text_single = {
   layoutpolicy_horizontal = expanding
   size = { -1 18 }
   autoresize = no
   align = left|nobaseline
   using = Font_Type_Flavor
   fontsize = 12
   block "concept_link" {}
   fonttintcolor = "[ExtraTooltipInfo.GetTintColor]"
   alwaystransparent = yes
  }
 }
}
'''
    return nested + "".join(f'''template sol_l2_header_{good} {{
 using = sol_l2_nested
 {_title(good)}
}}
''' for good in goods)


def _visible(test):
    return f'visible = "[{test}]"' if test else ""


def _text(key, width=None, align="left", size=13, color="high", test="", height=22):
    prop = "raw_text" if "[" in key or key.startswith(("@", "—")) else "text"
    visibility = _visible(test) + " " if test else ""
    policy = "" if width else "layoutpolicy_horizontal = expanding "
    return (f'text_single = {{ {policy}size = {{ {width or -1} {height} }} autoresize = no '
            f'align = {align}|nobaseline fontsize = {size} default_format = "#{color}" '
            f'{visibility}{prop} = "{key}" }}')


def _widget(width, content, test=""):
    visibility = " " + _visible(test) if test else ""
    return f'widget = {{ size = {{ {width} 22 }}{visibility}\n{content}\n}}'


ROW_SIZE = 'blockoverride "row_size" { minimumsize = { -1 22 } maximumsize = { -1 22 } }'


def _field(left, right):
    return f'TooltipManualTableField = {{ {ROW_SIZE} blockoverride "field_content" {{ {left}\n{right} }} }}'


def _compare(op, value, threshold=1):
    return f"{op}_CFixedPoint({value}, '(CFixedPoint){threshold}')"


def _choose(test, yes, no):
    return f"Select_CString({test}, Localize('SOL_L2_{yes}'), Localize('SOL_L2_{no}'))"


def _arrow(value, down):
    op, sign, high, mid = ("LessThan", "malus", .125, .25) if down else ("GreaterThan", "bonus", 8, 4)
    lower = _choose(_compare(op, value, mid), sign + "2", sign + "1")
    return f"[Select_CString({_compare(op, value, high)}, Localize('SOL_L2_{sign}3'), {lower})]"


PRICE_COLORS = (("LessThan", "color_red"), ("GreaterThan", "color_green"), ("EqualTo", "high"))
# Numeric columns share their right edges with the headers.
MULT = 80
PRICE = 44
NAME = 130
GAP = 3


def _row_layers():
    # The 338 px content area starts at the icon. Extend the line 4 px
    # past either end. Start the veil in the gap after the 18 px icon so
    # names, inline arrows, numbers and dashes all retain 42% contrast.
    # Paint the focus tag last so its backing interrupts the line under the text.
    current = _text("SOL_L2_CURRENT", 48, "center", 11, "color_yellow", height=16)
    return f'''type sol_l2_unused = widget {{
 ignore_layout = yes
 alwaystransparent = yes
 parentanchor = center
 size = {{ 346 22 }}
 widget = {{
  parentanchor = right|vcenter
  size = {{ 322 22 }}
  background = {{ using = color_tool_blue_texture alpha = 0.58 }}
 }}
 widget = {{
  ignore_layout = yes
  alwaystransparent = yes
  parentanchor = center
  size = {{ 346 1 }}
  background = {{ using = color_white_texture alpha = 0.52 }}
 }}
}}
type sol_l2_current = widget {{
 ignore_layout = yes
 alwaystransparent = yes
 position = {{ {18 + NAME + GAP * 2} 0 }}
 size = {{ 48 22 }}
 widget = {{
  parentanchor = center
  size = {{ 48 16 }}
  background = {{ using = color_tool_blue_texture }}
 }}
 widget = {{ parentanchor = center size = {{ 48 16 }} {current} }}
}}'''


def _scope_types(scope, groups, goods):
    local = scope == "local"
    prefix = f"sol_l2_{scope}_"
    country = SCOPES[scope]
    status = f"{country}.ScriptValue('sol_substitute_status_display')"
    ready = _compare("GreaterThan", status)
    pending = _compare("GreaterThan", status, 0)
    note = _choose(pending, "HINT", "STOP")
    yield f'''type {prefix}base = sol_l2_base {{
 blockoverride "l2_note" {{
  TooltipTextBlock = {{
   blockoverride "tooltip_minimumsize" {{ minimumsize = {{ 338 -1 }} }}
   {_visible(f"Not({ready})")}
   blockoverride "text" {{ max_width = 338 fontsize = 12 default_format = "#weak" raw_text = "[{note}]" }}
  }}
 }}
}}'''
    price_label = _text("SOL_L2_WEIGHT", 72, "right", 12, "color_yellow") if local else ""
    yield f'''type {prefix}header = TooltipManualTableField {{
 {ROW_SIZE}
 spacing = {GAP}
 blockoverride "field_background" {{ background = {{ using = tooltip_table_field_texture alpha = 0.55 }} }}
 blockoverride "field_content" {{
  {_text("SOL_L2_PEERS", size=13, color="color_yellow")}
{price_label}
  {_text("SOL_L2_DEMAND", MULT, "right", 12, "color_yellow")}
 }}
}}'''

    for good in goods:
        value = f"{country}.ScriptValue('sol_substitute_{good}_display')"
        below, above, neutral = substitution_color_conditions(value)
        numbers = "\n".join(
            _text(f"{arrow}  [{value}|2]×", MULT, "right", 14, color, test)
            for test, color, arrow in (
                (below, "color_red", _arrow(value, True)),
                (above, "color_green", _arrow(value, False)),
                (neutral, "high", "@price_stable!"),
            )
        )
        yield f'type {prefix}value_{good} = widget {{ size = {{ {MULT} 22 }} {_visible(ready)}\n{numbers}\n}}'
        amount = f'{prefix}value_{good} = {{}}'
        off = "[" + _choose(pending, "WAIT", "DISABLED") + "]"
        summary_value = _text(off, MULT, "right", 12, "color_gray", f"Not({ready})")
        summary_value += f'\n{amount}'
        dash = _text("—", MULT, "right", 13, "color_gray", f"Not({ready})")
        demand = _widget(MULT, f"{dash}\n{amount}")
        consumed = (_consumed_expr("sol_market_consumes", good, "Location.GetMarket.MakeScope")
                    if local else _consumed_expr("gls_country_consumes", good, country))
        key = "SOL_L2_M" if local else "SOL_L2_"
        state = f"[SelectLocalization({consumed}, '{key}ON', '{key}OFF')]"
        summary = [
            _field(_text("SOL_L2_STATE"), _text(state, 156, "right")),
            _field(_text("SOL_L2_FACTOR"), _widget(MULT, summary_value)),
        ]
        price = ""
        if local:
            entry = f"GetVariableFromGlobalVariableMap('sol_market_substitute_weight_{good}', Location.GetMarket.MakeScope)"
            missing = f"Not({entry}.IsSet)"
            def prices(width):
                return "\n".join(_text(f"[{entry}.GetValue|2]", width, "right", 13, color,
                                       _compare(op, entry + ".GetValue")) for op, color in PRICE_COLORS)

            yield f'''type {prefix}price_{good} = widget {{
 size = {{ {PRICE} 22 }}
 {_text("—", PRICE, "right", 12, "color_gray", missing)}
 {_widget(PRICE, prices(PRICE), entry + ".IsSet")}
}}'''
            price = f"{prefix}price_{good} = {{}}"
            label = _text("[Location.GetMarket.GetNameWithNoTooltip] [Localize('SOL_L2_WEIGHT')]", size=13)
            wait = _text("SOL_L2_PENDING", PRICE, "right", 12, "color_gray", missing)
            summary.append(f'''TooltipManualTableField = {{ {ROW_SIZE} spacing = 3
 blockoverride "field_content" {{
  {label}
  {wait}
  {_widget(36, prices(36), entry + ".IsSet")}
  {price_band(entry)}
 }}
}}''')

        inactive = f"Not({consumed})"
        icons = "\n".join(f'icon = {{ size = {{ 18 18 }} {_visible(test)} alpha = {alpha} '
                          f'texture = "{ICON_DIR}/icon_goods_{good}.dds" }}'
                          for alpha, test in ((1, consumed), (.33, inactive)))
        # JTG already supplies a localized short chip label. Keep the full title.
        label = "SOL_GOOD_SHORT_precision_instruments" if good == "precision_instruments" else good
        yield f'''type {prefix}row_{good} = TooltipManualTableField {{
 spacing = {GAP}
 {ROW_SIZE}
 blockoverride "field_content" {{
  widget = {{ size = {{ 18 18 }} {icons} }}
  {_text(label, NAME)}
  expand = {{}}
{price}
  {demand}
  sol_l2_unused = {{ {_visible(inactive)} }}
  block "l2_focus_{good}" {{}}
 }}
}}'''
        rows = "\n".join(summary)
        yield f'''type {prefix}item_{good} = {prefix}base {{
 {_title(good)}
 blockoverride "l2_summary" {{ {rows} }}
}}'''

    # Share the ordered table across every current-good variant of the group.
    current = "sol_l2_current = {}"
    for tier, keys in GROUP_TIERS:
        color = "need" if tier == "required" else tier
        for group in keys:
            label = f"SOL_L2_CAPTION_{group.upper()}"
            rows = "\n".join(f" {prefix}row_{good} = {{}}" for good in groups[group])
            yield f"type {prefix}table_{group} = TooltipListRowContent {{\n {prefix}header = {{}}\n{rows}\n}}"
            for good in groups[group]:
                yield f'''type {prefix}{group}_{good} = {prefix}item_{good} {{
 blockoverride "concept_link" {{ default_format = "#sol_tier_{color}" text = "{label}" }}
 blockoverride "l2_table" {{ {prefix}table_{group} = {{ blockoverride "l2_focus_{good}" {{ {current} }} }} }}
}}'''


def outputs(root: Path, profile=None) -> dict[Path, str]:
    groups = GROUP_MEMBERS if profile is None else profile.groups
    goods = sorted({good for members in groups.values() for good in members})
    parts = ['''types SOLSubstitutionL2 {
type sol_l2_base = ContextualTooltipType {
 blockoverride "tooltip_title_size" { minimumsize = { 380 -1 } }
 blockoverride "tooltip_content" {
  TooltipListBase = { blockoverride "tooltip_minimumsize" { minimumsize = { 360 -1 } } TooltipListRowContent = { block "l2_summary" {} } }
  TooltipListBase = { blockoverride "tooltip_minimumsize" { minimumsize = { 360 -1 } } TooltipListRowContent = { block "l2_table" {} } }
  block "l2_note" {}
 }
}''', _row_layers()]
    for scope in SCOPES:
        parts.extend(_scope_types(scope, groups, goods))
    gui = root / "in_game/gui"
    return {
        gui / "SOL_l2_headers.gui": _headers(goods),
        gui / "SOL_substitution_tooltips.gui": "\n".join(parts) + "\n}\n",
    }
