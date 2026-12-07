# 47 当前基线、实验历史与原始结果清理

> 2026-11-13保留状态更新：本页结论与原执行日志保留，但相关旧大帧/月数组/播放已按新清单退役，小协议、source/result和测试证据按依赖保留。文中当时的“当前/保留”不等于现在仍可运行旧比较CLI。 新session以[56](56_Session_Handoff_20261113.md)和当前发布指针为准；本次91文件清理不同于47中的前次清理。

## 最新：低亲和咖啡已热持续试验 H=.7

已完成一轮6000月：仅固定宗教亲和<2且月初已经hot的咖啡点，正fatigue积累再乘.7；冷路径、Muslim直接算子、J=.18、any不叠、B/policy/source/remote保留，没有传统、恢复或新历史状态。

[本轮动画](http://127.0.0.1:8778/?v=be112ac5e80541df-hotH07&autoplay=1)＋[本轮完整35+8+7 benchmark表](experiments/hot_fatigue_duration/benchmarks.md)一起交付，并由[发布指针](experiments/current_published_run.json)绑定本run/前版/runtime/SHA。[H1修复v2](http://127.0.0.1:8778/any_hot_v2/)及其他四旧版本保留，旧页面请刷新。

London五邻hot423→586月、Lisbon276→372；Balkan峰48.62%→65.02%恢复同期半人口，意大利年度峰31.02%→38.68%仍不足。源584月与41点早期时序保持；全网远程/竞争仍会变。正式到达18→21/24、严格容差3不变、两倍容差12→14；恢复Balkan及英国茶接触/风尚，仍有3未达、2负约束与K失败。原点无晚热，亚丁晚热376→329个月。

细节见[55](55_Hot_Stage_Fatigue_Duration_Trial.md)及[协议](experiments/hot_fatigue_duration/protocol.json)、[对照](experiments/hot_fatigue_duration/comparison.json)、[验证](experiments/hot_fatigue_duration/validation.json)。未替换冻结工作基线，未通过历史或实机验收；本轮未做事件缓存，也不宣称性能已最优。

## 保留的H1回流传播修复对照

[54](54_Remote_Input_Neighbor_Propagation_Fix.md)保留输入双重竞争修复及真实落点/测试覆盖勘误；现在位于`any_hot_v2/`，科学数据与原日志不改。本轮以它作为前版，非更早norm。

## 保留的任一热邻v1原型

[53](53_Any_Hot_Adjacency_Prototype.md)记录原J=.18 any-hot规则及其局部阻断和全局取舍，现位于`any_hot_v1/`。其原科学结果/日志不改；验证段已补充当时80月fixture实际被裁为1月的勘误，不能用旧单步绿代替长期传播验收。

## 保留的连续邻接＋疲劳归一对照

[51](51_Coffee_Fatigue_Affinity_Normalization.md)的归一规则和历史科学结果保持，现位于`normalized_continuous/`；[52](52_Adjacency_Ignition_and_Surge_Timing.md)的41点耗时仅适用于该连续邻接版本，不能当新原型的点燃速度。

## 保留的p=.003原疲劳试验

[50](50_P003_Moderate_Slowdown_Trial.md)记录此前只把p降低20%的试验：源首圈24–25→27–28月，但覆盖23→21/24，Balkan/Guinea丢失同期半人口。此版本现位于`p003_original_fatigue/`，其科学数据保留原字节；下文p=.00375的结果、清理与精确复现记录属于更早的原对照基线。

状态：已完成2026-11-12清理。219/219清单目标已清除，剩余0；移除清单逻辑字节4,822,672,524（约4.491GiB，含准备smoke），不是宣称磁盘free_delta精确增加同值。原始执行/保留SHA/文件锁处置见cleanup_execution_20261112.json。

## 保留的p=.00375离线对照基线

p=.00375、T=.06、epsilon=.00175、retain、当前owner门控、contact_amount=28；6000月、同R世界seed0。模型没有新增地点状态。生产默认和冻结历史目标未改变，尚未完成历史验收。

当前完整run：tmp/obsession_epsilon00175_full_20261112。纯工作配置和绑定metadata：experiments/current_working_config.json、current_working_baseline.json。当前自包含结果摘要：experiments/epsilon_slowdown/current_summary.json；不读取旧baseline即可查看正式24fit、城市诊断、两区月峰与源/城市接力。8778现有回放只读当前3商品，不保留旧eps对照包；2026-11-13按用户要求改为全部地点可见，真实数据来自下述独立完整重放。

正式23/24到达、2/24容差内、8/24两倍容差内、order=.738095；仍缺coffee7意大利同步半人口。Venice单城1475.25已热，不能把该null写成城市未传播。三负约束仍是早期欧洲咖啡、早期东亚咖啡、安纳托利亚茶阶段3。

Balkan月峰55.830%（1540年8月），1535年1月首次过50%，累计84月；Guinea月峰53.119%（1551年12月），1550年2月首次过50%，连续43月。源热期569→645月，源/Lisbon/London首波全达，也门114点1600年后无hot。代价：Lisbon第一跳160→128月，吃回原41月减速中的32月；城市部分落点提前，日期8好8坏5同。详见46，不能称全面更优。

当前归档模拟已经完成，不是仍在计算：`completed.json` 记载 `months=6000`、`service_complete=true`，`result.json` 的 `end_month=6000`；三商品年度stage/x/fatigue/owner各501帧，覆盖month0至5999。`progress.json` 是中途周期快照，仍停5208月；应优先核对完成记录、结果和末帧，不能只据旧progress或进程是否存在判定完成。8778是读取这些预计算结果的静态HTTP服务，播放进度与模拟运行进度无关。

## 旧实验结论保留，原始结果已清理

|阶段|结论与取舍|
|---|---|
|09–29早期结构/事件/单波拟合|设计、协议与审计结论保留在原文；老raw/result/playback不再作为当前入口，未读出或重评留出成绩|
|35–36完整月度与p/T降速|去预算限流；.004/.06比.008/.10保住源/两城首波并降速，仍23/24、1tol、5个2tol、3违例；作为历史preset|
|37测量口径|冻结旧benchmark不改，建立独立诊断，城市阈值不能冒充区域半人口或历史首见|
|38输入28→14|覆盖23→22，丢cof4；局部源/两城仍能接力，但年代改善不足，未采纳|
|39–41无主走廊|1430年代Moscow茶来自Sarai ownership早跳与无主Siberia走廊；owner门控后改由英商contact约1601入城，3违例仍在|
|42–43疲劳保留|原也门1655/1829是低疲劳恢复后返回前沿重激发，不是源续供；retain抑制复燃，首轮保留，仍23/24|
|44 p调小|.0035确实慢但Lisbon首波480月0/5；.00375保5/5并将119→160月，空间同时覆盖两项未达，实际城市已热|
|45未达闭环|两区年度ever集合不变、热宽度近同而首达错峰；不改目标追分，建立空间曾覆盖/同时覆盖双诊断|
|46 epsilon减慢积累|唯一完整.00175使热期适度变长、两区重叠恢复、无复燃；同时吃回部分减速，采用为当前离线工作基线|

09–46文档全部保留。旧原始数据链接已统一标为“汇总保留，原始清理”；小protocol、primary脚本及两个core回归JSON锚点保留为输入/fixture例外，并非保留旧模拟大结果。

## 盘点与删除边界

本worktree非reparse的相关数据约4.541GiB；初提案223项，经保留源码审计备份及添加准备smoke后最终219项约4.491GiB；当前run/本地graph/单当前UI及必要小输入和审计备份约81MiB。精确路径/字节/原因和关键保留SHA见cleanup_plan。当前graph约10.51MiB位于obsession_real junction目标，observer输入worlds_round2亦为通向原项目的junction；junction及外部目标均保护，不纳入递归删除。

所有源码/测试fixture/冻结targets/.eu5-base/.git/src/scripts不删。旧清理actual/proposal/ps1是2026-11-11历史审计记录，本轮绝不执行或沿用其批准。与obsession无关tmp不动。删除前必须Resolve-Path验证当前绝对路径在本worktree内、无reparse/keep交叉，单一PowerShell Remove-Item -LiteralPath执行并记录；已按修订字面清单执行，无root外/非清单删除。

## 原p=.00375基线独立复现与检查

在仓库根目录使用eu5解释器启动独立复现（默认6000月，输出目录必须新建）：

```powershell
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
$env:PYTHONUTF8='1'
& $env:EU5_PYTHON -m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --out tmp/obsession_unmasked_reproduction
```

可加`--months 2`作短检，已有run_started的输出目录拒绝覆盖。显式读取工作配置、当前run本地inputs/graph/eu5_1337.json、inputs/R_base.json、当前world_bindings和保留的冻结facts/priors/faiths。提供保存快照时跳过observer glob与historical_base重建，不依赖旧p00375结果或observer导出。

旧SingleWave/比较CLI源码保留为历史入口，若原始数据已清理不可直接运行；不为它们伪造旧baseline。原current run source_bundle/runner_executed/config/results原文保留；loader/orchestration改动使当前runtime hash不同，物理核心未改，不修改原hash冒充原执行代码。

2026-11-12清理时记录：102项相关测试与33 subtests通过（另有主审独立74项通过）；当时两月重放world/graph/config完全一致，3商品frame0 stages/x/f/owner逐项相同。删后再次初始化当前loader，world/graph/config匹配、R_base字节未改；8778 HTTP200、3商品501帧，旧baseline_coffee返回404。当时未重新跑6000月，也无留下新的独立smoke结果目录；11月13日完整重放见下节。

17项准备后关键SHA在删除后全核对。随后当前metadata仅主动加入“清理完成/删后重放检查”状态，其前后SHA及原因独立记录，16项不可变模拟/输入数据SHA仍一致。最终manifest另存执行时原文及SHA，不能把最后一次只删1个锁文件的deleted_count当成总量；累计已清219项。free_space_delta_estimate仅最后一次尝试，不代表总物理回收。

8775/8776/8777按PID与绝对目录核验后停止；唯一锁文件no_expiry_light.html由Restart Manager确认50556旧8766只读HTTP server持有，再核CIM命令后仅停该进程并删最后一项。8778保留，8772–8774及其余未列入停止清单的进程保持，未安装psutil或改全局设置。

复现输入例外：源码/tests/fixtures、冻结5文件、primary实验脚本/README、小protocol与selected输入、test_core两JSON锚点、test_server immunity_lock_viz保留。所有*_baseline*源码审计原文备份保留；外部obsession_real/worlds_round2 junction和目标未动。本轮清理审计JSON/PowerShell留作当前操作记录，不复用2026-11-11旧清单。

## 2026-11-13 全部地点可见与完整重放

用户明确要求取消动画的留出显示遮罩。旧年度导出已把遮区x/f置0、owner设-1，不能只去掉前端遮罩，否则会把占位值误当真实模拟。现以同一工作配置、R世界/graph、seed0在 `tmp/obsession_unmasked_playback_20261113` 独立重放完整6000月，未改模型、参数、目标、人口分母或fit-only评分；原归档run及绑定metadata/hash不覆盖。

[已发布显示验证](experiments/epsilon_slowdown/replay/baseline/validation.json)及新run的 `display_validation.json` 记录：科学result精确一致（仅排除耗时和源码派生metadata）、非源码identity一致；三商品501帧覆盖month0至5999，旧可见区x/f/owner/stage逐值相同，固定习俗和也门114点月观测也相同。咖啡/茶/烟草原遮827/604/1321点现使用真实重放值，`masked_nodes`均为空，恢复样本已记录。这不是声称旧遮区真值有旧逐帧数据可比，而是依据同配置完整重放恢复显示。

新旧runtime/source_bundle与observer身份分别记录；原metadata的loader SHA和11月12日复现记录仍作为历史证据保留，不回写为新hash。科学结果一致不要求新result文件字节hash与旧文件相同。

`unmasked_replay_build` 先对上述结果和年度帧校验，再构建新run的 `replay/`；默认仅staging，显式 `--publish` 才更新8778目录，并将原播放备份到新run的 `original_replay/`：

```powershell
& $env:EU5_PYTHON -m tools.obsession_sim.unmasked_replay_build --run tmp/obsession_unmasked_reproduction
# 校验通过并需要更新当前播放时，在同命令末尾加 --publish
```

该次原p=.00375全量显示现保留在8778/baseline，旧页面需刷新；缓存版本为 `7c0f9cd168f97396-full`。 发布后HTTP检查确认index/map/三商品共5文件均200且SHA匹配；实际浏览器切换三商品均501帧、无页面错误，Paris/Venice/Cairo可查看真实非零强度/疲劳及有效owner，Venice hover完整显示。浏览器记录与截图保存于新run的 `browser_validation.json` 和 `unmasked_coffee_browser.png`。取消的是留出显示限制，无主地隔断、固定习俗及法兰西/意大利/伊比利亚基督教酒背景30等物理规则保持。显示原留出地区已经改变“是否暴露”的事实，因此不能继续宣称其未被查看；正式分数仍仅拟合集，未新增留出评分，也未通过历史或生产验收。

## 配置披露与模型边界

2026-11-13文档核对：当前 `current_working_config.json` 的 `manual_constants` 是继承自历史轮次的来源披露，四项值未随后续实验更新。运行读取实际 `fixed` 字段；它们也与当前完整run的manifest配置一致。

|字段|历史manual_constants披露|当前fixed实际值|
|---|---:|---:|
|`fixed.aggregate_slices`|12|1|
|`fixed.origin_amount`|0.5|2.0|
|`fixed.contact_amount`|7|28.0|
|`fixed.event_country_slice`|16|1|

本次仅在非冻结文档记录差异，不修改当前配置、manifest、原run或其绑定hash。以后新增候选配置应同步披露实际值及变更来源，保留当前归档身份。

“模型没有新增地点状态”仅指46的epsilon单因素改动相对父基线没有增加字段。当前local_excitable模型已有每地点额外fatigue数组，替代旧rho/国家时钟损耗；尚未满足生产单x约束。当前calendar_fifo也取消U准入限流，抽象U统计不是实测Jomini耗时，不代表预算达标或已完成玩法、实机性能验收。

## 下一轮诊断计划与验收边界

以下因果诊断和机制对照仍待做。本次仅为取消显示遮罩完成同基线重放和验证，没有改机制或重评分。

1. 先记录三条负约束的首次输入、实际落地、达到目标阈值的月份及邻接/商人/领地通道贡献，分清“落地早”和“落地后铺开快”。远程通道过强、距离机制不足等只是待检验假设，不预先认定根因，也不据此直接新增地域系数。
2. coffee7分别核对城市首落、区域空间曾覆盖、同期hot人口峰值与时间队列。Venice已热不等于意大利同时半人口达标；旧年度帧曾受holdout显示遮罩；本次完整重放已恢复意大利等全部地点，现可用于诊断观察。年度帧仍不足以声称精确月峰或证明错峰根因；若需精确月度聚合，应另加只读观察器。显示全部地点与评分只用fit不同，不为此读取或计算留出目标成绩。
3. 观测支持具体机制后，预登记一个最小单因素配对实验，固定世界、seed、其余参数、目标阈值、年份、人口分母与评分方式。不直接继续全局扫描p/epsilon；降低epsilon已证明会延长热期并抵消部分减速。
4. 候选先在同R世界seed0核查：三条负约束减少且无新增、已有23项到达不丢、Balkan与Guinea同期hot人口仍达到50%、源/Lisbon/London首轮接力保留、也门114点1600年后无月末hot。分别报告首落日期、局部扩张、误差改善/恶化和未达项；达不到这些边界就如实标记取舍，不能称全面改进。再决定是否做多种子稳健性诊断。

上述是候选实验的局部回归条件，不等于正式历史闸门。完整历史验收仍依照冻结标准，负约束必须为0，并补足相应矩阵/种子要求；本次不启用留出评分，也不修改冻结标准。
