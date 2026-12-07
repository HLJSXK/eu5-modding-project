# 新session交接：当前H=.7与数据整理

2026-11-13。**权威当前版本见current_published_run，不要把冻结的current_working当最新试验。** 本稿供新session接续，历史研究不在此重抄。

<!-- cleanup-status -->
**本轮清理与删后验证已完成。** [执行计划原文](cleanup_20261113/plan.json)、[实际删除收据](cleanup_20261113/retired_files.json)、[删后验证](cleanup_20261113/post_cleanup_validation.json)为权威记录：91个批准文件删除，失败0，逻辑字节504,387,874（481.02MiB），不是磁盘空闲精确增量。原计划Keep清单保留242文件/247,650,143B（约236.18MiB）；另新增约10.51MiB自有图及验证/文档，非当前目录总占用。本次是11月13日新清理，不执行47所载11月12日旧清单。

最新H原33项仍在且核心科学身份未改，直接v2原33项逐SHA一致；最新已补自有graph（SHA885eb044…）。删后30门禁、2个saved-loader测试、独立两月输入/身份及三商品frame0逐项比较通过，**未重新跑6000月**。当前/H1对照的数据与完整50表均HTTP200且hash匹配；四旧页只保退役提示（200），旧数据请求404。junction、活动服务日志和无关QA未动。准备证据见[dependency_preparation](cleanup_20261113/dependency_preparation.json)及[reproduction_validation](cleanup_20261113/reproduction_validation.json)。
<!-- /cleanup-status -->

## 先进入正确工作树

- 工作树：`C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project`，分支`codex/obsession`；当前HEAD `9aca545d`，本轮代码、测试、报告、页面和配置有大量未提交/未跟踪修改。
- 不要切回原项目目录继续写，也不要用git clean/reset清掉本轮成果。本任务不提交Git。
- 启动顺序：先读`.eu5-base/CLAUDE.md`和`.eu5-base/AGENTS.md`，再本地CLAUDE/AGENTS、两根BRIEF，最后本文、55和当前逐条表；共享与本地规则累加。

```powershell
Set-Location 'C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project'
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
$env:PYTHONUTF8='1'
& $env:EU5_PYTHON scripts/ai_context.py --files docs/design/obsession/56_Session_Handoff_20261113.md tools/obsession_sim/local_excitable.py tools/obsession_sim/structural.py
```

继承用户已明确的工作方式：主代理规划/审计，具体代码、模拟、数据整理和文档执行交GPT-6.1 Sol；动画的可见交付确认由主代理负责。每轮主动交动画＋完整50条表及前版差异，不等用户再次要求。机制适用范围应先由源码/数据自行核查（如Catholic与Orthodox同型问题一起处理），不要把本可作出的技术判断丢给用户多选；只有真正的用户偏好缺失才澄清。用户新指令优先。本轮只准备新session，不自动create_thread或提交Git。

## 当前事实与身份

[发布指针](experiments/current_published_run.json)绑定最新H试验、直接v2对照、runtime/result/source SHA及完整表；不是“已验收工作基线”。

- 当前：`tmp/obsession_coffee_hot_duration_full_20261113`；对照：`tmp/obsession_coffee_any_hot_fix_full_20261113`。两者均6000月，R/S/seed0，fit-only；不是多世界/多种子矩阵。
- 当前runtime：`625a5c7fb6d2c13dbe38a4be827924ddaa8e79e00bf84d40069447b858c99ee4`。
- 当前result SHA：`be112ac5e80541df0401b4c9163d8563b205c69b1f1c962ee72705d7d50f44d3`。原执行源码/source_bundle及观察器身份以run内归档为准，不能改hash冒充新执行。
- [本轮机制/结果55](55_Hot_Stage_Fatigue_Duration_Trial.md)、[完整35里程碑＋8negative＋7K表](experiments/hot_fatigue_duration/benchmarks.md)、[配对机器数据](experiments/hot_fatigue_duration/comparison.json)、[验证](experiments/hot_fatigue_duration/validation.json)。

咖啡采用any-hot v2：月初effective x≥20、有主、非禁传播习俗点的资格冻结；任一合格热邻仅给一份baseJ=.18，不叠多邻，不直接设接收点20。J独立于咖啡p，接收亲和/policy保留；暴露不再额外÷B，**本地反应和market internal仍保留B**。source每月2/240月、remote28及其他输入独立保留。茶/烟草仍连续邻接p=.003。

仅coffee固定宗教亲和<2（Christian/default），且月初自身已hot时，正fatigue积累再乘H=.7；Muslim直接算子仍1。冷态至首次hot当月在相同强迫输入下x/f精确同旧，不能扩大为全网首达不变。f仍retain、不会恢复，没有传统、强度下限或新热历史状态，也未事件化notify。

正式24项：21到达，3严格tol、14累计2tol；互斥为3/11/7/3。恢复Balkan、英国茶接触/风尚；仍缺Italy coffee7、北欧tea11、Guinea tobacco9。Balkan精确月峰65.02%；Italy年度峰38.68%、曾hot95.71%，主要仍不同步，不能说没传入。Adan晚期再热329个月仍在，源无晚期hot。2negative及K1/K2/K5仍失败。C、holdout和input不评分不等失败，也不宣称未被视觉暴露。

## 保留与退役边界

实际保留最新H完整结果与直接v2完整对照，以及两版图和完整表，支持真实配对。最新H已保存自己的graph/R_base/world_bindings，独立入口不借旧原始模拟或observer导出。播放目录虽沿用`experiments/epsilon_slowdown/replay`旧名称，里面是当前H与v2有效数据，不可按目录名当旧缓存删除。

原epsilon保留关键saved inputs、manifest、source_bundle/result小证据；p003/norm/v1/unmasked保留门禁所需的run_started/source_bundle/result等小档案。它们是实际旧函数的独立测试参照，不可用新函数伪造。旧大annual、monthly数组、重复inputs、旧trace npz及baseline/p003_original_fatigue/normalized_continuous/any_hot_v1四个播放大包已按批准清单退役；历史报告、small protocol/config、源码与fixtures保留。

保护`.git`、`.eu5-base`、`src`、`scripts`、全部代码/文档、无关tmp；`obsession_real`与`obsession_worlds_round2`等junction及外部目标不递归删除。删除仅限主审批准、已核绝对路径的字面清单。旧比较CLI依赖退休raw时不能直接运行；不要为了让它运行而伪造旧baseline或改旧protocol/hash。

## 最小验证、复现与播放

先做小fixture门禁，不是新世界试验：

```powershell
& $env:EU5_PYTHON -m tools.obsession_sim.remote_propagation_acceptance --receipt tmp/session_handoff_check/acceptance.json
```

当前要求原18＋hot12＝30实跑、零skip/xfail/deselection；实际月序80/360/900/1400与局部1600完整，收据绑定当前runtime和三份测试SHA。

独立入口已完成删后两月短检，读取最新run自己的保存输入。新session如需输入/初始化检查，使用全新输出目录；**不是自动启动完整新试验**：

```powershell
& $env:EU5_PYTHON -m tools.obsession_sim.epsilon_experiment --reproduce-run tmp/obsession_coffee_hot_duration_full_20261113 --months 2 --out tmp/obsession_next_session_probe
```

`--months 2`只是输入/初始化短检，不证明完整长期重放。以后用户明确要求完整复现时去掉该参数，默认6000月，仍须动画＋完整表交付。旧`--current`仍指冻结p=.00375实验，不代表当前H配置。新loader SHA为`c6d2febee991c938f6ccc8f92258c5ddd787427ffc02af99ef1637857aa0f634`，与旧执行观察器身份分开记录；物理runtime仍625a5c7f…，原manifest/result/source_bundle/hash未回写。`--reproduce-run`不与`--current`或`--candidate-protocol`混用。

[当前动画](http://127.0.0.1:8778/?v=be112ac5e80541df-hotH07&autoplay=1)与[直接v2对照](http://127.0.0.1:8778/any_hot_v2/)为当前两个有效版本。8778已有相同绝对目录服务时直接使用；仅服务未运行且端口空闲时，在本工作树根启动：

```powershell
& $env:EU5_PYTHON -m http.server 8778 --bind 127.0.0.1 --directory docs/design/obsession/experiments/epsilon_slowdown/replay
```

## 关键教训与下一步

- 留出mask曾把导出x/f清零；后来已用真实完整重放恢复全显示。不能仅去前端遮罩就把伪0当真值。当前全显示不等于留出已评分。
- 连续Σp*x改为any固定一份，是新模型非等价优化；月快照有O(N)成本，原月度notify/O(E)pull仍在，U和walltime不能证明Jomini最优。
- v1回流并未普遍丢队列：London原能扩，Lisbon/Venice被暴露与本地双B压到低态。v2仅纠正暴露；真实contact与ownership分开记录，不能都叫商人。
- 旧“80月兼容”实际被单帧O时间线裁为1月；还有过新函数÷1自比的伪兼容风险。现在必须实际长窗、真实归档旧函数对照，先红后绿；未知来源不能插成伪外部入口。54记录了勘误。
- 每轮full必须动画＋完整50条表一起交付，绑定同run/current指针并比较前版，摘要不能替代逐条表。主代理主动打开可见播放；connector queued不是展示成功。Windows已证可在用户可见桌面启动授权浏览器，再只核本轮匹配标题/可见窗口。不要扫描无关窗口，也不要重复征询该偏好。
- 年度帧不能插值成精确月寿命；52的41点耗时属于当时连续模型，不能当当前全图平均。月初hot分期不同于此前未采用的随意f≥.1门槛。

下一session先读本次删后审计、current指针和30门禁，再根据用户下一目标决定工作。H延热目标已实现，不要自动再扫H/J/p或改冻结target追分。若继续诊断，优先分清Italy时间重叠、北欧茶路径/竞争、Guinea烟草的独立问题；咖啡改动不直接修烟草。保留全网反馈与Adan再热未决项。传统、疲劳恢复、事件缓存、实机实现与性能验收均未完成；它们是当前边界，不是禁止用户未来另行授权的新方向。
