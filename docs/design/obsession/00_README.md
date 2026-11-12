# 痴迷离线模拟：当前入口

当前唯一保留的工作实验基线：**p=.00375 / T=.06 / epsilon=.00175 / retain / 无主地隔断 / 接触剂量28，R世界seed0**。只保留本次完整run与当前3商品回放；生产默认与冻结历史基准未改，历史验收尚未通过。

- [传播动画：8778](http://127.0.0.1:8778/)：只看当前基线，商品切换、播放、年份、缩放和平移；旧对照数据已清理。
- [当前纯配置](experiments/current_working_config.json)与[绑定metadata](experiments/current_working_baseline.json)。
- [自包含当前结果摘要](experiments/epsilon_slowdown/current_summary.json)：不需要旧baseline文件。
- [47 当前状态、历史总结与清理审计](47_Current_State_and_Experiment_History.md)。
- [46 本次疲劳热期实验](46_Epsilon_Heat_Duration_Experiment.md)：收益与速度回退均保留。

## 当前结果与限制

正式24项A/B拟合目标23项到达，2项容差内、8项两倍容差内，次序.738095。仍缺coffee7意大利同步半人口，Venice单城已经热；三条负约束仍违反。没有读取或评分留出目标。

Balkan月峰55.830%、Guinea月峰53.119%，两项此前错峰未达恢复。源热期569→645月，首轮接力保住，也门无后续复燃。代价是Lisbon第一跳160→128月，部分减速被抵消；不是全面更优或已通过完整历史验收。

## 独立复现

```powershell
$env:PYTHONUTF8='1'
& C:\Users\Hades\anaconda3\envs\eu5\python.exe -m tools.obsession_sim.epsilon_experiment --current --out tmp/obsession_current_reproduction
```

可加`--months 2`短检；已有run_started的输出目录拒绝覆盖。`--current`读取当前工作配置、本次保存的graph/R_base/world_bindings和冻结facts/priors/faith定义，不读取已清理的旧p00375 baseline或observer glob。当前run为`tmp/obsession_epsilon00175_full_20261112`，保留原执行source_bundle/runner/config/年度帧/月观测。新版loader与原归档源码身份区别见47。

旧实验CLI源码仍保留作历史参考；依赖已退休raw输出的比较/拟合命令不再是当前入口。不要按旧文档的“当前推荐”、旧端口或旧BASE路径继续工作，以下索引均有历史标记。

## 已完成清理

219/219清单目标清理完成，清单逻辑数据约4.491GiB（含准备smoke；不等同精确磁盘free_delta）。17个关键保留SHA及主动metadata修改链有审计。保留源码审计原文、小protocol、两core回归JSON与server HTML fixture；这些是输入/测试例外，不是旧模拟大结果。外部graph/observer junction及目标、shared base、.git、源码与无关tmp均未清理。

仅停止核实的旧8766与8775–8777服务；8778保留，未证明或未列入清单的进程未动。详细清单与执行记录见47。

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
