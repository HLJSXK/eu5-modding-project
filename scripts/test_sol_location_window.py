#!/usr/bin/env python3
"""Regressions for SOL location-window generation and GUI layout safety."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from collections import Counter
import unittest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".eu5-base/ai_gui_assessment/renderer"))
from eu5_gui_renderer.gui import CHILD_WRAPPERS, PROP_BLOCKS, Expander, GuiDB
from eu5_gui_renderer.pdx import parse, parse_file, scalars
from gen_sol_chain import COMPAT_TARGET_NAMES, TARGET_NAMES


class BoxLayoutAudit(Expander):
    """Use the renderer's type, using and block resolution without measuring visibility."""

    def __init__(self, db, sources):
        super().__init__(db)
        self.sources = sources
        self.hazards = set()
        self.invalid = set()
        self.bindings = set()
        self.checked = {}

    def fill(self, el, entries, outer_ctx):
        # build() has resolved the primitive kind and applied instance overrides.
        # Inspect lazy items too, without instantiating unrelated vanilla popups.
        size = next((scalars(n) for n in reversed(entries) if n.key == "size"), [])
        el.props["size"] = size
        for n in entries:
            if ((el.kind == "container" and n.key == "size") or
                    (el.kind == "widget" and n.key == "set_parent_size_to_minimum")):
                self.invalid.add(f"{Path(n.src).name}:{n.line} {el.typename}<{el.kind}> {n.key}")
        fixed = len(size) == 2 and all(re.fullmatch(r"\d+(?:\.\d+)?", d) for d in size)
        auto_box = el.kind in ("hbox", "vbox") and not fixed
        # Contextual popups have their own data context and layout root. A
        # hidden element, ignored decoration or item in this tree does not.
        popup = el.kind in ("tooltipwidget", "contextmenu_widget", "tooltip_widget")
        bindings = []
        for n in entries:
            if not n.is_block():
                if not popup and "ExtraTooltipInfo" in n.value:
                    bindings.append((n.src, n.line, n.key))
                continue
            # Scalar vectors have no child widgets. Still check their values.
            if n.key in {"size", "position", "margin", "minimumsize", "maximumsize",
                         "spriteborder", "frame_grid", "color", "tintcolor", "fonttintcolor"} and all(
                    not v.op for v in n.value):
                if not popup and any("ExtraTooltipInfo" in v.key for v in n.value):
                    bindings.append((n.src, n.line, n.key))
                continue
            if n.key in ("tooltipwidget", "contextmenu_widget") and n.src not in self.sources:
                continue
            ctx = getattr(n, "ctx", outer_ctx)
            # Shared types recur in hundreds of rows. A different override body
            # can change either axis, so the instance context is part of the key.
            key = (n.key, id(n.value), tuple((k, id(v[0])) for k, v in ctx.items()))
            if key not in self.checked:
                self.checked[key] = self.build(n.key, n.value, ctx, n.src, n.line).props
            child = self.checked[key]
            if not popup and child.get("bindings"):
                bindings.extend(child["bindings"])
            if n.key in PROP_BLOCKS and n.key not in CHILD_WRAPPERS:
                continue
            child_size = child["size"]
            percent = any("%" in d for d in child_size)
            # Also follow nested SOL decorations through fixed intermediates.
            # Vanilla tooltip internals own their fixed icon subtrees.
            nested = child.get("percent")
            if percent and (n.src in self.sources or auto_box):
                nested = f"{Path(n.src).name}:{n.line} {n.key} {child_size}"
            if nested and not popup:
                el.props["percent"] = nested
            if auto_box and nested:
                self.hazards.add(
                    f"{Path(el.src).name}:{el.line} {el.typename}<{el.kind}> {size} -> {nested}"
                )
        if bindings:
            el.props["bindings"] = bindings

    def scan(self, nodes):
        for n in nodes:
            if n.key == "types":
                self.scan(n.value)
                continue
            elif n.key.startswith("type:"):
                root = self.build(n.key[5:], [], {}, n.src, n.line)
            elif n.key.startswith("template:"):
                # A later zz_SOL definition can replace a base template.
                if self.db.templates[n.key[9:]] is not n.value:
                    continue
                root = self.build("widget", n.value, {}, n.src, n.line)
            elif n.is_block():
                root = self.build(n.key, n.value, {}, n.src, n.line)
            else:
                continue
            # Standalone tooltip fragments are checked in their caller's
            # context when instantiated, including inside ordinary widgets.
            fragments = {"TooltipListBase", "TooltipListRowContent", "TooltipTableField"}
            if root.get("bindings") and not fragments.intersection(self.db.type_chain(root.typename)):
                hits = Counter(root.get("bindings"))
                if n.key == "situation_panel":
                    # Vanilla common.gui:445 instantiates TooltipRequirementsList
                    # in its outcome item. Compare SOL's overrides with that
                    # exact parent, counting repeated bindings separately.
                    vanilla = self.build(n.key, [], {}, n.src, n.line)
                    hits -= Counter(vanilla.get("bindings", []))
                for src, line, key in hits:
                    self.bindings.add(f"{n.key} -> {Path(src).name}:{line} {key}")
            self.checked.clear()


class BoxLayoutTests(unittest.TestCase):
    def test_nested_tint_and_invalid_sizing(self):
        nodes = parse("""
            template tint { visible = "[ExtraTooltipInfo.HasSections]" }
            template layer { background = { modify_texture = { using = tint } } }
            types Test {
                type bad_container = container { size = { 570 -1 } }
                type bad_host = widget { set_parent_size_to_minimum = yes }
            }
            widget = { visible = no using = layer }
            button = { tooltipwidget = { widget = { using = layer } } }
        """, "fixture.gui")
        db = GuiDB([])
        db._register(nodes)
        audit = BoxLayoutAudit(db, {"fixture.gui"})
        audit.scan(nodes[2:])  # inspect both template uses in their caller's context
        self.assertEqual(len(audit.invalid), 2, audit.invalid)
        self.assertEqual(audit.bindings, {"widget -> fixture.gui:2 visible"})

    def test_ignored_and_inherited_percent_children(self):
        nodes = parse("""
            template frame { size = { 100% 100% } }
            template border { widget = { ignore_layout = yes using = frame } }
            types Test {
                type row = hbox { size = { -1 30 } block "content" {} }
                type edge = widget { size = { 1 100% } }
            }
            row = { blockoverride "content" { edge = {} } }
            vbox = { size = { 570 -1 } using = border }
            hbox = { widget = { visible = no size = { 20% 1 } } }
            vbox = { size = { 570 80 } using = border }
            vbox = { widget = { size = { 10 30 } using = border } }
        """, "fixture.gui")
        db = GuiDB([])
        db._register(nodes)
        audit = BoxLayoutAudit(db, {"fixture.gui"})
        audit.scan(nodes)
        self.assertEqual(len(audit.hazards), 4, audit.hazards)
        for parent in ("row<hbox>", "vbox<vbox> ['570', '-1']", "hbox<hbox> []"):
            self.assertTrue(any(parent in h for h in audit.hazards), audit.hazards)
        self.assertFalse(audit.log)

    def assert_panel_frame(self, db):
        ex = Expander(db)
        panel = ex.build("sol_location_detail_panel", [], {})
        self.assertEqual(panel.kind, "container")
        self.assertNotIn("size", panel.props)
        self.assertEqual(panel.get("parentanchor"), "top|right")
        self.assertEqual(panel.get("widgetanchor"), "top|left")
        self.assertEqual(panel.get("position"), ["0", "85"])
        self.assertEqual(panel.get("allow_outside"), "yes")
        self.assertEqual(len(panel.backgrounds), 3)
        host, = panel.children
        content, frame = host.children
        self.assertNotIn("set_parent_size_to_minimum", host.props)
        self.assertEqual(host.get("size"), ["520", "-1"])
        self.assertEqual(content.get("size"), ["520", "-1"])
        self.assertEqual((host.kind, content.kind, frame.kind), ("widget", "vbox", "widget"))
        self.assertEqual(content.get("set_parent_size_to_minimum"), "yes")
        # The entire mounted content tree, including inherited vanilla children,
        # must be percentage-free. Lazy hover cards have a separate layout.
        pending = [content]
        while pending:
            node = pending.pop()
            self.assertNotIn("%", str(node.get("size", [])), (node.src, node.line))
            pending.extend(node.children)
        self.assertFalse(any(c.get("ignore_layout") == "yes" for c in content.children))
        self.assertEqual(frame.get("size"), ["100%", "100%"])
        self.assertEqual(frame.get("alwaystransparent"), "yes")
        self.assertNotEqual(frame.get("set_parent_size_to_minimum"), "yes")
        self.assertEqual(len(frame.backgrounds), 5)  # two side rules plus three vanilla layers
        # Preserve every texture, modifier, margin and alpha. Only the five
        # context-dependent tints may differ from vanilla.
        header = content.children[0]
        self.assertEqual(header.get("size"), ["520", "54"])
        self.assertEqual(content.children[1].get("size"), ["520", "36"])
        self.assertEqual(content.children[-1].get("size"), ["520", "14"])
        self.assertEqual(frame.backgrounds[0]["margin_right"], "-519")
        self.assertEqual(frame.backgrounds[1]["margin_left"], "-519")
        for name, layers, count in (
            ("bg_contextual_tooltip", panel.backgrounds, 1),
            ("bg_contextual_tooltip_header", header.backgrounds[:2], 2),
            ("bg_tooltip_frame", frame.backgrounds[2:], 2),
        ):
            reference = ex.build("widget", db.templates[name], {}).backgrounds
            tints = [layer.pop("tintcolor") for layer in reference if "tintcolor" in layer]
            self.assertEqual(tints, ["[ExtraTooltipInfo.GetTintColor]"] * count)
            self.assertEqual(layers, reference, name)
        self.assertFalse(ex.log, ex.log)

    def test_all_sol_gui_auto_boxes(self):
        game = ROOT / ".eu5-base/reference_game_files/game"
        roots = [game, *(ROOT / "src" / name for name in TARGET_NAMES)]
        files = {r: {p.relative_to(r): p for p in sorted(r.rglob("*.gui"))} for r in roots}
        # Parse once, then resolve the winning paths and declarations per package.
        parsed = {p: parse_file(p) for paths in files.values() for p in paths.values()}
        for layer in roots[1:]:
            paths = files[layer]
            for path in paths.values():
                text = path.read_text(encoding="utf-8-sig")
                self.assertFalse("\u00b7" in text, path)
                # Glorp's copied bar and toggle are verified verbatim by
                # test_sol_lshud_ui. Only the preceding tooltip belongs to SOL.
                if path.name == "SOL_lshud_glorp_compat.gui":
                    text = text.partition("Types SOLLivingStandardGlorpCompat")[0]
                if path.name.lower().startswith(("sol_", "zz_sol_")):
                    self.assertFalse(".Execute" in text, path)
        for target in TARGET_NAMES:
            with self.subTest(target=target):
                layers = [game]
                if target in COMPAT_TARGET_NAMES:
                    layers.append(ROOT / "src/stable")
                layers.append(ROOT / "src" / target)
                active = {rel: path for layer in layers for rel, path in files[layer].items()}
                db = GuiDB([])
                sources = set()
                for layer in layers:
                    for rel, path in files[layer].items():
                        if active[rel] != path:
                            continue
                        db._register(parsed[path])
                        if layer != game and path.name.lower().startswith(("sol_", "zz_sol_")):
                            sources.add(str(path))
                self.assertTrue(sources)
                self.assert_panel_frame(db)
                audit = BoxLayoutAudit(db, sources)
                for src in sorted(sources):
                    audit.scan(parsed[Path(src)])
                # Mixed files retain vanilla declarations. Check SOL's two
                # mounts and the market popup that instantiates goods_details.
                for rel, path in active.items():
                    if path.name == "market_tooltips.gui" and game not in path.parents:
                        audit.scan(n for n in parsed[path] if n.key in {
                            "template:SpecificGoodsMarket_tooltip", "template:SOL_goods_market_price_tiers"})
                    if rel.as_posix() == "in_game/gui/location_window.gui":
                        audit.scan(self.location_mounts(parsed[path]))
                self.assertFalse(audit.invalid, sorted(audit.invalid))
                self.assertFalse(audit.bindings, sorted(audit.bindings))
                self.assertFalse(audit.log, sorted(set(audit.log)))
                self.assertFalse(audit.hazards, "\n".join(sorted(audit.hazards)))

    @staticmethod
    def location_mounts(nodes):
        for n in nodes:
            if n.is_block():
                if n.key.lower().startswith("sol_"):
                    yield n
                else:
                    yield from BoxLayoutTests.location_mounts(n.value)


def assert_core_bar(case, window):
    """The sole invocation is a direct sibling, never in the tab or a list card."""
    case.assertEqual(window.count("sol_location_living_standard_button"), 1)
    case.assertEqual(window.count("sol_location_detail_panel = {}"), 1)
    case.assertRegex(window, r'widgetid = "location_window"\s+tv_location_wonders_panel = \{\}\s+'
                     r'sol_location_detail_panel = \{\}')
    case.assertEqual(len(re.findall(r"using = tv_location_wonders_close_on_queue\s+"
                                    r"using = sol_location_detail_close_on_queue\s+"
                                    r'on_action = "\[LocationView\.OpenConstructionQueue\(', window)), 6)
    case.assertRegex(window, (
        r'blockoverride "location_card_population_button" \{\s+'
        r'sol_location_living_standard_button = \{\}\s+'
        r'header_button_left = \{\s+blockoverride "header_button_full_content" \{\}\s+'
        r'using = location_card_population_button_body'
    ))
    case.assertRegex(window, (
        r'blockoverride "location_card_market_size" \{\s+'
        r'layoutpolicy_horizontal = expanding\s+size = \{ -1 30 \}\s+\}'
    ))


class LocationWindowGenerationTests(unittest.TestCase):
    def test_cm_window_ownership_and_hooks(self):
        import generate_sol_location_window as standalone
        import gen_sol_mnt_compat as mnt
        import gen_sol_pp_compat as pp
        import sync_location_window as stable
        from gui_14_migration import migrate_location_gui

        rel = Path("in_game/gui/location_window.gui")
        cm = ROOT / ".eu5-base/reference_mods/3736668860" / rel
        self.assertEqual(pp.PP_LOCATION_GUI, pp.PP_ROOT / rel)
        self.assertEqual(mnt.MNT_LOCATION_GUI, mnt.MNT_ROOT / rel)
        self.assertNotIn(cm, (pp.PP_LOCATION_GUI, mnt.MNT_LOCATION_GUI))
        self.assertFalse((ROOT / "src/sol_jtg_compatibility_submod" / rel).exists())
        source = cm.read_text(encoding="utf-8-sig")
        self.assertEqual(migrate_location_gui(source), source)

        def execute_lines(text):
            return [line.strip() for line in text.splitlines() if ".Execute" in line]

        cm_actions = execute_lines(source)
        upgrade = "GetScriptedGui('cm_check_for_auto_expand_when_upgrading_building').Execute"
        self.assertEqual(len(cm_actions), 7)
        self.assertEqual(sum("GetScriptedGui('cm_set_auto_expand_" in line for line in cm_actions), 4)
        self.assertEqual(sum(upgrade in line for line in cm_actions), 3)
        for target in (stable, standalone):
            self.assertEqual(target.SOURCE_PATH, cm)
            self.assertFalse(target.TARGET_PATH.with_name("Glorp_location_window_types.gui").exists())
            window = target.generate_outputs()[target.TARGET_PATH]
            self.assertIn("Construction Manager 2.2.21", window)
            self.assertEqual(window.count("types LocationWindowTypes"), 1)
            for hook in ("cm_auto_food_widget_location_window", "cm_auto_expand_rgo_widget_location_window",
                         "cm_is_auto_expand_on_icon", "cm_set_auto_expand_for_rgo",
                         "cm_set_auto_expand_for_building", "CM_AUTO_EXPAND_TOGGLE",
                         "glorpui_is_cm_active", "cm_location_auto_food_supersedes_rgo",
                         "type row_building_card =", "type location_card ="):
                self.assertGreater(source.count(hook), 0, hook)
                self.assertEqual(window.count(hook), source.count(hook), hook)
            # Only CM's seven actions may execute scripts. Each upgrade must keep its own callback.
            self.assertEqual(window.count(".Execute"), 7, target.TARGET_PATH)
            self.assertEqual(execute_lines(window), cm_actions, target.TARGET_PATH)
            lines = window.splitlines()
            self.assertEqual(
                [lines[i - 1].strip() for i, line in enumerate(lines) if upgrade in line],
                [f'on_action = "[UpgradeBuilding{mode}(BuildingType.Self, Location.Self)]"'
                 for mode in ("Default", "Ctrl", "Shift")],
                target.TARGET_PATH,
            )
            self.assertEqual(window.count("local_sol_total_income"), int(target is standalone))

    def test_vanilla_declarations_except_cm_cards(self):
        import generate_sol_location_window as standalone
        import sync_location_window as stable

        def definitions(text):
            # Compare complete bodies, including bases, nested overrides and lazy items.
            def body(nodes):
                return [(n.key, n.op, body(n.value) if n.is_block() else n.value) for n in nodes]

            declarations = {}
            for group in parse(text):
                for n in group.value if group.key == "types" else [group]:
                    if n.key.startswith(("type:", "template:")):
                        self.assertNotIn(n.key, declarations)
                        declarations[n.key] = body(n.value)
            return declarations

        source = stable.VANILLA_PATH.read_text(encoding="utf-8-sig")
        source = "\n".join(line.rstrip() for line in source.splitlines())
        expected = definitions(source.replace("TooltipStringPairlist =", "TooltipStringPairList ="))
        cards = {"type:row_building_card", "type:location_card"}
        for key in cards:
            del expected[key]
        self.assertEqual(len(expected), 30)
        for target in (stable, standalone):
            outputs = target.generate_outputs()
            self.assertEqual(set(definitions(outputs[target.TARGET_PATH])), cards)
            support = outputs[target.TARGET_VANILLA_TYPES_PATH]
            self.assertEqual(definitions(support), expected)
            for marker in stable.LEGACY_GUI_MARKERS:
                self.assertNotIn(marker, support)

    def test_window_expansion_with_and_without_cm(self):
        from sync_location_window import CM_ROOT
        game = ROOT / ".eu5-base/reference_game_files/game"
        cmf = CM_ROOT.parent / "3692202776"
        optional = {"cm_auto_food_widget_location_window", "cm_auto_expand_rgo_widget_location_window",
                    "cm_is_auto_expand_on_icon", "zoom_to_button"}
        gp = {"tv_location_wonders_button", "tv_location_wonders_panel"}
        roots = [game, cmf, CM_ROOT, ROOT / "src/stable", ROOT / "src/sol_standalone"]
        files = {r: {p.relative_to(r): p for p in sorted(r.rglob("*.gui"))} for r in roots}
        parsed = {}

        def descendants(nodes):
            for n in nodes:
                yield n
                if n.is_block():
                    yield from descendants(n.value)

        def widgets(el):
            yield el.typename
            for child in el.children:
                yield from widgets(child)

        for target in roots[-2:]:
            for enabled in (False, True):
                with self.subTest(target=target.name, cm=enabled):
                    # CM replaces production_lateralview too. Its declared CMF dependency
                    # restores market_card and flag_estate_building_card in that mode.
                    layers = [game, cmf, CM_ROOT, target] if enabled else [game, target]
                    active = {rel: p for layer in layers for rel, p in files[layer].items()}
                    db = GuiDB([])
                    for layer in layers:
                        for rel, path in files[layer].items():
                            if active[rel] != path:
                                continue
                            if path not in parsed:
                                if path.name == "cmm_generic_types.gui":
                                    # The offline parser expects 'types Name' without '='.
                                    text = path.read_text(encoding="utf-8-sig")
                                    parsed[path] = parse(text.replace("types = CMMGenericTypes",
                                                                      "types CMMGenericTypes"), str(path))
                                else:
                                    parsed[path] = parse_file(path)
                            db._register(parsed[path])
                    window = target / "in_game/gui/location_window.gui"
                    support = window.parent / "vanilla/cmfg_location_window_vanilla_types.gui"
                    ex = Expander(db)
                    missing = set()
                    for node in descendants(parsed[window] + parsed[support]):
                        if node.key == "using" and node.value not in db.templates and node.value not in db.types:
                            self.assertEqual(node.value, "tv_location_wonders_close_on_queue")
                        if (node.is_block() and ":" not in node.key and node.key not in PROP_BLOCKS
                                and node.key not in {"types", "datacontext_from_model"}
                                and not ex.is_element_key(node.key)):
                            missing.add(node.key)
                    self.assertEqual(missing, gp if enabled else gp | optional)
                    for name in ("location_card", "row_building_card"):
                        self.assertEqual(Path(db.types[name][0].src), window)
                    built = [ex.build(n.key, n.value, {}, n.src, n.line)
                             for n in parsed[window] if n.key != "types"]
                    built.extend(ex.build(name, [], {}) for name in ("location_card", "row_building_card"))
                    names = Counter(name for el in built for name in widgets(el))
                    self.assertEqual(names["sol_location_living_standard_button"], 1)
                    self.assertEqual(names["sol_location_detail_panel"], 1)
                    self.assertEqual(names.keys() & optional, optional if enabled else set())
                    self.assertFalse(names.keys() & gp)
                    self.assertEqual(ex.log, ["missing template tv_location_wonders_close_on_queue"] * 6)

    def test_complete_detail_contract(self):
        from sol_living_standard_source import ESTATES
        from sol_location_detail import localization
        source = Path(__file__).resolve().parents[1] / "src"
        for target in ("stable", "sol_standalone", "sol_pp_compatibility_submod",
                       "sol_mnt_compatibility_submod", "sol_jtg_compatibility_submod"):
            def effective(relative):
                p = source / target / relative
                return p if p.exists() else source / "stable" / relative

            def gui(name):
                return effective(f"in_game/gui/{name}.gui").read_text(encoding="utf-8-sig")

            with self.subTest(target=target):
                from sync_location_window import LEGACY_GUI_MARKERS
                window = gui("location_window")
                assert_core_bar(self, window)
                self.assertEqual(window.count("tv_location_wonders_button = {}"), 1)
                self.assertEqual(window.count("tv_location_wonders_panel = {}"), 1)
                for marker in LEGACY_GUI_MARKERS:
                    self.assertNotIn(marker, window)
                button, tip = gui("SOL_location_widgets").split("template sol_compact_hover")
                self.assertIn("down = \"[LocationView.Vars.Exists('sol_detail_open')]\"", button)
                self.assertRegex(button, r'blockoverride "header_button_template_push_properties" \{\s*'
                                         r'using = button_tab_toggle_properties_template\s*\}')
                self.assertNotIn("color_gold_texture", button)
                self.assertEqual(re.findall(r'on_action = "\[(.*?)\]"', button.split("action_tooltip")[1]),
                                 ["LocationView.CloseBuildingQueueMenu",
                                  "LocationView.Vars.Clear('tv_location_wonders_open')",
                                  "LocationView.Vars.Toggle('sol_detail_open')"])
                self.assertIn("name = _show on_start = \"[LocationView.Vars.Clear('sol_detail_open')]\"", button)
                self.assertIn("using = tooltip_title_icon_size", tip)
                self.assertIn("GetMapMode('sol_living_standard')", tip)
                self.assertEqual(tip.count("TooltipListBase ="), 2)
                self.assertEqual(tip.count("TooltipManualTableField ="), 6)
                self.assertNotRegex(tip, "progressbar|color_gold_texture|background =|@leftclick|tooltip_ui_action")
                self.assertIn("using = StandardofLiving_tooltip", gui("SOL_map_tooltips"))
                panel = gui("SOL_location_detail")
                self.assertNotIn("ExtraTooltipInfo", panel)
                self.assertIn("LocationView.GetLocation.HasOwner", panel)
                self.assertIn("Not(LocationView.Vars.Exists('tv_location_wonders_open'))", panel)
                self.assertIn("Vars.NotExistOrHasValue('sol_detail_tab', 'living_standard')", panel)
                for tab in ("living_standard", "purchasing_power", "substitution"):
                    self.assertEqual(panel.count(f"Vars.Set('sol_detail_tab', '{tab}')"), 1)
                    self.assertEqual(panel.count(f'name = "sol_page_{tab}"'), 1)
                self.assertEqual(panel.count("using = Estate_tooltip"), 5)
                self.assertEqual(panel.count(".ExistsForCountry"), 10)
                power = panel.split('name = "sol_page_purchasing_power"')[1].split('name = "sol_page_substitution"')[0]
                self.assertNotRegex(power, 'budget_(?!header_)|sol_engel_total_.*_display|SOL_D_ENGEL')
                self.assertEqual(power.count('using = sol_budget_header_local_'), 6)
                self.assertEqual(power.count('name = "sol_balance_track" size = { 244'), 6)
                for row in ("total", *ESTATES):
                    self.assertEqual(power.count(f"sol_engel_local_{row}_tooltip"), 1)
                goods = gui("SOL_location_detail_goods")
                local = "zz_SOL_economy_local" if (source / target / "in_game/gui/zz_SOL_economy_local.gui").exists() else "SOL_economy_local"
                cells = r'tooltipwidget = \{ (sol_l2_local_\w+) = \{ using = sol_l2_header_\w+ \} \}'
                self.assertGreaterEqual(len(re.findall(cells, goods)), 66)
                self.assertNotRegex(goods + gui(local), r'tooltip = "(@|SOL_SUBGROUP_)')
                self.assertIn("Location.GetOwner.MakeScope", gui("SOL_substitution_tooltips"))
                for family, width in (("substitution", 380), ("engel", 440), ("formula", 420)):
                    cards = gui(f"SOL_{family}_tooltips")
                    self.assertIn(f'minimumsize = {{ {width} -1 }}', cards)
                    self.assertNotIn("using = tooltip_title_icon_size", cards)
                    self.assertIn("size = { 36 36 }", cards)
                self.assertEqual(Counter(re.findall(cells, goods)), Counter(re.findall(cells, gui(local))))
                self.assertEqual(gui(local).count('name = "sol_balance_track" size = { 244'), 6)
                self.assertEqual(goods.count('blockoverride "sol_group_label" { size = { 114 18 }'), 20)
                self.assertEqual(goods.count("size = { 500 24 } alwaystransparent"), 3)
                self.assertNotIn("ExtraTooltipInfo", goods)
                if target == "sol_jtg_compatibility_submod":
                    self.assertIn("size = { 516 540 }", goods)
                else:
                    self.assertNotIn("scrollbox =", goods)
                    self.assertIn("margin = { 10 0 }", goods)
                    wrapped = 4 if target == "sol_pp_compatibility_submod" else 0
                    self.assertEqual(goods.count("size = { 122 59 }"), 20 - wrapped)
                    self.assertEqual(goods.count("size = { 122 96 }"), wrapped)
                self.assertEqual(goods.count("sol_group_row ="), 20)
                spec = button + tip + panel + goods
                self.assertNotRegex(spec, r"\.Execute|GetScriptedGui|[\u4e00-\u9fff]")
                values = effective("in_game/common/script_values/SOL_living_standard_values.txt").read_text(encoding="utf-8-sig")
                self.assertEqual(set(re.findall(r"^(sol_detail_\w+) =", values, re.M)),
                                 set(re.findall(r"ScriptValue\('(sol_detail_\w+)'\)", spec)))
                self.assertEqual(len(re.findall(r"^sol_detail_\w+ =", values, re.M)), 8)
                self.assertNotRegex(values, r"(set|change|remove)_\w*variable")
                for lang in ("english", "simp_chinese"):
                    yml = effective(f"main_menu/localization/{lang}/SOL_ls_ui_l_{lang}.yml")
                    self.assertTrue(yml.read_bytes().startswith(b"\xef\xbb\xbf"))
                    labels = localization(lang)
                    self.assertIn("    世界 " if lang == "simp_chinese" else "    World ", labels["SOL_D_REF"])
                    self.assertEqual(set(re.findall(r"\bSOL_D_\w+", spec)), set(labels))
                    self.assertEqual(dict(re.findall(r'^ (SOL_D_\w+): "([^"]*)"$',
                                                     yml.read_text(encoding="utf-8-sig"), re.M)), labels)
                    self.assertEqual(labels["SOL_D_SUB3"], "悬停商品可查看替代说明与当前倍率。" if lang == "simp_chinese"
                                     else "Hover any good to inspect its substitution note and current multiplier.")

    def test_checked_in_location_windows_match_their_generators(self) -> None:
        import generate_sol_location_window as standalone
        import sync_location_window as stable
        import gen_sol_pp_compat as pp

        import gen_sol_mnt_compat as mnt

        for path, generated in (
            *stable.generate_outputs().items(),
            *standalone.generate_outputs().items(),
            (mnt.LOCATION_GUI_OUTPUT, mnt._render_location_gui()),
            (pp.LOCATION_WINDOW_OUTPUT, pp._render_location_window()),
        ):
            with self.subTest(path=path):
                self.assertEqual(path.read_text(encoding="utf-8-sig"), generated)


if __name__ == "__main__":
    unittest.main()
