"""Prepare/apply the explicitly audited selected s.80 current promotion."""
from pathlib import Path
from copy import deepcopy
import argparse, hashlib, json, sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from .land_calibration_review import ROOT,DOCS,read,write,sha
EXP=ROOT/'docs/design/obsession/experiments'
REPLAY=EXP/'epsilon_slowdown/replay'
FULL=ROOT/'tmp/land080_full_20261117'
PLAN=DOCS/'promotion'
HAND='docs/design/obsession/96_Session_Handoff_Land_Calibrated_S080_20261117.md'
def pack(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def digest(v):return hashlib.sha256(v).hexdigest()

def prepare():
    v=read(DOCS/'full_validation.json');assert v['status']=='complete_full6000_ready_for_audited_promotion';m=read(FULL/'run_started.json');assert m['config']['fixed']['endogenous_time_scale']==.8
    review=read(DOCS/'selected_s080_full_review/comparison.json');oldbase=read(EXP/'current_working_baseline.json');assert oldbase['run']=='tmp/slow10_20261117'
    raw={}
    for p in FULL.rglob('*'):
        if p.is_file() and 'land_replay' not in p.relative_to(FULL).parts:raw[str(p.relative_to(ROOT)).replace('\\','/')]=dict(sha256=sha(p),bytes=p.stat().st_size)
    write(DOCS/'full_raw_manifest.json',raw);n=len(raw);size=sum(r['bytes'] for r in raw.values());cfg=pack(m['config']);cfgsha=digest(cfg)
    identity=dict(run='tmp/land080_full_20261117',config_file='current_working_config.json',config_sha256=cfgsha,runtime_hash=m['runtime_hash'],world_hash=m['world_hash'],graph_hash=m['graph_hash'],source_bundle_sha256=v['source_bundle_sha256'],result_sha256=v['result_sha256'],saved_world_inputs=m['saved_world_inputs'],months=6000,mode='S',seed=0,fit_only=True,J=.1517,endogenous_time_scale=.8,disabled_rules=[],handoff=HAND)
    comps=[dict(run='tmp/j1517_play_20261116',role='Original s1 comparison'),dict(run='tmp/slow10_20261117',role='Tenfold-slow s.1 endpoint comparison'),dict(run='tmp/ownoff1517_20261116',role='Original-speed ownership-off sensitivity diagnostic')]
    baseline=deepcopy(oldbase);baseline.update(identity,version='2026-11-17-land-calibrated-s080',status='User-requested actual land-region calibration selected s.80;original speed80%,20% reduction;not global fit ranking',comparison_runs=comps,selection_basis='Actual core4+declared mainland audit:3/4 core within windows,0 early lower-window misses;Hedjaz/Egypt/Persia/Austria/NG within windows;Levant/Balkan/Italy residuals retained',reproduction_entrypoint='-m tools.obsession_sim.epsilon_experiment --reproduce-run tmp/land080_full_20261117 --unmasked-playback --months 2 --out <fresh>',historical_provenance=dict(source_run='tmp/slow10_20261117',comparison_run='tmp/j1517_play_20261116',selection_decision='docs/design/obsession/experiments/land_clock_calibration_20261117/selection_decision.json'))
    published=read(EXP/'current_published_run.json');published.update(identity,kind='Current land-region-calibrated foundation s.80;all normal channels',animation_version=v['cache_version'],animation_url='http://127.0.0.1:8778/land_s080/?v='+v['cache_version']+'&autoplay=1',benchmarks_url='http://127.0.0.1:8778/land_s080/benchmarks.html',curves_url='http://127.0.0.1:8778/land_s080/calibration.html',benchmark_totals=v['benchmark_totals'],benchmarks_markdown='docs/design/obsession/experiments/epsilon_slowdown/replay/land_s080/benchmarks.md',benchmarks_json='docs/design/obsession/experiments/epsilon_slowdown/replay/land_s080/benchmarks.json',comparison_runs=comps,selection_basis=baseline['selection_basis'])
    writes={EXP/'current_working_config.json':cfg,EXP/'current_working_baseline.json':pack(baseline),EXP/'current_published_run.json':pack(published)}
    url='land_s080/?v='+v['cache_version']+'&autoplay=1';writes[REPLAY/'index.html']=('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url='+url+'"><title>当前陆路校准s=.80</title><p><a href="'+url+'">当前基础：原速度80% · 降20% · 全通道正常</a></p><script>location.replace('+json.dumps(url)+');</script>\n').encode('utf-8')
    for folder in ['adjacency_J01517','ownership_off_J01517']:
        p=REPLAY/folder/'index.html';text=p.read_text(encoding='utf-8').replace('href="../slow10_J01517/">当前基础：内生传播十倍慢','href="../">当前工作基础').replace('href="../slow10_J01517/">当前基础：内生传播十倍慢（全通道正常）','href="../">当前工作基础（全通道正常）');writes[p]=text.encode('utf-8')
    p=REPLAY/'slow10_J01517/index.html';text=p.read_text(encoding='utf-8').replace('当前基础：传播十倍慢 · 内生时钟0.1','十倍慢端点对照 · 内生时钟0.1').replace('当前工作基础已按用户要求推广；旧速度两个页面保留作比较，后续指定商人加速尚未新增。','本页保留s=.1过慢端点；当前基础已按陆路表校准为s=.80。').replace('</h1>','</h1><p><a href="../">前往当前工作基础</a>；本页数据保留为十倍慢对照。</p>',1);writes[p]=text.encode('utf-8')
    p=REPLAY/'land_s080/index.html';writes[p]=p.read_text(encoding='utf-8').replace('<h1>陆路校准基础 · 内生时钟s=.80</h1>','<h1>当前基础：陆路校准 · 原速度80%（s=.80）</h1>').encode('utf-8')
    table=(DOCS/'selected_s080_full_review/report.md').read_text(encoding='utf-8')
    report='''# 陆路benchmark实际校准：原速度降低20%，选定s=.80

用户本轮要求按主要陆路区域的历史表找一个合理速度；这一要求优先于上一轮先固定十倍慢的阶段目标。选定s=.80，是相对原s1速度降低20%、内生过程约延长25%；相对过慢对照s=.1是加快8倍。没有把.1→.8称作再减80%，没有按葡萄牙/英国/低地/印度或全局总分选参。

## 估计如何得到

原源实际1446-12/m1319开始，源点首次x20为1447-07/m1326，Yemen区域半人口为1457-01/m1440。以源后的传播时长而非绝对年份比例估计，汉志/埃及年度样本/黎凡特/波斯的中心匹配s约.819/.849/.861/.763；不同源口径的敏感性保留在source_relative_estimates.json。源区域本身会随s漂移，不能当固定截距。

原Balkan1585-07已经比1555中心晚30.5年；Austria1581-02却早约105年。单一尺度近似对这些区域有冲突，实际正常模型还有market/ownership/区外商人路径。因此先以有据s.8实测4800月，主代理审计后选定，不再加参数点：核心3/4入窗、0提前出下界，且Hedjaz/Egypt/Persia/Austria/NG五处入原窗；Levant晚9.17年出上界、Balkan更晚等残差如实保留。

## 实测区域表

'''+table+'''

## 实际路线，不能冒称纯邻接因果

原Bruges/node1094在1555-08实际接受reverse contact +28（rw_por_bruges_antwerp），首次正/首次20同月。2月后Vienna/node1377从Bruges接受ownership +28（eu_hab_burgundian_lowcountries），随后Austria区域1581-02达到半人口。它是实际注入链线索，不证明唯一必要父。

s.8实测Bruges到1661-11才首20、无直接正inject；Vienna1665-01的ownership来自另一来源及eu_hab_royal_hungary_1526。Austria改善不能全部解释成连续陆地速度的独立净效应。NG及Italy接触也有直接商人输入；0直接contact并不排除ownership/market或区外捷径。历史事实、商人/ownership概率与28点剂量均未更改，也没有新指派商人。

## 完整模型与复现

完整新run不是4800筛选冒充：独立重跑6000月、三商品20893节点各501无mask帧。前4800真实monthly/selected99/区域hot bits与人口前缀逐值核验，允许同位置NaN；全图只比共同标准年度0..4788的400帧，screen额外4799不在full501帧内，没有插值或新增checkpoint。原35＋8＋7定义和正式split不改；Egypt/France/Italy接触的新增月度校准单独记录，旧holdout年度样本不冒精确月日期。

物理kernel/runtime仍f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75；相对原current只改一个时钟.1→.8。市场相对.5成为有效.4，source月offer1.6、240内生月约300日历月。J=.1517、阈值/原人口分母、满疲劳门禁、marker与原FIFO保持；原global frozen元数据不改。正常商人/领地/market活动保留，随机候选与实际落点可随状态反馈改变。

[当前动画](http://127.0.0.1:8778/) · [10区域校准与残差](http://127.0.0.1:8778/land_s080/calibration.html) · [原35＋8＋7完整表](http://127.0.0.1:8778/land_s080/benchmarks.html)。

原始/复现：[估计](experiments/land_clock_calibration_20261117/source_relative_estimates.json)、[选择决定](experiments/land_clock_calibration_20261117/selection_decision.json)、[完整比较](experiments/land_clock_calibration_20261117/selected_s080_full_review/comparison.json)、[完整验证](experiments/land_clock_calibration_20261117/full_validation.json)、[推广receipt](experiments/land_clock_calibration_20261117/promotion_receipt.json)。脚本：[monthly observer](../../../tools/obsession_sim/land_calibration_observer.py)、[估计/实测对照](../../../tools/obsession_sim/land_calibration_review.py)、[完整导出/prefix检查](../../../tools/obsession_sim/land_calibration_full_review.py)。
'''
    writes[ROOT/'docs/design/obsession/95_Land_Clock_Calibration_S080_20261117.md']=report.encode('utf-8')
    hand=f'''# 新session交接：当前陆路校准基础s=.80

2026-11-17。唯一repo `C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project`，所有repo命令显式此绝对workdir、PowerShell login:false。先共享CLAUDE/AGENTS、再本地CLAUDE/AGENTS及双BRIEF、跑双根context。固定Python `C:/Users/Hades/anaconda3/envs/eu5/python.exe`，PYTHONUTF8=1/PYTHONDONTWRITEBYTECODE=1；写worktree正常require_escalated。不checkout/reset/clean/commit、不新worktree/删旧raw/改ACL/跟随junction删除。

96覆盖94及更早文档的current描述；95是本次完整校准结果。用户本轮明确按陆路表找合理速度，优先于前一阶段十倍慢固定目标。选s=.80=原速度80%/减20%，内生过程约长25%；相对s=.1过慢端是加快8倍。没有新增商人指派，没有关闭现有通道，没有按全局分数选择。

当前自持run `tmp/land080_full_20261117`，{n}raw文件/{size}逻辑B；6000月R/S/seed0、三商品20893地点各501无mask帧。result `{v['result_sha256']}`；source `{v['source_bundle_sha256']}`；runtime `{m['runtime_hash']}`；world `{m['world_hash']}`；graph `{m['graph_hash']}`。current config SHA `{cfgsha}`，逐值等完整run.config，s=.8/J=.1517/disabled=[]/rollbacks=[]。

来源：原s1作为历史对照，原current s.1为过慢端点；实际s.8筛选4800月后，审计选择固定并独立完整6000。前4800月真实数组/事件/校准比对；全图只比共同年度0..4788，不冒4799全图对比。具体prefix与raw SHA在full_validation/promotion_receipt。

原源1446-12激活、源点1447-07首次20、区域源1457-01；三种起算敏感性有独立估计文件。实测汉1506-01/埃1522-09/波1567-03/Austria1695-09/NG1702-10落原窗；Levant1559-03晚9.17年出上界、Balkan1618-12更晚、Italy接触早与其它未达均保留，不说所有陆路已解。原Vienna←Bruges是在商人落地后2月的ownership实际跳跃，新s.8的实际source route不同；正常mixed模型并非纯邻接反事实。Egypt/France/Italy接触新增月度观察不改变旧formal split或人口分母。

[根当前动画](http://127.0.0.1:8778/) → land_s080；[校准表/图](http://127.0.0.1:8778/land_s080/calibration.html)；[原35＋8＋7表](http://127.0.0.1:8778/land_s080/benchmarks.html)。原s1、s.1与ownership-off raw均保留不改；旧页面只改对照标题/当前根导航，dynamic/map/markers/benchmark不变。Shared references/global frozen metadata保留原有效状态。

维护仅按需要用fresh短out，不自动扫参或跑6000：
```powershell
$env:PYTHONUTF8='1'; $env:PYTHONDONTWRITEBYTECODE='1'
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --months 2 --out <fresh>
# 或 --reproduce-run tmp/land080_full_20261117
```
只读被选run自己的graph/R_base/8 registered inputs并验原manifest SHA；历史source/reproduction标签不作外部加载器。普通不同runtime的reproduce仍拒绝；land协议显式绑定当前源/原s1比较/profile。不要改global structural_config/frozen_manifest设置时钟。

[95](95_Land_Clock_Calibration_S080_20261117.md)、[full validation](experiments/land_clock_calibration_20261117/full_validation.json)、[选择决定](experiments/land_clock_calibration_20261117/selection_decision.json)、[推广receipt](experiments/land_clock_calibration_20261117/promotion_receipt.json)。源码与raw复现路径见95。固定分工仍主代理规划审计/GPT-6.1 Sol实现数据；Sol错误先重试同Sol，不擅自换模型。不操作桌面浏览器或创建自动化。
''';writes[ROOT/HAND]=hand.encode('utf-8')
    p=ROOT/'docs/knowledge/PROJECT_OVERVIEW.md';text=p.read_text(encoding='utf-8');pos=text.index('## Obsession simulator:');section=f'''## Obsession simulator: land-calibrated s.80 foundation

No obsession gameplay code is deployed. Current user-selected offline foundation is `tmp/land080_full_20261117`: s=.80/J=.1517/all normal channels, original speed reduced20% and endogenous duration about25% longer; previous s.1 is retained as the tenfold-slow endpoint. Three selectors and8778 root point to `land_s080/`. Full6000 R/S/seed0, three goods20893 nodes/501 unmasked frames, {n}immutable raw files/{size}logical bytes. Result `{v['result_sha256']}`, runtime `{m['runtime_hash']}` identify it.

Selection followed user-authorized regional land calibration, not global fit score: source-relative original timing suggested s.76–.86, actual s.8 screen4800 then independent6000. Hedjaz/Egypt/Persia/Austria/NG fit original windows;Levant is9.17years after its upper window andBalkan later, withItaly/France residuals retained. Original Austria early timing had an actual merchant landing inBruges followed2months later byownership toVienna; mixed normal output is not an adjacency-only causal clock. Original source, thresholds/population and35+8+7 splits remain; Egypt/France/Italy-contact monthly calibration is separate from formal scores.

One endogenous clock scales location reaction/fatigue, adjacency cumulative input, dynamic market reaction/drive/signed output and continuous source age. Relative market.5 becomes effective.4;continuous source1.6/calendar month for about300months retains normalized pulse. Historical facts and merchant/ownership probabilities/28-point impulses remain calendar inputs; no new merchant facts or disabled channels. Full-fatigue gates, origin x0/f1,marker latch,nonstacking any-hot andmonthly FIFO stay. Actual dates can respond nonmonotonically via market/remote opportunity feedback.

Start at96 handoff and95 report. Maintenance `epsilon_experiment --current` or `--reproduce-run tmp/land080_full_20261117` withfresh shortout uses own graph/R_base/own8; global frozen metadata remains valid and is not rewritten. Original s1/s.1/ownership-off raw are preserved comparisons. `land_calibration_observer.py` measures original regional thresholds/current full population monthly without altering formal splits; `land_calibration_review.py` derives source-relative estimates andactual10-region comparisons; `land_calibration_full_review.py` verifies4800 prefixes/common annual frames andexports fullanimation/calibration/original benchmark tables; `land_calibration_promote.py` stages/applies audited selectors/navigation/handoff. Earlier native10x evidence andtest-only archived fixtures remain historical tools, not replacements for currentdata.
''';writes[p]=(text[:pos]+section).encode('utf-8')
    PLAN.mkdir(exist_ok=True);plan=dict(status='prepared_only_waiting_parent_audit',identity=identity,files=[])
    for p,data in writes.items():
        rel=p.relative_to(ROOT);before=p.read_bytes() if p.exists() else None;stage=PLAN/'staged'/rel;stage.parent.mkdir(parents=True,exist_ok=True);stage.write_bytes(data)
        if before is not None:
            backup=PLAN/'before'/rel;backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(before)
        plan['files'].append(dict(path=str(rel).replace('\\','/'),before_sha256=digest(before) if before is not None else None,after_sha256=digest(data),staged=str(stage.relative_to(ROOT)).replace('\\','/')))
    write(PLAN/'plan.json',plan);print('PREPARED',len(writes),'writes; no selectors changed;plan',str((PLAN/'plan.json').relative_to(ROOT)))

def apply():
    plan=read(PLAN/'plan.json');assert plan['status']=='prepared_only_waiting_parent_audit'
    for row in plan['files']:
        p=ROOT/row['path'];assert (sha(p) if p.exists() else None)==row['before_sha256'];data=(ROOT/row['staged']).read_bytes();assert digest(data)==row['after_sha256'];p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.land-new');tmp.write_bytes(data);tmp.replace(p)
    allowed={r['path']:r for r in plan['files']};protected=read(DOCS/'protected_before.json');nav=[];same=0
    for name,row in protected.items():
        if name in allowed:assert sha(ROOT/name)==allowed[name]['after_sha256'];nav.append(name)
        else:assert sha(ROOT/name)==row['sha256'] and (ROOT/name).stat().st_size==row['bytes'];same+=1
    raw=read(DOCS/'full_raw_manifest.json')
    for name,row in raw.items():assert sha(ROOT/name)==row['sha256'] and (ROOT/name).stat().st_size==row['bytes']
    receipt=dict(status='promoted_pending_current_short_check',plan_sha256=sha(PLAN/'plan.json'),identity=plan['identity'],authorized_writes=plan['files'],protected_unchanged=same,authorized_prior_navigation=nav,all_retained_raw_and_old_dynamic_exact=True,new_full_raw_files=len(raw),new_full_raw_bytes=sum(r['bytes'] for r in raw.values()),new_full_raw_all_exact=True,handoff=HAND)
    write(DOCS/'promotion_receipt.json',receipt);print('APPLIED promotion; pending actual current2month+HTTP closure')

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--prepare',action='store_true');ap.add_argument('--apply',action='store_true');args=ap.parse_args();assert args.prepare!=args.apply
    if args.prepare:prepare()
    else:apply()
if __name__=='__main__':main()
