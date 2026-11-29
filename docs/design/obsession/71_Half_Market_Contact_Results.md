# 半速市场与分商品商人来源：完整试验

2026-11-15。一档6000月R/S/seed0 fit-only；s=.5三商品，coffee/tobacco商人读xM，tea保留shared并标TODO。直接对照上一D005，保留bestcount；联合变化不作单项因果归因。不自动提交/不替代最佳checkpoint。

[当前动画](http://127.0.0.1:8778/?v=790bd3991ff272f5-half-market-contact&autoplay=1) · [上一D005](http://127.0.0.1:8778/drive005/) · [bestcount](http://127.0.0.1:8778/count_checkpoint/) · [完整50表](experiments/market_half_contact/benchmarks.md)。

到达22→22，严格tol2→4，累计2tol9→12；bestcount 21/6/14。

## 市场/桥/商人

![Tarnovo](experiments/market_half_contact/tarnovo_drive_monthly.png)

![实际桥](experiments/market_half_contact/bridge_monthly.png)

驱动与反应、N阈值时间见drive_comparison.json；实际月序和witness见actual_bridge.json。witness是实际合格邻居，不是唯一因果源。区域coffee4仍须同月人口50%，不能由某城/桥通过代替。

商人成功Bernoulli触发及真实来源集合、xM/旧均值、accepted与实际剂量见contact_signal_summary.json；reverse的coldtarget与热source分开。茶仅reader旧策略保留，不是整条轨迹保持旧版。概率/+28/ownership原样。

## 三城同步/退潮及副作用

![三城](experiments/market_half_contact/market_late_locations.png)

previous m10：N10=1537-02、xM20=1560-06，响应lag=280月，maxN=150@1562-01，xM峰97.824@1561-10。
candidate m10：N10=1553-08、xM20=1581-11，响应lag=339月，maxN=152@1584-01，xM峰98.423@1584-02。
previous Balkan同期人口峰66.59%@1561-12；首次50%=1554-09。
candidate Balkan同期人口峰77.13%@1579-08；首次50%=1571-04。

|商品/通道|D005成功触发/accepted/正实际|本轮成功触发/accepted/正实际|
|---|---|---|
|coffee/contact|1220/1219/1219|1682/1682/1682|
|coffee/ownership|2216/2216/2216|3533/3533/3533|
|tea/contact|1834/1358/1358|1882/1399/1399|
|tea/ownership|5660/5660/5660|6019/6019/6019|
|tobacco/contact|435/434/434|1011/1010/1010|
|tobacco/ownership|1779/1779/1779|1626/1626/1626|

未归档所有eligible pairs/失败抽样总次数，不据成功记录缺失声称无资格；accepted与饱和/拒绝/实际增量分开。reverse来源集合不等同唯一因果来源，实际门控读数在记录当时捕获。

London同期hot峰99.17%→97.50%；原firstnegative锚不改。
D005首负hot cohort=48，120/240快照{'hot_remaining': 48, 'eligible_remaining': 48, 'original_cohort': 48, 'whole_roster_hot': 119, 'whole_roster_eligible': 120}/{'hot_remaining': 0, 'eligible_remaining': 48, 'original_cohort': 48, 'whole_roster_hot': 2, 'whole_roster_eligible': 120}；首退{'observed': 48, 'p10': 185.0, 'p50': 207.0, 'p90': 212.0, 'p10_p90_width': 27.0, 'iqr': 14.0}，删失0，退出后再热1，120/240内再热0/1。
half首负hot cohort=116，120/240快照{'hot_remaining': 116, 'eligible_remaining': 116, 'original_cohort': 116, 'whole_roster_hot': 117, 'whole_roster_eligible': 120}/{'hot_remaining': 111, 'eligible_remaining': 116, 'original_cohort': 116, 'whole_roster_hot': 111, 'whole_roster_eligible': 120}；首退{'observed': 116, 'p10': 293.0, 'p50': 404.0, 'p90': 406.0, 'p10_p90_width': 113.0, 'iqr': 49.0}，删失0，退出后再热2，120/240内再热0/0。
Lisbon同期hot峰74.68%→46.84%；原firstnegative锚不改。
D005首负hot cohort=48，120/240快照{'hot_remaining': 37, 'eligible_remaining': 48, 'original_cohort': 48, 'whole_roster_hot': 56, 'whole_roster_eligible': 79}/{'hot_remaining': 0, 'eligible_remaining': 48, 'original_cohort': 48, 'whole_roster_hot': 0, 'whole_roster_eligible': 79}；首退{'observed': 48, 'p10': 8.0, 'p50': 179.0, 'p90': 191.0, 'p10_p90_width': 183.0, 'iqr': 47.0}，删失0，退出后再热0，120/240内再热0/0。
half首负hot cohort=27，120/240快照{'hot_remaining': 16, 'eligible_remaining': 27, 'original_cohort': 27, 'whole_roster_hot': 32, 'whole_roster_eligible': 79}/{'hot_remaining': 4, 'eligible_remaining': 27, 'original_cohort': 27, 'whole_roster_hot': 20, 'whole_roster_eligible': 79}；首退{'observed': 27, 'p10': 44.0, 'p50': 189.0, 'p90': 317.0, 'p10_p90_width': 273.0, 'iqr': 145.0}，删失0，退出后再热0，120/240内再热0/0。
Venice同期hot峰92.52%→89.72%；原firstnegative锚不改。
D005首负hot cohort=46，120/240快照{'hot_remaining': 46, 'eligible_remaining': 46, 'original_cohort': 46, 'whole_roster_hot': 99, 'whole_roster_eligible': 107}/{'hot_remaining': 3, 'eligible_remaining': 46, 'original_cohort': 46, 'whole_roster_hot': 4, 'whole_roster_eligible': 107}；首退{'observed': 46, 'p10': 126.0, 'p50': 199.0, 'p90': 208.0, 'p10_p90_width': 82.0, 'iqr': 65.5}，删失0，退出后再热3，120/240内再热0/3。
half首负hot cohort=91，120/240快照{'hot_remaining': 79, 'eligible_remaining': 91, 'original_cohort': 91, 'whole_roster_hot': 87, 'whole_roster_eligible': 107}/{'hot_remaining': 70, 'eligible_remaining': 91, 'original_cohort': 91, 'whole_roster_hot': 78, 'whole_roster_eligible': 107}；首退{'observed': 91, 'p10': 60.0, 'p50': 378.0, 'p90': 401.0, 'p10_p90_width': 341.0, 'iqr': 160.5}，删失0，退出后再热4，120/240内再热1/2。

服务net变化起点为private reaction之后，不能当整月或市场独立边际效应。所有未达、删失、negative/K见全50表，不以reach替代tol。

## 身份和展示

- run：`tmp/obsession_market_half_contact_full_20261115`
- runtime：`511e54df4884cd86764e0e390f6e53cea9345d6102ab148d7343d91309addaa5`
- result：`790bd3991ff272f5f3a349a2e8c86def2bb6ebd0716d9852ffada668ee369fd9`
- source：`f9f66366f0d91df676f1bd9c1b505c19fec4161a0a2f0b23e18eaae594eefa08`

elapsed/U实际对照：{'old_seconds': 1850.594687099976, 'new_seconds': 1290.1120374000166, 'old_U': 23741785894, 'new_U': 25030434711, 'interpretation': 'Different trajectories, queue behavior and charged count scans; no isolated Jomini/CPU efficiency claim'}。源reader仍O(1)，shared聚合仍用于其他机制，没有性能保证。

原始source/观察器raw sidecar/hash均保留；旧档案/最佳7bee不改，未commit。动画HTTP/hash验证另存；open_in_codex若queued则未确认可见播放，不操作桌面。


## 本轮主要核对

到达22/24保持，严格容差2→4、累计2tol9→12：新增汉志coffee_1（1491-11）与Hindustan tobacco_7（1600-10）容差内；无旧strict丢失，仍未达coffee_7/tobacco_9。负约束5→3，Europe coffee before1500与Italy tea stage3本轮未见违规；东亚coffee、Anatolia/France tea仍违规。K1/K2/K5仍失败，K3未实现，K4/K6/K7未形成有效判定；不称全面历史验收或新最佳。

m10 first20由1560-06到1581-11，N10→M20 lag280→339月；峰热点150→152。Balkan首次50%由1554-09到1571-04，峰66.59%→77.13%@1579-08。区域达标仍早于m10自身first20，不能归因于后者单项；上游与商人资格也一起改变。

coffee商人成功触发1220→1682、accepted1219→1682，首触发1491-02→1516-06；tea1834→1882、accepted1358→1399，首触发1402-12不变；tobacco435→1011、accepted434→1010，首触发1524-05→1532-06。coffee/tobacco当次来源xM均≥20；茶1672条成功记录来源集合含xM<20，显示保留旧reader确有作用（集合不是唯一源）。固定28未改，观察到总触发变多不能解释成reader更宽或按热度增大剂量。

三城同期hot峰London99.17%→97.50%、Lisbon74.68%→46.84%、Venice92.52%→89.72%。原firstnegative后120个月仍hot为London116/116、Lisbon16/27、Venice79/91；首退出中位404/189/378月，退出后曾再热2/0/4点，不能说及时共同退潮已解决。

实耗1850.6→1290.1秒，但total U23.742→25.030十亿，世界轨迹/队列/宿主负载不同，不能归因于源reader或证明EU5引擎提速。27项HTTP200+逐SHA一致见http_validation.json；主审已实际查看PNG及本报告/50表；本轮open_in_codex返回queued，尚未确认可见播放，未做桌面操作。HTTP成功不等于已看到动画。

最终独立审计：全市场原始NPZ半速重演、当次商人来源读数、实际桥月序/服务方程、三城cohort、完整50表及27项HTTP/SHA均PASS。HEAD/tag保持7bee0159、index为空，未commit。
