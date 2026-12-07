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
import html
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
DOCS = ROOT/'docs/design/obsession/experiments/market_phase_output'
REPLAY = ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay'
GOODS = ('coffee', 'tea', 'tobacco')

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, d): p.write_text(json.dumps(d, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def diagnostic_summary(run):
    data=read(run/'market_count_diagnostics.json');summary={}
    for good,rows in data['goods'].items():
        assert len(rows)==6000 and [r['month'] for r in rows]==list(range(6000))
        summary[good]=dict(services=sum(r['services'] for r in rows),positive_services=sum(r['positive_services'] for r in rows),negative_services=sum(r.get('negative_services',0) for r in rows),cold_positive_services=sum(r['cold_positive_services'] for r in rows),positive_offered_total=sum(r.get('positive_offered_total',max(0.,r['offered_total'])) for r in rows),negative_offered_total=sum(r.get('negative_offered_total',0.) for r in rows),max_positive=max(r['max_offered'] for r in rows),min_negative=min(r.get('min_offered',0.) for r in rows),negative_offer_net_writes=sum(r.get('negative_offer_net_writes',0) for r in rows),negative_offer_cooling_writes=sum(r.get('negative_offer_cooling_writes',0) for r in rows),negative_offer_heating_writes=sum(r.get('negative_offer_heating_writes',0) for r in rows),net_delta_during_negative_offer=sum(r.get('net_delta_during_negative_offer',0.) for r in rows))
    return dict(semantics='Offered sign is separate from actual net storage change in the same service after local reaction; not whole-month change or isolated causal contribution',goods=summary)

def market_summary(run):
    meta=read(run/'market_state_metadata.json');path=run/'market_state_monthly.npz';assert sha(path)==meta['npz_sha256']
    data=np.load(path);assert np.array_equal(data['months'],np.arange(6000));summary={}
    for good in GOODS:
        a={field:data[good+'_'+field] for field in ('N','x','f','D','actual_D','I','delta_x')}
        for v in a.values():assert v.shape==(6000,len(meta['market_names'])) and np.all(np.isfinite(v))
        assert np.all((a['x']>=0)&(a['x']<=100)) and np.all((a['f']>=0)&(a['f']<=1)) and np.all(np.diff(a['f'],axis=0)>=0)
        np.testing.assert_array_equal(a['D'],.01*a['N']);np.testing.assert_array_equal(a['delta_x'],np.diff(a['x'],axis=0,prepend=np.zeros((1,a['x'].shape[1]))));np.testing.assert_array_equal(a['I'],.20*a['delta_x'])
        assert np.all(a['actual_D']>=0)
        month,market=map(int,np.unravel_index(np.argmax(a['x']),a['x'].shape));I=a['I']
        summary[good]=dict(peak_x=float(a['x'][month,market]),peak_month=month,peak_market_id=meta['market_names'][market],max_N=int(a['N'].max()),peak_f=float(a['f'].max()),final_max_x=float(a['x'][-1].max()),markets_ever20=int(np.any(a['x']>=20,axis=0).sum()),positive_peak=float(I.max()),negative_peak=float(I.min()),positive_integral=float(np.maximum(I,0).sum()),negative_integral=float(np.minimum(I,0).sum()),platform_nonzero_I=int(np.count_nonzero((a['delta_x']==0)&(I!=0))))
    return dict(phase=meta['phase'],markets=len(meta['market_names']),npz_sha256=sha(path),compressed_bytes=path.stat().st_size,goods=summary)

def add_checkpoint_relation(inventory,docs,staging):
    checkpoint=read(ROOT/'docs/design/obsession/experiments/market_hot_count/benchmarks.json')
    assert checkpoint['producer']['result_sha256']=='4738d6f2f4b5fdf8c01eae22c08d1766a5cbb5ec790b9c53b976be87b53b4b57'
    allrows=inventory['formal']+inventory['other_targets'];best={r['id']:r for r in checkpoint['formal']+checkpoint['other_targets']}
    blocks=[];machine=dict(checkpoint_producer=checkpoint['producer'],checkpoint_totals=checkpoint['totals'],targets=[],negative=[],conditional=[])
    for r in allrows:
        old=best[r['id']];row=[r['id'],str(r.get('actual_date','—'))+' / '+r['status_zh'],str(r.get('previous_date','—'))+' / '+r.get('previous_status_zh','未评分'),str(old.get('actual_date','—'))+' / '+old['status_zh']];machine['targets'].append(dict(id=r['id'],candidate=row[1],dynamic=row[2],checkpoint=row[3]));blocks.append(row)
    tables=[('35目标与用户最佳count的关系',['ID','本轮signed','直接dynamic前版','用户最佳count'],blocks)]
    oldneg={r['id']:r for r in checkpoint['negative_constraints']};rows=[]
    for r in inventory['negative_constraints']:
        c=oldneg[r['id']];row=[r['id'],r['status_zh']+' / '+str(r['first_date'] or '—'),str(r['previous_first_date'] or '—'),c['status_zh']+' / '+str(c['first_date'] or '—')];rows.append(row);machine['negative'].append(dict(id=r['id'],candidate=row[1],dynamic_first=row[2],checkpoint=row[3]))
    tables.append(('8负约束与用户最佳count的关系',['ID','本轮signed','dynamic首次','用户最佳count'],rows))
    oldk={r['id']:r for r in checkpoint['conditional_benchmarks']};rows=[]
    counts=lambda c:'/'.join(str(c[k]) for k in ('pass','fail','untriggered'))
    for r in inventory['conditional_benchmarks']:
        c=oldk[r['id']];row=[r['id'],r['status_zh']+' '+counts(r['case_counts']),r['previous_status']+' '+counts(r['previous_case_counts']),c['status_zh']+' '+counts(c['case_counts'])];rows.append(row);machine['conditional'].append(dict(id=r['id'],candidate=row[1],dynamic=row[2],checkpoint=row[3]))
    tables.append(('7K条件与用户最佳count的关系',['ID','本轮通过/失败/未判','dynamic前版','用户最佳count'],rows))
    inventory['checkpoint_relation']=machine
    for directory in (docs,staging):
        md='';web=''
        for title,headers,rows in tables:
            md+='\n\n## '+title+'\n\n|'+'|'.join(headers)+'|\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('|'+'|'.join(r)+'|' for r in rows)+'\n'
            web+='<h2>'+html.escape(title)+'</h2><table><tr>'+''.join('<th>'+html.escape(h)+'</th>' for h in headers)+'</tr>'+''.join('<tr>'+''.join('<td>'+html.escape(v)+'</td>' for v in r)+'</tr>' for r in rows)+'</table>'
        path=directory/'benchmarks.md';path.write_text(path.read_text(encoding='utf-8')+md,encoding='utf-8')
        path=directory/'benchmarks.html';path.write_text(path.read_text(encoding='utf-8').replace('</html>',web+'</html>'),encoding='utf-8');write(directory/'benchmarks.json',inventory)
    return inventory

def write_report(inventory,comparison,validation,protocol):
    t=inventory['totals'];old=comparison['old_fit'];best=inventory['checkpoint_relation']['checkpoint_totals'];version=validation['cache_version']
    lines=['# 市场升温/退潮的有符号曲线试验','','2026-11-14。单档D=.01N、I=.20ΔxM，6000月R/S/seed0 fit-only；市场/地点反应、原邻接与调度不变。不新增整市调度、不扫参、不自动提交，最佳count checkpoint7bee0159保持。','',f"[本轮动画](http://127.0.0.1:8778/?v={version}&autoplay=1) · [直接dynamic前版](http://127.0.0.1:8778/dynamic_level/) · [最佳count checkpoint](http://127.0.0.1:8778/count_checkpoint/) · [完整50表及三方关系](experiments/market_phase_output/benchmarks.md)。",'',f"到达{old['reached']}→{t['reached']}，严格tol{old['within_tol']}→{t['within_tol']}，累计2tol{old['within_2tol']}→{t['within_2tol']}；最佳count为{best['reached']}/{best['within_tol']}/{best['within_2tol']}。到达不是日期合格，未评分/未判不是通过。",'',
           '## 曲线与边界','','每月同一市场完成neutral reaction＋驱动后的xM与上月相减，I=.20ΔxM：上升正、下降负、平台/冷停0，不按retain f施加永久负罚。D从.001N变为.01N是既定单档曲线量级变化，其余算子和h/T/疲劳率不动。接收亲和/policy/(1+B)正负同门控，source+adj+signed市场合计后统一clip0..100/zero_cutoff。负小量也保留真实写回，再用原节点/邻接notify；无全市场push。', '',
           '负冷却不加入inputs_this_month正接触/商人/K记录。只在原来实际服务的地点作用，未调度地点不会因市场输出自动更新；因此曲线更强也不能保证全市场所有地点严格同步。商人/事件/条件仍用原shared聚合，新曲线仅改内部I。', '',
           '## 实际正负服务与市场状态','','|商品|基础I峰正/负|服务offered累计正/负|负offer服务内净降写回/净升写回|','|---|---|---|---|']
    for good,r in comparison['market_count']['goods'].items():
        m=validation['signed_markets']['goods'][good];lines.append(f"|{good}|{m['positive_peak']:.6g}/{m['negative_peak']:.6g}|{r['positive_offered_total']:.6g}/{r['negative_offered_total']:.6g}|{r['negative_offer_cooling_writes']}/{r['negative_offer_heating_writes']}|")
    lines+=['','offered是接收修正后、clamp前的分量；net写回是本次serve在本地反应之后的存储前后变化，可能被source/adj抵消，不等于整月净降或市场独立因果。','',
            '## London/Lisbon/Venice同步','','![市场正负输出、真实地点月序及公平年度对照](experiments/market_phase_output/market_phase_locations.png)','','左列市场x及有符号I；中列新run真实地点月度x，含仍冷地点；右列两版同年度网格的地点x≥20占比。旧版年度hot使用未量化stage>=d及owner资格，不以uint16强度bin假定20，也不插值旧月序。占比按地点数非人口；发生membership变化时仅声称明确固定cohort，不能偷换全当前市场分母。','','市场首次xM20热段只是分组锚点，正I可在此前已作用。A=到20前已hot，B=冷但曾hot，C=从未地点hot（不等于从未接触）；A不列入新的首热分散，未达不从分母消失。市场x峰与地点覆盖峰分别记录，下降标记为市场峰后首次I<0，不把20边界当真正冷却起点。','']
    for city,r in validation['synchronization']['regions'].items():
        lines += ['### '+city,'',f"cohort {r['cohort_locations']}点，资格分母{r['denominator_min']}–{r['denominator_max']}；market峰{r['market_peak']:.3f}，同期hot地点峰{r['peak_simultaneous_hot_fraction']:.2%}，前版/本轮同年度峰{r['annual_pair']['dynamic_peak']:.2%}/{r['annual_pair']['current_peak']:.2%}。"]
        phase=r['phase_groups']
        if phase:
            lines.append(f"市场首20月{phase['start_month']}，市场峰月{phase['market_peak_month']}，地点覆盖峰月{phase['location_coverage_peak_month']}，首负I月{phase['first_negative_output_after_market_peak']}；正输出首月{r['first_positive_output_month']}。")
            for key,g in phase['groups'].items():
                if key=='A_already_hot':lines.append(f"- A到20前已hot：{g['eligible']}点；不伪计为本段新点燃。")
                else:lines.append(f"- {key}：{g['eligible']}点中本段到20 {g['reached_in_first_market_episode']}、未达{g['unreached_at_episode_end']}；已达lag P10–P90宽{g['first20_lag_months']['p10_p90_width']}月，IQR{g['first20_lag_months']['iqr']}月。")
            e=phase['first_exit_after_peak_months'];lines.append(f"覆盖峰hot cohort {phase['peak_hot_cohort']}点，首退出观测{e['observed']}、右删失{phase['exit_right_censored']}、失去资格{phase['exit_lost_eligibility']}，已观测退出P10–P90宽{e['p10_p90_width']}月。")
        else:lines.append('本轮市场从未达20，热段分组N/A；不伪设phase0。')
        for field,label in [('negative_onset_any','最早任意负I'),('negative_onset_after_market_peak','市场峰后首负I')]:
            cool=r.get(field)
            if cool:
                e=cool['first_exit_lag_months'];lines.append(f"{label}月{cool['onset_month']}前hot cohort {cool['hot_cohort']}点，退出观测{e['observed']}、右删失{cool['exit_right_censored']}、失资格{cool['exit_lost_eligibility']}，退出P10–P90宽{e['p10_p90_width']}月；12/60/120月剩余hot/原cohort={cool['cohort_followup']}。")
        for key,label in [('dynamic','前版'),('candidate','本轮')]:
            a=r['annual_timing'][key];lines.append(f"{label}公平年度：首次观测hot {a['first_observed20_absolute_months']['observed']}点、从未hot {a['never_observed_hot']}；首达P10–P90宽{a['first_observed20_absolute_months']['p10_p90_width']}月；峰cohort首观测退出{a['first_observed_exit_lag_months']['observed']}/{a['peak_hot_cohort']}、右删失{a['exit_right_censored']}，退出宽{a['first_observed_exit_lag_months']['p10_p90_width']}月。")
        lines.append('以上年度是观测分散，不是精确月事件；新月度与旧年度不混称同一精度。')
    lines+=['','## 验证和身份','', '89个唯一测试已有通过证据，包括原50c结构/核心/反应的旧模式80月逐位对照、正负clip/小量写回/门控/证据隔离，以及正负热fixture全候选出口。全月市场N/x/f/D/Δx/I和三城地点x/f/owner/market/eligible保存在本run压缩NPZ；所有节点与帧由该次6000月真实执行产生。', '',f"- run：`{protocol['candidate_run']}`；直接对照：`{protocol['comparison_run']}`。",f"- runtime：`{validation['runtime_hash']}`。",f"- result SHA：`{validation['result_sha256']}`。",f"- source_bundle SHA：`{validation['source_bundle_sha256']}`。",'', '[完整验证](experiments/market_phase_output/full_validation.json)、[同步明细](experiments/market_phase_output/synchronization.json)、[配对comparison](experiments/market_phase_output/comparison.json)、[机制62](62_Signed_Market_Phase_Output.md)绑定同一run。最佳count判断不自动改变，冻结targets不改。']
    (ROOT/'docs/design/obsession/63_Signed_Market_Full_Trial.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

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
    receipt=read(DOCS/'preflight_validation.json');assert receipt['runtime_hash']==m['runtime_hash'] and receipt['tests']['passed']==89
    for name, expected in receipt['files'].items():assert sha(ROOT/name)==expected
    before_fit,before_rows=fit(previous);after_fit,after_rows=fit(result);by={r['id']:r for r in before_rows}
    graph=load_json(run/'inputs/graph/eu5_1337.json')
    def late(folder):
        row=read(folder/'yemen_monthly.json');return sum(v>0 for t,v in zip(row['months'],row['hot_counts']) if t>=3156)
    comparison=dict(scope='Single signed curve candidate D.01N/I.20delta market x; reaction/location/adjacency/scheduling unchanged',old_fit=before_fit,new_fit=after_fit,fit_pairs=[dict(id=r['id'],old_year=by[r['id']]['simulated_year'],new_year=r['simulated_year'],old_error_months=by[r['id']]['error_months'],new_error_months=r['error_months']) for r in after_rows],old_coverage=coverage(old,graph),new_coverage=coverage(run,graph),old_relay_spans=relay_spans(old),new_relay_spans=relay_spans(run),old_source=source_summary(old),new_source=source_summary(run),old_regions=region_summary(old),new_regions=region_summary(run),old_violations=previous['violations'],new_violations=result['violations'],old_late_yemen=late(old),new_late_yemen=late(run),performance=dict(old_seconds=read(old/'completed.json')['elapsed_seconds'],new_seconds=done['elapsed_seconds'],old_U=previous['total_U'],new_U=result['total_U'],interpretation='Different trajectories, queue behavior and charged count scans; no isolated Jomini/CPU efficiency claim'),market_count=diagnostic_summary(run),old_market_offer=diagnostic_summary(old))
    staging=run/'replay';staging.mkdir(exist_ok=True)
    inventory=write_benchmarks(run,old,DOCS,staging);inventory=add_checkpoint_relation(inventory,DOCS,staging)
    validation=dict(mode='full6000 signed market phase output trial',run=protocol['candidate_run'],comparison_run=protocol['comparison_run'],runtime_hash=m['runtime_hash'],source_bundle_sha256=sha(run/'source_bundle.json'),result_sha256=sha(run/'result.json'),months=6000,fit_only=True,service_complete=True,world_graph_profile_seed_exact=True,configuration_only_drive_and_output_curve=True,test_evidence=receipt,goods={},market_count=comparison['market_count'])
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
    oldpage=REPLAY/'dynamic_level'
    if not oldpage.exists():
        assert read(REPLAY.parent.parent/'current_published_run.json')['result_sha256']==protocol['parent_result_sha256']
        for good in GOODS:assert sha(REPLAY/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(REPLAY/'index.html').read_text(encoding='utf-8')
        map_source=REPLAY/'map.json.gz'
    else:
        for good in GOODS:assert sha(oldpage/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(oldpage/'original_index.html').read_text(encoding='utf-8');map_source=oldpage/'map.json.gz'
    version=validation['result_sha256'][:16]+'-market-phase';validation['cache_version']=version
    oldversion=read(old/'candidate_validation.json')['cache_version']
    html=template.replace(oldversion,version)
    html=re.sub(r'<title>.*?</title>','<title>市场升温与退潮脉冲试验 · D=.01N / I=.20Δx</title>',html,count=1)
    header="""<header><h1>市场升温与退潮脉冲 · D=.01N / I=.20Δx</h1><p><a href="dynamic_level/">直接dynamic正输出前版</a> · <a href="count_checkpoint/">用户最佳count checkpoint</a></p><p><a href="benchmarks.html?v=VERSION"><strong>完整35＋8＋7表、dynamic差异及最佳count关系</strong></a></p><p>市场反应/地点/原调度不变；只改D数值和输出曲线。市场上升正I、下降负I、平台冷停0；仅原正常服务节点接收，不全市唤醒。source+邻接+signed市场合计后统一clip；负冷却不作正接触证据。</p><p>R/S/seed0、6000月fit-only；本轮实验，不自动替代checkpoint。</p><p id="parameters">D=.01N · I=.20Δmarket-x · retain · 原coffee H=.7/J=.18</p><p class="sub">三城真实地点月度同步与公平旧年度对照另存报告/PNG。</p><p id="status" role="status">正在载入…</p><p id="precision"></p></header>""".replace('VERSION',version)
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
    validation['causal_boundary']='D tenfold and signed delta-output are the single joint curve candidate; underlying reaction and scheduling remain fixed. Net writes are observed service changes, not isolated causal allocations.'
    validation['signed_markets']=market_summary(run)
    from .market_phase_analysis import synchronization,plot_synchrony
    validation['synchronization']=synchronization(run,old)
    write(DOCS/'synchronization.json',validation['synchronization'])
    plot_synchrony(run,old,validation['synchronization'],DOCS/'market_phase_locations.png')
    write(DOCS/'market_state_summary.json',validation['signed_markets'])
    raw_receipt=read(run/'observer_raw_receipt.json')
    for name, row in raw_receipt['files'].items():assert sha(ROOT/row['raw_sidecar'])==row['raw_sha256']==bundle['observer_source'][name]['sha256']
    validation['observer_raw_evidence']=raw_receipt
    validation['review_sources']={str(path.relative_to(ROOT)):sha(path) for path in (Path(__file__),ROOT/'tools/obsession_sim/remote_neighbor_review.py',ROOT/'tools/obsession_sim/market_phase_analysis.py')}
    validation['files']={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in staging.iterdir() if p.is_file() and p.name!='validation.json'}
    write_report(inventory,comparison,validation,protocol)
    write(DOCS/'comparison.json',comparison);write(DOCS/'full_validation.json',validation);write(run/'candidate_validation.json',validation);write(staging/'validation.json',validation)
    if args.publish:
        if not oldpage.exists():
            oldpage.mkdir()
            for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):shutil.copyfile(REPLAY/name,oldpage/name)
            shutil.copyfile(oldpage/'index.html',oldpage/'original_index.html')
            oldhtml=(oldpage/'index.html').read_text(encoding='utf-8')
            oldhtml=re.sub(r'href="(count_checkpoint|hot_h07|any_hot_v2|any_hot_v1|normalized_continuous|p003_original_fatigue|baseline)/',r'href="../\1/',oldhtml)
            oldhtml=oldhtml.replace('</h1>','</h1><p><a href="../">查看当前signed市场脉冲试验</a></p>',1)
            (oldpage/'index.html').write_text(oldhtml,encoding='utf-8')
            saved=read(oldpage/'validation.json');saved['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);saved['navigation_update_only']=True;write(oldpage/'validation.json',saved)
            shutil.copyfile(REPLAY.parent.parent/'current_published_run.json',run/'parent_published_pointer.json')
        for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):
            temp=REPLAY/(name+'.new');shutil.copyfile(staging/name,temp);temp.replace(REPLAY/name)
        pointer=dict(kind='published signed-market phase experiment, not adopted user checkpoint',**inventory['producer'],animation_version=version,animation_url='http://127.0.0.1:8778/?v='+version,benchmarks_url='http://127.0.0.1:8778/benchmarks.html?v='+version,benchmarks_markdown=str((DOCS/'benchmarks.md').relative_to(ROOT)),benchmarks_json=str((DOCS/'benchmarks.json').relative_to(ROOT)),benchmark_totals=inventory['totals'],handoff='docs/design/obsession/63_Signed_Market_Full_Trial.md',standalone_reproduction_run=protocol['candidate_run'],comparison_raw_retired=False,comparison_animation_url='http://127.0.0.1:8778/dynamic_level/',checkpoint_animation_url='http://127.0.0.1:8778/count_checkpoint/',retired_playbacks=['any_hot_v1','normalized_continuous','p003_original_fatigue','baseline'])
        target=DOCS.parent/'current_published_run.json';temp=target.with_suffix('.json.new');write(temp,pointer);temp.replace(target)
    print(json.dumps(dict(validated=True,published=args.publish,fit=after_fit,cache_version=version,diagnostics=comparison['market_count']),ensure_ascii=False))

if __name__=='__main__': main()
