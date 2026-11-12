"""Render frozen single-wave fit diagnostics without simulation or holdout access."""
from pathlib import Path
import hashlib
import json
import math
import statistics
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/design/obsession/experiments/single_wave_fit_diagnostics.json'
OUT = SOURCE.parent / 'single_wave_visuals'


def main():
    data = json.loads(SOURCE.read_text(encoding='utf-8'))
    assert data['fit_only'] and data['all_single_wave']
    rows = data['fit_targets']
    assert len(rows) == 24 and all(len(r['arrivals']) == 30 for r in rows)
    OUT.mkdir(exist_ok=True)
    plt.rcParams.update({'font.sans-serif': ['Microsoft YaHei', 'DejaVu Sans'], 'axes.unicode_minus': False})
    fig, axes = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={'width_ratios': [1.25, 1]})
    names = ['previous_params_S5', 'selected_S5', 'selected_S30', 'selected_H5', 'double_budget_S5']
    labels = ['旧参数 S×R 配对5种子', '新参数 S×R 配对5种子', '新参数 S×R 扩展30种子', '新参数 H×R 5种子', '新参数 S×R 双预算5种子']
    for i, metric in enumerate(['within_2tol', 'p_order']):
        axes[0].barh([j+i*.32 for j in range(5)], [data['cells'][n][metric] for n in names], height=.3, label=['2×容差命中率', '到达次序'][i])
    for j, name in enumerate(names):
        c = data['cells'][name]
        for i, metric in enumerate(['within_2tol', 'p_order']):
            axes[0].errorbar(c[metric], j+i*.32, xerr=[[c[metric]-c[metric+'_p10']], [c[metric+'_p90']-c[metric]]], fmt='none', color='black', capsize=3)
    axes[0].set(yticks=[j+.16 for j in range(5)], yticklabels=labels, xlim=(0, .8), title='运行间中位数；新旧比较仅用配对5种子')
    axes[0].axvline(.5, color='gray', ls=':', label='命中参考线 0.5')
    axes[0].axvline(.7, color='black', ls=':', label='次序参考线 0.7')
    axes[0].legend(fontsize=9)
    axes[0].invert_yaxis()
    axes[1].axis('off')
    c = data['cells']['selected_S30']
    closed = sum(r['window_closed_before_2tol_band'] == 30 for r in rows)
    summary = f"登记拟合：2026-11-04；仅拟合集\n未部署玩法代码，未完成游戏内验收\n\n30种子2×容差命中率中位 {c['within_2tol']:.2%}\n次序中位 {c['p_order']:.4f}\n{closed}/24目标全部种子在2×容差带前关窗\n\n峰值U最大 {c['peak_U']:,} / 480,000\n余量仅 {480000-c['peak_U']:,}\n违反数最大 {c['violation_count']}\n\n误差线：种子间p10–p90，非置信区间\n2×容差：到达与历史月差≤2倍目标容差\nH×R为历史世界，非留出集\n双预算5种子诊断，非正式10种子闸门"
    axes[1].text(0, .95, summary, va='top', fontsize=13, linespacing=1.65)
    fig.suptitle('痴迷机制：单波统一退潮最新拟合诊断', fontsize=18)
    fig.tight_layout()
    fig.savefig(OUT / 'overview.png', dpi=170)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(16, 13))
    for y, r in enumerate(rows):
        h = 1337 + r['historical_month']/12
        tol = r['tolerance_months']/12
        ax.plot([h-2*tol, h+2*tol], [y,y], color='#d4e5f3', lw=12, solid_capstyle='butt', zorder=1)
        ax.plot([h-tol, h+tol], [y,y], color='#92bcda', lw=7, solid_capstyle='butt', zorder=1)
        vals = [1337+a/12 for a in r['arrivals'] if a is not None]
        ax.scatter(vals, [y]*len(vals), s=14, alpha=.5, color='#146c76', zorder=3)
        median = statistics.median([math.inf if a is None else 1337+a/12 for a in r['arrivals']])
        ax.scatter([h], [y], marker='|', s=220, color='black', zorder=4)
        if math.isfinite(median):
            ax.scatter([median], [y], marker='D', s=42, color='#cf552d', zorder=5)
        else:
            ax.text(1.01, y, '∞', transform=ax.get_yaxis_transform(), color='#cf552d', va='center', fontsize=15)
        ax.text(1.055, y, f"{len(vals):2}/30    {r['window_closed_before_2tol_band']:2}/30", va='center', fontsize=10, transform=ax.get_yaxis_transform())
    ax.set(yticks=range(24), yticklabels=[r['good']+' / '+r['label']+'  ['+r['id']+']' for r in rows], xlim=(1370, 1900), xlabel='年份（1337 + 月份/12）')
    ax.invert_yaxis()
    ax.grid(axis='x', alpha=.25)
    ax.set_title('24个拟合目标 / S×R 30种子\n黑线：历史年；深/浅带：1×/2×容差；散点：各成功种子；菱形：含未到达=+∞的中位数\n右列：到达次数；2×容差带前关窗次数（∞中位数不等于全部种子未到达）', fontsize=13, pad=20)
    fig.tight_layout(rect=(0, 0, .88, 1))
    fig.savefig(OUT / 'targets.png', dpi=170)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(14, 8))
    colors = {'coffee': '#986642', 'tea': '#4e9553', 'tobacco': '#8d659d'}
    for i, good in enumerate(colors):
        for seed, run in enumerate(data['waves']['selected_S30']):
            for wave in run[good]:
                ax.plot([1337+wave['start_month']/12, 1337+wave['end_month']/12], [i+seed/45]*2, color=colors[good], alpha=.35)
        targets = [r for r in rows if r['good'] == good]
        for r in targets:
            ax.scatter(1337+(r['historical_month']-2*r['tolerance_months'])/12, i+.8, marker='|', color=colors[good], s=160)
    ax.set(yticks=[.35,1.35,2.35], yticklabels=list(colors), xlabel='年份', title='30种子真实传播窗口与历史目标容差带起点\n每条线为一种子开窗→关窗；竖线为该商品各拟合目标2×容差带起点（重叠可能）')
    ax.grid(axis='x', alpha=.25)
    fig.tight_layout()
    fig.savefig(OUT/'windows.png', dpi=170)
    plt.close(fig)
    (OUT/'provenance.json').write_text(json.dumps({'source': str(SOURCE.relative_to(ROOT)), 'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(), 'fit_date': '2026-11-04', 'command': 'python -m tools.obsession_sim.single_wave_visuals', 'fit_only': True, 'raw_runs_required': False}, indent=2), encoding='utf-8')
    print(OUT)


if __name__ == '__main__':
    main()
