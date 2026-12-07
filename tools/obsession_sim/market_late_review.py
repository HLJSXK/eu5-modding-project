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
DOCS = ROOT/'docs/design/obsession/experiments/market_late_bridge'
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
        np.testing.assert_array_equal(a['D'],.003*a['N']);np.testing.assert_array_equal(a['delta_x'],np.diff(a['x'],axis=0,prepend=np.zeros((1,a['x'].shape[1]))));z=a['x']/100.;e0=96*z*z*(1-z);L=29524.5*z**4*(1-z)**8;t=np.clip((z-.2)/.1,0.,1.);w=t*t*(3.-2.*t);q=np.minimum(1.,np.maximum(-a['delta_x'],0.)/.01);expected=.20*np.maximum(a['delta_x'],0.)-((1.-w)*np.minimum(e0,L)+w*L)*q;np.testing.assert_array_equal(a['I'],expected);assert np.all(a['I']>=-128/9-1e-12);assert np.all((-a['I'])[(z<=.2)&(a['I']<0)] <= (e0*q)[(z<=.2)&(a['I']<0)]+1e-12)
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
    tables=[('35目标与用户最佳count的关系',['ID','本轮late','直接C96前版','用户最佳count'],blocks)]
    oldneg={r['id']:r for r in checkpoint['negative_constraints']};rows=[]
    for r in inventory['negative_constraints']:
        c=oldneg[r['id']];row=[r['id'],r['status_zh']+' / '+str(r['first_date'] or '—'),str(r['previous_first_date'] or '—'),c['status_zh']+' / '+str(c['first_date'] or '—')];rows.append(row);machine['negative'].append(dict(id=r['id'],candidate=row[1],dynamic_first=row[2],checkpoint=row[3]))
    tables.append(('8负约束与用户最佳count的关系',['ID','本轮late','C96首次','用户最佳count'],rows))
    oldk={r['id']:r for r in checkpoint['conditional_benchmarks']};rows=[]
    counts=lambda c:'/'.join(str(c[k]) for k in ('pass','fail','untriggered'))
    for r in inventory['conditional_benchmarks']:
        c=oldk[r['id']];row=[r['id'],r['status_zh']+' '+counts(r['case_counts']),r['previous_status']+' '+counts(r['previous_case_counts']),c['status_zh']+' '+counts(c['case_counts'])];rows.append(row);machine['conditional'].append(dict(id=r['id'],candidate=row[1],dynamic=row[2],checkpoint=row[3]))
    tables.append(('7K条件与用户最佳count的关系',['ID','本轮通过/失败/未判','C96前版','用户最佳count'],rows))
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
    t=inventory['totals'];old=comparison['old_fit'];best=inventory['checkpoint_relation']['checkpoint_totals'];version=validation['cache_version'];bridge=validation['actual_bridge']
    lines=['# 市场晚退潮：真实桥接完整试验','','2026-11-14。111项门禁后唯一6000月R/S/seed0、fit-only试验；只改全局负包络形状，D/up/q/原反应/邻接/正常调度不变，无地区特判。最佳checkpoint7bee0159/tag保留，不自动提交。','',f"[本轮动画](http://127.0.0.1:8778/?v={version}&autoplay=1) · [上一C96](http://127.0.0.1:8778/c96_calibration/) · [最佳count](http://127.0.0.1:8778/count_checkpoint/) · [完整50表与三方关系](experiments/market_late_bridge/benchmarks.md)。",'',f"正式24项：到达{old['reached']}→{t['reached']}，严格tol{old['within_tol']}→{t['within_tol']}，累计2tol{old['within_2tol']}→{t['within_2tol']}；最佳count为{best['reached']}/{best['within_tol']}/{best['within_2tol']}。到达、日期和桥接分别解释，未判不是通过。",'',
    '## 先证条件机制，再看真实世界','','11真实图节点条件probe保持m11/m10归属/正统亲和/私人反应/FIFO，不直接设接收者20。固定相同108个月月初hot Elhovo供体：C96让Hiambouli仅6个月hot、Sliven峰.755未到6；去负后Sliven109月到20、Tarnovo327月到20并持续热。same-initial分支另展示供体寿命内生缩短，不与固定暴露混称。late条件case仍能109/218/327月让Sliven/Tryavna/Tarnovo到20，下游最终冷却。', '',
    '这证明负项在给定有限供体/固定上游市场曲线条件下足以截断，不证明原全世界唯一因果。原C96只保存桥点annual，无法排除年间短hot；本次full有新actual observer，不能把旧年帧插值成月序。', '',
    '## 真实桥的月度结果','','![实际m11→m10桥月序、输入与资格](experiments/market_late_bridge/constantinople_bridge_monthly.png)','','市场11中心Constantinople、市场10中心Tarnovo。白x是实际首次月初sender资格；热图按真实月末x，边界线区分Hiambouli(m11)→Sliven(m10)。旧C96只以年度点/区间对照。底图是实际serve/选中witness与外来注入，选中witness不是唯一因果父节点。','', '|节点|月末首6|月末首20|首sender资格|hot最长连续月|首外来输入月|旧C96首次观测hot/前冷采样|','|---|---|---|---|---|---|---|']
    for name,r in bridge['nodes'].items():
        first=r['first_accepted_external'];interval=r['old_annual_hot_intervals'][0] if r['old_annual_hot_intervals'] else None
        longest=max((q['months'] for q in r['hot_segments']),default=0)
        lines.append(f"|{name}|{r['first_end6']}|{r['first_end20']}|{r['first_sender_qualified']}|{longest}|{first['month'] if first else '—'}|{interval}|" )
    lines+=['','|实际边|首源资格|首actual witness|接收首20|witness起连续源资格余窗|','|---|---|---|---|---|']
    for edge in bridge['edges']:lines.append(f"|{edge['source']}→{edge['target']}|{edge['first_source_eligible']}|{edge['first_actual_chosen_witness']}|{edge['first_target_end20']}|{edge['source_continuous_eligible_window_from_witness']}|")
    lines+=['','接收首20若早于本边actual witness，不可认定本边是首次路线；需同时看source事件/别的邻点/市场正量。完整bridge_monthly记录x反应前后、serve前后、B/资格、actual market/adj/source与witness，纯观察不改U/队列/RNG。', '',
    '### 数学负值与实质冷压分开','']
    for mid,r in bridge['markets'].items():lines.append(f"市场{mid}：首20={r['first20']}，首段峰={r['first_episode_peak']}，峰x={r['peak_x']:.5f}，maxN={r['max_N']}，minI={r['min_I']:.6g}；负诊断={r['negative_diagnostics']}。")
    lines+=['','原first I<0/120–240月cohort指标保留；|I|≥.18和累计负1/10仅说明幅度，不是新模型门槛，也不把微小负值当立即冷却。', '',
    '## 三城退潮/再热与日期','', '本轮与上一C96双方均为相同monthly grid，bestcount参照保原数据。']
    for city,r in validation['synchronization']['regions'].items():
        pair=r['monthly_pair'];oldcool=pair['c96_episode'].get('negative_onset_after_market_peak');newcool=r.get('negative_onset_after_market_peak');lines+=['',city+f"：同期hot峰{pair['c96_peak']:.2%}→{pair['candidate_peak']:.2%}。"]
        for label,cool in [('C96',oldcool),('late',newcool)]:
            if cool is None:lines.append(label+'无可判市场20负相位，N/A，不算退潮成功。');continue
            lines.append(f"{label}负前hot{cool['hot_cohort']}，120快照{cool['cohort_followup']['120']}，240快照{cool['cohort_followup']['240']}，首退出观测{cool['first_exit_lag_months']['observed']}、删失{cool['exit_right_censored']}；曾退出后再热{cool['observed_reheated_after_exit']}，120/240内{cool['reheated_within120']}/{cool['reheated_within240']}，再热删失{cool['reheat_right_censored']}。")
    lines+=['','日期配对指标（未达明确列出，不伪提升）：'+str(validation['timing_calibration']),'',
    '## 身份/机制边界','',
    'E0=96z²(1-z)，L=29524.5z4(1-z)8，w=smoothstep(clip((z-.2)/.1,0,1))，E=(1-w)min(E0,L)+wL，负I=-E*q。凸组合保峰≤128/9，z≤.2不强于E0，z≥.3采用late峰1/3；q/quiet/cold0。原D/up/市场和地点算子不动，只改负形状。', '',
    f"- run：`{protocol['candidate_run']}`；直接对照：`{protocol['comparison_run']}`。",f"- runtime：`{validation['runtime_hash']}`。",f"- result SHA：`{validation['result_sha256']}`。",f"- source_bundle SHA：`{validation['source_bundle_sha256']}`。",'',
    '[完整验证](experiments/market_late_bridge/full_validation.json)、[actual bridge](experiments/market_late_bridge/actual_bridge.json)、[同步/再热](experiments/market_late_bridge/synchronization.json)、[完整50表](experiments/market_late_bridge/benchmarks.md)、[机制66](66_Late_Negative_Bridge.md)。全世界改曲线会反馈改变N/贸易等，因此不把新旧差异都归于某一条边；不自动选为最佳或提交。']
    (ROOT/'docs/design/obsession/67_Late_Bridge_Full_Trial.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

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
    receipt=read(DOCS/'preflight_validation.json');assert receipt['runtime_hash']==m['runtime_hash'] and receipt['tests']['passed']==111
    for name, expected in receipt['files'].items():assert sha(ROOT/name)==expected
    before_fit,before_rows=fit(previous);after_fit,after_rows=fit(result);by={r['id']:r for r in before_rows}
    graph=load_json(run/'inputs/graph/eu5_1337.json')
    def late(folder):
        row=read(folder/'yemen_monthly.json');return sum(v>0 for t,v in zip(row['months'],row['hot_counts']) if t>=3156)
    comparison=dict(scope='Only uniform late negative envelope against C96 parent; D/up/q/reactions/scheduling/targets unchanged',old_fit=before_fit,new_fit=after_fit,fit_pairs=[dict(id=r['id'],old_year=by[r['id']]['simulated_year'],new_year=r['simulated_year'],old_error_months=by[r['id']]['error_months'],new_error_months=r['error_months']) for r in after_rows],old_coverage=coverage(old,graph),new_coverage=coverage(run,graph),old_relay_spans=relay_spans(old),new_relay_spans=relay_spans(run),old_source=source_summary(old),new_source=source_summary(run),old_regions=region_summary(old),new_regions=region_summary(run),old_violations=previous['violations'],new_violations=result['violations'],old_late_yemen=late(old),new_late_yemen=late(run),performance=dict(old_seconds=read(old/'completed.json')['elapsed_seconds'],new_seconds=done['elapsed_seconds'],old_U=previous['total_U'],new_U=result['total_U'],interpretation='Different trajectories, queue behavior and charged count scans; no isolated Jomini/CPU efficiency claim'),market_count=diagnostic_summary(run),old_market_offer=diagnostic_summary(old))
    staging=run/'replay';staging.mkdir(exist_ok=True)
    inventory=write_benchmarks(run,old,DOCS,staging);inventory=add_checkpoint_relation(inventory,DOCS,staging)
    validation=dict(mode='full6000 bounded market curve calibration trial',run=protocol['candidate_run'],comparison_run=protocol['comparison_run'],runtime_hash=m['runtime_hash'],source_bundle_sha256=sha(run/'source_bundle.json'),result_sha256=sha(run/'result.json'),months=6000,fit_only=True,service_complete=True,world_graph_profile_seed_exact=True,configuration_only_negative_shape=True,test_evidence=receipt,goods={},market_count=comparison['market_count'])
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
    oldpage=REPLAY/'c96_calibration'
    if not oldpage.exists():
        assert read(REPLAY.parent.parent/'current_published_run.json')['result_sha256']==protocol['parent_result_sha256']
        for good in GOODS:assert sha(REPLAY/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(REPLAY/'index.html').read_text(encoding='utf-8')
        map_source=REPLAY/'map.json.gz'
    else:
        for good in GOODS:assert sha(oldpage/f'{good}.json.gz')==sha(old/f'annual_{good}.json.gz')
        template=(oldpage/'original_index.html').read_text(encoding='utf-8');map_source=oldpage/'map.json.gz'
    version=validation['result_sha256'][:16]+'-market-late';validation['cache_version']=version
    oldversion=read(old/'candidate_validation.json')['cache_version']
    html=template.replace(oldversion,version)
    html=re.sub(r'<title>.*?</title>','<title>市场晚退潮桥接试验 · 同峰限 / 低态保护</title>',html,count=1)
    header="""<header><h1>市场晚退潮桥接试验 · 同峰限 / 低态保护</h1><p><a href="c96_calibration/">上一C96直接科学对照</a> · <a href="count_checkpoint/">用户最佳count checkpoint</a></p><p><a href="benchmarks.html?v=VERSION"><strong>完整35＋8＋7表与三方关系</strong></a></p><p>只后移负包络：D=.003N/up=.20/q不改，峰≤128/9，市场x≤20负幅不比C96强；无新热龄/地区特判/调度。实际桥点反应/服务/source/adj/witness已记录。</p><p>R/S/seed0、6000月fit-only；实验不自动取代checkpoint。旧C96地点仅年度点，新桥为真实月序。</p><p id="parameters">late blend · low-safe · D/up unchanged · no market wake</p><p class="sub">君士坦丁堡m11→Sliven/Tarnovo m10实际月度热图另存报告。</p><p id="status" role="status">正在载入…</p><p id="precision"></p></header>""".replace('VERSION',version)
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
    from .market_late_analysis import synchronization,plot_synchrony
    validation['synchronization']=synchronization(run,old)
    write(DOCS/'synchronization.json',validation['synchronization'])
    plot_synchrony(run,old,validation['synchronization'],DOCS/'market_late_locations.png')
    from .market_bridge_analysis import summarize as bridge_summary,plot as bridge_plot
    validation['actual_bridge']=bridge_summary(run,old)
    write(DOCS/'actual_bridge.json',validation['actual_bridge'])
    bridge_plot(run,old,validation['actual_bridge'],DOCS/'constantinople_bridge_monthly.png')
    write(DOCS/'market_state_summary.json',validation['signed_markets'])
    raw_receipt=read(run/'observer_raw_receipt.json')
    for name, row in raw_receipt['files'].items():assert sha(ROOT/row['raw_sidecar'])==row['raw_sha256']==bundle['observer_source'][name]['sha256']
    validation['observer_raw_evidence']=raw_receipt
    validation['review_sources']={str(path.relative_to(ROOT)):sha(path) for path in (Path(__file__),ROOT/'tools/obsession_sim/remote_neighbor_review.py',ROOT/'tools/obsession_sim/market_late_analysis.py',ROOT/'tools/obsession_sim/market_bridge_analysis.py')}
    validation['files']={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in staging.iterdir() if p.is_file() and p.name!='validation.json'}
    write_report(inventory,comparison,validation,protocol)
    write(DOCS/'comparison.json',comparison);write(DOCS/'full_validation.json',validation);write(run/'candidate_validation.json',validation);write(staging/'validation.json',validation)
    if args.publish:
        if not oldpage.exists():
            oldpage.mkdir()
            for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):shutil.copyfile(REPLAY/name,oldpage/name)
            shutil.copyfile(oldpage/'index.html',oldpage/'original_index.html')
            oldhtml=(oldpage/'index.html').read_text(encoding='utf-8')
            oldhtml=re.sub(r'href="(signed_phase|dynamic_level|count_checkpoint|hot_h07|any_hot_v2|any_hot_v1|normalized_continuous|p003_original_fatigue|baseline)/',r'href="../\1/',oldhtml)
            oldhtml=oldhtml.replace('</h1>','</h1><p><a href="../">查看当前市场晚退潮桥接试验</a></p>',1)
            (oldpage/'index.html').write_text(oldhtml,encoding='utf-8')
            saved=read(oldpage/'validation.json');saved['files']['index.html']=dict(sha256=sha(oldpage/'index.html'),bytes=(oldpage/'index.html').stat().st_size);saved['navigation_update_only']=True;write(oldpage/'validation.json',saved)
            shutil.copyfile(REPLAY.parent.parent/'current_published_run.json',run/'parent_published_pointer.json')
        for name in ('index.html','validation.json','map.json.gz','coffee.json.gz','tea.json.gz','tobacco.json.gz','benchmarks.html','benchmarks.md','benchmarks.json'):
            temp=REPLAY/(name+'.new');shutil.copyfile(staging/name,temp);temp.replace(REPLAY/name)
        pointer=dict(kind='published late-market bridge experiment, not adopted user checkpoint',**inventory['producer'],animation_version=version,animation_url='http://127.0.0.1:8778/?v='+version,benchmarks_url='http://127.0.0.1:8778/benchmarks.html?v='+version,benchmarks_markdown=str((DOCS/'benchmarks.md').relative_to(ROOT)),benchmarks_json=str((DOCS/'benchmarks.json').relative_to(ROOT)),benchmark_totals=inventory['totals'],handoff='docs/design/obsession/67_Late_Bridge_Full_Trial.md',standalone_reproduction_run=protocol['candidate_run'],comparison_raw_retired=False,comparison_animation_url='http://127.0.0.1:8778/c96_calibration/',checkpoint_animation_url='http://127.0.0.1:8778/count_checkpoint/',retired_playbacks=['any_hot_v1','normalized_continuous','p003_original_fatigue','baseline'])
        target=DOCS.parent/'current_published_run.json';temp=target.with_suffix('.json.new');write(temp,pointer);temp.replace(target)
    print(json.dumps(dict(validated=True,published=args.publish,fit=after_fit,cache_version=version,diagnostics=comparison['market_count']),ensure_ascii=False))

if __name__=='__main__': main()
