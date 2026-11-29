# 陆路benchmark实际校准：原速度降低20%，选定s=.80

用户本轮要求按主要陆路区域的历史表找一个合理速度；这一要求优先于上一轮先固定十倍慢的阶段目标。选定s=.80，是相对原s1速度降低20%、内生过程约延长25%；相对过慢对照s=.1是加快8倍。没有把.1→.8称作再减80%，没有按葡萄牙/英国/低地/印度或全局总分选参。

## 估计如何得到

原源实际1446-12/m1319开始，源点首次x20为1447-07/m1326，Yemen区域半人口为1457-01/m1440。以源后的传播时长而非绝对年份比例估计，汉志/埃及年度样本/黎凡特/波斯的中心匹配s约.819/.849/.861/.763；不同源口径的敏感性保留在source_relative_estimates.json。源区域本身会随s漂移，不能当固定截距。

原Balkan1585-07已经比1555中心晚30.5年；Austria1581-02却早约105年。单一尺度近似对这些区域有冲突，实际正常模型还有market/ownership/区外商人路径。因此先以有据s.8实测4800月，主代理审计后选定，不再加参数点：核心3/4入窗、0提前出下界，且Hedjaz/Egypt/Persia/Austria/NG五处入原窗；Levant晚9.17年出上界、Balkan更晚等残差如实保留。

## 实测区域表

# 正常通道陆路区域校准：s=0.8
实际6000月至1837；原s1减速20%，相对当前s.1加快8倍。

核心4合窗3/4；提前出下界0；未达0；中心前1/4。

|区域/原算子|历史目标±年|原s1|本候选月度|误差年|原direct contact/ownership|候选direct contact/ownership|
|---|---|---|---|---:|---:|---:|
|coffee_1 Mecca / 20|1505±15|1494-07|1506-01|1.00|0/0|0/0|
|coffee_2 Cairo / 20|1520±15|1509-01（年度样本）|1522-09|2.67|0/1|0/1|
|coffee_3 Syria / 20|1535±15|1522-10|1559-03|24.17|0/1|0/0|
|coffee_4 Constantinople / 20|1555±20|1585-07|1618-12|63.92|0/20|0/32|
|coffee_5 Iran / 20|1575±25|1544-08|1567-03|-7.83|0/1|0/2|
|coffee_6 Venice contact / positive|1615±25|1552-01（年度样本）|1575-12|-39.08|14/1|11/1|
|coffee_7 Venice fashion / 20|1683±25|未达/未观察到|未达/未观察到|未达|219/172|166/117|
|coffee_10 France / 20|1680±25|未达/未观察到（年度样本）|未达/未观察到|未达|329/168|263/67|
|coffee_11 Austria / 20|1686±25|1581-02|1695-09|9.67|0/1|0/1|
|coffee_12 North Germany / 20|1690±25|1632-06|1702-10|12.75|47/5|181/3|

Balkan原本已晚；Austria对ownership敏感，North Germany和Italy接触有明显direct contact。以上是用户指定大陆区域的正常模型校准/外推，不冒称纯邻接唯一因果。原holdout split未改；不拿英/葡/低地/印度拟合。
原source-relative估计与3种起算见source_relative_estimates.json。当前.1是过慢端，原s1是多数近东中心偏早端；不能把.1→.8说成继续降速80%。


## 实际路线，不能冒称纯邻接因果

原Bruges/node1094在1555-08实际接受reverse contact +28（rw_por_bruges_antwerp），首次正/首次20同月。2月后Vienna/node1377从Bruges接受ownership +28（eu_hab_burgundian_lowcountries），随后Austria区域1581-02达到半人口。它是实际注入链线索，不证明唯一必要父。

s.8实测Bruges到1661-11才首20、无直接正inject；Vienna1665-01的ownership来自另一来源及eu_hab_royal_hungary_1526。Austria改善不能全部解释成连续陆地速度的独立净效应。NG及Italy接触也有直接商人输入；0直接contact并不排除ownership/market或区外捷径。历史事实、商人/ownership概率与28点剂量均未更改，也没有新指派商人。

## 完整模型与复现

完整新run不是4800筛选冒充：独立重跑6000月、三商品20893节点各501无mask帧。前4800真实monthly/selected99/区域hot bits与人口前缀逐值核验，允许同位置NaN；全图只比共同标准年度0..4788的400帧，screen额外4799不在full501帧内，没有插值或新增checkpoint。原35＋8＋7定义和正式split不改；Egypt/France/Italy接触的新增月度校准单独记录，旧holdout年度样本不冒精确月日期。

物理kernel/runtime仍f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75；相对原current只改一个时钟.1→.8。市场相对.5成为有效.4，source月offer1.6、240内生月约300日历月。J=.1517、阈值/原人口分母、满疲劳门禁、marker与原FIFO保持；原global frozen元数据不改。正常商人/领地/market活动保留，随机候选与实际落点可随状态反馈改变。

[当前动画](http://127.0.0.1:8778/) · [10区域校准与残差](http://127.0.0.1:8778/land_s080/calibration.html) · [原35＋8＋7完整表](http://127.0.0.1:8778/land_s080/benchmarks.html)。

原始/复现：[估计](experiments/land_clock_calibration_20261117/source_relative_estimates.json)、[选择决定](experiments/land_clock_calibration_20261117/selection_decision.json)、[完整比较](experiments/land_clock_calibration_20261117/selected_s080_full_review/comparison.json)、[完整验证](experiments/land_clock_calibration_20261117/full_validation.json)、[推广receipt](experiments/land_clock_calibration_20261117/promotion_receipt.json)。脚本：[monthly observer](../../../tools/obsession_sim/land_calibration_observer.py)、[估计/实测对照](../../../tools/obsession_sim/land_calibration_review.py)、[完整导出/prefix检查](../../../tools/obsession_sim/land_calibration_full_review.py)。
