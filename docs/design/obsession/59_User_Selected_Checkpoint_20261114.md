> **2026-11-15保留更新：用户已授权清理旧大产物。原52依赖清单是创建时记录，当前迁移/退役映射见[本次清理补充](cleanup_20261115/checkpoint_retention_update.json)。best完整raw/输入/source仍保留；旧H=.7完整对照不再承诺现地存在。勿checkout/reset当前工作树。**

# 用户选定版本检查点 — 2026-11-14

用户明确选择当前版本为历史各试验中最佳，并授权建立本地Git checkpoint及提交；本次授权覆盖56及历史任务的“不提交Git”限制。该选择是继续开发的参照点，不表示完整历史、多世界、多种子或实机验收通过。

本地annotated tag：`checkpoint/obsession-market-count-20261114`。不push，不改共享base或其他工作树。

## 选定状态

- 市场模式count，阈值20、k=.001；咖啡H=.7，其余配置冻结。每商品当前已热地点绝对数决定市场输入，原队列冷点可接收，正输入subdelta保留，停旧market wake；这是组合变化。
- R/S/seed0、6000月、fit-only；21/24到达、6/24严格tol、14/24累计2tol。仍缺Italy coffee7、北欧tea11、Guinea tobacco9；2negative及K1/K2/K5仍失败。
- 当前run：`tmp\obsession_market_count_full_20261114_retry1`；直接H=.7对照：`tmp\obsession_coffee_hot_duration_full_20261113`。
- runtime：`8c2165b6dff3d6b26de10c810fffa0a886ce2f4bff2da89506da307f704ceeb8`。
- result SHA：`4738d6f2f4b5fdf8c01eae22c08d1766a5cbb5ec790b9c53b976be87b53b4b57`。
- source_bundle SHA：`f6abad5024ff1e5f9c652927357404d757bf7b6e50c8d2a73fd94da33567ce88`。
- [完整结果58](58_Market_Count_Full_Trial.md)、[完整50表](experiments/market_hot_count/benchmarks.md)、[当前发布指针](experiments/current_published_run.json)、[机器恢复/依赖清单](experiments/market_hot_count/checkpoint_manifest.json)。

可见交付仍是用户Esc中止电脑操作、未完成可见画面确认；HTTP/hash已验证。checkpoint任务不重新打开浏览器。

## Git内保存与本地保留边界

本提交累计保存此前any-hot/fatigue/H=.7/count轮次所需代码、测试、配置、结果表、研究与清理审计、当前索引，以及当前/直接H=.7/H1 v2三版发布压缩播放数据。当前三个gzip此前已跟踪，继续沿用既有发布资产方式。没有把tmp原始模拟数组、全部cache或约270MB原始run树整体加入Git。

Git恢复的是代码/配置/文档/静态播放检查点；**不是独立可移植的完整模拟备份**。机器清单逐路径记录52个本地必要依赖、合计157,198,946字节，创建时均存在且SHA已核验。这些被忽略文件保持原位，后续清理必须先迁移并验证或另获明确授权，不能按tmp名字删除。

关键依赖：当前retry的自有graph/R_base、manifest/source/result；H=.7父版对应文件和详细对照观察数据；首次导出失败run的graph/R_base/run_started供导出回归，以及其result供重试科学一致性门禁；p003/norm/any-hot v1/v2/H=.7的真实run_started/source_bundle供独立旧函数回归。当前与H=.7 annual gzip可由各自Git内发布资产按清单映射精确复制恢复；其他未入Git的输入/证据仍需本地清单文件。没有凭空生成缺失旧数据。

当前run无可选world_bindings缓存目录，实际使用自有R_base、已跟踪world_facts/world_priors与共享宗教映射参考。`.eu5-base`依赖仍按bootstrap和两根知识规则准备，不能把Git静态播放当完整输入来源。

`core.autocrlf=true`可能转换Git文本换行；不同平台/换行配置checkout后runtime原始字节SHA未必相同。科学身份以原run的raw source_bundle及observer_raw为准；必要时按真实归档恢复字节，不能回写旧manifest/hash冒充同一执行。

## 恢复与核验

可将tag检出到新的工作树核对代码与静态播放，避免重置当前成果。完整重现或测试前，先逐项核对机器清单中的本地依赖SHA与共享base。

```powershell
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
$env:PYTHONUTF8='1'
# 输入/初始化短检，不是新的完整历史验收；输出目录必须全新
& $env:EU5_PYTHON -m tools.obsession_sim.epsilon_experiment --reproduce-run tmp/obsession_market_count_full_20261114_retry1 --months 2 --out tmp/obsession_checkpoint_probe_new
# 正规完整候选入口；仅后续明确需要时执行，不能覆盖已有run
& $env:EU5_PYTHON -m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --candidate-protocol docs/design/obsession/experiments/market_hot_count/full_protocol_retry1.json --months 6000 --out tmp/obsession_checkpoint_full_new
```

[机制57](57_Market_Hot_Count_Input.md)保留公式/短检定义；原probe仍限1–24个月。旧current_working配置不代表此checkpoint。测试的原51项物理门禁及2项热供体/冷点整链导出回归、双根知识5项已有通过证据；本次只建checkpoint，不重跑6000月。

暂存检查的已知格式告警：历史Matplotlib生成`experiments/source_curve_review/source_and_neighbors.svg`含path坐标行尾空格。按审计决定保留原字节；这不是模型或结果错误，不为消除告警修改科学证据。
