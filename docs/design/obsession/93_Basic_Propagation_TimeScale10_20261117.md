# 基础传播十倍慢：统一内生时钟0.1

用户要求把原来十年量级的曲线直接伸展到百年量级；本轮按这一目标实现，不再微调J、epsilon或用历史日期均值拟合。完整世界已验证并按用户要求推广为当前慢传播基础；旧速度全机制与ownership-off保留作比较，推广记录见[receipt](experiments/time_scale10_20261117/promotion_receipt.json)。

## 实际改变

唯一配置差异是新增fixed.endogenous_time_scale=.1。地点正负反应与fatigue同速，邻接累计offer同步缩放；J仍.1517。市场保留相对速度.5，总有效速度.05，drive为.00025/热地点/日历月；正delta输出只缩放一次，负包络按有效dt缩放且q按内部速度计算。
持续coffee源的原激活日期/地点选择不变，月offer2→.2，原240内生月伸展为2400日历月，同一归一化源脉冲总offer仍480。实际接受仍遵守满f门禁；不是推迟领地/驻商史实。外部领地事实、驻商、商人/ownership Bernoulli概率与28点离散剂量保持原日历。原阈值、亲和、fatigue规则、any-hot不叠加、marker latch、初始化与FIFO月服务保留。
慢模式下非零实际输入写入保留，避免被delta=.01数值写门槛吞掉；强度阈值/eps不改。没有新增指定商人事实，也没有采用上一轮ownership-off。

## 先验证曲线与波前

![原生时间尺度对照](experiments/time_scale10_20261117/native_clock_10x.png)
原生隔离5点链使用同一个初始+28脉冲与原当前物理机制。茶的首个冷接收点x20：8.50→83.75年；其hot阶段19.00→190.25年。六种亲和/竞争场景首跳时间9.709–10.078倍，源donor hot9.995–10.010倍，峰值保持约97–100，没有通过压扁幅度或熄火冒充慢。
![持续源和市场](experiments/time_scale10_20261117/source_market_clock_10x.png)
Native有限coffee源：总offer480保持，240→2400月，峰100→100，hot554→5529月。Native固定N25市场首20：195→1938月，峰97.850→97.661。默认s=1与归档旧物理源码的5点1600月trace/state/U/RNG、真实世界2月prefix数组/U/ledger逐值一致；30项focused检查通过。
这些是明确隔离物理试验，不冒充全世界结果。wine竞争临界链第5点在16000月内未达20；不宣称永久熄灭，也不把后续每跳比例硬写10。Euler分步和临界性产生小的峰形/相位差，实际比率保留在probe_validation。

可复现脚本：[native矩阵](../../../tools/obsession_sim/time_scale_probe.py)、[原生绘图与指标](../../../tools/obsession_sim/time_scale_probe_review.py)、[完整世界review/绘图/导出](../../../tools/obsession_sim/time_scale_review.py)。实际原始：[矩阵results.json](../../../tmp/slow10_probe_20261117/results.json)、[茶原版NPZ](../../../tmp/slow10_probe_20261117/tea_default_1.npz)、[茶慢版NPZ](../../../tmp/slow10_probe_20261117/tea_default_0.1.npz)。共17原始NPZ的路径/SHA及默认原源码兼容记录见[probe_validation](experiments/time_scale10_20261117/probe_validation.json)。所有图均从这些数组和本轮实际relay重建，不只留PNG。

## 完整6000月正常通道世界

|原24正式B级fit|原J1517全机制|内生十倍慢|
|---|---:|---:|
|到达|20|6|
|严格容差内|7|0|
|累计2tol内|15|0|

完整世界仍R/S/seed0、20893地点、三商品各501帧、6000月，无mask。目标未达增多/分数下降不据此回调s或J；本任务首先建立慢的传播基础。原35＋8＋7定义、人口分母与未评分项保持。
新增未达：coffee_1、coffee_3、coffee_4、coffee_5、coffee_8、coffee_9、coffee_11、coffee_12、tea_4、tea_7、tea_11、tobacco_4、tobacco_5、tobacco_8；恢复到达：无。

![真实世界月度曲线](experiments/time_scale10_20261117/world_time_curves.png)
真实世界源→hays自然邻接间隔：38→370月（9.737倍）；两点两版全程均0外部正inject。al_mukha峰100保持，原hot46.50年，慢版至1837已连续至少384.00年且仍热，右删失；hays原hot45.75年，慢版至少353.17年且仍热。不能把未结束热期写成完整10倍时长。

图中源点al_mukha及邻点hays由原基准预选；hays在原首次x20前无外部正inject，明确作为自然邻接观察。London/Lisbon为既有远程落点，红/紫竖线与顶端rug展示真实accepted商人/ownership冲击。28点外部冲击仍可瞬间跨20，多次冲击可能加速局部，不能声称世界每个点都刚好十倍。共同seed下状态反馈还会改变后续候选与随机消费。

|实际单点咖啡（不替代区域目标）|原first20|慢first20|原/慢正external总数|
|---|---|---|---:|
|al_mukha|1447-07|1453-01|0/0|
|hays|1450-09|1483-11|0/0|
|london|1586-03|1674-02|819/33|
|lisbon|1538-09|未达|336/0|

## 通道和测量边界

|商品|原/慢商人正输入|原/慢ownership正输入|慢市场正/负服务|慢邻接正服务|
|---|---:|---:|---:|---:|
|coffee|3530/113|2763/2|2509626/134142|343332|
|tea|2869/1005|3167/23|5518557/207355|824201|
|tobacco|6788/1487|2924/48|10780198/911594|3205631|

8负约束与7条件详见完整表。未触发/禁用不算通过；K1/K7保持旧heat定义，不当作marker验收。Egypt仍holdout，额外年度观察未纳入评分。城市单点first20、邻接witness、源offer不当作唯一必要因果父。

新run：`tmp\slow10_20261117`；result SHA256：`b7b0b556a7cba1cf9a30c1dc3723f1c0f9d2a545de76ad7f6ada6a762d387c3c`；runtime：`f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75`。

[完整35＋8＋7表](http://127.0.0.1:8778/slow10_J01517/benchmarks.html) · [新动画](http://127.0.0.1:8778/slow10_J01517/?autoplay=1) · [机器比较](experiments/time_scale10_20261117/comparison.json) · [核验](experiments/time_scale10_20261117/validation.json)。
