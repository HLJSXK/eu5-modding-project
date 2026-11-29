"""Validate, compare and export the explicit single ownership-off J1517 diagnosis."""
from pathlib import Path
from copy import deepcopy
import argparse, base64, gzip, hashlib, json, re, shutil, sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import numpy as np
from . import remote_neighbor_review as benchmarks
from .graph import load_json
from .metrics import resolve_nodes
from .worlds import Timeline
from .structural import model_params
ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT/'docs/design/obsession/experiments/ownership_off_j1517_20261116'
BASE = ROOT/'tmp/j1517_play_20261116'
REPLAY = ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay'
GOODS = ('coffee', 'tea', 'tobacco')

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, v): p.write_text(json.dumps(v, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def date(month): return '未达' if month is None else f'{1337+month//12}-{month%12+1:02d}'
def payload(folder, good): return json.loads(gzip.decompress((folder/f'annual_{good}.json.gz').read_bytes()))

def protection():
    protected=read(DOCS/'protected_before.json')
    for name,row in protected.items():
        assert sha(ROOT/name)==row['sha256'] and (ROOT/name).stat().st_size==row['bytes'], name
    return dict(protected_files=len(protected),baseline_files=49,baseline_bytes=167921430,all_exact=True)

def annual_egypt(folder, graph):
    """Separate annual holdout observation; never a formal score or monthly date."""
    inputs=folder/'inputs/registered_world';priors=read(inputs/'world_priors.json')
    base=read(folder/'inputs/R_base.json');base=base.get('snapshot',base)
    timeline=Timeline(graph,[base],kind='R',facts=read(inputs/'world_facts.json')['facts'],seed=0,
                      faith_groups=read(inputs/'faith_groups.json'),omit_wc=True,
                      residency_power=priors['foreign_share_quantiles'][priors['r_common_share_quantile']])
    assert timeline.hash==read(folder/'run_started.json')['world_hash']
    target=next(r for r in read(inputs/'regional_targets.json')['targets'] if r['id']=='coffee_2')
    nodes=resolve_nodes(graph,target);data=payload(folder,'coffee');series=[]
    for frame in data['frames']:
        state,_=timeline.at(frame['month']);weights=state.population[nodes]
        # Stage strings preserve exact x>=20 classification, unlike quantized x.
        codes=np.frombuffer(frame['stages'].encode('ascii'),dtype=np.uint8)
        assert np.all((codes>=ord('a'))&(codes<=ord('n')))
        hot=(codes[nodes]-ord('a'))%7>=3
        total=float(weights.sum());attained=float(weights[hot].sum())
        series.append(dict(month=frame['month'],share=attained/total if total else 0.,total_population=total,attained_population=attained))
    first=next((r['month'] for r in series if r['share']>=.5),None)
    return dict(id='coffee_2',selector=target['where'],split=target['split'],scored=False,first_observed_annual_month=first,first_observed_annual_date=date(first),peak_observed_share=max(r['share'] for r in series),series=series,semantics='Annual diagnostic: exact stage x>=20, contemporaneous timeline population, simultaneous >=50%; not true monthly first date, not holdout score')

def remote_city(folder, node):
    events=[e for e in read(folder/'inputs.json') if e['good']=='coffee' and e['node']==node]
    row=read(folder/'relay_monthly.json')[str(node)];x=np.asarray(row['x'])[:,row['nodes'].index(node)]
    assert row['months']==list(range(len(x)))
    hits=np.flatnonzero(x>=20);first=int(row['months'][int(hits[0])]) if len(hits) else None
    return dict(first20=first,first20_date=date(first),positive_external_by_kind={kind:sum(e['kind']==kind and e['accepted'] and e['actual_delta']>0 for e in events) for kind in ('contact','ownership','event')},role='Return spillover observation only; not Yemen land-front calibration')

def channel_evidence(folder):
    result=read(folder/'result.json');inputs=read(folder/'inputs.json');market=read(folder/'market_count_diagnostics.json')['goods'];adj=read(folder/'any_hot_audit.json')['goods'];signal=read(folder/'contact_signal_diagnostics.json')['records']
    return {g:dict(input_events={k:dict(attempts=sum(e['good']==g and e['kind']==k for e in inputs),accepted=sum(e['good']==g and e['kind']==k and e['accepted'] for e in inputs),positive=sum(e['good']==g and e['kind']==k and e['accepted'] and e['actual_delta']>0 for e in inputs)) for k in ('contact','ownership','event')},merchant_signals=dict(successful_trials=sum(e['good']==g for e in signal),reverse_successful_trials=sum(e['good']==g and e['reverse'] for e in signal)),market_positive_services=sum(r['positive_services'] for r in market[g]),market_negative_services=sum(r['negative_services'] for r in market[g]),adjacency_positive_services=adj[g]['positive_services'],channel_audit=result['channel_audit'][g]) for g in GOODS}

def report(comparison, inventory, validation):
    old=comparison['baseline_totals'];new=comparison['totals'];changes=comparison['milestone_changes']
    low=next(v for v in inventory['formal'] if v['id']=='tobacco_3');low_before=next(v for v in read(BASE/'result.json')['milestones'] if v['id']=='tobacco_3')
    restored=[v['id'] for v in changes if v['baseline_month'] is None and v['diagnostic_month'] is not None];lost=[v['id'] for v in changes if v['baseline_month'] is not None and v['diagnostic_month'] is None]
    lines=['# 关闭领地回流：J=.1517单机制诊断','',
           '2026-11-16。用户明确要求试关领地回流；本轮只关ordinary ownership实际hot领地→本国首都输入。当前正式版本仍为全机制J=.1517，三个selector和8778根入口均未改。','',
           '## 完整结果','',
           '|原24正式B级fit|全机制J1517|关闭领地回流|','|---|---:|---:|',
           *[f"|{label}|{old[key]}|{new[key]}|" for key,label in [('reached','到达'),('within_tol','严格容差内'),('within_2tol','累计2tol内')]],'',
           f"恢复到达：{'、'.join(restored) or '无'}；新增未达：{'、'.join(lost) or '无'}。",
           f"低地烟草：基准{date(low_before['simulated_month'])}（误差{low_before['error_months']/12:.2f}年），诊断{low['actual_date']}（误差{str(low['error_years'])+'年' if low['error_years'] is not None else '未达'}）。负数表示不良提前。",
           '新诊断未达：'+ '、'.join(v['id'] for v in inventory['formal'] if v['actual_month'] is None)+'。',
           '未评分holdout、C级参考和输入行不当作未达或通过；人口分母、阈值、同期半人口测量与原35＋8＋7定义不变。','',
           '## 关键日期对照','',
           '|目标|全机制J1517|关闭领地回流|变化（月）|','|---|---|---|---:|',
           *[f"|{v['id']} {v['name']}|{v['baseline_date']}|{v['diagnostic_date']}|{v['delta_months'] if v['delta_months'] is not None else '不作数值差'}|" for v in changes], '',
           '## 也门陆路观察与回流外溢','',
           '汉志/波斯以上表coffee_1/coffee_5原区域月度首达为准；Egypt为未评分holdout，只作独立年度诊断，不能用单城首热替代区域日期。',
           f"埃及同期半人口x≥20的首次年度观察：全机制{comparison['land_front']['Egypt']['baseline']['first_observed_annual_date']}；关闭回流{comparison['land_front']['Egypt']['diagnostic']['first_observed_annual_date']}。这不是精确月度首达，短热潮可能被年度采样遗漏。",'',
           '|回流外溢观察（咖啡单点）|全机制首x20|关闭回流首x20|','|---|---|---|',
           *[f"|{name}|{v['baseline']['first20_date']}|{v['diagnostic']['first20_date']}|" for name,v in comparison['return_spillover'].items()],
           'Lisbon/London只用于远程回流外溢观察，不用来标定也门陆路历史速度。','',
           '## 其他通道实际活动','',
           '|商品|商人正输入：全机制→诊断|领地正输入：全机制→诊断|诊断市场正/负服务|诊断邻接正服务|','|---|---:|---:|---:|---:|']
    for g in GOODS:
        a=comparison['channels']['baseline'][g];b=comparison['channels']['diagnostic'][g]
        lines.append(f"|{g}|{a['input_events']['contact']['positive']}→{b['input_events']['contact']['positive']}|{a['input_events']['ownership']['positive']}→{b['input_events']['ownership']['positive']}|{b['market_positive_services']}/{b['market_negative_services']}|{b['adjacency_positive_services']}|")
    lines.extend(['','关闭的是structural.py现有ownership gate；领地世界事实、人口/市场归属、ownership_evidence供驻商读取、驻商正反方向、marker、市场与邻接均保留。S本来没有随机event，本轮未新增event禁用。市场服务是实际执行的offer观察，不等于隔离净因果增量。','',
                  '## 8负约束与7条件','',
                  *[f"- {v['id']}：{v['status_zh']}；首次{v['first_date'] or '—'}，基准{v['previous_first_date'] or '—'}。" for v in inventory['negative_constraints']],
                  *[f"- {v['id']}：{v['status_zh']}；通过{v['case_counts']['pass']} / 失败{v['case_counts']['fail']} / 未判{v['case_counts']['untriggered']}（基准{v['previous_status']}）。" for v in inventory['conditional_benchmarks']], '',
                  '禁用/未实现、未形成有效判定均不算通过；K1/K7沿用旧heat定义，不是marker验收。','',
                  '## 协议与核验','',
                  '协议：[ownership_off_j1517_20261116.json](experiments/ownership_off_j1517_20261116.json)。新run：`tmp/ownoff1517_20261116`；唯一基准：`tmp/j1517_play_20261116`。完整运行R/S/seed0、6000月、三商品20893点各501帧，无mask。短2月run只验证接线与导出，不作科学结论。',
                  '实际run.config与result.identity均验证仅disabled_rules=[]→[ownership]；ownership事件0；物理runtime/source逐字相同、graph/Rbase/own8与profile SHA一致、初值x/f/stage/owner相同、全部501帧owner相同。原49文件167,921,430 bytes及正式页/selector/根共63保护文件SHA复核不变。',
                  '商人contact_rng和ownership_rng各自独立。去掉ownership并非直接少消费商人随机流；状态反馈可改变后续商人候选/成功时间及随机消费。这里是共同seed的一次模型干预，差值不能解释成唯一因果净效应，也不证明所有世界/种子的结论。','',
                  f"新result SHA256：`{validation['result_sha256']}`。物理runtime：`7b1488d1fd883286f77bfc00d34567cb77c349892948b894e76c0d7464060b31`。",'',
                  '[独立诊断播放](http://127.0.0.1:8778/ownership_off_J01517/?autoplay=1) · [完整35＋8＋7表](http://127.0.0.1:8778/ownership_off_J01517/benchmarks.html) · [机器比较](experiments/ownership_off_j1517_20261116/comparison.json) · [核验](experiments/ownership_off_j1517_20261116/validation.json)。'])
    (ROOT/'docs/design/obsession/92_Ownership_Off_J1517_Diagnostic_20261116.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

def execute(run):
    assert run.resolve()!=BASE.resolve();before=protection();manifest=read(run/'run_started.json');parent=read(BASE/'run_started.json');complete=read(run/'completed.json');actual=read(run/'diagnostic_execution.json');result=read(run/'result.json')
    assert sha(ROOT/manifest['diagnostic_protocol'])==manifest['diagnostic_protocol_sha256']
    assert manifest['change']=={'disabled_rules':[[],['ownership']]} and not manifest['reproduction']
    restored=deepcopy(manifest['config']);assert restored['disabled_rules']==['ownership'];restored['disabled_rules']=[];assert restored==parent['config']
    assert complete['service_complete'] and complete['months']==result['end_month']==actual['months']==6000
    expected_actual=deepcopy(manifest['config']);expected_actual['params']=model_params(expected_actual)
    assert actual['service_complete'] and actual['physical_runtime_unchanged'] and actual['actual_config']==expected_actual and actual['actual_disabled_rules']==['ownership'] and actual['ownership_input_events']==0
    assert result['identity']['disabled_rules']==['ownership'] and result['identity']['rollbacks']==[] and result['mode']=='S' and result['seed']==0 and result['fit_only']
    for key in ('runtime_hash','world_hash','graph_hash','saved_world_inputs','profile_sha256'):
        assert manifest[key]==parent[key],key
    for name,digest in manifest['saved_world_inputs'].items():assert sha(run/'inputs/registered_world'/name)==sha(BASE/'inputs/registered_world'/name)==digest
    for name in ('inputs/R_base.json','inputs/graph/eu5_1337.json'):assert sha(run/name)==sha(BASE/name)
    runtime_files=read(run/'source_bundle.json')['files'];old_files=read(BASE/'source_bundle.json')['files'];assert runtime_files==old_files
    staging=run/'diagnostic_replay';staging.mkdir(exist_ok=True)
    # Reuse the established35+8+7 renderer, reading this run's byte-bound inputs.
    prior_read=benchmarks.read
    def saved_read(path):
        if path==ROOT/'tools/obsession_sim/regional_targets.json':path=run/'inputs/registered_world/regional_targets.json'
        if path==ROOT/'tools/obsession_sim/acceptance_spec.json':path=run/'inputs/registered_world/acceptance_spec.json'
        return prior_read(path)
    benchmarks.read=saved_read
    try:inventory=benchmarks.write_benchmarks(run,BASE,DOCS,staging)
    finally:benchmarks.read=prior_read
    for directory in (DOCS,staging):
        for name in ('benchmarks.md','benchmarks.html'):
            path=directory/name;path.write_text(path.read_text(encoding='utf-8').replace('当前发布结果','领地回流关闭诊断').replace('本轮完整benchmark','诊断完整benchmark').replace('本轮结果：','诊断结果：').replace('前版','全机制J1517基准'),encoding='utf-8')
    validation=dict(mode='diagnostic ownership off; retained current remains all-channel J1517',run=str(run.relative_to(ROOT)),baseline=str(BASE.relative_to(ROOT)),only_disabled_rules_difference=True,runtime_source_exact=True,world_inputs_exact=True,months=6000,fit_only=True,protection=before,result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),goods={})
    for g in GOODS:
        data=payload(run,g);old=payload(BASE,g);assert data['nodes']==old['nodes']==20893 and data['masked_nodes']==[]
        assert data['custom_nodes']==old['custom_nodes'] and data['custom_values']==old['custom_values'] and data['origin']==old['origin']
        for field in ('frames','x_frames','fatigue_frames','owner_frames'):
            assert len(data[field])==501 and [v['month'] for v in data[field]]==[v['month'] for v in old[field]]
            assert data[field][0]==old[field][0],(g,field,'initial state')
        for a,b in zip(data['owner_frames'],old['owner_frames']):assert a==b
        for stage,x,f,owner in zip(data['frames'],data['x_frames'],data['fatigue_frames'],data['owner_frames']):
            arrays=[np.frombuffer(base64.b64decode(v['values_b64']),dtype=dtype) for v,dtype in ((x,'<u2'),(f,'uint8'),(owner,'<i4'))]
            assert all(len(v)==20893 for v in arrays) and len(stage['stages'])==20893
            assert np.all(arrays[0][arrays[2]<0]==0)
        validation['goods'][g]=dict(nodes=20893,frames=501,first_month=0,last_month=5999,mask=0,owners_all_frames_exact=True,initial_x_f_stage_owner_exact=True)
        shutil.copyfile(run/f'annual_{g}.json.gz',staging/f'{g}.json.gz')
    source_page=REPLAY/'adjacency_J01517';shutil.copyfile(source_page/'map.json.gz',staging/'map.json.gz')
    version=sha(run/'result.json')[:16]+'-ownership-off-diagnostic';marker=read(source_page/'marker_hover.json');meta=read(run/'tradition_metadata.json')
    assert marker['market_names']==meta['market_names']
    marker.update(first_marker=meta['first_marker'],run=str(run.relative_to(ROOT)),result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),cache_version=version,semantics='Ownership-off diagnostic actual latched marker months; same-world market index, separate from physical market heat')
    write(staging/'marker_hover.json',marker)
    html=(source_page/'index.html').read_text(encoding='utf-8');old_version=read(source_page/'marker_hover.json')['cache_version'];html=html.replace(old_version,version)
    html=re.sub(r'<header>.*?</header>',f'<header><h1>诊断：关闭领地回流 · J=.1517</h1><p>仅关闭ordinary ownership→首都通道；商人、共享市场、邻接及世界领地事实保持。三商品20893地点，完整6000月501帧。</p><p><a href="../adjacency_J01517/">当前正式全机制版本</a> · <a href="benchmarks.html?v={version}">诊断完整35＋8＋7对照表</a> · <a href="comparison.json">诊断数据</a></p><p>诊断不自动替换current。共同seed0，独立随机流；状态反馈会改变后续商人候选及随机消费，差值不能当作唯一因果净效应。</p><p id="parameters"></p><p id="status">载入…</p><p id="precision"></p></header>',html,flags=re.S)
    html=html.replace('全机制正常·仅邻接J=.1517','诊断：关闭领地回流·J=.1517').replace('邻接J=.1517；其余参数沿用原版','诊断ownership关闭；J=.1517；商人/市场/其它参数保持')
    assert '当前唯一版本' not in html and '.18' not in html
    (staging/'index.html').write_text(html,encoding='utf-8')
    graph=load_json(run/'inputs/graph/eu5_1337.json');base_result=read(BASE/'result.json');new_by={r['id']:r for r in result['milestones']};old_by={r['id']:r for r in base_result['milestones']}
    comparison=dict(scope='Single R/S/seed0 ownership-off diagnosis against retained all-channel J1517; no current promotion',totals=inventory['totals'],baseline_totals=read(source_page/'benchmarks.json')['totals'],milestone_changes=[dict(id=k,name=new_by[k]['name'],baseline_month=old_by[k]['simulated_month'],diagnostic_month=new_by[k]['simulated_month'],baseline_date=date(old_by[k]['simulated_month']),diagnostic_date=date(new_by[k]['simulated_month']),delta_months=new_by[k]['simulated_month']-old_by[k]['simulated_month'] if new_by[k]['simulated_month'] is not None and old_by[k]['simulated_month'] is not None else None) for k in new_by],channels=dict(baseline=channel_evidence(BASE),diagnostic=channel_evidence(run)),land_front=dict(Hedjaz=dict(baseline=old_by['coffee_1']['simulated_month'],diagnostic=new_by['coffee_1']['simulated_month']),Persia=dict(baseline=old_by['coffee_5']['simulated_month'],diagnostic=new_by['coffee_5']['simulated_month']),Egypt=dict(baseline=annual_egypt(BASE,graph),diagnostic=annual_egypt(run,graph))),return_spillover={name:dict(baseline=remote_city(BASE,node),diagnostic=remote_city(run,node)) for name,node in [('Lisbon',2708),('London',381)]},limitations=['Egypt remains unscored holdout; annual contemporaneous >=50% observation is diagnostic only, not true monthly arrival.','Formal regional dates and denominators are unchanged; city first20 never replaces them.','contact_rng and ownership_rng are separate; changed state feedback can alter contact candidate sequence and later random consumption.','Untriggered/disabled K is not a pass; K1/K7 legacy heat definition does not certify marker acceptance.'])
    for g in GOODS:
        evidence=comparison['channels']['diagnostic'][g]
        assert evidence['input_events']['ownership']['attempts']==0
        assert evidence['input_events']['contact']['positive']>0 and evidence['market_positive_services']>0 and evidence['market_negative_services']>0 and evidence['adjacency_positive_services']>0
    write(DOCS/'comparison.json',comparison);write(staging/'comparison.json',comparison)
    validation.update(protection=protection(),cache_version=version,all_other_channels_observed_active=True,ownership_events_zero=True)
    write(DOCS/'validation.json',validation);write(staging/'validation.json',validation)
    report(comparison,inventory,validation)
    # Publish ONLY the independently named diagnostic child; never official root.
    destination=REPLAY/'ownership_off_J01517';destination.mkdir(exist_ok=True)
    for file in staging.iterdir():
        if file.is_file():shutil.copyfile(file,destination/file.name)
    protection();print(json.dumps(dict(completed=True,totals=inventory['totals'],diagnostic_url='http://127.0.0.1:8778/ownership_off_J01517/?autoplay=1',validation=str((DOCS/'validation.json').relative_to(ROOT))),ensure_ascii=False))
    return comparison

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',required=True);args=parser.parse_args();execute(ROOT/args.run)
if __name__=='__main__':main()
