# SOL 固定参考预算与市场价组内分配

> **历史设计与验证记录。** 当前运行链、原生修正权威与 UI 状态见[最新交接](../knowledge/SOL_Religion_Culture_Replan_Handoff_20261119.md)。

更新：2026-11-14。当时的固定预算/权重权威见[需求预算契约](SOL_Demand_Budgets_20261114.md)，当时的恩格尔前端见[实施说明](SOL_Engel_Curves_Implementation_Plan_20261111.md)。本文件保留旧入口和历史来源，不能用下方历史E预算恢复现行实现。

## 当时的数学与数据契约

完整订阅组G采用固定成员分摊alpha=1/该商品所属已订阅组数。q是目标最终发射数量，p0是生成期固定参考价格，p是当前市场价，w是价格偏好，D是商品国家修正与diet向量组成的非负相对权重，f是人口对应的恩格尔类别倍率。

```
b_hg = alpha_hg * q_g * p0_g
B_h  = sum_G(b_hg)
W_h  = sum_supported(alpha_hg * q_g * w_g * D_g * max(p_g,0))
q'_hg = alpha_hg * q_g * w_g * D_g * B_h / W_h * f
```

在正分母分支且忽略舍入时，组内模型支出sum(q'_hg*p_g)=f*B_h。B和B0不受价格、供应、goods bonuses或文化宗教非零偏好改变。当前价只影响分母及支出核算。旧E不再扩大预算；旧global需求探测不再是预算输入。跨组贡献相加，固定alpha不随缺货改变。

两商品q=p0=1，市场价4/1、价格权重0.25/1且D=f=1：B=2，W=2，输出0.25/1，支出2。商品修正只改变D，即组内分配，不改变B。

## 缺货、缓存与聚合

完整组保留预算；部分缺货在剩余正权重商品内分配。无供给、全零权重或无正成本分母时输出零，未落实的f*B按组和总额记入unmet账本，不跨组转移。生成期固化quantity slices、group budgets、参考成本和16段类别系数；运行时只读需要的价格/权重，按用户2026-11-18批准的地点dominant文化/宗教近似，以num_pop_type聚合为market/stratum/active profile后分配，不扫描个体POP。缓存按既有原生调度重建和清理，不新增GUI经济写入或假设的load hook。

国家各商品target与eligible基准均按所在市场实际价格计价，得到统一国家商品倍率；地点单位支出和最终恩格尔UI采用一致的禁忌/合并需求口径。之后既有四阶层国家求解与共同地点倍率仍产生聚合近似误差。用户不要求逐pop或逐profile精确消费兑现；四阶层支出残差和逐商品合并误差可报告，不得把组内恒等式说成最终每阶层、每地点或实际成交守恒。

前端保留最终需求金额、金额先加总后占比、shared-commoner池及真实tooltip挂接。它展示模型需求而非成交消费，不把需求图表当作个体交付验收。

## 验证与性能记录的适用范围

独立预算oracle、五目标真实生成effects、随机重叠、多市场、缺货/零权重、清理和Decimal截断敏感度测试仍是验证入口；历史测试数量不得当作本次合并已通过。Decimal模型不是引擎定点承诺；原生跨层零优先级、需求刷新与多人同步仍需实机。

性能只按地点级基础计算、国家求解器、替代组计算三类报告。保留docs/analysis/hun_engel_cost_20261111、market_budget_cost_20261114、fixed_group_budget_20261114的输入/源码hash/历史结构计数；其市场价B0和动态E预算阶段已被替代，不引用旧百分比代表合并后性能。当前代码需要另以同一实际存档重算，结构节点不等于CPU计时。

## 下方历史记录的范围

下方全部保留为历史证据。其中E+size、动态外部需求预算、运行时default_price构造预算、未实现恩格尔等表述均不再是当前契约。原生修正加法实测只解释旧引擎路径，不授权恢复该旧预算机制。

## 历史背景（2026-11-11）

旧实现按基础价构造B和W，因而守恒的是基础价金额；2026-11-14起改为上面的市场价分母。以下保留历史性能与原生证据，不将旧测试数量视为本次验收。

## 性能、后续恩格尔与验证

替代组结构复杂度为 `O(P(L+M)+M(R+G+U))`（P人口类型、L地点、M市场、R订阅成员边、G商品、U有效人口商品）。不新增逐地点商品循环。历史旧A到预算核心表达式差额每市场为+4R乘、+(R-U)除、-R加；R291/U246时+1164乘/+45除/-291加，仅为数学计数，不是完整effect数/CPU计时。当前HUN及后续恩格尔结构节点模型见[可复现报告](../analysis/hun_engel_cost_20261111/README.md)；它的拟议恩格尔增量与上述旧A迁移增量是不同问题。

后续[F/B0与三类16段连续线性设计](SOL_Engel_Curves_Implementation_Plan_20261111.md)尚未实现；曲线作用于组预算/目标金额贡献，不能恢复旧A/Z或在组内共同权重归一化时抵消。三类性能口径与实际存档证据要求见[风险卡](../knowledge/risk_cards/sol_performance_analysis.md)。

预算替代相关离线回归104项通过，五目标生成check及build-all成功（1191ca8，部署版本261111）。附加UI基线6失败1错误与干净基线一致，不属于本次数学替代新增问题；不能称整套UI测试通过。Decimal五位逐运算ROUND_DOWN模拟最大响应误差1.8351e-5，全1误差约1e-5，只说明离线模型下近似中性，不是引擎定点/多人/实际需求验收。

复现生成需设置 `PYTHONUTF8=1`、EU5_PYTHON与 `SOL_PP_ROOT=<PP参考mod目录>`；`gen_sol_chain.py --target all --skip-version`用于非发布重生成，`--target all --check`核对输出。回归入口为`test_sol_substitution.py`、`test_sol_substitution_budget.py`、`test_sol_substitution_performance.py`、`test_sol_*compat.py`、`test_sol_slave_demand.py`、`test_sol_living_standard.py`、`test_sol_economy_cadence.py`；历史验证不冒充每次文档修改后的重新构建。

## 缓存、整组篮子与历史证据

国家auto modifier只读已缓存且非零的 `sol_sub_size_<good>`；不在scale中读人口、市场、价格或聚合modifier。求解前刷新国家商品结果，地点支出使用 `effective=E+size` 一次；零size在支出/统计读取后移除。按市场/人口的七类单位支出缓存必须隔离国家owner。人类/普通AI月度、降频AI各自周年更新；新局post-lobby初始化，普通读档复用缓存至既有刷新，设置回调沿既有路径刷新/清理。不能沿用旧记录中“读档立即全局刷新”的说法。

`pop_group_baskets.csv`订阅完整组；生成器要求订阅成员有正的可发射校准数量、订阅并集之外无需求。2026-10-22补齐篮子的计划和旧数量表已完成历史使命；当前数量以目标CSV和五目标生成结果为准，不把旧表再次覆盖回源码。JTG独立11格数量与兼容证据见[JTG记录](SOL_JTG_Substitution_Implementation_20261109.md)。

2026-10-10，游戏1.4，HUN/Buda贵族需求明细实测：同类 `global_<good>_pop_demand`来源相加（豆类+0.5/+0.5为x2；糖+0.25/-0.75为x0.5）；商品+0.5、全局+0.5、地点+1为小麦x4.5；鱼-1.5从需求列表消失。需求tooltip立即更新，市场实际需求刷新慢且不规则。因此外部offset e下自有delta须为 `(1+e)*(M-1)`，不能直接M-1。时代goods_demand实际生效方式仍未由该测试解释；不能将此旧实测推广为所有引擎阶段证明。

历史v1.1源码 `9670e141`：`src/stable/in_game/common/script_values/SOL_goods_demand_values.txt:679`、`src/stable/in_game/common/goods_demand/z_SOL_pop_demand.txt:10`。11个重叠商品相加两组倍率再除2，随后引擎乘人口类型商品基线；那是倍率平均，不能称守恒数量/金额。此事实只作旧机制解释，不作为现预算实现要求。旧完整方案/审计原文可从git历史追溯。

最终验证（2026-11-14）：五目标生成一致性检查通过；29个变更模组文件静态验证无错误。生成缩进规范化前后五目标AST哈希一致。尚未部署或做本次改动的实机验收。
