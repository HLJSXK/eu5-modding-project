# 痴迷模拟：当前入口

[用户选定检查点59](59_User_Selected_Checkpoint_20261114.md)记录本次选定版本、Git恢复范围与必须保留的本地输入依赖。

可见确认：用户Esc中止浏览器电脑操作，已停止全部UI，尚未完成可见画面确认；HTTP/hash验证已完成。

当前为[市场计数完整试验58](58_Market_Count_Full_Trial.md)，[机制定义57](57_Market_Hot_Count_Input.md)；[56](56_Session_Handoff_20261113.md)保留之前清理/输入交接背景。正确工作树`codex/obsession`，保留全部未提交成果，历史任务不自动提交Git（本次用户明确授权checkpoint提交，见59）。

- [本轮动画](http://127.0.0.1:8778/?v=4738d6f2f4b5fdf8-market-count&autoplay=1)＋[完整35＋8＋7表](experiments/market_hot_count/benchmarks.md)；[当前发布指针](experiments/current_published_run.json)。
- [直接H=.7旧均值输入对照](http://127.0.0.1:8778/hot_h07/)及其完整表、原始结果完整保留；更早[H1修复v2](http://127.0.0.1:8778/any_hot_v2/)也保留。
- 当前run：`tmp/obsession_market_count_full_20261114_retry1`；R/S/seed0、6000月、fit-only，三商品各501帧全显示。
- 21/24到达，严格tol3→6，累计2tol14→14；互斥6严格/8仅2tol/7超2tol/3未达。仍缺Italy coffee7、北欧tea11、Guinea tobacco9，两negative和K1/K2/K5仍失败，不是历史/多种子/实机验收通过。

三商品每市场月初当前effective≥20的有主非习俗地点绝对数×.001，替代旧均值internal；只在原正常服务节点接收，含排队冷点；保留亲和/政策/B。count停旧market_wake并保留正subdelta剂量，其他country/节点/邻接调度保留。咖啡H=.7/J=.18、茶烟草p=.003不改。当前结果属于上述组合变化，没有单独计数公式因果归因。

首轮导出int64失败已保留其result/身份；修复observer后独立重试完整导出，科学字段与首轮精确相同。实际run与验证证据以58/full_validation为准。默认代码配置仍legacy；current_working是冻结旧p375参考，不能当最新试验。

## 清理和最小命令

[11月13日历史删后审计](cleanup_20261113/post_cleanup_validation.json)：当时删除91文件/481.02MiB逻辑字节，保H＋v2两完整数据、必要saved inputs和真实归档测试小证据；没有重新跑6000月。源码、历史报告、小协议/config、fixture、junction和外部目标保留。

```powershell
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
$env:PYTHONUTF8='1'
& $env:EU5_PYTHON -m tools.obsession_sim.remote_propagation_acceptance --receipt tmp/session_handoff_check/acceptance.json
& $env:EU5_PYTHON -m tools.obsession_sim.epsilon_experiment --reproduce-run tmp/obsession_market_count_full_20261114_retry1 --months 2 --out tmp/obsession_next_session_probe
```

输出目录必须新建。两月只是输入/初始化短检；以后明确需要完整复现时去掉`--months 2`，默认6000月。`--reproduce-run`独立读该run保存输入，不与`--current`/候选协议混用；旧`--current`仍指冻结p375。详细服务/发布、身份与依赖见56，不按已退役比较CLI直接续跑。

每轮full强制30实际通过、零skip/xfail；动画与完整逐条表同run交付并比较前版，主代理主动可见播放，不等用户再问。connector queued不算展示；Windows授权可见浏览器已验证可行。用户当前只准备新session，本次不再操作UI或开新模型试验。

## 设计与实验历史索引

09–45旧原始结果/回放链接仅作历史记录；结论保留于原文及47，小参数/协议/fixture例外仍可用。

|编号|文档|保留状态|
|---|---|---|
|01|[01 局势框架：单变量地点状态](01_Situation_Framework.md)|基础设计|
|02|[02 单变量地点扩散模型](02_Spread_Model.md)|基础设计|
|03|[03 商品档案与历史痴迷目录](03_Goods_Profiles.md)|基础设计|
|04|[04 局势事件](04_Events.md)|基础设计|
|05|[05 局势行动](05_Situation_Actions.md)|基础设计|
|06|[06 风尚创造（通用痴迷）](06_Player_Fashions.md)|基础设计|
|07|[07 界面与地图模式](07_UI_and_Map_Modes.md)|基础设计|
|08|[08 技术实现](08_Technical_Implementation.md)|基础设计|
|09|[09 历史校准](09_Historical_Calibration.md)|历史结论；raw已退休|
|10|[10 单变量地点算法：侵入式队列与有界服务](10_Location_Diffusion_Algorithm.md)|历史结论；raw已退休|
|11|[11 历史波次排期与退场：统一扩散与历史热点](11_Historical_Wave_Schedule.md)|历史结论；raw已退休|
|12|[12 百年窗口与单变量容量](12_Century_Windows_and_Capacity.md)|历史结论；raw已退休|
|14|[14 真实地图离线模拟与验收](14_Real_Map_Tooling.md)|历史结论；raw已退休|
|15|[15 历史符合度验收标准](15_History_Fidelity_Criteria.md)|历史结论；raw已退休|
|16|[首批痴迷传播：贸易、走廊与 U 峰值验证](16_First_Batch_Transport_Results.md)|历史结论；raw已退休|
|17|[17 首批传播实现评估](17_First_Batch_Evaluation.md)|历史结论；raw已退休|
|18|[18 观察者十年存档的用途评估](18_Observer_Archive_Uses.md)|历史结论；raw已退休|
|19|[19 下一轮机制：三层分工、世界状态时间线与商人接触](19_Next_Round_Mechanisms.md)|历史结论；raw已退休|
|20|[20 验收矩阵规格（交付实现）](20_Acceptance_Matrix_Spec.md)|历史结论；raw已退休|
|21|[21 三层离线实现与验收记录](21_Structural_Implementation_Results.md)|历史结论；raw已退休|
|22|[22 对 21（三层离线实现）的审计](22_Audit_of_Structural_Implementation.md)|历史结论；raw已退休|
|23|[23 下一轮实现交接规格](23_Next_Round_Handoff.md)|历史结论；raw已退休|
|24|[24 史实世界时间线：收录规则与数据格式](24_Historical_World_Timeline.md)|历史结论；raw已退休|
|24|[24 第二轮离线实现与拟合集结果](24_Round2_Implementation_Results.md)|历史结论；raw已退休|
|25|[25 第二轮拟合审计：为什么不通过、下一步怎么改](25_Audit_of_Round2_Fit.md)|历史结论；raw已退休|
|26|[26 第三轮实现交接规格](26_Round3_Handoff.md)|历史结论；raw已退休|
|27|[27 第三轮离线实现与拟合集结果](27_Round3_Results.md)|历史结论；raw已退休|
|28|[28 第三轮拟合审计：为什么仍不通过，以及该改什么](28_Audit_of_Round3_Fit.md)|历史结论；raw已退休|
|29|[29 单波统一退潮后的参数重拟合](29_Single_Wave_Refit.md)|历史结论；raw已退休|
|30|[30 地方动力学离线实验交接](30_Local_Dynamics_Session_Handoff.md)|历史结论；raw已退休|
|31|[31 地方动力学仅调参：慢传播窗与剩余瓶颈](31_Parameter_Only_Slow_Propagation.md)|历史结论；raw已退休|
|32|[32 商人传播与领地回流：现有证据审查](32_Channel_Strength_Review.md)|历史结论；raw已退休|
|34|[34 源头可扩散、里斯本/伦敦早波不外溢：原因已查明](34_Local_Spillover_Cause.md)|历史结论；raw已退休|
|35|[35 月度完整结算模式：先去性能近似，再评估动力学](35_Calendar_Accuracy_Mode.md)|历史结论；raw已退休|
|36|[36 不限流月模型的p/T降速实验](36_Calendar_Slowdown_Tuning.md)|历史结论；raw已退休|
|37|[37 历史目标测量审计](37_Historical_Measurement_Audit.md)|历史结论；raw已退休|
|38|[38 远距输入剂量单机制实验](38_Remote_Input_Dose_Experiment.md)|历史结论；raw已退休|
|39|[39 莫斯科1430年代茶前沿追溯](39_Moscow_Early_Tea_Trace.md)|历史结论；raw已退休|
|40|[40 无主地隔断：动态所有权传播门槛](40_Unowned_Transmission_Gate.md)|历史结论；raw已退休|
|41|[41 无主地隔断完整月模拟](41_Owned_Gate_Full_Run.md)|历史结论；raw已退休|
|42|[42 也门咖啡第二波：退潮后被返回前沿再次点火](42_Yemen_Second_Coffee_Wave.md)|历史结论；raw已退休|
|43|[43 只保留已有疲劳：尝试抑制也门第二波](43_Retained_Fatigue_Experiment.md)|历史结论；raw已退休|
|44|[44 邻接铺开检查与p单参数调试](44_Adjacency_Slowdown_Experiment.md)|历史结论；raw已退休|
|45|[45 新增未达闭环：空间到过，时间没有重叠](45_Missing_Target_Coverage_Diagnosis.md)|历史结论；raw已退休|
|46|[46 保持p，只降低疲劳积累：延长高热期实验](46_Epsilon_Heat_Duration_Experiment.md)|当前基线实验结论|
|47|[47 当前基线、实验历史与原始结果清理](47_Current_State_and_Experiment_History.md)|当前状态与清理审计|
|48|[48 也门咖啡原点前沿核查](48_Yemen_Origin_Front_Audit.md)|原p=.00375月度诊断|
|49|[49 源强度与邻点月净增长](49_Source_Curve_and_Neighbor_Net_Growth.md)|原p=.00375实际账本与条件映射|
|50|[50 p=.003温和减速试验](50_P003_Moderate_Slowdown_Trial.md)|当前显示候选，未采纳|
|51|[51 咖啡疲劳亲和归一试验](51_Coffee_Fatigue_Affinity_Normalization.md)|当前显示候选，传统未实现|
|52|[52 邻接点燃与冲高耗时](52_Adjacency_Ignition_and_Surge_Timing.md)|最新归一模型的源区月度诊断，非全图平均|
|53|[53 任一热邻pull语义原型](53_Any_Hot_Adjacency_Prototype.md)|历史v1，原始播放退役|
|54|[54 回流落点邻居传播修复](54_Remote_Input_Neighbor_Propagation_Fix.md)|H1直接对照完整保留|
|55|[55 已热咖啡持续时间试验](55_Hot_Stage_Fatigue_Duration_Trial.md)|当前H完整保留，完整表同run交付|
|56|[56 新session交接](56_Session_Handoff_20261113.md)|当前权威入口，清理/验证完成|
