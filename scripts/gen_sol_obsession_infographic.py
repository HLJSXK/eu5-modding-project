"""Render the Chinese SOL Obsession poster from installed EU5 and src/stable art.

Copy and milestones: docs/design/obsession/00_README.md and the 2026-12-16 brief.
Run with the eu5 Python environment (Pillow, NumPy and fontTools).
"""
import sys
from functools import lru_cache

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.dont_write_bytecode = True

from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw, ImageOps

# Share the campaign poster's exact typography, palette and EU5 texture resolver.
from gen_sol_perf_infographic import (
    AMBER, BLUE, BODY, CREAM, GAME, GOLD, GREEN, H, INK, NUMBER, RED, ROOT,
    SERIF, SILVER, W, font, sprite, texture, tinted,
)

OUT = ROOT / "assets/sol_obsession_20261216_16x9.png"
PORT = "illustrations/institutions/global_trade"
SLATE = "backgrounds/window_bg_texture"
BUTTON = "sol_obs/sol_obs_btn_"
GOODS = "icons/trade_goods/icon_goods_"
BANNER = "component_tiles/war_predition_banner_"
RIBBON = "component_tiles/playstyle_banners_military"
PANEL = "component_tiles/expeditions/expedition_illustration_frame"
BROCADE = "cards/headers/header_pattern_03"
PLAQUE = "component_tiles/events/events_card_frame"
MEDALLION = "component_tiles/specialbuildings_frame_gold"
TRADE = "component_tiles/tile_container_framed"
BADGE = "component_tiles/missions/mission_card"
RESAMPLE = Image.Resampling.LANCZOS
RULE = "#9A7845"
ROSE = "#FFAA92"


@lru_cache(None)
def dds(name):
    art = texture(name)
    art.load()
    if art.mode != "RGBA" or not art.getbbox():
        raise ValueError(f"Empty or invalid texture: {name}")
    return art


def frame(name, w, h, border, scale=1):
    return sprite(dds(name), {"spritetype": "corneredstretched",
                              "spriteborder": border}, w, h, scale)


def bronze(trim, midtone):
    """Keep the engraved shadows, raised highlights and transparent cutouts."""
    gold = ImageOps.colorize(trim.convert("L"), "#160F0C", "#FFE5A7",
                             mid="#C8A258", midpoint=midtone, whitepoint=midtone+85)
    gold.putalpha(trim.getchannel("A"))
    return gold


@lru_cache(None)
def plaque_base():
    # Follow the event card's curved silhouette, including its stepped shoulders.
    trim = bronze(frame(PLAQUE, 812, 246, [234, 84], .56), 96)
    inside = trim.getchannel("A").point(lambda a: 128 if a > 128 else 0)
    ImageDraw.floodfill(inside, (406, 123), 255)
    return trim, inside.point(lambda v: 255 if v == 255 else 0)


def plaque(tint):
    trim, inside = plaque_base()
    slate = dds(SLATE).resize(trim.size)
    cloth = Image.composite(tinted(slate, "#060E16", tint),
                            tinted(slate, "#040B11", "#182733"),
                            ImageOps.invert(Image.radial_gradient("L")).resize(trim.size))
    cloth.putalpha(inside)
    cloth.alpha_composite(trim)
    return cloth


@lru_cache(None)
def medallion():
    # Turn the four scrolls away from the diagonal silhouettes of the goods.
    ring = dds(MEDALLION).resize((184, 184), RESAMPLE)
    ring = ring.rotate(45, resample=Image.Resampling.BICUBIC, expand=True)
    return ring.crop(ring.getbbox())


@lru_cache(None)
def badge():
    # Matching mask and openwork sides from the missions set.
    mask = frame(BADGE, 496, 184, [40, 62], .86)
    trim = frame(BADGE + "_frame", 496, 184, [40, 62], .86)
    cloth = tinted(dds(SLATE).resize(mask.size), "#030D17", "#29495B")
    cloth.putalpha(mask.getchannel("A"))
    cloth.alpha_composite(trim)
    return cloth


@lru_cache(None)
def trade_tile():
    tile = frame(TRADE, 386, 90, [42, 42], .8)
    face = tinted(dds(SLATE).resize(tile.size), "#061019", "#2B4856")
    # The source has a slate face (luma 11) and a blue rim (luma 85).
    edge = tile.convert("L").point(lambda v: (v-11)*255/74)
    face.paste("#B79248", mask=edge)
    face.putalpha(tile.getchannel("A"))
    return face


def fabric(color, w, h):
    """Keep the original diamond weave horizontal, including on short lanes."""
    variant = {RED: "red", AMBER: "ghw", GREEN: "ghw", BLUE: "blue"}[color]
    source = dds("progressbars/war_progress_" + variant)
    tile = source.resize((round(h * source.width / source.height), h), RESAMPLE)
    cloth = sprite(tile, {"spritetype": "tiled"}, w, h, 1)
    luma = ImageOps.autocontrast(cloth.convert("L"), cutoff=1)
    fill = ImageOps.colorize(luma, INK, "#FFF1C7", mid=color)
    return Image.blend(Image.new("RGB", fill.size, color), fill, .24).convert("RGBA")


@lru_cache(None)
def cmap(face):
    with TTFont(GAME / "loading_screen/fonts" / face) as tt:
        return {code for code, name in tt.getBestCmap().items() if tt.getGlyphID(name)}


class Poster:
    def __init__(self):
        self.image = Image.new("RGBA", (W, H), INK)
        self.draw = ImageDraw.Draw(self.image)
        self.items = []
        self.glyphs = set()
        self.labels = 0

    def put(self, art, x, y):
        if x < 0 or y < 0 or x + art.width > W or y + art.height > H:
            raise ValueError(f"Image outside canvas at {x}, {y}")
        self.image.alpha_composite(art, (x, y))

    def reserve(self, name, box):
        """Check final ink bounds, including shadows, against every label and icon."""
        l, t, r, b = box
        if not (0 <= l < r <= W and 0 <= t < b <= H):
            raise ValueError(f"Clipped {name}: {box}")
        for other, (x0, y0, x1, y1) in self.items:
            if l < x1 and r > x0 and t < y1 and b > y0:
                raise ValueError(f"Overlap: {name} {box} / {other} {(x0, y0, x1, y1)}")
        self.items.append((name, box))

    def text(self, x, y, value, size, w, h, color=CREAM, face=SERIF, *, shadow=True):
        """Fit each whole label in its allotted slot. Never truncate or shrink it."""
        f = font(face, size)
        for ch in set(value) - {" "}:
            if ord(ch) not in cmap(face) or not f.getmask(ch).getbbox():
                raise ValueError(f"Missing glyph {ch!r} in {face}")
            self.glyphs.add((face, ch))
        l, t, r, b = f.getbbox(value)
        px, py = round(x - (l + r) / 2), round(y - (t + b) / 2)
        bounds = (px + l, py + t, px + r + int(shadow), py + b + 2 * int(shadow))
        if (bounds[0] < x - w/2 or bounds[2] > x + w/2
                or bounds[1] < y - h/2 or bounds[3] > y + h/2):
            raise ValueError(f"{value} {bounds} exceeds {w}×{h} at {x},{y}")
        self.reserve(value, bounds)
        if shadow:
            self.draw.text((px + 1, py + 2), value, font=f, fill="#071013")
        self.draw.text((px, py), value, font=f, fill=color)
        self.labels += 1

    def icon(self, name, x, y, size):
        art = dds(name).resize((size, size), RESAMPLE)
        left, top = x - size//2, y - size//2
        self.reserve(name, (left, top, left + size, top + size))
        self.put(art, left, top)

    def diamond(self, x, y, radius=5, color=GOLD):
        self.draw.polygon([(x-radius, y), (x, y-radius), (x+radius, y), (x, y+radius)], color)

    def divider(self, x, y, title, half_width):
        gap = font(SERIF, 36).getbbox(title)[2]//2 + 25
        for sign in (-1, 1):
            edge = x + sign * gap
            self.draw.line((edge, y, x + sign * half_width, y), RULE, 2)
            self.diamond(edge, y)
        self.text(x, y, title, 36, 2 * gap - 24, 50, GOLD)


def header(g):
    g.put(tinted(dds(SLATE).resize((W, H)), "#090E13", "#283237"), 0, 0)
    scene = dds(PORT).resize((1512, 616), RESAMPLE)
    # Leave the cargo and ship visible on either side of the central ribbon.
    for left, dest in ((0, 0), (756, W - 756)):
        strip = scene.crop((left, 278, left + 756, 616))
        fade = Image.new("L", (1, strip.height))
        fade.putdata([round(205 * min(1, (strip.height-i)/180)) for i in range(strip.height)])
        side = Image.new("L", (strip.width, 1))
        side.putdata([round(255 * min(1, (strip.width-i)/225)) for i in range(strip.width)])
        if left:
            side = ImageOps.mirror(side)
        strip.putalpha(ImageChops.multiply(fade.resize(strip.size), side.resize(strip.size)))
        g.put(strip, dest, 0)
    g.put(frame(RIBBON, 1480, 206, [75, 38], 1.48), 540, 2)
    g.icon("icons/sol/sol_living_standard", 695, 93, 128)
    g.text(1145, 94, "SOL 痴迷与时尚扩散", 76, 728, 104, "#F9E5B9")
    g.put(frame(BANNER + "brown", 410, 76, [34, 20]), 1526, 59)
    g.text(1731, 94, "EU5 1.4 · 咖啡 · 茶 · 烟草", 29, 360, 48, GOLD)


def heroes(g):
    cards = (
        ("coffee", "咖啡", "也门起源 · 跨越欧亚", "洗礼咖啡", "咖啡馆浪潮", GOLD, "#926A3D", "brown"),
        ("tea", "茶", "东方远航 · 饮茶争霸", "1600 入欧", "咖啡↔茶转向", GREEN, "#388379", "color_green"),
        ("tobacco", "烟草", "新大陆传入 · 全球试销", "1520 跨洋", "旧大陆与东亚", ROSE, "#945551", "color_red"),
    )
    ring = medallion()
    for i, (key, name, subtitle, first, second, color, tint, banner) in enumerate(cards):
        x = 42 + i * 832
        g.put(plaque(tint), x, 212)
        cx, cy = x+124, 335
        g.put(ring, cx-ring.width//2, cy-ring.height//2)
        dx, dy = (-2, 3) if key == "tobacco" else (0, 0)
        g.icon(GOODS + key, cx+dx, cy+dy, 114)
        g.draw.line((x+231, 262, x+231, 408), RULE, 2)
        g.diamond(x+231, 335, 6, color)
        g.text(x+324, 294, name, 56, 144, 78, color)
        g.text(x+566, 295, subtitle, 31, 332, 54)
        for offset, label in ((373, first), (617, second)):
            g.put(frame(BANNER + banner, 236, 68, [32, 16]), x+offset-118, 344)
            g.text(x+offset, 375, label, 28, 194, 44, color)


def panel(g, x, w, title):
    y, h = 480, 920
    g.put(tinted(dds(SLATE).resize((w, h)), "#040E16", "#2B4352"), x, y)
    pattern = sprite(dds(BROCADE), {"spritetype": "tiled"}, w, 88, 88/60)
    g.put(tinted(pattern, "#030E15", "#396068"), x, y+10)
    g.draw.line((x+7, y+98, x+w-8, y+98), RULE, 3)
    g.put(bronze(frame(PANEL, w, h, [64, 64]), 112), x, y)
    g.text(x+w//2, y+48, title, 46, w-130, 72, "#F3D69C")


def arrow(g, start, end, y):
    direction = 1 if end > start else -1
    neck = end - 18 * direction
    g.draw.line((start, y, neck, y), GOLD, 4)
    g.draw.polygon([(neck, y-10), (end, y), (neck, y+10)], GOLD)


def gauge(g):
    for x, label in ((128, "−100"), (736, "0"), (1344, "+100")):
        g.text(x, 845, label, 34, 96, 42, CREAM, NUMBER)
    arrow(g, 696, 192, 845)
    arrow(g, 776, 1280, 845)
    for i, (color, label) in enumerate(((RED, "拒绝"), (BLUE, "风潮"), (GREEN, "痴迷"))):
        x = 82 + 436 * i
        cloth = fabric(color, 436, 60)
        if color == BLUE:
            cloth = Image.blend(cloth, Image.new("RGBA", cloth.size, "#344C5B"), .76)
        g.put(cloth, x, 872)
        g.text(x+218, 901, label, 34, 200, 50, CREAM if i == 1 else INK, shadow=i == 1)
    g.draw.rectangle((82, 872, 1389, 931), outline=GOLD, width=2)
    for x in (82, 736, 1389):
        g.draw.line((x, 865, x, 879), GOLD, 3)
        g.diamond(x, 872, 6)


def flow(g):
    panel(g, 42, 1388, "传播与立场博弈")
    g.divider(736, 622, "① 贸易热度蔓延", 650)
    for x, label in zip((274, 736, 1198), ("产地 / 出口贸易", "热度 ≥20 成潮", "热度 ≥60 辐射全市场")):
        g.put(trade_tile(), x-193, 660)
        g.text(x, 705, label, 32, 336, 50)
    for x in (505, 967):
        arrow(g, x-25, x+25, 705)

    g.divider(736, 793, "② 国内政策博弈", 650)
    gauge(g)
    policies = (
        ("restrict", "严管", "−280%", RED),
        ("ignore", "忽视", "0%", SILVER),
        ("promote", "促进", "+260%", GREEN),
    )
    for x, (key, label, rate, color) in zip((292, 736, 1180), policies):
        g.put(dds(BUTTON + key).resize((420, 164), RESAMPLE), x-210, 952)
        g.icon("icons/generic_actions/sol_obs_policy_" + key, x-101, 1034, 110)
        g.text(x+56, 997, label, 35, 162, 50)
        g.text(x+56, 1063, rate, 66, 202, 68, color, NUMBER)

    g.divider(736, 1161, "③ 三重结局定型", 650)
    outcomes = (
        ("color_red", "拒绝", "−100 · 清除主导", ROSE),
        ("brown", "传统", "退潮沉淀 · 留存风俗", GOLD),
        ("color_green", "痴迷", "+100 · 永久重塑需求", GREEN),
    )
    for x, (style, name, effect, color) in zip((292, 736, 1180), outcomes):
        g.put(frame(BANNER + style, 420, 162, [32, 16], 1.5), x-210, 1200)
        g.text(x, 1246, name, 42, 280, 56, color)
        g.text(x, 1310, effect, 30, 336, 48)


def showcase(g):
    panel(g, 1452, 1066, "原生内容与时代浪潮")
    cards = (
        ("3", "原生局势", "咖啡 · 茶 · 烟草", "institutions/global_trade"),
        ("13", "旗舰历史 DHE", "专属历史事件链", "events/history"),
        ("18", "原生解锁", "建筑与风尚特权", "buildings/grand_marketplace"),
        ("39", "通用与传承事件", "33 通用 + 6 传承", "trade_goods/icon_goods_books"),
    )
    for i, (count, label, note, icon) in enumerate(cards):
        x, y = 1729 + (i % 2)*512, 602 + (i // 2)*197
        g.put(badge(), x-248, y)
        g.icon("icons/" + icon, x-58, y+53, 86)
        g.text(x+46, y+54, count, 84, 116, 82, GOLD, NUMBER)
        g.text(x, y+115, label, 32, 380, 44)
        g.text(x, y+154, note, 24, 360, 34, "#BAC5CA", BODY)


def year_x(year):
    return 1580 + round((year-1350) * 868 / 450)


def wave(g, year, y, color):
    """Taper the weave at introduction. Height is illustrative, not a data series."""
    x = year_x(year)
    w, h = year_x(1800) - x, 32
    cloth = fabric(color, w, h)
    mask = Image.new("L", (w*4, h*4))
    edge = []
    for i in range(w*4):
        t = min(1, i / (w * 3))
        edge.append((i, round((h-6)*4 * (1 - t*t*(3-2*t)))))
    md = ImageDraw.Draw(mask)
    md.polygon(edge + [(w*4-1, h*4-1), (0, h*4-1)], 255)
    cloth.putalpha(mask.resize(cloth.size, RESAMPLE))
    g.put(cloth, x, y-h)
    g.draw.line((year_x(1350), y, x, y), "#50626A", 2)
    g.draw.line((x, y, year_x(1800), y), color, 2)
    g.diamond(x, y-2, 10, GOLD)
    g.diamond(x, y-2, 6, INK)


def timeline(g):
    g.divider(1985, 1026, "14–18 世纪三品浪潮时间轴", 494)
    g.draw.line((1580, 1100, 2448, 1100), RULE, 2)
    for year in (1350, 1450, 1550, 1650, 1750, 1800):
        x = year_x(year)
        g.text(x, 1073, str(year), 30, 80, 36, GOLD, NUMBER)
        g.diamond(x, 1100)
        for y in range(1114, 1361, 14):
            g.draw.line((x, y, x, y+5), "#344A56")
    lanes = (
        ("coffee", AMBER, 1400, "也门起源", "欧亚盛行"),
        ("tobacco", RED, 1520, "1520 试销入欧", "席卷旧大陆与东亚"),
        ("tea", GREEN, 1600, "1600 破冰入欧", "低地 / 不列颠普及"),
    )
    for i, (key, color, start, early, late) in enumerate(lanes):
        y = 1180 + i*90
        g.icon(GOODS + key, 1525, y-32, 68)
        wave(g, start, y, color)
        g.text(year_x(start), y-50, early, 28, 220, 40)
        g.text(year_x(1730), y-54, late, 28, 260, 40)


def main():
    g = Poster()
    header(g)
    heroes(g)
    flow(g)
    showcase(g)
    timeline(g)
    rgb = g.image.convert("RGB")
    rgb.save(OUT)
    with Image.open(OUT) as check:
        if check.format != "PNG" or check.size != (2560, 1440) or check.tobytes() != rgb.tobytes():
            raise ValueError("PNG round-trip failed")
    print(f"{OUT} · {W}×{H} · {dds.cache_info().currsize} DDS loaded")
    print(f"{g.labels} labels · {len(g.items)-g.labels} icons · {len(g.glyphs)} font/glyph pairs")
    print("PASS: 0 overlaps, 0 clipped labels/icons, 0 missing glyphs, PNG verified")


if __name__ == "__main__":
    main()
