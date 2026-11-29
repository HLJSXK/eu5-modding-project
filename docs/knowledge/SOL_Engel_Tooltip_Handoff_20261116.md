# SOL Engel tooltip — 新 session 交接（2026-11-16）

> **历史归档。** 当前运行状态与待办见[最新交接](SOL_Religion_Culture_Replan_Handoff_20261119.md)。下文记录当时的试验和判断。
> **COMBINATION TEST ROUND 6 (2026-11-17):** user reports round 5 does not stutter. Complete local/country Engel, including country goods, is now restored while the fifth-round beta-style old-goods/HUD status-only simplification stays byte-identical. All backends/caches/JTG readiness/0.9 remain. Rebuild/deploy actual packages and fully restart to test; user reports stutter returns after the combination restore; root cause unconfirmed. `docs/analysis/engel_full_ui_legacy_goods_combination_20261117/restore.py --apply` returns to round 5 (EU5 Python; seventeen-file after-hash guard). Do not use old round-5 restore or old GUI ZIPs to restore Engel, as they undo the retained simplification.

> **当前已接受合同与入口。** 本文优先于旧 UI 交接、技术计划里关于 tooltip“求解后完整市价消费估值”的历史描述；不修改底层经济曲线、固定组预算、原生需求修正或国家求解器的设计历史。

## 1. 先确认工作位置与边界

用户协作约定：**主代理负责规划和审计，具体实现、生成、测试、渲染及操作交给 `gpt-6.1-sol` 执行代理**。新 session 除非用户明确改变约定，应继续遵守；不要把交接理解为授权主代理接管具体执行。

- 实际工作树：`C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project`。
- 分支：`codex/engel-curves`；交接时 HEAD：`2ad12cbc2f3eba3c7e36ac5a1520e6b9deceafc2`（`Merge branch 'beta' into codex/engel-curves`）。本次没有 commit、merge、发布或创建新聊天。
- `C:/Users/Hades/Documents/code/eu5-modding-project` 是主检出和大型临时分析工件的所在地，不要误在那里修改本工作树的实现。
- 本轮开始前已有大量未提交 Engel/身份权重/替代组/文档改动。整理前一次 `git status --short` 为 223 项（104 tracked changes、119 untracked）；新增交接与归档会改变此计数。**不能把 HEAD 当成本轮前版本，不能 reset/clean 这些既有 dirty。**
- 精确 before/frozen 哈希与经济 AST 差分见[证据目录](../analysis/engel_tooltip_20261116/README.md)及其[清单](../analysis/engel_tooltip_20261116/manifest.json)。原始 tmp 输入、before 快照与完整存档分析仍保留，不需重新解析存档。
- 清理已完成：20 项最终小型证据和两张正常金额预览归档；34 个一次性改写脚本经 ZIP/SHA 验证后删除原副本，186 个原输入/before/counter 等工件保留。详见[清理结果](../analysis/engel_tooltip_20261116/provenance/cleanup_result.json)；ZIP 位于主检出 `tmp/tooltip-cleanup-handoff-20261116/one_time_mutator_scripts.zip`。没有清理生产文件或其他人的 dirty。
- 用户自行构建/重新部署后，当前源 metadata 日期为 `261116`；这不是本轮代理 commit 或发布。代理没有启动游戏或执行部署。

启动顺序仍是 `.eu5-base/CLAUDE.md`、`.eu5-base/AGENTS.md`，再本地 `CLAUDE.md`、`AGENTS.md`，随后两端 `BRIEF.md`；GUI 工作另读共享 GUI guide 和本地 supplement。然后使用直接 EU5 解释器执行 context builder，不能只读此交接跳过共享规则：

```powershell
Set-Location 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project'
$env:EU5_PYTHON = 'C:/Users/Hades/anaconda3/envs/eu5/python.exe'
$env:PYTHONUTF8 = '1'
& $env:EU5_PYTHON scripts/ai_context.py --task '恩格尔 tooltip 交接，继续国家商品预算显示' --files scripts/sol_engel_runtime.py scripts/sol_engel_ui.py
```

## 2. 最终接受的显示语义

### 三类预算：地点与国家均有

- 显示可支配资金 **F 的当前 Engel 三类预算**，不再为 tooltip 按地点×profile×商品回算求解后市价支出。
- 复用现有 per-pop Engel factor 和生成期类别参考成本恢复相对份额；在同一收入池内归一化，末类取非负余数，三类金额严格合计该有效池的 F。劳工、农民、士兵先保留各自类别结构再汇入 shared commoner 池，不能各领取一整份 commoner F。
- F=0、B0>0 是合法的 ready 零预算；B0=0 是未定义篮子，不伪造部族需求。总预算只汇总有效篮子的池。独立 PP 的资金/B0/y 指标不变。

### 商品：仅国家，各阶层与总计

- **直接复用经济模块已经算出的精确预算 target T**：在原 `scope:sol_sub_target_amount` 累加点，按静态 pop→estate 追加一次；国家 total 在原 `sol_sub_target_<good>` 清除前复制，不重算数量×价格或替代分配。
- 商品不是实际成交、也不是最终地点系数后的完整市价消费估值。商品合计 `allocated_sum` 与三类预算 `sum` 是两个口径；空组/未满足预算可能令商品合计低于 F，不强制二者相等。
- 只列正金额商品，按金额降序；同阶层分母相同，因此等同按预算百分比降序。**同额不承诺第二排序规则**，没有额外 tie-key。
- 每行显示图标/商品名、最大值归一化条、百分比，**百分比后显示该行现有目标金额**；金额列宽 100、百分比列宽 56、bar 宽 180，国家商品容器最小宽 526。地点没有商品列表。
- 用户明确删去：pie 上方小副标题、国家商品区第二条 allocated 小计整行、解释 note。不要在新 session 又恢复这些块。
- 生成期静态商品分配、availability-only 等近似仅做过探索；**没有成为最终实现**。现代码沿用已有真实经济 T，不能把近似误差数字当作当前显示误差。

## 3. 后端、排序与生命周期接口

| 内容 | 当前接口 |
| --- | --- |
| 三类与预算合计 | `sol_engel_<estate>_{need,daily,luxury,sum}` 及 `_display` |
| 已分配商品合计 | `sol_engel_<estate>_allocated_sum` 及 `_display`；商品 share 分母用它，不用 F |
| 保留的商品 scalar/max | `sol_engel_<estate>_good_<good>`、`sol_engel_<estate>_max_good` |
| 原生 GUI 数据 | 国家 `sol_engel_<estate>_goods_amounts` map，typed goods→金额；`sol_engel_<estate>_goods_order` persistent list |
| 预算 schema | `sol_engel_budget_v2_ready` |
| 商品/排序 schema | `sol_engel_target_goods_v2_ready` + `sol_engel_goods_order_v3_ready`；后者保存 target/goods/tier 身份，不是简单 bool |
| 静态颜色 metadata | 单一 global `sol_engel_goods_tier` 和 `sol_engel_goods_tier_schema`，target 切换时按身份重建 |

- 现有经济 refresh 完成后，`sol_engel_publish_country_targets` 构造 map/list；`ordered_key_in_variable_map` 以精确正条目计数作 `max`，回调当前 scope 是 goods，数值 script value 切回保存的国家，通过 `prev` 读 literal map key。goods 不存变量。
- 所有排序/统计写入沿原生经济流程；GUI 只读，没有 `GetScriptedGui(...).Execute`，没有每帧 N² 搜索，没有新增 pop 遍历来排序。
- v3 在所有 map/list 完成后才发布；旧 v2-only、错 target/schema 先显示 pending。UI 先选择合法列表名或从不填充的 empty-list 名，再调用 `GetList`，不靠 invisible 阻止旧非法 goods scope materialize。
- 正常 cadence 不变：人类按月、降频 AI 按年刷新经济及排序；所有国家每月 apply modifier，AI 年度 refresh 还额外 apply 一次。月度 apply-only 不触发新统计。
- 原逐地点商品缓存/max 一次性 retirement；只有旧 sentinel 存在才批量删除，未曾有旧缓存的档不空删几百字段。`clear_variable_map` 可能保留空容器，clear-country 用 has-map 外 guard、map-size>0 内 guard 判断数据，不能用“容器存在”当作非空。

主要源：`scripts/sol_engel_runtime.py`、`scripts/sol_substitution.py`、`scripts/sol_engel_ui.py`。PP/M&T/JTG 兼容生成器显式覆盖当前商品 ready getter，避免 native effect 写入的 schema 与继承的 base getter 不一致。所有生成产物只从生成器更新。

## 4. 本次验证与可复核工件

- 最后排序实现：18 runtime tests（含五目标真实生成 effect、schema 数值匹配、typed goods/owner/prev、完整正值降序、错 target、空 map 保留及重复关闭清理）、组件 5、市场作用域 9 均通过。
- 最后 UI：6 UI tests + 实际 HUD lazy-tooltip 双语 caller test 通过；金额版另有大额布局测试。离线列表顺序来自实际 effect 产出的列表，不是 mock 排序。
- `gen_sol_chain.py --target all --check` 通过，最后生产验证覆盖 167 文件无错误；知识测试 local/base 均通过。后续仅删 UI 文字/加金额列的小改做了受影响 GUI check 和 UI tests，保护的后端/value 哈希未变，不重复跑经济全套。
- 独立审计对 11,483 个既有经济定义做 before/after AST 对比并通过（仅显式排除显示 v3 invalidation）；原 target 数值不变。
- 中英最终金额版正常预览（离线 actual-effect fixture，非实机截图）：[中文](../analysis/engel_tooltip_20261116/preview/unified_engel_commoners_simp_chinese.png)、[English](../analysis/engel_tooltip_20261116/preview/unified_engel_commoners_english.png)。归档 manifest 记录最终 bytes/hash。PP/JTG GUI 与 base 的 raw BOM 协议不同，UTF-8-sig 解码后均逐字等于当前生成器，不是未提交的 hover 修复。

若后续真的修改生成源，再按需要重生并验证，不为交接文档重跑大存档或修改发布版本：

```powershell
& $env:EU5_PYTHON scripts/gen_sol_chain.py --target all --skip-version
& $env:EU5_PYTHON scripts/gen_sol_chain.py --target all --check
& $env:EU5_PYTHON scripts/validate.py --changed
```

这里的生成命令不是部署命令；新 session 不应自动运行 `build.bat`、启动游戏或 commit。

## 5. 性能：最终全世界口径，旧估计不要混用

场景是完整可解析 **1352.4.1 / EU5 1.4.7 / SOL-JTG 86 商品**存档：1395 有地且有人口国家、13542 有效陆地点、133 市场、143079 有主真实 pop 对象。五个人类为 GEO、FRA、CAS、POR、HAB；原存档实际 SOL/替代/AI 降频/四 solver 开关均开。稳态全年经济 refresh 1450 次、apply 18130 次、维护 1395 次。HUN 只用于微观检查，不能外推全世界。

| 当前源码显示增量 | 全年算术 | 全年平均每月 |
| --- | ---: | ---: |
| 精确 T 复用显示，排序前 | 3,365,481 | 280,456.75 |
| 降序排序额外 | 256,909 | 21,409.08 |
| **最终显示合计** | **3,622,390** | **301,865.83** |

排序另外为每年 1,078,890 effect nodes、542,300 condition atoms；I/O 和一次性 metadata/retirement 另表。1,390,751/year 的原生比较数只是 K log K 代理，不是 native sort 的实际比较/求键频率。不得把这些单位相加或称 CPU 百分比。

这些是 **当前源码投影，不是游戏 CPU 实测**。旧档没有当前国家 weight cache，positive target projection 明确采用未知国家权重为中性的场景；也无当前 Engel display cache，需要用同档 F 重建当前曲线。更晚正常存档存在但为未解析的二进制，没有混入本分析。3,158,014 只是被实际 helper 计数取代的设计估计；194,060/208,881 及 HUN 百分比、早期静态近似均不是当前全世界最终数。详见[排序审计](../analysis/engel_tooltip_20261116/sorting/summary.json)和[性能卡](risk_cards/sol_performance_analysis.md)。

## 6. 原生可见性事件：已恢复，但根因未证实

这是与性能场景不同的一次当前运行：日志实际只挂载 **CMF + stable**，不是 JTG。

- 2026-11-16 04:28:49 首次观察部署的 Engel GUI、HUD、经济 GUI、C effect 与 values SHA 全部等于本工作树。
- 04:30:20 日志含完整进程 startup、worker threads、Empty→SplashScreen，非仅读档/hot reload。04:33/04:34 active/mount 记录仍为 CMF+stable。
- 外层购买力面板可以打开，用户报告内层阶层 Engel tooltip 不出现。04:36 最新日志没有发现 Engel/GetList/Select_CString/item-description/create-tooltip 错误；Glorp_location_window_types.gui:362 缺可选 ConstructionManager 图标的错误也存在于更早 rotation，不能归为本次 Engel 根因。
- 04:39:52 又观察到部署时间变化，但 Engel GUI bytes/SHA 仍与工作树相同。之后**用户报告重新部署后 tooltip 恢复**。
- 透明性/hover 命中链只是排查假设。**没有落地该候选修复，没有待回滚的 hover source/test/GUI 生成改动**；不能写成“已证明加 transparent 解决”。完整取证见[运行记录](../analysis/engel_tooltip_20261116/provenance/runtime_observation.json)。

这次用户报告确认可见性恢复，不等于所有排序 API、多人 OOS、需求分配或性能已获原生验收。日志缺错误也不构成根因证明。

## 7. 下一 session：当前无必做修复，仅复现时再调查

没有尚待实施的用户 UI 请求，也没有必须继续的 runtime 修复。继续工作前读本入口、当前风险卡、归档 manifest 并核对工作树；默认保留已接受的排序、精简和金额列。唯一未定的是上述短暂 native hover 不可见的原因（不是阻塞）：**只有再次复现才继续现场取证**，先记录部署哈希、完整启动/重载时序、外层与内层具体 hover 位置及新日志，再决定是否需要 native hit-test/tooltip-lock 调查；不要凭离线 PASS 或透明性猜测直接改源。

运行时调查阶段的代理操作全部只读，无 source、部署或游戏启动；代理启动的生成/验证命令均已结束，没有遗留的代理后台生成任务。不要结束或清理用户自己的同步器/进程，不调用新聊天创建工具。
