# 104 新 session 交接：方案 B2.1 基线、方案 C 国家级竞争候选与 103 实装规范

## 1. 接手首轮规程与硬边界

交接日期为 `2026-11-24`。本页为最新交接入口，覆盖 102 及更早的交接。两份历史交接保留用于溯源。 [交接 102](102_Session_Handoff_Current_And_Best_20261117.md) · [交接 88](88_Session_Handoff_Retained_Current_Best_20261116.md)

- **唯一工作树**为 `C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project`，分支 `codex/obsession`。以该路径作为命令的工作目录。`HEAD 7bee01599224603be75062962a3c1540d0e8849a` 是历史提交，当前状态以工作树文件和登记 SHA-256 为准。
- **工作边界**禁止 `git checkout`、`git reset`、`git clean`、`git commit` 和新建 worktree。未经用户明确授权，禁止删除任何 `tmp/` 产物。严禁读取、检查或打印任何环境变量与密钥。
- **协作分工**由主代理负责规划与独立审计，具体代码、模拟和文档落盘交由 `codex.exe -m gpt-6.2-sol` 执行。
- **新 session 首轮**只读核对设计入口、本交接、103、下表选择器文件的 SHA-256 及本地回放服务状态。回放根入口应指向 `intercontinental_enclave_relay/`。核对完即等待用户指令，禁止自动发起新的 `6,000` 月模拟或晋升覆盖。 [设计入口 00](00_README.md) · [103 实装与维护规范](103_EU5_InGame_Implementation_and_Maintenance_20261124.md) · [本地回放根入口](http://127.0.0.1:8778/)

## 2. 三套科学版本与 SHA-256 权威登记

三套登记运行均为 `R / S / seed 0`、`6,000` 月。文件 SHA-256 按原始字节计算。Runtime SHA-256 按各运行 `inputs/code/<runtime_sha256>.json` 中归档源码的逐文件 SHA-256 映射计算，键排序后以紧凑 UTF-8 JSON 序列化。运行的 `run_started.json` 登记同一 runtime 值。

| 角色与版本 | 运行目录 | 正式到达 | strict | 累计 `2tol` | 负约束违例 | K2 通过 / 失败 | 峰值 U |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 当前默认工作基线（Promoted Working Baseline）· B2.1 洲际海外属地回流（`intercontinental_enclave_relay_20261122`） | `tmp/intercontinental_enclave_relay_full_20261122_run1` | 23/24 | 11 | 18 | 0 | 58 / 0 | 11,393,898 |
| 最新完成简化候选（Completed Candidate）· C 国家先发锁与茶贸易转向（`country_incumbency_cap_20261124`） | `tmp/country_incumbency_cap_full_20261124_run1` | 23/24 | 11 | 18 | 0 | 94 / 6 | 9,847,140 |
| 独立保留历史对照 · Best Reference 2 | `tmp/land080_full_20261117` | 19/24 | 12 | 15 | 2 | 0 / 13 | 7,367,565 |

方案 C 的峰值较 B2.1 低 `13.6%`。英国 `ENG` 于 `1783-01` 自动触发茶贸易转型。C 已完成并公开到本地候选回放，待用户决定精修 C.1 或晋升。参考 2 使用自身的归档配置、世界与运行时代码。 [B2.1 审计](experiments/intercontinental_enclave_relay_20261122/audit_report.md) · [方案 C 审计](experiments/country_incumbency_cap_20261124/audit_report.md) · [参考 2 登记](97_Reference_Version_2_Registration_20261117.md)

| 版本 | 文件或运行身份 | SHA-256 |
| --- | --- | --- |
| B2.1 | [current_working_baseline.json](experiments/current_working_baseline.json) | `d19c2646e70226ad60711613d97e8f4555a51ac9a6aeef001177e177af751a9e` |
| B2.1 | [current_working_config.json](experiments/current_working_config.json) | `1998334c4b3fe7a66b3ea73384184d18da9576b0d605e51095e57302fa02ef07` |
| B2.1 | [current_published_run.json](experiments/current_published_run.json) | `3ab971a231f567f172a6a71ba9ed8c3bf6e3ad5a10b9738efa5478467d83a678` |
| B2.1 | Runtime | `ff47089697cd459cda2f14a7443741d19047bda1830e1f7ed434aa0eebc01174` |
| B2.1 | [result.json](../../../tmp/intercontinental_enclave_relay_full_20261122_run1/result.json) | `f090698191fdb107b4ffa59924c1e4135d405753fde1b57159e47202c7ba27d6` |
| C | [config.json](experiments/country_incumbency_cap_20261124/config.json) | `4736d920605703746dfb799f5c22c27248dddb88ca65d4dca011e3bebaa417e1` |
| C | [protocol.json](experiments/country_incumbency_cap_20261124/protocol.json) | `a2a6e4465f7cbb12245dcf83d15156871b1970440a9d4e0037f2e74db584654f` |
| C | [comparison.json](experiments/country_incumbency_cap_20261124/comparison.json) | `91113d3cd7077d119ea16cc94562fc9f13e27c066354f1808fe6d5ca693fc0e0` |
| C | Runtime | `2a7efc848a80815ab32f9a0b7b8aaac281bf0a03c23d497238b95bdbe2fc3584` |
| C | [result.json](../../../tmp/country_incumbency_cap_full_20261124_run1/result.json) | `1203a4c02bb20289e804b1781074293894fd1104afb999810daf1e4fa23f41fe` |
| 参考 2 | [best_reference2.json](experiments/best_reference2.json) | `0a0e8873e2722757fc2c5797d534bf97cb5eb7cf7589b43d44252e9b38b6a8ef` |
| 参考 2 | [reference_2_config.json](experiments/reference_versions/reference_2_config.json) | `789d52a1bf782c7013aa49f0586e46c1c425eda4a80eed5286683fc0f5cfe827` |
| 参考 2 | Runtime | `f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75` |
| 参考 2 | [result.json](../../../tmp/land080_full_20261117/result.json) | `76ebf1b752ecf9a8f8339f2b274278a4f3e43e0e7b574d3ea89a4fc1f048f9ad` |
| B2.1 晋升记录 | [pending_working_candidate.json](experiments/pending_working_candidate.json) | `e08bb90519ee39b7eacada1e12feb8c82d7a2aab7154f64e55fbd47bd6d92dbb` |

B2.1 的默认回放根页跳转至 `intercontinental_enclave_relay/`。 [默认回放](http://127.0.0.1:8778/) · [B2.1 直达](http://127.0.0.1:8778/intercontinental_enclave_relay/)

方案 C 有独立候选回放和四版本基准页。 [方案 C 回放](http://127.0.0.1:8778/country_incumbency_cap/) · [方案 C 基准](http://127.0.0.1:8778/country_incumbency_cap/benchmarks.html)

参考 2 独立发布。 [参考 2 回放](http://127.0.0.1:8778/reference_2/)

本阶段演进链的五套对照运行均原样保留。

- 方案 A · 先占滞回 [`tmp/preemption_hysteresis_full_20261120_run1`](../../../tmp/preemption_hysteresis_full_20261120_run1/)
- 方案 B · 国内市场回流 [`tmp/domestic_market_relay_full_20261121_run1`](../../../tmp/domestic_market_relay_full_20261121_run1/)
- 方案 B2 · 主权首都回流 [`tmp/sovereign_capital_relay_full_20261122_run1`](../../../tmp/sovereign_capital_relay_full_20261122_run1/)
- 容量上限先占对照 [`tmp/capacity_ceiling_preemption_full_20261119_run2`](../../../tmp/capacity_ceiling_preemption_full_20261119_run2/)
- 区域商旅网络对照 [`tmp/regional_merchant_network_full_20261119_run1`](../../../tmp/regional_merchant_network_full_20261119_run1/)

## 3. 本会话核心成果

### A. 科学基线晋升

完成 A → B → B2 → B2.1 四轮机制实验与独立审计。B2.1 将向外飞地回流限制为跨洲属地，消除了同洲飞地违例。Stage 2 地点跳过 `1.3` 地点注入，满足市场门槛时仍保留次月 `0.15` 市场回传，逐笔核对为 `842/842`。B2.1 取得 `23/24` 正式到达、`11` strict、`18` 累计 `2tol`、`0` 负约束违例及 `K2 = 58:0`，经用户批准晋升为当前默认基线。 [B2.1 实测审计](experiments/intercontinental_enclave_relay_20261122/audit_report.md)

### B. EU5 游戏内实装与维护规范

103 确立双轨同步维护铁律。离线机制改动须同轮更新实装存储槽位、增量维护路径和峰值月操作量。脚本原语及实际过月成本在 P0 核验。现行设计包括以下五项。 [103 实装与维护规范](103_EU5_InGame_Implementation_and_Maintenance_20261124.md)

1. 用原生 `global_variable_list` 四桶维护常驻活跃地点。`has_variable(sol_obs_x_<good>)` 是 $O(1)$ 入桶门卫，在当前桶用 `remove_list_global_variable` 原地退桶，取消暂存指针 `q`。
2. 市场高频状态存于 `market.location` 对应的市场中心地点变量。用 `mkt_hot_0..3` 四桶热点计数分摊校对和自愈，免去全图扫描。
3. 国家普及度由整数计数 `hot20 / hot45` 推导。地点每跨一道阈值就记 `±1`，用 `on_location_changed_owner` 在易手双方间转移计数，废除游戏内人口加权扫描。
4. 主权双向回流用局地判据替代 BFS。向内以 `capital.x < 20` 作短路门槛并累加确定性微流，向外通过带跨洲约束的 `random_owned_location` 抽样。
5. 地点执行单节点合并更新和分段线性化。四桶轮转采用双寄存器微步，统一提交热度、疲劳和跨线计数。

### C. 方案 C 国家级茶咖竞争简化验证

茶咖竞争删除地点层跨商品读取和 `sol_obs_stage3_<good>`。第一层为国家级整数先占锁，用 `hot20 / hot45` 占比获取先发饮品，对手采用 `cap = 0.30, f_scale = 0.06`。第二层为具备远东茶贸易条件的国家一次性触发 `tea_trade_pivot`。C 全程追平 B2.1 的四项正式成绩，K2 为 `94:6`。

茶咖单节点预算从单／双微步 `62/78 op` 降至 `38/50 op`。四桶峰值月脚本操作量估算为固定载荷约 **27.0 万–32.6 万 op/月**，按方案 C 的 `1740-01` 年帧约 **29.0 万–35.1 万 op/月**。上述估算含常规共享预留，一次性转向批次另计，最重桶和引擎过月耗时留给 P0 实测。 [方案 C 审计](experiments/country_incumbency_cap_20261124/audit_report.md) · [103 操作量账本](103_EU5_InGame_Implementation_and_Maintenance_20261124.md#53-方案-c-实际年帧工作量)

## 4. 待用户决策

### 选项 1 · 精修 C.1 并在验收后晋升

**六例 K2 擦边失败。** K2 用人口加权热度定义评分先占，机制用有效地点占比获取国家锁，两者退潮后的判断会分离。六例的挑战热度峰值如下。 [方案 C K2 个案](experiments/country_incumbency_cap_20261124/audit_report.md#方案-c-的-k2-失败个案)

| 国家 | K2 评分先占 | K2 挑战饮品 | 挑战峰值 |
| --- | --- | --- | ---: |
| `POR` | 茶 | 咖啡 | 45.07 |
| `SOR` | 茶 | 咖啡 | 49.71 |
| `AMG` | 茶 | 咖啡 | 46.05 |
| `PER` | 茶 | 咖啡 | 45.09 |
| `VDM` | 茶 | 咖啡 | 45.20 |
| `SSK` | 咖啡 | 茶 | 45.84 |

前五例的诊断路径是早年 `incumbent = coffee`，茶的习惯定型支约在 `30.3`。首波咖啡退潮并跌破评分热度 `20` 后，茶仍在 `20` 以上，触发 `incumbent = tea, rival = coffee` 的反向 K2。此时机制锁仍给咖啡 `cap = 1.0`，周边残余咖啡输入可推其回到 `45.1–49.7`。归档中 `SSK` 的评分挑战饮品为茶，应单独核对镜像退潮与外部合入路径。

拟修规则对两种饮品对称适用。原主流退潮跌破活跃线（如 `hot20_share < 0.18`）且另一饮品已普及（`hot20_share >= 0.20`）时，除非触发 `tea_trade_pivot`，原主流也进入 `cap = 0.30` 的习惯定型档。备选是在容量受限（`country_cap < 1.0`）的地点，将外部输入合入后的 `new_x` 用软顶或硬顶约束在 `< 45`，防止二次越过 Stage 3。验收逐一检查六例，并复核正式成绩与负约束。

**亚洲本土小邦误触发转向。** `JLW` 和 `MEW` 等印度教土邦可凭亚洲本地领土满足现有市场入口，从而触发用于刻画非原产区远洋或跨区进口的 `tea_trade_pivot`。拟加 `capital.continent != "asia"`，可泛化为首都与茶起源分属不同洲。该门槛排除亚洲本土小邦，仍允许 `ENG`、`F_DUTCH`、`DAN`、`SWE`、`MOS`、`HAB` 等非亚洲进口国通过地理条件。验收复核这些国家保有转向资格及实际触发记录。 [逐国转向记录](experiments/country_incumbency_cap_20261124/audit_report.md#全部茶贸易转向)

### 选项 2 · 直接采纳方案 C 或保持 B2.1，进入游戏内实装

由用户选定科学基线后，按 103 §6 先做 P0 脚本原语实机验证，再开发 `scripts/gen_sol_obsession.py` 生成器。P0 覆盖同桶删除与读档、市场中心生命周期、易手作用域、跨洲抽样和最重桶实测。验收同时记录操作量与实际过月耗时。 [103 P0 清单](103_EU5_InGame_Implementation_and_Maintenance_20261124.md#实装前-p0)

## 5. 维护与测试命令

以下命令供用户授权后执行，将 `<fresh>` 替换为工作树里的全新输出目录。交接首轮只做 §1 的只读核对。

| 用途 | PowerShell 命令 |
| --- | --- |
| B2.1 当前基线短程核验 | `& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -B -m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --months 2 --out <fresh>` |
| 方案 C 短程复现 | `& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -B -m tools.obsession_sim.epsilon_experiment --reproduce-run tmp/country_incumbency_cap_full_20261124_run1 --unmasked-playback --months 2 --out <fresh>` |
| 参考 2 独立核验 | `& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -B -m tools.obsession_sim.archived_reference_runner --reference ref2 --months 2 --out <fresh>` |
| 离线回归套件（交接登记 `305 passed`） | `& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -B -m pytest tools/obsession_sim -q -p no:cacheprovider --basetemp <fresh>` |

本工作树的实时源码 runtime 与 C 一致，B2.1 归档 runtime 为上表的独立值。`--current` 在两者不一致时会触发科学身份保护而退出。B2.1 短程核验须先在用户授权下使用该运行自身的归档源码闭包。方案 C 的 `--reproduce-run` 也要求 runtime 匹配。参考 2 由其独立入口装载归档。 [模拟入口](../../../tools/obsession_sim/epsilon_experiment.py) · [参考 2 归档入口](../../../tools/obsession_sim/archived_reference_runner.py)
