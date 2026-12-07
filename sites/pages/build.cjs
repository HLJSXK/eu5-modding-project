'use strict';
/* Assemble the static GitHub Pages site into sites/pages/dist/ from authoritative project sources. */
const fs = require('node:fs');
const path = require('node:path');

const PAGES_DIR = __dirname;
const ROOT_DIR = path.resolve(PAGES_DIR, '../..');
const SRC_DIR = path.join(PAGES_DIR, 'src');
const DIST_DIR = path.join(PAGES_DIR, 'dist');
const ENGEL_DIST_DIR = path.join(ROOT_DIR, 'sites', 'engel-explorer', 'dist');
const ENGEL_TABLES_PATH = path.join(ROOT_DIR, 'docs', 'analysis', 'engel_curves', 'tables.json');
const SOL_ICON_PATH = path.join(ROOT_DIR, 'assets', 'icons', 'sol_living_standard.svg');
const MODULES_PATH = path.join(PAGES_DIR, 'modules.json');

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function renderTopbar(config, opts) {
  const { rootPrefix, activeId } = opts;
  const liveModules = config.modules.filter((m) => m.status === 'live');
  const homeHref = rootPrefix === '' ? './' : rootPrefix;
  const iconSrc = `${rootPrefix}assets/sol-icon.svg`;

  const navItems = [
    `<a href="${homeHref}"${activeId === 'home' ? ' aria-current="page"' : ''}>总览</a>`,
    ...liveModules.map((mod) => {
      const href = activeId === mod.id ? './' : `${rootPrefix}${mod.path}`;
      const current = activeId === mod.id ? ' aria-current="page"' : '';
      return `<a href="${href}"${current}>${escapeHtml(mod.navLabel || mod.title)}</a>`;
    }),
    '<span class="sol-nav-sep" aria-hidden="true"></span>',
    `<a class="sol-nav-ext" href="${escapeHtml(config.site.wikiUrl)}" target="_blank" rel="noopener noreferrer">Wiki</a>`,
    `<a class="sol-nav-ext" href="${escapeHtml(config.site.repoUrl)}" target="_blank" rel="noopener noreferrer">GitHub</a>`,
  ].join('\n        ');

  return `<header class="sol-topbar">
    <div class="sol-topbar-inner">
      <a class="sol-brand" href="${homeHref}">
        <img src="${iconSrc}" alt="Standard of Living 图标" width="28" height="28">
        <span class="sol-brand-text">
          <span class="sol-brand-title">${escapeHtml(config.site.shortTitle)}</span>
          <span class="sol-brand-tag">${escapeHtml(config.site.subtitle)}</span>
        </span>
      </a>
      <nav class="sol-nav" aria-label="站点导航">
        ${navItems}
      </nav>
    </div>
  </header>`;
}

function renderEngelPreviewSvg(tables, popKey = 'nobles') {
  const record = tables.populations[popKey];
  if (!record || !record.baseline_ticks) {
    throw new Error(`Missing positive Engel baseline for preview population: ${popKey}`);
  }
  const maxX = tables.range[1];
  const scale = tables.scale;
  const maxY = record.baseline_ticks * maxX;
  const W = 640;
  const H = 300;
  const L = 56;
  const R = 18;
  const T = 16;
  const B = 38;
  const w = W - L - R;
  const h = H - T - B;
  const px = (x) => L + (w * x) / maxX;
  const py = (y) => T + h * (1 - y / maxY);
  const colors = ['#338b74', '#d5a044', '#8773b7'];
  const fmt = (ticks) => (ticks / scale).toFixed(1);

  const parts = [];
  for (let i = 0; i <= 4; i++) {
    const y = T + (h * i) / 4;
    const xTick = (i * maxX) / 4;
    parts.push(`<line x1="${L}" x2="${W - R}" y1="${y.toFixed(1)}" y2="${y.toFixed(1)}" stroke="#e8ece2"/>`);
    parts.push(`<text x="${L - 10}" y="${(y + 4).toFixed(1)}" text-anchor="end">${fmt(maxY * (1 - i / 4))}</text>`);
    parts.push(`<text x="${px(xTick).toFixed(1)}" y="${H - 16}" text-anchor="middle">${xTick}</text>`);
  }

  // Highlight x = 1.0 reference line
  const refIdx = record.breakpoints.indexOf('1');
  if (refIdx >= 0) {
    const x1 = px(1).toFixed(1);
    parts.push(`<line x1="${x1}" x2="${x1}" y1="${T}" y2="${T + h}" stroke="#9db09e" stroke-dasharray="3 4"/>`);
    parts.push(`<text x="${Number(x1) + 6}" y="${T + 13}" text-anchor="start">x = 1 基准</text>`);
  }

  // Total linear budget line
  parts.push(
    `<path d="M ${px(0).toFixed(1)} ${py(0).toFixed(1)} L ${px(maxX).toFixed(1)} ${py(maxY).toFixed(1)}" fill="none" stroke="#35483d" stroke-dasharray="5 5" stroke-width="1.8"/>`
  );

  // Three category curves
  for (let j = 0; j < 3; j++) {
    const pts = record.nodes_ticks
      .map((row, idx) => `${px(Number(record.breakpoints[idx])).toFixed(1)},${py(row[j]).toFixed(1)}`)
      .join(' ');
    parts.push(`<polyline points="${pts}" fill="none" stroke="${colors[j]}" stroke-width="2.8" stroke-linejoin="round"/>`);
    if (refIdx >= 0) {
      const cy = py(record.nodes_ticks[refIdx][j]).toFixed(1);
      parts.push(`<circle cx="${px(1).toFixed(1)}" cy="${cy}" r="4.2" fill="${colors[j]}" stroke="#fffef9" stroke-width="1.8"/>`);
    }
  }

  parts.push(`<text x="${(L + w / 2).toFixed(1)}" y="${H - 1}" text-anchor="middle">购买力倍率 x（资金 / 基础篮子支出）</text>`);
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="贵族 16 段恩格尔曲线静态预览图">${parts.join('')}</svg>`;
}

function buildPortalHtml(config, tables) {
  const engel = config.modules.find((m) => m.id === 'engel');
  const planned = config.modules.filter((m) => m.status !== 'live');
  const nobles = tables.populations.nobles;
  const noblesBase = (nobles.baseline_ticks / tables.scale).toFixed(3);
  const powersLabel = tables.parameters.powers.join(' / ');

  const metricsHtml = config.metrics
    .map(
      (item) => `<div class="metric">
        <strong>${escapeHtml(item.value)}</strong>
        <b>${escapeHtml(item.label)}</b>
        <span>${escapeHtml(item.detail)}</span>
      </div>`
    )
    .join('\n      ');

  const quickChipsHtml = (engel.quickLinks || [])
    .map(
      (item) =>
        `<a class="chip-link" href="./${escapeHtml(engel.path)}?pop=${encodeURIComponent(item.pop)}">${escapeHtml(item.label)}</a>`
    )
    .join('\n            ');

  const plannedCardsHtml = planned
    .map(
      (mod) => `<article class="module-card">
        <div>
          <div class="module-card-top">
            <span class="module-num">${escapeHtml(mod.number)}</span>
            <span class="status-pill planned">${escapeHtml(mod.statusLabel)}</span>
          </div>
          <h3>${escapeHtml(mod.title)}</h3>
          <p>${escapeHtml(mod.summary)}</p>
        </div>
        <div class="tag-row">
          ${mod.tags.map((t) => `<span class="tag">${escapeHtml(t)}</span>`).join('')}
        </div>
      </article>`
    )
    .join('\n      ');

  return `<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="description" content="EU5 Standard of Living (SOL) 模组机制观测站：恩格尔曲线交互实验室与经济系统细节文档入口。">
  <title>${escapeHtml(config.site.title)}</title>
  <link rel="icon" type="image/svg+xml" href="./assets/sol-icon.svg">
  <link rel="stylesheet" href="./shell.css">
  <link rel="stylesheet" href="./portal.css">
</head>
<body>
  ${renderTopbar(config, { rootPrefix: '', activeId: 'home' })}
  <main>
    <section class="hero">
      <div>
        <div class="eyebrow">${escapeHtml(config.site.eyebrow)}</div>
        <h1>Standard of Living<span>EU5 经济机制观测站与交互实验室</span></h1>
        <p class="hero-lead">面向 Europa Universalis V (v1.4) 的真实消费与生活水平模组。这里集中展示模组内部的经济模型、校准数据与交互工具，让每一项机制细节都可以直接验证与探索。</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="./${escapeHtml(engel.path)}">打开恩格尔曲线实验室 →</a>
          <a class="btn btn-secondary" href="${escapeHtml(config.site.wikiUrl)}" target="_blank" rel="noopener noreferrer">阅读双语 Wiki</a>
          <a class="btn btn-secondary" href="${escapeHtml(config.site.workshopCollectionUrl)}" target="_blank" rel="noopener noreferrer">Steam 创意工坊</a>
        </div>
      </div>
      <div class="metrics" aria-label="项目核心规模">
        ${metricsHtml}
      </div>
    </section>

    <section class="section-block" aria-labelledby="live-modules-heading">
      <div class="section-head">
        <div>
          <div class="eyebrow">V1 / LIVE INTERACTIVE MODULE</div>
          <h2 id="live-modules-heading">初版上线 · 交互实验</h2>
        </div>
        <p>数据直接同步自仓库权威生成表，后续将持续补充更多机制面板。</p>
      </div>

      <article class="featured">
        <div class="featured-body">
          <div>
            <div class="featured-top">
              <span class="module-num">MODULE ${escapeHtml(engel.number)}</span>
              <span class="status-pill live">${escapeHtml(engel.statusLabel)}</span>
            </div>
            <h3>${escapeHtml(engel.title)}</h3>
            <p class="featured-summary">${escapeHtml(engel.summary)}</p>
            <ul class="feature-list">
              ${engel.highlights.map((h) => `<li>${escapeHtml(h)}</li>`).join('\n              ')}
            </ul>
          </div>

          <div class="quick-pops">
            <div class="quick-pops-label">按人口直接进入探索：</div>
            <div class="chip-row">
              ${quickChipsHtml}
            </div>
          </div>

          <div>
            <a class="btn btn-primary" href="./${escapeHtml(engel.path)}">进入恩格尔曲线实验室 →</a>
          </div>
        </div>

        <div class="featured-preview">
          <div class="preview-header">
            <span class="preview-title">实时表数据预览 · 贵族（基准篮子 ${noblesBase} / 千人·月）</span>
            <div class="preview-legend">
              <span style="--c:#338b74">必需</span>
              <span style="--c:#d5a044">日用</span>
              <span style="--c:#8773b7">奢侈</span>
              <span style="--c:#35483d">总支出</span>
            </div>
          </div>
          <div class="preview-svg">
            ${renderEngelPreviewSvg(tables, 'nobles')}
          </div>
          <div class="preview-foot">
            <span>指数参数 ${escapeHtml(powersLabel)} · ${tables.parameters.segment_count} 段分段线性 · 预算守恒</span>
            <span>点击左侧任意入口查看完整三图联动</span>
          </div>
        </div>
      </article>
    </section>

    <section class="section-block" aria-labelledby="roadmap-heading">
      <div class="section-head">
        <div>
          <div class="eyebrow">ROADMAP / UPCOMING DETAILS</div>
          <h2 id="roadmap-heading">后续展示模块</h2>
        </div>
        <p>按同一套观测站架构逐步补全 SOL 的核心子系统与多目标数据。</p>
      </div>
      <div class="module-grid">
        ${plannedCardsHtml}
      </div>
    </section>

    <section class="section-block" aria-labelledby="resources-heading">
      <div class="section-head">
        <div>
          <div class="eyebrow">ECOSYSTEM / LINKS</div>
          <h2 id="resources-heading">文档与社区入口</h2>
        </div>
      </div>
      <div class="resource-grid">
        <a class="resource-card" href="${escapeHtml(config.site.wikiUrl)}" target="_blank" rel="noopener noreferrer">
          <small>DOCUMENTATION</small>
          <strong>GitHub Wiki（中 / 英）</strong>
          <span>单页功能速览、更新日志与详细玩法说明。</span>
        </a>
        <a class="resource-card" href="${escapeHtml(config.site.workshopCollectionUrl)}" target="_blank" rel="noopener noreferrer">
          <small>STEAM WORKSHOP</small>
          <strong>创意工坊与兼容合集</strong>
          <span>获取主模组、独立版及 PP / M&amp;T / JTG 兼容子模组。</span>
        </a>
        <a class="resource-card" href="${escapeHtml(config.site.bilibiliUrl)}" target="_blank" rel="noopener noreferrer">
          <small>VIDEO GUIDE</small>
          <strong>Bilibili 机制视频指南</strong>
          <span>直观了解购买力、生活水平与商品替代的游玩体验。</span>
        </a>
        <a class="resource-card" href="${escapeHtml(config.site.repoUrl)}" target="_blank" rel="noopener noreferrer">
          <small>SOURCE CODE</small>
          <strong>GitHub 开源仓库</strong>
          <span>查看源码、生成器脚本、技术设计文档与问题追踪。</span>
        </a>
      </div>
    </section>

    <footer class="site-footer">
      <div>SOL · Standard of Living for EU5 · 由 GitHub Actions 自动构建发布</div>
      <div class="footer-links">
        <a href="./${escapeHtml(engel.path)}">恩格尔曲线实验室</a>
        <a href="${escapeHtml(config.site.discordUrl)}" target="_blank" rel="noopener noreferrer">Discord</a>
        <a href="${escapeHtml(config.site.qqUrl)}" target="_blank" rel="noopener noreferrer">QQ 群 1070041687</a>
        <a href="${escapeHtml(config.site.repoUrl)}" target="_blank" rel="noopener noreferrer">HLJSXK/eu5-modding-project</a>
      </div>
    </footer>
  </main>
</body>
</html>
`;
}

function build404Html(config) {
  return `<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>页面未找到 · ${escapeHtml(config.site.shortTitle)}</title>
  <style>
    :root{font-family:Inter,"Microsoft YaHei","PingFang SC",sans-serif;color:#21382f;background:#f3f3eb}
    *{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;padding:32px 20px}
    main{max-width:680px;width:100%;background:#fffef9;border:1px solid #d7dfd3;border-radius:22px;padding:40px 36px;box-shadow:0 14px 44px rgba(35,59,41,.06)}
    .eyebrow{font-size:10px;font-weight:700;letter-spacing:2px;color:#7a887c}
    h1{font-family:Georgia,"Microsoft YaHei",serif;font-weight:500;font-size:clamp(30px,4vw,44px);margin:14px 0 12px}
    p{font-size:15px;line-height:1.85;color:#5f7165;margin:0 0 26px}
    .actions{display:flex;flex-wrap:wrap;gap:12px}
    a{display:inline-flex;align-items:center;text-decoration:none;font-size:14px;font-weight:500;padding:11px 20px;border-radius:999px;border:1px solid transparent}
    .primary{background:#21382f;color:#fffef9}.primary:hover{background:#2e4e41}
    .secondary{background:#fffef9;color:#21382f;border-color:#c8d3c4}.secondary:hover{background:#e9eee3}
  </style>
</head>
<body>
  <main>
    <div class="eyebrow">404 / NOT FOUND</div>
    <h1>未找到该页面</h1>
    <p>你访问的路径不存在或已移动。可以返回 Standard of Living 机制观测站总览，或直接前往恩格尔曲线实验室。</p>
    <div class="actions">
      <a id="homeLink" class="primary" href="/eu5-modding-project/">返回项目总览</a>
      <a id="engelLink" class="secondary" href="/eu5-modding-project/engel/">打开恩格尔曲线实验室</a>
    </div>
  </main>
  <script>
    if (location.protocol === 'file:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1') {
      document.getElementById('homeLink').setAttribute('href', './');
      document.getElementById('engelLink').setAttribute('href', './engel/');
    }
  </script>
</body>
</html>
`;
}

function buildEngelSubpageHtml(config, rawHtml) {
  const headInject = `<link rel="icon" type="image/svg+xml" href="../assets/sol-icon.svg"><link rel="stylesheet" href="../shell.css">`;
  const topbar = renderTopbar(config, { rootPrefix: '../', activeId: 'engel' });
  const queryScript = `<script src="engel-query.js"></script>`;

  if (!rawHtml.includes('</head>') || !rawHtml.includes('<body>') || !rawHtml.includes('</body>')) {
    throw new Error('Unexpected sites/engel-explorer/dist/index.html structure');
  }

  return rawHtml
    .replace('</head>', `${headInject}</head>`)
    .replace('<body>', `<body>\n${topbar}\n`)
    .replace('</body>', `${queryScript}</body>`);
}

function buildSite(outDir = DIST_DIR) {
  const config = JSON.parse(fs.readFileSync(MODULES_PATH, 'utf8').replace(/^\uFEFF/, ''));
  const tables = JSON.parse(fs.readFileSync(ENGEL_TABLES_PATH, 'utf8').replace(/^\uFEFF/, ''));

  fs.rmSync(outDir, { recursive: true, force: true });
  fs.mkdirSync(path.join(outDir, 'assets'), { recursive: true });
  fs.mkdirSync(path.join(outDir, 'engel'), { recursive: true });

  // Shared assets and stylesheets
  fs.copyFileSync(SOL_ICON_PATH, path.join(outDir, 'assets', 'sol-icon.svg'));
  fs.copyFileSync(path.join(SRC_DIR, 'shell.css'), path.join(outDir, 'shell.css'));
  fs.copyFileSync(path.join(SRC_DIR, 'portal.css'), path.join(outDir, 'portal.css'));

  // Portal homepage, 404 fallback, and GitHub Pages .nojekyll marker
  fs.writeFileSync(path.join(outDir, 'index.html'), buildPortalHtml(config, tables), 'utf8');
  fs.writeFileSync(path.join(outDir, '404.html'), build404Html(config), 'utf8');
  fs.writeFileSync(path.join(outDir, '.nojekyll'), '', 'utf8');

  // Engel explorer module (assembled from sites/engel-explorer/dist)
  for (const file of ['app.js', 'data.js', 'model.js', 'style.css']) {
    fs.copyFileSync(path.join(ENGEL_DIST_DIR, file), path.join(outDir, 'engel', file));
  }
  fs.copyFileSync(path.join(SRC_DIR, 'engel-query.js'), path.join(outDir, 'engel', 'engel-query.js'));
  const rawEngelHtml = fs.readFileSync(path.join(ENGEL_DIST_DIR, 'index.html'), 'utf8');
  fs.writeFileSync(path.join(outDir, 'engel', 'index.html'), buildEngelSubpageHtml(config, rawEngelHtml), 'utf8');

  return { outDir, modules: config.modules.length };
}

if (require.main === module) {
  const res = buildSite();
  console.log(`Built GitHub Pages site at ${res.outDir} (${res.modules} modules).`);
}

module.exports = { buildSite, DIST_DIR };
