# 市场热地点计数完整试验

2026-11-14。完成固定θ20/k=.001/H=.7的R/S/seed0、6000月试验；fit-only。没有扫参、修改target或宣称历史验收通过。

正式24项：到达21→21，严格容差3→6，累计两倍容差14→14。到达不是日期合格；当前互斥6严格/8仅2tol/7超2tol/3未达。

[本轮动画并播放](http://127.0.0.1:8778/?v=4738d6f2f4b5fdf8-market-count&autoplay=1) · [直接H=.7对照](http://127.0.0.1:8778/hot_h07/) · [完整35里程碑＋8negative＋7K表](experiments/market_hot_count/benchmarks.md) · [同版网页表](http://127.0.0.1:8778/benchmarks.html?v=4738d6f2f4b5fdf8-market-count) · [发布指针](experiments/current_published_run.json)。

**可见交付状态：用户在浏览器打开过程中按Esc中止电脑操作；queued请求不算展示成功，尚未完成用户可见画面确认，已停止全部UI控制。** 动画/表与数据HTTP200且hash匹配，链接可供用户自行打开；不声称已完成可见确认。

## 前后变化与边界

|目标|H=.7父版|计数版|计数版判定|
|---|---|---|---|
|coffee_4|1596-10|1573-07|容差内|
|tea_3|1653-02|1577-03|超2tol|
|tea_4|1657-08|1700-03|容差内|
|tea_5|1618-10|1689-02|容差内|
|tea_8|1694-07|1615-09|超2tol|
|tea_9|1698-10|1684-04|容差内|

接触x>0与风尚x≥20出现分化：俄国/英国茶接触显著提前，风尚日期更接近目标。接触判定对任何正强度敏感，新增冷点微量输入可影响它；本轮没有逐目标通道反事实，不能据此指定上述日期变化的唯一来源。

这是计数替代旧均值、允许原队列冷点接收、正市场输入subdelta写回、停旧market wake的组合试验，不把结果完全归因于计数公式。其他配置保持H=.7；没有传统、疲劳恢复、事件缓存或实机实现。

未达：coffee_7, tea_11, tobacco_9。完整表中holdout/输入/辅助项分别保留原评分边界；未评分不等于通过。

## 负约束与条件benchmark

- coffee_europe_before_1500：本轮未见违规；首次—→—。
- coffee_east_asia_before_1650：违规；首次1578-09→1587-01。
- tea_stage3_anatolia_region：违规；首次1645-07→1654-06。
- tea_stage3_france_region：本轮未见违规；首次—→—。
- tea_stage3_italy_region：本轮未见违规；首次—→—。
- european_tea_without_contact：本轮未见违规；首次—→—。
- tobacco_outside_america_before_possession：本轮未见违规；首次—→—。
- muslim_wine_and_coffee：无违规，但结构不可有效检验；首次—→—。

|K|本轮通过/失败/未判|父版通过/失败/未判|状态|
|---|---|---|---|
|K1|0/6/0|0/6/0|失败|
|K2|0/9/1642|0/11/1629|失败|
|K3|0/0/0|0/0/0|禁用/未实现|
|K4|0/0/8|0/0/8|未形成有效判定|
|K5|13/54/2|15/54/3|失败|
|K6|0/0/0|0/0/0|未形成有效判定|
|K7|0/0/1|0/0/1|未形成有效判定|

未形成有效判定不是通过。仍只有单R世界/单种子试验，未完成完整验收矩阵。

## 计数输入诊断

以下来自同run逐月observer。cold为服务前x<1；次数不是唯一地点数。offered是亲和/政策/B之后、饱和/eps之前的服务输入，不是净增长。计数仍是绝对地点数，不除人口/市场大小；没有新增全市场push。

|商品|最大单市N|对应基础I|正输入服务次数|其中x<1|最大实际offered/次|
|---|---|---|---|---|---|
|coffee|310|0.31|19096780|11243470|0.62|
|tea|310|0.31|8605397|5546356|0.4065|
|tobacco|336|0.336|7294419|2620795|0.4368|

[逐月/逐市场机器诊断](../../../tmp/obsession_market_count_full_20261114_retry1/market_count_diagnostics.json)及[comparison](experiments/market_hot_count/comparison.json)保留来源。

本轮1843.95秒、U=26,624,103,523；父版705.22秒、U=18,788,878,184。轨迹、队列、observer及额外全图计数成本不同，未做隔离性能实验，不能推出Jomini效率。

## 执行、归档与恢复

首轮完整物理结果已保存，但观察器的NumPy int64统计在导出时失败，缺annual/region/yemen/completed。原失败run、source/manifest/result及错误日志完整保留，没有拼造completed。修复只涉及observer：统一NumPy scalar/array序列化、cold计数显式int、先导出核心数组。

修后普通开局2月整链及显式热供体7348＋原队列冷点夹具均通过；三商品annual/region/yemen/diagnostics/completed可读回，原51项物理测试SHA继续匹配，新增2项导出测试通过。随后从同H=.7保存输入在独立retry目录重新跑满6000月。重试所有科学字段与首轮保存result精确相同；仅elapsed/cache_file/code_snapshot/identity元数据未纳入数值比较。

- 完整run：`tmp/obsession_market_count_full_20261114_retry1`；直接对照：`tmp/obsession_coffee_hot_duration_full_20261113`。
- runtime：`8c2165b6dff3d6b26de10c810fffa0a886ce2f4bff2da89506da307f704ceeb8`。
- result SHA：`4738d6f2f4b5fdf8c01eae22c08d1766a5cbb5ec790b9c53b976be87b53b4b57`。
- source_bundle SHA：`f6abad5024ff1e5f9c652927357404d757bf7b6e50c8d2a73fd94da33567ce88`。

[完整验证](experiments/market_hot_count/full_validation.json)绑定独立full_protocol_retry1、配置、源码、图/世界、原51测试和导出修复。三商品各501帧、全地点可见、owner精确相同、固定习俗不变；旧H=.7数据和完整表已独立保留。observer原始CRLF字节另存sidecar并与原SHA逐项核对，未改科学归档。

## 后续判断

本轮改善部分风尚日期，但覆盖缺项和negative/K失败仍在。下一步优先解释微量接触与成熟风尚的时序差异，以及Italy同期覆盖、北欧茶和Guinea烟草各自瓶颈；不自动扫k或改变冻结目标。每次full继续交可见动画＋完整50表。
