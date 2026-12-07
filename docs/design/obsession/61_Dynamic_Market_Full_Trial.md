# 市场强度与疲劳的独立动态试验

2026-11-14。完成单档dynamic、R/S/seed0、6000月fit-only，与用户选定count checkpoint直接配对。未扫参、未改target、未自动提交；既有checkpoint7bee0159/tag保留。

[本轮动画](http://127.0.0.1:8778/?v=e0a9789ba0fd2cd8-market-dynamic&autoplay=1) · [count checkpoint对照](http://127.0.0.1:8778/count_checkpoint/) · [完整35＋8＋7表](experiments/market_dynamic_state/benchmarks.md) · [网页表](http://127.0.0.1:8778/benchmarks.html?v=e0a9789ba0fd2cd8-market-dynamic) · [发布指针](experiments/current_published_run.json)。

24正式目标：到达21→19；严格tol6→7；累计2tol14→11。到达不等于日期合格；holdout/辅助/输入保留原评分边界。

**可见交付状态：主审已实际查看本轮PNG；播放打开请求只返回queued，尚未完成用户可见播放确认。未继续控制桌面浏览器，不声称播放已看见。**

## 机制与时序

每商品每市场独立xM/fM，初值0/0。冻结当前有主、非习俗、有效市场且地点x≥20的绝对N；neutral共享excitable算子(A1/B0/policy1/H1，h=.5、T=.06、fatigue ε_f=.00175，zero_cutoff=1e-5)推进市场反应，沿地点规则先eps截断，再加D=.001N点/月并clip/eps。f retain不恢复；没有按市场宗教赋值，也不套咖啡H。

更新后的连续I=.00168926*xM冻结供本月原队列地点服务，含冷点和subdelta保留；不要求市场达到20才输出，不再额外乘疲劳衰减。接收亲和/policy/(1+B)仍在，地点咖啡H=.7照旧。本月地点改变到下月才进入N，没有全市场唤醒。

动态xM/fM仅控制市场内部接收I通道；商人接触、事件、K条件等仍读取原shared_market/shared_country及其地点人口聚合，未把所有市场触发改成xM。市场xM≥20在本报告仅为新状态诊断，不替换冻结benchmark中的市场阶段定义。

这是临界质量/疲劳筛选，不只是对旧count信号加延迟：N≤100可能长期只形成低态，N200等足量持续驱动才有机会让市场自身越过激发区。当前结果同时包含记忆、阈值反应、retain疲劳及两种输入输出量纲，不能归因为单一时滞。

## 实际市场状态与诊断

保存全部128市场×6000月×三商品的N/x/f/D/actual_D/I，float64保留x/f，N int32；NPZ压缩9,260,716B。x/f是reaction+drive之后，I是同月冻结接收基准；D是offered，actual_D是clip/eps后的接受量，不当作地点净增长。

|商品|峰值市场x|曾达20市场数|x≥20市场月|最高f|末月最高x|峰N|峰I|
|---|---|---|---|---|---|---|
|coffee|97.78978|12|2711|0.24482|0.76442|304|0.165192|
|tea|97.97516|8|1778|0.24142|0.07296|248|0.165506|
|tobacco|98.17925|35|7905|0.24419|0.00000|336|0.165850|

低态占比使用0<xM<20市场月/所有正xM市场月；输入占比使用该低态集合的基础I总和/全市场I总和，均不是地点人口比例。

|商品|低态/正态市场月占比|低态基础I份额|末月最高f|末月f>0市场数|
|---|---|---|---|---|
|coffee|0.9859214175174749|0.33948121464269915|0.24482|104|
|tea|0.9855052378429054|0.24403239226682488|0.24142|86|
|tobacco|0.9050838096152922|0.10027342857146725|0.24419|104|

地点服务实际offered（接收亲和/政策/B后、clamp前）与count对照：

|商品|前版offered总和|本轮offered总和|前版/本轮cold正服务次数|
|---|---|---|---|
|coffee|1.02353e+06|112543|11243470/17211821|
|tea|345715|61503.7|5546356/11065760|
|tobacco|856216|277340|2620795/4519378|

![各商品峰值市场的真实月度强度/疲劳与热地点数](experiments/market_dynamic_state/market_state_peak_examples.png)


[机器市场摘要](experiments/market_dynamic_state/market_state_summary.json)和原run的market_state_monthly.npz/metadata保留完整月序。统计逐月N及I配对，未插值成不存在的月状态。

## 完整目标与约束

|目标|count前版|dynamic本轮|本轮判定|
|---|---|---|---|
|coffee_1|1488-01|1495-09|容差内|
|coffee_3|1517-04|1529-10|容差内|
|coffee_4|1573-07|1597-05|超2tol|
|coffee_5|1535-04|1552-06|容差内|
|coffee_8|1615-06|1651-12|容差内|
|coffee_9|1617-10|1631-01|仅2tol内|
|coffee_11|1572-08|1592-02|超2tol|
|coffee_12|1610-05|1631-11|超2tol|
|tea_3|1577-03|1591-06|仅2tol内|
|tea_4|1700-03|未达|未达|
|tea_5|1689-02|未达|未达|
|tea_7|1631-08|1622-12|仅2tol内|
|tea_8|1615-09|1594-09|超2tol|
|tea_9|1684-04|1609-07|超2tol|
|tobacco_0|1524-01|1525-01|容差内|
|tobacco_1|1539-08|1543-06|仅2tol内|
|tobacco_3|1543-12|1547-07|超2tol|
|tobacco_4|1554-11|1562-10|超2tol|
|tobacco_5|1566-07|1589-09|容差内|
|tobacco_7|1589-10|1594-09|容差内|
|tobacco_8|1567-12|1568-10|超2tol|

未达：coffee_7, tea_4, tea_5, tea_11, tobacco_9。完整50表列出所有项目，不以摘要替代。

- coffee_europe_before_1500：本轮未见违规；首次—→—。
- coffee_east_asia_before_1650：违规；首次1587-01→1587-04。
- tea_stage3_anatolia_region：本轮未见违规；首次1654-06→—。
- tea_stage3_france_region：本轮未见违规；首次—→—。
- tea_stage3_italy_region：本轮未见违规；首次—→—。
- european_tea_without_contact：本轮未见违规；首次—→—。
- tobacco_outside_america_before_possession：本轮未见违规；首次—→—。
- muslim_wine_and_coffee：无违规，但结构不可有效检验；首次—→—。

|K|本轮通过/失败/未判|前版通过/失败/未判|状态|
|---|---|---|---|
|K1|0/6/0|0/6/0|失败|
|K2|1/28/1547|0/9/1642|失败|
|K3|0/0/0|0/0/0|禁用/未实现|
|K4|0/0/8|0/0/8|未形成有效判定|
|K5|16/53/1|13/54/2|失败|
|K6|0/0/0|0/0/0|未形成有效判定|
|K7|0/0/1|0/0/1|未形成有效判定|

接触x>0与风尚x20必须分别解读，低态连续市场输出可影响极微弱接触；没有逐目标通道消融，不把某个日期变化指定为单一市场因果。未判定不是通过，单R/S/seed0不代表多世界/多种子或实机验收。

## 验证与身份

66项preflight通过：真实checkpoint旧算子逐位对照legacy/count；市场neutral与归档地点反应逐位一致；真实2400月337节点/336初始hot闭环无后续外驱，市场确达20且最终点/市场/N归零，f不降、未调度哨兵不动。这是所测边界，不是证明任意网络/持续外驱都不可能保持正态。

动态候选专属热供体/冷点整链短检包含origin_front出口、NPZ和三商品annual/region/yemen/completed，NumPy标量/数组统一导出；实际full另有自己的原始档案，未拿fixture当试验。

- run：`tmp/obsession_market_dynamic_full_20261114`；对照：`tmp/obsession_market_count_full_20261114_retry1`。
- runtime：`50c3e4d3b9f91e20988ee614cac7fe3008ff079c8cf9e01cc80344fa2c1b4726`。
- result SHA：`e0a9789ba0fd2cd8a84dbaeae60f78e6e1245117eaaed2f02679d75ed2e19277`。
- source_bundle SHA：`c7974dd315e215863bc39394b99a18831eb732e7991b463d8f60f0169b5288a5`。

[完整验证](experiments/market_dynamic_state/full_validation.json)、[配对comparison](experiments/market_dynamic_state/comparison.json)、[机制/启动60](60_Dynamic_Market_Strength_and_Fatigue.md)绑定同一配置和run。三商品各501帧全显示、owner和习俗与对照一致；保留count对照及更早H=.7/H1。市场状态额外O(M)推进、原计数全图扫描保留，不宣称实机性能优化。

## 本档评价

独立市场反应、疲劳保留、月度驱动和对地点输出均已实际运行并验证，可行性成立。效果有明显取舍：严格日期7/24高于count的6/24，但到达21→19、累计2tol14→11，新增俄国/波斯茶风尚未达，K2失败案例9→28；不足以取代用户选定count checkpoint。

市场真实产生热峰，但只有12/8/35个咖啡/茶/烟草市场曾到xM20；正市场月中低态占98.59%/98.55%/90.51%。retain f在峰后保持，许多市场长期输出很弱的连续信号。本轮地点服务offered总量约为count的11.00%/17.79%/32.39%，这里是接收修正后、clamp前输入，不是净增长；cold正服务次数反而增加，也不代表成熟传播增强。动力学与输出换算共同变化，未做分离因果。

原最佳checkpoint7bee0159及annotated tag保持不动；当前页面只是dynamic实验展示，没有自动提交或选为新最佳。
