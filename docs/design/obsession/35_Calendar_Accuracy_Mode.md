# 35 月度完整结算模式：先去性能近似，再评估动力学

> 原始数据保留状态：本页旧run/回放/raw结果已清理，结论与关键数值保留；旧数据链接仅作历史记录（小协议/测试fixture例外）。当前结果与复现入口见[47](47_Current_State_and_Experiment_History.md)。


2026-11-11。实现与92项回归已完成；同参数seed0全世界观察与同次录帧已完成，结果如下。没有部署游戏或Git提交。

## 当前离线推荐

完整配置：[calendar_accuracy/selected_config.json](experiments/calendar_accuracy/selected_config.json)。`p=.008、T=.10、eps=.002、h=.5、β0`保持不变，仅覆盖：

- `execution_mode=calendar_fifo`：取消实际U预算调度限流。
- `aggregate_slices=1`：国家/市场聚合每月完整扫描，去掉12片跨月性能近似。
- `event_country_slice=1`：取消候选国家16片扫描；本次S无事件，因此该项不影响本次轨迹。事件月上限、概率、冷却等玩法规则保留。

旧预算模式仍是核心缺省`budgeted_fifo`，旧配置、源码快照、结果与8772回放全部保留；新离线推荐显式选calendar_fifo，不把旧严格hash断言绕过后重写历史产物。

## 精确执行语义

保持原FIFO顺序与原地读取当前x，不切换成同步读月初快照。每月原prepare/reaction/events之后，shared cleanup/renew/wake全部完成；冻结此刻FIFO长度，只服务这一轮。服务中重新入队的自身或新邻居排到下一月，不while-drain，不在同月反复传播。

这是月离散边界，不是预算拖延。原有活跃节点及直接邻居（排除固定习俗接收点）必须在当月frontier中，frontier全部完成且每节点最多服务一次；运行时每月断言这些条件。固定习俗继续冻结、拒收，不应被错误要求服务。

真实取消处包括共享任务的cleanup/renew/wake容量、全局剩余额度分配、每商品reservation预算检查和事件探测预算拒绝：shared allowance为None，`P.budget=None`，没有改成巨大数字。U仍按原账单记录，480000仅留作参考线；`budget_enforced=false`、`budget_pass=null`，不宣称预算通过/失败，不因参考U跨线停止。

逐月全量聚合仍保留原商品/阶段顺序：prepare与refresh/reaction的先后、coffee→tea→tobacco及当月serve读取时点未改；不能声称所有通道使用同一月初同步状态。因此相对旧run的差异同时包含FIFO限流取消与聚合分片取消，不能全归于其中一项。

## 结果（同参数seed0）

<!--RESULTS_START-->
仅seed0固定参数观察，非30seed正式矩阵；新版U只诊断，不适用旧预算通过/失败判定。

|指标|旧限流/12片|新不限流/逐月全量|
|---|---:|---:|
|到达/24|20|23|
|容差命中/24|2|0|
|2tol命中/24|5|2|
|次序|0.6428571428571429|0.6428571428571429|
|负约束违反|3|3|
|p_K（S诊断）|0.0|0.0|
|峰值U（仅参考）|4249394|8729807|
|总U（仅参考）|17538472942|32806325007|

三中心月末轨迹与服务（各自全6000月中心x>=20月份为热期；一跳服务率）：

|模式/中心|中心首次20年份|一跳到达20|热期一跳服务率|
|---|---:|---:|---:|
|旧/al_mukha|1447.833|4/4|0.728435|
|旧/里斯本|1513.250|0/5|0.416327|
|旧/伦敦|1556.167|5/5|0.478743|
|新/al_mukha|1447.833|4/4|1.000000|
|新/里斯本|1509.000|5/5|1.000000|
|新/伦敦|1541.333|5/5|1.000000|

完整逐靶、速度/覆盖、帧mask与服务数据见[comparison.json](experiments/calendar_accuracy/comparison.json)。每月frontier完成且无重复服务的运行断言已全部通过。当前仅撤除性能近似，不意味着历史正确。
<!--RESULTS_END-->

## 测试与数据

92项通过：原85项模型/结构回归，以及预算小/大不改变calendar轨迹与U、每月最多一次、活跃邻居完成、当月新入队下一月服务、旧模式逐值golden兼容、事件预算绕过、固定习俗边界、无效模式拒绝等检查。legacy小图配置/golden与捕获来源已固化到`fixtures/calendar_fifo_legacy.json`，不依赖ignored tmp。

首次全图启动的两项月0检查问题（固定习俗目的地误计入required、组合记录器finish闭包绑定）均已修正并保留失败源/manifest；没有将失败尝试当结果。随后原运行代码保持不变，月账/服务断言持续在线执行。

同一次全图运行同时只读记录三中心39个咖啡地点的月度账与三商品年度真实x/f，避免为回放重跑。输出源：`tmp/obsession_calendar_accuracy_20261111/`的manifest、result、validation、trace.npz、events、calendar_service_audit及源码快照。原回放数据和旧causal trace不修改。

实现：`structural.py`新增显式分支；`calendar_accuracy_experiment.py`单次运行+记录；`calendar_accuracy_report.py`固定参数对照；`calendar_accuracy_replay_build.py`轻量回放。游戏one-x约束和额外f仍是既有离线原型限制，去性能限流不代表历史已校准或游戏已验收。

## 新旧真实地图比较

新URL为[8773](http://127.0.0.1:8773/)，默认新版“不限流/逐月统计”，可切换旧“限流/分片统计”。对照是旧p=.008/T=.10真x，不是早期p024；两模式同精度。旧[8772](http://127.0.0.1:8772/)保留原内容。

数据齐后保留loopback服务。未来恢复：

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -m http.server 8773 --bind 127.0.0.1 --directory 'C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project/docs/design/obsession/experiments/calendar_accuracy/replay'
```
