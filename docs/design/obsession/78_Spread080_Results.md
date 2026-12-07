# 五渠道传播减速0.8：完整结果

2026-11-15。只完成一个6000月R/S/seed0 fit-only候选；未扫参、未提交。直接父cooling050与用户best count7bee完整原档82件SHA全部保持。

## 传播时序与缺失

直接父22/24到达、3严格tol、10累计2tol；本轮21/24、6严格tol、14累计2tol。共同21目标中20推迟、1提前，中位推迟203月。tea_5提前24月且仍过早；coffee_8（1337英属大不列颠地点，同期≥50%人口地点咖啡effective x≥20）由父1631-01已达变为全6000月未达，coffee_7/tobacco_9两者原已未达，未达不当无限延迟。当前12过早、3过晚、6容差内、3未达。

|目标|直接父日期|本轮日期|共同已达偏移/月|本轮状态|
|---|---|---|---:|---|
|coffee_1|1489-07|1495-12|77|within_tolerance|
|coffee_3|1513-08|1525-08|144|within_tolerance|
|coffee_4|1565-07|1604-03|464|late|
|coffee_5|1533-03|1549-03|192|early|
|coffee_7|未达|未达|N/A|unreached|
|coffee_8|1631-01|未达|N/A|unreached|
|coffee_9|1607-04|1763-11|1879|late|
|coffee_11|1584-07|1697-02|1351|within_tolerance|
|coffee_12|1638-05|1718-01|956|late|
|tea_3|1558-06|1566-01|91|early|
|tea_4|1575-01|1585-01|120|early|
|tea_5|1632-01|1630-01|-24|early|
|tea_7|1605-08|1622-07|203|early|
|tea_8|1570-02|1582-06|148|early|
|tea_9|1585-02|1600-09|187|early|
|tea_11|1603-10|1626-09|275|early|
|tobacco_0|1524-02|1540-08|198|within_tolerance|
|tobacco_1|1540-08|1559-05|225|within_tolerance|
|tobacco_3|1544-10|1564-10|240|early|
|tobacco_4|1554-04|1581-02|322|early|
|tobacco_5|1566-11|1567-07|8|early|
|tobacco_7|1598-12|1624-09|309|within_tolerance|
|tobacco_8|1567-09|1588-09|252|early|
|tobacco_9|未达|未达|N/A|unreached|

完整35目标＋8负约束＋7条件及best的逐项关系见[完整表](experiments/spread_slowdown080/benchmarks.md)。负约束从3变4：EastAsia coffee、Anatolia tea、France tea仍违规，新增Italy tea（意大利region同期≥50%人口地点茶x≥45，首次1655-09）。K1/K2/K5仍失败；未形成或结构不可检验不是通过。

## 前沿、覆盖与远程输入

|商品|共同年度曾hot地点|推迟/提前/不变|中位推迟/月|失去reach|新增reach|共同eligible但均未达|
|---|---:|---|---:|---:|---:|---:|
|coffee|9101|9052/37/12|348.0|2804|51|1845|
|tea|9033|7286/1711/36|144.0|199|711|1129|
|tobacco|12305|12204/37/64|252.0|7|14|1466|

这是owned非custom地点年度端点的同地点first20比较，不是人口权重或精确月到达；缺失单列。coffee覆盖减少明显，不只是平移；tea新增reach711而失去199，局部提前1711个地点，不能说所有地点或全商品轨迹等比例变慢。Balkan人口hot first50从1565-07到1604-03（晚464月），峰88.10%→56.15%；hot>=50%月数392→147。Guinea tobacco峰46.36%→45.80%，仍未过半。

|商品|商人成功抽样 父→候选|ownership成功抽样 父→候选|
|---|---:|---:|
|coffee|1530→668|3130→3118|
|tea|1845→1529|5938→5986|
|tobacco|985→884|1579→1751|

档案只记录成功抽样；accepted/实际positive另列JSON，没有总eligible对数或失败抽样，不能计算实际成功率。hazard系数降低后ownership tea/tobacco实际成功总数反增，反映轨迹与门控反馈；不能承诺事件数或总剂量固定下降20%。

## 三城退潮

主锚为各版本自身首次市场M20 episode内市场峰后首负I；first-negative-any仅另存诊断，低态早期负I不当退潮。

|城市|父/候选地点hot覆盖峰|候选市场M20|首负后120月父→候选原hot队列剩余|首退中位/月 父→候选|
|---|---|---|---|---|
|London|99.17% / 0.83%|未达|119/119→N/A|406.0→N/A|
|Lisbon|54.43% / 1.27%|未达|23/34→N/A|265.0→N/A|
|Venice|92.52% / 50.47%|1737-01|90/90→36/42|393.0→350.5|

London/Lisbon市场未形成M20 episode，地点峰仅0.83%/1.27%，属于本轮未成潮，不能据此称退潮改善。Venice峰50.47%、晚到1737-01，hot队列不同；首负后120月仍36/42 hot，首退中位350.5月，观察到2次地点再热（父3）。退潮仍长，不能称全面修复。

![实际前沿与三城覆盖](experiments/spread_slowdown080/front_and_city_coverage.png)

## 身份、验证与边界

result `426e27a1a254ce7a91501f5cef053953305336616da30de581f25962088f8747`；source `e03eb94a5af957e0e12ba11457bd1f42f8dee222c1f640ed14ae0c7584524ad2`；runtime `af41629950b384f50743ba0f9f73dbd96d598c960444a9d6577b2603bfa858ac`。22项相关门禁通过，完整run实耗1141.58秒（父1191.16秒）；轨迹与队列不同，不作独立性能结论。

物理算子/自然冷却c=.5/阈6/疲劳retain/负包络未改；同态负I与market x/f精确不变，实际完整轨迹可因传播反馈而变。完整501帧x/f/owner/stage、固定custom、全图显示、市场D与有符号I算式、科学父与observer原字节均核验。最新显示不等于用户最佳；best仍7bee。播放发布与HTTP及当前入口前缀验证另记最终交付收据。

已发布[当前试验](http://127.0.0.1:8778/?v=426e27a1a254ce7a-spread080&autoplay=1)、[直接cooling050父版](http://127.0.0.1:8778/cooling050/)、[用户最佳count](http://127.0.0.1:8778/count_checkpoint/)。27个HTTP资产逐SHA匹配；新裸current的2月自有输入/22市场字段/年度frame0和远程输入前缀相等；82件父/best原文件SHA不变。见[交付收据](experiments/spread_slowdown080/delivery_validation.json)。未做桌面可见播放确认。
