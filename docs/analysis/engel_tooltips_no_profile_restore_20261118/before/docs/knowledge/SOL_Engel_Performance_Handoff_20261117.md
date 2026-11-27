# SOL Engel 性能排查交接（2026-11-17，最新入口）

> **2026-11-18 最新用户授权诊断：整个新增身份profile系统停用，仅保留地点资金池Engel查表预算倍率，交给本地beta Algorithm A替代链。** 已恢复beta T/B／六槽／unit-spending缓存与native外部需求读法，所有本mod identity/weight覆盖生成为空壳，旧profile存档数据惰性留存且无人读取。R9/R10保持；未部署、启动游戏或提交，待按通常部署流程完整重启后一月profile。不得运行下文旧restore。说明与验证见[本轮工件](../analysis/beta_engel_no_identity_20261118/README.md)；后文均为排查历史。

> **当前 R10（2026-11-18，等待用户实机）：仅隔离PP动态显示消费者，所有PP后台计算保持。** R9用户仍卡，本轮保留R9停Engel统计＋R8双级Engel无UI及R5旧商品简化。暂去地点/国家外层购买力六行表、HUD第2购买力区及专属tooltip、购买力地图动态着色/数字；地图入口保留，明确静态提示“临时对照：购买力显示停用”。SOL/YoY、商品六槽、排名、其他三地图及所有经济/profile/factor/T/E/solver/资金生命周期不变。是减少内容对照，非同控件固定样本；不宣称停PP生产或修复性能。未部署/启动游戏/提交。[R10说明及保护恢复](../analysis/pp_ui_consumers_isolation_r10_20261118/README.md)，[验证](../analysis/pp_ui_consumers_isolation_r10_20261118/verification.json)。下方R9及更早段为历史状态。

> **2026-11-18 实机反馈更新：R9仍然卡顿。** 这是停用Engel专属后台显示统计后的用户结果；恢复到R9也必须保留本反馈。R5原“不卡”已被用户纠正，R8复测仍卡；不能据此认定某显示模块是唯一原因。

> **当前 R9（2026-11-18，等待用户实机）：在R8双级Engel UI全去＋R5有效旧商品显示基础上，暂时停止无消费者的Engel后台预算统计／商品排序。** PP准备/聚合/显示、经济Engel class factors、diet/profile、T/E及E/B组件、六槽筛选、solver和funds_prepared清理保留；6个Engel专属ready/schema在原刷新内失效，旧显示缓存不标为新数据，无新增世界清理。用户已纠正原R5不卡记录，R8仍卡；R9未测，不宣称原因或修复。未部署/启动游戏/提交。[R9说明及恢复到本轮前R8](../analysis/engel_display_stats_isolation_r9_20261118/README.md)，[等价证据](../analysis/engel_display_stats_isolation_r9_20261118/equivalence.json)。下方R8/R7/R6为历史记录，以本段当前状态及20261118反馈纠错为准。

> **2026-11-18 用户纠正（最高优先级）：回到 R5 的 R8 复测仍卡，用户明确原先“R5不卡”记录错了。** 不再把R5当不卡对照，也不再据R5/R6推断Engel恢复是充分原因。下方历史R5不卡／R8待测文字保留原记录，但已被本条纠正；当前代码仍R8双级Engel全去＋R5旧商品beta显示链，后台继续运行。此前beta不卡仅为用户定性反馈，同存档/playset/日期/速度未独立核实。本轮仅比较实际dirty/untracked与本地beta（仍6e8897f3…），未改源码/生成/部署/启动/提交。[20261118差异报告](../analysis/r5_beta_performance_comparison_20261118/README.md)及[evidence](../analysis/r5_beta_performance_comparison_20261118/evidence.json)；建议实验未实施。

> **当前 R8（2026-11-17，等待用户实机）：双级 Engel 全部移除，回到 R5 的有效 UI 输出。** 用户反馈 R7 移除国家后仍卡；本轮再移除地点24处挂接及24个定义，国家保持移除。外层地点／国家购买力、Estate提示、R5 combined T/B status-only商品显示、六槽及后台T/E选择、全部经济／缓存不变。15个R5 GUI快照与R5原manifest全部SHA256匹配；原R5不卡反馈仍保留，不将用户疑问写成当时测错。R8尚未部署、启动游戏或提交，性能未知。[R8工件及恢复到R7](../analysis/engel_all_tooltips_r8_return_r5_20261117/README.md)。下方R7/R6段落为历史状态，以本段为当前入口。

> **当前 R7（2026-11-17，等待用户实机）：临时移除国家 Engel 全部挂接与定义（含国家商品区），完整地点 Engel＋R5 旧商品 beta 显示简化继续保留。** 外层国家购买力、HUD、原 Estate tooltip 和全部后台经济／缓存不变；本轮未部署、启动游戏或提交。新工件与恢复入口：[R7 README](../analysis/engel_country_only_isolation_r7_20261117/README.md)。R6 是本轮精确恢复基线，历史 R5 不卡／R6 又卡反馈仍有效；R7 性能结果未知。固定同规模样本对照仍未实施。下文 R6 当前代码／启动模板为此前记录，以本段 R7 当前状态优先，不要执行旧恢复。

> **此前 R6：完整地点／国家 Engel（含国家商品列表）＋第五轮旧商品 UI 简化。用户反馈：R5 不卡，R6 又卡。根因未定。** 下一步固定样本对照只被提出，尚未实施，也没有具体实施方案确认。新 session 先接收上下文，不自动改代码、恢复、构建、部署或提交。

## 1. 工作位置与协作边界

- 用户约定：**主 agent 只规划／审计；所有具体实现、调查、生成、测试、渲染和操作由 `gpt-6.1-sol` 执行 agent 完成。** 新 session 延续此分工，不把交接当作主 agent 接管执行的授权。
- 工作树：`C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project`；分支 `codex/engel-curves`。不要误改主检出 `C:/Users/Hades/Documents/code/eu5-modding-project`。
- HEAD：`a5760570ca0ed1bc24b4a86c6b8cf0bde2f6fa8d`，已 merge 本地 beta `6e8897f3a409c2bf64fb73839f26b1fcc6d85a14`。这是本次已核对的本地 beta，不声称远端此后没有变化。
- 有大量 dirty／untracked（写交接前 short status 241 项；之后会变化），包含整个 Engel／身份偏好／缓存实现及诊断工件。**HEAD 不是当前代码，不能 reset/clean；不能只用 beta..HEAD diff 漏掉工作树和未跟踪源。**
- 自给农业 stable/JTG `NLocation.SUBSISTENCE_AGRICULTURE = 0.9` 已改、未提交；standalone 不启用，PP/M&T 注释覆盖保留。没有额外 commit/push/deploy 授权，不启动游戏或清理用户进程。

## 2. 当前代码必须保留什么

- `gen_sol_ls_gui.py`、`sol_engel_ui.py` 已从验证过的完整 UI 源恢复并重新生成：每包 local/country 各 6 types，24/42 处挂接，国家商品 datamodel／列表／bar／份额／金额完整。
- **第五轮简化仍保留**：`sol_goods_ui.py::_good_cell` 的箭头／hover 使用 beta 的 combined 缓存与 status-only guard；不显示 E/B、T/E 分解 hover，不重复调用 per-good components_ready。four-section `discounted_goods_row` 移除了唯一新增的全局 components-ready guard；六个图标槽仍在。
- 这是明确的临时显示口径：箭头为 combined **T/B**，但六槽后端选择仍按 **T/E**。后台 E/B、T/E 数值及未使用的 component localization/getters 没删。
- 原经济／Engel factor／身份 profile／global market map／预算与商品统计／排序／显示缓存全部继续运行；PP、share、bar、cursor 数值仍预缓存。旧商品简化没有回滚任何经济优化。
- JTG 漏打包 UI-ready getter 的 bug 已修且**用户实机确认购买力恢复**：JTG producer 393609861 曾继承 base getter 517559921。现在 `_new_substitution_blocks` 显式保留/REPLACE 三个 target-ready helpers。不得再次仅测 unfiltered render_values 或 goods-ready 而漏测实际 base+compat 组合。
- 零篮子／零资金、shared-commoner 池、预算 F 与 allocated_sum 分母区别、正商品排序、target/schema/旧档及关闭清理合同仍适用，详见[预算合同](SOL_Engel_Tooltip_Handoff_20261116.md)与[风险卡](risk_cards/sol_engel_frontend.md)。禁止 GUI Execute／GUI 生命周期写缓存；既有联机 OOS 约束不变。

## 3. 用户实机反馈时间链

| 阶段 | UI 状态 | 用户反馈 |
|---|---|---|
| 初始 | 完整新 UI | 卡；此前描述为普通政治地图、无 tooltip 也卡，暂停不卡 |
| 缓存化 | 显示运算移入原同步刷新 | 曾说改善，随即发现购买力消失；不能据此验收性能 |
| JTG getter 修复 | 购买力显示恢复 | 确认显示修复；之后仍说卡，撤回“缓存解决本次卡顿” |
| R1 | 去 local Engel，country 留 | 仍卡；之后恢复 local |
| R2 | local 完整，country 仅饼图／三类预算／总额，无商品区 | 仍卡 |
| R3 | local 完整，country Engel 全去 | 仍卡 |
| R4 | 两级 Engel 全去；原旧商品 UI 新增 guard/分解仍在 | 仍卡 |
| R5 | 两级仍全去；旧商品格改回 beta 读法，HUD 新 guard 去掉 | **不卡了** |
| R6（当前） | R5 简化保留，完整 Engel 恢复（含国家商品区） | **又卡了** |

用户说“当前 beta 无 Engel 不卡”是对照观察。未独立完整量化每次测试条件、FPS/ms、widget 求值频次或性能归因。上述结果支持继续拆分 UI 求值／布局／重建成本，**不证明一个唯一函数，也不证明之前被移除的模块零成本**。用户的 tooltip 求值经验作为工程风险约束保留；原生 `_script_values.info:13–14` 只直接证明公式每次求值重新计算，不提供本场景每 widget 的帧调用测量。

## 4. 下一步讨论优先级（未实施）

用户质疑“就绪检查能有多重啊”后，主审已明确：**单次就绪检查轻量、脚本内无循环；共同 guard 只是候选，不能当作主要根因。**

更有辨别力的下一步提议是：保留完整控件数量、布局、viewport 与内容规模，将动态数值／就绪条件／列表换成固定样本，对比求值与布局／datamodel 重建，再逐项恢复动态绑定。

- 样本要取实际测试场景，保持原有行数、顺序、图标／名称规模、金额文本规模和控件数量。不能用几行 demo 取代大列表，不能靠隐藏／缺失内容“提速”。
- 每步只改一个可审因素，保持后台和有效旧商品简化。GUI 不写游戏缓存；下一 session 先提出具体可恢复方案，等用户确认实施范围。
- **flatten UI-ready guard 只是此前备选，不是已决定或已实施。** 若采用，只改 UI 专用读取路径，不改共同 gameplay trigger；保留 schema／字段检查与全部显示。
- 原生 `GlobalVariableMapExists` 确实存在；stable/JTG 缺 CMM 默认 ON，别名关闭时 remove。standalone 的 substitution trigger 为 `always=yes`，不能套稳定版开关逻辑；其他兼容包也按实际最终定义处理。
- 任何性能试验都先验收内容存在、值正确、控制开关／旧档／错目标行为正确，不能再次把显示消失误判为成功。

## 5. 已有调查证据及边界

### 后台 beta → 当前（不是 UI 每帧成本）

按项目固定三类：地点基础新增 PP/显示缓存及禁忌支出修正；国家求解器核心 B 文件与 beta 相同，新增准备／聚合／finalize；替代组新增逐 pop 身份与 profile 聚合、分派、分配和显示统计排序。

实际生成代码中 stable 117／JTG 546 个独立 profile if 形成 P×D，其他 profile map/active-list 分派也线性；JTG 28 个非平凡 factor，最多 381 个 profile-ID 比较项。**这些没有在已检查的 UI getter closure 中可达，不能直接算成每帧 UI 工作。** UI 全去时这些后台仍运行。历史 1352.4.1／EU5 1.4.7／JTG 的 1395 国、13542 地、133 市场、143079 pop（5 人类／1390 AI）只作旧参考，不是当前 native timing；旧 display 增量百分比不是整个 beta→当前增长。

### 旧 UI 新增工作

- stable 原商品表 67 个重复分组格：直接 ScriptValue 引用 1407→1943；JTG 105 格：2205→3045。每七箭头格 21→29，另有条件性的两项分解 hover 数值读取。R5 已恢复每格 21，格子／箭头数量不减，生成子树与实际 beta 相同。
- 常驻 HUD 新 global components-ready 原只 1 处，并非六槽重复；R5 已去。总体常驻 ScriptValue 源引用 beta 7→当前 6。外 PP 六行目前源引用 270→78，未发现 diet/遍历进入缓存 getter。
- 共同链：legacy components/Engel UI-ready→`sol_substitution_is_on`→`sol_sol_is_on`（custom_description）。定义本来就在 beta；新增的是重复放大，不能说 trigger 本体新写或已测很重。静态单 local 类型 54、country 65、一行类别图例 12 条共同路径，不是 native 每帧调用实测或全世界实例数。国家 good 行另有 5 次本地 map 与 3 次 tier global-map 引用。
- 原生 `Resolution.GetSuccessEffect` 可连接旧 recalculate effect→every_country/full refresh，存在潜在重预览链。但当前实例是否暴露、预求值深度／频率未知，R5/R6 又未改它，不能称每帧 world refresh，独立解释力降低。
- `custom_description` 成本、全局 diet-map 写入是否导致 CMM 查询／旧绑定更广 cache invalidation、变量增加的引擎 bookkeeping 成本都未独立测定。源码上的简单缓存读不等于已经测得 native 成本。

## 6. 工件、恢复与验证

- [当前 R6 README／恢复说明](../analysis/engel_full_ui_legacy_goods_combination_20261117/README.md)、[静态验证](../analysis/engel_full_ui_legacy_goods_combination_20261117/verification.json)、[完整预览](../analysis/engel_full_ui_legacy_goods_combination_20261117/preview/)。原静态结果保留，后续用户反馈是“恢复后又卡”。
- R6 的 restore.py 只恢复到 R5（全 Engel 关闭＋旧商品简化保留），有 17 文件 after-hash 保护。**不要运行旧 R5 restore 或盲目串 R4/R3/R2 restore，也不要覆盖旧 GUI ZIP**，那会回滚有效简化。没有指令就不恢复。
- [R5 比较证据](../analysis/engel_legacy_goods_ui_isolation_20261117/README.md)；[JTG 显示修复](../analysis/engel_pp_schema_fix_20261117/root_cause.json)。
- 轻量调查（本机 ignored tmp，不复制）：[beta 计算对比](../../tmp/engel_beta_compute_audit_20261117/counts.json)、[旧 UI closure/cells](../../tmp/engel_existing_ui_audit_20261117/counts_and_closure.json)、[共同 guard 计数](../../tmp/engel_common_ui_guard_audit_20261117/intersection_counts.json)。
- 最新 R6：相关 generator checks、哈希保护及离线 local/country 含列表渲染通过；validate **166 文件无错误**。这些不保证 native 性能。此前部署 stable/JTG 与工作树曾匹配，不证明当前 active playset/存档始终相同。
- 当前没有未完成生产实现或代理后台生成任务，只有性能排查待继续。用户进程不能随意结束。共享 base 还可能有其他聊天 dirty，勿回滚。

## 7. 新 session 启动（可复制）

```text
接收交接，先只读并确认当前状态，不自动改代码/恢复/生成/部署/提交。
主 agent 仅规划审计，具体调查与实施委派 gpt-6.1-sol。
工作树 C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project，codex/engel-curves。
先读 .eu5-base/CLAUDE.md、.eu5-base/AGENTS.md，再 CLAUDE.md、AGENTS.md；两端 BRIEF；
共享 GUI guide 与本地 GUI notes，再读 docs/knowledge/SOL_Engel_Performance_Handoff_20261117.md。
当前 R6 完整 Engel + R5 legacy goods 简化；R5 不卡、R6 又卡。保留 dirty，不 reset/clean。
下一步固定同规模样本对照只是提议，尚未实施/确认；flatten ready 仅备选，不要直接执行。
读取后先复述当前组合、证据边界和待决定动作，等待用户继续。
```

```powershell
Set-Location 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project'
$env:EU5_PYTHON = 'C:/Users/Hades/anaconda3/envs/eu5/python.exe'
$env:PYTHONUTF8 = '1'
# 若 .eu5-base 缺失，先 scripts/bootstrap_base.py 修复，再重启读取顺序；不用 conda run。
& $env:EU5_PYTHON scripts/ai_context.py --task '恩格尔 UI画面卡顿 第六轮已复现 性能交接 固定样本对照尚未实施' --files docs/knowledge/SOL_Engel_Performance_Handoff_20261117.md scripts/sol_engel_ui.py scripts/sol_goods_ui.py --full
```
