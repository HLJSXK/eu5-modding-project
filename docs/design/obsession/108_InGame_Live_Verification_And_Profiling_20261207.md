# 108 SOL Obsession 实机验收与性能记录（2026-12-07）

## 465 年实机长跑

终档为 `autosave_a3a3986e`，游戏日期 `1802.4.1`，大小 625.35 MiB（655,723,464 字节）。存档位于 [本地 playthrough 归档](../../../data/saves/obsession_decade_capture/saves/a3a3986e-5e58-4cf5-bf15-455eac66883f/)。

- 扫描 128,058 行日志，SOL 错误为 0。已结算国家的政策和修正泄漏为 0。Coffee / Tea / Tobacco 的 `spread_done` 残留为 0 / 0 / 0。
- Scheme B 出口扩散使茶叶覆盖由 6,738 个地点增至 11,117 个（+65%）。其中法国 607、神罗 556、俄罗斯 514、奥斯曼 372、匈牙利 259、波兰立陶宛联邦 247、瑞典 174、摩洛哥 10。
- 1802 年终档仍达 `hot20` 的地点数为 Coffee 107 / Tea 128 / Tobacco 695。

## 三个年代的原始 profiling

每组目录含 `profiling.csv` 和 `profiling_roots.csv`，保存在 [本地 profiling 归档](../../../data/perf_logs/obsession_20261207/)。

| 年代与目录 | 国家数 / active | `SOL_Obsession` BN | `SOL_Obsession` Self | `month_step` | `export_contact` | `SOL_Existing` BN |
| --- | --- | --- | --- | --- | --- | --- |
| 1343 · `prof_1343_20261207_164535` | ≈2,080 / 48 | 0.409 s (3.0%) | 0.456 s (0.7%) | 0.373 s (31.1 ms/月) | 0.003 s | 6.357 s |
| 1493 · `prof_1493_20261207_170645` | ≈1,270 / 615 | 0.367 s (2.4%) | 0.409 s (0.6%) | 0.318 s (26.5 ms/月) | 0.006 s | 6.189 s |
| 1683 · `prof_1683_20261207_165753` | ≈960 / 3,211 | 1.114 s (7.2%) | 1.108 s (2.3%) | 0.452 s (37.7 ms/月，峰值 45 ms) | 0.013 s（峰值 1 ms） | 6.190 s |

1683 样本有 68 个热点市场，烟草 Situation 面板开启了 1,454 帧。13 个旗舰 DHE 合计 0.003 s。`SOL_obs_situation_values.txt` 在这 1,454 帧中记录 BN 0.462 s、Total 0.473 s，97.7% 在主线程。

## 采样后的无损优化

`f0f9cb54` 优化 GUI 与 ScriptValue，经 `fa361c26` 合入 `beta`，`07ed8e87` 修复 CRLF 生成一致性。

- 每帧勋章活动节点绑定从 21 降至 6（−71%），总绑定从 62 降至 47（−24%）。18 张完整面板和 24 张独立立场轨道渲染均为零像素差异。
- 比值计算在除法前钳制分子，防止定点溢出。扩散阈值使用命名 ScriptValue `sol_obs_spread_*_threshold`。`capital.market` 合并为单次遍历，`secondary_map_color` 的自有陆地检查提到外层。
