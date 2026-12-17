"""Independent offline checks for the Obsession catalogue. Run directly or with pytest."""
from collections import Counter
import json
import re
import shutil
import subprocess
import sys
import unittest

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

if __package__:
    from . import export_obsession_events_site as site
else:
    import export_obsession_events_site as site


class CatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        js = site.read(site.DIST / "data.js")
        cls.data = json.loads(js.removeprefix(site.PREFIX).removesuffix(";\n"))
        cls.events = cls.data["events"]

    def test_parser(self):
        n, = site.parse('x={ # }\n tag=A tag=B title="a # } \\" !" if={ x?=1 count>=2 } }')
        self.assertEqual([x.value for x in n.all("tag")], ["A", "B"])
        self.assertEqual(n.first("if").first("count").op, ">=")
        self.assertEqual(n.first("if").line, 2)
        with self.assertRaises(ValueError):
            site.parse("x={ y={ }")
        fx = site.Exporter().effects(site.parse(
            'option={hidden_effect={trigger_event_silently={id=sol_obs_x.2 days=2}}}')[0])[0]
        self.assertEqual(fx["follow_up"], ["sol_obs_x.2"])

    def test_source_scan(self):
        expected, options = [], Counter()
        for path in (site.MOD / "in_game/events").rglob("*.txt"):
            ns = current = ""
            for line, text in enumerate(site.read(path).splitlines(), 1):
                if m := re.match(r"\s*namespace\s*=\s*(\w+)", text):
                    ns = m[1]
                if m := re.match(r"\s*([\w-]+\.\d+)\s*=", text):
                    current = m[1] if re.search("sol_obs|fashion|obsession", path.name+ns+m[1], re.I) else ""
                    if current:
                        expected.append((current, ns, path.relative_to(site.ROOT).as_posix(), line))
                if current:
                    options[current] += len(re.findall(r"\boption\s*=\s*\{", text.split("#")[0]))
        self.assertTrue(expected)
        self.assertCountEqual(expected, [(e["id"], e["namespace"], e["source_file"], e["line_number"])
                                         for e in self.events])
        self.assertEqual(len(expected), len(set(x[0] for x in expected)))
        for e in self.events:
            self.assertEqual(options[e["id"]], len(e["options"]), e["id"])
            self.assertTrue(e["firing_sources"], e["id"])
            for s in e["firing_sources"]:
                line = site.read(site.ROOT / s["source_file"]).splitlines()[s["line_number"]-1]
                self.assertIn(s["dispatch"].splitlines()[0], line)
            if dhe := e["dynamic_historical_event"]:
                self.assertEqual(dhe["tags"], re.findall(r"^\s*tag\s*=\s*(\w+)", e["firing_sources"][0]["dispatch"], re.M))
        print(f"Raw scan matched {len(expected)} events and {sum(options.values())} options")

    def test_localization_and_links(self):
        self.assertFalse(self.data["issues"], self.data["issues"])
        refs = set()
        for e in self.events:
            if not e["hidden"]:
                for o in [e["title"], *(x["name"] for x in e["options"])]:
                    self.assertTrue(o and o["zh"] and o["en"], (e["id"], o))
            for o in e["options"]:
                self.assertTrue(o["raw"] and o["effects"], e["id"])
                for f in o["effects"]:
                    self.assertTrue(all(f["summary"].values()), f)
                    refs.update(r["key"] for r in f["refs"])
            refs.update(r["key"] for f in e["immediate_effects"] + e["after_effects"] for r in f["refs"])
        for d in self.data["definitions"].values():
            self.assertTrue(d["stats"] and d["name"]["zh"] and d["name"]["en"], d)
            self.assertFalse(re.search(r"\$\w+\$", d["name"]["zh"] + d["name"]["en"]))
            refs.update(r["key"] for link in d["linked"] for f in link["effects"] for r in f["refs"])
        self.assertEqual(set(self.data["definitions"]), refs)
        # Re-scan actual reachable source spans independently of the effect classifier.
        for item in [*self.events, *self.data["scripts"].values(), *self.data["definitions"].values()]:
            keys = re.findall(r"\b(?:unlock_\w+_effect|(?:add|remove)_\w+_modifier|grant_estate_privilege|"
                              r"add_temporary_demand|add_policy)\s*=\s*(?:\{\s*(?:modifier|type)\s*=\s*)?"
                              r"(?:\w+:)?(sol_obs\w+)", item["raw"])
            self.assertFalse(set(keys) - refs, keys)

    def test_reproducible(self):
        rebuilt = json.loads(json.dumps(site.Exporter().build()))
        self.assertTrue(self.data == rebuilt, "Stale data.js. Run export_obsession_events_site.py")

    def test_offline(self):
        html = site.read(site.DIST / "index.html")
        for file in ("index.html", "style.css", "app.js", "data.js"):
            self.assertNotRegex(site.read(site.DIST / file), r"(?i)https?://|\bfetch\s*\(|@import|XMLHttpRequest")
        for path in re.findall(r'(?:src|href)="([^"]+)"', html) + re.findall(r'url\("([^"]+)"\)', site.read(site.DIST / "style.css")):
            self.assertTrue((site.DIST / path).is_file() and not path.startswith("//"), path)
        self.assertLess(html.index("data.js"), html.index("app.js"))
        self.assertIn(r"%~dp0sites\obsession-events\dist\index.html", site.read(site.ROOT / "打开痴迷事件图鉴.cmd"))

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_js(self):
        for file in ("app.js", "data.js"):
            subprocess.run(["node", "--check", file], cwd=site.DIST, check=True)
        # Tiny DOM stand-in exercises the real renderers and review state without a browser.
        harness = r"""
const assert = require("node:assert/strict");
const elements = {}, listeners = {}, store = {};
let downloadLink, markdown;
const URL={createObjectURL(blob){markdown=blob;return "blob:local";},revokeObjectURL(){}};
const matchMedia=()=>({matches:false}), setTimeout=()=>0;
const document = {
  documentElement:{},
  body:{append(){}},
  createElement(){return {click(){downloadLink=this.download;},remove(){}};},
  querySelector(s){ return elements[s] ||= {value:"",setAttribute(){}}; },
  querySelectorAll(){ return []; },
  addEventListener(type, fn){ listeners[type]=fn; }
};
const window={}, localStorage={getItem:k=>store[k],setItem:(k,v)=>store[k]=v};
"""
        checks = r"""
for (lang of ["zh","en","both"]) {
  for (const e of events) {
    selected=e.id;
    reader();
    assert.ok($("article").innerHTML.includes(e.id));
    assert.equal(($("article").innerHTML.match(/class="choice"/g)||[]).length,e.options.length);
  }
  overview();
  assert.equal(($("#overview").innerHTML.match(/<tr data-act/g)||[]).length,events.length);
}
const click=(act,v)=>listeners.click({target:{closest:()=>({dataset:{act,v}})}});
click("view","table");
click("sort","5");
click("jump",events[0].id);
listeners.keydown({target:{matches:()=>false},key:"ArrowDown",preventDefault(){}});
assert.equal(selected,events[1].id);
click("raw","");
assert.ok($("article").innerHTML.includes(events[1].title.key));
click("raw","");
click("audit","1");
assert.deepEqual(results,events.filter(e=>e.options.some(o=>o.trigger)));
click("reset","");
assert.ok(markup('#Y x#!\\n[abc] <x>').includes('<br><span class="token" title="[abc]">[abc]</span> &lt;x&gt;'));
const first=events[0];
$("#query").value=first.id+" = {";
render();
assert.deepEqual(results.map(e=>e.id),[first.id]);
reset();render();
save({status:2,note:"unit test\nline 2"});
assert.ok(report().includes("> unit test\n> line 2"));
click("export","");
assert.ok(downloadLink.endsWith(".md"));
const expected=report();
markdown.text().then(text=>assert.equal(text,expected));
reviews=JSON.parse(store[key]);
audits.add(5);render();
assert.equal(results.length,1);
assert.ok(report().includes(first.id));
save({status:1});
assert.equal(results.length,0);
"""
        subprocess.run(["node", "-"], cwd=site.DIST, check=True, encoding="utf-8",
                       input=harness + site.read(site.DIST / "data.js") + site.read(site.DIST / "app.js") + checks)


if __name__ == "__main__":
    unittest.main(verbosity=2)
