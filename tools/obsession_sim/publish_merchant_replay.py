"""Publish a completed merchant run to the existing local replay; never simulate."""
from pathlib import Path
import argparse, gzip, hashlib, html, json, re, shutil, sys
import numpy as np
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from . import remote_neighbor_review as benchmark
ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / 'docs/design/obsession/experiments'
REPLAY = EXP / 'epsilon_slowdown/replay'
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, d): p.write_text(json.dumps(d, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def gzwrite(p, d): p.write_bytes(gzip.compress(json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode('utf-8'), mtime=0))
STYLE = '<style>body{font:15px system-ui,"Microsoft YaHei";max-width:1300px;margin:24px auto;padding:0 16px;color:#193e37;background:#f3f3ee}p{line-height:1.6}table{border-collapse:collapse;width:100%;margin:18px 0;background:white}th,td{border:1px solid #ccd6d0;padding:7px;text-align:left}canvas{width:100%;height:300px;background:white;border:1px solid #ccd6d0}label{display:inline-block;margin:8px}a{color:#1e594a}code{overflow-wrap:anywhere}</style>'
EFFECT_JS = r'''
'use strict';let data;const colors=['#7f8c8d','#bc602c','#256eab','#9a55a0','#14785a'];const chosen=new Set();const selected=()=>[document.getElementById('market').value,document.getElementById('product').value];const markets=(s,g)=>s.goods?.[g]||s.markets;const charts=[document.getElementById('coverage'),document.getElementById('strength'),document.getElementById('positive')];
function draw(){if(!data)return;const [market,good]=selected();charts.forEach((c,kind)=>{const dpr=devicePixelRatio||1;c.width=Math.max(600,c.clientWidth*dpr);c.height=300*dpr;const x=c.getContext('2d'),w=c.width,h=c.height,p=44*dpr,ymax=kind===0?1:kind===1?100:Math.max(.25,...data.series.filter(s=>chosen.has(s.key)).map(s=>Math.max(...markets(s,good)[market].native_positive)));x.clearRect(0,0,w,h);x.font=12*dpr+'px system-ui';x.strokeStyle='#dde5df';x.fillStyle='#405f54';for(let i=0;i<=4;i++){const y=h-p-(h-2*p)*i/4;x.beginPath();x.moveTo(p,y);x.lineTo(w-p,y);x.stroke();x.fillText(kind===0?String(i*25)+'%':kind===1?String(i*25):(ymax*i/4).toFixed(3),4*dpr,y);}for(let year=1400;year<=1800;year+=100){const px=p+(year-1337)/500*(w-2*p);x.fillText(year,px,h-14*dpr);}data.series.forEach((s,j)=>{if(!chosen.has(s.key))return;const vs=markets(s,good)[market][kind===0?'hot_share':kind===1?'market_x':'native_positive'];x.strokeStyle=colors[j%colors.length];x.lineWidth=1.5*dpr;x.beginPath();vs.forEach((v,t)=>{const px=p+t/5999*(w-2*p),py=h-p-v/ymax*(h-2*p);if(t===0)x.moveTo(px,py);else x.lineTo(px,py);});x.stroke();if(kind===1&&markets(s,good)[market].supply_heat){x.setLineDash([5*dpr,4*dpr]);x.beginPath();markets(s,good)[market].supply_heat.forEach((v,t)=>{const px=p+t/5999*(w-2*p),py=h-p-v/100*(h-2*p);if(t===0)x.moveTo(px,py);else x.lineTo(px,py);});x.stroke();x.setLineDash([]);}});});}
charts.forEach(c=>c.onpointermove=e=>{if(!data)return;const b=c.getBoundingClientRect(),pad=44/b.width*c.clientWidth;const month=Math.max(0,Math.min(5999,Math.round((e.clientX-b.left-pad)/(b.width-2*pad)*5999)));const [market,good]=selected();document.getElementById('hover').textContent=(1337+Math.floor(month/12))+'-'+String(month%12+1).padStart(2,'0')+' · '+data.series.filter(s=>chosen.has(s.key)).map(s=>s.label+': '+(100*markets(s,good)[market].hot_share[month]).toFixed(2)+'% / Mx '+markets(s,good)[market].market_x[month].toFixed(2)+' / I+ '+markets(s,good)[market].native_positive[month].toFixed(4)).join('；');});
(async()=>{const r=await fetch('market_series.json.gz',{cache:'no-store'});if(!r.ok)throw Error(r.status);data=await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).json();document.getElementById('legend').innerHTML=data.series.map((s,j)=>'<label style="color:'+colors[j%colors.length]+'"><input type="checkbox" data-key="'+s.key+'" checked>'+s.label+'</label>').join('');data.series.forEach(s=>chosen.add(s.key));document.querySelectorAll('[data-key]').forEach(el=>el.onchange=()=>{el.checked?chosen.add(el.dataset.key):chosen.delete(el.dataset.key);draw();});document.getElementById('market').onchange=draw;document.getElementById('product').onchange=draw;window.onresize=draw;draw();})().catch(e=>document.getElementById('hover').textContent='载入失败：'+e.message);
'''

LOCATION_JS = r'''
  (() => {
    const probe = document.getElementById('location-case');
    const arm = document.getElementById('location-arm');
    const canvas = document.getElementById('location-chart');
    const readout = document.getElementById('location-readout');
    const traces = [
      ['destination_x', '目的地 x', '#236946'],
      ['native_x', '原生市场 Mx', '#274cab'],
      ['ring1_max_x', '一环最高 x', '#ad5a31'],
      ['ring2_max_x', '二环最高 x', '#764a93'],
    ];
    const ctx = canvas.getContext('2d');
    let chart, series, box;
    const monthLabel = m => (1337 + Math.floor(m / 12)) + '-' + String(m % 12 + 1).padStart(2, '0');

    function draw() {
      if (!series) return;
      chart = series[probe.value][arm.value];
      if (!chart || !chart.months?.length) {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        readout.textContent = '此版本没有可用的月度曲线';
        return;
      }
      const scale = window.devicePixelRatio || 1;
      const width = canvas.clientWidth;
      const height = canvas.clientHeight;
      canvas.width = width * scale;
      canvas.height = height * scale;
      ctx.setTransform(scale, 0, 0, scale, 0, 0);
      const [left, top, right, bottom] = [35, 12, width - 14, height - 25];
      const lo = chart.months[0], hi = chart.months.at(-1);
      const x = month => left + (month - lo) / Math.max(1, hi - lo) * (right - left);
      const y = value => bottom - value / 100 * (bottom - top);
      box = {left, right, lo, hi};
      ctx.font = '12px system-ui';
      ctx.fillStyle = '#405f54';
      ctx.textAlign = 'right';
      for (let i = 0; i <= 100; i += 20) {
        ctx.strokeStyle = i === 20 ? '#87948f' : '#e1e7e4';
        ctx.setLineDash(i === 20 ? [5, 4] : []);
        ctx.beginPath();
        ctx.moveTo(left, y(i));
        ctx.lineTo(right, y(i));
        ctx.stroke();
        ctx.fillText(String(i), left - 6, y(i) + 4);
      }
      ctx.setLineDash([]);
      ctx.textAlign = 'center';
      const tick = width < 480 ? 1200 : 600;
      const firstTick = Math.ceil((lo + 1337 * 12) / tick) * tick - 1337 * 12;
      for (let t = firstTick; t <= hi; t += tick) ctx.fillText(String(1337 + t / 12), x(t), bottom + 17);
      for (const [key, , color] of traces) {
        ctx.strokeStyle = color;
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        let connected = false;
        chart[key].forEach((value, i) => {
          if (!Number.isFinite(value)) {
            connected = false;
            return;
          }
          if (connected) ctx.lineTo(x(chart.months[i]), y(value));
          else ctx.moveTo(x(chart.months[i]), y(value));
          connected = true;
        });
        ctx.stroke();
      }
      readout.textContent = traces.map(([, title]) => title).join(' · ');
    }

    canvas.addEventListener('pointermove', event => {
      if (!chart?.months?.length) return;
      const {left, right, lo, hi} = box;
      const offset = event.clientX - canvas.getBoundingClientRect().left;
      const month = lo + (hi - lo) * Math.max(0, Math.min(1, (offset - left) / (right - left)));
      let i = chart.months.findIndex(value => value >= month);
      if (i < 0) i = chart.months.length - 1;
      if (i > 0 && month - chart.months[i - 1] < chart.months[i] - month) i--;
      readout.textContent = monthLabel(chart.months[i]) + ' · ' + traces.map(([key, title]) => {
        const value = chart[key][i];
        return title + ' ' + (Number.isFinite(value) ? value.toFixed(3) : '—');
      }).join(' · ');
    });
    probe.addEventListener('change', draw);
    arm.addEventListener('change', draw);
    window.addEventListener('resize', draw);
    (async () => {
      const response = await fetch('location_series.json.gz', {cache: 'no-store'});
      if (!response.ok) throw Error(response.status);
      series = await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).json();
      draw();
    })().catch(error => { readout.textContent = '地点曲线载入失败：' + error.message; });
  })();
'''


IBERIAN_TEA_JS = r'''
(() => {
    const picker = document.getElementById('iberian-market');
    const charts = [...document.querySelectorAll('[data-iberian-field]')];
    const hover = document.getElementById('iberian-readout');
    const colors = {low_heat_fatigue: '#15724d', location_accumulation: '#af6337'};
    const specs = {
        native_x: {cap: 100, guides: [6, 20], title: '原生 Mx'},
        market_f: {cap: 1, title: '疲劳'},
        accepted_drive: {title: '地点驱动实收'},
        external_receipts: {title: '市场回传实收'},
    };
    let data, plotted;
    const date = t => (1337 + Math.floor(t / 12)) + '-' + String(t % 12 + 1).padStart(2, '0');
    function draw() {
        if (!data) return;
        plotted = Object.entries(data[picker.value]).filter(([key, arm]) => colors[key] && arm.months.length);
        charts.forEach(canvas => {
            const field = canvas.dataset.iberianField;
            const spec = specs[field];
            const ctx = canvas.getContext('2d');
            const scale = window.devicePixelRatio || 1;
            const w = canvas.clientWidth, h = canvas.clientHeight;
            canvas.width = w * scale;
            canvas.height = h * scale;
            ctx.setTransform(scale, 0, 0, scale, 0, 0);
            const [left, right, top, bottom] = [44, w - 14, 12, h - 26];
            const limit = spec.cap ?? Math.max(.001, ...plotted.flatMap(([, arm]) => arm[field]));
            const x = month => left + month / 5999 * (right - left);
            const y = value => bottom - value / limit * (bottom - top);
            ctx.fillStyle = '#405f54';
            ctx.font = '12px system-ui';
            ctx.textAlign = 'right';
            for (let i = 0; i <= 4; i++) {
                const level = limit * i / 4;
                ctx.strokeStyle = '#dce5e0';
                ctx.beginPath();
                ctx.moveTo(left, y(level));
                ctx.lineTo(right, y(level));
                ctx.stroke();
                ctx.fillText(Number(level.toPrecision(3)).toString(), left - 5, y(level) + 4);
            }
            ctx.textAlign = 'center';
            for (let year = 1400; year <= 1800; year += w < 540 ? 100 : 50)
                ctx.fillText(String(year), x((year - 1337) * 12), bottom + 16);
            for (const level of spec.guides ?? []) {
                ctx.strokeStyle = '#90a099';
                ctx.setLineDash([5, 4]);
                ctx.beginPath();
                ctx.moveTo(left, y(level));
                ctx.lineTo(right, y(level));
                ctx.stroke();
                ctx.setLineDash([]);
            }
            for (const [key, arm] of plotted) {
                ctx.strokeStyle = colors[key];
                ctx.lineWidth = 1.4;
                ctx.beginPath();
                let started = false;
                arm[field].forEach((v, i) => {
                    if (!Number.isFinite(v)) {
                        started = false;
                    } else if (started) {
                        ctx.lineTo(x(arm.months[i]), y(v));
                    } else {
                        ctx.moveTo(x(arm.months[i]), y(v));
                        started = true;
                    }
                });
                ctx.stroke();
            }
        });
    }
    charts.forEach(canvas => canvas.addEventListener('pointermove', e => {
        if (!plotted?.length) return;
        const box = canvas.getBoundingClientRect();
        const t = Math.round(Math.max(0, Math.min(1, (e.clientX - box.left - 44) / (box.width - 58))) * 5999);
        const columns = [['native_x', '原生 Mx'], ['market_x', '实收后 Mx'], ['market_f', '疲劳'],
                         ['hot_locations', '热地点'], ['accepted_drive', '地点驱动实收'], ['external_receipts', '回传实收']];
        hover.textContent = date(t) + ' · ' + plotted.map(([key, arm]) => {
            const i = arm.months.indexOf(t);
            return (key === 'low_heat_fatigue' ? '本轮' : '前版') + ' ' + columns.map(([field, label]) => {
                const value = arm[field][i];
                return label + ' ' + (Number.isFinite(value) ? String(Number(value.toPrecision(5))) : '—');
            }).join(' / ');
        }).join('；');
    }));
    picker.addEventListener('change', draw);
    window.addEventListener('resize', draw);
    (async () => {
        const response = await fetch('iberian_tea_series.json.gz', {cache: 'no-store'});
        if (!response.ok) throw Error(response.status);
        data = await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).json();
        draw();
    })().catch(error => { hover.textContent = '伊比利亚茶曲线载入失败：' + error.message; });
})();
'''

REGIONAL_NETWORK_JS = r'''
(() => {
    const picker = document.getElementById('regional-market');
    const charts = [...document.querySelectorAll('[data-regional-field]')];
    const hover = document.getElementById('regional-readout');
    const colors = {regional_merchant_network: '#15724d', low_heat_fatigue: '#af6337'};
    const specs = {
        native_x: {cap: 100, guides: [6, 20], title: '原生 Mx'},
        market_f: {cap: 1, title: '疲劳'},
        accepted_drive: {title: '地点驱动实收'},
        external_receipts: {title: '市场回传实收'},
    };
    let data, plotted;
    const date = t => (1337 + Math.floor(t / 12)) + '-' + String(t % 12 + 1).padStart(2, '0');
    function draw() {
        if (!data) return;
        plotted = Object.entries(data[picker.value]).filter(([key, arm]) => colors[key] && arm.months.length);
        charts.forEach(canvas => {
            const field = canvas.dataset.regionalField;
            const spec = specs[field];
            const ctx = canvas.getContext('2d');
            const scale = window.devicePixelRatio || 1;
            const w = canvas.clientWidth, h = canvas.clientHeight;
            canvas.width = w * scale;
            canvas.height = h * scale;
            ctx.setTransform(scale, 0, 0, scale, 0, 0);
            const [left, right, top, bottom] = [44, w - 14, 12, h - 26];
            const limit = spec.cap ?? Math.max(.001, ...plotted.flatMap(([, arm]) => arm[field]));
            const x = month => left + month / 5999 * (right - left);
            const y = value => bottom - value / limit * (bottom - top);
            ctx.fillStyle = '#405f54';
            ctx.font = '12px system-ui';
            ctx.textAlign = 'right';
            for (let i = 0; i <= 4; i++) {
                const level = limit * i / 4;
                ctx.strokeStyle = '#dce5e0';
                ctx.beginPath();
                ctx.moveTo(left, y(level));
                ctx.lineTo(right, y(level));
                ctx.stroke();
                ctx.fillText(Number(level.toPrecision(3)).toString(), left - 5, y(level) + 4);
            }
            ctx.textAlign = 'center';
            for (let year = 1400; year <= 1800; year += w < 540 ? 100 : 50)
                ctx.fillText(String(year), x((year - 1337) * 12), bottom + 16);
            for (const level of spec.guides ?? []) {
                ctx.strokeStyle = '#90a099';
                ctx.setLineDash([5, 4]);
                ctx.beginPath();
                ctx.moveTo(left, y(level));
                ctx.lineTo(right, y(level));
                ctx.stroke();
                ctx.setLineDash([]);
            }
            for (const [key, arm] of plotted) {
                ctx.strokeStyle = colors[key];
                ctx.lineWidth = 1.4;
                ctx.beginPath();
                let started = false;
                arm[field].forEach((v, i) => {
                    if (!Number.isFinite(v)) {
                        started = false;
                    } else if (started) {
                        ctx.lineTo(x(arm.months[i]), y(v));
                    } else {
                        ctx.moveTo(x(arm.months[i]), y(v));
                        started = true;
                    }
                });
                ctx.stroke();
            }
        });
    }
    charts.forEach(canvas => canvas.addEventListener('pointermove', e => {
        if (!plotted?.length) return;
        const box = canvas.getBoundingClientRect();
        const t = Math.round(Math.max(0, Math.min(1, (e.clientX - box.left - 44) / (box.width - 58))) * 5999);
        const columns = [['native_x', '原生 Mx'], ['market_x', '实收后 Mx'], ['market_f', '疲劳'],
                         ['hot_locations', '热地点'], ['accepted_drive', '地点驱动实收'], ['external_receipts', '回传实收']];
        hover.textContent = date(t) + ' · ' + plotted.map(([key, arm]) => {
            const i = arm.months.indexOf(t);
            return (key === 'regional_merchant_network' ? '本轮' : '前版') + ' ' + columns.map(([field, label]) => {
                const value = arm[field][i];
                return label + ' ' + (Number.isFinite(value) ? String(Number(value.toPrecision(5))) : '—');
            }).join(' / ');
        }).join('；');
    }));
    picker.addEventListener('change', draw);
    window.addEventListener('resize', draw);
    (async () => {
        const response = await fetch('regional_tea_series.json.gz', {cache: 'no-store'});
        if (!response.ok) throw Error(response.status);
        data = await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).json();
        draw();
    })().catch(error => { hover.textContent = '区域网络月度曲线载入失败：' + error.message; });
})();
'''

GOODS = ('coffee', 'tea', 'tobacco')
FOCUS_MARKETS = {'London': '5', 'Lisbon': '33', 'Venice': '2'}
SELECTORS = ('current_working_config.json', 'current_working_baseline.json',
             'current_published_run.json', 'pending_working_candidate.json')


def market_coverage(arrays, good, market):
    population = arrays[good + '_eligible_population'][:, market]
    hot = arrays[good + '_hot_population'][:, market]
    return np.divide(hot, population, out=np.zeros_like(hot), where=population > 0)


def atomic_bytes(path, data):
    staged = path.with_name(path.name + '.next')
    staged.write_bytes(data)
    staged.replace(path)


def update_working(docs, archive, manifest, pointer, comparison):
    """Bind the current and reproducible selectors to the same completed run."""
    protocol = read(docs/'protocol.json')
    cfg = manifest['config']
    assert read(docs/'config.json') == cfg
    current = dict(pointer, version=f"{protocol.get('registered_date', '2026-11-18')}-{protocol['version'].split('/')[0]}",
                   role='current_experiment', status='Full 6000-month run verified',
                   is_best=False, fit_only=True, months=6000, world='R', mode='S', seed=0,
                   config_file='current_working_config.json', disabled_rules=cfg.get('disabled_rules', []),
                   rollbacks=cfg.get('rollbacks', []), best_selector='best_reference2.json',
                   parent_run=protocol['parent_run'], source_runtime_hash=read(ROOT/protocol['parent_run']/'run_started.json')['runtime_hash'],
                   candidate_protocol=(docs/'protocol.json').relative_to(ROOT).as_posix(),
                   candidate_protocol_sha256=sha(docs/'protocol.json'),
                   previous_working_archive=archive.relative_to(ROOT).as_posix(),
                   arrival_delay_summary=comparison['arrival_delay_summary'])
    for key in ('working_reproduction_guard', 'working_reproduction_run', 'retained_working_baseline'):
        current.pop(key, None)
    pending = dict(status='completed_validated_current_experiment', simulation_executed=True,
                   simulation_completed=True, started_run=pointer['run'], completed_run=pointer['run'],
                   version='pending-working-candidate/1', is_best=False, promoted_to_current_working=True,
                   config_file=(docs/'config.json').relative_to(ROOT).as_posix(), config_sha256=pointer['config_sha256'],
                   runtime_hash=manifest['runtime_hash'], source_runtime_hash=current['source_runtime_hash'],
                   result_sha256=pointer['result_sha256'], change=manifest['change'], parent_run=protocol['parent_run'],
                   candidate_protocol=current['candidate_protocol'], candidate_protocol_sha256=current['candidate_protocol_sha256'],
                   comparison_file=(docs/'comparison.json').relative_to(ROOT).as_posix(),
                   comparison_sha256=sha(docs/'comparison.json'), actual_return_to_half=comparison['arrival_delay_summary'],
                   entrypoint=pointer['entrypoint'], reproduction_entrypoint=pointer['reproduction_entrypoint'],
                   web_publication_status='published', animation_url=pointer['animation_url'],
                   market_effects_url=pointer['market_effects_url'], benchmarks_url=pointer['benchmarks_url'],
                   future_delivery_requirement=read(archive/'pending_working_candidate.json')['future_delivery_requirement'])
    if manifest.get('source_world_hash'):
        current['source_world_hash'] = manifest['source_world_hash']
        pending['source_world_hash'] = manifest['source_world_hash']
    if 'promoted' in pointer:
        pending['promoted'] = pointer['promoted']
    atomic_bytes(EXP/'current_working_config.json', (docs/'config.json').read_bytes())
    for path, value in ((EXP/'current_working_baseline.json', current), (EXP/'pending_working_candidate.json', pending)):
        atomic_bytes(path, (json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode('utf-8'))



def score_overview(comparison, labels, *, four_arms=False):
    rows = []
    for key, stats in comparison['scores'].items():
        rate = stats['p_K']
        columns = [labels[key], stats['arrived'], stats['strict'], stats['only_2tol'],
                   stats['cumulative_2tol'], stats['negative_violations'], stats['triggered_K'],
                   f"{rate:.2%}" if rate is not None else '—']
        rows.append('<tr>'+''.join('<td>'+html.escape(str(value))+'</td>' for value in columns)+'</tr>')
    count = '五' if len(rows) == 5 else ('四' if four_arms else '三')
    return (f'<h2>历史评测 · {count}次实测总分</h2><p>正式 fit 分母 24。'
            f'<a href="benchmarks.html">本轮逐条成绩</a> · <a href="comparison.json">{count}次逐条机器成绩</a></p>'
            '<table><tr><th>档位</th><th>正式到达</th><th>严格容差</th><th>仅两倍容差</th>'
            '<th>累计两倍容差</th><th>负约束违规</th><th>有判定 K 类型</th><th>K 通过率</th></tr>'
            +''.join(rows)+'</table>')


def domestic_relay_effects(comparison, labels, *, four_arms=False):
    def table(headers, rows):
        head = ''.join(f'<th scope="col">{html.escape(v)}</th>' for v in headers)
        body = ''.join('<tr>' + ''.join(f'<td>{html.escape(str(v))}</td>' for v in row) + '</tr>' for row in rows)
        return f'<div style="overflow-x:auto"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

    dates = (
        [case['label'], *(case['arms'][key]['display'] for key in comparison['scores'])]
        for case in comparison['key_targets']
    )
    directions = (
        [labels[key], row['good'], row['direction'], row['location_calls'], row['location_accepted'],
         row['market_queued'], row['market_absorbed_calls'], row['market_pending']]
        for key, arm in comparison['ownership'].items() for row in arm['rows']
    )
    count = '五' if len(comparison['scores']) == 5 else ('四' if four_arms else '三')
    return (
        '<h2>核心区域实测</h2><img src="core_regions_comparison.png" width="2278" height="1547" '
        f'style="width:100%;height:auto" alt="奥斯曼咖啡、西班牙与印度烟草、俄国茶、英法茶的{count}组人口加权热度曲线">'
        '<p>每条曲线的地区和时点均来自同期人口加权年帧。独立城市曲线读取同一年的地点热度。</p>'
        +table(['关键目标', *(labels[key] for key in comparison['scores'])], dates)
        +'<h2>主权投递方向</h2><p>市场实收笔数按正剂量批次内的事件计数。批次按市场和月份合并。</p>'
        +table(['版本', '商品', '方向', '地点命中', '地点实收', '市场入队', '市场实收批次内笔数', '期末待送'], directions)
        +'<p><a href="audit_report.md">审计报告</a> · <a href="benchmarks.html">逐项历史成绩</a></p>'
    )


def location_effects(comparison, labels):
    cases = comparison['location_chronology']
    cases_options = ''.join(
        f'<option value="{html.escape(key)}">{html.escape(case["name"])} · {html.escape(case["good"])}</option>'
        for key, case in cases.items()
    )
    arms_options = ''.join(
        f'<option value="{html.escape(key)}">{html.escape(label)}</option>'
        for key, label in labels.items()
    )

    def cell(value):
        return html.escape(str(value) if value is not None else '—')

    def event_date(event):
        return event.get('date') if event else None

    def lag(event, market):
        if not event or event.get('month') is None or market.get('month') is None:
            return None
        return f"{event['month'] - market['month']:+d}"

    def row(values):
        return '<tr>'+''.join('<td>'+cell(value)+'</td>' for value in values)+'</tr>'

    def signals(event):
        if event.get('month') is None:
            return None
        entries = []
        if event.get('contact_receipts_through'):
            entries.append(f"直接实收 {event['contact_receipts_through']}")
        if event.get('ownership_receipts_through'):
            entries.append(f"所有权实收 {event['ownership_receipts_through']}")
        if event.get('adjacency_witness_name'):
            entries.append('陆邻 ' + event['adjacency_witness_name'])
        elif event.get('prior_positive_adjacency_offer'):
            entries.append('曾有陆邻供热')
        if event.get('market_receiving_offer'):
            entries.append(f"市场 {event['market_receiving_offer']:+.4g}")
        return ' · '.join(entries) or '本月来源未定位'

    center_rows, ring_rows = [], []
    for case in cases.values():
        title = f"{case['name']} · {case['good']}"
        for key, arm in case['arms'].items():
            center, market = arm['center'], arm['market']
            market20 = market['first_native20']
            center20 = center['first_x20']
            center_rows.append(row([
                title, labels[key], center['name'], event_date(center['first_contact']),
                event_date(center['first_absorbed']), event_date(center['first_x6']),
                event_date(center['first_positive_state']), event_date(center20),
                center20.get('direct_receipts_through'), center['full_run_positive_direct_receipts'],
                event_date(market20), lag(center20, market20), event_date(market['first_half']),
            ]))
            for ring in arm['rings']:
                first = ring['first_x20']
                no_direct = ring['first_x20_without_prior_positive_direct_contact']
                ring_rows.append(row([
                    title, labels[key], ring['hop'], f"{ring['ever_hot_count']}/{ring['node_count']}",
                    event_date(first), first.get('name'), lag(first, market20),
                    signals(first), event_date(no_direct), no_direct.get('name'), signals(no_direct),
                ]))

    audit_rows = []
    for key, by_good in comparison['first_location_receipt_audit'].items():
        for good, audit in by_good.items():
            audit_rows.append(row([
                labels[key], good, audit['locations_ever_absorbing'], audit['total_positive_writes'],
                audit['first_receipt_effectively_zero'], audit['first_zero_receipt_crossed_x6'],
                audit['first_zero_receipt_crossed_x20'], audit['first_receipt_below_x6'],
                audit['first_cold_receipt_crossed_x6'], audit['first_cold_receipt_crossed_x20'],
            ]))
    center_columns = ('样本', '档位', '目的地', '首笔接触', '首次实收', '首次 x≥6', '首次正反应',
                      '地点 x≥20', '达20时已实收', '全期实收', '市场原生 Mx≥20', '地点−市场（月）', '市场半人口热')
    ring_columns = ('样本', '档位', '环数', '达20/环成员', '环首个 x≥20', '首达地点', '环−市场（月）',
                    '首达时输入记录', '无直接实收的首达月', '该地点', '可见输入记录')
    audit_columns = ('档位', '商品', '曾实收地点', '正向实收次数', '近零首收', '近零首收跨6',
                     '近零首收跨20', '低于6首收', '低于6首收跨6', '低于6首收跨20')
    head = lambda labels: '<tr>'+''.join('<th scope="col">'+label+'</th>' for label in labels)+'</tr>'
    return (
        '<section><h2>商人地点回传 · 目的地与陆邻环</h2>'
        '<p>地图以年为步长。本节用逐月实测，虚线标记 x=20，环曲线取该月所观测环成员的最高 x。'
        '表中负数表示地点比市场早到，正数表示晚到。空白日期表示未到达或来源未能从该档资料确认。'
        '环内在无先前正向直接接触时达到 x≥20 的观测单独列出，其传播来源仍需结合原始记录判断。</p>'
        f'<label>样本 <select id="location-case">{cases_options}</select></label>'
        f'<label>档位 <select id="location-arm">{arms_options}</select></label>'
        '<p aria-label="图例"><span style="color:#236946">目的地 x</span> · '
        '<span style="color:#274cab">原生市场 Mx</span> · <span style="color:#ad5a31">一环最高 x</span> · '
        '<span style="color:#764a93">二环最高 x</span></p>'
        '<canvas id="location-chart" role="img" aria-label="目的地、市场和两环逐月热度"></canvas>'
        '<p id="location-readout">移动光标查看月份及热度。</p>'
        '<h3>目的地首次实收与阈值</h3><table>'+head(center_columns)+''.join(center_rows)+'</table>'
        '<h3>第一与第二陆邻环</h3><table>'+head(ring_columns)+''.join(ring_rows)+'</table>'
        '<h3>首笔实收跳过强度阈值的检查</h3>'
        '<p>全图成功接触实收。近零与低于6两组都按首笔正向实收前的地点 x 分组。</p>'
        '<table>'+head(audit_columns)+''.join(audit_rows)+'</table></section><script>'+LOCATION_JS+'</script>'
    )



def iberian_tea_effects(comparison, labels):
    def cell(value):
        return html.escape(str(value) if value is not None else '—')

    def row(values):
        return '<tr>'+''.join('<td>'+cell(value)+'</td>' for value in values)+'</tr>'

    def table(columns, rows):
        header = '<tr>'+''.join('<th scope="col">'+cell(value)+'</th>' for value in columns)+'</tr>'
        return '<table>'+header+''.join(rows)+'</table>'

    def cooling_text(event):
        status = event['status']
        if status == 'observed':
            return event['date']
        if status == 'right_censored':
            end = event.get('observation_end', {}).get('date') or '1836-12'
            return f'截至 {end} 未跌破（右删失）'
        return {'threshold_not_reached': '从未达到该阈值', 'data_unavailable': '无同口径月度数据'}[status]

    milestones = {
        'first_receipt': '首次回传实收', 'first_hot_location_drive': '首次地点驱动实收',
        'first_x6': '首次 Mx≥6', 'first_positive_initial_rate': '首次正初始反应速率',
        'first_positive_reaction': '首次正反应', 'first_marker': '首次历史标记',
        'first_native20': '首次原生 Mx≥20', 'first_native_output': '首次正供热',
        'first_half': '首次半人口热', 'peak': '峰值',
    }
    chronology, cooling, fatigue_checks, route_rows = [], [], [], []
    cases = comparison['iberian_tea']
    for name, case in cases.items():
        for key, arm in case['arms'].items():
            if key == 'reference2':
                continue
            for milestone, title in milestones.items():
                event = arm['milestones'][milestone]
                numeric = [event.get(k) for k in ('x', 'native_x', 'market_f', 'hot_locations', 'accepted_drive')]
                chronology.append(row([name, labels[key], title, event.get('date'),
                                       *(f'{value:.5g}' if value is not None else None for value in numeric)]))
            cooling.append(row([name, labels[key], *(cooling_text(arm['cooling'][k])
                                for k in ('native_below20', 'native_below6', 'coverage_below_half'))]))
            checks = arm.get('fatigue_verification')
            if checks:
                fatigue_checks.append(row([
                    name, labels[key], checks['months_with_positive_increment_scaled_down'],
                    checks['months_all_substeps_at_or_above_x20'],
                    f"{checks['actual_fatigue_gain_in_all_warm_substep_months']:.5g}",
                    f"{checks['terminal_fatigue']:.5g}",
                    f"{checks['max_native_reaction_x_residual']:.3g}",
                    f"{checks['max_fatigue_residual']:.3g}",
                ]))
            for route in arm.get('routes') or ():
                route_rows.append(row([
                    name, labels[key], ', '.join(map(str, route['source_market_ids'])),
                    route['calls'], route['credited_calls'], f"{route['dose']:.5g}",
                    route['first_contact']['date'], route['last_contact']['date'],
                    ', '.join(route['fact_counts']),
                ]))

    frozen = comparison.get('frozen_input_probe')
    frozen_panel = ''
    if frozen:
        def date(month):
            return None if month is None else f'{1337 + month // 12}-{month % 12 + 1:02d}'

        controlled_rows, cessation_rows = [], []
        for site, site_data in frozen['cases'].items():
            tea = site_data['goods']['tea']
            for floor in ('1.0', str(frozen['selected_fatigue_floor'])):
                series = tea['by_fatigue_floor'][floor]
                native20 = series['first_native_20_month']
                below20 = series['first_cool_after_hot_month']
                cooling_result = date(below20)
                if below20 is None:
                    cooling_result = '从未达到 20' if native20 is None else '截至 1836-12 未记录降温（右删失）'
                controlled_rows.append(row([
                    site.capitalize(), floor, f"{tea['receipt_total']:.5g}", f"{tea['drive_total']:.5g}",
                    date(series['first_start_positive_drift_month']), date(native20), f"{series['peak_market_x']:.5g}",
                    cooling_result, f"{series['final_x']:.5g}", f"{series['final_fatigue']:.5g}",
                ]))
            cessation = tea.get('synthetic_cessation_control')
            if cessation:
                for floor, result in cessation['by_fatigue_floor'].items():
                    cessation_rows.append(row([
                        site.capitalize(), floor, date(cessation['inputs_removed_after_month']),
                        f"{cessation['initial_x']:.5g}", f"{cessation['initial_fatigue']:.5g}",
                        result['months_until_below_20'], result['months_until_below_6'],
                        f"{result['final_x']:.5g}", f"{result['final_fatigue']:.5g}",
                    ]))
        frozen_panel = (
            '<h3>固定输入复算</h3>'
            '<p>按前版实际顺序重放相同的回传剂量和地点驱动。每档只改变新增正疲劳的低热度倍数。'
            '该复算用于比较同输入反应，独立全程模拟仍会产生各自的路线与驱动。'
            '<a href="frozen_market_input_probe.json">复算机器记录</a></p>'
            +table(('市场', '低热度倍数', '固定回传总剂量', '固定驱动总剂量', '首次正初始速率', '首次原生 Mx≥20',
                    'Mx 峰值', '达20后降温', '终点 Mx', '终点疲劳'), controlled_rows)
        )
        if cessation_rows:
            frozen_panel += (
                '<h3>切断新输入的降温对照</h3>'
                '<p>两档从同一首次原生 Mx≥20 的复算快照出发，此后市场回传与地点驱动设为零。'
                '在首次跌破20前，两档的热度与疲劳完全一致。</p>'
                +table(('市场', '低热度倍数', '切断输入时的快照', '起始 Mx', '起始疲劳',
                        '跌破20所需月数', '跌破6所需月数', '终点 Mx', '终点疲劳'), cessation_rows)
            )
    fixed_vs_live = comparison.get('frozen_to_full', {})
    if fixed_vs_live:
        juxtaposition = []
        for name, pair in fixed_vs_live.items():
            juxtaposition.append(row([
                name, pair['first_native20_frozen']['date'], pair['first_native20_full']['date'],
                f"{pair['receipt_dose_frozen']:.5g}", f"{pair['receipt_dose_full']:.5g}",
                f"{pair['accepted_drive_frozen']:.5g}", f"{pair['accepted_drive_full']:.5g}",
            ]))
        frozen_panel += ('<h3>固定输入与独立全程结果</h3>'
                         +table(('市场', '复算达到 Mx≥20', '独立实测达到 Mx≥20',
                                 '复算回传剂量', '实测回传剂量', '复算驱动实收', '实测驱动实收'), juxtaposition))
    options = ''.join(f'<option value="{cell(name)}">{cell(name)}</option>' for name in cases)
    charts = ''.join(
        f'<h3>{title}</h3><canvas data-iberian-field="{key}" role="img" aria-label="{title}"></canvas>'
        for key, title in (
            ('native_x', '原生市场热度 Mx'), ('market_f', '市场疲劳 f'),
            ('accepted_drive', '每月地点驱动实收'), ('external_receipts', '每月商人市场回传实收'),
        )
    )
    return (
        '<section><h2>伊比利亚茶 · 独立全程实测</h2>'
        '<p>两个实测档各运行 6000 月，商人来源资格、回传、热地点数及供热均随传播变化。'
        '原生 Mx 指当月外来商人回传写入前的市场热度。虚线标记 x=6 和 x=20。地图为年度，'
        '本节曲线与日期使用月度观测。</p>'
        f'<label>市场 <select id="iberian-market">{options}</select></label>'
        f'<p><span style="color:#15724d">{cell(labels["low_heat_fatigue"])}</span> · '
        f'<span style="color:#af6337">{cell(labels["location_accumulation"])}</span></p>'
        '<p id="iberian-readout" style="position:sticky;top:0;padding:6px;background:#f3f3ee">移动光标查看月份、热地点数及实收。</p>'
        +charts
        +'<h3>回传、驱动与起热时间线</h3>'
        +table(('市场', '档位', '事件', '月份', '实收后 Mx', '原生 Mx', '市场疲劳', '热地点数', '地点驱动实收'), chronology)
        +'<h3>峰值之后的降温</h3>'
        '<p>右删失表示完整观测期间未记录到跌破阈值。运算记录止于 1836-12。</p>'
        +table(('市场', '档位', '原生 Mx<20', '原生 Mx<6', '热人口占比<50%'), cooling)
        +'<h3>市场疲劳逐步复核</h3>'
        '<p>热阶段计数仅包括该月所有子步都达到 x=20 的月份。逐步复算用各档实际月初状态。</p>'
        +table(('市场', '档位', '应用低热度系数的月数', '全子步 x≥20 的月数', '这些月份累积疲劳',
                '终点疲劳', '反应残差上限', '疲劳残差上限'), fatigue_checks)
        +'<h3>实测来路</h3>'
        '<p>同批多个来源只说明它们共同满足来源资格。实收按相同剂量的成功返回均分。</p>'
        +table(('市场', '档位', '来源市场 ID', '返回次数', '有效返回次数', '分配实收剂量',
                '首次接触', '末次接触', '路线记录'), route_rows)
        +frozen_panel+'</section><script>'+IBERIAN_TEA_JS+'</script>'
    )


def regional_merchant_network_effects(comparison, labels):
    def cell(value):
        return html.escape(str(value) if value is not None else '—')

    def row(values):
        return '<tr>'+''.join('<td>'+cell(value)+'</td>' for value in values)+'</tr>'

    def table(columns, rows):
        header = '<tr>'+''.join('<th scope="col">'+cell(value)+'</th>' for value in columns)+'</tr>'
        return '<table>'+header+''.join(rows)+'</table>'

    category_labels = {
        'no_eligible_route': '路线缺失',
        'route_present_source_never_qualified': '有路线但来源未获传播资格',
        'route_present_did_not_ignite': '有路线但未点热',
        'route_present_ignited': '有路线并累积点热',
    }
    cases = comparison['regional_tea_series']
    options = ''.join(f'<option value="{cell(name)}">{cell(name)}</option>' for name in cases)
    charts = ''.join(
        f'<h3>{title}</h3><canvas data-regional-field="{key}" role="img" aria-label="{title}"></canvas>'
        for key, title in (
            ('native_x', '原生市场热度 Mx'), ('market_f', '市场疲劳 f'),
            ('accepted_drive', '每月地点驱动实收'), ('external_receipts', '每月商人市场回传实收'),
        )
    )
    ng_rows = []
    for name, case in comparison['north_germany_tea'].items():
        for key in ('regional_merchant_network', 'low_heat_fatigue'):
            if key not in case['arms']:
                continue
            arm = case['arms'][key]
            ms = arm['milestones']
            s1698 = arm.get('snapshot_1698_01', {})
            ng_rows.append(row([
                name, case['market_id'], labels[key],
                ms['first_receipt'].get('date'), ms['first_x6'].get('date'),
                ms['first_native20'].get('date'), ms['first_half'].get('date'),
                f"{s1698.get('native_x', 0):.2f}", f"{s1698.get('market_x', 0):.2f}",
                s1698.get('hot_locations'), f"{arm['peak_market_x']:.2f}",
            ]))

    def route_rows(group_key):
        out = []
        for entry in comparison['route_audit'][group_key]:
            for key in ('regional_merchant_network', 'low_heat_fatigue'):
                if key not in entry['arms']:
                    continue
                a = entry['arms'][key]
                out.append(row([
                    f"{entry['source_name']} ({entry['source_id']}) → {entry['dest_name']} ({entry['dest_id']})",
                    entry['good'], labels[key], category_labels.get(a['category'], a['category']),
                    '; '.join(a.get('merchant_entities_summary', [])[:3]) or '无',
                    f"{a['structural_route_months']} / {a['eligible_contact_opportunity_months']}",
                    a['successful_returns'], f"{a['location_absorbed_x']:.2f} / {a['market_absorbed_x_split']:.2f}",
                    a['dest_milestones'].get('first_x6'), a['dest_milestones'].get('first_native20'),
                    a['dest_milestones'].get('first_half'),
                ]))
        return out

    fatigue_rows = []
    for name, case in comparison['north_germany_tea'].items():
        for key in ('regional_merchant_network', 'low_heat_fatigue'):
            checks = case['arms'].get(key, {}).get('fatigue_verification')
            if checks:
                fatigue_rows.append(row([
                    name, labels[key], checks['months_with_positive_increment_scaled_down'],
                    checks['months_all_substeps_at_or_above_x20'],
                    f"{checks['terminal_fatigue']:.5g}",
                    f"{checks['max_native_reaction_x_residual']:.3g}",
                    f"{checks['max_fatigue_residual']:.3g}",
                ]))

    route_cols = ('方向', '商品', '档位', '机制分类', '依据记录与商人(终点)', '结构月/可传月',
                  '成功笔数', '地点/市场实收x', '目的首次x≥6', '目的原生Mx≥20', '目的半人口热')
    return (
        '<section><h2>区域商人网络补全 · 北德与跨区路线审计</h2>'
        '<p>本轮保持既有单笔剂量（地点 1.30 / 市场 0.25）与机制不变，将观察者存档 O（prior_source_and_validation）中的外商网络'
        '按“活动市场中心归 R、原驻主权首都归 R、投影点主权门控、人口留存缩放、同市-商-点累加后与历史驻商取 max、左连续因果阶梯保持”映射到 R。'
        '<a href="audit_report.md">完整审计报告</a></p>'
        '<figure><img src="north_germany_tea_1698_comparison.png" alt="1698年北德意志茶地点与市场热度对照图" '
        'style="max-width:100%;height:auto;border:1px solid #ccd6d0;background:white">'
        '<figcaption>1698 年北德意志茶地点与市场热度对照（前版 vs 本轮）及吕贝克、科隆、纽伦堡逐月原生热度曲线。</figcaption></figure>'
        '<h3>北德重点市场茶时间线与 1698-01 快照</h3>'
        +table(('市场', 'ID', '档位', '首次回传实收', '首次 Mx≥6', '首次原生 Mx≥20', '首次半人口热',
                '1698-01 原生Mx', '1698-01 实收后Mx', '1698-01 热地点', '全期峰值 Mx'), ng_rows)
        +'<h3>北德四方向茶路线审计（吕贝克↔科隆、吕贝克↔纽伦堡）</h3>'
        '<p>严格区分“路线缺失”“有路线但来源未获资格”“有路线但未点热”“有路线并累积点热”。注：不来梅在 O 属科隆而在 R 1338 固定划分属吕贝克，因此不来梅人在吕贝克为同市场内部活动，吕贝克→科隆由弗里斯兰（格罗宁根）正向与吕贝克汉萨驻科隆反向承担。</p>'
        +table(route_cols, route_rows('north_germany'))
        +'<h3>非德意志跨区泛化对照（波罗的海与地中海）</h3>'
        +table(route_cols, route_rows('other_regions'))
        +'<h3>北德市场疲劳逐步复核</h3>'
        +table(('市场', '档位', '低热度降速月数', '全子步≥20月数', '终点疲劳', '反应残差上限', '疲劳残差上限'), fatigue_rows)
        +f'<h3>区域市场逐月曲线</h3><label>市场 <select id="regional-market">{options}</select></label>'
        f'<p><span style="color:#15724d">{cell(labels["regional_merchant_network"])}</span> · '
        f'<span style="color:#af6337">{cell(labels["low_heat_fatigue"])}</span></p>'
        '<p id="regional-readout" style="position:sticky;top:0;padding:6px;background:#f3f3ee">移动光标查看月份、热地点数及实收。</p>'
        +charts+'</section><script>'+REGIONAL_NETWORK_JS+'</script>'
    )


PREEMPTION_SERIES_JS = r'''
(() => {
    const picker = document.getElementById('preemption-market');
    const charts = [...document.querySelectorAll('[data-preemption-field]')];
    const hover = document.getElementById('preemption-readout');
    const current = picker.dataset.current;
    const colors = {[current]: '#15724d', [picker.dataset.parent]: '#af6337'};
    const specs = {
        tea_native_mx: {cap: 100, guides: [6, 20], title: '茶原生市场热度 Mx'},
        coffee_native_mx: {cap: 100, guides: [20], title: '咖啡原生市场热度 Mx'},
        tea_hot_share: {cap: 100, guides: [20, 45, 70], title: '市场茶热人口占比(%)'},
        tea_market_f: {cap: 0.35, guides: [0.06, 0.25], title: '市场茶疲劳 f'},
    };
    let data, plotted;
    const date = t => (1337 + Math.floor(t / 12)) + '-' + String(t % 12 + 1).padStart(2, '0');
    function draw() {
        if (!data) return;
        plotted = Object.entries(data[picker.value]).filter(([key, arm]) => colors[key] && arm.months.length);
        charts.forEach(canvas => {
            const field = canvas.dataset.preemptionField;
            const spec = specs[field];
            const ctx = canvas.getContext('2d');
            const scale = window.devicePixelRatio || 1;
            const w = canvas.clientWidth, h = canvas.clientHeight;
            canvas.width = w * scale;
            canvas.height = h * scale;
            ctx.setTransform(scale, 0, 0, scale, 0, 0);
            const [left, right, top, bottom] = [44, w - 14, 12, h - 26];
            const limit = Math.max(spec.cap ?? .001, ...plotted.flatMap(([, arm]) => arm[field]));
            const x = month => left + month / 5999 * (right - left);
            const y = value => bottom - value / limit * (bottom - top);
            ctx.fillStyle = '#405f54';
            ctx.font = '12px system-ui';
            ctx.textAlign = 'right';
            for (let i = 0; i <= 4; i++) {
                const level = limit * i / 4;
                ctx.strokeStyle = '#dce5e0';
                ctx.beginPath();
                ctx.moveTo(left, y(level));
                ctx.lineTo(right, y(level));
                ctx.stroke();
                ctx.fillText(Number(level.toPrecision(3)).toString(), left - 5, y(level) + 4);
            }
            ctx.textAlign = 'center';
            for (let year = 1400; year <= 1800; year += w < 540 ? 100 : 50)
                ctx.fillText(String(year), x((year - 1337) * 12), bottom + 16);
            for (const level of spec.guides ?? []) {
                ctx.strokeStyle = '#90a099';
                ctx.setLineDash([5, 4]);
                ctx.beginPath();
                ctx.moveTo(left, y(level));
                ctx.lineTo(right, y(level));
                ctx.stroke();
                ctx.setLineDash([]);
            }
            for (const [key, arm] of plotted) {
                ctx.strokeStyle = colors[key];
                ctx.lineWidth = 1.4;
                ctx.beginPath();
                let started = false;
                arm[field].forEach((v, i) => {
                    if (!Number.isFinite(v)) {
                        started = false;
                    } else if (started) {
                        ctx.lineTo(x(arm.months[i]), y(v));
                    } else {
                        ctx.moveTo(x(arm.months[i]), y(v));
                        started = true;
                    }
                });
                ctx.stroke();
            }
        });
    }
    charts.forEach(canvas => canvas.addEventListener('pointermove', e => {
        if (!plotted?.length) return;
        const box = canvas.getBoundingClientRect();
        const t = Math.round(Math.max(0, Math.min(1, (e.clientX - box.left - 44) / (box.width - 58))) * 5999);
        const columns = [['tea_native_mx', '茶 Mx'], ['coffee_native_mx', '咖啡 Mx'],
                         ['tea_hot_share', '茶≥20人口%'], ['tea_market_f', '茶市场疲劳f']];
        hover.textContent = date(t) + ' · ' + plotted.map(([key, arm]) => {
            const i = arm.months.indexOf(t);
            return (key === current ? '本轮' : '前版') + ' ' + columns.map(([field, label]) => {
                const value = arm[field][i];
                return label + ' ' + (Number.isFinite(value) ? String(Number(value.toPrecision(4))) : '—');
            }).join(' / ');
        }).join('；');
    }));
    picker.addEventListener('change', draw);
    window.addEventListener('resize', draw);
    (async () => {
        const response = await fetch('preemption_series.json.gz', {cache: 'no-store'});
        if (!response.ok) throw Error(response.status);
        data = await new Response(response.body.pipeThrough(new DecompressionStream('gzip'))).json();
        draw();
    })().catch(error => { hover.textContent = '竞争对比曲线载入失败：' + error.message; });
})();
'''


def capacity_ceiling_preemption_effects(comparison, labels, *, current='capacity_ceiling_preemption',
                                        parent='regional_merchant_network'):
    def cell(value):
        return html.escape(str(value) if value is not None else '—')

    def row(values):
        return '<tr>'+''.join('<td>'+cell(value)+'</td>' for value in values)+'</tr>'

    def table(columns, rows):
        header = '<tr>'+''.join('<th scope="col">'+cell(value)+'</th>' for value in columns)+'</tr>'
        return '<table>'+header+''.join(rows)+'</table>'

    cases = comparison['preemption_series']
    options = ''.join(f'<option value="{cell(name)}">{cell(name)}</option>' for name in cases)
    charts = ''.join(
        f'<h3>{title}</h3><canvas data-preemption-field="{key}" role="img" aria-label="{title}"></canvas>'
        for key, title in (
            ('tea_native_mx', '茶原生市场热度 Mx'),
            ('coffee_native_mx', '咖啡原生市场热度 Mx'),
            ('tea_hot_share', '市场内茶达标(>=20)人口占比 %'),
            ('tea_market_f', '市场茶疲劳 f'),
        )
    )
    reg_rows = []
    for name, case in comparison['region_cases'].items():
        for key in (current, parent, 'reference2'):
            if key not in case['arms']:
                continue
            a = case['arms'][key]
            reg_rows.append(row([
                name, labels[key],
                a.get('first_pos_date'), a.get('first_20_date'),
                a.get('first_45_date'), a.get('first_70_date'),
                f"{a.get('peak_x', 0):.2f} ({a.get('peak_date') or '—'})",
                f"{a.get('x_1676', 0):.2f}", f"{a.get('x_1740', 0):.2f}", f"{a.get('x_1780', 0):.2f}",
            ]))
    title = '容量上限竞争 K(B) + 退潮习惯底色 · 关键区域对照'
    description = ('本轮将竞争负载用于压缩上支容量 K(B)，单习惯底色 B≤0.56 时沿用单商品动力学。'
                   '对手保留疲劳提供可与葡萄酒叠加的习惯底色。受抑阶段 2 的地点与市场降低疲劳累积。')
    caption = '英格兰、法兰西、安纳托利亚、伊朗及北德意志茶热度演化对照（区域商人网络前版与本轮容量上限竞争）。'
    if current == 'preemption_hysteresis':
        title = '方案 A · 本地习惯与国家先占滞回'
        description = ('曾达到阶段 3 的地点才保留习惯底色。国家人口加权均值达到 20 获取先占锁，跌破 18 释放。'
                       '活跃竞争与习惯底色影响容量，接触概率与阈值下阻尼只读取葡萄酒和封顶的活跃竞争。'
                       '地区首达来自无掩码年帧，逐月市场曲线来自两次实际运行。')
        caption = '上排为英格兰和法兰西地点的年度人口加权中位热度，下排为伦敦和巴黎的逐月原生市场热度及茶覆盖。'
    return (
        f'<section><h2>{title}</h2>'
        f'<p>{description}'
        ' <a href="audit_report.md">完整审计报告</a></p>'
        '<figure><img src="england_france_tea_comparison.png" alt="茶传播轨迹对照图" '
        'style="max-width:100%;height:auto;border:1px solid #ccd6d0;background:white">'
        f'<figcaption>{caption}</figcaption></figure>'
        '<h3>关键区域与风尚/痴迷/负约束轨迹（茶）</h3>'
        +table(('区域', '档位', '首次正值', '首次 x>=20', '首次 x>=45', '首次 x>=70', '全期峰值', '1676', '1740', '1780'), reg_rows)
        +f'<h3>关键市场逐月对比曲线</h3><label>市场 <select id="preemption-market" data-current="{cell(current)}" data-parent="{cell(parent)}">{options}</select></label>'
        f'<p><span style="color:#15724d">{cell(labels[current])}</span> · '
        f'<span style="color:#af6337">{cell(labels[parent])}</span></p>'
        '<p id="preemption-readout" style="position:sticky;top:0;padding:6px;background:#f3f3ee">移动光标查看精确月份、双商品 Mx 与人口覆盖。</p>'
        +charts+'</section><script>'+PREEMPTION_SERIES_JS+'</script>'
    )


def sovereign_promotion(result, score):
    k2 = next(row for row in result['K'] if row['id'] == 'K2')
    assert score['negative_violations'] == len(result['violations'])
    assert score['cumulative_2tol'] / 24 == result['fit_within_2tol']
    assert score['K2_status'] == k2['status']
    checks = dict(zero_negative_violations=len(result['violations']) == 0,
                  at_least_16_cumulative_2tol=result['fit_within_2tol'] >= 16 / 24,
                  K2_passes=k2['status'] == 'pass' and k2['pass'] is True)
    return dict(eligible=all(checks.values()), checks=checks)


def intercontinental_enclave_promotion(result, score):
    k2 = next(row for row in result['K'] if row['id'] == 'K2')
    assert score['negative_violations'] == len(result['violations'])
    assert score['strict'] / 24 == result['fit_within_tol']
    assert score['cumulative_2tol'] / 24 == result['fit_within_2tol']
    assert score['K2_status'] == k2['status']
    checks = dict(
        zero_negative_violations=score['negative_violations'] == 0,
        at_least_11_strict=score['strict'] >= 11,
        at_least_18_cumulative_2tol=score['cumulative_2tol'] >= 18,
        K2_passes=(k2['status'] == 'pass' and k2['pass'] is True
                   and all(case['status'] != 'fail' for case in k2['cases'])),
    )
    return dict(eligible=all(checks.values()), checks=checks)


def publish(run, docs, slug, mechanism_override=None):
    from .epsilon_experiment import (
        DOMESTIC_RELAY_FIXED, DOMESTIC_RELAY_PROTOCOL, SOVEREIGN_CAPITAL_RELAY_FIXED, SOVEREIGN_CAPITAL_RELAY_PROTOCOL,
        INTERCONTINENTAL_ENCLAVE_RELAY_FIXED, INTERCONTINENTAL_ENCLAVE_RELAY_PROTOCOL,
    )

    manifest=read(run/'run_started.json');done=read(run/'completed.json');cfg=manifest['config'];gain=cfg['fixed']['merchant_market_receipt_gain'];version=sha(run/'result.json')[:16]+'-'+slug
    fixed = cfg['fixed']
    accumulation = fixed.get('merchant_market_live_source', False)
    assert done['months']==6000 and done['service_complete'] and fixed['merchant_market_wake'] is False
    assert done['manifest'] == manifest
    assert sha(run/'source_bundle.json') == manifest['source_bundle_sha256']
    assert read(docs/'config.json') == cfg
    protocol = read(docs/'protocol.json')
    assert sha(docs/'config.json') == protocol['config_sha256']
    retention = protocol['version'] == 'merchant-market-retention/1'
    location_accumulation = protocol['version'] == 'merchant-location-accumulation/1'
    low_heat_fatigue = protocol['version'] == 'market-low-heat-fatigue/1'
    regional_merchant_network = protocol['version'] == 'regional-merchant-network/1'
    capacity_ceiling_preemption = protocol['version'] == 'capacity-ceiling-preemption/1'
    preemption_hysteresis = protocol['version'] == 'preemption-hysteresis/1'
    domestic_relay = protocol['version'] == DOMESTIC_RELAY_PROTOCOL
    sovereign_relay = protocol['version'] == SOVEREIGN_CAPITAL_RELAY_PROTOCOL
    intercontinental_relay = protocol['version'] == INTERCONTINENTAL_ENCLAVE_RELAY_PROTOCOL
    assert domestic_relay == (slug == 'domestic_market_relay')
    assert sovereign_relay == (slug == 'sovereign_capital_relay')
    assert intercontinental_relay == (slug == 'intercontinental_enclave_relay')
    capital_relay = sovereign_relay or intercontinental_relay
    ownership_relay = domestic_relay or capital_relay
    capital_plan = '方案 B2.1' if intercontinental_relay else '方案 B2'
    bound_inventory = preemption_hysteresis or ownership_relay
    capacity_comparison = capacity_ceiling_preemption or preemption_hysteresis
    comparison = read(docs/'comparison.json')
    if ownership_relay:
        latest_key = slug
        previous_key = 'preemption_hysteresis'
    elif preemption_hysteresis:
        latest_key = 'preemption_hysteresis'
    elif capacity_ceiling_preemption:
        latest_key = 'capacity_ceiling_preemption'
    elif regional_merchant_network:
        latest_key = 'regional_merchant_network'
    elif low_heat_fatigue:
        latest_key = 'low_heat_fatigue'
    elif location_accumulation:
        latest_key = 'location_accumulation'
    elif retention:
        latest_key = 'retention'
    else:
        latest_key = 'accumulation' if accumulation else next(iter(comparison['scores']))
    result = read(run/'result.json')
    assert result['end_month'] == 6000 and result['fit_only']
    if accumulation:
        from .experiment import code_hash
        assert code_hash() == manifest['runtime_hash']
        assert protocol['runtime_hash'] == manifest['runtime_hash']
        assert protocol['change'] == manifest['change']
        assert cfg.get('disabled_rules', []) == ([] if ownership_relay else ['ownership'])
        assert result['world_kind'] == 'R' and result['mode'] == 'S' and result['seed'] == 0
        parent = ROOT/protocol['parent_run']
        parent_manifest = read(parent/'run_started.json')
        for name, digest in protocol['parent_files'].items():
            assert sha(parent/name) == digest, name
        best = read(EXP/'best_reference2.json')
        for key, expected in (('config_file', 'config_sha256'), ('reference_record','reference_record_sha256')):
            assert sha(EXP/best[key]) == best[expected], key
        for name, expected in (('result.json', 'result_sha256'), ('source_bundle.json','source_bundle_sha256')):
            assert sha(ROOT/best['run']/name) == best[expected], name
        for key in ('saved_world_inputs', 'graph_hash', 'profile_sha256', 'seed', 'months'):
            assert manifest[key] == parent_manifest[key], key
        if regional_merchant_network:
            assert manifest['world_hash'] == protocol['world_hash']
            assert parent_manifest['world_hash'] == protocol['source_world_hash']
        else:
            assert manifest['world_hash'] == parent_manifest['world_hash']
        for name, digest in manifest['saved_world_inputs'].items():
            assert sha(run/'inputs/registered_world'/name) == digest, name
        assert manifest['candidate_protocol_sha256'] == sha(docs/'protocol.json')
        evidence = comparison['producers'][latest_key]
        for key in ('runtime_hash', 'config', 'source_bundle_sha256'):
            assert evidence[key] == manifest[key], key
        assert evidence['result_sha256'] == sha(run/'result.json')
    if retention:
        assert accumulation and fixed['market_natural_cooling_scale'] == .2
        chronology = comparison['tea_lisbon_chronology']['retention']
        absorption = chronology['first_absorbed']
        native_milestone = chronology['first_native20']
        reaction = chronology['first_positive_reaction']['month']
        if not (absorption['month'] is not None and native_milestone['month'] is not None
                and reaction is not None and absorption['month'] <= reaction <= native_milestone['month']
                and native_milestone['credited_returns_through'] > 0):
            raise ValueError('Publication requires recorded Lisbon tea absorption, positive native reaction and Mx >= 20')
    if location_accumulation:
        assert accumulation and fixed['merchant_market_pulse'] == .25
        assert fixed['market_natural_cooling_scale'] == .2
        location_pulse = fixed['merchant_location_pulse']
        assert location_pulse > 0
        location_cases = comparison['location_chronology']
        location_series = comparison['location_series']
        assert location_cases and location_cases.keys() == location_series.keys()
        for key, case in location_cases.items():
            assert set(case['arms']) == set(location_series[key])
        audit = comparison['first_location_receipt_audit'][latest_key]
        for good in GOODS:
            summary = audit[good]
            if not (summary['first_receipt_effectively_zero'] > 0
                    and summary['first_zero_receipt_crossed_x6'] == 0
                    and summary['first_zero_receipt_crossed_x20'] == 0):
                raise ValueError(f'Publication requires positive subthreshold merchant location receipts from zero for {good}')
        if not any(case['arms'][latest_key]['center']['full_run_positive_direct_receipts'] > 1
                   for case in location_cases.values()):
            raise ValueError('Publication requires repeated positive merchant location absorption')
    if low_heat_fatigue:
        assert accumulation and fixed['merchant_market_pulse'] == .25
        assert fixed['market_natural_cooling_scale'] == .2 and fixed['merchant_location_pulse'] == 1.3
        fatigue_floor = fixed['market_low_heat_fatigue_floor']
        assert protocol['change'] == {'fixed.market_low_heat_fatigue_floor': [None, fatigue_floor]}
        assert comparison['iberian_tea'].keys() == comparison['iberian_tea_series'].keys()
        assert set(comparison['iberian_tea']) == {'Lisbon', 'Sevilla', 'Burgos'}
        for case in comparison['iberian_tea'].values():
            for key in (latest_key, 'location_accumulation'):
                assert case['arms'][key]['fatigue_verification']['verified'], case['name']
        if comparison.get('frozen_input_probe'):
            probe = docs/'frozen_market_input_probe.json'
            assert read(probe) == comparison['frozen_input_probe']
        for market in comparison['iberian_tea_series'].values():
            for key in (latest_key, 'location_accumulation'):
                assert market[key]['months'] == list(range(6000))
    if regional_merchant_network:
        assert accumulation and fixed['merchant_market_pulse'] == .25
        assert fixed['market_natural_cooling_scale'] == .2 and fixed['merchant_location_pulse'] == 1.3
        assert fixed['market_low_heat_fatigue_floor'] == .25
        assert comparison['route_audit']['north_germany'] and comparison['route_audit']['other_regions']
        for name, case in comparison['north_germany_tea'].items():
            for key in (latest_key, 'low_heat_fatigue'):
                assert case['arms'][key]['fatigue_verification']['verified'], name
        for market in comparison['regional_tea_series'].values():
            for key in (latest_key, 'low_heat_fatigue'):
                assert market[key]['months'] == list(range(6000))
    if capacity_comparison:
        assert accumulation and fixed['preemption_mode'] == ('capacity_hysteresis' if preemption_hysteresis else 'capacity_ceiling')
        previous_key = 'capacity_ceiling_preemption' if preemption_hysteresis else 'regional_merchant_network'
        assert comparison['region_cases'] and comparison['preemption_series']
        for market in comparison['preemption_series'].values():
            for key in (latest_key, previous_key):
                assert market[key]['months'] == list(range(6000))
    if bound_inventory:
        assert slug == latest_key
        assert manifest['source_runtime_hash'] == parent_manifest['runtime_hash'] == protocol['source_runtime_hash']
        assert manifest['comparison_run'] == protocol['comparison_run'] == protocol['parent_run']
        assert comparison['producers'][previous_key]['result_sha256'] == sha(parent/'result.json')
        assert comparison['producers']['reference2']['result_sha256'] == best['result_sha256']
        assert len(comparison['holdout_annual']) == 9
        archive = docs/'web_publication/promotion_before'
        if domestic_relay and read(EXP/'current_published_run.json')['run'] != run.relative_to(ROOT).as_posix():
            for source in (*(EXP/name for name in SELECTORS), REPLAY/'index.html'):
                assert sha(source) == sha(archive/source.name), source
    if ownership_relay:
        relay_fixed = {
            DOMESTIC_RELAY_PROTOCOL: DOMESTIC_RELAY_FIXED,
            SOVEREIGN_CAPITAL_RELAY_PROTOCOL: SOVEREIGN_CAPITAL_RELAY_FIXED,
            INTERCONTINENTAL_ENCLAVE_RELAY_PROTOCOL: INTERCONTINENTAL_ENCLAVE_RELAY_FIXED,
        }[protocol['version']]
        assert all(fixed[key] == value for key, value in relay_fixed.items())
        execution = read(run/'merchant_execution.json')
        assert execution['service_complete'] and execution['actual_disabled_rules'] == []
        assert comparison['ownership'][latest_key]['location_calls'] == execution['ownership_calls']
        if domestic_relay:
            assert execution['ownership_calls'] > 0
        assert comparison['core_chart_sha256'] == sha(docs/'core_regions_comparison.png')
    if capital_relay:
        gate = intercontinental_enclave_promotion if intercontinental_relay else sovereign_promotion
        promotion = gate(result, comparison['scores'][latest_key])
        assert promotion == comparison['promotion']
        plan_b = comparison['producers']['domestic_market_relay']
        assert plan_b['result_sha256'] == sha(ROOT/plan_b['run']/'result.json')
        if intercontinental_relay:
            plan_b2 = comparison['producers']['sovereign_capital_relay']
            assert plan_b2['result_sha256'] == sha(ROOT/plan_b2['run']/'result.json')
        plan_a_backup = EXP/'domestic_market_relay_20261121/web_publication/promotion_before'
        restored = {name: (plan_a_backup/name).read_bytes() for name in (*SELECTORS, 'index.html')}
        working_a = json.loads(restored['current_working_baseline.json'])
        assert working_a['run'] == protocol['parent_run']
        assert working_a['runtime_hash'] == parent_manifest['runtime_hash']
        assert working_a['result_sha256'] == sha(parent/'result.json')
        assert working_a['config_sha256'] == hashlib.sha256(restored['current_working_config.json']).hexdigest()
        assert json.loads(restored['current_working_config.json']) == parent_manifest['config']
        assert json.loads(restored['current_published_run.json'])['run'] == working_a['run']
    target = REPLAY/slug
    replay_config = target/'config.json'
    preserve_replay_config = intercontinental_relay and replay_config.exists()
    if preserve_replay_config:
        assert sha(replay_config) == protocol['config_sha256'], replay_config
    target.mkdir(exist_ok=True);receipt_dir=docs/'web_publication';receipt_dir.mkdir(exist_ok=True)
    if (target/'experiment_index.json').exists():assert read(target/'experiment_index.json')['result_sha256']==sha(run/'result.json')
    for src,name in [(REPLAY/'index.html','previous_root_index.html'),(EXP/'current_published_run.json','previous_current_published_run.json')]:
        if not (receipt_dir/name).exists():shutil.copyfile(src,receipt_dir/name)
    archive = receipt_dir/'promotion_before'
    if accumulation:
        archive.mkdir(exist_ok=True)
        for name in SELECTORS:
            destination = archive/name
            if not destination.exists():
                shutil.copyfile(EXP/name, destination)
        root_backup = archive/('index.html' if bound_inventory else 'replay_root_index.html')
        if not root_backup.exists():
            shutil.copyfile(REPLAY/'index.html', root_backup)
        config_path = archive/'current_working_config.json'
        assert sha(config_path) == read(archive/'current_working_baseline.json')['config_sha256']
        if (intercontinental_relay
                and read(archive/'current_working_baseline.json')['run'] == protocol['parent_run']
                and read(archive/'current_published_run.json')['run'] == protocol['parent_run']
                and read(config_path) == parent_manifest['config']
                and b'preemption_hysteresis/' in root_backup.read_bytes()):
            restored = {name: (archive/name).read_bytes() for name in restored}
    old=REPLAY/'merchant_market_gain1';old_run=ROOT/'tmp/merchant_market_full_20261117'
    assert sha(run/'inputs/graph/eu5_1337.json')==sha(old_run/'inputs/graph/eu5_1337.json')
    static=json.loads(gzip.decompress((old/'map.json.gz').read_bytes()));static.update(run=run.relative_to(ROOT).as_posix(),result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),config=cfg,cache_version=version,runtime_hash=manifest['runtime_hash'],world_hash=manifest['world_hash'],graph_hash=manifest['graph_hash'])
    gzwrite(target/'map.json.gz',static)
    marker=read(old/'marker_hover.json');tradition=read(run/'tradition_metadata.json');assert marker['market_names']==tradition['market_names'];marker.update(first_marker=tradition['first_marker'],run=run.relative_to(ROOT).as_posix(),result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),cache_version=version,semantics='Actual latest run marker latch; original world node-market index, same graph/world inputs. A marker is not half-population heat.');write(target/'marker_hover.json',marker)
    goods={}
    for good in ('coffee','tea','tobacco'):
        source=run/('annual_'+good+'.json.gz');d=json.loads(gzip.decompress(source.read_bytes()));assert d['nodes']==20893 and not d['masked_nodes'] and len(d['frames'])==501;shutil.copyfile(source,target/(good+'.json.gz'));goods[good]=dict(frames=501,nodes=20893,masked=0,sha256=sha(source));assert sha(target/(good+'.json.gz'))==sha(source)
    if bound_inventory:
        inventory = read(docs/'benchmarks.json')
        for key, value in comparison['benchmark_inventory'].items():
            assert inventory[key] == value, key
        assert inventory['producers'] == comparison['producers']
        for name in ('benchmarks.json', 'benchmarks.md', 'benchmarks.html'):
            shutil.copyfile(docs/name, target/name)
    else:
        original_read=benchmark.read
        def bound_read(p):
            if p.parent==ROOT/'tools/obsession_sim' and p.name in ('regional_targets.json','acceptance_spec.json'):return read(run/'inputs/registered_world'/p.name)
            return original_read(p)
        benchmark.read=bound_read
        try:inventory=benchmark.write_benchmarks(run,ROOT/read(docs/'protocol.json')['parent_run'],docs,target)
        finally:benchmark.read=original_read
    benchmark_label = '逐次小剂量回传' if accumulation else (
        '供热慢展开 H上限每月'+str(fixed['market_heat_rise_per_month'])+'热度点'
        if fixed.get('market_heat_rise_per_month', 0.) else
        '持续市场带热 rate '+str(fixed['market_heat_level_rate'])
        if fixed.get('market_positive_output') == 'heat_level' else 'gain '+str(gain))
    if retention:
        benchmark_label = '市场自然冷却系数 0.2'
    if location_accumulation:
        benchmark_label = '商人地点逐次回传'
    if low_heat_fatigue:
        benchmark_label = '市场低热度疲劳'
    if regional_merchant_network:
        benchmark_label = '区域商人网络补全'
    if capacity_ceiling_preemption:
        benchmark_label = mechanism_override or '容量上限竞争与习惯底色'
    for folder in (() if bound_inventory else (docs, target)):
        path = folder/'benchmarks.html'
        text = path.read_text(encoding='utf-8').replace(
            '<h1>本轮完整benchmark逐条成绩</h1>', f'<h1>最新 {benchmark_label}：完整35＋8＋7</h1>')
        if folder == target:
            text = text.replace('<a href="./">返回动画</a>',
                                '<a href="./">最新地图动画</a> · <a href="market_effects.html">机制对照</a>'
                                ' · <a href="../reference_2/">参考2</a> · <a href="result.json">原始实测数据与 K 明细</a>')
        else:
            text = text.replace('<a href="./">返回动画</a>',
                                f'<a href="http://127.0.0.1:8778/{slug}/">最新地图动画</a>')
        path.write_text(text, encoding='utf-8')
    template=(old/'index.html').read_text(encoding='utf-8');old_version=read(old/'marker_hover.json')['cache_version'];page=template.replace(old_version,version).replace('当前商人强增强实验','最新商人回传 gain '+str(gain))
    sustained=cfg['fixed'].get('market_positive_output')=='heat_level'
    mechanism=(f"持续市场带热 · rate={cfg['fixed']['market_heat_level_rate']:g}" if sustained else f'商人回传 gain {gain:g}')
    rise=float(cfg['fixed'].get('market_heat_rise_per_month',0.));cap=cfg['fixed']['market_time_scale']*cfg['fixed']['endogenous_time_scale']*cfg['fixed'].get('market_heat_level_rate',.6)
    if rise:mechanism=f'供热慢展开 H≤+{rise:g}/月 · 成熟供热≤{cap:g}/日历月'
    pulse = fixed.get('merchant_market_pulse', 0.)
    params = (f"ownership {'关闭' if 'ownership' in cfg.get('disabled_rules', []) else '开启'}；"
              f"市场每笔回传剂量 {pulse:g}；receipt_gain={gain:g}；全市场唤醒关闭；"
              f"本地 s={fixed['endogenous_time_scale']:g} / J={fixed['any_hot_J']:g}")
    stats = comparison['scores'][latest_key]
    assert stats['arrived'] == inventory['totals']['reached']
    assert stats['strict'] == inventory['totals']['within_tol']
    assert stats['cumulative_2tol'] == inventory['totals']['within_2tol']
    summary='；'.join(c['name']+' 半人口热 '+(c[latest_key]['first_population_half20_date'] or '未达') for c in comparison['market_cases'])
    result_text=f"本轮{stats['arrived']}/24到达，{stats['strict']}严格、{stats['cumulative_2tol']}累计2tol。"+summary+'。未达不等于延迟。'
    if not sustained:params+='；native gain=.16'
    if sustained:
        params+='；旧正增量系数.16仅保留配置，本模式不使用'
        params+=f"；持续正项={cfg['fixed']['market_time_scale']*cfg['fixed']['endogenous_time_scale']:g}×{cfg['fixed']['market_heat_level_rate']:g}×smoothstep(clamp((native Mx−20)/80))；原负冷却独立保留，不叠加正导数"
    if rise:
        params=f'ownership off；pulse28 / 商人一次性gain={gain:g} / wake关闭；本地s=.8 / J=.1517；供热展开上限每日历月{rise:g}热度点，成熟供热上限仍{cap:g}/日历月。市场时钟={cfg["fixed"]["market_time_scale"]*cfg["fixed"]["endogenous_time_scale"]:g}，rate={cfg["fixed"]["market_heat_level_rate"]:g}仅为成熟输出补偿；H=min(native Mx,previous H+{rise:g})，I+由H计算，原负冷却仍按真实Mx。约20年指短校准实测return→half，不是硬等待或所有真实市场保证。'
    if accumulation:
        assert not rise
        theta = fixed['theta']
        base_excitation = 100 * fixed['local_excitable_T']
        mechanism = '逐次累积商人回传'
        params += (f'；同月独立回传累加；基础自激阈值 {base_excitation:g}；'
                   f'市场原生热度达到 {theta:g} 或有开局原生习俗时可以作为商人回传来源；'
                   f'I+ 直接由原生热度计算，成熟上限 {cap:g}/月；独立负冷却与疲劳保留')
        if retention:
            mechanism = '市场自然冷却系数 0.2'
            params += '；仅市场自激方程的负三次项系数由 0.5 降至 0.2'
        if location_accumulation:
            mechanism = '商人地点逐次回传'
            params += f'；商人地点每次回传 {location_pulse:g}；市场自然冷却系数 0.2'
        if low_heat_fatigue:
            mechanism = '市场低热度疲劳'
            params += (f'；商人地点回传 {fixed["merchant_location_pulse"]:g}；市场自然冷却系数 0.2；'
                       f'市场新增正疲劳在 x≤6 时乘 {fatigue_floor:g}，x=6 至20平滑恢复，x≥20 时系数为1')
        if regional_merchant_network:
            mechanism = '区域商人网络补全'
            params += (f'；商人地点回传 {fixed["merchant_location_pulse"]:g}；市场自然冷却系数 0.2；'
                       f'市场新增正疲劳在 x≤6 时乘 {fixed["market_low_heat_fatigue_floor"]:g}；'
                       'R 模式外商网络合并历史驻商清单与观察者存档 O（同市-商-点取 max、投影点主权门控、人口留存缩放）')
        if capacity_comparison:
            default_mechanism = '方案 A · 主流先占滞回' if preemption_hysteresis else '容量上限竞争与习惯底色'
            mechanism = mechanism_override or default_mechanism
            params += (f'；容量上限竞争 preemption_mode={fixed["preemption_mode"]} '
                       f'(k_min={fixed["preemption_k_min"]:g}, b_mid={fixed["preemption_b_mid"]:g}, p={fixed["preemption_power"]:g}, '
                       f'b_sub_cap={fixed["preemption_subthreshold_cap"]:g}, f_ref={fixed["habit_fatigue_ref"]:g}, '
                       f'cap_f_floor={fixed["capacity_fatigue_floor"]:g}, mkt_st3_floor={fixed["market_stage3_fatigue_floor"]:g})')
        if preemption_hysteresis:
            params += (f'。国家先占在 {fixed["incumbency_acquire_threshold"]:g} 获取，跌破 {fixed["incumbency_release_threshold"]:g} 释放。'
                       f'本地习惯准入 x≥{fixed["habit_stage3_threshold"]:g}。活跃竞争阻尼上限 {fixed["preemption_active_sub_cap"]:g}')
        page = page.replace('来源标记', '历史标记').replace(' · market ', ' · 1337市场 ')
    if domestic_relay:
        mechanism = mechanism_override or '方案 B · 帝国内部与殖民主权跨市场回流'
        ownership_label = (f'ownership 开启（domestic_market_relay 低剂量跨市场回流：'
                           f'地点 {fixed["ownership_location_pulse"]:g} / 市场 {fixed["ownership_market_pulse"]:g}）')
        params = params.replace('ownership 开启', ownership_label, 1)
        params += (f'；受辖殖民中心向内权重 {fixed["ownership_colonial_inbound_scale"]:g}；'
                   f'热首都向海外属地权重 {fixed["ownership_enclave_outbound_scale"]:g}；'
                   '父版本的主流先占滞回保留')
    if capital_relay:
        mechanism = mechanism_override or (
            '方案 B2.1 · 洲际海外属地回流' if intercontinental_relay else '方案 B2 · 首都与海外属地回流')
        params += (f'；主权地点剂量 {fixed["ownership_location_pulse"]:g}；'
                   f'首都向内的陆连与殖民权重 {fixed["ownership_land_inbound_scale"]:g} / '
                   f'{fixed["ownership_colonial_inbound_scale"]:g}，市场剂量 0；'
                   f'首都与主市场均达实时阈值后向海外属地投递，次月市场剂量 {fixed["ownership_enclave_market_pulse"]:g}')
        if intercontinental_relay:
            params += '；仅跨洲、非陆连属地可接收向外投递，地点 x 达 20 后只回传市场'
    page=re.sub(r'<title>.*?</title>','<title>最新实测：'+mechanism+'</title>',page,count=1)
    if comparison.get('arrival_delay_summary'):
        dates = []
        for row in comparison['arrival_delay_summary']:
            first = row['first_absorbed_date'] or '无实际回传'
            half = row['first_half_date'] or '未达'
            elapsed = row['delay_years']
            duration = f'（{elapsed:.2f}年）' if elapsed is not None else ''
            dates.append(f"{row['name']} {first} → {half}{duration}")
        result_text = (
            f"本轮{stats['arrived']}/24到达，{stats['strict']}严格、{stats['cumulative_2tol']}累计2tol。"
            '咖啡首次实际市场吸收与半人口热：' + '；'.join(dates) + '。')
    if retention:
        result_text += ' Lisbon 茶首次回传 ' + absorption['date'] + '，原生 Mx≥20 ' + native_milestone['date'] + '。'
    if location_accumulation:
        result_text += '对照页列出目的地、陆邻两环及市场原生热度的同期月度记录。'
    if low_heat_fatigue:
        result_text += '对照页列出 Lisbon、Sevilla 与 Burgos 的茶热度、疲劳、回传和地点驱动实测。'
    if regional_merchant_network:
        result_text += '对照页列出北德四方向（吕贝克↔科隆/纽伦堡）及非德意志跨区商人网络实测。'
    if capacity_comparison:
        result_text += '对照页列出英格兰、法兰西、安纳托利亚、伊朗及北德意志茶传播演化与风尚/痴迷接力对比。'
    if ownership_relay:
        result_text += '对照页列出核心区域时点、年帧热度和两条主权传播方向的实际投递。'
    header=f'<header><h1>最新实测：{mechanism} · wake off</h1><p>{params}。真实6000月，R/S/seed0，三商品各501无mask年度帧。</p><p><a href="market_effects.html">市场覆盖与持续性对照</a> · <a href="benchmarks.html">完整35＋8＋7</a> · <a href="../reference_2/">最佳保留：参考2</a> · <a href="../merchant_market_gain1/">旧 gain1 强增强</a></p><p>{result_text}地图为年度观测，精确月度起热见对照页。</p><p id="parameters"></p><p id="status">载入…</p><p id="precision"></p></header>'
    if capital_relay:
        working_label = capital_plan if promotion['eligible'] else '方案 A'
        links = ('<a href="../preemption_hysteresis/">方案 A</a> · '
                 '<a href="../domestic_market_relay/">方案 B</a>')
        if intercontinental_relay:
            links += ' · <a href="../sovereign_capital_relay/">方案 B2</a>'
        header = header.replace('<a href="../merchant_market_gain1/">旧 gain1 强增强</a>',
                                links)
        header = header.replace('<p id="parameters">', f'<p>工作基线为{working_label}。</p><p id="parameters">')
    page=re.sub(r'<header>.*?</header>',header,page,flags=re.S);page=re.sub(r"\$\('parameters'\)\.textContent='[^']*';", "$('parameters').textContent="+json.dumps(params,ensure_ascii=False)+';',page);(target/'index.html').write_text(page,encoding='utf-8')
    shutil.copyfile(docs/'comparison.json', target/'comparison.json')
    if not preserve_replay_config:
        shutil.copyfile(docs/'config.json', replay_config)
    shutil.copyfile(run/'result.json', target/'result.json')
    runs=[('gain1_wake_off','gain 1 · wake off','tmp/merchant_market_wake_off_full_20261117'),('gain016_wake_off','gain .16','tmp/merchant_market_gain016_wake_off_full_20261117'),('gain0016_wake_off','gain .016','tmp/merchant_market_gain0016_wake_off_full_20261118'),('gain00016_wake_off','gain .0016','tmp/merchant_market_gain00016_wake_off_full_20261118'),(latest_key,f'gain {gain:g}（本轮）',run.relative_to(ROOT).as_posix())]
    runs=[tuple(v) for v in comparison.get('plot_arms',runs)]
    focus_markets = comparison['focus_market_ids'] if ownership_relay else FOCUS_MARKETS
    series=[]
    for key,label,rel in runs:
        f=ROOT/rel;item=dict(key=key,label=label,run=rel,result_sha256=sha(f/'result.json'),markets={})
        fixed_arm = read(f/'run_started.json')['config']['fixed']
        market_ids = read(f/'merchant_market_metadata.json')['market_names']
        with np.load(f/'merchant_market_monthly.npz') as a:
            assert np.array_equal(a['months'], np.arange(6000))
            item['goods'] = {}
            for good in GOODS if accumulation else ('coffee',):
                curves = {}
                for name, market_id in focus_markets.items():
                    m = market_ids.index(market_id)
                    native_positive = (a[good+'_native_positive'][:,m] if good+'_native_positive' in a.files
                                       else np.maximum(a[good+'_native_strength'][:,m], 0.))
                    curves[name] = dict(
                        hot_share=market_coverage(a, good, m).tolist(),
                        market_x=a[good+'_market_x'][:,m].tolist(), native_positive=native_positive.tolist(),
                        supply_heat=(a[good+'_native_supply_heat'][:,m].tolist()
                                     if fixed_arm.get('market_heat_rise_per_month',0.) else None),
                        native_positive_definition=('independent sustained positive component'
                                                    if fixed_arm.get('market_positive_output')=='heat_level'
                                                    else 'max(native_strength,0) for legacy derivative mode'))
                item['goods'][good] = curves
            # Keep the original coffee-only key for existing consumers.
            item['markets'] = item['goods']['coffee']
        series.append(item)
    gzwrite(target/'market_series.json.gz',dict(months=6000,series=series,semantics='Exact monthly contemporaneous owned/nonzone market population; cold/full-fatigue members remain in denominator.'))
    esc=lambda x:html.escape(str(x));tables=[]
    for case in comparison['market_cases']:
        trs=[]
        for key,label,_ in runs:
            v=case[key];trs.append('<tr>'+''.join('<td>'+esc(z)+'</td>' for z in [label,v['first_population_half20_date'] or '未达',f"{v['peak_population_share']*100:.2f}%",v['months_population_atleast_half'],v['longest_consecutive_months_half']])+'</tr>')
        if 'reference2' in case and not any(k=='reference2' for k,_,_ in runs):
            v=case['reference2'];t=v.get('first_population_half20');date=('未达' if t is None else f'{1337+t//12}-{t%12+1:02d}');trs.append('<tr>'+''.join('<td>'+esc(z)+'</td>' for z in ['参考2（全通道正常，独立背景）',date,f"{v['peak_population_share']*100:.2f}%",v['months_population_atleast_half'],v.get('longest_consecutive_months_half','未独立统计')])+'</tr>')
        tables.append('<h2>'+esc(case['name'])+(' · 咖啡' if accumulation else '')+'</h2><table><tr><th>档位</th><th>首次半人口热</th><th>峰覆盖</th><th>累计热月</th><th>最长连续热月</th></tr>'+''.join(trs)+'</table>')
    if comparison.get('arrival_delay_summary'):
        delay_rows=''.join('<tr>'+''.join('<td>'+esc(v)+'</td>' for v in [r['name'],r['first_absorbed_date'] or '无实际回传',r['first_half_date'] or '未达',r['delay_months'] if r['delay_months'] is not None else '—',f"{r['delay_years']:.2f}" if r['delay_years'] is not None else '—'])+'</tr>' for r in comparison['arrival_delay_summary'])
        tables.append('<h2>真实世界：首次实际回传到半人口起热</h2><p>间隔来自本次实际吸收批次与同期合资格人口的逐月覆盖。</p><table><tr><th>市场</th><th>首次实际吸收</th><th>首次半人口热</th><th>间隔/月</th><th>间隔/年</th></tr>'+delay_rows+'</table>')
    if comparison.get('lisbon_real_plateau_examples'):
        sample_rows=''.join('<tr>'+''.join('<td>'+esc(v)+'</td>' for v in [r['date'],f"{r['market_x']:.4f}",f"{r.get('supply_H',r['market_x']):.4f}",f"{r['native_delta']:.6f}",f"{r['native_positive']:.6f}",f"{r['evora_x']:.4f}"])+'</tr>' for r in comparison['lisbon_real_plateau_examples'])
        tables.append('<h2>真实Lisbon市场、供热展开与地点升温</h2><p>真实Mx和供热H分开记录，I+由H计算；地点x来自实际monthly数组。H缓慢展开、下降受真实Mx限制，成熟供热上限没有削弱。</p><table><tr><th>月份</th><th>真实Mx</th><th>有效供热H</th><th>原生ΔMx</th><th>I+</th><th>Evora x</th></tr>'+sample_rows+'</table>')
    if comparison.get('strong_wake_on_context'):
        context_rows=''.join('<tr>'+''.join('<td>'+esc(v)+'</td>' for v in [r['name'],r['strong_date'],r['current_date'],r['delay_months']])+'</tr>' for r in comparison['strong_wake_on_context'])
        tables.append('<h2>原强增强背景（gain1、wake on）</h2><p>原强增强与本轮的wake、商人增益、正输出机制均不同；这张表只是完整状态的时间对照，不是单参数因果效应。</p><table><tr><th>市场</th><th>原强增强半热</th><th>本轮半热</th><th>本轮晚/月</th></tr>'+context_rows+'</table>')
    if accumulation and comparison.get('market_lifecycle'):
        labels = {key: label for key, label, _ in runs}
        rows = []
        for row in comparison['market_lifecycle']:
            if row['arm'] not in labels:
                continue
            columns = [labels[row['arm']], row['good'], row['name'], row['first_absorbed_date'],
                       row['first_base_excitation_date'], row['first_positive_reaction_date'],
                       row['first_market20_date'], row['first_native20_date'], row['first_marker_date'],
                       row['first_positive_output_date'], row['first_half_date'], row['absorption_batches'],
                       row['max_absorbed_batch'],
                       row['milestones']['first_base_excitation']['absorbed_batches']
                       if row['first_base_excitation_date'] is not None else None]
            rows.append('<tr>'+''.join('<td>'+esc(z if z is not None else '—')+'</td>' for z in columns)+'</tr>')
        tables.append(
            '<h2>三商品市场的实际回传与升温</h2>'
            '<p>基础自激线为 100×T。疲劳可抬高有效自激阈值。正自激反应按记录剔除地点带热后计算。历史标记、原生热度、正向供热及人口覆盖各按本身的观测记录。</p>'
            '<table><tr><th>档位</th><th>商品</th><th>市场</th><th>首次吸收</th><th>首次过基础自激线</th>'
            '<th>首次正自激反应</th><th>首次 Mx≥20</th><th>首次原生 Mx≥20</th><th>历史标记</th><th>首次 I+&gt;0</th><th>首次半人口热</th>'
            '<th>吸收批次数</th><th>单批最高吸收</th><th>过基础自激线前吸收批次</th></tr>'+''.join(rows)+'</table>')
    if accumulation and comparison.get('tea_relay'):
        comparison_labels = {key: label for key, label, _ in runs}
        comparison_labels['reference2'] = '参考2'
        rows = []
        for key, row in comparison['tea_relay'].items():
            source_snapshot = row['source_snapshot'] or {}
            native = source_snapshot.get('native_x')
            share = source_snapshot.get('hot_population_share')
            columns = [comparison_labels[key], row['lisbon_first_absorption_date'],
                       row['lisbon_first_marker_date'], row['lisbon_first_native20_date'],
                       source_snapshot.get('date'), f'{native:.3f}' if native is not None else None,
                       f'{share:.2%}' if share is not None else None, row['first_route_delivery_date']]
            if location_accumulation:
                first_london = row['london_first_absorbed_any_source'] or {}
                columns += [row['london_first_absorbed_any_source_date'],
                            ' · '.join(first_london.get('facts', [])) or None,
                            row['uk_regional_target']['date']]
            rows.append('<tr>'+''.join('<td>'+esc(z if z is not None else '—')+'</td>' for z in columns)+'</tr>')
        london_headers = ('<th>London 任一来源首次实收</th><th>首批路线记录</th><th>英国茶风尚首次达标</th>'
                          if location_accumulation else '')
        tables.append(
            '<h2>茶 · Lisbon → London 商人接力</h2>'
            '<table><tr><th>档位</th><th>Lisbon 首次实收</th><th>Lisbon 历史标记</th>'
            '<th>Lisbon 原生 Mx≥20</th><th>首次来源信号</th><th>信号月原生热度</th>'
            '<th>信号月热人口占比</th><th>London 首次路线吸收</th>'
            +london_headers+'</tr>'+''.join(rows)+'</table>')
        rows = []
        for key, row in comparison.get('tea_lisbon_at_old_relay_month', {}).items():
            if row is None:
                continue
            columns = [comparison_labels[key], row['date'], f"{row['native_x']:.3f}",
                       '有' if row['marker_latched'] else '无',
                       '有' if row['warm_source_eligibility'] else '无']
            rows.append('<tr>'+''.join('<td>'+esc(z)+'</td>' for z in columns)+'</tr>')
        if rows:
            tables.append(
                '<h2>茶 · 旧版接力当月的 Lisbon 来源资格</h2>'
                '<table><tr><th>档位</th><th>月份</th><th>原生 Mx</th><th>历史标记</th><th>回传来源资格</th></tr>'
                +''.join(rows)+'</table>')
        rows = []
        for row in comparison['tea_early_targets']:
            columns = [row['name'], row['target_year'],
                       *(row['arms'][key]['date'] or '未达' for key in comparison_labels)]
            rows.append('<tr>'+''.join('<td>'+esc(z)+'</td>' for z in columns)+'</tr>')
        tables.append(
            '<h2>茶 · 区域早到对照</h2><table><tr><th>区域目标</th><th>目标年</th>'
            +''.join('<th>'+esc(v)+'</th>' for v in comparison_labels.values())
            +'</tr>'+''.join(rows)+'</table>')
    effects='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>市场带热机制：真实市场对照</title>'+STYLE+'<h1>市场带热机制：月度全市场对照</h1><p><a href="./">最新地图动画</a> · <a href="benchmarks.html">完整35＋8＋7</a> · <a href="../reference_2/">参考2</a> · <a href="../merchant_market_gain1/">旧强增强</a> · <a href="comparison.json">完整机器证据</a></p><p>本页各臂按实际机制与参数标注，共同保留wake off、pulse28、本地s .8、J .1517和ownership off。正向供热可能来自原生增量、直接市场热度或限速展开后的H；原负冷却独立保留，不能把完整模式差异当作单一增益差异。参考2仅给原已核摘要与独立入口，ownership正常，不是单变量机制对照。未达不等于更晚到达。地图年度采样，本页曲线和起热/持续统计均为6000个月真实cohort。</p><p>'+html.escape(result_text)+'</p><select id="market" aria-label="选择市场"><option>London</option><option>Lisbon</option><option selected>Venice</option></select><div id="legend"></div><h2>当前人口中 x≥20 的比例</h2><canvas id="coverage"></canvas><h2>真实市场 Mx（实线）与有效供热热度 H（虚线）</h2><p>新机制回传可立即提高真实Mx，但不能跳高H；H按日历月限速展开，真实市场退热时H同步受限，不保留虚假热度。旧无展开限制时H等于原生Mx。</p><canvas id="strength"></canvas><h2>原生正向输出 I+（原始剂量/日历月）</h2><p>新机制使用独立native_positive；旧模式使用max(native_strength,0)。未乘地点亲和、政策与竞争系数，不包含商人一次性外来分量。高平台的市场热度和持续I+可分别核对。</p><canvas id="positive"></canvas><p id="hover">移动鼠标查看精确月份；勾选图例比较各档。</p>'+''.join(tables)+'<script>'+EFFECT_JS+'</script></html>'
    if accumulation:
        start = effects.index('<p>本页各臂')
        end = effects.index('</p>', start) + len('</p>')
        effects = effects[:start] + '<p>'+html.escape(params)+'。两次运行均采用逐月同期的合资格人口计算覆盖。参考2为全通道实测独立背景。</p><p><a href="../market_heat_response_20y/">前版 H 限速回放</a></p>' + effects[end:]
        effects = effects.replace('真实市场 Mx（实线）与有效供热热度 H（虚线）', '真实市场 Mx（实线）与旧版供热 H（虚线）')
        start = effects.index('<p>新机制回传')
        end = effects.index('</p>', start) + len('</p>')
        effects = effects[:start] + '<p>本轮由原生市场热度直接决定持续供热。旧版虚线展示另设上升限速的 H。</p>' + effects[end:]
    if retention:
        effects = effects.replace('<option>Lisbon</option>', '<option selected>Lisbon</option>')
        effects = effects.replace('<option selected>Venice</option>', '<option>Venice</option>')
        effects = effects.replace('<a href="../market_heat_response_20y/">前版 H 限速回放</a>',
                                  '<a href="../merchant_market_accumulation/">前版逐次累积回放</a>')
        labels = {key: label for key, label, _ in runs}
        milestones = {
            'first_absorbed': '首次实收', 'first_base_excitation': '首次过基础自激线',
            'first_fatigue_adjusted_positive_state': '首次跨过疲劳调整自激线',
            'first_positive_initial_rate': '首次正初始速率', 'first_positive_reaction': '首次正自激反应',
            'first_marker': '首次历史标记', 'first_native20': '首次原生 Mx≥20',
            'first_half': '首次半人口热', 'first_outbound_to_london': '首次向 London 发出回传',
            'first_london_delivery': 'London 首次实收',
        }
        labels['reference2'] = '参考2'
        results = score_overview(comparison, labels)
        rows = []
        for key, arm in comparison['tea_lisbon_chronology'].items():
            for event, label in milestones.items():
                row = arm[event]
                cols = [labels.get(key, '参考2'), label, row['date'], row['elapsed_months_from_first_absorption'],
                        row['successful_returns_before'], row['successful_returns_through'],
                        row['credited_returns_before'], row['credited_returns_through'],
                        row['absorbed_dose_before'], row['absorbed_dose_through']]
                rows.append('<tr>'+''.join('<td>'+esc(v if v is not None else '—')+'</td>' for v in cols)+'</tr>')
        columns = ('档位', '事件', '月份', '实收后月数', '成功返回在此前', '成功返回截至当月',
                   '有效回传在此前', '有效回传截至当月', '此前实收剂量', '截至当月实收剂量')
        table = ('<h2>Lisbon 茶 · 起热与接力时间线</h2>'
                 '<p>有效回传是实收剂量为正的批次中所含的成功返回。批次可能触及饱和上限，'
                 '实际剂量单独列出。此前排除当月，截至当月包含当月。</p><table><tr>'
                 +''.join('<th>'+label+'</th>' for label in columns)+'</tr>'+''.join(rows)+'</table>')
        effects = effects.replace('<h2>London · 咖啡</h2>', results+'<h2>London · 咖啡</h2>')
        effects = effects.replace('<h2>三商品市场的实际回传与升温</h2>', table+'<h2>三商品市场的实际回传与升温</h2>')
    products = ('<label>商品 <select id="product"><option value="coffee">咖啡</option>'
                '<option value="tea">茶</option><option value="tobacco">烟草</option></select></label>'
                if accumulation else '<input type="hidden" id="product" value="coffee">')
    if retention or location_accumulation or low_heat_fatigue or regional_merchant_network or capacity_comparison:
        products = products.replace('<option value="tea">', '<option value="tea" selected>')
    effects = effects.replace('<select id="market"', products+'<select id="market"')
    if location_accumulation:
        labels = {key: label for key, label, _ in runs}
        labels['reference2'] = '参考2'
        effects = effects.replace('<option selected>Venice</option>', '<option>Venice</option>')
        effects = effects.replace('<option>Lisbon</option>', '<option selected>Lisbon</option>')
        effects = effects.replace('<a href="../market_heat_response_20y/">前版 H 限速回放</a>',
                                  '<a href="../merchant_market_retention/">前版市场留热回放</a>')
        sections = location_effects(comparison, labels)+score_overview(comparison, labels)
        effects = effects.replace('<label>商品', sections+'<h2>全市场对照</h2><label>商品', 1)
        gzwrite(target/'location_series.json.gz', location_series)
    if low_heat_fatigue:
        labels = {key: label for key, label, _ in runs}
        labels['reference2'] = '参考2'
        effects = effects.replace('<option selected>Venice</option>', '<option>Venice</option>')
        effects = effects.replace('<option>Lisbon</option>', '<option selected>Lisbon</option>')
        effects = effects.replace('<a href="../market_heat_response_20y/">前版 H 限速回放</a>',
                                  '<a href="../merchant_location_accumulation/">前版地点回传回放</a>')
        sections = iberian_tea_effects(comparison, labels)+score_overview(comparison, labels)
        effects = effects.replace('<label>商品', sections+'<h2>全市场对照</h2><label>商品', 1)
        gzwrite(target/'iberian_tea_series.json.gz', comparison['iberian_tea_series'])
        if comparison.get('frozen_input_probe'):
            shutil.copyfile(docs/'frozen_market_input_probe.json', target/'frozen_market_input_probe.json')
    if regional_merchant_network:
        labels = {key: label for key, label, _ in runs}
        labels['reference2'] = '参考2'
        effects = effects.replace('<a href="../market_heat_response_20y/">前版 H 限速回放</a>',
                                  '<a href="../market_low_heat_fatigue/">前版市场低热度疲劳回放</a>')
        sections = regional_merchant_network_effects(comparison, labels)+score_overview(comparison, labels)
        effects = effects.replace('<label>商品', sections+'<h2>全市场对照</h2><label>商品', 1)
        gzwrite(target/'regional_tea_series.json.gz', comparison['regional_tea_series'])
        shutil.copyfile(docs/'north_germany_tea_1698_comparison.png', target/'north_germany_tea_1698_comparison.png')
        if (docs/'audit_report.md').exists():
            shutil.copyfile(docs/'audit_report.md', target/'audit_report.md')
    if capacity_comparison:
        labels = {key: label for key, label, _ in runs}
        labels['reference2'] = '参考2'
        previous_links = ('<a href="../capacity_ceiling_preemption/">前版容量上限回放</a>'
                          if preemption_hysteresis else
                          '<a href="../regional_merchant_network/">前版区域商人网络回放</a> · '
                          '<a href="../market_low_heat_fatigue/">市场低热度疲劳回放</a>')
        effects = effects.replace('<a href="../market_heat_response_20y/">前版 H 限速回放</a>', previous_links)
        sections = capacity_ceiling_preemption_effects(comparison, labels, current=latest_key,
                                                       parent=previous_key)+score_overview(comparison, labels)
        effects = effects.replace('<label>商品', sections+'<h2>全市场对照</h2><label>商品', 1)
        gzwrite(target/'preemption_series.json.gz', comparison['preemption_series'])
        shutil.copyfile(docs/'england_france_tea_comparison.png', target/'england_france_tea_comparison.png')
        if (docs/'audit_report.md').exists():
            shutil.copyfile(docs/'audit_report.md', target/'audit_report.md')
    if ownership_relay:
        labels = {key: label for key, label, _ in runs}
        labels['reference2'] = '参考2'
        previous_links = '<a href="../preemption_hysteresis/">父版方案 A 回放</a>'
        if capital_relay:
            previous_links += ' · <a href="../domestic_market_relay/">方案 B 回放</a>'
        if intercontinental_relay:
            previous_links += ' · <a href="../sovereign_capital_relay/">方案 B2 回放</a>'
        effects = effects.replace('<a href="../market_heat_response_20y/">前版 H 限速回放</a>',
                                  previous_links)
        effects = effects.replace('两次运行均采用逐月同期的合资格人口计算覆盖。',
                                  '方案 B2.1、B2、A、B 的逐月曲线使用同期合资格人口。参考2的历史对照见年度曲线。'
                                  if intercontinental_relay else
                                  ('方案 B2、A、B 的逐月曲线使用同期合资格人口。参考2的历史对照见年度曲线。'
                                   if sovereign_relay else '方案 B 与方案 A 均采用逐月同期的合资格人口计算市场覆盖。'))
        options = ''.join(f'<option>{html.escape(name)}</option>' for name in focus_markets)
        effects = re.sub(r'<select id="market"[^>]*>.*?</select>',
                         f'<select id="market" aria-label="选择市场">{options}</select>', effects, count=1)
        sections = (score_overview(comparison, labels, four_arms=capital_relay)
                    + domestic_relay_effects(comparison, labels, four_arms=capital_relay))
        effects = effects.replace('<label>商品', sections + '<h2>逐月市场观测</h2><label>商品', 1)
        shutil.copyfile(docs/'core_regions_comparison.png', target/'core_regions_comparison.png')
        shutil.copyfile(docs/'audit_report.md', target/'audit_report.md')
    (target/'market_effects.html').write_text(effects,encoding='utf-8')
    pointer = read(EXP/'current_published_run.json')
    pointer.update(
        kind='Latest completed web replay', role='latest_published_experiment', name='最新实测：'+mechanism,
        run=run.relative_to(ROOT).as_posix(), config_file=(docs/'config.json').relative_to(EXP).as_posix(),
        config_sha256=sha(docs/'config.json'), runtime_hash=manifest['runtime_hash'],
        world_hash=manifest['world_hash'], graph_hash=manifest['graph_hash'],
        source_bundle_sha256=manifest['source_bundle_sha256'], result_sha256=sha(run/'result.json'),
        saved_world_inputs=manifest['saved_world_inputs'], merchant_market_wake=fixed['merchant_market_wake'],
        merchant_market_pulse=pulse, merchant_market_receipt_gain=gain,
        market_positive_output=fixed.get('market_positive_output','phase_delta'),
        market_heat_level_rate=fixed.get('market_heat_level_rate'), market_heat_rise_per_month=rise,
        mature_positive_cap=cap, animation_version=version,
        animation_url=f'http://127.0.0.1:8778/{slug}/?v={version}&autoplay=1',
        benchmarks_url=f'http://127.0.0.1:8778/{slug}/benchmarks.html',
        market_effects_url=f'http://127.0.0.1:8778/{slug}/market_effects.html',
        benchmark_totals=inventory['totals'], selection_basis='Latest tested replay requested by user',
        retained_working_baseline='current_working_baseline.json',
        working_reproduction_run=read(EXP/'current_working_baseline.json')['run'],
        working_reproduction_guard='Current run requires a matching scientific runtime. Retained source bundles are the restoration authority.',
        web_publication_receipt=(receipt_dir/'receipt.json').relative_to(ROOT).as_posix())
    pointer.pop('handoff', None)
    pointer.pop('promoted', None)
    pointer.pop('promotion', None)
    if accumulation:
        pointer.update(kind='Latest completed replay and current working experiment',
                       working_reproduction_run=pointer['run'],
                       selection_basis='User requested verified accumulation run as current working and default replay',
                       merchant_market_live_source=True, market_time_scale_relative=fixed['market_time_scale'],
                       effective_market_time_scale=fixed['market_time_scale'] * fixed['endogenous_time_scale'],
                       comparison=(docs/'comparison.json').relative_to(ROOT).as_posix(),
                       entrypoint='-m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --months 6000 --out <fresh-output>',
                       reproduction_entrypoint=f"-m tools.obsession_sim.epsilon_experiment --reproduce-run {pointer['run']} --unmasked-playback --months 6000 --out <fresh-output>")
        pointer.pop('working_reproduction_guard', None)

    if retention:
        pointer.update(
            selection_basis='Verified Lisbon tea native warmth after actual recorded merchant absorption',
            market_natural_cooling_scale=fixed['market_natural_cooling_scale'],
            tea_lisbon_first_absorption=absorption['date'],
            tea_lisbon_first_native20=native_milestone['date'],
        )
    if location_accumulation:
        for key in ('tea_lisbon_first_absorption', 'tea_lisbon_first_native20'):
            pointer.pop(key, None)
        pointer.update(
            selection_basis='Verified merchant location accumulation and monthly location-to-market synchronization observations',
            merchant_location_pulse=location_pulse,
            market_natural_cooling_scale=fixed['market_natural_cooling_scale'],
        )
    if low_heat_fatigue:
        pointer.update(
            selection_basis='Verified low-heat fatigue trial with independent monthly Iberian tea evidence',
            market_low_heat_fatigue_floor=fatigue_floor,
            merchant_location_pulse=fixed['merchant_location_pulse'],
            market_natural_cooling_scale=fixed['market_natural_cooling_scale'],
        )
    if regional_merchant_network:
        pointer.update(
            selection_basis='Verified R-mode regional merchant network from O with subcritical accumulation and North Germany + non-German audits',
            source_world_hash=protocol['source_world_hash'],
            regional_merchant_archive=fixed['regional_merchant_archive'],
            regional_merchant_archive_sha256=fixed['regional_merchant_archive_sha256'],
            market_low_heat_fatigue_floor=fixed['market_low_heat_fatigue_floor'],
            merchant_location_pulse=fixed['merchant_location_pulse'],
            market_natural_cooling_scale=fixed['market_natural_cooling_scale'],
        )
    if capacity_comparison:
        pointer.update(
            selection_basis='Capacity-ceiling preemption K(B) + settled habit memory from retained fatigue + Stage-2/3 fatigue alignment',
            preemption_mode=fixed['preemption_mode'],
            preemption_k_min=fixed['preemption_k_min'],
            preemption_b_mid=fixed['preemption_b_mid'],
            preemption_power=fixed['preemption_power'],
            preemption_subthreshold_cap=fixed['preemption_subthreshold_cap'],
            habit_fatigue_ref=fixed['habit_fatigue_ref'],
            capacity_fatigue_floor=fixed['capacity_fatigue_floor'],
            market_stage3_fatigue_floor=fixed['market_stage3_fatigue_floor'],
            regional_merchant_archive=fixed['regional_merchant_archive'],
            regional_merchant_archive_sha256=fixed['regional_merchant_archive_sha256'],
        )
    if bound_inventory:
        from .epsilon_experiment import HYSTERESIS_FIXED
        pointer.update(
            selection_basis='Verified capacity hysteresis, stage-3 local habit eligibility, and separate ceiling/subthreshold loads',
            source_runtime_hash=protocol['source_runtime_hash'],
            source_world_hash=parent_manifest['world_hash'],
            parent_run=protocol['parent_run'],
            candidate_protocol=(docs/'protocol.json').relative_to(ROOT).as_posix(),
            candidate_protocol_sha256=manifest['candidate_protocol_sha256'],
            **{key: fixed[key] for key in HYSTERESIS_FIXED},
        )
    if domestic_relay:
        pointer.update(
            selection_basis='User-selected domestic market relay, validated against the retained hysteresis parent',
            disabled_rules=cfg['disabled_rules'], rollbacks=cfg['rollbacks'],
            ownership_channel_enabled=True, all_production_channels_enabled=not cfg['rollbacks'],
            **{key: fixed[key] for key in DOMESTIC_RELAY_FIXED},
        )
    if capital_relay:
        pointer.pop('ownership_market_pulse', None)
        plan = 'Plan B2.1' if intercontinental_relay else 'Plan B2'
        selection_basis = ("User-approved Plan B2.1 promotion based on Pareto dominance over Plan A"
                           if intercontinental_relay and promotion['eligible'] else f'Registered {plan} promotion gate')
        pointer.update(
            kind=f'Completed {plan} replay', role='latest_published_experiment' if promotion['eligible'] else 'published_experiment',
            selection_basis=selection_basis, promotion=promotion, promoted=promotion['eligible'],
            working_reproduction_run=pointer['run'] if promotion['eligible'] else working_a['run'],
            disabled_rules=cfg['disabled_rules'], rollbacks=cfg['rollbacks'],
            ownership_channel_enabled=True, all_production_channels_enabled=not cfg['rollbacks'],
            **{key: fixed[key] for key in relay_fixed},
        )
    url = f'{slug}/?v={version}&autoplay=1'
    root_page = (
        '<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
        f'<meta http-equiv="refresh" content="0; url={url}"><title>最新实测回放</title>'
        f'<h1>最新实测：{html.escape(mechanism)}</h1><p><a href="{url}">最新完整地图动画</a>'
        f' · <a href="{slug}/market_effects.html">机制对照</a>'
        f' · <a href="{slug}/benchmarks.html">完整35＋8＋7</a>'
        ' · <a href="reference_2/">参考2</a></p>'
        f'<script>location.replace({json.dumps(url)});</script></html>')
    write(target/'experiment_index.json', pointer)
    receipt = dict(
        status=('published_completed_plan_b2_1' if intercontinental_relay else
                ('published_completed_plan_b2' if sovereign_relay else 'published_latest_completed_run')),
        run=pointer['run'], url=pointer['animation_url'],
        result_sha256=pointer['result_sha256'], source_bundle_sha256=pointer['source_bundle_sha256'],
        config_sha256=pointer['config_sha256'], goods=goods, cache_version=version,
        map_geometry_source_sha256=sha(old/'map.json.gz'),
        files={p.name: dict(bytes=p.stat().st_size, sha256=sha(p))
               for p in sorted(target.iterdir()) if p.is_file() and p.name!='publication.json'},
        working_config_and_baseline_unchanged=not accumulation, reference2_unchanged=True, no_simulation=True)
    if accumulation:
        receipt['previous_selection_sha256'] = {p.name: sha(p) for p in sorted(archive.iterdir())}
    if bound_inventory:
        receipt.update(runtime_hash=manifest['runtime_hash'], candidate_protocol_sha256=manifest['candidate_protocol_sha256'])
    if capital_relay:
        receipt.update(promotion=promotion, promoted=pointer['promoted'], current_working_run=pointer['working_reproduction_run'])
        if not promotion['eligible']:
            receipt['restored_plan_a_sha256'] = {name: hashlib.sha256(data).hexdigest() for name, data in restored.items()}
            if intercontinental_relay:
                receipt['working_config_and_baseline_unchanged'] = all(
                    (archive/name).read_bytes() == restored[name] for name in SELECTORS[:2])
    write(receipt_dir/'receipt.json', receipt)
    write(target/'publication.json', receipt)

    if capital_relay and not promotion['eligible']:
        for name in SELECTORS:
            atomic_bytes(EXP/name, restored[name])
        atomic_bytes(REPLAY/'index.html', restored['index.html'])
        assert all((EXP/name).read_bytes() == restored[name] for name in SELECTORS)
        assert (REPLAY/'index.html').read_bytes() == restored['index.html']
        print(json.dumps(dict(published=True, promoted=False, current_working_run=working_a['run'],
                              url=pointer['animation_url'], effects=pointer['market_effects_url'],
                              benchmarks=pointer['benchmarks_url']), ensure_ascii=False))
        return
    if accumulation:
        update_working(docs, archive, manifest, pointer, comparison)
    else:
        pending = read(EXP/'pending_working_candidate.json')
        pending.update(web_publication_status='published', animation_url=pointer['animation_url'],
                       market_effects_url=pointer['market_effects_url'], benchmarks_url=pointer['benchmarks_url'])
        write(EXP/'pending_working_candidate.json', pending)
    atomic_bytes(EXP/'current_published_run.json', (json.dumps(pointer, ensure_ascii=False, indent=2)+'\n').encode('utf-8'))
    atomic_bytes(REPLAY/'index.html', root_page.encode('utf-8'))
    publication = dict(published=True, url=pointer['animation_url'], effects=pointer['market_effects_url'],
                       benchmarks=pointer['benchmarks_url'])
    if capital_relay:
        publication.update(promoted=True, current_working_run=pointer['run'])
    print(json.dumps(publication, ensure_ascii=False))
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', required=True)
    parser.add_argument('--docs', required=True)
    parser.add_argument('--slug', required=True)
    parser.add_argument('--mechanism', default=None)
    args = parser.parse_args()
    if not re.fullmatch(r'[a-z0-9_-]+', args.slug):
        parser.error('--slug must contain only lowercase letters, digits, underscores, or hyphens')
    publish(ROOT/args.run, ROOT/args.docs, args.slug, mechanism_override=args.mechanism)


if __name__ == '__main__':
    main()
