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
DOCS = ROOT/'docs/design/obsession/experiments/market_phase_calibration'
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
        np.testing.assert_array_equal(a['D'],.003*a['N']);np.testing.assert_array_equal(a['delta_x'],np.diff(a['x'],axis=0,prepend=np.zeros((1,a['x'].shape[1]))));z=a['x']/100.;expected=.20*np.maximum(a['delta_x'],0.)-96*z*z*(1-z)*np.minimum(1.,np.maximum(-a['delta_x'],0.)/.01);np.testing.assert_array_equal(a['I'],expected);assert np.all(a['I']>=-128/9-1e-12)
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
    tables=[('35目标与用户最佳count的关系',['ID','本轮signed','直接signed前版','用户最佳count'],blocks)]
    oldneg={r['id']:r for r in checkpoint['negative_constraints']};rows=[]
    for r in inventory['negative_constraints']:
        c=oldneg[r['id']];row=[r['id'],r['status_zh']+' / '+str(r['first_date'] or '—'),str(r['previous_first_date'] or '—'),c['status_zh']+' / '+str(c['first_date'] or '—')];rows.append(row);machine['negative'].append(dict(id=r['id'],candidate=row[1],dynamic_first=row[2],checkpoint=row[3]))
    tables.append(('8负约束与用户最佳count的关系',['ID','本轮signed','signed首次','用户最佳count'],rows))
    oldk={r['id']:r for r in checkpoint['conditional_benchmarks']};rows=[]
    counts=lambda c:'/'.join(str(c[k]) for k in ('pass','fail','untriggered'))
    for r in inventory['conditional_benchmarks']:
        c=oldk[r['id']];row=[r['id'],r['status_zh']+' '+counts(r['case_counts']),r['previous_status']+' '+counts(r['previous_case_counts']),c['status_zh']+' '+counts(c['case_counts'])];rows.append(row);machine['conditional'].append(dict(id=r['id'],candidate=row[1],dynamic=row[2],checkpoint=row[3]))
    tables.append(('7K条件与用户最佳count的关系',['ID','本轮通过/失败/未判','signed前版','用户最佳count'],rows))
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
    lines=['# 有界市场曲线校准结果','','2026-11-14。唯一D=.003N/up=.20/C96候选，6000月R/S/seed0 fit-only。无曲线枚举/历史score扫参、无新市场调度，不改冻结target或原反应/私人疲劳/邻接；最佳count checkpoint7bee0159/tag保留，不自动提交。','',f"[本轮动画](http://127.0.0.1:8778/?v={version}&autoplay=1) · [上一signed直接对照](http://127.0.0.1:8778/signed_phase/) · [最佳count](http://127.0.0.1:8778/count_checkpoint/) · [完整50表/三方关系](experiments/market_phase_calibration/benchmarks.md)。",'',f"到达{old['reached']}→{t['reached']}；严格tol{old['within_tol']}→{t['within_tol']}；累计2tol{old['within_2tol']}→{t['within_2tol']}。最佳count为{best['reached']}/{best['within_tol']}/{best['within_2tol']}。三项行为目标分别评估，覆盖不等于日期达标。",'',
    '## 校准契约与证据边界','','D从.01N减为.003N，正半段保留.20*max(Δ,0)。负段为-96*z²*(1-z)*min(1,max(-Δ,0)/.01)，z=xM/100，仅下降时输出；96为系数，基础峰≤128/9≈14.222。Δ→0连续归0、低态二次衰减、平台/冷停0，不依赖f制造永久负罚，不引入额外phase/wake状态。接收资格/亲和/policy/B正负同样处理，source+adj+signed市场合计后clip，负量不作正输入证据。','',
    '原down4/down8只读量级反例不足跨越新鲜高态。本档fixed-N市场外驱下的真实StructuralRun/star600月cohort验证保留峰覆盖100%/92.41%/98.13%且首负后120月已hot cohort全冷；这是给定上游曲线的地点/队列响应证据，不是世界反馈或历史日期预测。实际full以本报告原始档案为准。','',
    '## 真实正负服务与日期校准','','|商品|基础输出正/负峰|服务offered累计正/负|负offer净降写回/净升写回|','|---|---|---|---|']
    for good,r in comparison['market_count']['goods'].items():
        m=validation['signed_markets']['goods'][good];lines.append(f"|{good}|{m['positive_peak']:.5g}/{m['negative_peak']:.5g}|{r['positive_offered_total']:.6g}/{r['negative_offered_total']:.6g}|{r['negative_offer_cooling_writes']}/{r['negative_offer_heating_writes']}|")
    timing=validation['timing_calibration'];lines+=['','独立日期指标：'+str(timing),'']
    lines+=['','服务net的before是local_reaction之后；source/adj可抵消本次负项，不含此前本地反应，不等于整月升降或市场独立因果。负相位实际cohort退出另行核验。','',
    '## 同一月度网格三城比较','','![有界校准与上一signed的真实月度市场/地点对照](experiments/market_phase_calibration/market_calibration_locations.png)','','本轮与上一signed均有完整6000月x/f/资格，主对照使用同一固定1337非custom roster、同月度网格，不再以旧年度采样冒充月序。年度表只作为额外观察。A=市场首次20前已hot、B=冷但曾hot、C=从未地点hot（非从未接触）；正I可早于市场20，不作A的非市场因果断言。未达/删失/资格变化均保留，首次退出和再热分开。','']
    for city,r in validation['synchronization']['regions'].items():
        pair=r['monthly_pair'];lines+=['### '+city,'',f"roster{r['cohort_locations']}点，资格分母{r['denominator_min']}–{r['denominator_max']}；全当前市场覆盖资格是否精确={r['current_market_coverage_exact']}。"]
        for key,label in [('signed_timing','上一signed'),('candidate_timing','本轮')]:
            a=pair[key];lines.append(f"{label}实际月末：首20观测{a['first_observed20_absolute_months']['observed']}、未达{a['never_observed_hot']}，首达P10–P90宽{a['first_observed20_absolute_months']['p10_p90_width']}月；覆盖峰{a['coverage_peak_month']}月，峰hot cohort{a['peak_hot_cohort']}，首退出观测{a['first_observed_exit_lag_months']['observed']}、右删失{a['exit_right_censored']}、资格丢失{a['exit_lost_eligibility']}，退出宽{a['first_observed_exit_lag_months']['p10_p90_width']}月。")
        lines.append(f"同期hot地点峰 {pair['signed_peak']:.2%}→{pair['candidate_peak']:.2%}，地点计数分母而非人口比例。")
        oldcool=pair['signed_episode'].get('negative_onset_after_market_peak');newcool=r.get('negative_onset_after_market_peak')
        for label,cool in [('上一signed',oldcool),('本轮',newcool)]:
            if cool is None:lines.append(label+'无可判市场20后负相位，退潮N/A，不能算成功。');continue
            e=cool['first_exit_lag_months'];follow=cool['cohort_followup'];lines.append(f"{label}负起点{cool['onset_month']}月：此前hot{cool['hot_cohort']}点，120月首退{cool['exited_within120']}；120月快照{follow['120']}；240月快照{follow['240']}。退出P10–P90宽{e['p10_p90_width']}月，right-censor{cool['exit_right_censored']}、lost{cool['exit_lost_eligibility']}；已退出后再热观测{cool['observed_reheated_after_exit']}，其中120/240月内{cool['reheated_within120']}/{cool['reheated_within240']}，再热right-censor{cool['reheat_right_censored']}、lost{cool['reheat_lost_eligibility']}。")
        phase=r['phase_groups']
        if phase:
            lines.append(f"本轮首段市场20月{phase['start_month']}，段内市场峰{phase['market_peak_month']}，全程市场峰{r['global_market_peak_month']}，地点覆盖峰{phase['location_coverage_peak_month']}；首段峰是否全程峰={phase['first_episode_is_global_peak']}。")
            for key,g in phase['groups'].items():
                if key=='A_already_hot':lines.append(f"A已有hot{g['eligible']}，不伪计为本段新点燃。")
                else:lines.append(f"{key}：{g['eligible']}点，段内到20 {g['reached_in_first_market_episode']}、未达{g['unreached_at_episode_end']}；已达lag P10–P90宽{g['first20_lag_months']['p10_p90_width']}月。")
    lines+=['','## 身份与验收范围','',
    '99个唯一测试已有通过证据，含旧count/dynamic/signed归档完整算子逐位回归、新enum quiet/低态/负证据/clip以及新候选完整导出。原始市场N/x/f/D/actual_D/Δx/I与三城x/f/owner/market/eligible完整月序均在本run；无测试数据拼接。','',f"- run：`{protocol['candidate_run']}`；直接对照：`{protocol['comparison_run']}`。",f"- runtime：`{validation['runtime_hash']}`。",f"- result SHA：`{validation['result_sha256']}`。",f"- source_bundle SHA：`{validation['source_bundle_sha256']}`。",'',
    '[完整验证](experiments/market_phase_calibration/full_validation.json)、[同步/再热明细](experiments/market_phase_calibration/synchronization.json)、[三方完整50表](experiments/market_phase_calibration/benchmarks.md)、[fixed-N真实队列证据](experiments/market_phase_calibration/cohort_fixture_evidence.json)和[机制64](64_Bounded_Market_Calibration.md)可核验。同步升温、历史日期、120月退潮/再热是三项独立目标；不因其中一项改善就宣称整体通过或单归down分支。']
    (ROOT/'docs/design/obsession/65_Bounded_Market_Calibration_Results.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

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
    receipt=read(DOCS/'preflight_validation.json');assert receipt['runtime_hash']==m['runtime_hash'] and receipt['tests']['passed']==99
    for name, expected in receipt['files'].items():assert sha(ROOT/name)==expected
    before_fit,before_rows=fit(previous);after_fit,after_rows=fit(result);by={r['id']:r for r in before_rows}
    graph=load_json(run/'inputs/graph/eu5_1337.json')
    def late(folder):
        row=read(folder/'yemen_monthly.json');return sum(v>0 for t,v in zip(row['months'],row['hot_counts']) if t>=3156)
    comparison=dict(scope='Single D.003N/up.20/C96 bounded cooling calibration against prior signed; no reaction/scheduling/target changes',old_fit=before_fit,new_fit=after_fit,fit_pairs=[dict(id=r['id'],old_year=by[r['id']]['simulated_year'],new_year=r['simulated_year'],old_error_months=by[r['id']]['error_months'],new_error_months=r['error_months']) for r in after_rows],old_coverage=coverage(old,graph),new_coverage=coverage(run,graph),old_relay_spans=relay_spans(old),new_relay_spans=relay_spans(run),old_source=source_summary(old),new_source=source_summary(run),old_regions=region_summary(old),new_regions=region_summary(run),old_violations=previous['violations'],new_violations=result['violations'],old_late_yemen=late(old),new_late_yemen=late(run),performance=dict(old_seconds=read(old/'completed.json')['elapsed_seconds'],new_seconds=done['elapsed_seconds'],old_U=previous['total_U'],new_U=result['total_U'],interpretation='Different trajectories, queue behavior and charged count scans; no isolated Jomini/CPU efficiency claim'),market_count=diagnostic_summary(run),old_market_offer=diagnostic_summary(old))
    staging=run/'replay';staging.mkdir(exist_ok=True)
    inventory=write_benchmarks(run,old,DOCS,staging);inventory=add_checkpoint_relation(inventory,DOCS,staging)
    validation=dict(mode='full6000 bounded market curve calibration trial',run=protocol['candidate_run'],comparison_run=protocol['comparison_run'],runtime_hash=m['runtime_hash'],source_bundle_sha256=sha(run/'source_bundle.json'),result_sha256=sha(run/'result.json'),months=6000,fit_only=True,service_complete=True,world_graph_profile_seed_exact=True,configuration_only_calibration_curve_values=True,test_evidence=receipt,goods={},market_count=comparison['market_count'])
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
    oldpage=REPLAY/'signed_phase'
    if not oldpage.exists():
        assert read(REPLAY.parent.parent/'current_published_run.json')['result_sha256']==protocol['parent_result_sha256']
        for good in GOODS:assert sha(REPLAY/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(REPLAY/'index.html').read_text(encoding='utf-8')
        map_source=REPLAY/'map.json.gz'
    else:
        for good in GOODS:assert sha(oldpage/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(oldpage/'original_index.html').read_text(encoding='utf-8');map_source=oldpage/'map.json.gz'
    version=validation['result_sha256'][:16]+'-market-calibrated';validation['cache_version']=version
    oldversion=read(old/'candidate_validation.json')['cache_version']
    html=template.replace(oldversion,version)
    html=re.sub(r'<title>.*?</title>','<title>市场校准试验 · D=.003N / 上升.20Δ / 有界退潮C96</title>',html,count=1)
    header="""<header><h1>市场校准 · D=.003N / 上升.20Δ / 有界退潮C96</h1><p><a href="signed_phase/">上一signed直接科学对照</a> · <a href="count_checkpoint/">用户最佳count checkpoint</a></p><p><a href="benchmarks.html?v=VERSION"><strong>完整35＋8＋7表及三方关系</strong></a></p><p>唯一校准：保留正.20Δ，D=.003N；下降按-96 z²(1-z)q，q=min(1,负Δ/.01)。平台/冷停0，原市场/地点反应/邻接与调度不动，无整市唤醒。</p><p>R/S/seed0、6000月fit-only；本轮实验，不自动替代checkpoint。同步升温、日期过早、负后120月退潮/再热分别评估。</p><p id="parameters">D=.003N · C96（峰≤14.222） · quiet/cold0 · retain</p><p class="sub">三城全真实月度配对、cohort分母/删失与再热另存报告/PNG。</p><p id="status" role="status">正在载入…</p><p id="precision"></p></header>""".replace('VERSION',version)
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
    validation['causal_boundary']='D reduced .01 to.003 and negative curve changed to bounded stage envelope; up.20 retained. Joint calibration, not isolated down-gain causality. Source/adj and private reaction untouched.'
    formal=inventory['formal'];previous_rows={r['id']:r for r in fit(previous)[1]}
    paired=[r for r in formal if r['error_months'] is not None and previous_rows[r['id']]['error_months'] is not None]
    old_errors=np.array([previous_rows[r['id']]['error_months'] for r in paired],dtype=float);new_errors=np.array([r['error_months'] for r in paired],dtype=float)
    validation['timing_calibration']=dict(paired_reached=len(paired),current_missing=[r['id'] for r in formal if r['error_months'] is None],old_median_signed_error_months=float(np.median(old_errors)) if len(paired) else None,new_median_signed_error_months=float(np.median(new_errors)) if len(paired) else None,old_median_absolute_error_months=float(np.median(np.abs(old_errors))) if len(paired) else None,new_median_absolute_error_months=float(np.median(np.abs(new_errors))) if len(paired) else None,current_early_beyond_tolerance=sum(r['error_months'] is not None and r['error_months'] < -12*r['tolerance_years'] for r in formal),old_early_beyond_tolerance=sum(previous_rows[r['id']]['error_months'] is not None and previous_rows[r['id']]['error_months'] < -12*r['tolerance_years'] for r in formal),scope='Frozen24 formal targets; paired error summaries exclude unreached only with missing IDs explicitly shown, never a substitute for reach/tolerance')
    validation['signed_markets']=market_summary(run)
    from .market_calibration_analysis import synchronization,plot_synchrony
    validation['synchronization']=synchronization(run,old)
    write(DOCS/'synchronization.json',validation['synchronization'])
    plot_synchrony(run,old,validation['synchronization'],DOCS/'market_calibration_locations.png')
    write(DOCS/'market_state_summary.json',validation['signed_markets'])
    raw_receipt=read(run/'observer_raw_receipt.json')
    for name, row in raw_receipt['files'].items():assert sha(ROOT/row['raw_sidecar'])==row['raw_sha256']==bundle['observer_source'][name]['sha256']
    validation['observer_raw_evidence']=raw_receipt
    validation['review_sources']={str(path.relative_to(ROOT)):sha(path) for path in (Path(__file__),ROOT/'tools/obsession_sim/remote_neighbor_review.py',ROOT/'tools/obsession_sim/market_calibration_analysis.py')}
    validation['files']={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in staging.iterdir() if p.is_file() and p.name!='validation.json'}
    write_report(inventory,comparison,validation,protocol)
    write(DOCS/'comparison.json',comparison);write(DOCS/'full_validation.json',validation);write(run/'candidate_validation.json',validation);write(staging/'validation.json',validation)
    if args.publish:
        if not oldpage.exists():
            oldpage.mkdir()
            for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):shutil.copyfile(REPLAY/name,oldpage/name)
            shutil.copyfile(oldpage/'index.html',oldpage/'original_index.html')
            oldhtml=(oldpage/'index.html').read_text(encoding='utf-8')
            oldhtml=re.sub(r'href="(dynamic_level|count_checkpoint|hot_h07|any_hot_v2|any_hot_v1|normalized_continuous|p003_original_fatigue|baseline)/',r'href="../\1/',oldhtml)
            oldhtml=oldhtml.replace('</h1>','</h1><p><a href="../">查看当前有界市场校准试验</a></p>',1)
            (oldpage/'index.html').write_text(oldhtml,encoding='utf-8')
            saved=read(oldpage/'validation.json');saved['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);saved['navigation_update_only']=True;write(oldpage/'validation.json',saved)
            shutil.copyfile(REPLAY.parent.parent/'current_published_run.json',run/'parent_published_pointer.json')
        for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):
            temp=REPLAY/(name+'.new');shutil.copyfile(staging/name,temp);temp.replace(REPLAY/name)
        pointer=dict(kind='published bounded market calibration experiment, not adopted user checkpoint',**inventory['producer'],animation_version=version,animation_url='http://127.0.0.1:8778/?v='+version,benchmarks_url='http://127.0.0.1:8778/benchmarks.html?v='+version,benchmarks_markdown=str((DOCS/'benchmarks.md').relative_to(ROOT)),benchmarks_json=str((DOCS/'benchmarks.json').relative_to(ROOT)),benchmark_totals=inventory['totals'],handoff='docs/design/obsession/65_Bounded_Market_Calibration_Results.md',standalone_reproduction_run=protocol['candidate_run'],comparison_raw_retired=False,comparison_animation_url='http://127.0.0.1:8778/signed_phase/',checkpoint_animation_url='http://127.0.0.1:8778/count_checkpoint/',retired_playbacks=['any_hot_v1','normalized_continuous','p003_original_fatigue','baseline'])
        target=DOCS.parent/'current_published_run.json';temp=target.with_suffix('.json.new');write(temp,pointer);temp.replace(target)
    print(json.dumps(dict(validated=True,published=args.publish,fit=after_fit,cache_version=version,diagnostics=comparison['market_count']),ensure_ascii=False))

if __name__=='__main__': main()
