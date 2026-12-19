"""Render and audit the bilingual SOL Fashion poster from one observer archive and stable rules."""
import argparse
import csv
import gzip
import hashlib
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.dont_write_bytecode = True

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageOps

import gen_sol_obsession_situations as fashion
from gen_sol_obsession_trial import CONFIG, start
from gen_sol_engel_infographic import LIVING, brass, cloth, panel, plaque
from gen_sol_perf_infographic import (
    AMBER, CREAM, GAME, GOLD, GREEN, H, NUMBER, RED, ROOT, SERIF, W,
    Poster as Canvas, font, frame, texture, tinted,
)

OUT = ROOT / "assets/sol_obsession_20261216_16x9.png"
OUTPUTS = {"zh": OUT, "en": OUT.with_stem(OUT.stem + "_en")}
ARCHIVE = "0761c49e"
TRUTH = ROOT / f"tmp/obsession_replay/ground_truth_{ARCHIVE}.json.gz"
TABLE = ROOT / f"docs/analysis/sol_obsession_{ARCHIVE}.csv"
# Pin the 47 rows even on checkouts without the ignored observer files.
TABLE_SHA = "dc87c34066ab41dcd8ff71f01b6f5dda28ab56c5f352d0121f4624c3bdc8b523"
GOODS = ("coffee", "tea", "tobacco")
COLORS = {"coffee": (AMBER, "#FFD079"), "tobacco": (RED, "#FF937C"), "tea": (GREEN, "#84EDBC")}
PERIOD = (1350, 1800)
Y_MAX = 3000
MARGIN = 60
WIDTH = W - 2*MARGIN
CHART = (MARGIN, 214, WIDTH, 648)
PLOT = (198, 448, 2420, 790)
YEARS = range(PERIOD[0], PERIOD[1]+1, 75)
CARD_TOP, CARD_HEIGHT, GAP = 926, 402, 32
CARD_WIDTH = (WIDTH - 2*GAP)//3
FOOTER_TOP, FOOTER_HEIGHT = 1344, 80
ENGLISH = "NotoSerif/NotoSerif-Bold.ttf"
RESAMPLE = Image.Resampling.LANCZOS


@dataclass(frozen=True)
class Facts:
    version: str
    yemen: str
    atlantic: int
    europe: int
    situations: int
    events: int
    historical: int
    unlocks: int


def observation():
    """World hot20 is the actual location count, distinct from the runtime counter."""
    if hashlib.sha256(TABLE.read_text("utf-8").encode()).hexdigest() != TABLE_SHA:
        raise ValueError(f"Check {TABLE} against the archived observer run")
    with TABLE.open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    dates = [f"{year}-04-01" for year in range(1342, 1803, 10)]
    if [row["date"] for row in rows] != dates:
        raise ValueError("Missing or reordered ten-year saves")
    values = {key: [int(row[key]) for row in rows] for key in GOODS}
    if TRUTH.exists():
        with gzip.open(TRUTH) as source:
            data = json.load(source)
        frames = data["frames"]
        if not data["archive"].startswith(ARCHIVE) or [f["date"] for f in frames] != dates:
            raise ValueError("Wrong observer archive or dates")
        for good in GOODS:
            totals = [f["world"][good]["hot20"] for f in frames]
            regional = [sum(v["hot20"] for v in f["subcontinent"][good].values()) for f in frames]
            if values[good] != totals or regional != totals:
                raise ValueError(f"Observer totals disagree for {good}")
    years = np.array([int(d[:4]) + .25 for d in dates])  # April snapshots
    first, last = PERIOD
    if not years[0] <= first < last <= years[-1] or any(
            min(series) < 0 or max(series) > Y_MAX for series in values.values()):
        raise ValueError("Axis range does not cover the data")
    return years, values


def block(source, key):
    match = re.search(rf"^{re.escape(key)} = \{{\n(.*?)^\}}", source, re.M | re.S)
    if not match:
        raise ValueError(f"Missing definition for {key}")
    return match[1]


def verify_policy(common, modifiers, effects):
    actions = (common / "generic_actions/SOL_obs_situation_actions.txt").read_text("utf-8-sig")
    triggers = (common / "scripted_triggers/SOL_obs_situation_triggers.txt").read_text("utf-8-sig")
    display = (common / "script_values/SOL_obs_situation_values.txt").read_text("utf-8-sig")
    if tuple(p.key for p in fashion.POLICIES) != ("restrict", "ignore", "promote"):
        raise ValueError("Check policy order against the outcome cards")
    if fashion.POLICY_STANCE_DELTAS != {"restrict": -2.8, "promote": 2.6}:
        raise ValueError("Review stance modifiers")
    for lang, names in (("simp_chinese", ("排斥", "传统", "痴迷")), ("english", ("Rejection", "Tradition", "Obsession"))):
        path = common.parents[1] / f"main_menu/localization/{lang}/SOL_obs_situations_l_{lang}.yml"
        loc = path.read_text("utf-8-sig")
        for key, name, factor in zip(("REJECTION", "TRADITION", "OBSESSION"), names, (0.5, 1.0, 2.0)):
            if f'SOL_OBS_NODE_{key}: "{name} ({factor:.1f}x)"' not in loc:
                raise ValueError(f"Check {lang} {key} name and demand")
    for good in GOODS:
        stance = block(display, f"sol_obs_display_stance_policy_{good}")
        rates = re.findall(r"^\s*value = (-?[\d.]+)$", stance, re.M)
        if rates != ["0", "-2.8", "2.6"]:
            raise ValueError(f"Check default and active policy values for {good}")
        for policy in fashion.POLICIES:
            if fashion.action(good, policy) not in actions:
                raise ValueError(f"Stale {good} action {policy.key}")
            if policy.key == "ignore":
                if policy.code or policy.modifiers or "add_country_modifier" in fashion.action(good, policy):
                    raise ValueError("Ignore must remove the policy without adding a modifier")
                continue
            rows = block(modifiers, fashion.modifier_id(good, policy.key))
            attitude = re.findall(rf"^\s*sol_obs_{good}_stance_attitude = (.+)$", rows, re.M)
            if attitude != [str(fashion.POLICY_STANCE_DELTAS[policy.key])]:
                raise ValueError(f"Stale {good} {policy.key} attitude")
        settlement = block(effects, f"sol_obs_apply_outcome_demand_{good}")
        for key, expected in (("rejection", ["-0.5"]), ("tradition", []), ("obsession", ["1.0"])):
            rows = block(modifiers, fashion.modifier_id(good, key))
            demand = re.findall(rf"^\s*global_{good}_pop_demand = (.+)$", rows, re.M)
            permanent = fashion.permanent_outcome_effect(good, key)
            if (demand != expected or fashion.medallion_conditions(good, key) not in triggers
                    or " ".join(permanent.split()) not in " ".join(settlement.split())):
                raise ValueError(f"Check permanent demand for {good} {key}")


def load_data():
    stable = ROOT / "src/stable"
    common = stable / "in_game/common"
    metadata = json.loads((stable / ".metadata/metadata.json").read_bytes())
    version = metadata["supported_game_version"].removesuffix(".*")
    effects = (common / "scripted_effects/SOL_obs_effects.txt").read_text("utf-8-sig")
    modifiers = (stable / "main_menu/common/static_modifiers/SOL_obs_modifiers.txt").read_text("utf-8-sig")
    verify_policy(common, modifiers, effects)
    config = json.loads(CONFIG.read_bytes())
    first, last = config["fixed"]["origin_start"]
    if (version != "1.4" or (first, last) != (1440, 1460) or start(config) not in effects
            or "sol_obs_yemen_coffee_location" not in block(effects, "sol_obs_coffee_origin")):
        raise ValueError("Check EU5 version and Yemen window")
    tobacco = block(effects, "sol_obs_tobacco_bootstrap_check")
    tea = block(effects, "sol_obs_export_contact_tea")
    if ("current_year >= 1520" not in tobacco or "continent:america" not in tobacco
            or "current_year >= 1600" not in tea or "sub_continent:western_europe" not in tea):
        raise ValueError("Check transatlantic trials and tea export dates")

    events = "\n".join(p.read_text("utf-8-sig") for p in (stable / "in_game/events").glob("SOL_obs*events.txt"))
    ids = re.findall(r"^(sol_obs_\w+\.\d+) = \{", events, re.M)
    counts = Counter(key.split(".")[0] for key in ids)
    if (len(ids) != len(set(ids)) or counts != {"sol_obs_dhe": 13, "sol_obs_gen": 33,
                                               "sol_obs_legacy": 6, "sol_obs_tea_pivot": 2}
            or events.count("dynamic_historical_event = {") != counts["sol_obs_dhe"]
            or any(f"sol_obs_{g}_trade_pivot = yes" not in events for g in ("coffee", "tea"))):
        raise ValueError(f"Check event totals and drink pivots: {counts}")
    unlock_files = ("estate_privileges/SOL_obs_privileges.txt", "government_reforms/SOL_obs_reforms.txt",
                    "building_types/SOL_obs_buildings.txt", "cabinet_actions/SOL_obs_cabinet_actions.txt",
                    "parliament_issues/SOL_obs_parliament_issues.txt")
    unlocks = [len(re.findall(r"^sol_obs_\w+ = \{", (common / path).read_text("utf-8-sig"), re.M))
               for path in unlock_files]
    situations = (common / "situations/SOL_obs_situations.txt").read_text("utf-8-sig")
    goods = re.findall(r"^sol_obs_(\w+) = \{", situations, re.M)
    if unlocks != [9, 2, 3, 3, 1] or tuple(goods) != GOODS:
        raise ValueError(f"Check situations {goods} and unlocks {unlocks}")
    return Facts(version, f"{first}–{last}", 1520, 1600, len(goods), len(ids), counts["sol_obs_dhe"], sum(unlocks))


class Poster(Canvas):
    """Align English card baselines before the common layout and text checks."""
    def text(self, x, y, value, size, color=CREAM, face=SERIF, *, bounds, shadow=True):
        # Center the cap height on each English row. A descender in "Rejection"
        # or "Ignore" must not move that label's baseline above its neighbours.
        if face == ENGLISH:
            f = font(face, size)
            y += (sum(f.getbbox(value)[1::2]) - sum(f.getbbox("H")[1::2])) / 2
        super().text(x, y, value, size, color, face, bounds=bounds, shadow=shadow)


def header(g, facts):
    g.put(tinted(texture("backgrounds/window_bg_texture").resize((W, H)), "#090E13", "#283237"), 0, 0)
    scene = texture("illustrations/institutions/global_trade").resize((1512, 616), RESAMPLE)
    fade = Image.new("L", (1, 338))
    fade.putdata([round(205 * min(1, (338-i)/180)) for i in range(338)])
    side = Image.new("L", (756, 1))
    side.putdata([round(255 * min(1, (756-i)/225)) for i in range(756)])
    mask = ImageChops.multiply(fade.resize((756, 338)), side.resize((756, 338)))
    for left, dest in ((0, 0), (756, W-756)):
        strip = scene.crop((left, 278, left+756, 616))
        strip.putalpha(ImageOps.mirror(mask) if left else mask)
        g.put(strip, dest, 0)
    g.put(frame("component_tiles/playstyle_banners_military", 1480, 206, [75, 38], 1.48), 540, 2)
    g.icon(LIVING, g.tr(759, 685), 93, 128, bounds=(610, 16, 850, 164))
    g.text(g.tr(1170, 1130), 94, g.tr("SOL 痴迷与风尚", "SOL Fashion & Obsession"),
           g.tr(78, 62), "#F9E5B9", g.tr(SERIF, NUMBER), bounds=(750, 20, 1494, 160))
    g.put(plaque(430, 70), 1495, 59)
    g.border("version plaque", 1495, 59, 430, 70, 8)
    caption = f"EU5 {facts.version} | " + g.tr("咖啡 / 茶 / 烟草", "Coffee, Tea & Tobacco")
    g.text(1710, 94, caption, g.tr(28, 26), GOLD, g.tr(SERIF, NUMBER), bounds=(1518, 67, 1902, 121))


def waves(g, years, series):
    """Unstacked, shared linear axes. Interpolate only where the plot cuts the two outer intervals."""
    x0, y0, x1, y1 = PLOT
    width, height = x1-x0, y1-y0
    first, last = PERIOD
    scale = 4
    shape = (width*scale, height*scale)
    grid = Image.new("RGBA", (width, height))
    pen = ImageDraw.Draw(grid)
    # Subtle grid behind the cloth. Every trace is redrawn above all three fills.
    for year in YEARS:
        x = round((width-1)*(year-first)/(last-first))
        pen.line((x, 0, x, height-1), "#ACCBDA39", 2)
    for i in range(4):
        y = round((height-1)*i/3)
        pen.line((0, y, width-1, y), "#ACCBDA60", 2)
    g.reserve("observer plot", (x0-1, y0, x1+1, y1+2), (175, 426, 2440, 798))
    g.put(grid, x0, y0)
    outlines = Image.new("RGBA", shape)
    pen = ImageDraw.Draw(outlines)
    times = np.r_[first, years[(years > first) & (years < last)], last]
    fade = Image.fromarray(np.linspace(245, 92, height, dtype=np.uint8)[:, None]).resize((width, height))
    for good, (color, line) in COLORS.items():
        counts = np.interp(times, years, series[good])
        path = [(round((t-first)/(last-first)*shape[0]), round((1-v/Y_MAX)*shape[1]))
                for t, v in zip(times, counts)]
        mask = Image.new("L", shape)
        ImageDraw.Draw(mask).polygon([(0, shape[1]), *path, shape], 255)
        fill = cloth(color, width, height).copy()
        fill.putalpha(ImageChops.multiply(mask.resize(fill.size, RESAMPLE), fade))
        g.put(fill, x0, y0)
        pen.line(path, "#11202BCD", 11*scale, joint="curve")
        pen.line(path, line, 7*scale, joint="curve")
    g.put(outlines.resize((width, height), RESAMPLE), x0, y0)
    g.draw.line((x0, y0, x0, y1, x1, y1), fill="#E9CA8F", width=3)
    for year in YEARS:
        x = x0 + round(width*(year-first)/(last-first))
        g.text(x, 820, str(year), 35, CREAM, NUMBER, bounds=(136, 796, 2476, 846))
    for i in range(4):
        y = y1 - round(height*i/3)
        g.text(133, y, f"{Y_MAX*i//3:,}", 32, CREAM, NUMBER, bounds=(80, 427, 188, 810))


def chart(g, facts, data):
    panel(g, *CHART, g.tr("全球风尚扩散", "Global Fashion Waves"))
    legend = (
        ("coffee", g.tr("咖啡", "Coffee"), g.tr(f"也门起源 {facts.yemen}", f"Yemen {facts.yemen}")),
        ("tobacco", g.tr("烟草", "Tobacco"),
         g.tr(f"美洲跨洋试销 {facts.atlantic}", f"Trial imports {facts.atlantic}")),
        ("tea", g.tr("茶", "Tea"), g.tr(f"茶叶入欧 {facts.europe}", f"To Europe {facts.europe}")),
    )
    for i, (key, name, note) in enumerate(legend):
        left = 112 + i*546
        bounds = (left, 316, left+544, 432)
        g.icon("icons/trade_goods/icon_goods_"+key, left+95, 374, 112, bounds=bounds)
        g.text(left+332, 350, name, 44, COLORS[key][1], g.tr(SERIF, ENGLISH), bounds=bounds)
        g.text(left+332, g.tr(403, 400), note, 31, CREAM, g.tr(SERIF, ENGLISH), bounds=bounds)
    g.reserve("legend divider", (1740, 342, 1742, 410), (1700, 320, 1760, 420))
    g.draw.line((1740, 342, 1740, 409), "#977B49", 2)
    g.text(2100, 375, g.tr("实机观察局：全球活跃地点数", "Observer Run: Active Locations Worldwide"),
           g.tr(36, 29), GOLD, g.tr(SERIF, ENGLISH), bounds=(1760, 330, 2460, 420))
    waves(g, *data)


def flanks(g, cx, cy, inside, outside):
    """Plain gold rules on either side of the title or icon."""
    for side in (-1, 1):
        x, end = cx + side*inside, cx + side*outside
        g.reserve("gold rule", (min(x, end), cy, max(x, end)+1, cy+2), (0, 0, W, H))
        g.draw.line((x, cy, end, cy), "#AC8648", 2)


def card_background(dark, light):
    w, h = CARD_WIDTH, CARD_HEIGHT
    slate = texture("backgrounds/window_bg_texture").crop((0, 0, w, h)).convert("L")
    y, x = np.ogrid[-.35:.65:h*1j, -1:1:w*1j]
    lighting = (208 - 141*x*x - 205*y*y).clip(0, 255)
    surface = ImageChops.add(slate, Image.fromarray(lighting.astype("uint8")), offset=-128)
    card = ImageOps.colorize(surface, dark, light).convert("RGBA")
    glow = 96*np.exp(-((x/.22)**2 + ((y+.16)/.18)**2))
    highlight = Image.new("RGBA", (w, h), "#FFCE7B")
    highlight.putalpha(Image.fromarray(glow.astype("uint8")))
    card.alpha_composite(highlight)
    card.alpha_composite(brass("component_tiles/tile_frame_age_squared", w, h, 1.6, 137, "#D6AD65"))
    return card


def policies(g):
    face = g.tr(SERIF, ENGLISH)
    title = g.tr("国家政策与可能结局", "National Policy & Potential Outcomes")
    g.text(W//2, 894, title, 36, GOLD, face, bounds=(640, 865, 1920, 923))
    flanks(g, W//2, 894, font(face, 36).getbbox(title)[2]//2+34, 1110)
    outcomes = (
        (g.tr("排斥", "Rejection"), g.tr("需求减半", "Half demand"), "#FFAF93", "#250F19", "#842E30"),
        (g.tr("传统", "Tradition"), g.tr("基准需求", "Base demand"), "#FFDA92", "#0D1726", "#355574"),
        (g.tr("痴迷", "Obsession"), g.tr("需求翻倍", "Double demand"), "#91F1BE", "#051F20", "#12634F"),
    )
    for i, (policy, (outcome, demand, color, dark, light)) in enumerate(zip(fashion.POLICIES, outcomes, strict=True)):
        x, y = MARGIN + i*(CARD_WIDTH+GAP), CARD_TOP
        cx = x + CARD_WIDTH//2
        g.put(card_background(dark, light), x, y)
        g.border(outcome, x, y, CARD_WIDTH, CARD_HEIGHT, 12)
        bounds = (x+26, y+14, x+CARD_WIDTH-26, y+CARD_HEIGHT-14)
        art = policy.texture.removeprefix("gfx/interface/").removesuffix(".dds")
        g.icon(art, cx, y+76, 120, bounds=bounds)
        flanks(g, cx, y+76, 86, 257)
        rate = fashion.POLICY_STANCE_DELTAS.get(policy.key, 0)
        label = f"{rate:+.0%}".replace("-", "−") if rate else "0%"
        name_en, name_zh = policy.plaque_label
        g.text(cx, y+g.tr(162, 158), f"{g.tr(name_zh, name_en)} {label}", 50, CREAM, face, bounds=bounds)
        top = y+201
        g.reserve("potential outcome arrow", (cx-23, top, cx+24, top+29), bounds)
        g.draw.polygon([(cx-23, top), (cx, top+12), (cx+23, top),
                        (cx, top+28)], GOLD)
        g.text(cx, y+g.tr(284, 278), outcome, g.tr(82, 78), color, face, bounds=bounds)
        g.text(cx, y+358, demand, 39, CREAM, face, bounds=bounds)


def footer(g, facts):
    items = (
        g.tr(f"{facts.situations} 原生局势", f"{facts.situations} Native Situations"),
        g.tr(f"{facts.events} 风尚事件（含 {facts.historical} 历史事件）",
             f"{facts.events} Fashion Events ({facts.historical} Historical)"),
        g.tr(f"{facts.unlocks} 原生解锁", f"{facts.unlocks} Native Unlocks"),
        g.tr("茶咖之争", "Coffee vs. Tea"),
    )
    y, h = FOOTER_TOP, FOOTER_HEIGHT
    ribbon = tinted(texture("backgrounds/window_bg_texture").resize((WIDTH, h)), "#0B0B0A", "#352E22")
    ribbon.alpha_composite(brass("component_tiles/tile_frame_center_bevel", WIDTH, h, .75, 236, "#B18F50"))
    g.put(ribbon, MARGIN, y)
    g.border("footer", MARGIN, y, WIDTH, h, 8)
    bounds = (MARGIN+22, y+10, W-MARGIN-22, y+h-10)
    size, face = g.tr(40, 36), g.tr(SERIF, ENGLISH)
    widths = [font(face, size).getbbox(item)[2] for item in items]
    gap = (2120-sum(widths))//3
    x, cy = (W-sum(widths)-3*gap)//2, y+h//2
    for i, (item, width) in enumerate(zip(items, widths)):
        if i:
            mid = x-gap//2
            g.reserve("footer divider", (mid, cy-19, mid+2, cy+19), bounds)
            g.draw.line((mid, cy-19, mid, cy+18), "#B79248", 2)
        g.text(x+width/2, cy, item, size, "#F3D69C", face, bounds=bounds)
        x += width+gap


def render(facts, data, lang):
    g = Poster(lang)
    header(g, facts)
    chart(g, facts, data)
    policies(g)
    footer(g, facts)
    if len(g.labels) > 38:
        raise ValueError("Fashion posters allow at most 38 text labels")
    return g


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=(*OUTPUTS, "all"), default="zh")
    parser.add_argument("--audit", action="store_true", help="Print source checks and all layout bounds")
    args = parser.parse_args()
    if not GAME.is_dir():
        parser.error(f"EU5 game directory missing: {GAME}. Set EU5_RENDER_GAME_ROOT to the installed game folder.")
    facts, data = load_data(), observation()
    if args.audit:
        print(facts)
        print(f"{TABLE} | 47 snapshots | " + ("archive and regional totals verified" if TRUTH.exists()
              else "pinned CSV verified, local archive absent"))
        print("Peak active locations:", {k: max(v) for k, v in data[1].items()})
    OUT.parent.mkdir(exist_ok=True)
    for lang in OUTPUTS if args.lang == "all" else (args.lang,):
        g = render(facts, data, lang)
        g.save_checked(OUTPUTS[lang], lang, args.audit)


if __name__ == "__main__":
    main()
