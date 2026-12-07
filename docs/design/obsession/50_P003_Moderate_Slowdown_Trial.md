# p=.003单参数温和减速试验

> 2026-11-13保留状态更新：本页结论与原执行日志保留，但相关旧大帧/月数组/播放已按新清单退役，小协议、source/result和测试证据按依赖保留。文中当时的“当前/保留”不等于现在仍可运行旧比较CLI。 新session以[56](56_Session_Handoff_20261113.md)和当前发布指针为准；本次91文件清理不同于47中的前次清理。

2026-11-13。用户授权稍降速并完整再模拟一次；仅把邻接p从.00375降到.003（−20%），完成一遍R世界seed0、6000月。**确实减慢了源区接力，但丢失两项区域覆盖，并出现亚丁晚期再热；不是全面改善，不采纳为新的工作基线。**

## 入口与复现身份

- [p=.003减速试验](http://127.0.0.1:8778/p003_original_fatigue/?v=238269ea32fcf1dd-p003)：保留本次原疲劳版本，三商品全部地点可见；连续邻接归一对照见[51](51_Coffee_Fatigue_Affinity_Normalization.md)，当前已热持续试验见[55](55_Hot_Stage_Fatigue_Duration_Trial.md)。
- [p=.00375原基线](http://127.0.0.1:8778/baseline/)：保留原完整可见结果，两页互链，显示明确p值。已有页面需要刷新。
- 注册：[protocol.json](experiments/p003_slowdown/protocol.json)；候选：[candidate_config.json](experiments/p003_slowdown/candidate_config.json)；配对数据：[comparison.json](experiments/p003_slowdown/comparison.json)；验证：[validation.json](experiments/p003_slowdown/validation.json)。

T=.06、epsilon=.00175、affinity、fatigue retain、当前owner门控、每月源+2供240月、远程剂量28与hazard参数、世界、seed和全部评分目标均固定。恢复候选的p后配置逐字段等于原配置；结果实际params亦核对p=.003。单个穆斯林100邻点的直接边输入由.75降至.60，但不意味着总传播速度精确降低20%。

候选run为`tmp/obsession_p003_full_20261113`，耗时1054.35秒；`completed.json`为6000月且`service_complete=true`，结果`end_month=6000`。world/graph/runtime/profile/seed与完整可见基线一致，运行物理源码hash仍为`42ea9ae0d6153786886f3d3a82972735809f86a354cac0b13ecc036b1199e567`；观察器扩展及候选配置另有hash归档。只运行这一候选，没有参数扫描，没有留出评分。

原工作`current_working_config.json`和metadata指针未改；原run、结果、源码归档、全量年度帧的注册SHA均通过保留检查。旧播放gzip原字节保留在`baseline/`；其index与validation仅增加导航说明，原字节另存`original_index.html`和`original_validation.json`，不宣称导航文件也完全未变。

## 源点和前六圈：有减速，源首波保留

源仍为Al Mukha/node7348、month1319（1446年12月）启动；首次x20仍是1326，首次100仍是1331。源第一段hot由645缩短为629个月。四邻首次正值仍在源后1月，跨x6由17月推迟到19月，跨x20由24–25月推迟到27–28月。

以下为effective月末x≥20的首次到达；单位是源启动后的月数，固定图hop不等于公里。

|邻接圈层|原p=.00375|候选p=.003|
|---|---:|---:|
|1|24–25|27–28|
|2|35–42|40–48|
|3|47–57|54–66|
|4|58–71|67–83|
|5|71–85|82–98|
|6|83–94|96–109|

全球第一笔正向咖啡外部输入仍为Najran的ownership+28，但由month1416（源后97月）推迟到1432（源后113月，即1456年5月）。候选前六圈最晚109月已全部hot，仍早于全球首次远程输入；这是邻接与本地反应主导、辅以小市场输入的接力，不能称完全纯邻接。remote参数没有直接修改，但传播状态、资格与实际输入时刻已经改变；同seed不等于同一份外部事件序列。

## 日期改善与区域覆盖退步并存

|正式A/B fit指标|原基线|候选|
|---|---:|---:|
|到达|23/24|21/24|
|容差内|2/24|3/24|
|两倍容差内|8/24|9/24|
|order|.738095|.714286|

共同到达的21项中，绝对日期误差20项改善、1项恶化；恶化项是日本烟草，由1577年6月提前到1576年1月，距1600年目标反而更远，说明全局结果不是每处都单调延迟。新增未达的两项不在这21项比较内，不能用改善20项掩盖丢失目标。原缺失coffee7（意大利区域）仍缺；新增缺失coffee4（Balkan咖啡区域）与tobacco9（Guinea烟草区域）。Venice等单城已经变热，不等于相应区域同期半人口达标。

|现有区域指标|原日期|候选日期|目标及解释|
|---|---|---|---|
|南也门同期半人口x20，C级|1451年9月|1452年6月|1450±15年，仍在范围；不计24项A/B分母|
|汉志同期半人口x20，B级fit|1465年7月|1468年8月|1505±15年，晚37月，但仍早36.42年|
|黎凡特同期半人口x20，B级fit|1479年8月|1485年4月|1535±15年，晚68月，但仍早49.75年|

|同期hot人口覆盖|原峰值|候选峰值|原过半月数→候选|
|---|---:|---:|---:|
|Balkan咖啡|55.830%|29.909%|84→0|
|Guinea烟草|53.119%|47.044%|43→0|

两区都未再跨50%，属于真实退步，不只是到达日期变晚。三条负约束仍失败：早期欧洲咖啡、早期东亚咖啡、安纳托利亚茶stage3；首次违例月份分别由1659→1709、1892→1992、3405→3682，延后但未消除。

## 也门晚期再热退步

也门114点在1600年后的任何点hot月数由0变19。位图逐点复核，这19个月全部来自 **Adan/node7358**：该点首次hot为month1380（1452年1月），早先hot段1380–1991，随后在month3377、3400、3407–3408、3415–3425、3429–3432再次hot，即1618年6月至1623年1月内累计19个月。它是亚丁晚期再热，不是晚首达，也不是Al Mukha原点复燃；源点自身最后hot为1954，1600年后没有hot。该观察不单独证明是哪条输入造成了再热。

## 验证与边界

三商品各501帧（0至5999），mask均为空，owner逐帧与相同世界的原基线精确一致，固定习俗未变，无主地点effective x与stage归零。候选数据允许随p变化，未套用“科学结果必须相等”的旧可见性重放闸门。HTTP逐文件200及SHA匹配、隔离Edge真实加载三商品、p标签与互链、缓存版本和页面无错误均核验通过；记录在候选run的`browser_validation.json`，两页截图亦保存在该run。

复现需全新输出目录并启用UTF-8，使用eu5环境的绝对Python路径：

```powershell
$env:PYTHONUTF8='1'
& C:\Users\Hades\anaconda3\envs\eu5\python.exe -m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --candidate-protocol docs/design/obsession/experiments/p003_slowdown/protocol.json --out tmp/obsession_p003_reproduction_new
```

本次减速收益清楚，但覆盖和亚丁再热代价也清楚；保持候选身份供观看比较。没有修改正式工作基线或冻结验收标准，也没有继续尝试其他p或调整自增长、源供给和fatigue。
