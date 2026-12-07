"""Validate and publish the registered full6000 market-count experiment against H.7."""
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
DOCS = ROOT/'docs/design/obsession/experiments/market_hot_count'
REPLAY = ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay'
GOODS = ('coffee', 'tea', 'tobacco')

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, d): p.write_text(json.dumps(d, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def diagnostic_summary(run):
    data=read(run/'market_count_diagnostics.json'); summary={}
    for good, rows in data['goods'].items():
        assert len(rows)==6000 and [r['month'] for r in rows]==list(range(6000))
        assert all(r['snapshot_month']==r['month'] for r in rows)
        peak=max(rows, key=lambda r:r['max_market_strength'])
        summary[good]=dict(services=sum(r['services'] for r in rows),positive_services=sum(r['positive_services'] for r in rows),cold_positive_services=sum(r['cold_positive_services'] for r in rows),offered_total=sum(r['offered_total'] for r in rows),max_offered=max(r['max_offered'] for r in rows),peak_market_strength=peak['max_market_strength'],peak_market_count=peak['max_count'],peak_market_month=peak['month'],max_total_hot_locations=max(r['hot_locations'] for r in rows))
    return dict(semantics=data['semantics'],goods=summary)

def write_report(inventory, comparison, validation, protocol):
    t=inventory['totals'];before=comparison['old_fit'];version=validation['cache_version']
    lines=['# 市场热地点计数完整试验', '', '2026-11-14。完成固定θ20/k=.001/H=.7的R/S/seed0、6000月试验；fit-only。没有扫参、修改target或宣称历史验收通过。', '',
           f"正式24项：到达{before['reached']}→{t['reached']}，严格容差{before['within_tol']}→{t['within_tol']}，累计两倍容差{before['within_2tol']}→{t['within_2tol']}。到达不是日期合格；当前互斥{t['within_tol']}严格/{t['within_2tol']-t['within_tol']}仅2tol/{t['reached']-t['within_2tol']}超2tol/{24-t['reached']}未达。", '',
           f"[本轮动画并播放](http://127.0.0.1:8778/?v={version}&autoplay=1) · [直接H=.7对照](http://127.0.0.1:8778/hot_h07/) · [完整35里程碑＋8negative＋7K表](experiments/market_hot_count/benchmarks.md) · [同版网页表](http://127.0.0.1:8778/benchmarks.html?v={version}) · [发布指针](experiments/current_published_run.json)。", '',
           '## 前后变化与边界', '', '|目标|H=.7父版|计数版|计数版判定|', '|---|---|---|---|']
    for row in inventory['formal']:
        if row['id'] in ('coffee_4','tea_4','tea_5','tea_9','tea_3','tea_8'):
            lines.append('|'+ '|'.join((row['id'],row['previous_date'],row['actual_date'],row['status_zh']))+'|')
    lines += ['', '接触x>0与风尚x≥20出现分化：俄国/英国茶接触显著提前，风尚日期更接近目标。接触判定对任何正强度敏感，新增冷点微量输入可影响它；本轮没有逐目标通道反事实，不能据此指定上述日期变化的唯一来源。', '',
              '这是计数替代旧均值、允许原队列冷点接收、正市场输入subdelta写回、停旧market wake的组合试验，不把结果完全归因于计数公式。其他配置保持H=.7；没有传统、疲劳恢复、事件缓存或实机实现。', '',
              '未达：'+', '.join(comparison['new_fit']['missing'])+'。完整表中holdout/输入/辅助项分别保留原评分边界；未评分不等于通过。', '', '## 负约束与条件benchmark', '']
    for row in inventory['negative_constraints']:
        lines.append(f"- {row['id']}：{row['status_zh']}；首次{row['previous_first_date'] or '—'}→{row['first_date'] or '—'}。")
    lines += ['', '|K|本轮通过/失败/未判|父版通过/失败/未判|状态|', '|---|---|---|---|']
    for row in inventory['conditional_benchmarks']:
        counts=lambda v:'/'.join(str(v[k]) for k in ('pass','fail','untriggered'))
        lines.append('|'+ '|'.join((row['id'],counts(row['case_counts']),counts(row['previous_case_counts']),row['status_zh']))+'|')
    lines += ['', '未形成有效判定不是通过。仍只有单R世界/单种子试验，未完成完整验收矩阵。', '', '## 计数输入诊断', '',
              '以下来自同run逐月observer。cold为服务前x<1；次数不是唯一地点数。offered是亲和/政策/B之后、饱和/eps之前的服务输入，不是净增长。计数仍是绝对地点数，不除人口/市场大小；没有新增全市场push。', '',
              '|商品|最大单市N|对应基础I|正输入服务次数|其中x<1|最大实际offered/次|', '|---|---|---|---|---|---|']
    for good,row in comparison['market_count']['goods'].items():
        lines.append(f"|{good}|{row['peak_market_count']}|{row['peak_market_strength']:.6g}|{row['positive_services']}|{row['cold_positive_services']}|{row['max_offered']:.6g}|")
    perf=comparison['performance']
    lines += ['', '[逐月/逐市场机器诊断](../../../tmp/'+protocol['candidate_run'].split('tmp/',1)[1]+'/market_count_diagnostics.json)及[comparison](experiments/market_hot_count/comparison.json)保留来源。', '',
              f"本轮{perf['new_seconds']:.2f}秒、U={perf['new_U']:,}；父版{perf['old_seconds']:.2f}秒、U={perf['old_U']:,}。轨迹、队列、observer及额外全图计数成本不同，未做隔离性能实验，不能推出Jomini效率。", '',
              '## 执行、归档与恢复', '',
              '首轮完整物理结果已保存，但观察器的NumPy int64统计在导出时失败，缺annual/region/yemen/completed。原失败run、source/manifest/result及错误日志完整保留，没有拼造completed。修复只涉及observer：统一NumPy scalar/array序列化、cold计数显式int、先导出核心数组。', '',
              '修后普通开局2月整链及显式热供体7348＋原队列冷点夹具均通过；三商品annual/region/yemen/diagnostics/completed可读回，原51项物理测试SHA继续匹配，新增2项导出测试通过。随后从同H=.7保存输入在独立retry目录重新跑满6000月。重试所有科学字段与首轮保存result精确相同；仅elapsed/cache_file/code_snapshot/identity元数据未纳入数值比较。', '',
              f"- 完整run：`{protocol['candidate_run']}`；直接对照：`{protocol['comparison_run']}`。",
              f"- runtime：`{validation['runtime_hash']}`。",
              f"- result SHA：`{validation['result_sha256']}`。",
              f"- source_bundle SHA：`{validation['source_bundle_sha256']}`。", '',
              '[完整验证](experiments/market_hot_count/full_validation.json)绑定独立full_protocol_retry1、配置、源码、图/世界、原51测试和导出修复。三商品各501帧、全地点可见、owner精确相同、固定习俗不变；旧H=.7数据和完整表已独立保留。observer原始CRLF字节另存sidecar并与原SHA逐项核对，未改科学归档。', '',
              '## 后续判断', '', '本轮改善部分风尚日期，但覆盖缺项和negative/K失败仍在。下一步优先解释微量接触与成熟风尚的时序差异，以及Italy同期覆盖、北欧茶和Guinea烟草各自瓶颈；不自动扫k或改变冻结目标。每次full继续交可见动画＋完整50表。']
    (ROOT/'docs/design/obsession/58_Market_Count_Full_Trial.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--publish', action='store_true');parser.add_argument('--protocol', default='full_protocol_retry1.json');args=parser.parse_args()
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
    receipt=read(DOCS/'validation.json');assert receipt['runtime_hash']==m['runtime_hash'] and receipt['tests']['passed']==51
    for name, expected in receipt['files'].items():assert sha(ROOT/name)==expected
    before_fit,before_rows=fit(previous);after_fit,after_rows=fit(result);by={r['id']:r for r in before_rows}
    graph=load_json(run/'inputs/graph/eu5_1337.json')
    def late(folder):
        row=read(folder/'yemen_monthly.json');return sum(v>0 for t,v in zip(row['months'],row['hot_counts']) if t>=3156)
    comparison=dict(scope='Market count replaces legacy mean input; count-only cold serviced recipients/subdelta writes; H.7 preserved; fixed k.001, threshold20',old_fit=before_fit,new_fit=after_fit,fit_pairs=[dict(id=r['id'],old_year=by[r['id']]['simulated_year'],new_year=r['simulated_year'],old_error_months=by[r['id']]['error_months'],new_error_months=r['error_months']) for r in after_rows],old_coverage=coverage(old,graph),new_coverage=coverage(run,graph),old_relay_spans=relay_spans(old),new_relay_spans=relay_spans(run),old_source=source_summary(old),new_source=source_summary(run),old_regions=region_summary(old),new_regions=region_summary(run),old_violations=previous['violations'],new_violations=result['violations'],old_late_yemen=late(old),new_late_yemen=late(run),performance=dict(old_seconds=read(old/'completed.json')['elapsed_seconds'],new_seconds=done['elapsed_seconds'],old_U=previous['total_U'],new_U=result['total_U'],interpretation='Different trajectories, queue behavior and charged count scans; no isolated Jomini/CPU efficiency claim'),market_count=diagnostic_summary(run))
    staging=run/'replay';staging.mkdir(exist_ok=True)
    inventory=write_benchmarks(run,old,DOCS,staging)
    validation=dict(mode='full6000 absolute market count trial',run=protocol['candidate_run'],comparison_run=protocol['comparison_run'],runtime_hash=m['runtime_hash'],source_bundle_sha256=sha(run/'source_bundle.json'),result_sha256=sha(run/'result.json'),months=6000,fit_only=True,service_complete=True,world_graph_profile_seed_exact=True,configuration_only_count_settings=True,test_evidence=receipt,goods={},market_count=comparison['market_count'])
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
    oldpage=REPLAY/'hot_h07'
    if not oldpage.exists():
        assert read(REPLAY.parent.parent/'current_published_run.json')['result_sha256']==protocol['parent_result_sha256']
        for good in GOODS:assert sha(REPLAY/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(REPLAY/'index.html').read_text(encoding='utf-8')
        map_source=REPLAY/'map.json.gz'
    else:
        for good in GOODS:assert sha(oldpage/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(oldpage/'original_index.html').read_text(encoding='utf-8');map_source=oldpage/'map.json.gz'
    version=validation['result_sha256'][:16]+'-market-count';validation['cache_version']=version
    oldversion=read(old/'candidate_validation.json')['cache_version']
    html=template.replace(oldversion,version).replace('咖啡已热持续试验 · H=.7 · θ20 / J=.18','市场绝对热地点计数试验 · k=.001 / θ20 / H=.7')
    header="""<header><h1>市场热地点计数 · k=.001 · θ20 · H=.7 · 传播动画</h1><p><a href="hot_h07/">查看直接H=.7旧均值市场输入对照</a> · <a href="any_hot_v2/">更早H1对照</a></p><p><a href="benchmarks.html?v=VERSION"><strong>完整benchmark：35里程碑＋8负约束＋7条件及H=.7差异</strong></a> · <a href="benchmarks.json?v=VERSION">JSON</a></p><p>三商品当前effective x≥20的有主非习俗地点绝对数×.001，替代旧人口均值internal；只在原正常服务节点接收，含排队冷点，不广播整个市场。接收亲和/政策/竞争保留，咖啡H=.7及原邻接机制保留。</p><p>仅R/S/seed0、6000月、fit-only；全部地点可查看，未宣称多世界/多种子或历史验收通过。</p><p id="parameters">市场计数 θ20 · k=.001；咖啡H=.7 / J=.18；茶烟草p=.003；retain</p><p class="sub">当前本轮计数试验；数据、完整成绩和指针绑定同一run。</p><p id="status" role="status">正在载入…</p><p id="precision"></p></header>""".replace('VERSION',version)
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
    validation['causal_boundary']='Joint count-mode change: mean replaced by absolute count, serviced cold recipients admitted, positive subdelta writes retained, legacy market wake disabled. This run does not isolate those contributions.'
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
            oldhtml=re.sub(r'href="(any_hot_v2|any_hot_v1|normalized_continuous|p003_original_fatigue|baseline)/',r'href="../\1/',oldhtml)
            oldhtml=oldhtml.replace('</h1>','</h1><p><a href="../">查看当前市场计数试验</a></p>',1)
            (oldpage/'index.html').write_text(oldhtml,encoding='utf-8')
            saved=read(oldpage/'validation.json');saved['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);saved['navigation_update_only']=True;write(oldpage/'validation.json',saved)
            shutil.copyfile(REPLAY.parent.parent/'current_published_run.json',run/'parent_published_pointer.json')
        for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):
            temp=REPLAY/(name+'.new');shutil.copyfile(staging/name,temp);temp.replace(REPLAY/name)
        pointer=dict(kind='published market-count experiment, not accepted working baseline',**inventory['producer'],animation_version=version,animation_url='http://127.0.0.1:8778/?v='+version,benchmarks_url='http://127.0.0.1:8778/benchmarks.html?v='+version,benchmarks_markdown=str((DOCS/'benchmarks.md').relative_to(ROOT)),benchmarks_json=str((DOCS/'benchmarks.json').relative_to(ROOT)),benchmark_totals=inventory['totals'],handoff='docs/design/obsession/58_Market_Count_Full_Trial.md',standalone_reproduction_run=protocol['candidate_run'],comparison_raw_retired=False,comparison_animation_url='http://127.0.0.1:8778/hot_h07/',retired_playbacks=['any_hot_v1','normalized_continuous','p003_original_fatigue','baseline'])
        target=DOCS.parent/'current_published_run.json';temp=target.with_suffix('.json.new');write(temp,pointer);temp.replace(target)
    print(json.dumps(dict(validated=True,published=args.publish,fit=after_fit,cache_version=version,diagnostics=comparison['market_count']),ensure_ascii=False))

if __name__=='__main__': main()
