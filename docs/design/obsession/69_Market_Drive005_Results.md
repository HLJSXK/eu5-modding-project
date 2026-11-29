# 市场推动力D=.005N试验

2026-11-14。只改fixed.market_count_per_location .003→.005，未提高触发阈值/新增映射，late负曲线、up/q、地点/市场算子、正常调度、目标/世界/种子和物理runtime均不变。一档6000月R/S/seed0 fit-only；最佳checkpoint7bee0159/tag保留，不自动提交。

[本轮动画](http://127.0.0.1:8778/?v=65c196723c43a3bb-market-drive005&autoplay=1) · [上一D003 late](http://127.0.0.1:8778/late_drive003/) · [最佳count](http://127.0.0.1:8778/count_checkpoint/) · [完整50表与三方关系](experiments/market_drive005/benchmarks.md)。

到达20→22，严格tol5→2，累计2tol9→9；最佳count 21/6/14。

**可见交付：主审已实际查看m10图；open_in_codex只queued，播放未可见确认，未操作桌面，不声称已看见播放。**

## m10推动与低态停滞

![实际Tarnovo市场N/驱动/x/I](experiments/market_drive005/tarnovo_drive_monthly.png)

N是月初已hot地点绝对数，D是市场x点/月，不除人口或市场大小。reaction是由真实x差和实际接受D分离的市场反应净项，包含其zero-cutoff；不是地点私人反应或潜在驱动。提高D能否更早跨低态阻力取决于实际N反馈，不把先前固定N预测当full。

previous market10/tarnovo：有主容量152；首6=3586、首20=3637、峰x=95.90736@3651、峰N=106@3676，N首次10/20/30/50/80={'10': 2622, '20': 2730, '30': 2837, '50': 3488, '80': 3650}；容量为冻结基准，主指标使用绝对N；低态窗口={'1546-1573': {'N_min': 0, 'N_max': 20, 'offered_D_mean': 0.028888888888888888, 'actual_D_mean': 0.028888888888888915, 'reaction_mean': -0.02512260021344297, 'max_x': 1.2202775308444833, 'end_f': 0.0024139407528669266}, '1573-1600': {'N_min': 20, 'N_max': 43, 'offered_D_mean': 0.11444444444444445, 'actual_D_mean': 0.11444444444444439, 'reaction_mean': -0.10948984449209641, 'max_x': 4.379438077610372, 'end_f': 0.015116603712433518}, '1600-1630': {'N_min': 19, 'N_max': 52, 'offered_D_mean': 0.11084999999999998, 'actual_D_mean': 0.11084999999999998, 'reaction_mean': -0.10980847208647447, 'max_x': 3.2005179642744217, 'end_f': 0.018287389308199217}}。
previous market11/constantinople：有主容量299；首6=2476、首20=2498、峰x=98.49426@2513、峰N=283@2513，N首次10/20/30/50/80={'10': 2353, '20': 2385, '30': 2416, '50': 2447, '80': 2476}；容量为冻结基准，主指标使用绝对N；低态窗口={'1546-1573': {'N_min': 0, 'N_max': 283, 'offered_D_mean': 0.5626944444444445, 'actual_D_mean': 0.5626944444444462, 'reaction_mean': -0.8511624895122553, 'max_x': 98.49425704136243, 'end_f': 0.25263368848364576}, '1573-1600': {'N_min': 0, 'N_max': 2, 'offered_D_mean': 0.005564814814814815, 'actual_D_mean': 0.005564814814814815, 'reaction_mean': -0.0055677786792738245, 'max_x': 0.020826633506449824, 'end_f': 0.25263368848364576}, '1600-1630': {'N_min': 0, 'N_max': 2, 'offered_D_mean': 0.002758333333333333, 'actual_D_mean': 0.002758333333333333, 'reaction_mean': -0.0027843270926978273, 'max_x': 0.02051714679252839, 'end_f': 0.25263368848364576}}。
candidate market10/tarnovo：有主容量152；首6=2653、首20=2681、峰x=97.82419@2697、峰N=150@2700，N首次10/20/30/50/80={'10': 2401, '20': 2508, '30': 2613, '50': 2689, '80': 2697}；容量为冻结基准，主指标使用绝对N；低态窗口={'1546-1573': {'N_min': 20, 'N_max': 150, 'offered_D_mean': 0.3937962962962963, 'actual_D_mean': 0.3937962962962965, 'reaction_mean': -0.17562258004545026, 'max_x': 97.82419015380486, 'end_f': 0.2004460213519012}, '1573-1600': {'N_min': 0, 'N_max': 150, 'offered_D_mean': 0.18228395061728397, 'actual_D_mean': 0.18228395061728406, 'reaction_mean': -0.40334877909255007, 'max_x': 71.44841144862642, 'end_f': 0.2516306028964051}, '1600-1630': {'N_min': 2, 'N_max': 3, 'offered_D_mean': 0.012541666666666668, 'actual_D_mean': 0.012541666666666668, 'reaction_mean': -0.012590121878850202, 'max_x': 0.0522792177742925, 'end_f': 0.2516306028964051}}。
candidate market11/constantinople：有主容量299；首6=2255、首20=2277、峰x=99.24724@2293、峰N=283@2292，N首次10/20/30/50/80={'10': 2186, '20': 2199, '30': 2217, '50': 2271, '80': 2283}；容量为冻结基准，主指标使用绝对N；低态窗口={'1546-1573': {'N_min': 0, 'N_max': 243, 'offered_D_mean': 0.043641975308641966, 'actual_D_mean': 0.043641975308642014, 'reaction_mean': -0.19929313855641076, 'max_x': 49.786529851236914, 'end_f': 0.26196712809140327}, '1573-1600': {'N_min': 0, 'N_max': 2, 'offered_D_mean': 0.003518518518518519, 'actual_D_mean': 0.003518518518518519, 'reaction_mean': -0.0036119292284423022, 'max_x': 0.03379096462423314, 'end_f': 0.26196712809140327}, '1600-1630': {'N_min': 0, 'N_max': 1, 'offered_D_mean': 0.0002638888888888889, 'actual_D_mean': 0.0002638888888888889, 'reaction_mean': -0.00025239955265362734, 'max_x': 0.01683515934358269, 'end_f': 0.26196712809140327}}。

## 实际桥与Balkan

![新实际桥月序与上一late](experiments/market_drive005/bridge_monthly.png)

双方本轮均有真实bridge_monthly；表/日志另给相同字段精确月度对照，不借年度帧伪造旧月序。图中旧年度点仅为额外原观察参照。

|节点|旧late首20/首sender|D005首20/首sender|
|---|---|---|
|uskudar|2259/2260|2198/2199|
|constantinople|2150/2151|2090/2091|
|silivri|2259/2260|2198/2199|
|corlu|2367/2368|2281/2282|
|malgara|2469/2470|2289/2290|
|kirklareli|2507/2508|2291/2292|
|elhovo|2511/2512|2291/2292|
|hiambouli|2512/2513|2291/2292|
|sliven|2621/2622|2400/2401|
|tryavna|2729/2730|2507/2508|
|tarnovo|2836/2837|2612/2613|

区域coffee4必须同月人口hot≥50%，桥通/单城hot不能代替区域验收；精确月度覆盖见comparison.old/new_coverage，峰市场分解若另算仅用原数据。actual chosen witness说明本次合格邻居，不是唯一因果父节点；source/market/adj及B依原observer记录。

## 同步退潮及副作用

London同期hot峰98.33%→99.17%。
oldlate首负hot80，120快照{'hot_remaining': 79, 'eligible_remaining': 80, 'original_cohort': 80, 'whole_roster_hot': 117, 'whole_roster_eligible': 120}、240快照{'hot_remaining': 1, 'eligible_remaining': 80, 'original_cohort': 80, 'whole_roster_hot': 3, 'whole_roster_eligible': 120}，首退出{'observed': 80, 'p10': 172.0, 'p50': 197.0, 'p90': 205.0, 'p10_p90_width': 33.0, 'iqr': 15.0}、删失0；退出后再热1，120/240内1/1，再热删失79。
D005首负hot48，120快照{'hot_remaining': 48, 'eligible_remaining': 48, 'original_cohort': 48, 'whole_roster_hot': 119, 'whole_roster_eligible': 120}、240快照{'hot_remaining': 0, 'eligible_remaining': 48, 'original_cohort': 48, 'whole_roster_hot': 2, 'whole_roster_eligible': 120}，首退出{'observed': 48, 'p10': 185.0, 'p50': 207.0, 'p90': 212.0, 'p10_p90_width': 27.0, 'iqr': 14.0}、删失0；退出后再热1，120/240内0/1，再热删失47。
Lisbon同期hot峰43.04%→74.68%。
oldlate无可判市场20负相位，N/A，不算成功。
D005首负hot48，120快照{'hot_remaining': 37, 'eligible_remaining': 48, 'original_cohort': 48, 'whole_roster_hot': 56, 'whole_roster_eligible': 79}、240快照{'hot_remaining': 0, 'eligible_remaining': 48, 'original_cohort': 48, 'whole_roster_hot': 0, 'whole_roster_eligible': 79}，首退出{'observed': 48, 'p10': 8.0, 'p50': 179.0, 'p90': 191.0, 'p10_p90_width': 183.0, 'iqr': 47.0}、删失0；退出后再热0，120/240内0/0，再热删失48。
Venice同期hot峰81.31%→92.52%。
oldlate首负hot73，120快照{'hot_remaining': 63, 'eligible_remaining': 73, 'original_cohort': 73, 'whole_roster_hot': 77, 'whole_roster_eligible': 107}、240快照{'hot_remaining': 3, 'eligible_remaining': 73, 'original_cohort': 73, 'whole_roster_hot': 3, 'whole_roster_eligible': 107}，首退出{'observed': 73, 'p10': 59.0, 'p50': 192.0, 'p90': 201.0, 'p10_p90_width': 142.0, 'iqr': 28.0}、删失0；退出后再热4，120/240内2/4，再热删失69。
D005首负hot46，120快照{'hot_remaining': 46, 'eligible_remaining': 46, 'original_cohort': 46, 'whole_roster_hot': 99, 'whole_roster_eligible': 107}、240快照{'hot_remaining': 3, 'eligible_remaining': 46, 'original_cohort': 46, 'whole_roster_hot': 4, 'whole_roster_eligible': 107}，首退出{'observed': 46, 'p10': 126.0, 'p50': 199.0, 'p90': 208.0, 'p10_p90_width': 82.0, 'iqr': 65.5}、删失0；退出后再热3，120/240内0/3，再热删失43。

负时钟仍原first I<0，幅度阈值仅诊断；服务net before是private reaction之后，不能当整月或独立因果。所有未达/删失保留。完整negative/K及bestcount关系在50表。

## 身份和验证

物理源码逐SHA等父run6e，原111门禁按原收据继承；仅ε路由/注册增加新版本，新2项候选配置与非空正负/桥全出口通过，未冒称旧111所有文件SHA未变。完整run有自己的观察器档案/原字节附证，旧run/协议/hash不改。

- run：`tmp/obsession_market_drive005_full_20261114`；直接对照：`tmp/obsession_market_late_full_20261114`。
- runtime：`6e63013f99a6d201247fcabe52deee830e6bc393576d861bbbdbe60d6c196281`。
- result SHA：`65c196723c43a3bba36b72cfe0724f2f7403715972fba187d87608fa0ddaacac`。
- source_bundle SHA：`25edfabe3f4a569998e41f86079ee57673ed98ed70c8621588d12516a31a8fa8`。

[完整验证](experiments/market_drive005/full_validation.json)、[m10驱动配对](experiments/market_drive005/drive_comparison.json)、[桥实际新旧月序](experiments/market_drive005/actual_bridge.json)、[机制68](68_Market_Drive005.md)。只是一档配置干预，实际反馈可能影响别处提前/冷却，不能仅看Tarnovo就选新最佳。

## 本轮结论与代价

m10首20由1640-02/月3637提前到1560-06/月2681，峰x97.824（旧95.907），热点N峰106→150（152是冻结有主基准，不当作未核月度百分比分母）。N首次达到10从2622提前2401，随后到market20的lag从1015月缩到280月：总提前956月=上游N10提前221月+该描述性lag缩短735月。此为时间恒等式，不是把系统因果拆成两个独立贡献。

推动反馈目标达成，但不能说Balkan达标由m10自激直接造成。coffee4在1554-09已达到同期半人口，早于m10自身1560-06到20；全球D同时提前上游/入口/其他市场。区域人口hot峰44.36%→66.59%（1561-12），单城、市场状态与区域目标不互相冒充。

副作用明显：严格tol5→2，coffee1从1493-04到1484-10、coffee3从1521-04到1508-07、tobacco5从1581-06到1573-04、tobacco7从1591-01到1582-08均变为仅2tol；新严格项是coffee4。新增coffee_europe_before_1500与tea_stage3_italy_region两条negative，合计5。总到达20→22但累计2tol仍9，不能据覆盖或Tarnovo改善称新最佳。

暖覆盖增强：London98.33%→99.17%，Lisbon43.04%→74.68%（本轮有market20），Venice81.31%→92.52%；原firstnegative后120月cohort仍hot48/48、37/48、46/46，分母与前版不同，不能掩盖共同退潮未变及时。market f/退潮规则未改，D增强不保证以后每波都同样容易发动。

[效应/退步清单](experiments/market_drive005/drive_effect_summary.json)保存精确日期与lag分解；实际世界反馈比固定旧N预测强，先前m10预测1579而真实1560，不能把固定N当预测成功或用它归因。本轮只一个D005世界，bestcount7bee0159/tag仍不动、无自动提交或追加试验。
