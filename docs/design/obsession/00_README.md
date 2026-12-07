# SOL Obsession 交接（beta · 2026-12-07）

## 已实装

- Coffee / Tea / Tobacco 各有原生 Situation。三轮季度扩散依次错开，按月轮转处理咖啡、茶、烟草。Scheme B 通过 `every_export` 按贸易容量跨市场扩散（`k = 0.25`）。Coffee ↔ Tea 转向规则双向对称。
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
