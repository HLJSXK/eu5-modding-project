# 痴迷离线实验索引

[用户选定检查点59](../59_User_Selected_Checkpoint_20261114.md)记录本次选定版本、Git恢复范围与必须保留的本地输入依赖。

当前为[市场计数完整试验58](../58_Market_Count_Full_Trial.md)，[机制定义57](../57_Market_Hot_Count_Input.md)；[56](../56_Session_Handoff_20261113.md)保留之前清理/输入交接背景。正确工作树`codex/obsession`，保留全部未提交成果，历史任务不自动提交Git（本次用户明确授权checkpoint提交，见59）。

- [本轮动画](http://127.0.0.1:8778/?v=4738d6f2f4b5fdf8-market-count&autoplay=1)＋[完整35＋8＋7表](market_hot_count/benchmarks.md)；[当前发布指针](current_published_run.json)。
- [直接H=.7旧均值输入对照](http://127.0.0.1:8778/hot_h07/)及其完整表、原始结果完整保留；更早[H1修复v2](http://127.0.0.1:8778/any_hot_v2/)也保留。
- 当前run：`tmp/obsession_market_count_full_20261114_retry1`；R/S/seed0、6000月、fit-only，三商品各501帧全显示。
- 21/24到达，严格tol3→6，累计2tol14→14；互斥6严格/8仅2tol/7超2tol/3未达。仍缺Italy coffee7、北欧tea11、Guinea tobacco9，两negative和K1/K2/K5仍失败，不是历史/多种子/实机验收通过。

三商品每市场月初当前effective≥20的有主非习俗地点绝对数×.001，替代旧均值internal；只在原正常服务节点接收，含排队冷点；保留亲和/政策/B。count停旧market_wake并保留正subdelta剂量，其他country/节点/邻接调度保留。咖啡H=.7/J=.18、茶烟草p=.003不改。当前结果属于上述组合变化，没有单独计数公式因果归因。

首轮导出int64失败已保留其result/身份；修复observer后独立重试完整导出，科学字段与首轮精确相同。实际run与验证证据以58/full_validation为准。默认代码配置仍legacy；current_working是冻结旧p375参考，不能当最新试验。

当前执行协议：[full_protocol_retry1](market_hot_count/full_protocol_retry1.json)；完整验证：[full_validation](market_hot_count/full_validation.json)。原短检协议、首轮导出失败结果及独立重试分别保留身份，不互相覆盖。

## 历史研究与fixture索引

以下保留研究结论、源码和小输入的历史用途；其旧raw/result/playback已清理，表内文件名不保证仍存在。历史命令不作为当前复现入口，不能仅凭旧文档写“保留”就判定旧结果可用。

2026-11-04 历史实验：[单波重拟合结果](../29_Single_Wave_Refit.md)。`single_wave_fit_protocol.json`、`single_wave_fit_phase_a.json`、`single_wave_fit_selection.json` 保存登记与选参；`single_wave_selected_config.json` 是含 `uniform_ebb=true` 的配套配置，`single_wave_selected_params.json` 保存六参数；`single_wave_fit_diagnostics.json` 保存完整诊断摘要。运行入口为 `python -m tools.obsession_sim.single_wave_fit`，报告入口为 `python -m tools.obsession_sim.single_wave_report`，当时原始运行位于 `tmp/obsession_single_wave_20261104/`，现已清理；所列旧诊断结果亦不作为当前可用产物。

2026-10-19 历史方案：每地点×商品一个持久浮点 x，外加方案A的暂存队列指针 q（只在排队期间存在）；共享变化容差 δ = 0.1；退潮由国家级时钟承担（首个地点成为成员后保持 T = 240 月，再整国懒衰退）。不允许用按地点键的全局表恢复额外状态。

**参考实现源码已收拢到共享模拟包 [`tools/obsession_sim`](../../../../tools/obsession_sim/README.md)**：图数据接口（合成网格 / 真实地图 JSON 与 CSV）、预设、月度预算、到达月份与历史里程碑、回放导出。下面的实验脚本保留为它的回归锚点和对比项。

## 历史基准与回归锚点

历史三层模型工作台源码 [structural_workbench.html](structural_workbench.html) 仍存在；其当时功能为通过本地Python服务导入世界、调参、运行、取消及查看矩阵/案例。21的旧结果已清理，该页面不代表当前基线已载入或可重现旧结果；历史实现记录见 [21](../21_Structural_Implementation_Results.md)。`immunity_lock_viz.html` 保留为旧回放格式和server测试fixture，当前结果播放使用8778。

| 文件 | 内容 | 被谁引用 |
|---|---|---|
| `ripple_country_clock_study.py` / `_results.json` | 国家级时钟涟漪（T = 240 与 T = 120），1,600 个图 Voronoi 国家。x ≥ 45 的环带由内向外推进，第 1,760 月全图归零；单商品平均 2.75 万 U/月、峰值 12.2 万 | 02 第 8 节、10 第 9 节；`test_core.py` 回归；可视化默认情景 |
| `delta_adoption_study.py` / `_results.json` | δ = 0.1 在方案A下的效果（增长、强控制半区、全境疲劳退潮）与各商品冻结下限 | 02 第 2.1 节；`test_core.py` 回归 |
| `queue_pointer_scheduler.py` / `_results.json` | 方案A的小图规格：15 项断言（q 只在排队期间存在、待处理目标不重复入队、δ 内不写回、预算暂停等） | 02 第 4 节、10 第 3 节 |
| `immunity_lock_viz.html` | 历史浏览器可视化：core旧基准、对比项与早期实验的逐行 JS 移植，13 个情景自动与 Python 核对；可载入 `tools/obsession_sim` 导出的回放文件（任意坐标的真实地图） | 本目录 |
| `first_batch_transport_results.json` | `python -m tools.obsession_sim.study` 生成：冻结咖啡/茶/烟草城市目标，静态稀疏贸易/走廊、共享预算前沿、组件对照与30组输入敏感性；明确不是完整L2或引擎耗时验收 | 16 首批贸易验证 |
| `observer_archive_survey/` | `survey.py extract` 把观察者十年存档压成摘要 JSON（`tmp/`，不提交），`survey.py report` 生成 `survey_results.json`：所有权/市场/贸易网/道路逐档变化、三商品游戏内流向、制度扩散、所有权历史 | 18 观察者存档用途 |

## 仍有价值的对比项（说明为什么没选）

| 文件 | 对比的问题 | 结论 |
|---|---|---|
| `ripple_source_study.py` / `_results.json` | “水滴入湖”：只把发源地脚本化，亚临界介质能否传远并自然平息 | 单变量一阶介质只做衰减扩散，G = 0.999 时成员半径也只有约 9 跳；中继链只亮各自周围；“衰减停滞即归零”会闪烁 |
| `immunity_lock_study.py` / `_results.json` | x = 100 锁定跳过、变化容差、入流阈值、受控半区、T1/T2 地点计时免疫 | 饱和内部本来就休眠（锁定只省 6.5%）；δ ≥ 1 或 ε_in = 10 冻结全部传播；受控区须增益 ρ+Σp < 1；地点计时需要地点时钟且活跃集变大约 5 倍 |
| `relaxed_state_study.py` / `_results.json` | 放宽一变量约束的三种字段：A 暂存队列指针、B 饱和时间戳、C 入流累计和 | A 采纳（与集合调度逐值相同、服务少 6.4%）；B、C 未采纳 |

全局退潮（全图同时逐节点退潮、全图共享一个 S）的对比不再单独成脚本，用 `tools/obsession_sim` 的预设 `global_node_800`、`global_lazy_800` 复现。

## 历史时间窗口审计

- `historical_wave_schedule.py`：逐年核算商品层、同商品波次不重叠及可选百年包络约束。
- `historical_wave_schedule.json`：保留16波长窗口输入；旧 `_results.json` 已清理。
- `historical_wave_schedule_short.json`：保留26短波百年候选输入；旧 `_short_results.json` 已清理。
- 排期只统计潜在工作窗口，和具体传播方程无关。商品层年下降比例不等于实际运算下降比例。国家时钟的退潮尾巴在窗口之后继续，按活跃国家数单独计成本（12 第 3.1 节）。

## 归档

已撤下架构（多状态、QSS、推送式 sent/pressure）与集合版调度的源码仍在 [`archive/`](archive/README.md)。归档README中的“都能照常运行复现”是2026-10-19的历史说明，本次未验证这些旧脚本的完整复现；旧结果是否保留须逐项核对，不能用于当前方案验收。

## 历史core回归命令

```powershell
$env:PYTHONUTF8='1'
& $env:EU5_PYTHON docs/design/obsession/experiments/ripple_country_clock_study.py --output docs/design/obsession/experiments/ripple_country_clock_study_results.json
& $env:EU5_PYTHON -m tools.obsession_sim.test_core --full
```

所有 U 都是离线抽象计数，系数是合成网格上的测试值，不是 EU5 测量，也不构成 50 万已达标的结论。
