# JTG数量校准与兼容证据（2026-11-09）

历史数量/兼容审计记录，不是当前替代算法入口。当前算法见[预算契约](SOL_Substitution_Base_Price_Budget_20261111.md)。JTG将30个直接需求商品加入原56商品/20组；12个无需求商品不新增需求，奴隶和无订阅部落保持零需求。

## Quantity and budget contract

Only the approved 11 cells change. All previous positive quantities remain unchanged; these additions bypass legacy historical scaling. The permanent provenance fixture scripts/fixtures/jtg_quantities_before_grouping_20261109.json records the task-start working-tree quantities, rather than git HEAD. The temporary full snapshot and 243-file default-target hashes are in tmp/jtg-substitution-baseline/.

Nominal default-price budget, before substitution (population-unit convention inherited from generated rows):

| Stratum | JTG before | JTG after | Combined before | Combined after | Increase |
|---|---:|---:|---:|---:|---:|
| nobles | 7.36 | 7.36 | 18.62776 | 18.62776 | 0 |
| clergy | 0.867 | 0.96942 | 2.180905 | 2.283325 | 0.10242 |
| burghers | 0.9187 | 0.9187 | 2.339025 | 2.339025 | 0 |
| laborers | 0.0015 | 0.003105 | 0.022985 | 0.02459 | 0.001605 |
| peasants | 0.00564 | 0.00585 | 0.02372 | 0.02393 | 0.00021 |
| soldiers | 0.0023 | 0.00362 | 0.033705 | 0.035025 | 0.00132 |
| tribesmen | 0 | 0 | 0 | 0 | 0 |

Slaves: zero before and after. Budget increases arise only from the 11 approved added quantity cells.

## 独立兼容验证与限制

历史审计覆盖86个最终auto modifier/script value、组映射、数量增量、重复刷新、缺货、外部修正、关闭重开、两国共享市场和多市场聚合；profile schema缺失只在既有world-refresh入口修复。原测试对world-refresh边界作stub，不等于引擎全局刷新验证。永久数量来源fixture与生成器/兼容测试保留，不以临时截图代替可复现输入。

2026-11-09记录：19项JTG、2项外部需求、17项validator回归通过；最终兼容生成审计16项输出、42/30/12来源商品通过；changed-source验证18文件无错误警告。243个默认目标文件的任务前后hash一致是当次隔离审计，不是永久不变量。宽表UI已知6失败1错误，不能写为整体通过；后续预算替代验证见预算契约，旧测试数不冒充当前重跑。

## UI独立证据

本地化组合使用上游`<good>_name`短标签回退、嵌套引用和完整hover key，保留原mod标题/统计所有权；不把英文名称硬编码进中文商品名。五个短标签chip使用`elide=right`、最低字号11；原版证据为`.eu5-base/reference_game_files/game/main_menu/gui/shared/labels.gui:8,15`。离线renderer不实现elision，既不能据此证明引擎失败，也不能声称实机截断已验收。临时翻译overlay仅证明chip翻译组合，不证明整个商品标题已翻译。四列布局、最多每行六商品和统一卡高由现有UI测试保留；旧逐轮截图/中间结果可从git历史追溯。

2026-11-13：参考库 `3785316314/in_game/common/goods/just_stone_goods.txt:79-87` 当前键为 `gunflint`，无 demand_add；用户确认同步排除商品审计名单（替代旧flint），并验证包括奴隶在内的零人口需求。恩格尔五目标生成及金额测试覆盖当前JTG配置。
