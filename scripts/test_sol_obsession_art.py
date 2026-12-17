"""Audit the Obsession art inventory against the deployed EU5 lookup keys."""
from hashlib import sha256
from pathlib import Path
import re
import struct
import sys
import xml.etree.ElementTree as ET

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PIL import Image
import pytest

import sol_obsession_art as art
from test_sol_obsession_trial import parse


SRC = art.ROOT / "src"
ROOTS = (SRC / "stable", SRC / "sol_standalone")
TRIAL = SRC / "sol_obsession_trial"
ICONS = Path("main_menu/gfx/interface/icons")
BANNERS = Path("main_menu/gfx/interface/illustrations/situation")
GOODS = ("coffee", "tea", "tobacco")
SIZES = {
    "icon_128": (128, 128), "modifier_64": (64, 64), "arrow_168x52": (168, 52), "card_64x90": (64, 90),
    "banner_1080x440": (1080, 440), "square_png": (128, 128), "button_png": (296, 120),
}


def test_complete_manifest():
    art.check_manifest()
    assert not art.PLANNED
    assert len(art.VECTORS) == 14 and len(art.PAINTINGS) == 15 and len(art.ORIGINALS) == 10
    assert set(art.VECTORS) == {*art.COMMODITIES, *art.CONCEPTS, art.MODIFIER, art.CABINET,
                                *art.BUILDINGS, *art.ARROWS.values()}
    assert set(art.ARROWS) == {"left", "right"}
    for side, asset in art.ARROWS.items():
        assert asset.targets == (f"in_game/gfx/interface/sol_obs/sol_obs_drift_{side}.dds",)
        assert asset.profile == "arrow_168x52"
    assert set(art.PAINTINGS) == {*art.BANNERS.values(), *art.REFORMS, *art.CLERGY, *art.BURGHERS}
    assert set(art.HISTORICAL) == {*art.BUILDINGS, *art.CARDS, art.CABINET}
    assert set(art.ACTIVE) == set(art.VECTORS + art.PAINTINGS)
    assert art.ALL_ASSETS == art.ACTIVE + art.ORIGINALS
    assert len({a.name for a in art.ALL_ASSETS}) == 39
    assert {a.svg for a in art.VECTORS} == set(art.ART.rglob("*.svg"))
    assert {a.png for a in art.ALL_ASSETS} == set(art.ART.rglob("*.png"))
    assert len(art.CARDS) == 11 and all(a.profile == "card_64x90" for a in art.CARDS)
    assert set(art.BANNERS) == {*GOODS, "pivot"}
    for key, asset in art.BANNERS.items():
        assert asset.name == f"sol_obs_banner_{key}"
        stem = "tea_pivot" if key == "pivot" else key
        assert asset.targets == (f"{BANNERS.as_posix()}/sol_obs_{stem}.dds",)
        assert asset.profile == "banner_1080x440"
    paths = {Path(path) for asset in art.ALL_ASSETS for path in asset.targets}
    assert len(paths) == 42
    for root in ROOTS:
        assert {file.relative_to(root) for file in root.rglob("sol_obs_*.dds")} == paths
    assert {p.relative_to(TRIAL) for p in TRIAL.rglob("*.dds")} == {
        ICONS / "map_modes" / f"sol_obs_{good}.dds" for good in GOODS
    }


def test_render_writes_only_vector_pngs(monkeypatch):
    writes = []
    monkeypatch.setattr(sys, "argv", ["sol_obsession_art.py", "--render"])
    monkeypatch.setattr(art, "render", art.read_png)
    monkeypatch.setattr(Image.Image, "save", lambda self, path: writes.append(path))
    art.main()
    assert writes == [a.png for a in art.VECTORS]


@pytest.mark.parametrize("asset", art.VECTORS, ids=lambda asset: asset.name)
def test_vector_calibration(asset):
    assert not ET.parse(asset.svg).findall(".//{*}image")
    image = art.read_png(asset)
    assert image.tobytes() == art.render(asset).tobytes()
    s50, _ = art.palette_metrics(image)
    assert s50 <= (38 if asset in art.BUILDINGS else 52)


@pytest.mark.parametrize("side", ("left", "right"))
def test_drift_arrow_has_a_point_and_an_opaque_number_field(side):
    with Image.open(ROOTS[0] / art.ARROWS[side].targets[0]) as image:
        tip, tail = (12, 155) if side == "left" else (155, 12)
        alpha = image.getchannel("A")
        assert alpha.getpixel((tip, 26)) == 255 and alpha.getpixel((tip, 12)) == 0
        assert alpha.getpixel((tail, 12)) == 255
        assert alpha.crop((36, 12, 132, 40)).getextrema() == (255, 255)
        red, green, _, _ = image.getpixel((84, 26))
        assert red > green if side == "left" else green > red


@pytest.mark.parametrize("asset", art.ALL_ASSETS, ids=lambda asset: asset.name)
def test_deployed_dds(asset):
    image = art.read_png(asset)
    w, h = SIZES[asset.profile]
    if asset in art.PAINTINGS:
        assert image.size == (w, h) and image.getchannel("A").getextrema() == (255, 255)
    data = (ROOTS[0] / asset.targets[0]).read_bytes()
    for path in asset.targets:
        assert all((root / path).read_bytes() == data for root in ROOTS)
        if "/map_modes/" in path:
            assert (TRIAL / path).read_bytes() == data
    assert data[:4] == b"DDS " and data[84:88] == b"DXT5"
    assert struct.unpack_from("<2I", data, 4) == (124, 0xA1007)
    assert struct.unpack_from("<2I", data, 76) == (32, 4)
    assert struct.unpack_from("<I", data, 108) == (0x401008,)
    height, width, linear_size, depth, mips = struct.unpack_from("<5I", data, 12)
    assert (width, height, depth, mips) == (w, h, 1, max(w, h).bit_length())
    # DXT5 stores whole 4x4 blocks, including the last row of a 64x90 card.
    offset = 128
    for level in range(mips):
        size = 16 * ((w + 3) // 4) * ((h + 3) // 4)
        if not level:
            assert linear_size == size
        alpha = Image.frombytes("RGBA", (w, h), data[offset:offset+size], "bcn", 3).getchannel("A")
        lo, hi = alpha.getextrema()
        if asset.profile in {"card_64x90", "button_png", "banner_1080x440"}:
            assert (lo, hi) == (255, 255)
        elif not level:
            assert lo == 0
            if asset.name == "sol_obs_medal_glow":
                assert 0 < hi < 255
            else:
                assert hi == 255
        offset += size
        w, h = max(1, w // 2), max(1, h // 2)
    assert offset == len(data)


@pytest.mark.parametrize("root", ROOTS, ids=lambda root: root.name)
def test_no_borrowed_art(root):
    other = {sha256(p.read_bytes()).digest() for p in root.rglob("*.dds")
             if not p.name.startswith("sol_obs_")}
    current = {sha256((root / a.targets[0]).read_bytes()).digest() for a in art.ALL_ASSETS}
    assert other and len(current) == 39 and current.isdisjoint(other)


def objects(root, path, count):
    nodes = parse((root / path).read_text(encoding="utf-8-sig"))
    blocks = [(key, body) for key, _, body in nodes if key != "namespace"]
    result = {key: {k: v.strip('"') for k, _, v in body if isinstance(v, str)} for key, body in blocks}
    assert len(result) == len(blocks) == count
    return result


@pytest.mark.parametrize("root", ROOTS, ids=lambda root: root.name)
def test_native_lookups(root):
    common = root / "in_game/common"
    for path, folder, count in (
        ("situations/SOL_obs_situations.txt", "situations", 3),
        ("../gfx/map/map_modes/SOL_obs_map_modes.txt", "map_modes", 3),
        ("estate_privileges/SOL_obs_privileges.txt", "privileges", 9),
        ("government_reforms/SOL_obs_reforms.txt", "government_reforms/illustrations", 2),
        ("building_types/SOL_obs_buildings.txt", "buildings", 3),
    ):
        keys = objects(common, path, count)
        if folder in {"situations", "map_modes"}:
            assert set(keys) == {f"sol_obs_{g}" for g in GOODS}
        for key, props in keys.items():
            assert props.get("icon", key) == key
            assert (root / ICONS / folder / f"{key}.dds").is_file(), key

    actions = objects(common, "generic_actions/SOL_obs_situation_actions.txt", 9)
    for good in GOODS:
        for policy in ("restrict", "ignore", "promote"):
            icon = actions[f"sol_obs_{good}_{policy}"]["icon"]
            assert icon == f"sol_obs_policy_{policy}"
            assert (root / ICONS / "generic_actions" / f"{icon}.dds").is_file()
        panel = (root / f"in_game/gui/panels/situation/sol_obs_{good}.gui").read_text(encoding="utf-8-sig")
        banner = f"gfx/interface/illustrations/situation/sol_obs_{good}.dds"
        assert re.findall(r'texture = "(gfx/interface/illustrations/situation/[^"]+)"', panel) == [banner]
        assert (root / "main_menu" / banner).is_file()
        for texture in re.findall(r'texture = "(gfx/[^"]+/sol_obs_\w+.dds)"', panel):
            assert any((root / mod / texture).is_file() for mod in ("in_game", "main_menu")), texture

    cabinets = objects(common, "cabinet_actions/SOL_obs_cabinet_actions.txt", 3)
    for key in ("nocturnal_crackdown", "salon_surveillance", "enforce_tobacco_ban"):
        icon = cabinets[f"sol_obs_{key}"]["icon"]
        if key == "enforce_tobacco_ban":
            assert icon == "sol_obs_enforce_tobacco_ban"
            assert (root / ICONS / "cabinet_actions" / f"{icon}.dds").is_file()
        else:
            assert f"cabinet_actions/{icon}" == art.VANILLA[key]

    menu = root / "main_menu/common"
    modifier = "sol_obs_action_policy_cost_modifier"
    assert set(objects(menu, "modifier_type_definitions/SOL_obs_price_modifiers.txt", 1)) == {modifier}
    binding = objects(menu, "modifier_icons/SOL_obs_price_modifiers.txt", 1)[modifier]["positive"]
    assert binding == f"gfx/interface/icons/modifier_types/{modifier}.dds"
    assert (root / "main_menu" / binding).is_file()
    bindings = objects(menu, "modifier_icons/SOL_obs_policy_modifiers.txt", 6)
    assert bindings.keys() == objects(menu, "modifier_type_definitions/SOL_obs_policy_modifiers.txt", 6).keys()
    for good in GOODS:
        for suffix, icon in (("spread_speed", "game_concepts/sol_obs_concept_wave"),
                             ("stance_attitude", "generic_actions/sol_obs_policy_ignore")):
            path = bindings[f"sol_obs_{good}_{suffix}"]["positive"]
            assert path == f"gfx/interface/icons/{icon}.dds"
            with Image.open(root / "main_menu" / path) as image:
                assert image.size == (128, 128)
    concepts = objects(menu, "game_concepts/SOL_obs_game_concepts.txt", 9)
    for name in ("wave", "heat", "obsession", "incumbency", "stance", "policy", "tradition", "rejection", "outcome"):
        texture = concepts[f"sol_obs_{name}"]["texture"]
        if name == "outcome":
            assert texture == art.VANILLA[name]
            continue
        if name in art.CONCEPT_REUSE:
            assert texture == f"generic_actions/{art.CONCEPT_REUSE[name]}"
        else:
            assert texture == f"game_concepts/sol_obs_concept_{name}"
        assert (root / ICONS / f"{texture}.dds").is_file()

    events = objects(root, "in_game/events/SOL_obs_events.txt", 2)
    for i in (1, 2):
        image = events[f"sol_obs_tea_pivot.{i}"]["image"]
        assert image == "gfx/interface/illustrations/situation/sol_obs_tea_pivot.dds"
        assert (root / "main_menu" / image).is_file()


@pytest.mark.parametrize("root", (*ROOTS, TRIAL), ids=lambda root: root.name)
def test_no_placeholder_references(root):
    forbidden = ("columbian_exchange.dds", "pardon_price_cost_modifier.dds", "stabilize_country")
    for path in root.rglob("*"):
        if path.suffix not in {".txt", ".gui", ".yml"} or "sol_obs" not in path.name.lower():
            continue
        source = path.read_text(encoding="utf-8-sig").lower()
        assert not any(token in source for token in forbidden), path
