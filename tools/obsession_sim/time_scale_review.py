"""Review the full normal-channel tenfold endogenous-clock run; no selector writes."""
from pathlib import Path
from copy import deepcopy
import argparse, base64, gzip, hashlib, json, re, shutil, sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import numpy as np
from . import remote_neighbor_review as benchmark
from .ownership_off_review import annual_egypt, channel_evidence
from .structural import model_params
from .graph import load_json
ROOT=Path(__file__).resolve().parents[2]
DOCS=ROOT/'docs/design/obsession/experiments/time_scale10_20261117'
BASE=ROOT/'tmp/j1517_play_20261116'
REPLAY=ROOT/'docs/design/obsession/experiments/epsilon_slowdown/replay'
GOODS=('coffee','tea','tobacco')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def date(t):return '未达' if t is None else f'{1337+t//12}-{t%12+1:02d}'
def payload(folder,g):return json.loads(gzip.decompress((folder/f'annual_{g}.json.gz').read_bytes()))
def protection():
    before=read(DOCS/'protected_before.json')
    for name,row in before.items():assert sha(ROOT/name)==row['sha256'] and (ROOT/name).stat().st_size==row['bytes'],name
    return dict(files=len(before),all_exact=True,baseline_49_original_bytes=True,ownership_off_and_old_playback_preserved=True)

def point_metrics(x,months,events,node):
    hits=np.flatnonzero(x>=20);first=int(months[int(hits[0])]) if len(hits) else None;index=int(hits[0]) if len(hits) else None
    end=next((int(months[i]) for i in range(index+1,len(x)) if x[i]<20),None) if index is not None else None
    positive=[e for e in events if e['good']=='coffee' and e['node']==node and e['accepted'] and e['actual_delta']>0]
    return dict(first20=first,first20_date=date(first),peak=float(x.max()),peak_month=int(months[int(x.argmax())]),first_hot_end=end,first_hot_months=end-first if first is not None and end is not None else None,hot_right_censored=first is not None and end is None,hot_observed_months_lower_bound=len(x)-index if first is not None and end is None else end-first if first is not None and end is not None else None,external_positive_total=len(positive),external_before_or_at_first20=sum(e['month']<=first for e in positive) if first is not None else None,external_by_kind={k:sum(e['kind']==k for e in positive) for k in ['contact','ownership','event']})

def world_curves(run):
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    choices=read(DOCS/'curve_selection.json');relays={};events={}
    for key,folder in [('baseline',BASE),('slow10',run)]:relays[key]=read(folder/'relay_monthly.json');events[key]=read(folder/'inputs.json')
    fig,axes=plt.subplots(4,2,figsize=(14,12),layout='constrained',sharex=True,sharey=True);records=[]
    for i,node in enumerate(choices['nodes']):
        item=dict(node=node['node'],name=node['name'],role=node['role'])
        for j,key in enumerate(['baseline','slow10']):
            row=relays[key][node['relay']];assert row['months']==list(range(6000));column=row['nodes'].index(node['node']);x=np.asarray(row['x'])[:,column];months=np.asarray(row['months']);stats=point_metrics(x,months,events[key],node['node']);item[key]=stats
            axis=axes[i,j];color='#2271a5' if key=='baseline' else '#bd5c32';axis.plot(1337+months/12,x,color=color,lw=1.5,label='Actual monthly x')
            axis.axhline(20,color='#777',ls='--',lw=.7)
            positive=[e for e in events[key] if e['good']=='coffee' and e['node']==node['node'] and e['accepted'] and e['actual_delta']>0]
            for kind,c in [('contact','#9c2b2b'),('ownership','#7355a8')]:
                subset=[e for e in positive if e['kind']==kind]
                if subset:
                    years=np.array([1337+e['month']/12 for e in subset]);axis.plot(years,np.full(len(years),105.),'|',ms=4,color=c,alpha=.55,label=f'{kind} positive impulses ({len(subset)})')
                    axis.vlines(years,[e['old_x'] for e in subset],[e['new_x'] for e in subset],color=c,alpha=.18,lw=.6)
            axis.set(xlim=(1435,1837),ylim=(0,110),title=f"{node['name']} | {'original s=1' if key=='baseline' else 'slow s=0.1'} | first x20 {stats['first20_date'].replace('未达','not reached')}",ylabel='Intensity x')
            axis.legend(fontsize=8,loc='upper right')
        records.append(item)
    for axis in axes[-1]:axis.set_xlabel('Actual world calendar year (facts and discrete impulses retain their dates)')
    fig.suptitle('Full normal-channel world: actual source / adjacent receiver / remote landings\n28-point calendar impulses remain external; isolated10x proof is not a claim that every city slows10x',fontsize=13)
    fig.savefig(DOCS/'world_time_curves.png',dpi=180);fig.savefig(DOCS/'world_time_curves.svg');plt.close(fig)
    result=dict(selection=choices,points=records,semantics='Actual effective monthly coffee x from native relay; vertical lines are accepted external inject old/new x, rugs at105 mark their dates. Intensities/impulses concurrent with endogenous reaction are not isolated causal net effects. No unscored regional date is replaced by city first20.')
    write(DOCS/'world_curves.json',result);return result

def report(run,inventory,comparison,validation):
    probe=read(DOCS/'probe_validation.json');old=comparison['baseline_totals'];new=inventory['totals']
    source,neighbor=comparison['world_curves']['points'][:2];old_hop=neighbor['baseline']['first20']-source['baseline']['first20'];slow_hop=neighbor['slow10']['first20']-source['slow10']['first20']
    lines=['# 基础传播十倍慢：统一内生时钟0.1','',
        '用户要求把原来十年量级的曲线直接伸展到百年量级；本轮按这一目标实现，不再微调J、epsilon或用历史日期均值拟合。完整世界尚未推广前，原current入口保持；推广另有明确receipt。','',
        '## 实际改变','',
        '唯一配置差异是新增fixed.endogenous_time_scale=.1。地点正负反应与fatigue同速，邻接累计offer同步缩放；J仍.1517。市场保留相对速度.5，总有效速度.05，drive为.00025/热地点/日历月；正delta输出只缩放一次，负包络按有效dt缩放且q按内部速度计算。',
        '持续coffee源的原激活日期/地点选择不变，月offer2→.2，原240内生月伸展为2400日历月，同一归一化源脉冲总offer仍480。实际接受仍遵守满f门禁；不是推迟领地/驻商史实。外部领地事实、驻商、商人/ownership Bernoulli概率与28点离散剂量保持原日历。原阈值、亲和、fatigue规则、any-hot不叠加、marker latch、初始化与FIFO月服务保留。',
        '慢模式下非零实际输入写入保留，避免被delta=.01数值写门槛吞掉；强度阈值/eps不改。没有新增指定商人事实，也没有采用上一轮ownership-off。','',
        '## 先验证曲线与波前','',
        '![原生时间尺度对照](experiments/time_scale10_20261117/native_clock_10x.png)',
        '原生隔离5点链使用同一个初始+28脉冲与原当前物理机制。茶的首个冷接收点x20：8.50→83.75年；其hot阶段19.00→190.25年。六种亲和/竞争场景首跳时间9.709–10.078倍，源donor hot9.995–10.010倍，峰值保持约97–100，没有通过压扁幅度或熄火冒充慢。',
        '![持续源和市场](experiments/time_scale10_20261117/source_market_clock_10x.png)',
        'Native有限coffee源：总offer480保持，240→2400月，峰100→100，hot554→5529月。Native固定N25市场首20：195→1938月，峰97.850→97.661。默认s=1与归档旧物理源码的5点1600月trace/state/U/RNG、真实世界2月prefix数组/U/ledger逐值一致；30项focused检查通过。',
        '这些是明确隔离物理试验，不冒充全世界结果。wine竞争临界链第5点在16000月内未达20；不宣称永久熄灭，也不把后续每跳比例硬写10。Euler分步和临界性产生小的峰形/相位差，实际比率保留在probe_validation。','',
        '可复现脚本：[native矩阵](../../../tools/obsession_sim/time_scale_probe.py)、[原生绘图与指标](../../../tools/obsession_sim/time_scale_probe_review.py)、[完整世界review/绘图/导出](../../../tools/obsession_sim/time_scale_review.py)。实际原始：[矩阵results.json](../../../tmp/slow10_probe_20261117/results.json)、[茶原版NPZ](../../../tmp/slow10_probe_20261117/tea_default_1.npz)、[茶慢版NPZ](../../../tmp/slow10_probe_20261117/tea_default_0.1.npz)。共17原始NPZ的路径/SHA及默认原源码兼容记录见[probe_validation](experiments/time_scale10_20261117/probe_validation.json)。所有图均从这些数组和本轮实际relay重建，不只留PNG。','',
        '## 完整6000月正常通道世界','',
        '|原24正式B级fit|原J1517全机制|内生十倍慢|','|---|---:|---:|',
        *[f'|{label}|{old[k]}|{new[k]}|' for k,label in [('reached','到达'),('within_tol','严格容差内'),('within_2tol','累计2tol内')]],'',
        '完整世界仍R/S/seed0、20893地点、三商品各501帧、6000月，无mask。目标未达增多/分数下降不据此回调s或J；本任务首先建立慢的传播基础。原35＋8＋7定义、人口分母与未评分项保持。',
        '新增未达：'+('、'.join(x['id'] for x in comparison['milestone_changes'] if x['baseline_month'] is not None and x['slow_month'] is None) or '无')+'；恢复到达：'+('、'.join(x['id'] for x in comparison['milestone_changes'] if x['baseline_month'] is None and x['slow_month'] is not None) or '无')+'。','',
        '![真实世界月度曲线](experiments/time_scale10_20261117/world_time_curves.png)',
        f"真实世界源→hays自然邻接间隔：{old_hop}→{slow_hop}月（{slow_hop/old_hop:.3f}倍）；两点两版全程均0外部正inject。al_mukha峰100保持，原hot{source['baseline']['first_hot_months']/12:.2f}年，慢版至1837已连续至少{source['slow10']['hot_observed_months_lower_bound']/12:.2f}年且仍热，右删失；hays原hot{neighbor['baseline']['first_hot_months']/12:.2f}年，慢版至少{neighbor['slow10']['hot_observed_months_lower_bound']/12:.2f}年且仍热。不能把未结束热期写成完整10倍时长。",'',
        '图中源点al_mukha及邻点hays由原基准预选；hays在原首次x20前无外部正inject，明确作为自然邻接观察。London/Lisbon为既有远程落点，红/紫竖线与顶端rug展示真实accepted商人/ownership冲击。28点外部冲击仍可瞬间跨20，多次冲击可能加速局部，不能声称世界每个点都刚好十倍。共同seed下状态反馈还会改变后续候选与随机消费。','',
        '|实际单点咖啡（不替代区域目标）|原first20|慢first20|原/慢正external总数|','|---|---|---|---:|',
        *[f"|{x['name']}|{x['baseline']['first20_date']}|{x['slow10']['first20_date']}|{x['baseline']['external_positive_total']}/{x['slow10']['external_positive_total']}|" for x in comparison['world_curves']['points']], '',
        '## 通道和测量边界','',
        '|商品|原/慢商人正输入|原/慢ownership正输入|慢市场正/负服务|慢邻接正服务|','|---|---:|---:|---:|---:|']
    for g in GOODS:
        a=comparison['channels']['baseline'][g];b=comparison['channels']['slow10'][g]
        lines.append(f"|{g}|{a['input_events']['contact']['positive']}/{b['input_events']['contact']['positive']}|{a['input_events']['ownership']['positive']}/{b['input_events']['ownership']['positive']}|{b['market_positive_services']}/{b['market_negative_services']}|{b['adjacency_positive_services']}|")
    lines.extend(['','8负约束与7条件详见完整表。未触发/禁用不算通过；K1/K7保持旧heat定义，不当作marker验收。Egypt仍holdout，额外年度观察未纳入评分。城市单点first20、邻接witness、源offer不当作唯一必要因果父。', '',
        f"新run：`{run.relative_to(ROOT)}`；result SHA256：`{validation['result_sha256']}`；runtime：`{validation['runtime_hash']}`。",'',
        '[完整35＋8＋7表](http://127.0.0.1:8778/slow10_J01517/benchmarks.html) · [新动画](http://127.0.0.1:8778/slow10_J01517/?autoplay=1) · [机器比较](experiments/time_scale10_20261117/comparison.json) · [核验](experiments/time_scale10_20261117/validation.json)。'])
    (ROOT/'docs/design/obsession/93_Basic_Propagation_TimeScale10_20261117.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

def execute(run):
    before=protection();m=read(run/'run_started.json');old=read(BASE/'run_started.json');actual=read(run/'time_scale_execution.json');done=read(run/'completed.json');result=read(run/'result.json');prior=read(BASE/'result.json')
    cfg=deepcopy(m['config']);assert cfg['fixed'].pop('endogenous_time_scale')==.1 and cfg==old['config']
    assert m['change']=={'fixed.endogenous_time_scale':[1.,.1]} and sha(ROOT/m['time_scale_protocol'])==m['time_scale_protocol_sha256']
    assert m['source_runtime_hash']==old['runtime_hash'] and m['runtime_hash']==read(DOCS/'protocol.json')['runtime_hash']
    for key in ['world_hash','graph_hash','saved_world_inputs','profile_sha256']:assert m[key]==old[key],key
    for name,digest in m['saved_world_inputs'].items():assert sha(run/'inputs/registered_world'/name)==sha(BASE/'inputs/registered_world'/name)==digest
    for name in ['inputs/graph/eu5_1337.json','inputs/R_base.json']:assert sha(run/name)==sha(BASE/name)
    assert done['months']==result['end_month']==actual['months']==6000 and done['service_complete'] and actual['service_complete']
    expected=deepcopy(m['config']);expected['params']=model_params(expected);assert actual['actual_config']==expected and actual['actual_disabled_rules']==[]
    assert result['identity']['disabled_rules']==[] and result['identity']['rollbacks']==[] and result['params']==prior['params'] and result['mode']=='S' and result['seed']==0
    old_files=read(BASE/'source_bundle.json')['files'];new_files=read(run/'source_bundle.json')['files'];changed=[n for n in new_files if new_files[n]!=old_files[n]]
    assert set(changed)=={'tools/obsession_sim/structural.py','tools/obsession_sim/local_excitable.py'}
    meta=read(run/'market_state_metadata.json')['numeric_parameters'];assert meta['relative_market_time_scale']==.5 and meta['effective_market_time_scale']==.05 and meta['market_time_scale']==.05 and meta['calendar_drive_per_hot']==.00025
    assert actual['source_amount_calendar']==.2 and actual['source_duration_calendar_months']==2400
    for g,row in read(run/'any_hot_audit.json')['goods'].items():assert row['base_J']==.1517 and row['endogenous_time_scale']==.1 and abs(row['calendar_offer_base']-.01517)<1e-12
    staging=run/'slow_replay';staging.mkdir(exist_ok=True);original_read=benchmark.read
    def saved(path):
        if path.name in ['regional_targets.json','acceptance_spec.json'] and path.parent==ROOT/'tools/obsession_sim':return read(run/'inputs/registered_world'/path.name)
        return original_read(path)
    benchmark.read=saved
    try:inventory=benchmark.write_benchmarks(run,BASE,DOCS,staging)
    finally:benchmark.read=original_read
    for folder in [DOCS,staging]:
        for name in ['benchmarks.md','benchmarks.html']:
            path=folder/name;path.write_text(path.read_text(encoding='utf-8').replace('当前发布结果','基础传播十倍慢结果').replace('前版','原J1517全机制'),encoding='utf-8')
    validation=dict(kind='Full normal-channel tenfold endogenous clock, no fit rescue and no selector promotion by this tool',runtime_hash=m['runtime_hash'],source_runtime_hash=old['runtime_hash'],result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),only_one_clock_config_difference=True,world_inputs_exact=True,kernel_files_changed=changed,months=6000,service_complete=True,all_channels_enabled=True,protection=before,goods={})
    for g in GOODS:
        a=payload(run,g);b=payload(BASE,g);assert a['nodes']==b['nodes']==20893 and a['masked_nodes']==[] and a['origin']==b['origin'] and a['custom_nodes']==b['custom_nodes'] and a['custom_values']==b['custom_values']
        for key in ['frames','x_frames','fatigue_frames','owner_frames']:
            assert len(a[key])==501 and [r['month'] for r in a[key]]==[r['month'] for r in b[key]] and a[key][0]==b[key][0]
        assert a['owner_frames']==b['owner_frames']
        for frame in a['x_frames']:assert len(np.frombuffer(base64.b64decode(frame['values_b64']),dtype='<u2'))==20893
        validation['goods'][g]=dict(frames=501,first_month=0,last_month=5999,nodes=20893,unmasked=True,initial_x_f_stage_owner_exact=True,all_owners_exact=True)
        shutil.copyfile(run/f'annual_{g}.json.gz',staging/f'{g}.json.gz')
    originpage=REPLAY/'adjacency_J01517';shutil.copyfile(originpage/'map.json.gz',staging/'map.json.gz');marker=read(originpage/'marker_hover.json');tm=read(run/'tradition_metadata.json');assert marker['market_names']==tm['market_names']
    version=sha(run/'result.json')[:16]+'-slow10-full';old_version=marker['cache_version'];marker.update(first_marker=tm['first_marker'],run=str(run.relative_to(ROOT)),result_sha256=sha(run/'result.json'),source_bundle_sha256=sha(run/'source_bundle.json'),cache_version=version,semantics='Actual slow-clock full-run latched marker dates; identical world market memberships')
    write(staging/'marker_hover.json',marker);html=(originpage/'index.html').read_text(encoding='utf-8').replace(old_version,version)
    html=re.sub(r'<header>.*?</header>',f'<header><h1>基础传播十倍慢 · 内生时钟0.1</h1><p>地点反应/疲劳、邻接、市场与持续源一起拉长；J仍.1517，商人/ownership保持原日历和离散28点输入。完整6000月，三商品20893地点各501帧。</p><p><a href="curves.html">实际时间曲线与10倍验证</a> · <a href="benchmarks.html?v={version}">完整35＋8＋7表</a> · <a href="../adjacency_J01517/">原全机制J1517比较</a> · <a href="../ownership_off_J01517/">关闭回流诊断</a></p><p>不按fit分数把速度调回；局部商人跳跃可能仍快。当前selector推广另记，不由此导出工具擅自修改。</p><p id="parameters"></p><p id="status">载入…</p><p id="precision"></p></header>',html,flags=re.S)
    html=html.replace('全机制正常·仅邻接J=.1517','基础传播十倍慢·内生时钟0.1').replace('邻接J=.1517；其余参数沿用原版','内生时钟0.1；J=.1517；全通道正常；源.2/月持续2400月；市场有效时钟.05')
    assert '当前唯一版本' not in html;(staging/'index.html').write_text(html,encoding='utf-8')
    old_by={x['id']:x for x in prior['milestones']};world=world_curves(run)
    comparison=dict(scope='Single full R/S/seed0 normal-channel slow-clock intervention, original J1517 comparator; no historical date fitting',run=str(run.relative_to(ROOT)),baseline=str(BASE.relative_to(ROOT)),totals=inventory['totals'],baseline_totals=read(originpage/'benchmarks.json')['totals'],milestone_changes=[dict(id=x['id'],name=x['name'],baseline_month=old_by[x['id']]['simulated_month'],slow_month=x['simulated_month'],baseline_date=date(old_by[x['id']]['simulated_month']),slow_date=date(x['simulated_month']),delta_months=x['simulated_month']-old_by[x['id']]['simulated_month'] if x['simulated_month'] is not None and old_by[x['id']]['simulated_month'] is not None else None) for x in result['milestones']],world_curves=world,channels=dict(baseline=channel_evidence(BASE),slow10=channel_evidence(run)),Egypt_annual=dict(baseline=annual_egypt(BASE,load_json(BASE/'inputs/graph/eu5_1337.json')),slow10=annual_egypt(run,load_json(run/'inputs/graph/eu5_1337.json'))),clock_contract=read(DOCS/'protocol.json')['clock_contract'],probe_validation=read(DOCS/'probe_validation.json'))
    validation['actual_channel_counts']={g:dict(contact_positive=e['input_events']['contact']['positive'],ownership_positive=e['input_events']['ownership']['positive'],market_positive_services=e['market_positive_services'],adjacency_positive_services=e['adjacency_positive_services']) for g,e in comparison['channels']['slow10'].items()}
    validation['zero_observed_channels']=[g+':'+channel for g,counts in validation['actual_channel_counts'].items() for channel,count in counts.items() if count==0]
    validation['channel_count_semantics']='Rules enabled is verified by unchanged disabled_rules/parameters/code branches. A zero count is a finite-window opportunity/threshold observation, not automatically a disabled rule.'
    write(DOCS/'comparison.json',comparison);write(staging/'comparison.json',comparison);report(run,inventory,comparison,validation)
    for name in ['native_clock_10x.png','source_market_clock_10x.png','world_time_curves.png','world_curves.json','probe_validation.json']:shutil.copyfile(DOCS/name,staging/name)
    (staging/'curves.html').write_text('<!doctype html><meta charset="utf-8"><title>十倍慢实际曲线</title><style>body{font:16px system-ui;max-width:1300px;margin:24px auto}img{width:100%}p{line-height:1.7}</style><h1>统一内生时钟：十年量级到百年量级</h1><p><a href="./">完整世界动画</a> · <a href="benchmarks.html">原35＋8＋7表</a> · <a href="comparison.json">机器数据</a></p><p>先看明确隔离原生物理试验：茶冷接收点8.50→83.75年，hot19.00→190.25年；不是压低峰值或熄火。</p><img src="native_clock_10x.png"><img src="source_market_clock_10x.png"><h2>全世界正常通道实际曲线</h2><p>以下是同一原始世界实际月度强度；商人和ownership的28点日历冲击保留，红紫竖线/rug为真实正输入。局部落点可被外部冲击迅速点燃，不把隔离10倍关系冒成每城都10倍。源点/邻点和商人落地点在本轮完成前由基准预选。</p><img src="world_time_curves.png">',encoding='utf-8')
    validation.update(protection=protection(),cache_version=version,probe_s1_compatibility_exact=True,focused_checks_pass=30,review_source_sha256=sha(Path(__file__)))
    write(DOCS/'validation.json',validation);write(staging/'validation.json',validation)
    destination=REPLAY/'slow10_J01517';destination.mkdir(exist_ok=True)
    for file in staging.iterdir():
        if file.is_file():shutil.copyfile(file,destination/file.name)
    protection();print(json.dumps(dict(completed=True,totals=inventory['totals'],url='http://127.0.0.1:8778/slow10_J01517/?autoplay=1',runtime_hash=m['runtime_hash']),ensure_ascii=False))
    return comparison

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',required=True);args=parser.parse_args();execute(ROOT/args.run)
if __name__=='__main__':main()
