"""Finish ref2 diagnostic documentation/navigation, keeping its scientific baseline."""
from pathlib import Path
import argparse,hashlib,json,sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
ROOT=Path(__file__).resolve().parents[2]
DOCS=ROOT/'docs/design/obsession/experiments/ref2_ownership_off_20261117'
EXP=ROOT/'docs/design/obsession/experiments'
REPLAY=EXP/'epsilon_slowdown/replay'
BASE=ROOT/'tmp/land080_full_20261117'
HAND='docs/design/obsession/98_Reference2_Ownership_Off_Effects_Handoff_20261117.md'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def finish(run):
    v=read(DOCS/'validation.json');c=read(DOCS/'comparison.json');ref=read(EXP/'reference_versions/reference_2.json');protocol=read(DOCS/'protocol.json');assert v['months']==6000 and v['service_complete'] and v['actual_ownership_calls']==0;assert sha(EXP/'reference_versions/reference_2.json')==protocol['reference_record_sha256'];assert sha(EXP/'current_working_config.json')==ref['config_sha256']
    if (DOCS/'completion_receipt.json').exists():raise RuntimeError('Completion already recorded; do not reapply navigation silently')
    old=c['reference_totals'];new=c['off_totals'];rows=c['regions'];delayed=[x['id'] for x in rows if x['delta_months'] is not None and x['delta_months']>0];advanced=[x['id'] for x in rows if x['delta_months'] is not None and x['delta_months']<0];lost=[x['id'] for x in rows if x['reference_month'] is not None and x['off_month'] is None];gained=[x['id'] for x in rows if x['reference_month'] is None and x['off_month'] is not None]
    lines=['# 参考版本2：领地回流作用试验与接手','',
        '用户指定s=.80陆路校准版本为**参考版本2**。正式current仍是它的全通道正常模型；本轮关闭ownership只是独立对照，不自动替代参考2，也没有给旧Git HEAD贴科学版本标签。',
        '固定注册：[reference_2.json](experiments/reference_versions/reference_2.json)；稳定[参考2入口](http://127.0.0.1:8778/reference_2/)。注册记录/config/profile快照与49科学raw原bytes保持，不推断或创建ref1。','',
        '## 关闭后实际发生了什么','',
        '|24正式B级fit|参考2正常回流|同s.8关闭回流|','|---|---:|---:|',
        *[f'|{label}|{old[k]}|{new[k]}|' for k,label in [('reached','到达'),('within_tol','严格容差内'),('within_2tol','累计2tol内')]],'',
        '10区域中，延后：'+('、'.join(delayed) or '无')+'；提前：'+('、'.join(advanced) or '无')+'；新增未达：'+('、'.join(lost) or '无')+'；新增到达：'+('、'.join(gained) or '无')+'。','',
        '|原区域/算子|参考2月度日期|关回流月度日期|变化月|','|---|---|---|---:|',
        *[f"|{x['id']} {x['name']} / {x['threshold']}|{x['reference_date']}|{x['off_date']}|{x['delta_months'] if x['delta_months'] is not None else '未达变化'}|" for x in rows], '',
        '所有日期保留原同期实际人口至少50%地点满足原阈值的测量；不是单城、累计ever或采纳率。Egypt/France/Italy接触两侧都有实际月度独立观察，原formal fit/holdout split不改。','',
        '![区域作用对照](experiments/ref2_ownership_off_20261117/region_ownership_effect.png)','',
        '## 这个通道的直接角色','',
        'ownership读首都市场外所有实际hot有主地人口/全国人口，按原hazard抽签后给首都+28；不需要连续邻接路段，不扣源热，不直接写market_x，接收仍有满疲劳门禁。source node由最大eligible ID选作见证，不是最热或唯一因果源。','',
        '参考2记录9684次Bernoulli成功后的inject调用（不是所有候选/试验），7847次正增量、1837次零增量。正增量7570次执行前0<x<20（约96.5%），157次x=0，120次x≥20。它主要表现为低热度首都的补充输入并即时推过20；不保证反应/市场作用后的月末仍热，不把全部补充叫再点火。',
        '候选在contact之前以首都x<20构造，contact先执行；120个实际oldx≥20调用均有前序同月contact，是同月叠加。1837个茶零增量全落已知开局f1 origin；它们不是正回流贡献。157个oldx0不自动称首次ever；只有12个在已存轨迹覆盖范围有更早月末hot证据（咖啡2/茶6/烟草4），可说曾热后零热再次接收，其余历史不明。',
        '参考2Cairo在1507-04收到ownership +28，oldx0→28，source见证az_zubayir/node7461；源hot人口share=.00588213。其后Egypt区域1522-09半热，关通道后1567-09；这两层证据并列，不把45年差值独占归给该节点。',
        '参考2的Vienna实际1665-01 ownership见证为node2094/cuhea、fact eu_hab_royal_hungary_1526；不能套用原s1的Bruges1555→Vienna旧速度路径。参考2Lisbon与London的首个ownership正输入分别1562-03（manama见证）/1663-02（tangier见证）；这些不是自动等同各地首次热或区域半人口日期。',
        '[逐事件old/new/delta/date/facts](experiments/ref2_ownership_off_20261117/reference2_ownership_events.json) · [调用分类与代表案例](experiments/ref2_ownership_off_20261117/reference2_ownership_analysis.json)。','',
        '## 对照差值与其它通道','',
        '|商品|正常/关闭：contact正输入|正常/关闭：ownership正输入|关闭后market正/负服务|关闭后邻接正服务|','|---|---:|---:|---:|---:|']
    for g in ['coffee','tea','tobacco']:
        a=c['channels']['reference2'][g];b=c['channels']['ownership_off'][g];lines.append(f"|{g}|{a['input_events']['contact']['positive']}/{b['input_events']['contact']['positive']}|{a['input_events']['ownership']['positive']}/{b['input_events']['ownership']['positive']}|{b['market_positive_services']}/{b['market_negative_services']}|{b['adjacency_positive_services']}|")
    lines.extend(['','关掉的是整个通道；实际差异包含market/adj/contact机会与跨商品反馈。它是给定模型/世界/seed的一次整体干预比较，不把某个source见证或每个+28独占为区域日期变化的唯一原因；关后某些点更早也不表示该通道直接负注入。',
        '![回流外溢](experiments/ref2_ownership_off_20261117/return_spillover_curves.png)',
        'Lisbon/London图是真实单点月度x，只作回流外溢观察，不用来拟合陆地速度或替代区域半人口。原8负约束/7条件在完整表；禁用、未判不算通过，原K heat/marker与wine结构限制保留。','',
        '## 身份、保护与维护','',
        f"新run `{run.relative_to(ROOT)}`，实际6000月R/S/seed0、三商品20893点各501无mask帧；唯一配置差异disabled=[]→[ownership]，s=.8/J=.1517、merchant/world/source/fatigue/阈值与人口均不变。runtime仍 `{ref['runtime_hash']}`。新result `{v['result_sha256']}`，source `{v['source_bundle_sha256']}`。",'',
        '[关闭回流动画](http://127.0.0.1:8778/ref2_ownership_off/?autoplay=1) · [作用表/图](http://127.0.0.1:8778/ref2_ownership_off/effects.html) · [原35＋8＋7](http://127.0.0.1:8778/ref2_ownership_off/benchmarks.html) · [正式参考2](http://127.0.0.1:8778/reference_2/)。',
        '源码：[只读事件分析](../../../tools/obsession_sim/reference2_ownership_analysis.py)、[完整对照导出](../../../tools/obsession_sim/reference2_ownership_review.py)。[97注册/协议](97_Reference_Version_2_Registration_20261117.md)、[完整验证](experiments/ref2_ownership_off_20261117/validation.json)、[完成receipt](experiments/ref2_ownership_off_20261117/completion_receipt.json)。','',
        '接手：98更新参考名/独立诊断导航，96仍解释s.8校准的科学来源。唯一repo C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project，所有repo命令显式绝对workdir、login:false；共享/本地CLAUDE/AGENTS、双BRIEF和双根context累计。固定C:/Users/Hades/anaconda3/envs/eu5/python.exe，PYTHONUTF8=1/PYTHONDONTWRITEBYTECODE=1，写worktree正常require_escalated。不checkout/reset/clean/commit/删run/改ACL或跟随junction；不自行调参/自动化/操作桌面浏览器。',
        'current及参考2始终tmp/land080_full_20261117、config SHA789d52a1bf782c7013aa49f0586e46c1c425eda4a80eed5286683fc0f5cfe827，disabled=[]。按实际需求才用epsilon_experiment --current或--reproduce-run tmp/land080_full_20261117、--months 2、fresh短out；不要把诊断提升current。新诊断复现用本页协议明确--diagnostic-protocol，source自持graph/R_base/own8，普通runtime不符仍拒绝。参考2 registry由本次protocol按SHA绑定，不能追加诊断链接修改它；诊断索引独立文件。固定分工主代理规划审计/GPT-6.1 Sol实现，Sol额度报错先同Sol重试。'])
    (ROOT/HAND).write_text('\n'.join(lines)+'\n',encoding='utf-8')
    changes=[]
    for name in ['current_working_baseline.json','current_published_run.json']:
        p=EXP/name;before=sha(p);meta=read(p);assert meta['run']==ref['run'] and meta['reference_version']==2;meta.update(handoff=HAND,reference_handoff=HAND,ownership_diagnostic=dict(run=str(run.relative_to(ROOT)),url='http://127.0.0.1:8778/ref2_ownership_off/',diagnostic_only_not_current=True,protocol='docs/design/obsession/experiments/ref2_ownership_off_20261117/protocol.json'));write(p,meta);changes.append(dict(path=str(p.relative_to(ROOT)).replace('\\','/'),before_sha256=before,after_sha256=sha(p)))
    p=REPLAY/'land_s080/index.html';before=sha(p);text=p.read_text(encoding='utf-8');assert '参考版本2' in text;text=text.replace('</h1>','</h1><p><a href="../ref2_ownership_off/">关闭领地回流的独立对照动画</a> · <a href="../ref2_ownership_off/effects.html">领地回流作用表与图</a>；本页仍为正常回流参考版本2。</p>',1);p.write_text(text,encoding='utf-8');changes.append(dict(path=str(p.relative_to(ROOT)).replace('\\','/'),before_sha256=before,after_sha256=sha(p)))
    diagnostic_index=dict(reference_version=2,reference_record_sha256=protocol['reference_record_sha256'],current_reference_run=ref['run'],diagnostics=[dict(kind='ownership_off',run=str(run.relative_to(ROOT)),months=6000,result_sha256=v['result_sha256'],source_bundle_sha256=v['source_bundle_sha256'],url='http://127.0.0.1:8778/ref2_ownership_off/',handoff=HAND,not_current=True)])
    write(EXP/'reference_versions/reference_2_diagnostics.json',diagnostic_index)
    p=ROOT/'docs/knowledge/PROJECT_OVERVIEW.md';text=p.read_text(encoding='utf-8');text=text.replace('## Obsession simulator: land-calibrated s.80 foundation','## Obsession simulator: reference2 s.80 foundation');text+='\nReference version2 is the explicitly registered immutable alias of the current all-channel s.80 run, with config/profile/raw identity snapshots in `experiments/reference_versions/reference_2.json`; no reference1 was inferred or Git HEAD tagged. `tmp/ref2_ownoff_20261117` is a separate6000-month ownership-only-off intervention, never current. Its ten-region monthly/35+8+7 comparison and actual event ledger distinguish low-heat supplementation, zero-heat receipt and same-month stacking; witnesses are maximum eligible node IDs and overall differences include other-channel feedback. `reference2_ownership_analysis.py` derives the read-only reference ledger, `reference2_ownership_review.py` validates/exports the independent diagnosis, and98 is the latest reference/diagnostic handoff. The fixed reference registry/config/raw remain unchanged; diagnostic links live in a separate index.\n';p.write_text(text,encoding='utf-8')
    allowed={x['path']:x for x in changes};protected=read(DOCS/'protected_before.json');same=0
    for name,row in protected.items():assert sha(ROOT/name)==(allowed[name]['after_sha256'] if name in allowed else row['sha256']),name;same+=name not in allowed
    for name,row in read(EXP/'land_clock_calibration_20261117/full_raw_manifest.json').items():assert sha(ROOT/name)==row['sha256'] and (ROOT/name).stat().st_size==row['bytes']
    assert sha(EXP/'reference_versions/reference_2.json')==protocol['reference_record_sha256'] and sha(EXP/'current_working_config.json')==ref['config_sha256']
    raw={}
    for p in run.rglob('*'):
        if p.is_file() and 'diagnostic_replay' not in p.relative_to(run).parts:raw[str(p.relative_to(ROOT)).replace('\\','/')]=dict(sha256=sha(p),bytes=p.stat().st_size)
    write(DOCS/'diagnostic_raw_manifest.json',raw)
    receipt=dict(status='documented_pending_final_HTTP_closure',reference2_record_sha256=protocol['reference_record_sha256'],reference2_raw49_bytes=179117572,reference2_raw_all_exact=True,current_scientific_config_sha256=ref['config_sha256'],current_run=ref['run'],current_all_channels_normal=True,diagnostic_run=str(run.relative_to(ROOT)),diagnostic_not_current=True,authorized_navigation_handoff_changes=changes,protected_unchanged=same,diagnostic_raw_files=len(raw),diagnostic_raw_bytes=sum(r['bytes'] for r in raw.values()),handoff=HAND,no_reference_record_mutation=True);write(DOCS/'completion_receipt.json',receipt);print('98 and diagnostic links complete; scientific current/ref2 unchanged')

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--run',required=True);args=ap.parse_args();finish(ROOT/args.run)
if __name__=='__main__':main()
