# 参考版本2注册与领地回流单通道试验

用户明确指定当前s=.80版本为**参考版本2**。这是对已完成科学run的别名，不是Git HEAD tag或重新模拟；不推断、不创建、不覆盖参考1。

- 别名：[参考版本2](http://127.0.0.1:8778/reference_2/)，固定进入原land_s080动画。current正式基准仍为参考2全通道正常。
- 注册：[reference_2.json](experiments/reference_versions/reference_2.json)；config/profile是原bytes快照；两个metadata selector加参考标签，科学current config原SHA不变。
- run：`tmp/land080_full_20261117`，49raw/179117572逻辑B；6000月R/S/seed0，三商品20893地点各501无mask帧。
- result：`76ebf1b752ecf9a8f8339f2b274278a4f3e43e0e7b574d3ea89a4fc1f048f9ad`；source：`37bf05820e29254ffa02082a555bede30224f9c0e00e4619666d35bc2ce84404`；runtime：`f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75`。
- config SHA：`789d52a1bf782c7013aa49f0586e46c1c425eda4a80eed5286683fc0f5cfe827`，s=.8/J=.1517/disabled=[]/rollbacks=[]；world/graph/own8/profile SHA及逐文件raw manifest全部在注册中绑定。

## 新对照的关闭范围

[协议](experiments/ref2_ownership_off_20261117/protocol.json)仅把disabled_rules=[]→[ownership]。完整新run为`tmp/ref2_ownoff_20261117`，不是旧s1 ownership-off的复用。商人contact、所有权历史事实、驻商证据、market、adj、fatigue/source以及全部参数/阈值/人口分母均保留；kernel/runtime不改。原10区域monthly observer（含Egypt原holdout、Italy contact>0）与selected99实际启用。2月接线验证完成；6000月对照单独导出，不自动替代参考2/current。

## 回流在代码里做什么

它使用首都市场以外实际hot有主地人口占全国人口的fraction计算hazard，选择最大eligible节点ID作hot source见证；该节点不是最热或唯一因果源。候选阶段要求首都effective x<20；contact先执行，ownership后执行，因此实际注入前首都可能已被同月contact加热至20以上。成功后向首都提供28，不从源扣热、不直接写market_x，仍服从满疲劳正接收门禁。历史领地事实和商人使用的ownership证据都不因关闭此注入通道而消失。

参考2已有9684次Bernoulli成功后的inject调用，其中7847次正增量、1837次零增量。正增量中7570次执行前0<x<20（约96.5%），157次x=0，120次x≥20。低热补充可把首都推过门槛，不自动叫再点火；oldx0也不自动叫首次ever。120次已热调用全部有记录的前序同月contact；1837茶零增量全部落在已知开局f1 origin地点。少数零热接收前有已存月末热记录，只在证据覆盖范围称曾热后再次接收。

[详细全事件](experiments/ref2_ownership_off_20261117/reference2_ownership_events.json)、[三层分析](experiments/ref2_ownership_off_20261117/reference2_ownership_analysis.json)、[简表](experiments/ref2_ownership_off_20261117/reference2_ownership_ledger.md)。注入即时∆x不是全模型净效果；本次关通道日期差还包含market/adj/contact机会和跨商品反馈，不拆成每次事件的唯一贡献。单点first20不替代区域半人口。完整结果见后续98。
