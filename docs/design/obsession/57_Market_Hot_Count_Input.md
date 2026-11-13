# 市场热地点绝对计数输入

2026-11-14机制登记。随后已完成固定候选6000月并发布[完整试验58](58_Market_Count_Full_Trial.md)；本页保留机制与短检定义。[当前发布指针](experiments/current_published_run.json)现指计数试验，直接H=.7对照完整保留。21/24到达、6严格tol、14累计2tol，尚未通过历史验收。

## 确定的机制

每商品、每市场维护当前热地点数N及市场强度I=k×N。用户选择当前effective x≥20；低于20后退出，而非历史累计。只计有主、有效市场且非禁传播习俗区的地点，不按人口/市场大小归一，不对N或I新增封顶。地点本身x仍沿用已有[0,100]上限。

配置`fixed.market_internal_mode`为`legacy`（默认）或`count`。legacy保留原人口加权均值internal、x≥1接收门控和market_wake行为。count以I**替代**旧`internal_rate × shared_open_market`，不叠加两份市场输入。接收者affinity、policy和1/(1+B)仍各作用一次，有效market/owner、非习俗与market禁用门控保留。count适用于三商品，彼此独立。

count要求local_excitable＋calendar_fifo。每月world/ownership更新之后、prepare_good/source/remote注入和local_reaction之前，按当前地点市场归属一次np.bincount重建N/I。同月快照不重算，月内新达/跌破20下月反映；不保存历史热地点或新增每地点残差。额外全图扫描记入U（7U/地点＋2U/市场）及每次接收5U，为显式保守代理成本，非已实现Jomini增量缓存或实测性能。

在原本正常服务的地点计算I，包括当前x=0的排队地点；不遍历市场来注入、不因N或均值变化广播push。count停止旧market_wake写入，并在dirty消费时忽略旧market_wake值；country竞争/政策唤醒和原source/remote/地点/邻接调度继续存在。未被正常调度的远处同市地点保持不动。局部写回触发原节点及出邻通知，不能把这叫全市场唤醒。

## 小输入与量纲

候选`market_count_threshold=20`、`market_count_per_location=.001`。100热地点给基础输入.1，180给.18（咖啡一份邻接J）；作为保守首档，未声称优化。接收亲和/政策/B之后才得到实际输入，不设置额外下限。

原core delta=.01会永久丢弃小于delta的共享输入，没有残差累加器。本机制只在count且确有正市场输入、最终y≠old时允许实际变化写回；不更改全局delta，无count输入及legacy仍按旧规则。最终y可因其他项净降低，hook保留的是整条净方程结果，而非额外再加一份I；y=old不通知。原eps=1e-5归零和100封顶仍生效，极强政策/B使冷点输入低于eps时可能归零，不保证任何正数都能存活。N=1/Muslim默认接收.002，六个真实月服务累积为.012；同市未调度哨兵仍0。

## 候选身份与入口

[配置](experiments/market_hot_count/candidate_config.json)仅在父H=.7的run_started.config上增加上述3项；咖啡H=.7、any-hot J=.18、茶/烟草p=.003及其他参数不改。[协议](experiments/market_hot_count/protocol.json)绑定父manifest/result、候选config和新runtime；旧run/source/hash/current指针均不改。新runtime身份不代表旧执行被重跑。

[market_count_probe](../../../tools/obsession_sim/market_count_probe.py)读取父run自有graph/R_base/world_bindings，验证父/候选身份，输出到全新工作树目录。默认2个月、仅允许1–24个月，复用真实StructuralRun正常月调度，限制其为输入/集成短检；不提供full发布路径。月份处于开局，不能证明数百年传播表现。

```powershell
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
$env:PYTHONUTF8='1'
& $env:EU5_PYTHON -m pytest tools/obsession_sim/test_market_count.py tools/obsession_sim/test_remote_neighbor_contract.py tools/obsession_sim/test_any_hot_adjacency.py tools/obsession_sim/test_hot_fatigue_duration.py -q -p no:cacheprovider
& $env:EU5_PYTHON -m tools.obsession_sim.market_count_probe --months 2 --out tmp/obsession_market_count_next_probe
```

本轮21项新fixture和原30门禁通过；真实保存输入2个月短检已完成，graph/world与父版一致。独立审查另做六地点、两市场、三商品真实月流程80月，240次计数oracle一致。均不是多世界/多种子或完整历史验证。

完整执行、首轮导出修复及独立重试见58。原短检protocol保持不变，完整执行使用独立full_protocol_retry1；计数试验动画和完整50表已发布，并保留H=.7直接对照。未来优先解释接触x>0与风尚x20的分化，不自动调target或扫描k。
