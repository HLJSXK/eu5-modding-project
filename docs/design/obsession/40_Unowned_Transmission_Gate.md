# 40 无主地隔断：动态所有权传播门槛

> 原始数据保留状态：本页旧run/回放/raw结果已清理，结论与关键数值保留；旧数据链接仅作历史记录（小协议/测试fixture例外）。当前结果与复现入口见[47](47_Current_State_and_Experiment_History.md)。


2026-11-12。短实验验证通过：当前推荐参数不变，仅开启默认关闭的`fixed.require_owned_transmission`，原西伯利亚无主走廊被隔断；截至1440 Abakasnk、Sarai、Moscow均未出现positive。保留原推荐，不把这一短窗解释为完整历史拟合通过。

## 最小机制

实际邻接贡献要求source与target当月`state.owner>=0`。核心三条累加路径及parent标签共用`edge_allowed`，没有通过漏服务或删队列制造阻断。所有权变化后实时连通/断开，所有有owner的原住民部落照常，不要求欧洲殖民、不加人口阈值、距离或年代门槛。

同一“无主不是传播节点”规则同时排除无主节点direct input、本地反应与market输入；eff/effective_values对其置零，无主固定习俗不计market分子或分母，diagnostics同口径。固定习俗原值不删除，有owner时保留。无主时潜在x/f不清零但暂停本地反应，重新有主后恢复保存状态；这不是另建习惯清除模型。

源代码改动仅core.py、structural.py、local_excitable.py；本轮原文及hash保存在tmp/unowned_gate_baseline_20261112。默认缺省为False，没有修改冻结配置文件。新增检查尚未换算为游戏指令成本；短实验完整月服务方式不变，不以U选参。

## 同世界同seed的1337–1440结果

[小型配对JSON](experiments/unowned_gate/comparison.json)。ON与OFF均1237月，同world/graph，p=.004、T=.06、contact_amount=28及其他字段不变。ON约45.98秒，OFF约60.23秒（并发执行）。

|地点|原推荐首次positive / >=20月|门控开启首次positive / >=20月|
|---|---|---|
|Jiliu（有主固定习俗）|0 / 0|0 / 0|
|Sahar（CHI）|89 / 131|89 / 131|
|Yakesa（CHI）|128 / 163|128 / 163|
|Ollo（CHI）|149 / 188|149 / 188|
|Gulya（无主）|173 / 216|未达 / 未达|
|Abakasnk（GLH）|734 / 787|未达 / 未达|
|Sarai al Jadid（GLH）|803 / 803|未达 / 未达|
|Moscow（MOS）|1168 / 1206|未达 / 未达|

真实存在的物理边Ollo10456(CHI)→Gulya20576(无主)在原模型可通；现在实际edge_allowed=False。上游有主Ollo仍188月达20，Gulya全窗为0；其后无主走廊不能把茶送到金帐远方领地，所以本次观察路径也没有803月的Sarai领地回流。观察点无任何accepted input。这里只证明此世界/seed/窗口下的路径被截断，不声称整个地图永远无其他通路。

OFF独立运行的50个未mask节点1430–1440共11年度量化帧与既存推荐回放逐项完全相等，Moscow首次positive1168、20=1206亦完全恢复，证明默认兼容。ON的相同年度表及逐点首月保存于JSON与原始trace。

## 口径边界与验证

全部24个A/B拟合目标年份均晚于1440：本轮无可评分正式目标，所有后续首次到达均右删失，不算永不到、不计算完整fit达标率或据此换推荐。没有读取留出成绩、没有6000月运行。

主审扩展119项回归通过（含core）；实现者107项通过：任端无主实际邻接不传、有主节点正常、真实apply_state无主→有主后接通/再无主隔断、blocked parent安全、无主custom35/pop9不贡献market，唯一有主x20/pop1使shared_market与diagnostics均为20。market诊断和动力学同分母；land-speed BFS也遵循门控，owner有效性变化会使缓存失效。此前一次普通sandbox测试临时目录权限报错，正常权限升级后完整重跑通过。

另需收敛39的路径解释：原有RuleSimulation初始化本就从runtime边中剔除固定custom源的邻接边；Jiliu35→Sahar年度先后只能作为地理/时序线索，不能称已证明Jiliu直接沿该边输入。固定习俗可先影响国家/market通道，再由动态节点产生前沿。本轮并未改变该既有机制，也不声称选定前沿链是唯一必要因果链。803月Sarai真实ownership跳跃及其来源、Moscow东南前沿仍有39的直接证据。

可复现临时脚本为tmp/unowned_gate_trace_20261112.py与tmp/unowned_gate_off_trace_20261112.py，输出各自tmp/obsession_unowned_gate*_20261112/local_trace.json，包含配置、world/graph/runtime/script hash。已有目录应另存或更名后再跑，避免覆盖结果。未提交或部署。
