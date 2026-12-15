# SOL Obsession 交接（beta · 2026-12-11）

## 已实装

- Coffee / Tea / Tobacco 各有原生 Situation。三轮季度扩散依次错开，按月轮转处理咖啡、茶、烟草。市场接触值达到 20，或市场中心归属已形成该商品痴迷的国家，即可通过该商品的出口传播。茶和烟草也可从当前生产该商品的市场传播。咖啡的额外来源仅限也门起源存续期间、起源地点所属的市场。只有成功找到起源地点，才会在第 240 个月起标记起源阶段完成。直接出口以 0.05 为季度系数，命中后给目的地市场中心增加 1.0 地方热度和 0.25 市场待处理回执。其他货物不再传播风尚。Coffee ↔ Tea 转向规则双向对称。
- 每年一月检查烟草试销需求。1520 年起，美洲烟草产地可向旧大陆所有者的首都市场投放需求；若所有者的首都不在旧大陆，则检查其宗主国。烟草传入旧大陆后，华南和日本各最多投放一次，优先选择已有对外贸易的沿海市场。若当地已有热度达到 20 的地点，则跳过该地区。符合条件的市场获得 20 单位临时烟草需求，持续 240 个月。市场中心的永久标记随市场中心迁移，防止重复投放。
- 茶的季度出口结算后检查两个静默引入窗口。低地地区为 1600 年至 1640 年前，大不列颠为 1645 年至 1685 年前。窗口内，当地所有地点的热度都低于 20 时，每季度在一处合格地点增加 1.2 地方热度，并向所属市场中心写入 0.25 待处理回执。低地地区依次优先选择阿姆斯特丹、安特卫普和布鲁日，大不列颠优先选择伦敦；没有合格的首选地点时，从当地有所有者且疲劳小于 100 的沿海地点中随机选择。季度脉冲可使地方热度越过激发阈值 6。检查发现当地任一地点达到热度 20 后，即设置完成标记并永久停用该地区的兜底脉冲。窗口到期也会停止脉冲。
- 任一领地或首都热度达到 20 时可见。全国至少 20% 的领地达到热度 20，或自有首都达到热度 20 且全国至少 5% 的领地达到该阈值，才记录本国风潮（`sol_obs_wave_seen_<g>`）。此记录用于累计风潮月数、在未定型时维持面板可见，以及判定传统结局。已记录的风潮在国内热度达到 20 的领地归零后，若风潮已满 24 个月或全球风尚已结束，就定型为传统。
- 未定型且至少有一处领地热度达到 20 时，月度立场净变化等于国内普及基础乘以态度百分比总和。普及基础为 `0.5 × 热度≥20领地占比 + 0.25 × 热度≥45领地占比`，两个占比各自限制在 0 至 1，每月基础值最高为 0.75。态度从 +100% 开始，叠加政策（促进 +100%、忽视 0%、严管 −200%）、首都市场供需、文化偏好与饮品主导地位、社会价值观。每种商品按原季度节奏应用三倍月度净变化。立场达到 ±100 即结算。面板在同一张表列出当前立场、普及基础和各项态度百分比。
- “洗礼咖啡”要求罗马市场有咖啡，或欧洲天主教国家存在热度达到 20 的领地，同时保留非基督教国家的咖啡风尚条件。
- Stable、standalone 和当前版离线回放在任一饮品的国家更新中先检查主导地位，再判定转向和主导资格。已形成痴迷的饮品可保留主导地位。首都市场中心有 `sol_obs_mkt_origin_tea` 标记时，茶在未被拒绝的情况下可保留主导地位，热度为零或定型为传统也适用。其余饮品只有在尚未定型、全国至少 18% 的领地达到热度 20、且对手未形成痴迷时才可保留主导地位。失效时同时清除主导地位及起始时间。已定型为传统或被拒绝的饮品无法通过热度重新取得主导地位。
- 定型为拒绝时立即清除该饮品的主导地位，定型为传统时只有茶起源例外。形成痴迷时，如果对手占据主导地位且尚未形成痴迷、也没有茶起源保护，就立即将主导地位转给刚形成痴迷的饮品，更新起始时间，并在检查疲劳前恢复其容量上限，保留已有疲劳值。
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
