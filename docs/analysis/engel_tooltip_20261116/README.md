# 恩格尔 tooltip 最终证据（2026-11-16）

当前实现保留地点/国家三类资金预算，商品明细仅国家各阶层及总计，直接复用已有分配 target。正预算商品按金额降序排列，同额无第二顺序承诺；百分比后显示原缓存金额。没有恢复用户删除的副标题、小计和说明。

最终显式算术：排序前直接复用为 **3,365,481 / 世界年**，排序后 **3,622,390 / 年**，排序增量 **256,909 / 年**。计数来自完整 1352.4.1、EU5 1.4.7、SOL-JTG 86 商品/546 profiles、1,395 国及实际 1,450 次年度经济刷新。这是当前源码和存档输入投影，不是 CPU 耗时；旧存档缺当前国家 weight cache，数值投影声明采用中性权重。原生比较只是 n log n 数量级代理，GUI 按需求值未当成零成本。

## 证据入口

- [排序最终汇总](sorting/summary.json)、[经济 AST 等价](sorting/economic_ast_equivalence.json)、[五目标 schema](sorting/five_target_sort_contracts.json)、[严格作用域/生命周期](sorting/strict_semantics_probes.json)。
- [排序前阶段基线](direct_reuse/summary.json)：不是当前排序后指标。
- [正常金额中文预览](preview/unified_engel_commoners_simp_chinese.png)、[英文预览](preview/unified_engel_commoners_english.png)、[预览 manifest](preview/final_preview_manifest.json)。离线图不是五目标原生验收截图。
- [原生观察](provenance/runtime_observation.json)：用户重部署后恢复显示；没有落地透明性/命中修复，根因未证。当前原生 session CMF+stable，与性能输入的 JTG 存档分开。
- [文件索引、原始路径和 SHA256](manifest.json)。预览 manifest 保留 BOM 对账前历史 hash 并记录当前 raw hash，PP/JTG 仅 BOM 差异、规范化文本不变。

## 原始材料与清理边界

主 workspace tmp 的计数器、完整逐国报告、before、pickle、向量和原图保留原路径；90MB pickle、原 save、中间图片未复制入仓库。未提交 worktree 复现边界保留。

34 个已完成一次性修改器仅在压缩归档和逐项 SHA256 验证后依批准清单删除原脚本。归档为主 workspace tmp/tooltip-cleanup-handoff-20261116/one_time_mutator_scripts.zip，历史修改器不可再执行。未删除审计器、计数器、before 或输入。
