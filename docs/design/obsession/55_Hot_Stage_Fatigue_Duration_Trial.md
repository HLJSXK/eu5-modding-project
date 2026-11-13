# 已热咖啡点的持续时间试验

> 2026-11-13保留状态更新：本页H或直接v2科学数据完整保留；更旧四个播放大包已退役。旧比较CLI若依赖退休raw，不可直接运行。 新session以[56](56_Session_Handoff_20261113.md)和当前发布指针为准；本次91文件清理不同于47中的前次清理。

2026-11-13。只做一档H=.7，沿用最新回流传播修复v2作为对照，完成一次R/S/seed0、6000月。**热区确实维持更久、Balkan恢复同期半人口；意大利仍不同步，未加入传统，也未宣称整体历史验收通过。**

## 查看与完整benchmark

- [本轮H=.7动画并播放](http://127.0.0.1:8778/?v=be112ac5e80541df-hotH07&autoplay=1)。
- [本轮完整逐条表](experiments/hot_fatigue_duration/benchmarks.md) / [同版本网页表](http://127.0.0.1:8778/benchmarks.html?v=be112ac5e80541df-hotH07) / [机器表](experiments/hot_fatigue_duration/benchmarks.json)：35里程碑、8negative、7K全部列出，并比较上一版v2。
- [H=1修复v2对照](http://127.0.0.1:8778/any_hot_v2/)、[旧any-hot v1](http://127.0.0.1:8778/any_hot_v1/)、[连续邻接归一](http://127.0.0.1:8778/normalized_continuous/)、[p003原疲劳](http://127.0.0.1:8778/p003_original_fatigue/)及[p00375基线](http://127.0.0.1:8778/baseline/)保留。

当前发布指针为[独立current_published_run.json](experiments/current_published_run.json)，与冻结的current_working对照文件分开。producer是`tmp/obsession_coffee_hot_duration_full_20261113`，比较的是`tmp/obsession_coffee_any_hot_fix_full_20261113`，不是更早norm版。协议/配置/证据：[protocol](experiments/hot_fatigue_duration/protocol.json)、[local_evidence](experiments/hot_fatigue_duration/local_evidence.json)、[comparison](experiments/hot_fatigue_duration/comparison.json)、[validation](experiments/hot_fatigue_duration/validation.json)。

## 最小生产变化

仅固定地点宗教亲和小于2的咖啡组，在**月初自身已hot**的资格快照下，将正向fatigue增量再乘H=.7。沿用已有宗教归一：Christian/default受此调整，Muslim（含Sunni/Shia）倍率仍为1；不按含B/policy的临时正增长系数选组。

H默认1。冷态至首次hot当月仍走原x/f算式，月内刚被remote注入28的点下一月才享受hot分期。没有新增热历史状态；复用已有发送资格快照，f仍不下降。J=.18、any一份不叠、亲和、B、policy、source、remote及市场输入不改，未恢复疲劳或增加强度下限/持久传统。

配置只多H=.7，物理bundle仅local_excitable.py变化；新runtime为`625a5c7fb6d2c13dbe38a4be827924ddaa8e79e00bf84d40069447b858c99ee4`。所有旧配置、run、科学文件SHA保持。

## 局部量级与放行

下表为新注入28、f0、B0、无后续输入的局部对照；按月内新注入的时序，第一月hot快照尚未开启。它不是全图地点平均。

|组|连续hot月数 H1→H.7|首次归零月 H1→H.7|
|---|---:|---:|
|Christian|413→573|473→633|
|默认亲和1|423→588|473→638|
|Muslim|558→558|584→584|

同输入冷起步直到首次hot当月的x/f逐位一致；Muslim即使受B/policy削弱，局部轨迹仍不进入H分期。其他商品直接算子不变。真实StructuralRun候选H=.7单次remote、互喂与停止供体覆盖1400个实际月份，最终双方x=0、f不下降；默认兼容使用真实v2归档算子独立对照。

放行门禁现为**原18项＋12项热分期＝30条实跑通过**，零skip/xfail/deselection。发布时重新绑定当前runtime/三份测试SHA，并检查真实London/Lisbon/Venice邻点到20且无直接remote补针；未用默认H1绿灯冒充H=.7候选验收。

## 完整地图的热持续与前沿

这些是同地点首段连续热期的精确月度观察，包含实际source/remote/市场补给，不等同上面的无输入局部寿命。以下段均观察到结束。

|样本|x≥20持续月数 H1→H.7|x≥70持续月数 H1→H.7|
|---|---:|---:|
|Al Mukha源点|584→584|362→362|
|London五邻，各点|423→586|285→408|
|Lisbon五邻，各点|276→372|163→233|

源及前六圈41点的positive/6/20时间元组逐项相同，保留了这批Muslim源区的点燃速度。固定输入下的局部保证不能扩成“全网时刻不变”：London首次contact晚4个月、Vienna单城first20早10个月；更长供体生命仍改变后续资格、竞争与随机输入序列。

## 同期热区：Balkan恢复，意大利仍不足

|指标|修复v2 H1|本轮H.7|
|---|---:|---:|
|Balkan曾hot人口比例（精确月序）|97.24%|97.48%|
|Balkan同期hot人口峰|48.62%|65.02%|
|Balkan首段hot时长中位|421月|571月|
|各自峰月曾hot现冷人口比例|31.46%|16.75%|
|意大利曾hot人口比例（年度观测）|95.02%|95.71%|
|意大利同期hot峰（年度观测）|31.02%|38.68%|

Balkan空间上早已大多到过，本轮主要减少了时间错峰，恢复同期半人口。首次达成是1596年10月，仍比1555目标晚41.75年，**超两倍容差**；“恢复到达”不等于历史日期达标。峰值构成按各版各自峰月比较，不是同一时刻的因果贡献分解。

意大利空间上也大多曾热过，但同时覆盖仍不足，不能写成没有传入。其首段年度hot采样数中位23→31；分别有9/12点右删失，这不是精确月寿命，也不把末帧仍hot当永久传统。

## 完整达成情况与副作用

正式24项到达18→21，严格容差仍3项，两倍容差累计12→14，order .6905→.7619。恢复coffee4与tea8/tea9；仍缺意大利coffee7、北欧tea11、Guinea tobacco9。所有逐条日期、误差、前版变化和C/holdout/input非评分状态见上方完整表，摘要不替代逐条交付。

英国区域茶接触恢复于1694年7月、风尚于1698年10月，两项仅在两倍容差内。这里是1337英属大不列颠范围的同期半人口指标，不能用London单城首店/首次20代替。London茶单城first20本轮反而晚7个月；区域改善是本次全网反馈结果，尚未做逐月通道反事实，不能宣称保温必然利茶或必然压茶。

两条负约束仍失败；K1/K2/K5未过，K3关闭，其余K未形成可判定结果，p_K仍0/3。未读出新的holdout评分，也不把单R/S/seed0当多世界/多种子历史验收。

亚丁晚期再热累计376→329个月，范围为1619年2月至1747年10月，非连续329个月；原点无晚期hot。这是观察到的减少，不是已消除重燃，也不是全网Muslim恒等的保证。

## 完成与交付

run完成6000月、service_complete=true，三商品各501帧、全地点可见、owner与同一世界对照一致，固定习俗和无主地门控保持。动画、完整表和current指针同属本run，旧数据保留。主代理已在用户可见桌面打开已安装浏览器的autoplay页面，并核对本轮H=.7标题与可见窗口；queued请求不算显示成功。

本轮保留any不叠加和原notify，未做事件缓存或性能最优性测试。705.22秒/U18.789B对照618.46秒/U18.275B，热区/工作量变化不构成隔离CPU/Jomini效率结论。没有追加另一H、改变J/B，或加入未来传统机制。
