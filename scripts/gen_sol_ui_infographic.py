"""Render SOL's bilingual interface showcase directly from the stable GUI overlay."""
import argparse
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.dont_write_bytecode = True

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/sol_ui_20261222_16x9.png"
OUTPUTS = {"zh": OUT, "en": OUT.with_stem(OUT.stem + "_en")}
LANGUAGES = {"zh": "simp_chinese", "en": "english"}
SCALE = 2
COFFEE_HEIGHT = 880
RULE_GOLD = (174, 144, 89, 255)
GUIDE_GOLD = (255, 215, 117, 255)
LEFT, RIGHT, OUTER_WIDTH = 470, 2090, 840
TOP, BOTTOM = 210, 1303
NATION, WORLD = 9.3, 7.6


def tier(standard):
    return 2 if standard > WORLD * 1.33 else int(standard >= WORLD * .75)


def country_weights(scenarios):
    return dict(scenarios.SUB_MULTIPLIERS, fish=1.3, livestock=.82, coal=1.55,
                lumber=.78, pottery=1.18, glass=.89, fine_cloth=1.24, coffee=1.2,
                tea=.72, gems=1.35, jewelry=.91, horses=1.15, fur=.87, pepper=1.32)


class Panel(NamedTuple):
    name: str
    center: int
    width: int
    zh: str
    en: str
    # Native extent, text labels and inline icons in each language.
    expected: tuple[int, int, int, int]


PANELS = (
    Panel("hud", LEFT, OUTER_WIDTH, "", "", (570, 36, 4, 8)),
    Panel("power", LEFT, 740, "", "", (500, 64, 3, 0)),
    Panel("engel", LEFT, 740, "HUD 二级恩格尔提示", "HUD to Engel Tooltip", (440, 475, 45, 21)),
    Panel("coffee", 1280, 708, "咖啡馆时代", "Age of Coffeehouses", (570, 880, 33, 0)),
    Panel("location_window", RIGHT, OUTER_WIDTH, "", "", (570, 160, 11, 1)),
    Panel("living_standard", RIGHT, OUTER_WIDTH, "地点框直达生活水平", "In-Window Detail Toggle",
          (520, 459, 41, 10)),
)


def national_budget(scenarios, loc):
    """Offline example for the HUD total. The two tables have different denominators."""
    from gen_sol_ls_gui import _goods_names
    from sol_engel_ui import POOLS, demo_snapshot, good_tier_ids
    from sol_substitution import HUD_GOODS_LIMIT

    budget = demo_snapshot("country", "total")
    funds = float(budget["total"])
    # A small market so the full sorted list fits the native scroll area.
    amounts = dict(wheat=15240, cloth=10480, wine=8420, lumber=7840, coffee=6440,
                   furniture=5780, salt=4360, pepper=3910)
    allocated = sum(amounts.values())
    tiers = good_tier_ids(amounts)
    values = {
        "sol_engel_ready_display": 1, "sol_engel_target_goods_ready_display": 1,
        "sol_engel_total_sum_display": funds, "sol_engel_total_basket_display": float(budget["basket"]),
        "sol_engel_total_allocated_sum_display": allocated,
    }
    # SOL_country_substitute_values uses half the track for -100..0% and half for 0..200%.
    for pool in ("total", *POOLS):
        snapshot = budget if pool == "total" else demo_snapshot("country", pool)
        ratio = float(snapshot["y"] or 0)
        balance = ratio - 1 if snapshot["basket"] else 0
        positive = min(2, max(0, balance)) / 2
        negative = min(1, max(0, -balance))
        left = int((1 + positive - negative) * 5000)
        fields = dict(funds=float(snapshot["total"]), basket=float(snapshot["basket"]), y=ratio,
                      balance=balance, positive=positive, negative=negative,
                      cursor_left=left, cursor_right=10000-left)
        values.update({f"sol_pp_{pool}_{k}_display": v for k, v in fields.items()})
    for name, amount in zip(("need", "daily", "luxury"), budget["amounts"], strict=True):
        values[f"sol_engel_total_{name}_display"] = float(amount)
        values[f"sol_engel_total_{name}_share_display"] = float(amount) / funds

    rows = []
    for good in sorted(amounts, key=amounts.get, reverse=True):
        label = loc.get(good)
        if not label or label == good:
            raise ValueError(f"Missing goods localization: {good}")
        rows.append({"__type__": "Scope", "GetGoods": {
            "__type__": "Goods", "MakeScope": good, "GetIcon": f"@{good}!",
            "GetNameWithNoTooltip": label,
        }})
    divisors = {"amounts": 1, "shares": allocated, "bars": max(amounts.values())}
    weights = country_weights(scenarios)
    goods = [k for k in _goods_names() if weights.get(k, 1) > 1][:HUD_GOODS_LIMIT]
    yoy = .062
    hud = dict(sol_ls_sol=NATION, sol_ls_tier=tier(NATION), sol_ls_sol_yoy=yoy,
               sol_ls_sol_yoy_class=2 if yoy >= .05 else 1, sol_ls_rank=24)
    hud.update({f"sol_sub_hud_good_{i}": loc.get(f"SOL_LSHUD_GOOD_ICON_{good}")
                for i, good in enumerate(goods, 1)})
    return [
        (r"LeftView\.(?:IsShown|IsSideAttached)", False),
        (r"Player\.MakeScope\.ScriptValue\('sol_ls_hud_enabled'\)", 1),
        (r"Player\.MakeScope\.ScriptValue\('sol_substitute_status_display'\)", 2),
        (r"Player\.MakeScope\.GetVariable\('(\w+)'\)\.IsSet", lambda m: m[1] in hud),
        (r"Player\.MakeScope\.GetVariable\('(\w+)'\)\.(?:GetValue|GetFlagName)", lambda m: hud[m[1]]),
        (r"GetGlobalVariable\('sol_ls_rank_count'\)\.IsSet", True),
        (r"GetGlobalVariable\('sol_ls_rank_count'\)\.GetValue", 187),
        (r"ExtraTooltipInfo\.GetUIAction", {"__type__": "UIAction"}),
        (r"UIAction\.HasAnyClickModifierAvailable", False),
        (r"Player\.MakeScope\.ScriptValue\('((?:sol_pp_|sol_engel_)\w+)'\)", lambda m: values[m[1]]),
        (r"Player\.MakeScope\.GetList\(Select_CString\(GreaterThan_CFixedPoint\("
         r"Player\.MakeScope\.ScriptValue\('sol_engel_target_goods_ready_display'\),"
         r"'\(CFixedPoint\)0'\),'sol_engel_total_goods_order','sol_engel_empty_goods_order'\)\)", rows),
        (r"Player\.MakeScope\.GetVariableFromVariableMap\('sol_engel_total_goods_(amounts|shares|bars)',"
         r"'(\w+)'\)\.GetValue", lambda m: amounts[m[2]] / divisors[m[1]]),
        (r"GetVariableFromGlobalVariableMap\('sol_engel_goods_tier','(\w+)'\)\.GetValue",
         lambda m: tiers[m[1]]),
    ] + scenarios.COMMON


def hud_path(gui, db, ex):
    """Follow the actual nested attachments, including the country's L2 header."""
    path, node = gui.find_root(db, "SOL_lshud.gui", name="sol_lshud4_root")
    root = ex.build(node.key, node.value, {}, path, node.line)
    row, = (e for e in gui.walk(root) if e.props.get("name") == "sol_lshud4_row")
    button, = (e for e in gui.walk(row) if e.props.get("name") == "sol_lshud4_section_2")
    power = ex.build_lazy(button.tooltipwidget)
    total, = (e for e in gui.walk(power) if e.props.get("name") == "sol_balance_total_row")
    engel = ex.build_lazy(total.tooltipwidget)
    if (Path(path).resolve() != ROOT / "src/stable/in_game/gui/SOL_lshud.gui"
            or any(e.props.get("alwaystransparent") != "no" for e in (button, total))
            or not any(n.key == "using" and n.value == "sol_budget_header_country_total"
                       for n in total.tooltipwidget[1])
            or not any(n.key == "using" and n.value == "sol_l2_nested"
                       for n in db.templates["sol_budget_header_country_total"])
            or power.typename != "ContextualTooltipType" or engel.typename != "sol_engel_country_total_tooltip"):
        raise ValueError("Unexpected HUD tooltip path")
    index_table(gui, engel)
    return root, row, button, power, total, engel


def index_table(gui, root):
    # The engine supplies row indices for data models. Static formula rows also
    # need their sibling index for the native alternating table background.
    for parent in gui.walk(root):
        for index, child in enumerate(parent.children):
            if child.typename == "TooltipManualTableField":
                child.ctx_item = {"PdxGuiWidget.GetIndexInParent": index}


def check_country(hud, power, engel):
    """Compare the actual formatted strings at all three levels, including rounding."""
    funds, basket = 69585.90, 46230.00
    ratio = funds / basket
    balance = f"{ratio-1:+.1%}"
    pair = f"{funds:.2f} / {basket:.2f}"
    if (hud != [f"{NATION:.2f}", "+6.2%", balance, "24 / 187"]
            or power[-2:] != [balance, pair] or engel[12] != f"{funds:.2f}"
            or engel[15] != f"{pair}  ({funds-basket:+.2f} )"
            or engel[17] != f"F / B = {ratio:.3f}×   (y − 1 = {balance})"
            or round(sum(float(v) for v in engel[4:11:3]), 2) != funds):
        raise ValueError(f"Inconsistent HUD / national budget: {hud}, {power}, {engel[:18]}")


def vienna(scenarios, tab, lang, *, opened=True):
    """A prosperous city. Population is in thousands except for the four display getters."""
    estates = {
        # Local population, local standard, national standard for this estate
        "nobles": (2, 39.4, 34.2), "clergy": (3, 19.8, 21.1),
        "burghers": (15, 16.6, 13.2), "commoners": (44, 8.4, 6.7),
    }
    population = sum(p for p, _, _ in estates.values())
    standard = sum(p * s for p, s, _ in estates.values()) / population
    values = {
        "local_sol_population_sum": population,
        "sol_detail_tier": tier(standard),
        "sol_detail_migration": min(.5, standard * .02), "sol_detail_growth": 1,
    }
    for estate, (pop, local, _) in estates.items():
        key = {"nobles": "noble", "commoners": "commoner"}.get(estate, estate)
        values[f"local_{key}_pop_display"] = pop * 1000
        values[f"sol_detail_{estate}_sol"] = local
    # Active market with imported luxuries. Keep neutral goods and some unavailable imports.
    weights = country_weights(scenarios)
    city = "维也纳" if lang == "zh" else "Vienna"
    return [
        (r"LocationView\.GetLocation", {"__type__": "Location"}),
        (r"Location\.(?:HasOwner|IsValid)", True),
        (r"(?:Location|Market)\.GetNameWithNoTooltip", city),
        (r"Location\.GetRankAndName", city + "城市" if lang == "zh" else "City of " + city),
        (r"Province(?:Definition)?\.GetNameWithNoTooltip", "下奥地利" if lang == "zh" else "Lower Austria"),
        (r"Location\.GetTotalPopulation", f"{population:.1f}K"),
        (r"Location\.GetCapacityPercentage", population / 100),
        (r"LocationView\.Vars\.Exists\('sol_detail_open'\)", opened),
        (r"LocationView\.Vars\.Exists\('tv_location_wonders_open'\)", False),
        (r"LocationView\.Vars\.(?:NotExistOrHasValue|HasValue)\('sol_detail_tab','(\w+)'\)",
         lambda m: m[1] == tab),
        (r"Location\.MakeScope\.GetVariable\('sol_location_(?:sol|\w+_liquid_funds)'\)\.IsSet", True),
        (r"Location\.MakeScope\.GetVariable\('sol_location_sol'\)\.GetValue", standard),
        (r"Location\.GetOwner\.MakeScope\.GetVariable\('sol_ls_sol(?:_\w+)?'\)\.IsSet", True),
        (r"Location\.GetOwner\.MakeScope\.GetVariable\('sol_ls_sol'\)\.GetValue", NATION),
        (r"Location\.GetOwner\.MakeScope\.GetVariable\('sol_ls_sol_(\w+)'\)\.GetValue",
         lambda m: estates[m[1]][2]),
        (r"GetGlobalVariable\('sol_ls_world_sol'\)\.IsSet", True),
        (r"GetGlobalVariable\('sol_ls_world_sol'\)\.GetValue", WORLD),
        (r"Location\.MakeScope\.ScriptValue\('(\w+)'\)", lambda m: values[m[1]]),
        (r"Location\.GetOwner\.MakeScope\.ScriptValue\('sol_substitute_status_display'\)", 2),
        (r"Location\.GetOwner\.MakeScope\.ScriptValue\('sol_substitute_(\w+)_display'\)",
         lambda m: weights.get(m[1], 1)),
        (r"GetVariableFromGlobalVariableMap\('sol_market_consumes_(\w+)',.*\)\.GetValue",
         lambda m: int(m[1] not in {"camels", "elephants", "potato", "maize", "chili"})),
    ] + scenarios.location()


def location_contexts():
    """Additional typed contexts traversed by the current stable lateral view."""
    return [
        (r"Location\.Get(Province|ProvinceDefinition|Market|Topography|Vegetation|Climate)",
         lambda m: {"__type__": m[1]}),
        (r"Location\.GetOwner", {"__type__": "Country"}),
        (r"GetCountryCoatOfArms\(Country\.Self\)", {"__type__": "CoatOfArmsWrapper"}),
        (r"Location\.GetSoundTollController", None),  # Inland city
        (r"LocationView\.GetFirstConstructionInQueue\('\(int32\)([1-6])'\)",
         lambda m: {"__type__": "Construction"} if m[1] == "3" else None),
        (r"Location\.GetPopulationChart\.GetPopsPiechartWidget", {"__type__": "PopsPiechartWidget"}),
        (r"LocationPopItem", {"__type__": "LocationPopItem"}),
        (r"LocationPopItem\.GetLocation", {"__type__": "Location"}),
        (r"LocationPopItem\.GetPop", {"__type__": "Pop"}),
        (r"Location\.GetMigrationChangeCompact", "+40"),
        (r"Province\.Is(?:RiskOfStarving|Starving)", False),
        (r"Location\.GetController\.Is(?:Allied|Neutral)", False),
        (r"Player\.IsEnemy\(Location\.GetController\.Self\)", False),
        (r"CanSelect(?:Prev|Next)RelevantLocation\(Location\.Self\)", True),
    ]


def location_root(gui, db, ex):
    # SOL-only playset. Great Projects' optional queue close action has no target
    # when its panel is absent. This hook has no widget or visual properties.
    if "tv_location_wonders_panel" not in db.types:
        db.templates.setdefault("tv_location_wonders_close_on_queue", [])
    path, node = gui.find_root(db, "in_game/gui/location_window.gui", "lateralview", "location_window")
    if Path(path).resolve() != ROOT / "src/stable/in_game/gui/location_window.gui":
        raise ValueError(f"Unexpected location window: {path}")
    return ex.build(node.key, node.value, {}, path, node.line)


def entry_geometry(gui, db, root):
    card, = (e for e in gui.walk(root) if e.typename == "location_card" and e.w)
    button, = (e for e in gui.walk(card) if e.typename == "sol_location_living_standard_button")
    icon, = (e for e in gui.walk(button) if e.props.get("name") == "stat_sol_living_standard")
    action, = (n for n in db.types[button.typename] if n.key == "action_tooltip")
    if not {("click_type", "left"), ("click_mode", "single"),
            ("on_action", "[LocationView.Vars.Toggle('sol_detail_open')]")}.issubset(
                (n.key, n.value) for n in action.value if not n.is_block()):
        raise ValueError("SOL button no longer opens the detail panel on left click")
    scene, = (e for e in gui.walk(root) if e.kind == "ecs_scene_viewer_widget" and e.w)
    # Retain the complete native lower bevel, stopping before the 3D viewport's top trim.
    bottom = round(card.y + card.h) + 2
    if (bottom >= scene.y or (button.w, button.h) != (82, 30) or (icon.w, icon.h) != (22, 22)
            or button.y + button.h > card.y + card.h):
        raise ValueError("Location card no longer fits above the scene")
    bounds = button.x, button.y, button.x + button.w, button.y + button.h
    for child in gui.walk(root):
        if child.kind in {"icon", "textbox", "button", "progressbar"} and child.w and child.h:
            if child.y < bottom < child.y + child.h:
                raise ValueError(f"Location crop cuts {child.typename}")
    if min(icon.x - bounds[0], icon.y - bounds[1], bounds[2] - icon.x - icon.w,
           bounds[3] - icon.y - icon.h) < 3:
        raise ValueError("SOL icon too close to the highlight")
    return bottom, bounds


def check_vienna(entry, detail, lang):
    """Compare final UI strings, including the overview and the table's total row."""
    city, tier = ("维也纳", "高") if lang == "zh" else ("Vienna", "High")
    if (city not in entry[0] or entry[6] != city or city not in entry[8] or city not in detail[0]
            or entry[-2:] != ["11.8", "64.0K"] or detail[6] != entry[-2]
            or not detail[5].endswith(tier) or detail[16] + "K" != entry[-1]
            or detail[17] != entry[-2] or detail[8] != detail[18] or detail[8] != "+2.5"):
        raise ValueError("Vienna location card and living standard figures disagree")
    people = [float(v) for v in detail[20:36:4]]
    standards = [float(v) for v in detail[21:36:4]]
    mean = sum(p*s for p, s in zip(people, standards, strict=True)) / sum(people)
    if sum(people) != float(detail[16]) or f"{mean:.1f}" != detail[17]:
        raise ValueError("Estate figures do not match the displayed population and standard")


def control_bounds(control):
    return control.x, control.y, control.x + control.w, control.y + control.h


def check_entry_ink(eng, control, expected, extra=()):
    # Check text, inline icons, and the native non-text artwork before scaling.
    l, t, r, b = map(eng.px, control)
    inside = []
    for label, (a, c, d, e) in eng.ink:
        if l < d and a < r and t < e and c < b:
            if min(a-l, c-t, r-d, b-e) < 3*SCALE:
                raise ValueError(f"Highlight too close to {label!r} at {(a,c,d,e)}")
            inside.append(label)
    if inside != expected:
        raise ValueError(f"Wrong highlighted readout: {inside}, expected {expected}")
    for item in extra:
        a, c, d, e = map(eng.px, control_bounds(item))
        if min(a-l, c-t, r-d, b-e) < 3*SCALE:
            raise ValueError(f"Highlight too close to {item.kind}")


def render_panels(lang, audit):
    # Keep the SOL scenario adapter ahead of the shared renderer's generic run.py.
    sys.path.insert(0, str(ROOT / "ai_gui_assessment/renderer"))
    import run as gui
    from eu5_gui_renderer import text
    from eu5_gui_renderer.paths import LANGUAGE, MOD
    from gen_sol_perf_infographic import FORBIDDEN_MARKS, TEXTURES

    if LANGUAGE != LANGUAGES[lang] or MOD != (ROOT / "src/stable").resolve():
        raise ValueError(f"Wrong GUI overlay or language: {MOD}, {LANGUAGE}")

    class CheckedEngine(gui.Engine):
        """Inspect the final font runs and actual ink layers without changing the renderer."""
        current = None

        def _progressbar(self, el, *args):
            texture = el.props.get("progresstexture", "")
            if "/bar_engel_" in texture:
                self.goods_bars.append(texture)
            super()._progressbar(el, *args)

        def richtext(self, *args, **kwargs):
            self.last_run = super().richtext(*args, **kwargs)
            return self.last_run

        def _text(self, el, *args):
            self.current = el
            super()._text(el, *args)
            self.current = None

        def _paste(self, img, layer, x, y, clip, mask=None):
            if self.current is not None and self.last_run.items:
                self.check_text(img, layer, x, y, clip)
            super()._paste(img, layer, x, y, clip, mask)

        def check_text(self, img, layer, x, y, clip):
            # Only the native location header is published. Check ink at the cut,
            # including anything drawn upwards out of a widget below the crop.
            if entry and self.current.y >= height:
                if self.px(y) < self.px(height) and layer.crop(
                        (0, 0, layer.width, self.px(height)-self.px(y))).getbbox():
                    raise ValueError("Text below the location card entered the crop")
                return
            words = []
            for _, _, kind, token, style, _ in self.last_run.items:
                if kind == "icon":
                    icon = TEXTURES.load(token["texture"])
                    if icon is None or not icon.getbbox():
                        raise ValueError(f"Empty text icon: {token}")
                    if name != "power" or total.y <= self.current.y < total.y + total.h:
                        self.inline += 1
                    continue
                words.append(token)
                latin, cjk = text.style_font(style, self.scale)
                for fallback, part in text.split_script(token, latin):
                    face = cjk if fallback else latin
                    for char in set(part.strip()):
                        if not text.has_glyph(face, char) or not face.getmask(char).getbbox():
                            raise ValueError(f"Missing UI glyph: {char!r} in {face.path}")
            label = "".join(words).strip()
            if (FORBIDDEN_MARKS.intersection(label) or re.search(r"(?<!\S)\.+(?!\S)|[_@$#\[\]�]", label)
                    or (lang == "en" and re.search(r"[\u3400-\u9fff]", label))):
                raise ValueError(f"Bad UI label: {label!r}")
            if label:
                self.labels.append(label)
            # Include inline icon-only runs. Ignore the soft fringe of the game's text glow.
            ink = layer.getchannel("A").point(lambda a: 255 if a >= 32 else 0).getbbox()
            if not ink:
                raise ValueError(f"Empty text layer: {label!r}")
            l, t, r, b = (v + self.px(offset) for v, offset in zip(ink, (x, y, x, y)))
            cx, cy, cw, ch = map(self.px, clip) if clip else (0, 0, *img.size)
            if not (max(0, cx) <= l < r <= min(img.width, cx+cw)
                    and max(0, cy) <= t < b <= min(height*SCALE, cy+ch)):
                raise ValueError(f"Clipped UI text: {label!r} {(l, t, r, b)}")
            for other, (a, c, d, e) in self.ink:
                if l < d and a < r and t < e and c < b:
                    raise ValueError(f"UI overlap: {label!r} / {other!r}")
            self.ink.append((label, (l, t, r, b)))

    db, loc = gui.GuiDB(), gui.Loc()
    formats, icons = gui.Formats(), gui.TextIcons()
    national = national_budget(gui.scenarios, loc)
    hud_log = []
    hud_ex = gui.Expander(db, hud_log)
    screen, row, section, power, total, engel = hud_path(gui, db, hud_ex)
    country = {"hud": row, "power": power, "engel": engel}
    for panel in PANELS:
        name = panel.name
        coffee = name == "coffee"
        entry = name == "location_window"
        button = None
        if name in country:
            ex, log, mocks, root = hud_ex, hud_log, national, country[name]
        else:
            log = []
            ex = gui.Expander(db, log)
        if coffee:
            mocks = gui.scenarios.situation("coffee")
            path, node = gui.find_root(db, "panels/situation/sol_obs_coffee.gui")
            root = ex.build(node.key, node.value, {}, path, node.line)
        elif name not in country:
            mocks = location_contexts() + vienna(gui.scenarios, "living_standard", lang, opened=not entry)
            window = location_root(gui, db, ex)
            detail, = (e for e in window.children if e.typename == "sol_location_detail_panel")
            root = window if entry else detail
        eng = CheckedEngine(ex, gui.Evaluator(mocks, loc, log), loc, formats, icons, SCALE)
        eng.labels, eng.ink, eng.inline = [], [], 0
        eng.goods_bars = []
        if name == "hud":
            eng.place(screen, 0, 0, 1920, 1080)
            if not eng.visible(screen) or control_bounds(row) != (0, 130, 570, 166):
                raise ValueError("Expected the visible top-left HUD below the navigation buttons")
        if (entry or name == "living_standard") and eng.visible(detail) != (not entry):
            raise ValueError("Detail visibility does not follow the toggle")
        if entry:
            width, full_height = 570, gui.PANEL_H
        elif coffee:
            width, full_height = 570, COFFEE_HEIGHT
        else:
            width, full_height = map(round, eng.measure(root, None)["hint"])
        # Both native lateral views have 130 units of reserved screen space.
        eng.place(root, 0, 0, width, full_height + (130 if coffee or entry else 0))
        height = full_height
        if entry:
            height, button = entry_geometry(gui, db, root)
        elif name == "hud":
            button = control_bounds(section)
            tiers = [e.props["texture"] for e in gui.walk(row) if e.kind == "icon" and e.w
                     and "/tier_" in e.props.get("texture", "")]
            if button != (177, 0, 289, 36) or tiers != ["gfx/interface/sol_lshud_proto/tier_mid.dds"]:
                raise ValueError(f"Unexpected purchasing power target or national tier: {button}, {tiers}")
        for area in gui.walk(root):
            if area.kind == "scrollarea" and area.w and area.h and (not entry or area.y < height):
                if any(child.h > area.h for child in area.children):
                    raise ValueError(f"Scrollable content outside {name} viewport")
        image = Image.new("RGBA", (width*SCALE, full_height*SCALE))
        eng.render(root, image)
        if entry:
            image = image.crop((0, 0, width*SCALE, height*SCALE))
        if name == "hud":
            funds_icon, = (e for e in gui.walk(section) if e.kind == "icon" and e.w)
            if funds_icon.props.get("texture") != "gfx/interface/sol_proto/icon_funds.dds":
                raise ValueError("Missing HUD funds icon")
            check_entry_ink(eng, button, ["+50.5%"], [funds_icon])
            hud_labels = eng.labels
        if name == "power":
            # Render the entire contextual tooltip first. Isolate its complete hover target.
            crop = control_bounds(total)
            if (width, height) != (520, 357) or crop != (10, 65, 510, 129):
                raise ValueError(f"Unexpected purchasing power geometry: {width}, {height}, {crop}")
            if eng.labels[0] != loc.get("SOL_LSHUD4_T2_TITLE"):
                raise ValueError("Wrong primary tooltip")
            tracks = [e for e in gui.walk(total) if e.kind == "progressbar" and e.w]
            if len(tracks) != 2:
                raise ValueError("Incomplete national purchasing power track")
            check_entry_ink(eng, crop, [loc.get("SOL_C_BALANCE_TITLE"), "+50.5%", "69585.90 / 46230.00"],
                            tracks)
            if audit:
                print(f"Full purchasing power {image.size} | header to row + 2 units: "
                      f"{image.width}x{eng.px(crop[3]+2)} | total {crop}")
            l, t, r, b = map(eng.px, crop)
            image = image.crop((l, t, r, b))
            width, height = image.width//SCALE, image.height//SCALE
            button = (0, 0, width, height)
            eng.ink = [(label, box) for label, box in eng.ink
                       if l <= box[0] < box[2] <= r and t <= box[1] < box[3] <= b]
            power_labels = eng.labels = [label for label, _ in eng.ink]
        for errors in (log, eng.missing_text, eng.missing_localizations, eng.ev.missing_localizations,
                       eng.unresolved_contexts, eng.unsupported_textcontexts, TEXTURES.missing):
            if errors:
                raise ValueError(f"{name} renderer errors: {list(errors)[:12]}")
        observed = (width, height, len(eng.labels), eng.inline)
        if observed != panel.expected or not image.getbbox():
            raise ValueError(f"Changed panel: {name}, expected {panel.expected}, got {observed}: {eng.labels}")
        if coffee and eng.labels[0] != (panel.zh if lang == "zh" else panel.en):
            raise ValueError(f"Situation title and poster caption disagree: {eng.labels[0]!r}")
        if name == "engel":
            check_country(hud_labels, power_labels, eng.labels)
            if eng.labels[0] != loc.get("SOL_ENGEL_TITLE_TOTAL"):
                raise ValueError("Expected the all-estates Engel budget")
            rows = [e for e in gui.walk(root) if e.props.get("name") == "sol_engel_goods_row"]
            if (len(rows) != 8 or len(eng.goods_bars) != 8 or len(set(eng.goods_bars)) != 3
                    or any(not (0 <= row.y < row.y + row.h <= height) for row in rows)):
                raise ValueError("Incomplete Engel goods breakdown")
        if entry:
            card_labels = eng.labels
            check_entry_ink(eng, button, ["11.8"])
        if name == "living_standard":
            check_vienna(card_labels, eng.labels, lang)
            if f"{float(hud_labels[0]):.1f}" not in eng.labels[9] or f"{WORLD:.1f}" not in eng.labels[9]:
                raise ValueError("National and world standards disagree")
            pages = [e.props["name"] for e in gui.walk(root)
                     if e.props.get("name", "").startswith("sol_page_") and e.w and e.h]
            if pages != ["sol_page_living_standard"]:
                raise ValueError(f"Wrong location detail tab: {pages}")
        if audit:
            print(f"{LANGUAGE} {name} {width}x{height} @ {SCALE}x | {len(eng.labels)} UI labels "
                  f"| {eng.inline} inline icons | {len(eng.ink)} ink bounds")
            print(" | ".join(eng.labels))
        yield image, button


def header(g):
    from gen_sol_engel_infographic import LIVING, plaque
    from gen_sol_perf_infographic import GOLD, H, NUMBER, SERIF, W, frame, texture, tinted

    g.put(tinted(texture("backgrounds/window_bg_texture").resize((W, H)), "#060D14", "#283942"), 0, 0)
    scene = texture("illustrations/situation/sol_obs_tobacco")
    height = round(W * scene.height / scene.width)
    scene = scene.resize((W, height), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(1.1))
    fade = Image.new("L", (1, height))
    fade.putdata([round(184 * min(1, (height-y)/670)) for y in range(height)])
    scene.putalpha(fade.resize(scene.size))
    g.put(scene, 0, 0)
    g.put(frame("component_tiles/playstyle_banners_diplomacy", 1480, 206, [75, 38], 1.48), 540, 2)
    g.icon(LIVING, 732, 93, 128, bounds=(650, 16, 820, 164))
    face = g.tr(SERIF, NUMBER)
    g.text(1150, 94, g.tr("SOL 界面更新一览", "SOL UI Highlights"), g.tr(76, 72),
           "#F9E5B9", face, bounds=(810, 20, 1494, 160))
    g.put(plaque(430, 70), 1495, 59)
    g.border("version plaque", 1495, 59, 430, 70, 8)
    g.text(1710, 94, g.tr("EU5 1.4 | 离线渲染实景", "EU5 1.4 | Offline GUI Renders"),
           g.tr(30, 27), GOLD, face, bounds=(1518, 67, 1902, 121))


def link_detail(g, spec, entry_box, button, detail_box, audit):
    """Highlight the native rim, then run one uninterrupted line through the gutter."""
    x, y, right, bottom = entry_box
    sx, sy = (right-x) / spec.expected[0], (bottom-y) / spec.expected[1]
    l, t, r, b = (round(v*s + offset) for v, s, offset in
                  zip(button, (sx, sy, sx, sy), (x, y, x, y), strict=True))
    cx = (l+r)//2
    target_left, detail_top, target_right, _ = detail_box
    tip = detail_top - 9
    if not (x <= l < r <= right and y <= t < b <= bottom and tip > bottom + 32
            and target_left < cx-16 < cx+17 < target_right):
        raise ValueError(f"No safe path from {spec.name} to the next panel")
    g.reserve(spec.name + " arrow", (cx-16, bottom, cx+17, tip+3), (x, bottom, right, detail_top))
    mask = Image.new("L", g.image.size)
    pen = ImageDraw.Draw(mask)
    # At radius 5 Pillow puts a pixel inside each corner of the protected face.
    pen.rounded_rectangle((l, t, r-1, b-1), radius=4, outline=255, width=3)
    pen.line((cx, b, cx, tip), fill=255, width=3)
    # Area-average the two sloping strokes without adding glow or end caps.
    head = Image.new("L", (33*4, 20*4))
    ImageDraw.Draw(head).line([(10, 6), (66, 70), (122, 6)], fill=255, width=12)
    head = head.resize((33, 20), Image.Resampling.BOX)
    mask.paste(255, (cx-16, tip-17, cx+17, tip+3), head)
    allowed = mask.crop(entry_box)
    allowed.paste(0, (l-x, t-y, r-x, b-y))
    allowed.paste(0, (cx-x-1, b-y, cx-x+2, bottom-y))
    if allowed.getbbox() or mask.crop((l+3, t+3, r-3, b-3)).getbbox():
        raise ValueError("Entry highlight crossed the button face or adjacent controls")
    g.image.paste(GUIDE_GOLD, mask=mask)
    if g.image.crop((cx-1, b-1, cx+2, tip+1)).getcolors(1) != [(3*(tip-b+2), GUIDE_GOLD)]:
        raise ValueError("Discontinuous entry arrow")
    if audit:
        print(f"{spec.name} {button} -> {(l,t,r,b)} | arrow x={cx}, y={b}..{tip}")
    return mask.crop(entry_box)


def render(lang, audit):
    # Renderer paths and font fallback are bound at import time.
    os.environ.update(EU5_RENDER_LANGUAGE=LANGUAGES[lang], EU5_RENDER_WORKSPACE=str(ROOT),
                      EU5_RENDER_MOD_ROOT=str(ROOT / "src/stable"))
    os.environ.pop("RENDER_EXTRA_ROOTS", None)
    from gen_sol_perf_infographic import GAME, GOLD, H, Poster, SERIF, W, font

    if not GAME.is_dir():
        raise FileNotFoundError(f"EU5 game directory missing: {GAME}. Set EU5_RENDER_GAME_ROOT.")
    g = Poster(lang)
    header(g)
    # Blur one mask behind every panel. A later column's shadow must never tint
    # the edge of a screen that was already composited.
    shadow = Image.new("L", (W, H))
    layout = {}
    for spec, (panel, button) in zip(PANELS, render_panels(lang, audit), strict=True):
        name, cx, width = spec.name, spec.center, spec.width
        height = round(width * panel.height / panel.width)
        if width > panel.width:
            raise ValueError(f"Insufficient render resolution: {name}")
        panel = panel.resize((width, height), Image.Resampling.LANCZOS)
        layout[name] = (spec, panel, button)
    # Align both outer stacks to the full height of the central situation.
    boxes = {}
    links = {}
    for column in (("hud", "power", "engel"), ("coffee",), ("location_window", "living_standard")):
        free = BOTTOM - TOP - sum(layout[key][1].height for key in column)
        y = TOP
        for i, name in enumerate(column):
            spec, panel, button = layout[name]
            x = spec.center - panel.width//2
            boxes[name] = (x, y, x+panel.width, y+panel.height)
            shadow.paste(panel.getchannel("A"), (x, y+16))
            y += panel.height
            if button:
                links[name] = column[i+1]
                y += free // (len(column)-1) + int(i < free % (len(column)-1))
        if y != BOTTOM:
            raise ValueError(f"Misaligned column: {column}")
    g.image.paste("#03070B", (0, 0, W, H), shadow.filter(ImageFilter.GaussianBlur(21)))
    references = {}
    for name, (spec, panel, button) in layout.items():
        cx = spec.center
        box = boxes[name]
        x, y, _, _ = box
        width = panel.width if name == "coffee" else OUTER_WIDTH
        bounds = (cx-width//2, TOP, cx+width//2, H-28)
        g.reserve(name, box, bounds)
        references[name] = Image.alpha_composite(g.image.crop(box), panel)
        g.put(panel, x, y)
        if button:
            continue
        cy = 1365  # One shared caption baseline under all three columns.
        caption, size, face = g.tr(spec.zh, spec.en), g.tr(52, 46), g.tr(SERIF, "NotoSerif/NotoSerif-Bold.ttf")
        g.text(cx, cy, caption, size, GOLD, face, bounds=bounds)
        pad = round(font(face, size).getlength(caption)/2) + 25
        for left, right in ((bounds[0]+30, cx-pad), (cx+pad, bounds[2]-30)):
            if right - left < 60:
                raise ValueError("Caption rules must be continuous lines, never point accents")
            g.reserve("caption rule", (left, cy, right, cy+2), bounds)
            g.draw.rectangle((left, cy, right-1, cy+1), fill=RULE_GOLD)
    for name, target in links.items():
        spec, _, button = layout[name]
        rim = link_detail(g, spec, boxes[name], button, boxes[target], audit)
        references[name].paste(GUIDE_GOLD, mask=rim)
    for name, reference in references.items():
        if g.image.crop(boxes[name]).tobytes() != reference.tobytes():
            raise ValueError(f"Poster artwork altered rendered UI at {boxes[name]}")
    rules = [box for key, box in g.boxes if key == "caption rule"]
    if len(g.labels) != 5 or len(rules) != 6 or len(links) != 3 or len(g.boxes) != 25:
        raise ValueError("Expected two title labels, three captions and six plain rules")
    for left, top, right, bottom in rules:
        if g.image.crop((left, top, right, bottom)).getcolors(1) != [((right-left)*2, RULE_GOLD)]:
            raise ValueError("Caption rules must be solid gold without ornaments")
    OUT.parent.mkdir(exist_ok=True)
    g.save_checked(OUTPUTS[lang], lang, audit)
    if audit:
        print("PASS: 6 panels pixel-matched with 3 protected rims and continuous arrows, "
              "6 solid gold rules, no scroll overflow, no missing textures or unresolved bindings")
        print("SHA-256", hashlib.sha256(OUTPUTS[lang].read_bytes()).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=(*OUTPUTS, "all"), default="zh")
    parser.add_argument("--audit", action="store_true", help="Print panel transcripts and poster bounds")
    args = parser.parse_args()
    if args.lang == "all":
        for lang in OUTPUTS:
            command = [sys.executable, __file__, "--lang", lang]
            subprocess.run(command + (["--audit"] if args.audit else []), check=True)
            if args.audit:
                digest = hashlib.sha256(OUTPUTS[lang].read_bytes()).digest()
                subprocess.run(command, check=True, stdout=subprocess.DEVNULL)
                if hashlib.sha256(OUTPUTS[lang].read_bytes()).digest() != digest:
                    raise ValueError(f"Non-reproducible PNG for {lang}")
                print(f"PASS: {lang} independent repeat SHA-256 matched", flush=True)
    else:
        render(args.lang, args.audit)


if __name__ == "__main__":
    main()
