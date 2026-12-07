# 商人返回的市场激活：强增强独立试验

用户要求商人回流真正作用到目标市场。本次实验以参考2的ownership-off作为底稿，保持ownership关闭；s=.8/J=.1517、原native phase_gain=.16、source/fatigue和历史商人事实/概率/地点+28均不改。正式current仍是参考版本2正常回流，未被本实验替换。

实测结论：市场激活有效，但这版明显过强。三市峰热人口均100%，首次half后最长连续约London80年、Lisbon37.5年、Venice41.8年；全表虽23/24到达，严格仅4、累计2tol仅6，多个区域过早。它保留为独立强对照，不提升current。

## 原机制瓶颈与改动

原商人确有作用：London/Venice市场最终能热，但首商人后分别约56.7/130.9年才私有Mx20。Lisbon原185次实际正contact、私有market峰2.198，始终未半热；+240月所有79个owned成员已有x>0，但仍仅1点hot。瓶颈包括N弱驱动与低态停滞，不能只加单点峰值冒整市效果。
新mechanism：实际原生contact Bernoulli成功后，按事件真实target node的market ID排队；同good/month/market只取max28，下月snapshot接收，不按后来首都改投。market本身f1拒正；location拒收/饱和不自动否定独立market到达。marker仍由Mx>=20产生，不强设、不重置f。只有实际吸收时才一次FIFO唤入该市场当前owned非zone成员，origin不身份排除，之后走原服务。
native signed output按外来pulse之前的native stage/q计算；merchant专属gain1乘实际市场吸收delta。外来正项不再乘.4/.8；fullf地点按分量拒正留负，避免正商人输入把native冷却隐藏。全局自然market gain没有变。

## 已执行原生验证

31节点/30等人口目的市场、无邻接边，真实一次t0商人+28、t1撤驻商。原版仅1/30热、Mx峰.169；pulse28+旧gain.16让B0 half=t26，但wine1200月仍仅1/30；仅merchant gain1让B0 half=t1、wine half=t9，市场峰约98.87。它是明显强增强，不是温和微调或历史校准。
forward/reverse真实源/目的、source f1 marker输出、独立location/market f门禁、native负+外来正的fullf接收、partialf不比例缩、同月max合并/下一月冻结均有聚焦验证。K5用实际服务后接受商人分量的真实node/country before，market-private arrival无伪造node+28；K4每月真实country集合保留。Compact1个长期见证与29个实际receiver的密集核验总量/first/physics/U/RNG相同。

## 完整三方实际市场效果

|实际咖啡市场|分支|私有Mx首次20|实际热人口首次≥50%|峰热人口比例|
|---|---|---|---|---:|
|London|reference2|1641-06|1644-07|93.22%|
|London|ownership_off|1640-04|1643-05|93.22%|
|London|enhanced|1576-12|1577-06|100.00%|
|Lisbon|reference2|未达|未达|21.41%|
|Lisbon|ownership_off|未达|未达|20.89%|
|Lisbon|enhanced|1577-03|1577-04|100.00%|
|Venice|reference2|1672-11|1676-02|72.73%|
|Venice|ownership_off|1693-07|1696-03|67.52%|
|Venice|enhanced|1577-09|1578-04|100.00%|

上表均是3处已核完整monthly cohort的基准与新增强每月真实state.market/owner/pop；包含f1、冷、不可达eligible人口，不把marker或单点当市场热。其它旧市场只有年度全图精度，不伪造月度首达。anchor城市首contact、整个market首contact与actual absorbed market pulse分开存；耗时不混起点。

![三方实际市场覆盖](experiments/merchant_market_activation_20261117/three_arm_market_effect.png)

增强市场half累计月数/最长连续月数：London 2093/959；Lisbon 500/450；Venice 580/502。
新增强半热持续月份总数/最长连续段在market_comparison.json，区分瞬时尖峰与持续覆盖。原35＋8＋7与原10区域口径副作用全部保留；强传播可能明显更早，不用这些分数自动替换参考2。

|全局24正式fit|参考2正常|关ownership原商人|关ownership增强商人|
|---|---:|---:|---:|
|到达|19|19|23|
|严格容差|12|9|4|
|累计2tol|15|15|6|

## 范围与可维护性

实际服务/扫描/_push成本均计入U；calendar_fifo原来就完整服务frontier且预算None，480000是记录overrun的诊断线，不是此实验新放宽。小fixture低于诊断线不代表全世界/Jomini部署预算通过。真实ledger与full结果提供成本变化。
实际三方U成本见budget_comparison.json；关回流原版peak U6980466，增强8561989，总U28179054414→29547063119（约+4.85%），两者6000月都高于480000诊断线。所有原frontier实际完整服务，未新增或放宽预算cap。
外来分量接收以batch汇总并intern证据，长期只保首次国家/欧洲真实见证；不复制百万节点长ancestry。native contact地点计数和market-scope计数分开，不把两个scope相加冒商人次数。所有源/目的facts和actual clamp分量可追溯，分量记账不是整段因果净贡献。

新run `tmp\merchant_market_full_20261117`，6000月三商品20893节点各501无mask帧；runtime `688f79275ccdf8f1b58812442704c3af7fd6c7975504055f5680b180c983b50d`，result `4bc5602010ef04044a9d6d02b9c97b697bab6510c95c3b8542bd0dc746f3213b`，source `6a6c3be33fec28b26c3dbca0d3b79d74e847aa53e2ab6f5311f7fc35e743670b`。旧基准与参考2 registry/config/raw保持。

[实验动画](http://127.0.0.1:8778/merchant_market_gain1/?autoplay=1) · [三方市场效果](http://127.0.0.1:8778/merchant_market_gain1/market_effects.html) · [完整35＋8＋7](http://127.0.0.1:8778/merchant_market_gain1/benchmarks.html) · [参考版本2](http://127.0.0.1:8778/reference_2/)。
[协议](experiments/merchant_market_activation_20261117/protocol.json)、[preflight](experiments/merchant_market_activation_20261117/preflight.json)、[市场数据](experiments/merchant_market_activation_20261117/market_comparison.json)、[完整比较](experiments/merchant_market_activation_20261117/comparison.json)、[验证](experiments/merchant_market_activation_20261117/validation.json)、[完成receipt](experiments/merchant_market_activation_20261117/completion_receipt.json)。
脚本：merchant_market_probe.py/checks.py/comparison.py/review.py；新只读merchant_market_observer.py保存真实市场月度覆盖。旧基准归档入口及接手见100。

[独立实验索引](experiments/merchant_market_activation_20261117/experiment_index.json)。
