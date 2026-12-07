# 回流落点的长期邻接传播修复

> 2026-11-13保留状态更新：本页H或直接v2科学数据完整保留；更旧四个播放大包已退役。旧比较CLI若依赖退休raw，不可直接运行。 新session以[56](56_Session_Handoff_20261113.md)和当前发布指针为准；本次91文件清理不同于47中的前次清理。

2026-11-13。用户指出回流后没有向相邻地点传播。本次先核真实轨迹、写端到端失败合同，再修正规则并跑唯一一次6000月验证；没有直接抬高J、移除本地竞争或添加传统。

**真实问题并非所有邻居都没入队。London原本在次月收到输入，并在约8.8年后hot；Lisbon和Venice邻点也已接收微量，却长期卡在x≈2.15。旧any-hot把竞争同时作用于固定暴露与本地反应，形成了不满足“持续热供体应能逐渐点燃正常邻点”的功能封锁。v2只移除暴露层额外÷(1+B)，本地反应与共享市场仍保留B。** 这是明确的耦合规则修正，不冒称发现了队列丢失程序bug。

## 测试先红、生产再绿

新增`test_remote_neighbor_contract.py`经实际StructuralRun调度：prepare阶段接受contact或ownership的28输入，随后运行snapshot、reaction、FIFO、月末观察；没有绕过调度直接调用剂量函数来代替完整功能。

旧生产规则下，两条wine合同真实失败：供体连续hot360个月、邻点次月positive、每月持续服务和正剂量，但从未到6/20，峰值2.148。原始红输出保存在`experiments/remote_neighbor_contract/before_fix_pytest.txt`，未删断言或改为xfail。正常B0对照已能扩散，证明“所有回流都不传播”不符合原始数据。

除持续补给定位例，另有**仅t0一次28**的contact/ownership900月完整生命周期，不能拿每月灌28假装真实单次回流：

|单次wine fixture|旧v1实际归档函数|v2实际生产函数|
|---|---:|---:|
|供体首段hot月数|271|282|
|邻点首次x6|未达|94月|
|邻点首次x20|未达|139月|
|邻点峰值|2.236|96.038|
|观察末邻点x|0|0|

供体从首回流到邻点139月达到20始终hot，不是多段hot月数相加。供体资格关闭后所有月份邻接剂量严格为0；下一跳只在首邻hot后的次月开始，不能同月递归穿透。owner丢失/custom禁入、owner出生后唤醒、policy限幅均覆盖。

B0 Catholic与Sunni的完整360月x/f对照使用v1 `source_bundle.json`中真实旧方法编译绑定，不是新方法除以1的自我比较。默认连续路径使用归档core，在非零三商品、多邻小图真实80月中x/f/U逐值一致。

## 必须承认并修掉的测试覆盖漏洞

此前一个标称80月的默认兼容fixture使用单快照Timeline默认O模式，世界结束被裁到第1月；数组相等实际只验证了1月，不能当80月完整调度证据。此前24项绿色也未覆盖回流落点的长期点燃合同。

现已改成可前推的R-kind fixture，并硬断言80个实际月及末t=80；远程fixture硬断言月序完整覆盖360/900月，owner出生fixture完整180月。记录的是测试覆盖漏洞，**不是说旧6000月模拟没有执行**。旧日志和科学产物保留，并在53追加勘误。

固定发布入口：

```powershell
$env:PYTHONUTF8='1'
& C:\Users\Hades\anaconda3\envs\eu5\python.exe -m tools.obsession_sim.remote_propagation_acceptance --receipt tmp/obsession_remote_release/acceptance.json
```

它要求18条实际passed、零skip/xfail/xpass/deselection，返回码0不足以放行。`remote_neighbor_review --publish`会重新运行该入口，核收据runtime等于producer、当前测试SHA相符，并检查实际London/Lisbon/Venice至少有一个邻点到20且没有直接remote补针；任何一层失败都不发布。最新放行收据在本run的`remote_acceptance.json`。

## 最小生产变更与版本身份

仅any-hot邻接暴露从`J × affinity × policy / (1+B)`改为`J × affinity × policy`；实现沿用已求值接收修正并乘回1+B。B0分支保持原值；本地reaction、market internal仍除/扣B，亲和、policy、owner、custom、θ20、J=.18、月资格快照、疲劳归一及source/remote规则不改。

配置数值与v1逐字段相同，没有堆叠兼容开关；这是v2源码规则。新runtime为`0aa262970f5df35dc94951171d9a06d9f47fff0d73eea4964e7b99b82d84f552`，相对v1物理bundle仅structural.py变化。旧v1协议在新runtime启动前拒绝，避免同一个旧协议悄悄执行新规则；原v1执行源码和结果仍可审计。

协议、配置与配对：[remote_neighbor_fix/protocol.json](experiments/remote_neighbor_fix/protocol.json)、[regression_evidence.json](experiments/remote_neighbor_fix/regression_evidence.json)、[comparison.json](experiments/remote_neighbor_fix/comparison.json)、[validation.json](experiments/remote_neighbor_fix/validation.json)。新run为`tmp/obsession_coffee_any_hot_fix_full_20261113`。

## 真正完整地图的落点结果

|落点→相邻地点|旧v1|新v2|
|---|---|---|
|Lisbon ownership→5邻|2339注入28；2340均positive；均未6/20，月度峰2.155|同2339落地、2340 positive；2438均到6、2485均到20，月度峰95.777|
|Venice contact→Mestre|2007注入28；唯一邻从未20；年度峰2.155|同2007落地；2153精确到20，无直接remote补针；年度峰95.370|
|London contact→5邻|2904落地；2905 positive、2981到6、3010到20|2924落地；2925 positive、3001到6、3030到20；相对落地仍77/106个月|

Lisbon与Mestre都在回流后146个月达到20，约12年2个月；修复的是持续输入不能点燃的封锁，不是改成当月瞬间hot。所有上述邻点在到20前均没有直接remote加量。实际供体并非始终只有一次回流：首次360个月内London有13次、Lisbon11次、Venice8次正增量remote；因此真实案例之外必须保留前面的单次900月合同。

Lisbon、London有完整月relay。Venice没有完整月relay；Mestre是唯一邻点，`citydiag.first_all_hot`能精确给出2153首次20。其first6仅首次年度样本2112（1513年1月），positive与峰亦按年度精度，不能伪称完整逐月链或供体精确热期。

源及前六圈早期时序与v1保持：源first20=1326、first100=1331，首段hot584月；第一圈positive/6/20仍源后8/27/39月。无竞争下没有重新加速原点Sunni接力；全网其他地方仍会因输入反馈变化。

## 未掩盖的全局副作用

|指标|旧v1|新v2|
|---|---:|---:|
|正式到达|20/24|18/24|
|容差内 / 两倍容差内|6 / 16|3 / 12|
|order|.7619|.6905|
|Balkan咖啡同期hot人口峰|29.515%|48.623%（仍未50%）|
|Guinea烟草同期hot人口峰|47.044%|47.044%|
|也门1600年后hot月数|420|376|
|负约束违例|2|2|

新增未达为英格兰茶接触与风尚（tea8/9）；Balkan咖啡、意大利咖啡、北欧茶和Guinea烟草仍缺。茶的直接算子未改，但竞争网络反馈会变化，不能把局部修复称全面历史校准改善。两条负约束仍为东亚1650年前咖啡、安纳托利亚茶stage3。

也门晚376个月均为Adan/node7358再热，1620年5月至1739年3月范围内累计、非连续；原点无晚期再热。整轮618.46秒（v1为595.55秒），U为18.275B（v1 17.999B），不同轨迹/工作量不构成隔离性能对照。

## 页面与交付

[修复v2并开始播放](http://127.0.0.1:8778/any_hot_v2/?v=c31f62f3a6b654f7-remote-v2&autoplay=1)；[旧v1](http://127.0.0.1:8778/any_hot_v1/)、[原连续＋归一](http://127.0.0.1:8778/normalized_continuous/)、[p003原疲劳](http://127.0.0.1:8778/p003_original_fatigue/)及[p00375基线](http://127.0.0.1:8778/baseline/)均保留。

仅显式`autoplay=1`在首商品载入完成后调用原start一次；默认页面不自动播放。HTTP SHA、三商品501帧/mask0、四旧页标签/链接、默认不播放与指定自动播放均通过；自动播放实测400ms内month2376→2400。没有新增另一套计时器。全run完成、门控收据及真实落点断言通过后才切换页面，不再仅凭孤立单步单测绿色交付。

本页保留H=1修复验证；当前已热持续试验与同版本完整表见[55](55_Hot_Stage_Fatigue_Duration_Trial.md)。本页18项历史放行记录保留；当前门禁已扩为原18＋热分期12＝30项，不改旧收据。
