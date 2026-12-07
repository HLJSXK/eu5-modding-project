"""Validate and publish the registered dynamic-market experiment against the count checkpoint."""
from pathlib import Path
from copy import deepcopy
import argparse
import base64
import gzip
import hashlib
import json
import shutil
import sys
import re
import numpy as np
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from .experiment import code_bundle
from .market_count_probe import candidate
from .remote_neighbor_review import write_benchmarks
from .hot_duration_review import coverage, relay_spans
from .p003_review import fit, source_summary, region_summary
from .graph import load_json
ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT/'docs/design/obsession/experiments/market_dynamic_state'
REPLAY = ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay'
GOODS = ('coffee', 'tea', 'tobacco')

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, d): p.write_text(json.dumps(d, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def diagnostic_summary(run):
    data=read(run/'market_count_diagnostics.json');summary={}
    for good,rows in data['goods'].items():
        assert len(rows)==6000 and [r['month'] for r in rows]==list(range(6000))
        assert all(r['snapshot_month']==r['month'] for r in rows)
        peak=max(rows,key=lambda r:r['max_market_strength'])
        summary[good]=dict(services=sum(r['services'] for r in rows),positive_services=sum(r['positive_services'] for r in rows),cold_positive_services=sum(r['cold_positive_services'] for r in rows),offered_total=sum(r['offered_total'] for r in rows),max_offered=max(r['max_offered'] for r in rows),max_base_I=peak['max_market_strength'],max_base_I_month=peak['month'],max_N=max(r['max_count'] for r in rows),max_total_hot_locations=max(r['hot_locations'] for r in rows))
    return dict(semantics=data['semantics'],goods=summary)

def market_summary(run):
    meta=read(run/'market_state_metadata.json');path=run/'market_state_monthly.npz'
    assert sha(path)==meta['npz_sha256'] and meta['months']==6000
    data=np.load(path);assert np.array_equal(data['months'],np.arange(6000))
    summary={}
    for good in GOODS:
        arrays={key:data[good+'_'+key] for key in ('N','x','f','D','actual_D','I')}
        for key,values in arrays.items():assert values.shape==(6000,len(meta['market_names'])) and np.all(np.isfinite(values))
        assert np.all((arrays['x']>=0)&(arrays['x']<=100)) and np.all((arrays['f']>=0)&(arrays['f']<=1))
        assert np.all(np.diff(arrays['f'],axis=0)>=0) and np.all(arrays['actual_D']>=0)
        assert np.allclose(arrays['D'],arrays['N']*.001,rtol=0,atol=0)
        assert np.allclose(arrays['I'],arrays['x']*.00168926,rtol=0,atol=0)
        month,market=map(int,np.unravel_index(np.argmax(arrays['x']),arrays['x'].shape))
        hot=arrays['x']>=20
        positive=arrays['x']>0;low=positive & (arrays['x']<20)
        nmonth,nmarket=map(int,np.unravel_index(np.argmax(arrays['N']),arrays['N'].shape))
        summary[good]=dict(peak_x=float(arrays['x'][month,market]),peak_month=month,peak_market_id=meta['market_names'][market],peak_f=float(arrays['f'].max()),final_max_f=float(arrays['f'][-1].max()),final_f_positive_markets=int(np.count_nonzero(arrays['f'][-1])),markets_ever_x20=int(np.any(hot,axis=0).sum()),market_months_x20=int(hot.sum()),positive_market_months=int(positive.sum()),low_positive_market_months=int(low.sum()),low_fraction_of_positive=float(low.sum()/positive.sum()) if positive.any() else None,low_base_I_share=float(arrays['I'][low].sum()/arrays['I'].sum()) if arrays['I'].sum()>0 else None,final_max_x=float(arrays['x'][-1].max()),max_N=int(arrays['N'][nmonth,nmarket]),max_N_month=nmonth,max_N_market_id=meta['market_names'][nmarket],max_I=float(arrays['I'].max()),offered_D=float(arrays['D'].sum()),accepted_D=float(arrays['actual_D'].sum()))

    return dict(phase=meta['phase'],markets=len(meta['market_names']),npz_sha256=sha(path),compressed_bytes=path.stat().st_size,goods=summary)

def market_plot(run, summary):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    meta=read(run/'market_state_metadata.json');data=np.load(run/'market_state_monthly.npz')
    base=read(run/'inputs/R_base.json')['snapshot'];years=1337+data['months']/12
    fig,axes=plt.subplots(3,2,figsize=(13,8.5),sharex=True,layout='constrained')
    for pair,good in zip(axes,GOODS):
        row=summary['goods'][good];market=meta['market_names'].index(row['peak_market_id'])
        record=base['markets'].get(row['peak_market_id'],{});label=record.get('name') or record.get('center') or row['peak_market_id']
        left,right=pair
        left.plot(years,data[good+'_N'][:,market],color='#788a8f',lw=1.1)
        left.set_ylim(bottom=0);left.set_ylabel('Hot location count N')
        left.set_title(f"{good} / {label} [market {row['peak_market_id']}] / D = .001 N",loc='left',fontsize=10)
        line_x,=right.plot(years,data[good+'_x'][:,market],color='#1766a3',lw=1.3,label='Market x')
        right.axhline(20,color='#677c85',ls=':',lw=.8);right.set_ylim(0,102);right.set_ylabel('Market intensity x (0..100)')
        faxis=right.twinx();line_f,=faxis.plot(years,data[good+'_f'][:,market],color='#c15045',lw=1.2,label='Retained fatigue f')
        faxis.set_ylim(0,1);faxis.set_ylabel('Fatigue f (0..1)')
        right.set_title('Monthly state after reaction + drive',loc='left',fontsize=10)
        right.legend([line_x,line_f],['Market x','Retained fatigue f'],loc='upper right',fontsize=8)
        for ax in pair:ax.grid(alpha=.15)
    for ax in axes[-1]:ax.set_xlabel('Simulation year / actual monthly observations')
    fig.suptitle('Dynamic market trial / per good: market attaining highest x over all 6000 months',fontsize=12)
    fig.savefig(DOCS/'market_state_peak_examples.png',dpi=160);plt.close(fig)

def write_report(inventory, comparison, validation, protocol):
    t=inventory['totals'];old=comparison['old_fit'];version=validation['cache_version'];market=validation['dynamic_markets']
    lines=['# 市场强度与疲劳的独立动态试验','',
           '2026-11-14。完成单档dynamic、R/S/seed0、6000月fit-only，与用户选定count checkpoint直接配对。未扫参、未改target、未自动提交；既有checkpoint7bee0159/tag保留。','',
           f"[本轮动画](http://127.0.0.1:8778/?v={version}&autoplay=1) · [count checkpoint对照](http://127.0.0.1:8778/count_checkpoint/) · [完整35＋8＋7表](experiments/market_dynamic_state/benchmarks.md) · [网页表](http://127.0.0.1:8778/benchmarks.html?v={version}) · [发布指针](experiments/current_published_run.json)。",'',
           f"24正式目标：到达{old['reached']}→{t['reached']}；严格tol{old['within_tol']}→{t['within_tol']}；累计2tol{old['within_2tol']}→{t['within_2tol']}。到达不等于日期合格；holdout/辅助/输入保留原评分边界。",'',
           '## 机制与时序','',
           '每商品每市场独立xM/fM，初值0/0。冻结当前有主、非习俗、有效市场且地点x≥20的绝对N；neutral共享excitable算子(A1/B0/policy1/H1，h=.5、T=.06、fatigue ε_f=.00175，zero_cutoff=1e-5)推进市场反应，沿地点规则先eps截断，再加D=.001N点/月并clip/eps。f retain不恢复；没有按市场宗教赋值，也不套咖啡H。', '',
           '更新后的连续I=.00168926*xM冻结供本月原队列地点服务，含冷点和subdelta保留；不要求市场达到20才输出，不再额外乘疲劳衰减。接收亲和/policy/(1+B)仍在，地点咖啡H=.7照旧。本月地点改变到下月才进入N，没有全市场唤醒。', '',
           '动态xM/fM仅控制市场内部接收I通道；商人接触、事件、K条件等仍读取原shared_market/shared_country及其地点人口聚合，未把所有市场触发改成xM。市场xM≥20在本报告仅为新状态诊断，不替换冻结benchmark中的市场阶段定义。', '',
           '这是临界质量/疲劳筛选，不只是对旧count信号加延迟：N≤100可能长期只形成低态，N200等足量持续驱动才有机会让市场自身越过激发区。当前结果同时包含记忆、阈值反应、retain疲劳及两种输入输出量纲，不能归因为单一时滞。', '',
           '## 实际市场状态与诊断','',
           f"保存全部{market['markets']}市场×6000月×三商品的N/x/f/D/actual_D/I，float64保留x/f，N int32；NPZ压缩{market['compressed_bytes']:,}B。x/f是reaction+drive之后，I是同月冻结接收基准；D是offered，actual_D是clip/eps后的接受量，不当作地点净增长。",'',
           '|商品|峰值市场x|曾达20市场数|x≥20市场月|最高f|末月最高x|峰N|峰I|','|---|---|---|---|---|---|---|']
    for good,row in market['goods'].items():lines.append(f"|{good}|{row['peak_x']:.5f}|{row['markets_ever_x20']}|{row['market_months_x20']}|{row['peak_f']:.5f}|{row['final_max_x']:.5f}|{row['max_N']}|{row['max_I']:.6f}|")
    lines+=['','低态占比使用0<xM<20市场月/所有正xM市场月；输入占比使用该低态集合的基础I总和/全市场I总和，均不是地点人口比例。','', '|商品|低态/正态市场月占比|低态基础I份额|末月最高f|末月f>0市场数|','|---|---|---|---|---|']
    for good,row in market['goods'].items():lines.append(f"|{good}|{row['low_fraction_of_positive']}|{row['low_base_I_share']}|{row['final_max_f']:.5f}|{row['final_f_positive_markets']}|")
    lines+=['','地点服务实际offered（接收亲和/政策/B后、clamp前）与count对照：','', '|商品|前版offered总和|本轮offered总和|前版/本轮cold正服务次数|','|---|---|---|---|']
    for good,row in comparison['market_count']['goods'].items():
        previous=comparison['old_market_offer']['goods'][good]
        lines.append(f"|{good}|{previous['offered_total']:.6g}|{row['offered_total']:.6g}|{previous['cold_positive_services']}/{row['cold_positive_services']}|")
    lines+=['','![各商品峰值市场的真实月度强度/疲劳与热地点数](experiments/market_dynamic_state/market_state_peak_examples.png)','']
    lines+=['','[机器市场摘要](experiments/market_dynamic_state/market_state_summary.json)和原run的market_state_monthly.npz/metadata保留完整月序。统计逐月N及I配对，未插值成不存在的月状态。','',
            '## 完整目标与约束','', '|目标|count前版|dynamic本轮|本轮判定|','|---|---|---|---|']
    for row in inventory['formal']:
        if row['previous_date']!=row['actual_date'] or row['previous_status_zh']!=row['status_zh']:lines.append('|'+ '|'.join((row['id'],row['previous_date'],row['actual_date'],row['status_zh']))+'|')
    lines+=['','未达：'+', '.join(comparison['new_fit']['missing'])+'。完整50表列出所有项目，不以摘要替代。','']
    for row in inventory['negative_constraints']:lines.append(f"- {row['id']}：{row['status_zh']}；首次{row['previous_first_date'] or '—'}→{row['first_date'] or '—'}。")
    lines+=['','|K|本轮通过/失败/未判|前版通过/失败/未判|状态|','|---|---|---|---|']
    for row in inventory['conditional_benchmarks']:
        counts=lambda v:'/'.join(str(v[k]) for k in ('pass','fail','untriggered'))
        lines.append('|'+ '|'.join((row['id'],counts(row['case_counts']),counts(row['previous_case_counts']),row['status_zh']))+'|')
    lines+=['','接触x>0与风尚x20必须分别解读，低态连续市场输出可影响极微弱接触；没有逐目标通道消融，不把某个日期变化指定为单一市场因果。未判定不是通过，单R/S/seed0不代表多世界/多种子或实机验收。','',
            '## 验证与身份','',
            '66项preflight通过：真实checkpoint旧算子逐位对照legacy/count；市场neutral与归档地点反应逐位一致；真实2400月337节点/336初始hot闭环无后续外驱，市场确达20且最终点/市场/N归零，f不降、未调度哨兵不动。这是所测边界，不是证明任意网络/持续外驱都不可能保持正态。','',
            '动态候选专属热供体/冷点整链短检包含origin_front出口、NPZ和三商品annual/region/yemen/completed，NumPy标量/数组统一导出；实际full另有自己的原始档案，未拿fixture当试验。','',
            f"- run：`{protocol['candidate_run']}`；对照：`{protocol['comparison_run']}`。",
            f"- runtime：`{validation['runtime_hash']}`。",
            f"- result SHA：`{validation['result_sha256']}`。",
            f"- source_bundle SHA：`{validation['source_bundle_sha256']}`。",'',
            '[完整验证](experiments/market_dynamic_state/full_validation.json)、[配对comparison](experiments/market_dynamic_state/comparison.json)、[机制/启动60](60_Dynamic_Market_Strength_and_Fatigue.md)绑定同一配置和run。三商品各501帧全显示、owner和习俗与对照一致；保留count对照及更早H=.7/H1。市场状态额外O(M)推进、原计数全图扫描保留，不宣称实机性能优化。']
    (ROOT/'docs/design/obsession/61_Dynamic_Market_Full_Trial.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--publish', action='store_true');parser.add_argument('--protocol', default='full_protocol.json');args=parser.parse_args()
    protocol_path=DOCS/args.protocol;protocol=read(protocol_path);old,cfg=candidate(protocol);run=ROOT/protocol['candidate_run']
    m=read(run/'run_started.json');prior=read(old/'run_started.json');result=read(run/'result.json');previous=read(old/'result.json');done=read(run/'completed.json')
    assert m['config']==cfg and m['runtime_hash']==protocol['runtime_hash']==code_bundle()['runtime_hash']
    assert m['candidate_protocol_sha256']==sha(protocol_path) and done['manifest']==m
    assert done['service_complete'] and done['months']==result['end_month']==6000 and result['fit_only']
    assert result['params']==previous['params']
    for key in ('world_hash','graph_hash','profile_sha256','seed','months'):assert m[key]==prior[key]
    bundle=read(run/'source_bundle.json');assert sha(run/'source_bundle.json')==m['source_bundle_sha256']
    assert bundle['observer_source']['epsilon_experiment.py']['sha256']==protocol['observer_sha256']
    assert sha(run/'inputs/graph/eu5_1337.json')==m['graph_hash']
    receipt=read(DOCS/'preflight_validation.json');assert receipt['runtime_hash']==m['runtime_hash'] and receipt['tests']['passed']==66
    for name, expected in receipt['files'].items():assert sha(ROOT/name)==expected
    before_fit,before_rows=fit(previous);after_fit,after_rows=fit(result);by={r['id']:r for r in before_rows}
    graph=load_json(run/'inputs/graph/eu5_1337.json')
    def late(folder):
        row=read(folder/'yemen_monthly.json');return sum(v>0 for t,v in zip(row['months'],row['hot_counts']) if t>=3156)
    comparison=dict(scope='Independent neutral market x/f dynamics replace instantaneous count output; location model and count threshold/drive retained; single fixed candidate',old_fit=before_fit,new_fit=after_fit,fit_pairs=[dict(id=r['id'],old_year=by[r['id']]['simulated_year'],new_year=r['simulated_year'],old_error_months=by[r['id']]['error_months'],new_error_months=r['error_months']) for r in after_rows],old_coverage=coverage(old,graph),new_coverage=coverage(run,graph),old_relay_spans=relay_spans(old),new_relay_spans=relay_spans(run),old_source=source_summary(old),new_source=source_summary(run),old_regions=region_summary(old),new_regions=region_summary(run),old_violations=previous['violations'],new_violations=result['violations'],old_late_yemen=late(old),new_late_yemen=late(run),performance=dict(old_seconds=read(old/'completed.json')['elapsed_seconds'],new_seconds=done['elapsed_seconds'],old_U=previous['total_U'],new_U=result['total_U'],interpretation='Different trajectories, queue behavior and charged count scans; no isolated Jomini/CPU efficiency claim'),market_count=diagnostic_summary(run),old_market_offer=diagnostic_summary(old))
    staging=run/'replay';staging.mkdir(exist_ok=True)
    inventory=write_benchmarks(run,old,DOCS,staging)
    validation=dict(mode='full6000 independent dynamic market x/f trial',run=protocol['candidate_run'],comparison_run=protocol['comparison_run'],runtime_hash=m['runtime_hash'],source_bundle_sha256=sha(run/'source_bundle.json'),result_sha256=sha(run/'result.json'),months=6000,fit_only=True,service_complete=True,world_graph_profile_seed_exact=True,configuration_only_market_mode=True,test_evidence=receipt,goods={},market_count=comparison['market_count'])
    for good in GOODS:
        data=json.loads(gzip.decompress((run/f'annual_{good}.json.gz').read_bytes()));olddata=json.loads(gzip.decompress((old/f'annual_{good}.json.gz').read_bytes()))
        assert data['masked_nodes']==[] and data['nodes']==olddata['nodes'] and data['custom_nodes']==olddata['custom_nodes'] and data['custom_values']==olddata['custom_values']
        for key in ('frames','x_frames','fatigue_frames','owner_frames'):assert len(data[key])==501 and [r['month'] for r in data[key]]==[r['month'] for r in olddata[key]]
        custom=np.asarray(data['custom_nodes'],dtype=int)
        for i in range(501):
            owner=np.frombuffer(base64.b64decode(data['owner_frames'][i]['values_b64']),dtype='<i4');oldowner=np.frombuffer(base64.b64decode(olddata['owner_frames'][i]['values_b64']),dtype='<i4');x=np.frombuffer(base64.b64decode(data['x_frames'][i]['values_b64']),dtype='<u2');oldx=np.frombuffer(base64.b64decode(olddata['x_frames'][i]['values_b64']),dtype='<u2');f=np.frombuffer(base64.b64decode(data['fatigue_frames'][i]['values_b64']),dtype=np.uint8);stage=np.frombuffer(data['frames'][i]['stages'].encode(),dtype=np.uint8)
            assert np.array_equal(owner,oldowner) and len(x)==len(f)==len(stage)==len(owner)==data['nodes']
            assert np.all(x[owner<0]==0) and np.all(stage[owner<0]==97) and np.all((stage>=97)&(stage<=103))
            assert np.array_equal(x[custom],oldx[custom])
        validation['goods'][good]=dict(frames=501,mask=0,owners_exact=True,customs_unchanged=True)
        shutil.copyfile(run/f'annual_{good}.json.gz',staging/f'{good}.json.gz')
    # The prior root must still be the actual H.7 data before it becomes a comparison view.
    oldpage=REPLAY/'count_checkpoint'
    if not oldpage.exists():
        assert read(REPLAY.parent.parent/'current_published_run.json')['result_sha256']==protocol['parent_result_sha256']
        for good in GOODS:assert sha(REPLAY/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(REPLAY/'index.html').read_text(encoding='utf-8')
        map_source=REPLAY/'map.json.gz'
    else:
        for good in GOODS:assert sha(oldpage/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(oldpage/'original_index.html').read_text(encoding='utf-8');map_source=oldpage/'map.json.gz'
    version=validation['result_sha256'][:16]+'-market-dynamic';validation['cache_version']=version
    oldversion=read(old/'candidate_validation.json')['cache_version']
    html=template.replace(oldversion,version)
    html=re.sub(r'<title>.*?</title>','<title>市场强度与疲劳动态试验 · D=.001N / H=.7</title>',html,count=1)
    header="""<header><h1>市场独立强度与疲劳 · 动态试验 · H=.7</h1><p><a href="count_checkpoint/">查看用户选定count checkpoint对照</a> · <a href="hot_h07/">H=.7旧均值对照</a></p><p><a href="benchmarks.html?v=VERSION"><strong>完整35里程碑＋8负约束＋7条件及count前版差异</strong></a></p><p>每商品每市场独立x/f：neutral反应→D=.001N→连续I=.00168926*x，地点接收亲和/政策/竞争保留。月初N冻结，无同月地点反馈，不广播全市场；地点咖啡H=.7/J=.18保留。</p><p>R/S/seed0、6000月、fit-only。此为试验，不表示替代用户选定checkpoint或通过历史验收。</p><p id="parameters">dynamic market x/f · retain · T=.06 · fatigue_eps=.00175 / zero_cutoff=1e-5 · θ20</p><p class="sub">全市场真实月度x/f/N/D/I另存压缩原始诊断。</p><p id="status" role="status">正在载入…</p><p id="precision"></p></header>""".replace('VERSION',version)
    html=re.sub(r'<header>.*?</header>',lambda _:header,html,count=1,flags=re.S)
    (staging/'index.html').write_text(html,encoding='utf-8');shutil.copyfile(map_source,staging/'map.json.gz')
    if protocol.get('retry_of'):
        first_run=ROOT/protocol['retry_of'];first=read(first_run/'result.json')
        excluded={'elapsed_seconds','cache_file','code_snapshot','identity'}
        science={k:v for k,v in result.items() if k not in excluded}
        initial_science={k:v for k,v in first.items() if k not in excluded}
        assert science==initial_science, 'Retry changed scientific result fields beyond observer/path/timing metadata'
        validation['retry_scientific_equality']=dict(first_run=protocol['retry_of'],first_result_sha256=sha(first_run/'result.json'),exact=True,compared_fields=sorted(science),excluded_fields=sorted(excluded),reason='Original full physical result survived but export failed; new execution supplies its own complete frames')
        validation['export_fix_checks']=dict(tests='tools/obsession_sim/test_epsilon_export.py',tests_sha256=sha(ROOT/'tools/obsession_sim/test_epsilon_export.py'),passed=2,coverage='NumPy integer/float/bool/array plus real hot donor and cold receiver through full observer/annual/region/yemen/completed export')
    validation['causal_boundary']='Independent market reaction/fatigue driven by count replaces instantaneous count dose; all existing location/cold/subdelta/no-wake semantics retained. Not an isolated pure-lag comparison.'
    validation['dynamic_markets']=market_summary(run)
    write(DOCS/'market_state_summary.json',validation['dynamic_markets'])
    market_plot(run,validation['dynamic_markets'])
    raw_receipt=read(run/'observer_raw_receipt.json')
    for name, row in raw_receipt['files'].items():assert sha(ROOT/row['raw_sidecar'])==row['raw_sha256']==bundle['observer_source'][name]['sha256']
    validation['observer_raw_evidence']=raw_receipt
    validation['review_sources']={str(path.relative_to(ROOT)):sha(path) for path in (Path(__file__),ROOT/'tools/obsession_sim/remote_neighbor_review.py')}
    validation['files']={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in staging.iterdir() if p.is_file() and p.name!='validation.json'}
    write_report(inventory,comparison,validation,protocol)
    write(DOCS/'comparison.json',comparison);write(DOCS/'full_validation.json',validation);write(run/'candidate_validation.json',validation);write(staging/'validation.json',validation)
    if args.publish:
        if not oldpage.exists():
            oldpage.mkdir()
            for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):shutil.copyfile(REPLAY/name,oldpage/name)
            shutil.copyfile(oldpage/'index.html',oldpage/'original_index.html')
            oldhtml=(oldpage/'index.html').read_text(encoding='utf-8')
            oldhtml=re.sub(r'href="(hot_h07|any_hot_v2|any_hot_v1|normalized_continuous|p003_original_fatigue|baseline)/',r'href="../\1/',oldhtml)
            oldhtml=oldhtml.replace('</h1>','</h1><p><a href="../">查看当前市场动态试验</a></p>',1)
            (oldpage/'index.html').write_text(oldhtml,encoding='utf-8')
            saved=read(oldpage/'validation.json');saved['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);saved['navigation_update_only']=True;write(oldpage/'validation.json',saved)
            shutil.copyfile(REPLAY.parent.parent/'current_published_run.json',run/'parent_published_pointer.json')
        for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):
            temp=REPLAY/(name+'.new');shutil.copyfile(staging/name,temp);temp.replace(REPLAY/name)
        pointer=dict(kind='published dynamic-market experiment, not adopted user checkpoint',**inventory['producer'],animation_version=version,animation_url='http://127.0.0.1:8778/?v='+version,benchmarks_url='http://127.0.0.1:8778/benchmarks.html?v='+version,benchmarks_markdown=str((DOCS/'benchmarks.md').relative_to(ROOT)),benchmarks_json=str((DOCS/'benchmarks.json').relative_to(ROOT)),benchmark_totals=inventory['totals'],handoff='docs/design/obsession/61_Dynamic_Market_Full_Trial.md',standalone_reproduction_run=protocol['candidate_run'],comparison_raw_retired=False,comparison_animation_url='http://127.0.0.1:8778/count_checkpoint/',retired_playbacks=['any_hot_v1','normalized_continuous','p003_original_fatigue','baseline'])
        target=DOCS.parent/'current_published_run.json';temp=target.with_suffix('.json.new');write(temp,pointer);temp.replace(target)
    print(json.dumps(dict(validated=True,published=args.publish,fit=after_fit,cache_version=version,diagnostics=comparison['market_count']),ensure_ascii=False))

if __name__=='__main__': main()
