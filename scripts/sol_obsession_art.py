"""Offline Obsession art inventory. Requires CairoSVG (native Cairo), Pillow and NumPy.

--render writes only vector-derived PNGs. --check compares decoded pixels, independent
of timestamps and compression. --dds-dir exports a separate mod-relative preview tree.
--banner-sheet stacks the four full-size situation and pivot illustrations.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from dds_image_lib import RgbaImage, build_dds_header, build_mipmap_chain, encode_dxt5
from icon_keying import area_resample

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "assets/icons/obsession"
ICONS = "main_menu/gfx/interface/icons"
PANEL = "in_game/gfx/interface/sol_obs"
ILLUSTRATIONS = "main_menu/gfx/interface/illustrations/situation"
GOODS = ("coffee", "tea", "tobacco")
POLICIES = ("restrict", "ignore", "promote")


@dataclass(frozen=True)
class Profile:
    size: tuple[int, int]
    png_size: tuple[int, int] | None = None
    margin: int = 0


PROFILES = {
    "icon_128": Profile((128, 128), margin=6),
    "modifier_64": Profile((64, 64), margin=3),
    "arrow_168x52": Profile((168, 52), margin=2),
    "card_64x90": Profile((64, 90)),
    "banner_1080x440": Profile((1080, 440)),
    # Existing PNGs are delivered at double density except for the button faces.
    "square_png": Profile((128, 128), (256, 256)),
    "button_png": Profile((296, 120)),
}


@dataclass(frozen=True)
class Asset:
    name: str
    profile: str
    folders: tuple[str, ...]
    output_name: str | None = None

    @property
    def svg(self):
        return ART / "svg" / (self.name + ".svg")

    @property
    def png(self):
        return ART / (self.name + ".png")

    @property
    def targets(self):
        return tuple(f"{folder}/{self.output_name or self.name}.dds" for folder in self.folders)


def icon(key, folder, profile="icon_128"):
    return Asset("sol_obs_" + key, profile, (f"{ICONS}/{folder}",))


BUILDINGS = tuple(icon(key, "buildings") for key in (
    "java_coffee_estate", "enlightenment_coffeehouse", "tea_road_caravanserai"))
REFORMS = tuple(icon(key, "government_reforms/illustrations", "card_64x90")
                for key in ("tea_horse_bureau", "royal_tobacco_monopoly"))
CLERGY = tuple(icon(key, "privileges", "card_64x90") for key in (
    "blessed_beverage", "infidel_drink_ban", "orthodox_tobacco_ban"))
BURGHERS = tuple(icon(key, "privileges", "card_64x90") for key in (
    "coffee_tobacco_tax_farm", "royal_tea_charter", "free_tea_trade_charter",
    "tobacco_currency_charter", "frontier_tobacco_levy", "free_tobacco_market"))

COMMODITIES = tuple(
    Asset(f"sol_obs_{good}", "icon_128", (f"{ICONS}/situations", f"{ICONS}/map_modes"))
    for good in GOODS
)
CONCEPTS = tuple(icon("concept_" + key, "game_concepts")
                 for key in ("wave", "heat", "obsession", "incumbency"))
MODIFIER = icon("action_policy_cost_modifier", "modifier_types", "modifier_64")
CABINET = icon("enforce_tobacco_ban", "cabinet_actions")
CARDS = (*REFORMS, *CLERGY, *BURGHERS)
HISTORICAL = (*BUILDINGS, *CARDS, CABINET)
BANNERS = {
    key: Asset(f"sol_obs_banner_{key}", "banner_1080x440", (ILLUSTRATIONS,),
               output_name="sol_obs_tea_pivot" if key == "pivot" else f"sol_obs_{key}")
    for key in (*GOODS, "pivot")
}
ARROWS = {side: Asset(f"sol_obs_drift_{side}", "arrow_168x52", (PANEL,)) for side in ("left", "right")}
VECTORS = (*COMMODITIES, *CONCEPTS, MODIFIER, CABINET, *BUILDINGS, *ARROWS.values())
PAINTINGS = (*BANNERS.values(), *CARDS)
ACTIVE = VECTORS + PAINTINGS

POLICY_ICONS = {key: icon("policy_" + key, "generic_actions", "square_png") for key in POLICIES}
PLAQUES = {key: Asset("sol_obs_btn_" + key, "button_png", (PANEL,)) for key in POLICIES}
MEDALS = {key: Asset("sol_obs_medal_" + key, "square_png", (PANEL,))
          for key in ("obsession", "rejection", "tradition", "glow")}
ORIGINALS = (*POLICY_ICONS.values(), *PLAQUES.values(), *MEDALS.values())

ALL_ASSETS = ACTIVE + ORIGINALS
PLANNED = ()

VANILLA = {
    "nocturnal_crackdown": "cabinet_actions/increase_control",
    "salon_surveillance": "cabinet_actions/counter_espionage_action",
    "outcome": "disasters/end_requirements_green",
    "commutation_act": "burghers_estate",
    "locations": "map_subdivisons/location",
    "market": "flat_icons/trade_market/demand",
    **{f"historical_{g}": f"trade_goods/illustrations/icon_goods_{g}" for g in GOODS},
    **{f"panel_{g}": f"trade_goods/icon_goods_{g}" for g in GOODS},
    **{f"inline_{g}": f"@{g}!" for g in GOODS},
}
CONCEPT_REUSE = {
    "stance": "sol_obs_policy_ignore", "policy": "sol_obs_policy_promote",
    "rejection": "sol_obs_policy_restrict", "tradition": "sol_obs_policy_ignore",
}


# Game concepts are relative to GAME_CONCEPT_ICON_PATH and omit the extension.
CONCEPT_TEXTURES = {
    **{asset.name.removeprefix("sol_obs_concept_"): asset.targets[0].removeprefix(ICONS + "/").removesuffix(".dds")
       for asset in CONCEPTS},
    **{name: f"generic_actions/{key}" for name, key in CONCEPT_REUSE.items()},
    "outcome": VANILLA["outcome"],
}


def vanilla_icon(name):
    return f"gfx/interface/icons/{VANILLA[name]}.dds"


def check_manifest(*, rendering=False):
    names, targets = set(), set()
    for asset in ALL_ASSETS + PLANNED:
        if asset.name in names or not re.fullmatch(r"sol_obs_[a-z0-9_]+", asset.name):
            raise ValueError(f"duplicate or invalid asset: {asset.name}")
        if asset.output_name is not None and not re.fullmatch(r"sol_obs_[a-z0-9_]+", asset.output_name):
            raise ValueError(f"invalid DDS stem: {asset.output_name}")
        names.add(asset.name)
        if (asset.profile not in PROFILES or not asset.targets
                or asset.profile.endswith("_png") != (asset in ORIGINALS)
                or bool(PROFILES[asset.profile].margin) != (asset in VECTORS)):
            raise ValueError(f"invalid profile or missing target: {asset.name}")
        for target in asset.targets:
            if target in targets or ".." in Path(target).parts or not target.startswith(
                    ("main_menu/gfx/", "in_game/gfx/")):
                raise ValueError(f"invalid or duplicate DDS target: {target}")
            targets.add(target)
    for ext, expected in (("png", {a.png for a in ALL_ASSETS}), ("svg", {a.svg for a in VECTORS})):
        found = set(ART.rglob(f"*.{ext}"))
        if found - expected:
            raise ValueError(f"unregistered {ext}: {sorted(found - expected)}")
        if rendering and ext == "png":
            expected -= {a.png for a in VECTORS}
        if expected - found:
            raise ValueError(f"missing {ext}: {sorted(expected - found)}")
    if set(CONCEPT_REUSE.values()) - names:
        raise ValueError("unresolved concept artwork")


def cairo_svg():
    # Direct python.exe invocation does not activate Conda's Windows DLL paths.
    # Poppler also ships Cairo on workstations with the Codex runtime.
    if sys.platform != "win32" or "cairosvg" in sys.modules:
        import cairosvg
        return cairosvg
    dirs = (Path(sys.prefix) / "Library/bin",
            Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin")
    previous = os.environ["PATH"]
    try:
        os.environ["PATH"] = os.pathsep.join([previous, *(str(d) for d in dirs if d.is_dir())])
        import cairosvg
        return cairosvg
    finally:
        os.environ["PATH"] = previous


def render(asset, *, preview_scale=1):
    if asset not in VECTORS:
        raise ValueError(f"only SVG assets can be rendered: {asset.name}")
    cairo_svg()  # Load Cairo before importing the shared renderer.
    from render_sol_icon import fit, render as shaded_icon

    profile = PROFILES[asset.profile]
    width, height = (n * preview_scale for n in profile.size)
    image = fit(shaded_icon(asset.svg, edge_darken=0.42),
                size=width, margin=profile.margin * preview_scale)
    # The shared fit is square. Trim only the transparent padding around wide badges.
    top = (width - height) // 2
    return image.crop((0, top, width, top + height)) if top else image


def read_png(asset):
    p = PROFILES[asset.profile]
    size = p.png_size or p.size
    with Image.open(asset.png) as im:
        if im.format != "PNG" or im.mode != "RGBA" or im.size != size:
            raise ValueError(f"{asset.png}: expected {size} RGBA PNG")
        lo, hi = im.getchannel("A").getextrema()
        if p.margin or asset.profile == "square_png":
            glow = asset.name == "sol_obs_medal_glow"
            if lo != 0 or (not glow and hi != 255) or (glow and not 0 < hi < 255):
                raise ValueError(f"{asset.png}: invalid silhouette alpha {lo}..{hi}")
        elif lo != 255:
            raise ValueError(f"{asset.png}: expected opaque pixels")
        return im.copy()


def dds_bytes(asset, image):
    """Encode once per source. Both commodity destinations share the exact bytes."""
    source = RgbaImage(*image.size, image.tobytes())
    w, h = PROFILES[asset.profile].size
    if image.size != (w, h):
        source = area_resample(source, (0, 0, *image.size), w, h)
    levels = build_mipmap_chain(source)
    if len(levels) != max(w, h).bit_length():
        raise ValueError(f"incomplete mip chain: {asset.name}")
    blocks = [encode_dxt5(level) for level in levels]
    return build_dds_header(w, h, len(blocks[0]), "DXT5", len(blocks)) + b"".join(blocks)


def payloads(assets, *, folder=None):
    """Return only the mod-relative destinations owned by this generator."""
    files = {}
    for asset in assets:
        data = dds_bytes(asset, read_png(asset))
        for target in asset.targets:
            if folder is None or target.rpartition("/")[0] == folder:
                files[target] = data
    return files


def texture(asset):
    """Path for an explicit GUI or event binding, without its mod root."""
    target, = asset.targets
    return target.split("/", 1)[1]


def font(name, size):
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default(size=size)


def historical_sheet(images, path):
    """Enlarge buildings from SVGs and cards from their native painted pixels."""
    sheet = Image.new("RGB", (1872, 1540), "#0c1219")
    draw = ImageDraw.Draw(sheet)
    title = font("georgiab.ttf", 33)
    label = font("segoeuib.ttf", 18)
    small = font("segoeui.ttf", 18)
    gold, ivory, muted = "#e3b66b", "#f7e6c6", "#b2bec6"
    draw.text((36, 24), "Obsession   /   Fashion     ·     Historical unlocks", ivory, font=title)
    draw.text((1836, 40), "3  BUILDINGS     /     11  CARDS", gold, font=label, anchor="ra")

    def section(y, text, caption):
        draw.line((36, y, 1836, y), fill="#755735")
        draw.text((36, y + 10), text, gold, font=label)
        draw.text((1836, y + 10), caption, muted, font=small, anchor="ra")

    def pair(asset, x, y, scale):
        name = asset.name.removeprefix("sol_obs_").replace("_", " ").title()
        name = name.replace("Coffee Tobacco", "Coffee & Tobacco").replace("Tea Horse", "Tea-Horse")
        draw.text((x, y), name, ivory, font=label, anchor="ma")
        native = images[asset]
        detail = (render(asset, preview_scale=scale) if asset in VECTORS else
                  native.resize((native.width * scale, native.height * scale), Image.Resampling.NEAREST))
        gap = 48 if scale == 2 else 16
        left = x - (native.width + gap + detail.width) // 2
        for row in range(2 if scale == 2 else 1):
            top = y + 36 + row * 272
            if scale == 2:
                draw.rectangle((x - 292, top, x + 291, top + 271), ("#141c24", "#d8cbb4")[row])
            center = top + 136
            sheet.paste(native, (left, center - native.height // 2), native)
            sheet.paste(detail, (left + native.width + gap, center - detail.height // 2), detail)

    section(86, "BUILDINGS", "128 × 128    /    1× PNG + 2× SVG    /    Navy and parchment")
    for i, asset in enumerate(BUILDINGS):
        pair(asset, 336 + i * 600, 134, 2)
    cards = "64 × 90    /    1× PNG + 3× pixels"
    section(742, "GOVERNMENT REFORMS", cards)
    draw.text((756, 752), "CLERGY PRIVILEGES", gold, font=label)
    draw.line((756, 796, 756, 1088), fill="#423728")
    for i, asset in enumerate(REFORMS + CLERGY):
        pair(asset, 216 + i * 360, 788, 3)
    section(1124, "BURGHERS PRIVILEGES", cards)
    for i, asset in enumerate(BURGHERS):
        pair(asset, 186 + i * 300, 1172, 3)
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, format="PNG")
    print(f"Sheet: {path} {sheet.size}")


def palette_metrics(image):
    """Median HSV saturation (%) and mean Rec. 709 luma for alpha >= 128."""
    rgba = np.asarray(image.convert("RGBA"))
    rgb = rgba[rgba[..., 3] >= 128, :3].astype(float)
    peak = rgb.max(axis=1)
    saturation = (peak - rgb.min(axis=1)) / np.maximum(peak, 1)
    return 100 * np.median(saturation), (rgb @ [0.2126, 0.7152, 0.0722]).mean()


def banner_sheet(images, path):
    sheet = Image.new("RGB", (1128, 2016), "#0c1219")
    draw = ImageDraw.Draw(sheet)
    titles = ("Coffee", "Tea", "Tobacco", "Coffee & Tea  ·  Drink Pivot")
    for i, (asset, title) in enumerate(zip(BANNERS.values(), titles)):
        top = 56 + 498 * i
        draw.text((24, top - 40), title, "#f7e6c6", font=font("georgiab.ttf", 23))
        sat, luma = palette_metrics(images[asset])
        caption = f"{asset.output_name}.dds    /    1080 × 440      S50 {sat:.1f}%      Mean luma {luma:.1f}"
        draw.text((1104, top - 34), caption,
                  "#d8b274", font=font("segoeui.ttf", 16), anchor="ra")
        sheet.paste(images[asset], (24, top))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, format="PNG")
    print(f"Sheet: {path} {sheet.size}")


def contact_sheet(images, path):
    title = font("georgiab.ttf", 32)
    label = font("segoeuib.ttf", 20)
    small = font("segoeui.ttf", 17)
    pad, gap = 32, 16
    width = max(540, max(im.width for im in images.values()) * 3 + 96)
    heights = [max(162, 2 * im.height + 24) for im in images.values()]
    sheet = Image.new("RGB", (2 * width + 2 * pad + gap, 138 + sum(h + 64 for h in heights)), "#0c1219")
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 18), "Obsession   /   Fashion", "#f0d195", font=title)
    for i, caption in enumerate(("NAVY     #141c24", "PARCHMENT     #d8cbb4")):
        draw.text((pad + i * (width + gap), 78), caption + "      1×    /    2×", "#c5b799", font=small)
    y = 110
    for (asset, im), height in zip(images.items(), heights):
        tag = "PNG reference" if asset in ORIGINALS else asset.profile
        draw.text((pad, y + 9), asset.name, "#f3dfb2", font=label)
        draw.text((pad + width, y + 12), f"{tag}    {im.width} × {im.height}", "#b2bec6", font=small, anchor="ra")
        y += 46
        for i, bg in enumerate(("#141c24", "#d8cbb4")):
            left = pad + i * (width + gap)
            draw.rectangle((left, y, left + width - 1, y + height - 1), fill=bg)
            for scale, center in ((1, width // 6), (2, 2 * width // 3)):
                view = im if scale == 1 else im.resize((im.width * 2, im.height * 2), Image.Resampling.NEAREST)
                sheet.paste(view, (left + center - view.width // 2, y + (height - view.height) // 2), view)
        y += height + 18
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, format="PNG")
    print(f"Sheet: {path} {sheet.size}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render", action="store_true", help="refresh active SVG-derived PNGs")
    parser.add_argument("--check", action="store_true", help="verify sources, PNG pixels and alpha")
    parser.add_argument("--contact-sheet", type=Path, metavar="PNG")
    parser.add_argument("--banner-sheet", type=Path, metavar="PNG")
    parser.add_argument("--historical-sheet", type=Path, metavar="PNG",
                        help="show historical unlocks at native and enlarged sizes")
    parser.add_argument("--dds-dir", type=Path, help="export DXT5 previews with full mip chains")
    args = parser.parse_args()
    if not any(vars(args).values()):
        parser.error("select an operation")
    check_manifest(rendering=args.render)
    images = {}
    for asset in ALL_ASSETS:
        expected = None
        if asset in VECTORS and (args.render or args.check):
            expected = render(asset)
            if args.render:
                expected.save(asset.png)
        image = read_png(asset)
        if args.check and expected and image.tobytes() != expected.tobytes():
            raise ValueError(f"stale {asset.png}, run --render")
        images[asset] = image
    if args.render or args.check:
        print(f"OK: {len(VECTORS)} SVGs, {len(PAINTINGS)} oil paintings, {len(ORIGINALS)} original PNGs, {len(PLANNED)} planned")
    if args.dds_dir:
        for asset, image in images.items():
            data = dds_bytes(asset, image)
            for target in asset.targets:
                file = args.dds_dir / target
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(data)
        print(f"DDS: {args.dds_dir}")
    if args.contact_sheet:
        contact_sheet({a: im for a, im in images.items() if a not in BANNERS.values()}, args.contact_sheet)
    if args.banner_sheet:
        banner_sheet(images, args.banner_sheet)
    if args.historical_sheet:
        historical_sheet(images, args.historical_sheet)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, ImportError) as error:
        sys.exit(f"Obsession art: {error}")
