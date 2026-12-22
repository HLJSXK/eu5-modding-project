"""Render the B+A2 campaign comparison from archived profiler JSON and detail CSVs."""
import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
from pathlib import Path
from statistics import mean, median

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / "data/perf_logs"
SERIES = "obsession_20261216"
RETEST = "obsession_20261216_post_ba2"
COMPARE = "ab_main_vs_suboff_20261216"

OUT = ROOT / "assets/sol_performance_20261216_16x9.png"
OUTPUTS = {"zh": OUT, "en": OUT.with_stem(OUT.stem + "_en")}
W, H = 2560, 1440

# The compatibility module selects EU5_RENDER_GAME_ROOT (or Steam) and overlays
# src/stable. It opens DDS files in place, including the loading_screen layer.
sys.path.insert(0, str(ROOT / "ai_gui_assessment/renderer"))
from textures import GAME, TEXTURES, sprite

CREAM, GOLD, GREEN = "#F6EBD4", "#EAC47A", "#83E2AB"
INK, SILVER, RED, BLUE, AMBER = "#101B23", "#ABB5BA", "#CD6851", "#5296BE", "#EBB754"
SERIF = "MapNamesFonts/NotoSerifSC-Bold.otf"
BODY = "MapNamesFonts/NotoSansSC-Regular.ttf"
NUMBER = "NotoSerif/NotoSerif_Condensed-Bold.ttf"
NARROW = "NotoSerif/NotoSerif_ExtraCondensed-Bold.ttf"
BASE = 1310
PIXELS_PER_U = 25  # Both panels share the same baseline and vertical scale.


@dataclass(frozen=True)
class Run:
    year: int | None
    months: int
    vanilla: int
    core: Decimal
    total: Decimal
    obs: int | None
    all_entries: Decimal


def load(folder, audit=False, legacy=False):
    data = json.loads((folder / "parsed.json").read_bytes())
    m = data["metrics"]
    entries = data["views"]["profiling.csv"]
    # main predates the Obsession counters. Cross-check all windows independently.
    pulse, = [r for r in entries if
              (r.get("label") == "sol_economy_global_monthly_pulse" and r["op"] == "on_actions (effect)")
              or (r["file"].endswith("/SOL_economy_situation.txt") and r["op"] == "effect")]
    months = pulse["calls"]
    if months != 12 or (not legacy and (
            m["months"] != months or m["pulse_calls"] != months or m["january_calls"] != 1
            or set(m["passes"].values()) != {months // len(m["passes"])})):
        raise ValueError(f"{folder}: inconsistent capture window")
    v, c, t, o, a = (m["scopes"][k]["grouped_entry_bn_mU"]
                     for k in ("vanilla", "sol_other", "sol", "obsession", "all"))
    if (o is None) != legacy or t != c + (o or 0) or v + t != a or not v:
        raise ValueError(f"{folder}: inconsistent entry sums")
    if audit:
        from parse_sol_profiler import headline, hotspot_table
        print(headline([(folder.name, m)]), hotspot_table(data["entry_hotspots"]), sep="\n\n")
        if m["month"]:
            print("sol_obs_month_step", m["month"])
    return Run(m["year"], months, v, Decimal(c), Decimal(t), o, Decimal(a))


PULSE = "on_actions (effect) @ common/on_action/SOL_economy_on_actions.txt:"
ACTION = "effect @ common/on_action/SOL_economy_on_actions.txt:"
TRIGGER = "trigger @ common/on_action/SOL_economy_on_actions.txt:"
ECON = "effect @ common/scripted_effects/A_SOL_economy_effects.txt:"
SUB = "effect @ common/scripted_effects/C_SOL_substitution.txt:"


def detail(folder):
    """Keep row multiplicity. A single source line can contain several operations."""
    rows = defaultdict(list)
    with (folder / "profiling_roots.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter=";")
        if next(reader)[:3] != ["File Location", "Bottleneck Time", "Call Count"]:
            raise ValueError(f"{folder}: unexpected detail columns")
        for key, bn, calls, *_ in reader:
            if key.startswith((PULSE, ACTION, TRIGGER, ECON, SUB)):
                rows[key].append((int(calls), Decimal(bn) * 1000))
    return rows


@dataclass(frozen=True)
class Demand:
    monthly: int
    bn: Decimal  # mU
    player: int
    recalc: int
    other: int
    acquired: int
    visits: int
    human: int
    yearly: int
    yearly_visits: int
    other_visits: int
    recalc_visits: int

    @property
    def call_share(self):
        return Decimal(self.recalc) / self.monthly

    @property
    def location_share(self):
        return Decimal(self.recalc_visits) / (self.human + self.recalc_visits)

    def delta(self, unit, share):
        return self.acquired * unit - self.bn * share


def demand(folder, run):
    rows = detail(folder)

    def count(key, optional=False):
        # L74 owner scope and its write have identical counts, as do the
        # two L48 trigger rows. Each pair represents one set of hits.
        counts = {n for n, _ in rows[key]}
        if not counts and optional:
            return 0
        if len(counts) != 1:
            raise ValueError(f"{folder}: ambiguous or missing {key}: {counts}")
        return counts.pop()

    (monthly, bn), = rows[PULSE+"14"]
    player = count(SUB+"5610")  # sol_pp_reset_country
    # L47 checks the flag. Only misses reach the cold-owner test at L48.
    other = count(TRIGGER+"48", optional=True)
    recalc = count(TRIGGER+"47") - other
    acquired = count(ACTION+"74", optional=True)
    yearly = count(PULSE+"99")
    solves = count(ECON+"4712")
    clears = sorted(n for n, _ in rows[ECON+"4715"])
    if (player != run.months or monthly != player + recalc + other or recalc < 0
            or solves != yearly + count(ACTION+"51")
            or clears != ([recalc] if recalc else []) + [solves]
            or acquired != count(ECON+"225") - count(ECON+"263")
            or count(PULSE+"112") != yearly + 1):
        raise ValueError(f"{folder}: inconsistent pulse/ownership counters")

    visits = count(ECON+"3787")
    human = count(SUB+"5626")  # human-only PP accumulator inside the owned-land loop
    # L136 tests land before potential tax. The smaller trigger count is
    # yearly land across all controllers. A5847 is the January human scan,
    # a proxy for human land at the country anniversary.
    yearly_land = min(n for n, _ in rows[TRIGGER+"136"])
    yearly_visits = yearly_land - count(ECON+"5847")
    # A263 includes yearly and missing-cache maintenance. Remove apply-only
    # visits from the latter. Attribute remaining repairs to cold owners.
    # There are no caller IDs, so simultaneous repair + recalc is ambiguous.
    apply_only = count(ECON+"4680") - count(ACTION+"81") - visits
    other_visits = count(ECON+"263") - yearly_land - apply_only
    recalc_visits = visits - human - yearly_visits - other_visits
    if (human != count(ECON+"4491") or count(PULSE+"128") != yearly + 1
            or min(apply_only, other_visits, recalc_visits) < 0
            or bool(recalc) != bool(recalc_visits)):
        raise ValueError(f"{folder}: inconsistent location counters")
    return Demand(monthly, bn, player, recalc, other, acquired, visits, human,
                  yearly, yearly_visits, other_visits, recalc_visits)


def project(samples, full, retest, audit):
    rows = detail(retest)
    (calls, init_bn), = rows[ECON+"4679"]
    (months, measured_bn), = rows[PULSE+"14"]
    if (months != full.months or not calls or not init_bn
            or rows[ECON+"3787"][0][0] - calls - rows[SUB+"5626"][0][0]
            != rows[ECON+"263"][0][0] - rows[ECON+"5915"][0][0]):
        raise ValueError(f"{retest}: inconsistent initialization or land counters")
    unit = init_bn / calls
    result = []
    if audit:
        print(f"A4679 {init_bn/1000} U / {calls} = {unit/1000} U per acquisition")
        print("Year L14 BN(U) Player Recalc Other Acq Funds Human AnnualAI AnnualLand~ OtherLand~ RecalcLand~ Calls% Land%~")
        for r, d in samples:
            print(r.year, d.monthly, d.bn/1000, d.player, d.recalc, d.other, d.acquired,
                  d.visits, d.human, d.yearly, d.yearly_visits, d.other_visits, d.recalc_visits,
                  f"{d.call_share:.4%} {d.location_share:.4%}")
    for r, d in samples:
        delta = d.delta(unit, d.location_share)
        if r.year == full.year:
            post = full
            if audit:
                for name, share in (("calls", d.call_share), ("land", d.location_share)):
                    predicted = r.core + d.delta(unit, share)
                    ratio = predicted / r.vanilla
                    print(f"{r.year} {name}: L14 {d.bn*(1-share)/1000:.6f} vs {measured_bn/1000}, "
                          f"core {predicted/1000:.6f} vs {full.core/1000} ({predicted/full.core-1:+.4%}), "
                          f"normalized {ratio:.6f} vs {full.core/full.vanilla:.6f} "
                          f"({ratio*full.vanilla/full.core-1:+.4%})")
        else:
            post = replace(r, core=r.core+delta, total=r.total+delta, all_entries=r.all_entries+delta)
        result.append(post)
    if audit:
        print("B+A2 Grouped Entry BN Sum U / % vs Vanilla / % of All Entries")
        print("Year | Vanilla | SOL economy | SOL total | Obsession | Basis")
        for r in result:
            groups = (Decimal(r.vanilla), r.core, r.total, Decimal(r.obs))
            print(r.year, *(f"{v/1000:.6f} / {v/r.vanilla:.2%} / {v/r.all_entries:.2%}"
                            for v in groups), "measured" if r is full else "estimated", sep=" | ")
        print("入口表 BN 汇总（含少量嵌套重叠，用于横向对比各模块总瓶颈体量，不可直接等同精确帧时间占比）")
        print("Year PreCore Recalc Acq EstDelta PostCore Total Core/Vanilla Basis")
        for (r, d), post in zip(samples, result):
            delta = d.delta(unit, d.location_share)
            print(r.year, r.core/1000, d.recalc, d.acquired, f"{delta/1000:+.6f}",
                  f"{post.core/1000:.6f} {post.all_entries/1000:.6f} {post.core/post.vanilla:.6f}",
                  "measured" if post is full else "estimated")
        print("Median core/Vanilla, mean Obsession/All", *campaign_metrics(result))
    return result


def archives(audit):
    samples = []
    for p in (LOGS / SERIES).glob("prof_*/parsed.json"):
        run = load(p.parent, audit)
        samples.append((run, demand(p.parent, run)))
    samples.sort(key=lambda pair: pair[0].year)
    main = load(LOGS / COMPARE / "prof_main_v261213_20261216_230241", audit, legacy=True)
    retest = LOGS / RETEST / "prof_1692_20261216_223543"
    full = load(retest, audit)
    off = load(LOGS / COMPARE / "prof_beta_suboff_1692_20261216_234819", audit)
    years = [r.year for r, _ in samples]
    # The same-save attribution for main is external. Its JSON year is null.
    if (years != [1342, 1392, 1442, 1492, 1543, 1592, 1642, 1692, 1742, 1792]
            or full.year != off.year or full.year != 1692
            or main.year not in (None, full.year)):
        raise ValueError("Check series membership and comparison years")
    return project(samples, full, retest, audit), main, full, off


def u(mu):
    # Keep fractional mU through the projection and round only the final label.
    return str((Decimal(mu) / 1000).quantize(Decimal("0.01"), ROUND_HALF_UP))


def change(new, old):
    return f"{new / old - 1:+.1%}".replace("-", "−")


def height_mark(mu):
    return BASE - int((mu * PIXELS_PER_U + 500) // 1000)


@lru_cache(None)
def font(face, size):
    path = GAME / "loading_screen/fonts" / face
    if not path.is_file():
        raise FileNotFoundError(path)
    return ImageFont.truetype(str(path), size)


def texture(name):
    path = f"gfx/interface/{name}.dds"
    image = TEXTURES.load(path)
    if image is None:
        raise OSError(f"Missing or unreadable texture: {path}")
    return image


def frame(name, w, h, border, scale=1):
    return sprite(texture(name), {"spritetype": "corneredstretched",
                                  "spriteborder": border}, w, h, scale)


def tinted(image, dark, light):
    return ImageOps.colorize(image.convert("L"), dark, light).convert("RGBA")


@lru_cache(None)
def glyphs(face):
    with TTFont(font(face, 32).path) as tt:
        return {code for code, glyph in tt.getBestCmap().items() if tt.getGlyphID(glyph)}


# Reject decorative separators before any label (including a dynamic one) is drawn.
FORBIDDEN_MARKS = frozenset("\u00b7\u2022\u2219\u2027\u30fb\u25c6\u25c7\u25cf\u25cb"
                            "\u22c5\u25e6\u25c9\u25aa\u25ab\u2666\u25ca\uff65")


class Poster:
    def __init__(self, lang="zh"):
        self.english = lang == "en"
        self.image = Image.new("RGBA", (W, H), INK)
        self.draw = ImageDraw.Draw(self.image)
        self.labels = []
        self.boxes = []
        self.icons = []
        self.glyphs = set()
        self.panel_trim = Image.new("L", (W, H))

    def tr(self, zh, en):
        return en if self.english else zh

    def put(self, image, x, y):
        box = (x, y, x+image.width, y+image.height)
        if x < 0 or y < 0 or box[2] > W or box[3] > H:
            raise ValueError(f"Clipped artwork at {box}")
        if self.panel_trim.crop(box).getbbox():
            raise ValueError(f"Artwork at {box} crosses panel trim")
        self.image.alpha_composite(image, (x, y))

    def reserve(self, name, box, bounds):
        l, t, r, b = box
        x0, y0, x1, y1 = bounds
        if not (0 <= x0 <= l < r <= x1 <= W and 0 <= y0 <= t < b <= y1 <= H):
            raise ValueError(f"Clipping: {name} {box} outside {bounds}")
        if self.panel_trim.crop(box).getbbox():
            raise ValueError(f"{name} at {box} crosses panel trim")
        for previous, (a, c, d, e) in self.boxes:
            if l < d and a < r and t < e and c < b:
                raise ValueError(f"Overlap: {name} and {previous}")
        self.boxes.append((name, box))

    def text(self, x, y, value, size, color=CREAM, face=SERIF, *, width=None,
             bounds=(0, 0, W, H), shadow=True):
        value = str(value)
        if FORBIDDEN_MARKS.intersection(value) or re.search(r"(?<!\S)\.+(?!\S)", value):
            raise ValueError(f"Decorative mark in label: {value!r}")
        f = font(face, size)
        for char in set(value) - {" "}:
            if ord(char) not in glyphs(face) or not f.getmask(char).getbbox():
                raise ValueError(f"Missing glyph {char!r} in {face}")
            self.glyphs.add((face, char))
        l, t, r, b = f.getbbox(value)
        if width and r-l > width:
            raise ValueError(f"{value} exceeds {width}px")
        dx, dy = round(x-(l+r)/2), round(y-(t+b)/2)
        box = (dx+l, dy+t, dx+r+int(shadow), dy+b+2*int(shadow))
        self.reserve(value, box, bounds)
        if shadow:
            self.draw.text((dx+1, dy+2), value, font=f, fill="#071013")
        self.draw.text((dx, dy), value, font=f, fill=color)
        self.labels.append(value)

    def icon(self, name, x, y, size, *, bounds=(0, 0, W, H)):
        art = texture(name).resize((size, size), Image.Resampling.LANCZOS)
        if not art.getbbox():
            raise ValueError(f"Empty icon {name}")
        l, t = x-size//2, y-size//2
        self.reserve(name, (l, t, l+size, t+size), bounds)
        self.put(art, l, t)
        self.icons.append(name)

    def border(self, name, x, y, w, h, depth):
        """Reserve the four edges, including the space between the brass rules."""
        bounds = (x, y, x+w, y+h)
        self.reserve(name, (x, y, x+w, y+depth), bounds)
        self.reserve(name, (x, y+h-depth, x+w, y+h), bounds)
        for left in (x, x+w-depth):
            self.reserve(name, (left, y+depth, left+depth, y+h-depth), bounds)

    def save_checked(self, path, lang, audit):
        if audit:
            for name, box in self.boxes:
                print(lang, name, box)
        rgb = self.image.convert("RGB")
        rgb.save(path)
        with Image.open(path) as check:
            check.verify()
        with Image.open(path) as check:
            if (check.format != "PNG" or check.mode != "RGB" or check.size != (2560, 1440)
                    or check.tobytes() != rgb.tobytes()):
                raise ValueError("PNG round-trip failed")
        print(f"{path} | {W}×{H} | {len(self.labels)} labels | {len(self.icons)} icons | "
              f"{len(self.boxes)} bounds | {len(self.glyphs)} font/glyph pairs")
        print("PASS: 0 decorative marks in labels, 0 overlaps, 0 clipped items, "
              "0 missing glyphs, PNG verified")

    def bar(self, x, y, bottom, width, color):
        if not 680 <= y < bottom <= BASE:
            raise ValueError(f"Bar at {x} outside chart area: {y}–{bottom}")
        self.put(fabric(color, width, bottom-y), x-width//2, y)

    def stack(self, x, width, parts, *, value_size, total_size):
        # Round cumulative boundaries so adjacent segments share one edge.
        cumulative = 0
        bottom = BASE
        for value, color in parts:
            cumulative += value
            top = height_mark(cumulative)
            self.bar(x, top, bottom, width, color)
            if bottom - top >= value_size:
                self.text(x, (top+bottom)/2, u(value), value_size, INK, NUMBER,
                          width=width-10, shadow=False,
                          bounds=(x-width//2, top, x+width//2, bottom))
            bottom = top
        self.text(x, bottom-total_size//2-8, u(cumulative), total_size, face=NUMBER, width=width)
        return bottom

    def badge(self, x, y, label, width, variant="color_green", size=28):
        color = {"color_green": GREEN, "color_red": "#FFB9A5", "brown": "#FFCF72"}[variant]
        ribbon = frame(f"component_tiles/war_predition_banner_{variant}", width, 64, [32, 16])
        self.put(ribbon, x-width//2, y-32)
        self.border(label+" banner", x-width//2, y-32, width, 64, 4)
        self.text(x, y-2, label, size, color, self.tr(SERIF, NUMBER), width=width-45,
                  bounds=(x-width//2, y-28, x+width//2, y+28))


def fabric(color, width, height, *, highlight=True):
    # Use the same quiet slate as the panels, without repeated lozenge motifs.
    slate = texture("backgrounds/window_bg_texture").resize((width, height))
    luma = ImageOps.autocontrast(slate.convert("L"), cutoff=1)
    fill = ImageOps.colorize(luma, INK, "#FFF1C7", mid=color)
    fill = Image.blend(Image.new("RGB", fill.size, color), fill, .12)
    if highlight:
        ImageDraw.Draw(fill).line((0, 0, width-1, 0), fill="#E9DAB9")
    return fill.convert("RGBA")


def header(g):
    slate = texture("backgrounds/window_bg_texture").resize((W, H))
    g.put(tinted(slate, "#090E13", "#283237"), 0, 0)
    # The market scene continues behind the ribbon and fades into the slate.
    market = texture("illustrations/trade_market/trade").resize((1512, 616))
    for left, dest in [(0, 0), (756, W-756)]:
        strip = market.crop((left, 278, left+756, 616))
        fade = Image.new("L", (1, strip.height))
        fade.putdata([round(213 * min(1, (strip.height-i)/180)) for i in range(strip.height)])
        side = Image.new("L", (strip.width, 1))
        side.putdata([round(255 * min(1, (strip.width-i)/225)) for i in range(strip.width)])
        if left:
            side = ImageOps.mirror(side)
        strip.putalpha(ImageChops.multiply(fade.resize(strip.size), side.resize(strip.size)))
        g.put(strip, dest, 0)
    g.put(frame("component_tiles/playstyle_banners_diplomacy", 1480, 206, [75, 38], 1.48), 540, 2)
    g.icon("icons/sol/sol_living_standard", g.tr(759, 677), 93, 128, bounds=(600, 16, 850, 164))
    if g.english:
        g.text(1117, 94, "SOL Performance Benchmark", 54, "#F9E5B9", NUMBER, width=720)
        pill_x, pill_w = 1722, 450
    else:
        g.text(1170, 94, "SOL 性能优化实测", 78, "#F9E5B9", width=680)
        pill_x, pill_w = 1727, 395
    g.put(frame("component_tiles/war_predition_banner_brown", pill_w, 76, [34, 20]),
          pill_x-pill_w//2, 59)
    g.border("version banner", pill_x-pill_w//2, 59, pill_w, 76, 5)
    g.text(pill_x, 94, g.tr("EU5 1.4 | 脚本瓶颈 (BN)", "EU5 1.4 | Script Bottleneck (BN)"),
           g.tr(28, 26), GOLD, g.tr(SERIF, NUMBER), width=pill_w-50,
           bounds=(pill_x-pill_w//2+20, 66, pill_x+pill_w//2-20, 128))


def campaign_metrics(runs):
    return median(r.core / r.vanilla for r in runs), mean(r.obs / r.all_entries for r in runs)


def kpis(g, runs, main, full, off):
    span = runs[-1].year - runs[0].year
    # This full-ON wall clock predates B+A2. The campaign chart uses separate BN data.
    campaign = json.loads((LOGS / SERIES / "campaign_wallclock_20261216.json").read_bytes())
    clock = campaign["summary"]
    if clock["game_years"] != span:
        raise ValueError("Wall-clock and profiler campaign spans differ")
    speed = Decimal(clock["elapsed_seconds"]) / span
    saving = change(off.core, main.core)
    cards = [
        (g.tr(saving, saving.replace("−", "-")), 101, "", GREEN,
         g.tr("新版 SOL 较上一版", "New SOL vs. Previous"), "icons/resources/gold", None),
        (change(full.all_entries, off.vanilla + off.core), 101, "", GOLD,
         g.tr("恩格尔与痴迷增量", "Engel & Obsession Cost"), "icons/trade_goods/icon_goods_tea", None),
        (f"{speed:.1f}", 101, g.tr("秒/年", "s/yr"), CREAM,
         g.tr(f"{span} 年全开均速", f"{span}-Yr Full-On Avg."), "advance/swiss_clockwork",
         g.tr(f"{campaign['hardware']} 实测", f"Tested on {campaign['hardware']}")),
        # Round 5 save slimming, verified in 69d3178e.
        ("−180 MiB", 96, "", GREEN, g.tr("存档体积瘦身", "Save File Slimming"),
         "icons/trade_goods/icon_goods_books",
         g.tr("debug 文本存档，常规仅数十 MB", "Debug text saves; normal: tens of MB")),
    ]
    tile = texture("sol_obs/sol_obs_btn_ignore").resize((604, 232), Image.Resampling.LANCZOS)
    # Keep the original gold filigree. Recolour the fabric underneath.
    navy = tinted(tile, "#020C13", "#51819A")
    tile = Image.composite(tile, navy, tile.convert("L").point(lambda v: min(255, max(0, (v-60)*6))))
    value_y, label_y, note_y = 283, 363, 403
    for i, (number, size, unit, color, label, icon, note) in enumerate(cards):
        x = 42 + i*624
        g.put(tile, x, 211)
        # Align the unit to the number's baseline. NUMBER has no CJK glyphs.
        parts = [(number, NUMBER, size)]
        if unit:
            parts.append((unit, SERIF, 60))
        boxes = [font(face, px).getbbox(text, anchor="ls") for text, face, px in parts]
        unit_gap = 14 if unit else 0
        width = sum(r-l for l, _, r, _ in boxes) + unit_gap
        if width > 360:
            raise ValueError(f"{number}{unit} exceeds KPI width")
        g.border(label+" card", x, 211, 604, 232, 10)
        bounds = (x+12, 221, x+592, 433)
        g.icon(icon, x+290-width//2, value_y, 110, bounds=bounds)
        left = x + 367 - width/2
        baseline = value_y - (boxes[0][1] + boxes[0][3]) / 2
        for (text, face, px), (l, t, r, b) in zip(parts, boxes):
            g.text(left + (r-l)/2, baseline + (t+b)/2, text, px, color, face, bounds=bounds)
            left += r-l + unit_gap
        g.text(x+302, label_y, label, 34, width=515, bounds=bounds)
        if note:
            g.text(x+302, note_y, note, 22, "#BAC5CA", BODY, width=515, bounds=bounds, shadow=False)


def panel(g, x, w, title, legend, note=None):
    y = 465
    h = H - y - 40
    slate = texture("backgrounds/window_bg_texture").resize((w, h))
    g.put(tinted(slate, "#040E16", "#2B4352"), x, y)
    g.put(tinted(slate.crop((0, 0, w, 98)), "#040D12", "#335B6A"), x, y)
    g.draw.line((x, y+98, x+w-1, y+98), fill="#9A7845", width=3)
    # The same gilded corner texture frames both chart panels.
    trim = frame("component_tiles/floral_container_frame", w, h, [20, 20], 2)
    gold = Image.new("RGBA", (w, h), "#B79248")
    gold.putalpha(trim.getchannel("A"))
    g.put(gold, x, y)
    g.border(title, x, y, w, h, 9)
    g.reserve(title+" divider", (x+9, y+97, x+w-9, y+100), (x, y, x+w, y+h))
    g.text(x+w//2, y+48, title, 46, "#F3D69C", width=w-130)
    widths = [font(SERIF, 31).getbbox(label)[2] + 42 for _, label in legend]
    if note:
        note_width = font(SERIF, 28).getbbox(note)[2]
        widths.append(note_width + 104)
    gap = 36 if g.english and not note else 52
    left = x + (w - sum(widths) - gap*(len(legend)-1))//2
    for (color, label), width in zip(legend, widths):
        g.reserve(label+" swatch", (left, 607, left+28, 635), (x+10, y+100, x+w-10, 660))
        g.put(fabric(color, 28, 28), left, 607)
        g.text(left+42+(width-42)//2, 620, label, 31)
        left += width+gap
    if note:
        g.reserve("legend divider", (left, 603, left+2, 638), (x+10, y+100, x+w-10, 660))
        g.draw.line((left, 603, left, 637), fill="#9A7845", width=2)
        g.text(left+52+note_width//2, 620, note, 28, GOLD)
    for i in range(1, 5):
        row = height_mark(5000*i)
        g.draw.line((x+38, row, x+w-39, row), fill="#304451")
    g.draw.line((x+38, BASE, x+w-39, BASE), fill="#B59D70", width=3)


def comparison(g, main, full, off):
    vanilla = g.tr("原版", "Vanilla")
    panel(g, 42, 950, g.tr(f"{full.year} 同存档对比", f"{full.year} Same-Save Comparison"),
          [(SILVER, vanilla), (RED, g.tr("上一版 SOL", "Prev. SOL")),
           (BLUE, g.tr("新版经济", "New Econ")), (AMBER, g.tr("痴迷", "Obsession"))])
    ref = height_mark(main.vanilla)
    for x in range(78, 949, 17):
        g.draw.line((x, ref, x+9, ref), fill="#AEBCC2", width=2)
    # The English label can extend left over the empty space above the first bar.
    g.text(g.tr(293, 280), ref-18, f"{vanilla} {u(main.vanilla)}", 18, "#C3CDD0", BODY,
           width=g.tr(86, 104))

    # The sub-off capture still recorded Obsession. Exclude it from both the
    # core-only stack and the denominator for the all-enabled comparison.
    core_only = off.vanilla + off.core
    bars = [
        (vanilla, [(main.vanilla, SILVER)]),
        (g.tr("上一版", "Previous"), [(main.vanilla, SILVER), (main.core, RED)]),
        (g.tr("新版", "New"), [(off.vanilla, SILVER), (off.core, BLUE)]),
        (g.tr("新版恩格尔痴迷", "New + Engel/Obs"),
         [(full.vanilla, SILVER), (full.core, BLUE), (full.obs, AMBER)]),
    ]
    for i, (label, parts) in enumerate(bars):
        x = 181 + 224*i
        top = g.stack(x, 136, parts, value_size=36, total_size=46)
        if i == 1:
            g.badge(x, top-91, f"{main.all_entries/main.vanilla:.1f}× {vanilla}",
                    g.tr(204, 220), "color_red", 30)
        elif i == 2:
            g.badge(x, top-91, f"SOL {change(off.core, main.core)}", 220, size=g.tr(28, 30))
        elif i == 3:
            delta = change(full.all_entries, core_only)
            g.badge(x, top-91, g.tr(f"较新版 {delta}", f"{delta} vs. New"),
                    g.tr(242, 256), "brown", 27)
        if g.english:
            # Share a baseline even with the descender in "Engel".
            _, t, _, b = font(NARROW, 28).getbbox(label, anchor="ls")
            g.text(x, BASE+51+(t+b)/2, label, 28, face=NARROW, width=200)
        else:
            g.text(x, BASE+43, label, 30, width=218)


def campaign(g, runs, full):
    start, end = runs[0].year, runs[-1].year
    panel(g, 1012, 1506, g.tr(f"{end-start} 年全开演进（{start}–{end}）",
                              f"{end-start}-Year Full-On Progression ({start}–{end})"),
          [(SILVER, g.tr("原版", "Vanilla")), (BLUE, g.tr("SOL 经济", "SOL Econ")),
           (AMBER, g.tr("痴迷", "Obsession"))],
          note=g.tr(f"{full.year} 实测，其余按 B+A2 折算",
                    f"{full.year} Measured, Others B+A2 Projected"))
    for i, run in enumerate(runs):
        x = 1117 + 144*i
        top = g.stack(x, 108, [(run.vanilla, SILVER), (run.core, BLUE), (run.obs, AMBER)],
                      value_size=32, total_size=38)
        g.text(x, BASE+43, run.year, 35, GOLD if run.year == full.year else CREAM, NUMBER)
        if run.year == full.year:
            y = top - 75
            half = g.tr(46, 76)
            g.draw.rounded_rectangle((x-half, y-21, x+half, y+21), radius=21,
                                     fill="#104638", outline=GOLD, width=2)
            g.text(x, y-1, g.tr("实测", "Measured"), g.tr(26, 24), GREEN,
                   g.tr(SERIF, NUMBER), width=2*half-32, shadow=False)


def render(runs, old, full, off, lang="zh"):
    g = Poster(lang)
    header(g)
    kpis(g, runs, old, full, off)
    comparison(g, old, full, off)
    campaign(g, runs, full)
    return g


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=(*OUTPUTS, "all"), default="zh",
                        help="Render Chinese (default), English, or both posters")
    parser.add_argument("--audit", action="store_true", help="Print four-group and hotspot tables and layout bounds")
    args = parser.parse_args()
    if not GAME.is_dir():
        parser.error(f"EU5 game directory missing: {GAME}. Set EU5_RENDER_GAME_ROOT to the installed game folder.")
    try:
        data = archives(args.audit)
        OUT.parent.mkdir(exist_ok=True)
        languages = OUTPUTS if args.lang == "all" else (args.lang,)
        for lang in languages:
            g = render(*data, lang=lang)
            g.save_checked(OUTPUTS[lang], lang, args.audit)
    except OSError as exc:
        parser.error(f"{exc}. Check the profiler archives, EU5_RENDER_GAME_ROOT and src/stable.")


if __name__ == "__main__":
    main()
