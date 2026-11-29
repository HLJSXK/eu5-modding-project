# J=.18初始猜测：完整结果

2026-11-16。唯一6000月R/S/seed0 fit-only试验完成，963.85秒。相对当前683681b6机制只改J=.144→.18，未扫参、补链接、强制draw或额外seed。旧spread080是不同机制参考，不能当J-only控制。

## 主要观察

- 首轮咖啡邻接扩张恢复：Lisbon1528-09 ownership+28，五邻1541-08达20，峰96.324；Madrid1573-08 ownership+28，七邻1586-06/07达20，峰96.32–96.33。实际月度serve和门控后adj receiving offer=.144均已记录。
- 后期没有彻底解决：1600年后Lisbon仍有69次实际正remote接受（53contact/16ownership），Madrid289次（均ownership），中心反复被点热但直接邻点不再复燃。首轮成功不等于反复回流或退潮机制全面合理。
- 波斯茶峰46.956%@1619-12，从未达到同期半人口hot，tea_5正式日期是未达；峰期仍早，不能称时序全面合理。
- 烟草完全未启动：0次注入尝试/0实际正接收、月市场N峰0/xM峰0、非origin新marker0。7个开局来源标记不是7次传播。非origin图节点18728，开局有主13221、期末13399。结构预扫描与实际0事件分开，结果揭示资料/通道缺口，不能归咎J本身使烟草变慢。

## 完整指标

13/24正式目标到达，4严格容差内、9累计2tol。完整35目标＋8负约束＋7条件见[完整表](experiments/market_tradition_J018/benchmarks.md)，原人口分母未删origin。旧spread080为21/6/14、best count为21/6/14，均为不同机制参考，不自动替换best。

|目标/区域|本轮日期|旧spread080参考|本轮判定|
|---|---|---|---|
|coffee_1 · 汉志area（麦加区域代理）|1489-11|1495-12|仅2tol内|
|coffee_3 · 黎凡特area（叙利亚区域代理）|1514-04|1525-08|仅2tol内|
|coffee_4 · 巴尔干region（君堡区域代理）|1567-06|1604-03|容差内|
|coffee_5 · 波斯region|1533-06|1549-03|仅2tol内|
|coffee_7 · 意大利region风尚（威尼斯区域代理）|未达|未达|未达|
|coffee_8 · 1337英属大不列颠地点|1612-04|未达|仅2tol内|
|coffee_9 · 荷兰+布拉班特+佛兰德斯area|1608-12|1763-11|超2tol|
|coffee_11 · 奥地利area（维也纳区域代理）|1586-05|1697-02|超2tol|
|coffee_12 · 北德region|1609-08|1718-01|超2tol|
|tea_3 · 俄国region接触|1642-01|1566-01|容差内|
|tea_4 · 俄国region风尚|1669-11|1585-01|仅2tol内|
|tea_5 · 波斯region|未达|1630-01|未达|
|tea_7 · 低地三个area风尚|1642-01|1622-07|容差内|
|tea_8 · 1337英属大不列颠地点接触|1603-05|1582-06|超2tol|
|tea_9 · 1337英属大不列颠地点风尚|未达|1600-09|未达|
|tea_11 · 北德+斯堪的纳维亚region|1676-08|1626-09|容差内|
|tobacco_0 · 伊比利亚region|未达|1540-08|未达|
|tobacco_1 · 法国region|未达|1559-05|未达|
|tobacco_3 · 低地三个area|未达|1564-10|未达|
|tobacco_4 · 巴尔干region（奥斯曼区域代理）|未达|1581-02|未达|
|tobacco_5 · 日本region|未达|1567-07|未达|
|tobacco_7 · 印度斯坦region|未达|1624-09|未达|
|tobacco_8 · 俄国region|未达|1588-09|未达|
|tobacco_9 · 几内亚region（西非代理）|未达|未达|未达|

负约束2项：EastAsia coffee1580-11、Anatolia tea1604-04；烟草未越界不能当传播路由通过。K1/K2失败，K3禁用，其余未形成有效判定。K1/K7仍是冻结旧人口均热度，不是marker验收；K4/K5开局custom豁免/case人群改变，market offer不保证接受。固定原指标如实报告，不伪pass；详[口径限制](experiments/market_tradition_J018/fixed_K_semantics.json)。

## 标记和来源

茶首个实际正remote是1402-12 reverse到Temasek：来源12个已标记CHI市场，实际xM全部0，+28确实接受。静态750事实边界扫描不是概率观察；本段使用模拟实际记录。

|商品|开局来源marker|期末总marker|非origin新marker|
|---|---:|---:|---:|
|coffee|0|102|102|
|tea|21|87|66|
|tobacco|7|7|0|

|城市固定市场cohort|实际hot地点峰|月市场xM峰|N峰|
|---|---:|---:|---:|
|London|95.83%|98.052|115|
|Lisbon|48.10%|97.296|38|
|Venice|87.85%|97.706|94|
|Madrid|83.23%|97.916|129|

此处城市覆盖是固定cohort地点数月端点占比，正式历史目标另按同期实际人口权重。Lisbon回流次月邻点都被serve，adj receiving offer=.144、x≈.144206；120月x≈7.578，155月达20。offer、接收门控量和合计clip后的净变化分开保存，不声称独立因果贡献。

![前沿和覆盖](experiments/market_tradition_J018/fronts_and_cities.png)

![波斯和实际接收轨迹](experiments/market_tradition_J018/persia_and_receiver_x.png)

## 交付与身份

result `f88f93fdadf87081e377d4dcb627f51ea2bb9fb5fa9ed762cb2aed68071c2cdf`；source `0e50046e3e84943ef3e8fae1bd665af3a9ba4968691950e0007248ad44af9b72`；runtime `683681b6117d945865c602d49d07b8a08b1baa0be0f0c1be7f777b2428823f3b`。

3针对性门禁通过（真实零热marked源完整出口、严格注册、24月observer开关状态/U/FIFO/RNG完全相同）；原44物理门禁有效。完整501帧/owner/初始origin f255与x0、D/actual_D/signed I、marker单调和首月、实际contact source标记核验。五个observer/注册源码原bytes已按bundle SHA保留。

已实际查看两PNG；页面仍画真实x/f，无旧custom染热，hover显示市场来源标记与首次月。20893实际图节点映射逐点核对，无市场sentinel/N/A分支保留；R_base另有4393无market记录，但它们不在这20893图节点中，不能误报为地图点。

已发布[新动画](http://127.0.0.1:8778/?v=f88f93fdadf87081-marker-J018&autoplay=1)、[完整表](http://127.0.0.1:8778/benchmarks.html)、[旧spread080参考](http://127.0.0.1:8778/spread080/)、[旧cooling050](http://127.0.0.1:8778/cooling050/)、[用户最佳count](http://127.0.0.1:8778/count_checkpoint/)。发布前整页/raw导航备份在新run previous_published_backup。

39个HTTP资产逐SHA、四页JS语法/导航、当前配置/自有graph/R/world/runtime与新full的2月前缀通过（22市场字段＋3good marker＋11 receiver字段、年度frame0、remote inputs）。旧三full科学证据与82原文件不变。详[交付收据](experiments/market_tradition_J018/delivery_validation.json)。无桌面可见播放确认、提交、删除或reset。
