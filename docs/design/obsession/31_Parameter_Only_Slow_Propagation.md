# 31 地方动力学仅调参：慢传播窗与剩余瓶颈

> 原始数据保留状态：本页旧run/回放/raw结果已清理，结论与关键数值保留；旧数据链接仅作历史记录（小协议/测试fixture例外）。当前结果与复现入口见[47](47_Current_State_and_Experiment_History.md)。


日期：2026-11-11。**离线诊断完成；未部署玩法、未通过历史/成本benchmark，未提交Git。**

## 结论与已落实的参数

当前已探索范围内，优先保留 `p=.008、local_excitable_T=.10、local_excitable_eps=.002、h=.5、β=0` 作为离线折中对照。仅相对β0 p024直接基线修改p和T；先占、茶咖啡竞争、外部输入、习俗、世界事实、历史目标和评分均保持原样。完整可运行配置在[参数文件](experiments/parameter_tuning/selected_config.json)，没有覆盖冻结的`structural_config.json`或旧`selected_params.json`。

这组数值能在相同小网络上把有限脉冲接力放慢约1.56–2倍且最终退潮；seed0全球历史命中也有改善。不过全球到达由21/24降至20/24，另两seed为20/24、18/24，高聚类网络的集体弱输入仍会点火。**找到的是有限慢传播窗，不是历史瓶颈的通用解。**

保留 `p=.0048、T=.08、eps=.002` 为更弱扰动不易点火、但覆盖更少的对照。`p=.008/T=.12`丢覆盖且历史更差；最终`p=.01/T=.10`没有恢复北德咖啡、命中变差、集体弱输入更易点火，因此不优先。β2仍是之前失败对照，没有作为本轮起点。

## 真实地图动态回放

[打开推荐配置回放](http://127.0.0.1:8772/)（本地服务运行时）。[轻量HTML](experiments/parameter_tuning/replay/index.html)约12.5KB，地图与每商品帧以gzip按需加载；默认p=.008/T=.10/eps=.002/β0，可切换咖啡、茶、烟草与原p024基线，提供播放/暂停、年份滑块、缩放和平移。

独立namespace `tmp/obsession_parameter_p008_T010_replay_20261111`重跑6000月，用原Experiment.one(frames=0)和只读月末观察器直接录年度x/f；未生成巨型嵌入式HTML。除elapsed/cache_file/code_snapshot三项元数据外，结果所有字段与原推荐frames0运行严格相等。各商品501帧、20893节点，月份0..5988步12及5999；最终显示1836年12月末，观察边界为1837。

推荐x以uint16存储，步长100/65535≈.001526，编码误差≤50/65535≈.000763；f量化1/255。旧p024只保留强度分档，没有连续x，界面明确区分。斜纹为固定开局习俗（茶2833、烟草37节点）；灰色为留出屏蔽，优先隐藏x/f。咖啡源node7348、month1319。数据/源hash、帧/习俗/掩码及原基线帧一致检查通过，见[validation.json](experiments/parameter_tuning/replay/validation.json)。这是离线实图模拟，未做游戏运行验证；浏览器可视检查因工具环境未能完成，不把HTTP200当作渲染证明。

当前loopback服务保留运行；未来关闭后可恢复，无需重新模拟：

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -m http.server 8772 --bind 127.0.0.1 --directory 'C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project/docs/design/obsession/experiments/parameter_tuning/replay'
```

## 完整全球对照

每行6000月、S×R、seed0、fit_only、omit_wc，同一世界hash和24个A/B拟合目标；C级起源不进24分母，留出成绩未读取。不是30种子正式拟合/验收。

|p / T / eps|到达/24|容差 / 2tol命中|次序|负约束|峰U|总U|
|---|---:|---:|---:|---:|---:|---:|
|.024 / .20 / .002 基线|21|1 / 2|.607143|4|4,302,995|19,064,416,602|
|.0048 / .08 / .002|18|1 / 4|.607143|3|3,990,858|15,457,324,923|
|.008 / .12 / .002|17|0 / 3|.595238|3|4,136,108|16,412,253,177|
|.008 / .10 / .002 优先对照|20|2 / 5|.642857|3|4,249,394|17,538,472,942|
|.010 / .10 / .002|20|1 / 2|.642857|3|4,301,585|18,295,996,308|

`p=.008/T=.10`的seed0仍未达coffee4巴尔干、coffee7意大利风尚、coffee12北德、tobacco5日本；前三者中的北德是相对基线新增的缺失。英国咖啡1700.5对1655偏晚，低地1665正中；茶七个目标仍普遍早约210–298年。没有改城市标签/region判定来掩盖缺失，也没有消除先占来抬高成绩。

|现有诊断中位量|基线p=.024/T=.20|p=.008/T=.10|
|---|---:|---:|
|咖啡V_land / C50|1.419 / .338|.791 / .210|
|茶V_land / C50|1.500 / .346|.778 / .298|
|烟草V_land / C50|1.091 / .450|.629 / .381|

V_land是原定义下抽样的接力速度，不是所有边的最大速度；不能把这些数值当作全网每条传播路径统一按比例变慢。完整精确值、逐靶结果、hash和各run终态在[summary.json](experiments/parameter_tuning/summary.json)。

## 三seed敏感性

以下仅为同一 `p=.008/T=.10/eps=.002` 的候选敏感性。未额外跑p024配对seed1/2，因此**不声称多种子相对基线改善或鲁棒最佳**。

|seed|到达/24|容差 / 2tol|次序|负约束|
|---|---:|---:|---:|---:|
|0|20|2 / 5|.642857|3|
|1|20|1 / 4|.654762|3|
|2|18|1 / 4|.595238|2|
|三次中位数|20|1 / 4|.642857|3|

seed2额外丢英国/低地咖啡，且次序低于.60。三个种子只能描述所观察的敏感性，不能代替正式30种子、矩阵与独立审计闸门。

## 原模拟器微网证据与失效边界

直接运行原StructuralRun、原FIFO、原calendar reaction，不用替代方程当行为证据。13节点，链、12叶星、两个6节点团经单桥再接末端的高聚类瓶颈；同一国/市场，Sunni/Christian地方亲和分别2/.8。标准场景仅一次咖啡+28；完整机制仍含市场反馈，另有显式internal_rate=0、lambda_contact=0、lambda_ownership=0的邻接隔离诊断。微网无原料和外国商人，自然没有起源/远距结构输入。全网不使用这些消融。

以下为完整机制+28有限脉冲的最后首次x>=20月份；各成功行到1200月均全退至0。

|拓扑/地方宗教|p=.024 T=.20|p=.008 T=.10|p=.01 T=.10|
|---|---:|---:|---:|
|链/Sunni|82|141|119|
|链/Christian|280|445|354|
|星/Sunni|7|12|10|
|星/Christian|23|36|29|
|瓶颈/Sunni|21|42|35|
|瓶颈/Christian|69|121|98|

`p=.008/T=.10`六场景均13/13到达，源峰后降20以下分别446/160、473/197、563/187月，1200月全灭，没有靠无限源。`p=.0048/T=.08`邻接隔离中六场景也全13/13，末端208/657、17/52、62/189月，1200月全灭；`p=.0048/T=.12`在Christian链/星只1/13、瓶颈6/13，参数窗有限。

强茶先占：动态茶70覆盖全域时，基线及所有候选都只在咖啡外注入点瞬时越20，其他12点均未接力。不能声称解决强先占。降低eps无法恢复被先占消灭的高态分支。

有限弱扰动：无持续源、去掉市场/远距反馈、每地点均匀x=2（高于delta=.01写入deadband的有效量级、低于各局部T*100）的六情境中：

- 仅 `p=.0048/T=.08` 在全部六情境不越20，最大x约2.475，1200月全灭。
- `p=.008/T=.10`在Sunni高聚类瓶颈13/13点火，最后到达125月，源真实峰约129月；其余五情境不点火。
- `p=.01/T=.10`同一瓶颈13/13点火，最后到达49月，源峰46月；其余五情境不点火。
- 原p024同一瓶颈26月点火。上述点火波都随后退潮，1200月末全灭；退潮不等于具备弱扰动保护。

这些只是有限图/有限幅度诊断，不证明任意图数学零态稳定。旧x=.001测试受deadband影响，不能证明稳定。真实地图20893节点、平均度4.859、最大度10；多个热邻、强亲和、密集子图仍会加速，不存在本轮已经证明的通用慢速保证。

## 为什么参数能部分解耦

无先占/疲劳/政策的弱态近似，恒输入需越过 `max[0<=z<=T] z(1-z)(T-z)` 才消除低态瓶颈：T=.2约.00903，T=.08约.001537，T=.12约.00338。降低p同时降低T可减少每月输入并降低点火障碍；这解释搜索方向，不替代原模拟器结果。初始28已高于旧T*100=20，降低T并未改变这次外注入是否直接跨局部门槛，但扩大了较小累积输入的点火机会。

eps控制疲劳积累和源脉冲寿命；趋零可能把慢传播变成长时间占据。28配置探索网格中eps=.0005普遍在1200月仍热，未选用。高态局部恢复又要求 `f+B/100 < A*(1-T)^2/4` 才可能成立；强先占可在f=0时也消灭正恢复区。p/T/eps不能保证所有竞争环境都接力。

## 成本、退潮和引擎边界

所有全网候选6000月均预算失败。保留480000原传播调度，额外reaction全额记U；这是公开原语账单，不是实测Jomini指令或CPU。较少U也伴随更少覆盖，不能单独称成本优化成功。额外地点f是此前用户授权的离线探索状态，游戏one-x约束仍未解决。

微网有限源后全灭不等于全网已全退。p=.008/T=.10 seed0在6000月仍有咖啡1147成员（16饱和）、茶4291成员、烟草1364成员，含固定习俗；真实世界继续有市场/结构输入。未单独关闭全部外供，不能将终态唯一归因永久高态。没有游戏内验证，没有部署src/GUI，没有正式通过任何L1/L2/L3。

## 复现、来源与验证

工作位置仍为obsession工作树，所有旧dirty、junction、旧实验保留。本轮新授权覆盖30交接的“不继续搜索”旧约定；没有自动提交/部署/归档/清理。

```powershell
$env:PYTHONUTF8='1'
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
& $env:EU5_PYTHON -m tools.obsession_sim.parameter_diagnostics --suite finalcheck --out tmp/obsession_parameter_finalcheck_pair_bound_20261111.json
& $env:EU5_PYTHON -m tools.obsession_sim.parameter_experiment --p .008 --threshold .10 --out tmp/obsession_parameter_p008_T010_e002_20261111
# seed1/2分别加 --seed 1/2，并使用各自seed1/seed2独立out。
& $env:EU5_PYTHON -m pytest tools/obsession_sim/test_local_excitable.py tools/obsession_sim/test_structural.py -q -p no:cacheprovider --basetemp tmp/parameter_pytest_20261111_1
& $env:EU5_PYTHON -m pytest .eu5-base/scripts/test_ai_context_tasks.py -q -p no:cacheprovider --basetemp tmp/parameter_knowledge_pytest_20261111_1
& $env:EU5_PYTHON scripts/validate.py --changed
```

85项模型回归通过；共享双root上下文测试5项/10子测试通过；validate无改动mod文件；新工具语法检查通过。首次默认pytest临时目录权限造成4项setup error，改用新worktree basetemp后85/85。再次验证应选全新basetemp，避免pytest清理已有实验目录。

[configs.json](experiments/parameter_tuning/configs.json)保存基线与6次新全球run的实际配置/差异/manifest hash，[selected_config.json](experiments/parameter_tuning/selected_config.json)保存优先离线配置，[micro_summary.json](experiments/parameter_tuning/micro_summary.json)保存关键微网数据、hash和配置重建规则。raw JSON、全部runtime/runner源码快照仍在各tmp namespace。7次全球run的每份runtime源SHA和合成hash、runner源SHA均最终复核通过；每次6000月，新增6run实耗约551–620秒/次，部分并行。

微网`*_bound_20261111.json`旁`.sources.json`保存实际诊断源及17份runtime源；原28×6探索网格和第一次adversarial/isolation只留部分来源，不伪称其有后补源码绑定。首次单快照O世界误跑1月的无效结果未参与选择，已改R且断言len(trace)==months。关键结果均以bound版本重跑。首个全网runner在启动后按launch SHA核对未变并归档；中间两run源码归档的CRLF规范化已从与启动SHA一致的raw bytes恢复，带capture_note；最终runner改用read_bytes.decode避免该问题。没有改变运行中的代码。

本轮只新增parameter_diagnostics.py、parameter_experiment.py、本文及parameter_tuning四个小型artifact；README/PROJECT_OVERVIEW追加工具路由并生成BRIEF。原local_excitable等实现与原dirty不算本轮成果。single_wave_fit.py仅被读取/归档，未写入或回滚；其现有raw SHA与三次早期归档一致，git diff为空而status可仍有EOL提示，未擅自归因或修整。
