"""Finish independent merchant experiment documentation and maintenance pointers."""
from pathlib import Path
import argparse,json,sys
if hasattr(sys.stdout,'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
from .merchant_market_comparison import ROOT,DOCS,BASES,read,write,sha
EXP=ROOT/'docs/design/obsession/experiments';REPLAY=EXP/'epsilon_slowdown/replay'
HAND='docs/design/obsession/100_Session_Handoff_Merchant_Market_Experiment_20261117.md'
def date(t):return '未达' if t is None or t<0 else f'{1337+t//12}-{t%12+1:02d}'
def finish(full):
    v=read(DOCS/'validation.json');c=read(DOCS/'comparison.json');protocol=read(DOCS/'protocol.json');assert v['months']==6000 and v['service_complete'] and v['actual_disabled_rules']==['ownership'];assert not (DOCS/'completion_receipt.json').exists();assert sha(ROOT/protocol['reference_record'])==protocol['reference_record_sha256']
    markets=c['market_comparison'];table=['|实际咖啡市场|分支|私有Mx首次20|实际热人口首次≥50%|峰热人口比例|','|---|---|---|---|---:|']
    for case in markets['cases']:
        for arm in ['reference2','ownership_off','enhanced']:
            x=case[arm];table.append(f"|{case['name']}|{arm}|{date(x['first_market20'])}|{date(x['first_population_half20'])}|{100*x['peak_population_share']:.2f}%|")
    lines=['# 商人返回的市场激活：强增强独立试验','',
        '用户要求商人回流真正作用到目标市场。本次实验以参考2的ownership-off作为底稿，保持ownership关闭；s=.8/J=.1517、原native phase_gain=.16、source/fatigue和历史商人事实/概率/地点+28均不改。正式current仍是参考版本2正常回流，未被本实验替换。','',
        '## 原机制瓶颈与改动','',
        '原商人确有作用：London/Venice市场最终能热，但首商人后分别约56.7/130.9年才私有Mx20。Lisbon原185次实际正contact、私有market峰2.198，始终未半热；+240月所有79个owned成员已有x>0，但仍仅1点hot。瓶颈包括N弱驱动与低态停滞，不能只加单点峰值冒整市效果。',
        '新mechanism：实际原生contact Bernoulli成功后，按事件真实target node的market ID排队；同good/month/market只取max28，下月snapshot接收，不按后来首都改投。market本身f1拒正；location拒收/饱和不自动否定独立market到达。marker仍由Mx>=20产生，不强设、不重置f。只有实际吸收时才一次FIFO唤入该市场当前owned非zone成员，origin不身份排除，之后走原服务。',
        'native signed output按外来pulse之前的native stage/q计算；merchant专属gain1乘实际市场吸收delta。外来正项不再乘.4/.8；fullf地点按分量拒正留负，避免正商人输入把native冷却隐藏。全局自然market gain没有变。','',
        '## 已执行原生验证','',
        '31节点/30等人口目的市场、无邻接边，真实一次t0商人+28、t1撤驻商。原版仅1/30热、Mx峰.169；pulse28+旧gain.16让B0 half=t26，但wine1200月仍仅1/30；仅merchant gain1让B0 half=t1、wine half=t9，市场峰约98.87。它是明显强增强，不是温和微调或历史校准。',
        'forward/reverse真实源/目的、source f1 marker输出、独立location/market f门禁、native负+外来正的fullf接收、partialf不比例缩、同月max合并/下一月冻结均有聚焦验证。K5用实际服务后接受商人分量的真实node/country before，market-private arrival无伪造node+28；K4每月真实country集合保留。Compact1个长期见证与29个实际receiver的密集核验总量/first/physics/U/RNG相同。','',
        '## 完整三方实际市场效果','',*table,'',
        '上表均是3处已核完整monthly cohort的基准与新增强每月真实state.market/owner/pop；包含f1、冷、不可达eligible人口，不把marker或单点当市场热。其它旧市场只有年度全图精度，不伪造月度首达。anchor城市首contact、整个market首contact与actual absorbed market pulse分开存；耗时不混起点。','',
        '![三方实际市场覆盖](experiments/merchant_market_activation_20261117/three_arm_market_effect.png)','',
        '增强市场half累计月数/最长连续月数：'+ '；'.join(f"{x['name']} {x['enhanced']['months_population_atleast_half']}/{x['enhanced']['longest_consecutive_months_half']}" for x in markets['cases'])+'。',
        '新增强半热持续月份总数/最长连续段在market_comparison.json，区分瞬时尖峰与持续覆盖。原35＋8＋7与原10区域口径副作用全部保留；强传播可能明显更早，不用这些分数自动替换参考2。','',
        '|全局24正式fit|参考2正常|关ownership原商人|关ownership增强商人|','|---|---:|---:|---:|',
        *[f"|{label}|{c['global_benchmarks']['reference2'][key]}|{c['global_benchmarks']['ownership_off'][key]}|{c['global_benchmarks']['enhanced'][key]}|" for key,label in [('reached','到达'),('within_tol','严格容差'),('within_2tol','累计2tol')]],'',
        '## 范围与可维护性','',
        '实际服务/扫描/_push成本均计入U；calendar_fifo原来就完整服务frontier且预算None，480000是记录overrun的诊断线，不是此实验新放宽。小fixture低于诊断线不代表全世界/Jomini部署预算通过。真实ledger与full结果提供成本变化。',
        '实际三方U成本见budget_comparison.json；关回流原版peak U6980466，增强8561989，总U28179054414→29547063119（约+4.85%），两者6000月都高于480000诊断线。所有原frontier实际完整服务，未新增或放宽预算cap。',
        '外来分量接收以batch汇总并intern证据，长期只保首次国家/欧洲真实见证；不复制百万节点长ancestry。native contact地点计数和market-scope计数分开，不把两个scope相加冒商人次数。所有源/目的facts和actual clamp分量可追溯，分量记账不是整段因果净贡献。','',
        f"新run `{full.relative_to(ROOT)}`，6000月三商品20893节点各501无mask帧；runtime `{v['runtime_hash']}`，result `{v['result_sha256']}`，source `{v['source_bundle_sha256']}`。旧基准与参考2 registry/config/raw保持。",'',
        '[实验动画](http://127.0.0.1:8778/merchant_market_gain1/?autoplay=1) · [三方市场效果](http://127.0.0.1:8778/merchant_market_gain1/market_effects.html) · [完整35＋8＋7](http://127.0.0.1:8778/merchant_market_gain1/benchmarks.html) · [参考版本2](http://127.0.0.1:8778/reference_2/)。',
        '[协议](experiments/merchant_market_activation_20261117/protocol.json)、[preflight](experiments/merchant_market_activation_20261117/preflight.json)、[市场数据](experiments/merchant_market_activation_20261117/market_comparison.json)、[完整比较](experiments/merchant_market_activation_20261117/comparison.json)、[验证](experiments/merchant_market_activation_20261117/validation.json)、[完成receipt](experiments/merchant_market_activation_20261117/completion_receipt.json)。',
        '脚本：merchant_market_probe.py/checks.py/comparison.py/review.py；新只读merchant_market_observer.py保存真实市场月度覆盖。旧基准归档入口及接手见100。']
    (ROOT/'docs/design/obsession/99_Merchant_Market_Activation_Experiment_20261117.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    hand=f'''# 接手：商人市场激活独立实验，参考2保持

2026-11-17。唯一repo C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project，所有repo命令显式绝对workdir、PowerShell login:false。共享/本地CLAUDE/AGENTS、双BRIEF、双根context累计。固定Python C:/Users/Hades/anaconda3/envs/eu5/python.exe，PYTHONUTF8=1/PYTHONDONTWRITEBYTECODE=1，写正常require_escalated；不checkout/reset/clean/commit/删raw/改ACL/跟随junction、不自动化/桌面浏览器。

100更新维护入口及本实验导航，99是新机制/结果；参考2仍tmp/land080_full_20261117正常全通道，s.8/J.1517、disabled=[]，registry SHA4b2e0fc42213e69f48ea109420dece47172ccddd2b2d4c0597e671e6a80c63c3、科学config789d52a1bf782c7013aa49f0586e46c1c425eda4a80eed5286683fc0f5cfe827原bytes不改。原ownership-off tmp/ref2_ownoff_20261117是本实验底稿，非参考2/current。

新独立完整run {full.relative_to(ROOT)}；ownership保持关闭，仅新增merchant_market_pulse=28、merchant_market_wake=True、merchant_market_receipt_gain=1。新runtime {v['runtime_hash']}，result {v['result_sha256']}，source {v['source_bundle_sha256']}。world/graph/own8、s.8/J.1517/native gain.16/概率/地点+28/原事实都不改。source marker资格/host-local residency保持；pulse取真实target market、下一月max批处理，实际吸收一次FIFO唤醒；fullf分量门禁、native负cooling、origin x0/f1保持。K5新增真实接收类型，K4每月实际country summary保留，不改阈值/目标/人口分母。

这是用户请求再看的强实验，不自动替换current，不按早/晚分数选best。三方market覆盖与持续性、旧baseline精度边界见99/market_comparison。原London/Lisbon/Venice同步cohort已验证完整monthly；其它旧市场只年度观测。新增强每月真实owned非zone市场分母包含所有f1/冷人口。

**维护身份：workspace现在是新kernel，不能在它上面把旧参考2/旧off标成同一物理复现。--current和普通不同runtime reproduce明确拒绝。**旧源代码逐SHA归档，使用已验证入口（fresh短out，只按实际需求；不自动新6000）：
```powershell
$env:PYTHONUTF8='1'; $env:PYTHONDONTWRITEBYTECODE='1'
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -B -m tools.obsession_sim.archived_reference_runner --reference ref2 --months 2 --out <fresh>
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -B -m tools.obsession_sim.archived_reference_runner --reference ownership-off --months 2 --out <fresh>
```
包/README/receipt在tmp/merchant_market_archived_reference，实际18物理文件+8observer含1重叠共25独立绑定源码；support helper独立登记。旧off使用原diagnostic recipe，避免默认exp.one清掉ownership。已真2月复现并核actual flags、全部输出NPZ前缀/NaN、3goods12初帧、graph/R_base/own8。新实验只有显式--merchant-protocol允许旧source+新runtime；同新kernel复现新增强可--reproduce-run其自持run、--months2、freshout，ownership flags显式保留。global frozen元数据不改；历史source/reproduction标签不是备用加载器。

[独立增强动画](http://127.0.0.1:8778/merchant_market_gain1/)；[三方效果](http://127.0.0.1:8778/merchant_market_gain1/market_effects.html)；[正式参考2](http://127.0.0.1:8778/reference_2/)。99/协议/preflight/validation/completion receipt和raw均保留，不改immutable reference record追加字段。固定主代理规划审计/GPT-6.1 Sol实现，额度错误先同Sol重试。
''';(ROOT/HAND).write_text(hand,encoding='utf-8')
    changes=[]
    for name in ['current_working_baseline.json','current_published_run.json']:
        p=EXP/name;old=sha(p);meta=read(p);assert meta['run']=='tmp/land080_full_20261117' and meta['runtime_hash']==protocol['source_runtime_hash'];meta.update(handoff=HAND,entrypoint='-B -m tools.obsession_sim.archived_reference_runner --reference ref2 --months 2 --out <fresh>',reproduction_entrypoint='-B -m tools.obsession_sim.archived_reference_runner --reference ref2 --months 2 --out <fresh>',workspace_runtime_requires_archive=True,merchant_experiment=dict(run=str(full.relative_to(ROOT)),url='http://127.0.0.1:8778/merchant_market_gain1/',not_current=True,runtime_hash=v['runtime_hash']));write(p,meta);changes.append(dict(path=str(p.relative_to(ROOT)).replace('\\','/'),before_sha256=old,after_sha256=sha(p)))
    for folder in ['land_s080','ref2_ownership_off']:
        p=REPLAY/folder/'index.html';old=sha(p);text=p.read_text(encoding='utf-8').replace('</h1>','</h1><p><a href="../merchant_market_gain1/">商人市场激活强增强（独立实验）</a> · <a href="../merchant_market_gain1/market_effects.html">三方实际市场效果</a></p>',1);p.write_text(text,encoding='utf-8');changes.append(dict(path=str(p.relative_to(ROOT)).replace('\\','/'),before_sha256=old,after_sha256=sha(p)))
    p=ROOT/'docs/knowledge/PROJECT_OVERVIEW.md';text=p.read_text(encoding='utf-8');text=text.replace('Start at96 handoff and95 report. Maintenance `epsilon_experiment --current` or `--reproduce-run tmp/land080_full_20261117` withfresh shortout uses own graph/R_base/own8;', 'Start at100 handoff/99 merchant experiment report, retaining98 baseline report. The workspace now has a new merchant kernel, so old reference2/off maintenance must use `archived_reference_runner --reference ref2|ownership-off --months 2 --out <fresh>` and its SHA-bound old producer; ordinary current/reproduce rejects a different runtime. Each uses own graph/R_base/own8;');text+='\nThe independent merchant-market experiment keeps ownership off and s.8/J.1517/native gain.16, adding actual-contact next-month max28 market pulses, merchant-only gain1 and one event-limited FIFO wake on absorption. Native negative and merchant positive components respect receiver fatigue separately; market/source facts, probability and history remain. Real received components use compact per-batch aggregates, actual country/Europe first witnesses and monthly K4 country summaries; old accepted-location contact counters are not double-counted. MerchantMarketObserver records current actual market members/population monthly, retaining f1/cold denominator members. New6000 three-good animation and original benchmarks/10-region tables are independent; reference2/current/immutable registry remain unchanged. Tools merchant_market_probe/checks/comparison/review and archived_reference_runner provide validation/reproduction;100 explains runtime identity.\n';p.write_text(text,encoding='utf-8')
    allowed={x['path']:x for x in changes};protected=read(DOCS/'protected_before.json')
    for name,row in protected.items():assert sha(ROOT/name)==(allowed[name]['after_sha256'] if name in allowed else row['sha256']),name
    raw={}
    for p in full.rglob('*'):
        if p.is_file() and 'merchant_replay' not in p.relative_to(full).parts:raw[str(p.relative_to(ROOT)).replace('\\','/')]=dict(sha256=sha(p),bytes=p.stat().st_size)
    write(DOCS/'raw_manifest.json',raw);write(DOCS/'completion_receipt.json',dict(status='documented_pending_HTTP_closure',current_reference2_unchanged=True,reference_record_sha256=protocol['reference_record_sha256'],scientific_config_sha256='789d52a1bf782c7013aa49f0586e46c1c425eda4a80eed5286683fc0f5cfe827',authorized_metadata_navigation_changes=changes,raw_files=len(raw),raw_bytes=sum(x['bytes'] for x in raw.values()),all_old_scientific_raw_exact=True,new_experiment_not_current=True,archived_maintenance_receipts='tmp/merchant_market_archived_reference',handoff=HAND));print('99/100 and maintenance/nav documented; reference2/current not replaced')

def main():
    raise RuntimeError('Historical comparison/review CLI retired by current+best retention. Original full parent/screen raw intentionally removed; never substitute another run. Use epsilon_experiment --current for retained current, archived_reference_runner --reference ref2 for retained best; see handoff102 and retired science summaries.')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',required=True);a=p.parse_args();finish(ROOT/a.run)
if __name__=='__main__':main()
