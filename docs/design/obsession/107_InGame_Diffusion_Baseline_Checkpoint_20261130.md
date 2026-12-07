# 107 SOL Obsession Trial 实机扩散基线检查点 — 2026-11-30

用户选定并冻结 Run 4（`edf89a66-b56b-497d-a7cd-458e3a8120b0`）为独立实机扩散基线，并授权在 `codex/obsession` 建立本地 Git 检查点。随后合并本地 `beta`（`73e411b2`），为下一阶段 SOL 经济耦合准备代码。

本地带注释标签为 `checkpoint/obsession-ingame-diffusion-035x-20261130`，仅保留在本地。

## 选定状态

- Run 4 的观察者测试使用 `beta SOL fa50ca0c` 与 SOL Obsession Trial v2.1，覆盖 1337–1800 年。
- 咖啡、茶、烟草共用 `0.35x` 商旅通道倍率，生成的正反两向月系数均为 `0.65756`。
- 地点与市场疲劳采用 `[0,100]` 精度修复，退热清理阈值为 `EPS=0.005`。
- 本检查点冻结独立扩散组件和校准证据。SOL 经济耦合进入后续开发阶段，实机验收沿用下列记录中的采样口径与边界。

- [106 实机观察者校准记录](106_InGame_Observer_Trial_Calibration_Record_20261129.md)
- [106 实机观察者校准数据](106_InGame_Observer_Trial_Calibration_Data_20261129.json)
- [105 实机观察者测试手册](105_InGame_Observer_Trial_Test_Runbook_20261126.md)
- [103 实装与维护方案](103_EU5_InGame_Implementation_and_Maintenance_20261124.md)

## Git 内保存与本地保留边界

- 提交独立模组 `src/sol_obsession_trial/`、生成器与存档提取器及其两份测试（`scripts/*obsession*.py` 中的四个文件），以及 `tools/obsession_sim/` 下的离线模拟器、测试与配套数据。Python 缓存留在工作区。
- 提交 `docs/design/obsession/` 的顶层 Markdown 和 JSON，包括 106 校准记录及数据和本检查点。实验元数据与清理同步仅记录 `experiments/` 下已跟踪文件的 5 项修改（`M`）和 97 项删除（`D`）。
- 提交五份共享知识文档的本工作区增补，分别是 `docs/guides/AI_Tool_Workflow_Prompt.md`、`docs/knowledge/BRIEF.md`、`docs/knowledge/PROJECT_OVERVIEW.md`、`docs/knowledge/anti_patterns.yaml` 和 `docs/technical/EU5_Modding_Knowledge_Base.md`。
- `docs/design/obsession/experiments/` 下未跟踪的 1,060 个回放文件（约 619 MiB）和 `docs/design/obsession/cleanup*` 下未跟踪的清理归档（约 14 MiB）原地保留，未加入 Git 历史，也未删除。完整回放仍依赖这些本地文件。

## 源文件 SHA-256

以下摘要按冻结时的文件原始字节计算，覆盖两个入口脚本和独立模组的全部 12 个文件。跨工作树核验时应对 Git blob 取摘要，以免检出时的换行转换影响结果。

| 工作区相对路径 | SHA-256 |
|---|---|
| `scripts/gen_sol_obsession_trial.py` | `10b9098b92c831826e79d180ef0a58cb7ce521908ea5c2131205ad111b697112` |
| `scripts/extract_obsession_save.py` | `05f96327fb29b0c31b7164d4549ea81a97d96da6c37d6fefc619b2696cbd895d` |
| `src/sol_obsession_trial/.metadata/metadata.json` | `3f6ee1956ecf690e3be3dcb4d04940cbe60614e800184c3b846855923bae998a` |
| `src/sol_obsession_trial/in_game/common/on_action/SOL_obs_on_actions.txt` | `2ca6994e0311d57cad483f391f7e54040a78c9dbf843932c61626f55d4ee16ba` |
| `src/sol_obsession_trial/in_game/common/script_values/SOL_obs_values.txt` | `e49aa045c98ee0591c5c22b1d563d29869f028da40517c5fc6d4cfd4715aaf47` |
| `src/sol_obsession_trial/in_game/common/scripted_effects/SOL_obs_effects.txt` | `f03b5ade4a02a72cbba66fd6e15f243f9f251f7a63321e86b642a8a022811dff` |
| `src/sol_obsession_trial/in_game/common/scripted_effects/Z_SOL_obs_p0_probe.txt` | `ac9f8d8ff45447e00e7bb7b0a98d3a68e6328b1ca6942661f6ed459ed9734cc6` |
| `src/sol_obsession_trial/in_game/common/scripted_triggers/SOL_obs_triggers.txt` | `f3b943512eb6a7397220d83b093fc2258ea8b8a207badca1f253b629bb1b98e0` |
| `src/sol_obsession_trial/in_game/gfx/map/map_modes/SOL_obs_map_modes.txt` | `01e41f045f49d5c8dd081b1a6d3bdba1f1e5925deb90e04d32744b987edb343a` |
| `src/sol_obsession_trial/main_menu/gfx/interface/icons/map_modes/sol_obs_coffee.dds` | `7db44ffbe64c887446bed14a2416ab1ff4c814c9c90a83dcfd1d74ac009ad64c` |
| `src/sol_obsession_trial/main_menu/gfx/interface/icons/map_modes/sol_obs_tea.dds` | `43b046514ee45a1b8a011d86609f6e8919c55ddcf5bd4a7b12a370573b62c38e` |
| `src/sol_obsession_trial/main_menu/gfx/interface/icons/map_modes/sol_obs_tobacco.dds` | `99030256d4b90e0e3b42a84e22105f5da5963da821a28575d97598477b439774` |
| `src/sol_obsession_trial/main_menu/localization/english/SOL_obs_l_english.yml` | `bd4d9ce88d802948a2b9ecc04dad84eda0d413dfefab2a27ebdb8e5d30f5ed0f` |
| `src/sol_obsession_trial/main_menu/localization/simp_chinese/SOL_obs_l_simp_chinese.yml` | `fbb3514da35c28f5c1d1a71a4077b9affd47c67c913c897cec9210eefb5db84e` |
