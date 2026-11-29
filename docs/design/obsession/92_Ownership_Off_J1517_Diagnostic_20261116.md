# 关闭领地回流：J=.1517单机制诊断

2026-11-16。用户明确要求试关领地回流；本轮只关ordinary ownership实际hot领地→本国首都输入。当前正式版本仍为全机制J=.1517，三个selector和8778根入口均未改。

## 完整结果

|原24正式B级fit|全机制J1517|关闭领地回流|
|---|---:|---:|
|到达|20|19|
|严格容差内|7|11|
|累计2tol内|15|14|

恢复到达：无；新增未达：tea_11。
低地烟草：基准1538-10（误差-61.25年），诊断1538-10（误差-61.25年）。负数表示不良提前。
新诊断未达：coffee_7、tea_5、tea_9、tea_11、tobacco_9。
未评分holdout、C级参考和输入行不当作未达或通过；人口分母、阈值、同期半人口测量与原35＋8＋7定义不变。

## 关键日期对照

|目标|全机制J1517|关闭领地回流|变化（月）|
|---|---|---|---:|
|coffee_0 Yemen|1457-01|1457-01|0|
|coffee_1 Mecca|1494-07|1494-08|1|
|coffee_3 Syria|1522-10|1537-11|181|
|coffee_4 Constantinople|1585-07|1598-03|152|
|coffee_5 Iran|1544-08|1551-09|85|
|coffee_7 Venice fashion|未达|未达|不作数值差|
|coffee_8 England|1634-01|1632-05|-20|
|coffee_9 Low Countries|1593-04|1598-01|57|
|coffee_11 Austria|1581-02|1661-02|960|
|coffee_12 North Germany|1632-06|1668-07|433|
|tea_3 Russia contact|1612-01|1700-03|1058|
|tea_4 Russia fashion|1660-09|1734-01|880|
|tea_5 Iran|未达|未达|不作数值差|
|tea_7 Dutch fashion|1677-04|1733-11|679|
|tea_8 English contact|1611-11|1630-07|224|
|tea_9 English fashion|未达|未达|不作数值差|
|tea_11 Northern Europe|1707-07|未达|不作数值差|
|tobacco_0 Iberia|1559-06|1565-12|78|
|tobacco_1 France|1550-11|1550-12|1|
|tobacco_3 Low Countries|1538-10|1538-10|0|
|tobacco_4 Ottomans|1577-03|1597-07|244|
|tobacco_5 Japan|1576-12|1581-05|53|
|tobacco_7 India|1601-01|1619-05|220|
|tobacco_8 Russia|1594-01|1600-06|77|
|tobacco_9 West Africa|未达|未达|不作数值差|

## 也门陆路观察与回流外溢

汉志/波斯以上表coffee_1/coffee_5原区域月度首达为准；Egypt为未评分holdout，只作独立年度诊断，不能用单城首热替代区域日期。
埃及同期半人口x≥20的首次年度观察：全机制1509-01；关闭回流1545-01。这不是精确月度首达，短热潮可能被年度采样遗漏。

|回流外溢观察（咖啡单点）|全机制首x20|关闭回流首x20|
|---|---|---|
|Lisbon|1538-09|1629-12|
|London|1586-03|1584-07|
Lisbon/London只用于远程回流外溢观察，不用来标定也门陆路历史速度。

## 其他通道实际活动

|商品|商人正输入：全机制→诊断|领地正输入：全机制→诊断|诊断市场正/负服务|诊断邻接正服务|
|---|---:|---:|---:|---:|
|coffee|3530→3395|2763→0|7141150/8555928|6661159|
|tea|2869→2128|3167→0|5403784/5999860|3109427|
|tobacco|6788→6752|2924→0|5090851/5228400|4559497|

关闭的是structural.py现有ownership gate；领地世界事实、人口/市场归属、ownership_evidence供驻商读取、驻商正反方向、marker、市场与邻接均保留。S本来没有随机event，本轮未新增event禁用。市场服务是实际执行的offer观察，不等于隔离净因果增量。

## 8负约束与7条件

- coffee_europe_before_1500：本轮未见违规；首次—，基准—。
- coffee_east_asia_before_1650：违规；首次1589-10，基准1592-05。
- tea_stage3_anatolia_region：违规；首次1760-02，基准1627-01。
- tea_stage3_france_region：本轮未见违规；首次—，基准—。
- tea_stage3_italy_region：本轮未见违规；首次—，基准—。
- european_tea_without_contact：本轮未见违规；首次—，基准—。
- tobacco_outside_america_before_possession：本轮未见违规；首次—，基准—。
- muslim_wine_and_coffee：无违规，但结构不可有效检验；首次—，基准—。
- K1：失败；通过1 / 失败7 / 未判1（基准fail）。
- K2：失败；通过0 / 失败4 / 未判2017（基准fail）。
- K3：禁用/未实现；通过0 / 失败0 / 未判0（基准untriggered）。
- K4：未形成有效判定；通过0 / 失败0 / 未判9（基准untriggered）。
- K5：失败；通过13 / 失败4 / 未判2（基准fail）。
- K6：未形成有效判定；通过0 / 失败0 / 未判0（基准untriggered）。
- K7：未形成有效判定；通过0 / 失败0 / 未判1（基准untriggered）。

禁用/未实现、未形成有效判定均不算通过；K1/K7沿用旧heat定义，不是marker验收。

## 协议与核验

协议：[ownership_off_j1517_20261116.json](experiments/ownership_off_j1517_20261116.json)。新run：`tmp/ownoff1517_20261116`；唯一基准：`tmp/j1517_play_20261116`。完整运行R/S/seed0、6000月、三商品20893点各501帧，无mask。短2月run只验证接线与导出，不作科学结论。
实际run.config与result.identity均验证仅disabled_rules=[]→[ownership]；ownership事件0；物理runtime/source逐字相同、graph/Rbase/own8与profile SHA一致、初值x/f/stage/owner相同、全部501帧owner相同。原49文件167,921,430 bytes及正式页/selector/根共63保护文件SHA复核不变。
商人contact_rng和ownership_rng各自独立。去掉ownership并非直接少消费商人随机流；状态反馈可改变后续商人候选/成功时间及随机消费。这里是共同seed的一次模型干预，差值不能解释成唯一因果净效应，也不证明所有世界/种子的结论。

新result SHA256：`1fa4b0373bbdb9b070d1a7875ef463939473b1f830329e9013ada8bc9c3ec9cc`。物理runtime：`7b1488d1fd883286f77bfc00d34567cb77c349892948b894e76c0d7464060b31`。

[独立诊断播放](http://127.0.0.1:8778/ownership_off_J01517/?autoplay=1) · [完整35＋8＋7表](http://127.0.0.1:8778/ownership_off_J01517/benchmarks.html) · [机器比较](experiments/ownership_off_j1517_20261116/comparison.json) · [核验](experiments/ownership_off_j1517_20261116/validation.json)。
