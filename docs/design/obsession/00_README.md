# 痴迷模拟与 EU5 实装入口

**新 session 先读 [104 新 session 交接](104_Session_Handoff_B2_1_PlanC_And_InGame_Spec_20261124.md)**

更新于 `2026-11-24`。

1. **游戏内实装架构与持续维护。** 模拟机制与游戏内实装、运行维护同轮更新，每次改动同步核对存储槽位、增量维护路径和峰值月操作量。 [103 EU5 游戏内实装架构与持续维护规范](103_EU5_InGame_Implementation_and_Maintenance_20261124.md)
2. **当前默认工作基线为方案 B2.1 · 洲际海外属地回流。** 运行目录 `tmp/intercontinental_enclave_relay_full_20261122_run1`。正式到达 `23/24`，strict `11`，累计 `2tol` `18`，负约束违例 `0`，`K2 = 58:0`。 [当前选择器](experiments/current_working_baseline.json) · [B2.1 审计](experiments/intercontinental_enclave_relay_20261122/audit_report.md) · [默认回放](http://127.0.0.1:8778/)
3. **最新完成简化候选为方案 C · 国家先发锁与茶贸易转向。** 运行目录 `tmp/country_incumbency_cap_full_20261124_run1`。正式到达 `23/24`，strict `11`，累计 `2tol` `18`，负约束违例 `0`，`K2 = 94:6`。 [方案 C 审计](experiments/country_incumbency_cap_20261124/audit_report.md) · [候选回放](http://127.0.0.1:8778/country_incumbency_cap/)
4. **独立历史对照为 Best Reference 2。** 运行目录 `tmp/land080_full_20261117`，按参考版本 2 的独立快照维护。 [历史对照选择器](experiments/best_reference2.json) · [参考 2 回放](http://127.0.0.1:8778/reference_2/)

## 工作树与维护入口

唯一工作树为 `C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project`，分支 `codex/obsession`。对仓库的命令必须显式使用该绝对工作目录。先读取共享和本项目的 `CLAUDE.md` / `AGENTS.md`，再加载双根上下文。Git HEAD 只是历史提交，科学身份以选择器及已登记 SHA 为准。禁止执行 `git reset`、`git clean`、`git checkout`、`git commit` 或新建工作树。完整重跑、参数试验及产物清理须另行授权。

下列参数用于项目指定的 EU5 Python。输出路径必须使用新的目录。当前选择器使用自身登记的图和八份世界/评分输入。

| 用途 | Python 参数 |
| --- | --- |
| 当前配置短程维护 | `-B -m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --months 2 --out <fresh>` |
| 固定 B2.1 运行身份复现 | `-B -m tools.obsession_sim.epsilon_experiment --reproduce-run tmp/intercontinental_enclave_relay_full_20261122_run1 --unmasked-playback --months 6000 --out <fresh>` |
| 方案 C 短程复现 | `-B -m tools.obsession_sim.epsilon_experiment --reproduce-run tmp/country_incumbency_cap_full_20261124_run1 --unmasked-playback --months 2 --out <fresh>` |
| 参考 2 独立维护 | `-B -m tools.obsession_sim.archived_reference_runner --reference ref2 --months 2 --out <fresh>` |

当前工作树源码 runtime 与方案 C 一致。运行 B2.1 的命令前须核对其归档 runtime 与科学身份保护条件。 [104 维护命令](104_Session_Handoff_B2_1_PlanC_And_InGame_Spec_20261124.md#5-维护与测试命令)

## 历史交接

参考 2 的登记和 11 月 17 日交接见 [102](102_Session_Handoff_Current_And_Best_20261117.md)。11 月 16 日的 merchant-world / best count 交接及清理凭据见 [88](88_Session_Handoff_Retained_Current_Best_20261116.md)、[结果 86](86_Merchant_World_Repair_Results.md)、[方法 85](85_Merchant_World_Repair_Method.md) 和 [cleanup_20261116](cleanup_20261116/report.md)。这些文档记录各自当时的运行和回放状态，现行入口使用本页顶部登记。
