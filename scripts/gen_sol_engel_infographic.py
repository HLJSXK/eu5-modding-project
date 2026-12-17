"""Render and audit the Chinese SOL Engel poster using the EU5 poster artwork."""
import csv
import json
import math
import sys
from fractions import Fraction
from functools import lru_cache

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.dont_write_bytecode = True

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw, ImageOps

from gen_engel_curves import evaluate
from gen_sol_perf_infographic import (
    AMBER, BLUE, BODY, CREAM, GOLD, GREEN, H, INK, NUMBER, ROOT, SERIF, SILVER, W,
    Poster, fabric, font, frame, sprite, texture, tinted,
)

OUT = ROOT / "assets/sol_engel_20261216_16x9.png"
TABLE = ROOT / "docs/analysis/engel_curves/tables.json"
SCENE = "illustrations/event/backgrounds/exterior/burghers/asian_burghers_exterior"
LIVING = "icons/sol/sol_living_standard"
POP = "soldiers"
GOODS_COUNT = 56
MILESTONES = (("0.3", "贫困"), ("1.0", "基准"), ("5.0", "豪奢"))
CATEGORIES = (("必需品", GREEN, "wheat"), ("改善品", BLUE, "cloth"), ("奢侈品", AMBER, "silk"))
LEFT, TOP, RIGHT, BASE = 176, 488, 1450, 1306
SCALE = 4  # Supersample only the area contours.


def load_data():
    data = json.loads(TABLE.read_bytes())
    with (ROOT / "data/goods_weights.csv").open(encoding="utf-8-sig", newline="") as f:
        goods = list(csv.DictReader(f))
    with (ROOT / "data/pop_group_baskets.csv").open(encoding="utf-8-sig", newline="") as f:
        baskets = csv.DictReader(f)
        pops = baskets.fieldnames[1:]
        groups = {r["group"] for r in baskets}
    if (data["classes"] != ["necessity", "daily", "luxury"]
            or set(pops) != set(data["populations"]) or len(pops) != 7
            or groups != set(data["parameters"]["group_classes"])
            or groups != {r["group"] for r in goods} or len(groups) != 20
            or len({r["good"] for r in goods}) != GOODS_COUNT
            or len(goods) != len({(r["good"], r["group"]) for r in goods}) or len(goods) != 67):
        raise ValueError("Check class order, population baskets, distinct goods and group memberships")
    record = data["populations"][POP]
    points = list(map(Fraction, record["breakpoints"]))
    nodes = record["nodes_ticks"]
    # Check the slope/intercept representation against both ends of every interval.
    for i, segment in enumerate(record["segments"]):
        for j in (i, i+1):
            x = points[j]
            values = [Fraction(m)*x + Fraction(b) for m, b in
                      zip(segment["slope_ticks"], segment["intercept_ticks"], strict=True)]
            if (values != nodes[j] or sum(values) != x*record["baseline_ticks"]
                    or (x >= Fraction("0.1") and min(values) <= 0)):
                raise ValueError(f"Bad {POP} budget at {x}")
    return record


def shares(record, x):
    # Interpolate expenditure in linear purchasing power, then normalize.
    # The log transformation belongs only to the screen coordinate.
    points = np.array(record["breakpoints"], dtype=float)
    amounts = np.array([np.interp(x, points, column) for column in zip(*record["nodes_ticks"])])
    return amounts / amounts.sum(axis=0)


def milestones(record):
    for key, name in MILESTONES:
        amounts = evaluate(record, key)
        ratios = [a / sum(amounts) for a in amounts]
        np.testing.assert_allclose(shares(record, float(key)), list(map(float, ratios)), atol=1e-14, rtol=0)
        labels = [f"{float(v):.1%}" for v in ratios]
        print(POP, key + "×", *labels, " | exact shares", *ratios)
        yield key, name, ratios, labels


@lru_cache(None)
def glyphs(face):
    with TTFont(font(face, 32).path) as tt:
        return {code for code, glyph in tt.getBestCmap().items() if tt.getGlyphID(glyph)}


class Canvas(Poster):
    """Audit the same centered text coordinates and shadows as the reference."""
    def __init__(self):
        super().__init__()
        self.boxes = []
        self.panel_trim = Image.new("L", (W, H))

    def put(self, image, x, y):
        box = (x, y, x+image.width, y+image.height)
        if x < 0 or y < 0 or box[2] > W or box[3] > H:
            raise ValueError(f"Clipped artwork at {box}")
        if self.panel_trim.crop(box).getbbox():
            raise ValueError(f"Artwork at {box} crosses panel trim")
        super().put(image, x, y)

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

    def text(self, x, y, value, size, color=CREAM, face=SERIF, *, bounds, shadow=True):
        missing = {c for c in value if ord(c) not in glyphs(face)}
        if missing:
            raise ValueError(f"Missing glyphs in {face}: {missing}")
        f = font(face, size)
        l, t, r, b = f.getbbox(value)
        dx, dy = round(x-(l+r)/2), round(y-(t+b)/2)
        box = (dx+l, dy+t, dx+r+int(shadow), dy+b+2*int(shadow))
        self.reserve(value, box, bounds)
        super().text(x, y, value, size, color, face, shadow=shadow)

    def icon(self, name, x, y, size, *, bounds):
        l, t = x-size//2, y-size//2
        self.reserve(name, (l, t, l+size, t+size), bounds)
        super().icon(name, x, y, size)

    def border(self, name, x, y, w, h, depth):
        """Reserve the four edges, including the space between the brass rules."""
        bounds = (x, y, x+w, y+h)
        self.reserve(name, (x, y, x+w, y+depth), bounds)
        self.reserve(name, (x, y+h-depth, x+w, y+h), bounds)
        for left in (x, x+w-depth):
            self.reserve(name, (left, y+depth, left+depth, y+h-depth), bounds)


@lru_cache(None)
def plaque(w, h):
    # Trim the 13 px drop shadow before slicing the window's concave corners.
    source = texture("component_tiles/tile_window_framed_alpha").crop((13, 13, 85, 85))
    return sprite(source, {"spritetype": "corneredstretched", "spriteborder": [30, 30]}, w, h, 1)


def header(g):
    g.put(tinted(texture("backgrounds/window_bg_texture").resize((W, H)), "#090E13", "#283237"), 0, 0)
    street = texture(SCENE).resize((1512, 616), Image.Resampling.LANCZOS)
    fade = Image.new("L", (1, 338))
    fade.putdata([round(213*min(1, (338-i)/180)) for i in range(338)])
    side = Image.new("L", (756, 1))
    side.putdata([round(255*min(1, (756-i)/225)) for i in range(756)])
    mask = ImageChops.multiply(fade.resize((756, 338)), side.resize((756, 338)))
    for left, dest in ((0, 0), (756, W-756)):
        strip = street.crop((left, 176, left+756, 514))
        strip.putalpha(ImageOps.mirror(mask) if left else mask)
        g.put(strip, dest, 0)
    g.put(frame("component_tiles/playstyle_banners_economy", 1480, 206, [75, 38], 1.48), 540, 2)
    g.icon(LIVING, 759, 93, 128, bounds=(650, 16, 850, 164))
    g.text(1170, 94, "SOL 恩格尔曲线", 78, "#F9E5B9", bounds=(830, 20, 1500, 160))
    g.put(plaque(430, 70), 1495, 59)
    g.border("version plaque", 1495, 59, 430, 70, 8)
    g.text(1710, 94, "EU5 1.4 · 消费结构与替代", 28, GOLD, bounds=(1518, 67, 1902, 121))


def brass(name, w, h, scale, peak, color):
    # Retain the bevel's dark relief and transparency. Each DDS has its own
    # peak luminance for the lit edge.
    trim = frame(name, w, h, [44, 44], scale)
    result = ImageOps.colorize(trim.convert("L"), "#100F0D", color, whitepoint=peak)
    result.putalpha(trim.getchannel("A"))
    return result


def panel(g, x, y, w, h, title):
    slate = texture("backgrounds/window_bg_texture").resize((w, h))
    g.put(tinted(slate, "#040E16", "#2B4352"), x, y)
    # One row of diamonds, centered on the title even on the narrower panels.
    source = texture("cards/headers/header_pattern_02")
    pitch = round(source.width*88/source.height)
    offset = (pitch - w) % (2*pitch) // 2
    pattern = sprite(source, {"spritetype": "tiled"}, w+offset, 88, 88/source.height)
    pattern = pattern.crop((offset, 0, offset+w, 88))
    band = ImageOps.colorize(pattern.convert("L"), "#0F2C34", "#224545",
                             blackpoint=90, whitepoint=156)
    g.put(band.convert("RGBA"), x, y+10)
    g.draw.line((x+10, y+98, x+w-11, y+98), fill="#B79248", width=3)
    trim = brass("component_tiles/tile_frame_age_squared", w, h, 1.65, 137, "#C29E57")
    inner = brass("component_tiles/tile_frame_center_bevel", w-18, h-18, .68, 236, "#B79248")
    trim.alpha_composite(inner, (9, 9))
    g.put(trim, x, y)
    g.panel_trim.paste(trim.getchannel("A"), (x, y))
    g.reserve(title+" divider", (x+14, y+97, x+w-14, y+100), (x, y, x+w, y+h))
    g.text(x+w//2, y+53, title, 46, "#F3D69C", bounds=(x+65, y+14, x+w-65, y+90))


@lru_cache(None)
def weave(color):
    # Preserve the reference poster's weave density across large areas. EU5 has
    # no green war_progress fill, so tint the neutral blocked weave with sage.
    source = fabric(SILVER if color == GREEN else color, 136, 1025).crop((0, 1, 136, 1025))
    if color == GREEN:
        source = ImageOps.colorize(source.convert("L"), "#204A48", GREEN,
                                   blackpoint=98, whitepoint=207).convert("RGBA")
    # Remove the across-bar shading before tiling, otherwise each repeat
    # looks like a vertical data boundary. Mirror for a continuous seam.
    rgb = np.asarray(source.convert("RGB"), dtype=np.float32)
    rgb += rgb.mean(axis=(0, 1)) - rgb.mean(axis=0)
    tile = Image.fromarray(rgb.clip(0, 255).astype("uint8")).convert("RGBA")
    pair = Image.new("RGBA", (272, 1024))
    pair.paste(tile)
    pair.paste(ImageOps.mirror(tile), (136, 0))
    return pair


@lru_cache(None)
def cloth(color, width, height):
    return sprite(weave(color), {"spritetype": "tiled"}, width, height, 1)


def legend(g, center, note=False):
    start = center - (516 if note else 282)
    for i, (name, color, _) in enumerate(CATEGORIES):
        x = start + i*210
        g.reserve(name+"色标", (x, 358, x+32, 390), (x, 340, x+40, 406))
        g.put(cloth(color, 32, 32), x, 358)
        g.text(x+98, 374, name, 32, bounds=(x+42, 340, x+160, 406))
    if note:
        x = start+630
        g.draw.line((x, 355, x, 393), fill="#9A7845", width=2)
        g.text(x+250, 374, "士兵阶层示例 · 购买力 0.1×–10×", 28, GOLD,
               bounds=(x+25, 340, x+480, 406))


def xpos(value):
    return LEFT + round((1+math.log10(float(value)))*(RIGHT-LEFT)/2)


def area(g, record):
    w, h = RIGHT-LEFT, BASE-TOP
    xs = np.logspace(-1, 1, w*SCALE+1)
    bands = shares(record, xs)
    edges = np.vstack((np.ones_like(xs), 1-bands[0], bands[2], np.zeros_like(xs)))
    edges = np.rint(edges*h*SCALE).astype(int)
    g.put(cloth(GREEN, w, h), LEFT, TOP)
    for i, color in ((1, BLUE), (2, AMBER)):
        path = list(enumerate(edges[i].tolist()))
        mask = Image.new("L", (w*SCALE, h*SCALE))
        draw = ImageDraw.Draw(mask)
        draw.polygon([(0, 0), *path, (w*SCALE, 0)], fill=255)
        layer = cloth(color, w, h).copy()
        layer.putalpha(mask.resize((w, h), Image.Resampling.LANCZOS))
        g.put(layer, LEFT, TOP)
        draw.rectangle((0, 0, w*SCALE, h*SCALE), fill=0)
        draw.line(path, fill=255, width=3*SCALE)
        line = Image.new("RGBA", (w, h), CREAM)
        line.putalpha(mask.resize((w, h), Image.Resampling.LANCZOS))
        g.put(line, LEFT, TOP)
    return TOP + edges / SCALE


def chart(g, record, samples):
    panel(g, 42, 228, 1480, 1172, "购买力与消费结构演进")
    legend(g, 782, note=True)
    edges = area(g, record)
    grid = Image.new("RGBA", (RIGHT-LEFT+1, BASE-TOP+1))
    pen = ImageDraw.Draw(grid)
    for q in range(5):
        y = BASE-round(q*(BASE-TOP)/4)
        pen.line((0, y-TOP, RIGHT-LEFT, y-TOP), fill=(255, 247, 215, 97), width=2)
        g.text(119, y, f"{25*q}%", 33, CREAM, NUMBER, bounds=(64, TOP-25, LEFT-10, BASE+25))
    for key in ("0.1", "0.3", "1.0", "3.0", "10"):
        x = xpos(key)
        if key == "3.0":
            pen.line((x-LEFT, 0, x-LEFT, BASE-TOP), fill=(255, 247, 215, 70), width=2)
        g.draw.line((x, BASE, x, BASE+12), fill=GOLD, width=3)
        g.text(x, BASE+45, key+"×", 37, CREAM, NUMBER, bounds=(75, BASE+15, 1505, 1385))
    g.draw.rectangle((LEFT, TOP, RIGHT, BASE), outline="#D4B77F", width=3)
    for key, name, ratios, labels in samples:
        x = xpos(key)
        g.put(plaque(208, 60), x-104, TOP-77)
        g.border(name, x-104, TOP-77, 208, 60, 8)
        g.text(x, TOP-47, f"{key}× {name}", 30, GOLD, bounds=(x-86, TOP-71, x+86, TOP-20))
        cuts = [BASE-round((BASE-TOP)*sum(ratios[:i])) for i in range(4)]
        for i, (label, (_, _, good)) in enumerate(zip(labels, CATEGORIES)):
            lo, hi = cuts[i+1], cuts[i]
            cy = (lo+hi)//2
            small = hi-lo < 80
            size, icon = (40, 38) if small else (52, 58)
            for y in range(lo+6, hi-5, 21):
                if y+10 < cy-icon//2-8 or y > cy+icon//2+8:
                    g.draw.line((x, y, x, min(y+10, hi-4)), fill="#7B6339", width=5)
                    g.draw.line((x, y, x, min(y+10, hi-4)), fill="#FFE296", width=3)
            width = font(NUMBER, size).getbbox(label)[2]
            left = x-(icon+10+width)//2
            right = left+icon+10+width
            pen.rectangle((left-LEFT-10, cy-TOP-icon//2-4, right-LEFT+10, cy-TOP+icon//2+4),
                          fill=(0, 0, 0, 0))
            span = slice((left-LEFT)*SCALE, (right-LEFT+1)*SCALE)
            bounds = (left-2, edges[i+1, span].max()+3, right+2, edges[i, span].min()-3)
            g.icon("icons/trade_goods/icon_goods_"+good, left+icon//2, cy, icon, bounds=bounds)
            g.text(left+icon+10+width/2, cy, label, size, INK, NUMBER, bounds=bounds, shadow=False)
        for y in cuts[1:-1]:
            g.draw.polygon([(x-8, y), (x, y-8), (x+8, y), (x, y+8)], fill=GOLD, outline=INK, width=2)
    g.put(grid, LEFT, TOP)


def comparison(g, samples):
    panel(g, 1544, 228, 974, 582, "三档生活水平篮子对比")
    legend(g, 2031)
    x, w, h = 1586, 890, 69
    for i, (key, name, ratios, labels) in enumerate(samples):
        y = 454+124*i
        g.text(x+76, y-30, f"{key}× {name}", 32, GOLD, bounds=(x-5, y-55, x+166, y-6))
        g.draw.line((x+180, y-29, x+w, y-29), fill="#52616A", width=1)
        for j, (label, (_, color, _)) in enumerate(zip(labels, CATEGORIES)):
            a, b = (x+round(w*sum(ratios[:k])) for k in (j, j+1))
            g.put(cloth(color, w, h).crop((a-x, 0, b-x, h)), a, y)
            g.draw.rectangle((a, y, b-1, y+h-1), outline="#E9DAB9")
            size = next(s for s in range(41, 20, -1) if font(NUMBER, s).getbbox(label)[2] <= b-a-8)
            g.text((a+b)/2, y+h/2, label, size, INK, NUMBER,
                   bounds=(a+3, y+3, b-3, y+h-3), shadow=False)


def ledger_tile():
    # The laws DDS is opaque. Cut out its white paper at the inner chamfer
    # before nine-slicing, so the slate shows through without a white halo.
    source = texture("component_tiles/laws_background_frame")
    rim = ImageOps.colorize(source.convert("L"), "#070F15", "#C29E57",
                            blackpoint=48, whitepoint=245)
    mask = Image.new("L", source.size, 255)
    ImageDraw.Draw(mask).polygon([(26, 44), (44, 26), (205, 26), (223, 44),
                                  (223, 205), (205, 223), (44, 223), (26, 205)], fill=0)
    rim.putalpha(mask)
    trim = sprite(rim, {"spritetype": "corneredstretched", "spriteborder": [56, 56]}, 442, 194, .5)
    slate = texture("backgrounds/window_bg_texture").resize(trim.size)
    return Image.alpha_composite(tinted(slate, "#010B11", "#223D49"), trim)


def mechanisms(g):
    panel(g, 1544, 834, 974, 566, "核心机制联动")
    cards = (
        ("3 大消费层", "必需 · 改善 · 奢侈", "icons/resources/gold", GOLD),
        ("20 替代组", f"{GOODS_COUNT} 种商品价高平替", "icons/map_modes/sol_substitution", GREEN),
        ("7 阶层篮子", "贵族至农民独立核算", "icons/pops/soldiers", GREEN),
        ("全界面实装", "地点 · 国家 · 地图模式", LIVING, GOLD),
    )
    tile = ledger_tile()
    for i, (title, caption, art, color) in enumerate(cards):
        x, y = 1576+i%2*468, 959+i//2*218
        g.put(tile, x, y)
        g.border(title, x, y, *tile.size, 14)
        bounds = (x+26, y+16, x+416, y+178)
        g.icon(art, x+92, y+73, 90, bounds=bounds)
        g.text(x+274, y+73, title, 47, color, bounds=bounds)
        g.text(x+221, y+142, caption, 30, CREAM, BODY, bounds=bounds)


def main():
    record = load_data()
    samples = list(milestones(record))
    g = Canvas()
    header(g)
    chart(g, record, samples)
    comparison(g, samples)
    mechanisms(g)
    expected = [v for *_, row in samples for v in row]
    if [v for v in g.labels if "." in v and v.endswith("%")] != expected*2:
        raise ValueError("Area and comparison labels must both match the table")
    g.image.convert("RGB").save(OUT)
    with Image.open(OUT) as result:
        if result.size != (2560, 1440) or result.format != "PNG":
            raise ValueError("Unexpected output size or format")
        result.verify()
    print(f"{OUT} · {W}×{H} · {len(g.labels)} labels · {len(g.boxes)} bounds checked")
    print("PASS: table shares, goods counts, overlap, borders, clipping, glyph coverage, PNG integrity")


if __name__ == "__main__":
    main()
