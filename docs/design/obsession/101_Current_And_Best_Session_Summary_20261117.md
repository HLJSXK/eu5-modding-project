# 本会话总总结：只留当前实验与最佳参考2

2026-11-17。用户明确要求总总结、保留当前与最佳、清理并进入新session。本轮current指**最新商人市场强增强**，best指用户已认可的**参考版本2**；不是重新按分数自动择优。101总结全程，102是新session首读接手，覆盖100及所有更早current表述。

## 最终两版本

|角色|实际科学run|核心配置|24正式到达/严格/累计2tol|保留raw|
|---|---|---|---|---|
|当前实验|tmp/merchant_market_full_20261117|s=.8/J=.1517/ownership off/pulse28/wake/gain1，native gain.16|23/4/6|55文件182,959,565逻辑B|
|最佳保留：参考2|tmp/land080_full_20261117|s=.8/J=.1517，正常商人/领地回流|19/12/15|49文件179,117,572逻辑B|

两个run均真正6000月、R/S/seed0、三商品20893地点各501无mask年度帧，合104原raw/362,077,137B全部原SHA/bytes保留。[保护清单](cleanup_current_best_20261117/protected_raw104.json)。current独立config SHA `a3f6b50acda748e7cb27e2567984fdc043f9b357d1cb6f14ef71ca4af7eb288b`，runtime `688f79275ccdf8f1b58812442704c3af7fd6c7975504055f5680b180c983b50d`，result `4bc5602010ef04044a9d6d02b9c97b697bab6510c95c3b8542bd0dc746f3213b`，source `6a6c3be33fec28b26c3dbca0d3b79d74e847aa53e2ab6f5311f7fc35e743670b`。best config固定快照SHA `789d52a1bf782c7013aa49f0586e46c1c425eda4a80eed5286683fc0f5cfe827`，runtime `f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75`，result `76ebf1b752ecf9a8f8339f2b274278a4f3e43e0e7b574d3ea89a4fc1f048f9ad`，source `37bf05820e29254ffa02082a555bede30224f9c0e00e4619666d35bc2ce84404`。参考2registry SHA4b2e0fc42213e69f48ea109420dece47172ccddd2b2d4c0597e671e6a80c63c3，未修改。

## 整个会话的科学结论

1. **真正减速与陆路表校准。**原s1至s.1确实把原生地点/市场/邻接/源驱动一起伸展约10倍，但完整世界过慢。用户随后明确以陆路表找合理速度；按实际源1446-12后的传播时长估计s约.76–.86，试s=.8并完成6000。汉1506-01、埃1522-09、波1567-03、Austria1695-09、北德1702-10进原窗；Levant1559-03晚9.17年出上界、Balkan1618-12仍晚，Italy/France未解。没有把绝对年份乘比例，没有拿英/葡/低地/印度拟合陆路。
2. **参考2与领地回流。**用户认可s.8正常模型，固定为参考版本2。回流是跨市场给首都+28的hazard补充，读首都市场外全国hot有主人口fraction；source最大eligible ID只是见证，不是最热/唯一因。候选在contact前要求cap<20，所以执行时可已被同月contact加热。参考2有9684次Bernoulli成功后inject，7847正增量；约96.5%正输入执行前0<x<20，oldx0不自动首次ever。原Vienna←Bruges1555链属于旧s1，参考2实际1665来自cuhea见证。独立关回流的s.8完整试验使Egypt晚45年、Persia10、Balkan15.83、Austria18.08、NG23.58、Italy接触32，Hedjaz/Levant仅2/9月；没有新增区域未达。此旧诊断raw现在退役，只留结论/身份/图与源，不假称完整可重现。
3. **商人市场冷起瓶颈。**原商人不等无效：London/Venice最终市场能热，但原off基准首商人后56.7/130.9年才Mx20；Lisbon185次实际正contact仍Mx峰2.198，未半热。单点+28不足以快速形成足量持续hot地点N驱动市场；只有原frontier接收也延缓覆盖。原始三方图/数字/年度缓存保留，旧baseline月度首次仅对已核完整cohort的三市成立，其他只年度不冒月度日期。
4. **当前强增强有效但过强。**真实商人成功→实际target market次月max28脉冲，实际吸收后一次FIFO唤醒，专属gain1；native gain.16、s.8/J及旧历史事实/概率/地点+28不改。原生一次contact无邻接场景B0次月半热、wine9月；full中London/Lisbon/Venice峰热人口100%，half1577-06/1577-04/1578-04，最长连续959/450/502月。但全表23到达只4严格/6累计2tol，多个大陆区提前逾百年。它作为用户要留的**当前实验**，不称最佳/校准成品。状态反馈使新merchant机会与路径变动，不能把日期差拆成某次事件独占因果。

## 保留与删除

主审逐literal审计批准两批，实际删除54个非重叠顶层目标、1074普通文件、1,281,128,061逻辑B，另只unlink4个reparse条目，0失败。这是逻辑文件量，不宣称净磁盘释放。没有递归跟随junction、没有ACL/Git变更；原.eu5-base与两个tmp输入junction不碰，GUI/save/其它mod不在范围。

已退役原s1/旧ownership-off/s.1/新ref2-off/筛选raw、验证temp、重复replay stage和4旧动态包；原source/protocol/hash来历与必要简短数字/图/研究仍在。旧5run留下明确非full的identity摘要与按SHA去重source-only库，不恢复伪run。原测试control/goldens、新旧config小fixture、current native6NPZ证据与source-only baseline_runtime、best归档包都保留。12个非生产wrapper CLI明确退休；保留source_bundle里的physical/observer生产源码逐SHA不变。旧--merchant-protocol的已删父仅历史，当前维护从自身own8读取，不追父标签。

[主计划/收据](cleanup_current_best_20261117/deletion_receipt.json)、[验证temp计划/收据](cleanup_current_best_20261117/validation_temp_deletion_receipt.json)、[退役identity](cleanup_current_best_20261117/retired_science_index.json)、[test迁移22项/3checks](cleanup_current_best_20261117/test_migration/receipt.json)。首轮验证器Split-Path参数集错误发生在任何unlink/delete之前，0删除，修正后同批准计划成功，不双计；末尾selector receipt辅助函数错误也不触发模拟重跑，before记录已重建。

## 清理后真实维护与界面

父raw不存在后只各执行一次fresh2月：current --current实际10NPZ/210字段NaN/12初帧/own8+graph/R_base+source精确；best归档f5cd实际验证其不读旧off raw/protocol，25独立绑定源、NPZ/NaN/12初帧/flags[]/own8均通过。两验证temp再经明确2literal审计删除，永久receipt保留，此后不再生成prefix循环。

[当前维护receipt](cleanup_current_best_20261117/postdelete_current_validation.json)、[最佳维护receipt](cleanup_current_best_20261117/postdelete_best_validation.json)、[最终闭合](cleanup_current_best_20261117/final_validation.json)。root两入口并默认[当前实验](http://127.0.0.1:8778/merchant_market_gain1/)，[最佳参考2](http://127.0.0.1:8778/reference_2/)别名固定。旧三方基准动态包已退役，必要曲线/数据摘要留在当前market_effects页，不伪造旧完整run。

下一步只等待用户任务；不自动调参、复活旧raw或继续清理。新session由主代理创建，首轮只读核102/selector/身份/服务然后等待用户。
