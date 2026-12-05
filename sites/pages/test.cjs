'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const { buildSite, DIST_DIR } = require('./build.cjs');
const ROOT_DIR = path.resolve(__dirname, '../..');
const TABLES_PATH = path.join(ROOT_DIR, 'docs', 'analysis', 'engel_curves', 'tables.json');
const MODULES_PATH = path.join(__dirname, 'modules.json');

function resolveLocalAsset(baseDir, rawRef) {
  const clean = rawRef.split('#')[0].split('?')[0];
  if (!clean) return null;
  const resolved = path.resolve(baseDir, clean);
  if (fs.existsSync(resolved) && fs.statSync(resolved).isDirectory()) {
    return path.join(resolved, 'index.html');
  }
  return resolved;
}

test('buildSite generates complete GitHub Pages output with valid relative links', () => {
  buildSite(DIST_DIR);
  const expectedFiles = [
    '.nojekyll',
    'index.html',
    '404.html',
    'portal.css',
    'shell.css',
    'assets/sol-icon.svg',
    'engel/index.html',
    'engel/app.js',
    'engel/data.js',
    'engel/model.js',
    'engel/style.css',
    'engel/engel-query.js',
  ];
  for (const rel of expectedFiles) {
    assert.ok(fs.existsSync(path.join(DIST_DIR, rel)), `missing output file: ${rel}`);
  }

  for (const pageRel of ['index.html', 'engel/index.html']) {
    const pagePath = path.join(DIST_DIR, pageRel);
    const html = fs.readFileSync(pagePath, 'utf8');
    const refs = [...html.matchAll(/(?:href|src)="([^"]+)"/g)].map((m) => m[1]);
    assert.ok(refs.length > 0, `${pageRel} should contain asset/navigation references`);
    for (const ref of refs) {
      if (/^(?:https?:|mailto:|#)/.test(ref)) continue;
      const target = resolveLocalAsset(path.dirname(pagePath), ref);
      assert.ok(target && fs.existsSync(target), `${pageRel} broken relative reference: ${ref} -> ${target}`);
      assert.ok(target.startsWith(DIST_DIR), `${pageRel} reference escapes dist: ${ref}`);
    }
  }
});

test('portal renders authoritative Engel preview and module registry', () => {
  const modules = JSON.parse(fs.readFileSync(MODULES_PATH, 'utf8'));
  const html = fs.readFileSync(path.join(DIST_DIR, 'index.html'), 'utf8');
  assert.ok(html.includes('sol-topbar'));
  assert.ok(html.includes('href="./engel/"'));
  assert.ok(html.includes('href="./engel/?pop=burghers"'));
  assert.equal((html.match(/<polyline /g) || []).length, 3, 'expected 3 Engel category preview polylines');
  for (const mod of modules.modules) {
    assert.ok(html.includes(mod.title), `portal missing module title: ${mod.title}`);
  }
});

test('deployed Engel subpage matches authoritative data, keeps shared nav, and supports URL query preselection', () => {
  const tables = JSON.parse(fs.readFileSync(TABLES_PATH, 'utf8'));
  const dataCtx = {};
  vm.runInNewContext(fs.readFileSync(path.join(DIST_DIR, 'engel', 'data.js'), 'utf8') + ';this.data = ENGEL_DATA;', dataCtx);
  assert.deepEqual(JSON.parse(JSON.stringify(dataCtx.data)), tables);

  const engelHtml = fs.readFileSync(path.join(DIST_DIR, 'engel', 'index.html'), 'utf8');
  assert.ok(engelHtml.includes('class="sol-topbar"'));
  assert.ok(engelHtml.includes('href="../"'));
  assert.ok(engelHtml.includes('href="../shell.css"'));
  assert.ok(engelHtml.includes('src="engel-query.js"'));

  const elements = {};
  const popOptions = [
    { value: 'nobles', textContent: '贵族' },
    { value: 'clergy', textContent: '教士' },
    { value: 'burghers', textContent: '市民' },
    { value: 'laborers', textContent: '劳工' },
    { value: 'peasants', textContent: '农民' },
    { value: 'soldiers', textContent: '士兵' },
    { value: 'tribesmen', textContent: '部落民' },
  ];
  for (const id of ['pop', 'x', 'slider', 'point', 'chartHint', 'chart', 'barChart', 'pieChart', 'cards']) {
    elements[id] = {
      value: id === 'pop' ? 'nobles' : '',
      innerHTML: '',
      textContent: '',
      options: id === 'pop' ? popOptions : [],
      get selectedOptions() {
        return [popOptions.find((o) => o.value === this.value) || popOptions[0]];
      },
      handlers: {},
      attrs: {},
      setAttribute(k, v) {
        this.attrs[k] = v;
      },
      addEventListener(k, fn) {
        (this.handlers[k] ||= []).push(fn);
      },
      dispatchEvent(evt) {
        for (const fn of this.handlers[evt.type] || []) fn({ target: this });
      },
      getBoundingClientRect() {
        return { left: 0, width: 800, height: 400 };
      },
    };
  }

  let replacedUrl = null;
  const sandbox = {
    window: {
      location: { search: '?pop=burghers&x=2.5', hash: '', protocol: 'https:' },
      history: {
        replaceState(_state, _title, url) {
          replacedUrl = url;
        },
      },
    },
    document: {
      getElementById(id) {
        assert.ok(elements[id], `unexpected element lookup: ${id}`);
        return elements[id];
      },
    },
    URLSearchParams,
    Event: class MockEvent {
      constructor(type) {
        this.type = type;
      }
    },
    EngelModel: require(path.join(DIST_DIR, 'engel', 'model.js')),
    ENGEL_DATA: tables,
  };
  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(path.join(DIST_DIR, 'engel', 'app.js'), 'utf8'), sandbox);
  vm.runInContext(fs.readFileSync(path.join(DIST_DIR, 'engel', 'engel-query.js'), 'utf8'), sandbox);

  assert.equal(elements.pop.value, 'burghers');
  assert.equal(elements.x.value, '2.500');
  assert.ok(elements.point.textContent.includes('+150%'));
  assert.ok(elements.chart.innerHTML.includes('polyline'));
  assert.ok(elements.barChart.innerHTML.includes('x = 2.500'));
  assert.ok(elements.pieChart.innerHTML.includes('x = 2.500'));

  // Verify Enter commit on numeric input and URL query sync on population switch
  elements.x.value = '4';
  for (const fn of elements.x.handlers.keydown || []) fn({ key: 'Enter' });
  assert.equal(elements.x.value, '4.000');
  elements.pop.value = 'peasants';
  elements.pop.dispatchEvent({ type: 'change' });
  assert.equal(replacedUrl, '?pop=peasants&x=2.5');
  assert.ok(elements.chart.attrs['aria-label'].startsWith('农民'));
});
