# SOL Obsession 交接（beta · 2026-12-10）

## 已实装

- Coffee / Tea / Tobacco 各有原生 Situation。三轮季度扩散依次错开，按月轮转处理咖啡、茶、烟草。市场接触值达到 20、当前生产该商品，或市场中心归属已形成该商品痴迷的国家，均可向外传播。咖啡生产市场从也门起源启动后才可传播。该商品的直接出口率为 0.10，其他货物的传播率为 0.015、运力上限为 3。每条市场路线每季度只判定一次其他货物传播，每个目的地对每种风尚每季度最多命中一次。Coffee ↔ Tea 转向规则双向对称。
- 任一领地或首都热度达到 20 时可见。全国至少 20% 的领地达到热度 20，或自有首都达到热度 20 且全国至少 5% 的领地达到该阈值，才记录本国风潮（`sol_obs_wave_seen_<g>`）。此记录用于累计风潮月数、在未定型时维持面板可见，以及判定传统结局。已记录的风潮在国内热度达到 20 的领地归零后，若风潮已满 24 个月或全球风尚已结束，就定型为传统。
- 未定型且至少有一处领地热度达到 20 时，月度立场净变化等于国内普及基础乘以态度百分比总和。普及基础为 `2 × 热度≥20领地占比 + 热度≥45领地占比`，两个占比各自限制在 0 至 1。态度从 +100% 开始，叠加政策（促进 +100%、忽视 0%、严管 −200%）、首都市场供需、文化偏好与饮品主导地位、社会价值观。每种商品按原季度节奏应用三倍月度净变化。立场达到 ±100 即结算。面板在同一张表列出当前立场、普及基础和各项态度百分比。
- “洗礼咖啡”要求罗马市场有咖啡，或欧洲天主教国家存在热度达到 20 的领地，同时保留非基督教国家的咖啡风尚条件。
- 咖啡或茶被拒绝时立即清除其饮品主导地位及起始时间，另一种饮品在更新时解除由此产生的扩散限制。已拒绝的饮品无法取得主导地位。旧存档在任一饮品的下一次国家更新中先清理该残留状态，再判定转向和主导资格。
- 系统包含 13 个旗舰历史 DHE、18 项原生解锁、33 个通用事件和 6 个传承事件。结算时立即清空政策、移除 wave / promote / restrict 修正，并在设置 `sol_obs_outcome_<g>` 后禁用政策动作。
- 无损 GUI 合并将每帧活动节点绑定从 21 降至 6，总绑定从 62 降至 47。原生 Situation 随 stable 和 standalone 提供。独立观察者试验包位于 [`src/sol_obsession_trial/`](../../../src/sol_obsession_trial/)。

## 生成与验证入口

| 用途 | 文件 |
| --- | --- |
| 生成扩散与结算运行脚本、独立观察者试验包 | [`gen_sol_obsession_trial.py`](../../../scripts/gen_sol_obsession_trial.py) |
| 生成原生 Situation、政策、GUI 与事件 | [`gen_sol_obsession_situations.py`](../../../scripts/gen_sol_obsession_situations.py) |
| 历史 DHE 与原生解锁、通用与传承事件 | [`sol_obsession_historical_events.py`](../../../scripts/sol_obsession_historical_events.py)、[`sol_obsession_generic_events.py`](../../../scripts/sol_obsession_generic_events.py) |
| 提取实机存档状态 | [`extract_obsession_save.py`](../../../scripts/extract_obsession_save.py) |
| 运行离线回归 | `scripts/test_sol_obsession*.py`，包括 [trial](../../../scripts/test_sol_obsession_trial.py) 和 [situations](../../../scripts/test_sol_obsession_situations.py) |

## 证据索引

- 106 实机观察者校准。[记录](106_InGame_Observer_Trial_Calibration_Record_20261129.md) · [数据](106_InGame_Observer_Trial_Calibration_Data_20261129.json)
- 107 冻结的实机扩散基线。[检查点](107_InGame_Diffusion_Baseline_Checkpoint_20261130.md)
- 108 465 年实机验收、三个年代的 profiling 及采样后的无损优化。[验收记录](108_InGame_Live_Verification_And_Profiling_20261207.md)
- 本地存档归档包含 47 份存档、9 个 playthrough 日志目录和 `saves/archive_state.json`，已由 Git 忽略。[`data/saves/obsession_decade_capture/`](../../../data/saves/obsession_decade_capture/)
- 本地性能归档包含 1343、1493、1683 三组原始 CSV，共 6 份文件，已由 Git 忽略。[`data/perf_logs/obsession_20261207/`](../../../data/perf_logs/obsession_20261207/)

11 月上线前的离线模拟器设计、试验和交接文件保留在 Git 历史 `fa361c26` 的 `docs/design/obsession/` 下。离线校准工具保留在 `tools/obsession_sim/`。
