import re
import sys
import shutil
import tempfile
import unittest
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import gen_sol_jtg_compat as g

class JtgAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        source = g.REPO_ROOT / '.eu5-base/reference_mods' / g.JUST_GOODS_WORKSHOP_ID
        target = self.root / g.JUST_GOODS_WORKSHOP_ID
        shutil.copytree(source / '.metadata', target / '.metadata')
        shutil.copytree(source / 'in_game/common/goods', target / 'in_game/common/goods')
        self.goods = self.root / g.JUST_GOODS_WORKSHOP_ID / 'in_game/common/goods'
        self.rows = g._load_rows()
    def tearDown(self):
        self.temp.cleanup()
    def test_current_source(self):
        g._audit_workshop(self.root, self.rows)
        self.assertEqual(len(self.rows), 30)
        self.assertEqual(g.EXPECTED_GUI_GOODS_COUNT, 86)
    def test_all_goods_surfaces_wrap_the_complete_profile(self):
        gui = g.TARGET_ROOT / "in_game/gui"
        cards = (gui / "SOL_substitution_tooltips.gui").read_text("utf-8-sig")
        self.assertIn('minimumsize = { 380 -1 }', cards)
        self.assertIn('size = { 130 22 }', cards)
        self.assertIn('size = { 18 23 }', (gui / "SOL_engel_tooltips.gui").read_text("utf-8-sig"))
        for path in (g.LOCATION_GUI_OUTPUT,
                     g.TARGET_ROOT / "in_game/gui/SOL_location_detail_goods.gui",
                     g.TARGET_ROOT / "in_game/gui/SOL_lshud.gui", g.TARGET_ROOT / "in_game/gui/SOL_map_tooltips.gui"):
            text = path.read_text(encoding="utf-8-sig")
            self.assertEqual(len(set(re.findall(r'using = sol_l2_header_(\w+)', text))), 86)
            self.assertNotRegex(text, r'tooltip = "(@|SOL_SUBGROUP_)')
            self.assertEqual(text.count("tooltipwidget = { sol_l2_"), 105)
            if path.stem == "SOL_location_detail_goods":
                self.assertIn("sol_l2_local_knowledge_precision_instruments", text)
                self.assertIn("position = { 2 0 } size = { 516 540 }", text)
                self.assertIn("size = { 520 540 }", text)
            self.assertEqual(text.count("size = { 122 133 }"), 4)
            height = 529 if path == g.LOCATION_GUI_OUTPUT else 540
            self.assertIn(f"size = {{ 516 {height} }}", text)
            self.assertEqual(text.count('blockoverride "scrollbox_content"'), 1)

    def reject(self, text):
        (self.goods / 'unexpected.txt').write_text(text, encoding='utf-8')
        with self.assertRaises(ValueError):
            g._audit_workshop(self.root, self.rows)
    def test_unknown(self):
        self.reject('unknown_goods = { default_market_price = 2 }')
    def test_duplicate_across_files(self):
        self.reject('jade = { default_market_price = 3 }')
    def test_duplicate_same_file(self):
        (self.goods / 'unexpected.txt').write_text('jade = {}\njade = {}', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Duplicate Workshop definition within'):
            g._audit_workshop(self.root, self.rows)
    def test_missing(self):
        (self.goods / 'just_stone_goods.txt').unlink()
        with self.assertRaises(ValueError):
            g._audit_workshop(self.root, self.rows)
    def test_excluded_becomes_consumer(self):
        p = self.goods / 'just_stone_goods.txt'
        p.write_text(p.read_text().replace('limestone = {', 'limestone = {\n demand_add = { nobles = 0.1 }'), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'unexpectedly has pop demand'):
            g._audit_workshop(self.root, self.rows)
    def test_lazaretto(self):
        text = g._render_lazaretto()
        source = g.STABLE_ROOT / 'in_game/common/building_types/SOL_living_standard_buildings.txt'
        block = g._find_named_block_in_text(g._read(source), 'lazaretto', str(source))
        hook = g.re.search(r'local_sol_living_standard\s*=\s*(-?[\d.]+)', block).group(1)
        self.assertEqual(text.count('local_sol_living_standard = ' + hook), 1)
        self.assertIn('lime = 0.10', text)

if __name__ == '__main__':
    unittest.main()
