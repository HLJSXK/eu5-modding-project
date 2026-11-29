# 市场晚退潮：真实桥接完整试验

2026-11-14。111项门禁后唯一6000月R/S/seed0、fit-only试验；只改全局负包络形状，D/up/q/原反应/邻接/正常调度不变，无地区特判。最佳checkpoint7bee0159/tag保留，不自动提交。

[本轮动画](http://127.0.0.1:8778/?v=4ddc4a8a7dce730c-market-late&autoplay=1) · [上一C96](http://127.0.0.1:8778/c96_calibration/) · [最佳count](http://127.0.0.1:8778/count_checkpoint/) · [完整50表与三方关系](experiments/market_late_bridge/benchmarks.md)。

正式24项：到达18→20，严格tol5→5，累计2tol8→9；最佳count为21/6/14。到达、日期和桥接分别解释，未判不是通过。

**可见交付：主审已实际查看PNG/报告；open_in_codex仅queued，播放未可见确认，未做桌面控制，不声称播放已看见。**

## 先证条件机制，再看真实世界

11真实图节点条件probe保持m11/m10归属/正统亲和/私人反应/FIFO，不直接设接收者20。固定相同108个月月初hot Elhovo供体：C96让Hiambouli仅6个月hot、Sliven峰.755未到6；去负后Sliven109月到20、Tarnovo327月到20并持续热。same-initial分支另展示供体寿命内生缩短，不与固定暴露混称。late条件case仍能109/218/327月让Sliven/Tryavna/Tarnovo到20，下游最终冷却。

这证明负项在给定有限供体/固定上游市场曲线条件下足以截断，不证明原全世界唯一因果。原C96只保存桥点annual，无法排除年间短hot；本次full有新actual observer，不能把旧年帧插值成月序。

## 真实桥的月度结果

![实际m11→m10桥月序、输入与资格](experiments/market_late_bridge/constantinople_bridge_monthly.png)

市场11中心Constantinople、市场10中心Tarnovo。白x是实际首次月初sender资格；热图按真实月末x，边界线区分Hiambouli(m11)→Sliven(m10)。旧C96只以年度点/区间对照。底图是实际serve/选中witness与外来注入，选中witness不是唯一因果父节点。

|节点|月末首6|月末首20|首sender资格|hot最长连续月|首外来输入月|旧C96首次观测hot/前冷采样|
|---|---|---|---|---|---|---|
|uskudar|2229|2259|2260|450|—|{'first_hot_observed': 2268, 'first_hot_interval_left': 2256, 'last_hot_observed': 2592, 'next_cold_observed': 2604}|
|constantinople|2150|2150|2151|538|2150|{'first_hot_observed': 2160, 'first_hot_interval_left': 2148, 'last_hot_observed': 2616, 'next_cold_observed': 2628}|
|silivri|2229|2259|2260|450|—|{'first_hot_observed': 2268, 'first_hot_interval_left': 2256, 'last_hot_observed': 2592, 'next_cold_observed': 2604}|
|corlu|2338|2367|2368|353|—|{'first_hot_observed': 2376, 'first_hot_interval_left': 2364, 'last_hot_observed': 2616, 'next_cold_observed': 2628}|
|malgara|2441|2469|2470|258|—|{'first_hot_observed': 2484, 'first_hot_interval_left': 2472, 'last_hot_observed': 2640, 'next_cold_observed': 2652}|
|kirklareli|2500|2507|2508|222|—|{'first_hot_observed': 2568, 'first_hot_interval_left': 2556, 'last_hot_observed': 2652, 'next_cold_observed': 2664}|
|elhovo|2503|2511|2512|218|—|{'first_hot_observed': 2568, 'first_hot_interval_left': 2556, 'last_hot_observed': 2664, 'next_cold_observed': 2676}|
|hiambouli|2503|2512|2513|217|—|{'first_hot_observed': 4980, 'first_hot_interval_left': 4968, 'last_hot_observed': 5532, 'next_cold_observed': 5544}|
|sliven|2591|2621|2622|344|—|{'first_hot_observed': 4968, 'first_hot_interval_left': 4956, 'last_hot_observed': 5532, 'next_cold_observed': 5544}|
|tryavna|2699|2729|2730|490|—|{'first_hot_observed': 4968, 'first_hot_interval_left': 4956, 'last_hot_observed': 5532, 'next_cold_observed': 5544}|
|tarnovo|2807|2836|2837|403|—|{'first_hot_observed': 5076, 'first_hot_interval_left': 5064, 'last_hot_observed': 5640, 'next_cold_observed': 5652}|

|实际边|首源资格|首actual witness|接收首20|witness起连续源资格余窗|
|---|---|---|---|---|
|uskudar→constantinople|2260|2260|2150|450|
|constantinople→silivri|2151|2151|2259|538|
|silivri→corlu|2260|2260|2367|450|
|corlu→malgara|2368|2368|2469|353|
|malgara→kirklareli|2470|2470|2507|258|
|kirklareli→elhovo|2508|None|2511|None|
|elhovo→hiambouli|2512|None|2512|None|
|hiambouli→sliven|2513|2513|2621|217|
|sliven→tryavna|2622|2622|2729|344|
|tryavna→tarnovo|2730|2730|2836|490|

接收首20若早于本边actual witness，不可认定本边是首次路线；需同时看source事件/别的邻点/市场正量。完整bridge_monthly记录x反应前后、serve前后、B/资格、actual market/adj/source与witness，纯观察不改U/队列/RNG。

### 数学负值与实质冷压分开

市场11：首20=2498，首段峰=2513，峰x=98.49426，maxN=283，minI=-14.2015；负诊断={'first_negative_after_first_episode_peak': 2514, 'first_abs_negative_atleast_J': 2640, 'first_abs_negative_atleast1': 2675, 'first_cumulative_negative1': 2624, 'first_cumulative_negative10': 2661, 'note': 'Thresholds diagnose amplitude only, not model gates. Original first-negative clock retained.'}。
市场10：首20=3637，首段峰=3651，峰x=95.90736，maxN=106，minI=-14.2217；负诊断={'first_negative_after_first_episode_peak': 3652, 'first_abs_negative_atleast_J': 3762, 'first_abs_negative_atleast1': 3795, 'first_cumulative_negative1': 3747, 'first_cumulative_negative10': 3783, 'note': 'Thresholds diagnose amplitude only, not model gates. Original first-negative clock retained.'}。

原first I<0/120–240月cohort指标保留；|I|≥.18和累计负1/10仅说明幅度，不是新模型门槛，也不把微小负值当立即冷却。

## 三城退潮/再热与日期

本轮与上一C96双方均为相同monthly grid，bestcount参照保原数据。

London：同期hot峰67.50%→98.33%。
C96负前hot81，120快照{'hot_remaining': 0, 'eligible_remaining': 81, 'original_cohort': 81, 'whole_roster_hot': 0, 'whole_roster_eligible': 120}，240快照{'hot_remaining': 0, 'eligible_remaining': 81, 'original_cohort': 81, 'whole_roster_hot': 0, 'whole_roster_eligible': 120}，首退出观测81、删失0；曾退出后再热1，120/240内1/1，再热删失80。
late负前hot80，120快照{'hot_remaining': 79, 'eligible_remaining': 80, 'original_cohort': 80, 'whole_roster_hot': 117, 'whole_roster_eligible': 120}，240快照{'hot_remaining': 1, 'eligible_remaining': 80, 'original_cohort': 80, 'whole_roster_hot': 3, 'whole_roster_eligible': 120}，首退出观测80、删失0；曾退出后再热1，120/240内1/1，再热删失79。

Lisbon：同期hot峰43.04%→43.04%。
C96无可判市场20负相位，N/A，不算退潮成功。
late无可判市场20负相位，N/A，不算退潮成功。

Venice：同期hot峰70.09%→81.31%。
C96负前hot75，120快照{'hot_remaining': 2, 'eligible_remaining': 75, 'original_cohort': 75, 'whole_roster_hot': 2, 'whole_roster_eligible': 107}，240快照{'hot_remaining': 4, 'eligible_remaining': 75, 'original_cohort': 75, 'whole_roster_hot': 4, 'whole_roster_eligible': 107}，首退出观测75、删失0；曾退出后再热8，120/240内4/4，再热删失67。
late负前hot73，120快照{'hot_remaining': 63, 'eligible_remaining': 73, 'original_cohort': 73, 'whole_roster_hot': 77, 'whole_roster_eligible': 107}，240快照{'hot_remaining': 3, 'eligible_remaining': 73, 'original_cohort': 73, 'whole_roster_hot': 3, 'whole_roster_eligible': 107}，首退出观测73、删失0；曾退出后再热4，120/240内2/4，再热删失69。

日期配对指标（未达明确列出，不伪提升）：{'paired_reached': 18, 'current_missing': ['coffee_4', 'coffee_7', 'tea_5', 'tobacco_9'], 'old_median_signed_error_months': -579.5, 'new_median_signed_error_months': -666.5, 'old_median_absolute_error_months': 579.5, 'new_median_absolute_error_months': 666.5, 'current_early_beyond_tolerance': 15, 'old_early_beyond_tolerance': 13, 'scope': 'Frozen24 formal targets; paired error summaries exclude unreached only with missing IDs explicitly shown, never a substitute for reach/tolerance'}

## 身份/机制边界

E0=96z²(1-z)，L=29524.5z4(1-z)8，w=smoothstep(clip((z-.2)/.1,0,1))，E=(1-w)min(E0,L)+wL，负I=-E*q。凸组合保峰≤128/9，z≤.2不强于E0，z≥.3采用late峰1/3；q/quiet/cold0。原D/up/市场和地点算子不动，只改负形状。

- run：`tmp/obsession_market_late_full_20261114`；直接对照：`tmp/obsession_market_calibration_full_20261114`。
- runtime：`6e63013f99a6d201247fcabe52deee830e6bc393576d861bbbdbe60d6c196281`。
- result SHA：`4ddc4a8a7dce730ca341b79defcda0c82c19f971a7be47657bde08bfb704d749`。
- source_bundle SHA：`f58e0759d2aa1d1de0e6363c62cba96c709acf69cecf14f6520007eb013e6a25`。

[完整验证](experiments/market_late_bridge/full_validation.json)、[actual bridge](experiments/market_late_bridge/actual_bridge.json)、[同步/再热](experiments/market_late_bridge/synchronization.json)、[完整50表](experiments/market_late_bridge/benchmarks.md)、[机制66](66_Late_Negative_Bridge.md)。全世界改曲线会反馈改变N/贸易等，因此不把新旧差异都归于某一条边；不自动选为最佳或提交。

## 结论与区域覆盖分解

真实Hiambouli→Sliven→Tryavna→Tarnovo链恢复：Hiambouli首月末20为2512，首sender2513，连续资格217月；Sliven选中Hiambouli witness从2513开始，109/109个月实际serve，adj恰.144、B0、目标market offer0，无accepted外来/连续source，第2621月到20。Tryavna第2729、Tarnovo第2836（1573-05）到20，有足够连续热窗，且无直接注入。

不把选定地理路径当唯一上游因果：Hiambouli实际最早adj witness是Rusokastro，不是已证Elhovo首传；Constantinople最早ownership+28入口也不是渡海邻接首传。条件probe隔离出负项可截断有限供体接收端，全世界新旧仍有反馈差异。

**桥成功不等于coffee4区域验收恢复。** coffee4的360点同期人口hot峰，C96自身全期最高23.9347%（1784-04，71/360点），本轮44.3603%（1595-08，154/360点），仍差5.6397人口百分点未到50%。[精确月度峰分解](experiments/market_late_bridge/balkan_peak_decomposition.json)与[实际Sliven输入窗](experiments/market_late_bridge/sliven_bridge_input_check.json)保留原文件SHA。

在本轮1595-08峰时，m11位于Balkan的部分占该区域人口33.38%，其中hot仅7.90%（2/126点），未覆盖贡献30.74百分点；Dubrovnik部分占29.51%、hot63.08%（77/116），未覆盖10.89；Tarnovo部分占19.18%、hot60.44%（37/62），未覆盖7.59。东部m11先冷而西/北市场后热，仍有跨市场错峰，不是没有传播进Tarnovo。分解按本R固定market与当前人口，市场只取Balkan子集，不能把这些比例当全市场比率。

副作用不能隐去：新增negative是tea_stage3_france_region，原Anatolia茶/东亚咖啡仍在。三城峰覆盖London67.5%→98.33%、Venice70.09%→81.31%、Lisbon43.04%不变且仍无market20；但原数学firstnegative锚后120月，London79/80、Venice63/73仍hot，首退出中位197/192月，退潮比C96更慢。|I|≥.18等实质负压起点只补诊断，不重置锚来掩盖该代价。

总体20到达/5严格tol/9累计2tol，C96为18/5/8，最佳count仍21/6/14；本轮不自动选新最佳，不修改7bee0159/tag、不提交，也不再追加试验。
