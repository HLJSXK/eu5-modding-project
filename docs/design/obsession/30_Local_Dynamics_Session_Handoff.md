# 30 地方动力学离线实验交接

> 原始数据保留状态：本页旧run/回放/raw结果已清理，结论与关键数值保留；旧数据链接仅作历史记录（小协议/测试fixture例外）。当前结果与复现入口见[47](47_Current_State_and_Experiment_History.md)。


更新：2026-11-11。**本会话已结束；尚未部署玩法、未正式通过 benchmark，也未提交 Git。最新 β2 是失败对照，不是推荐默认。**

## 工作位置与协作约定

- 工作树：`C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project`，分支 `codex/obsession`。保留全部未提交修改；不要在源工作区误操作。
- 源仓库：`C:/Users/Hades/Documents/code/eu5-modding-project`。当前工作树的 `.eu5-base`、`tmp/obsession_real`、`tmp/obsession_worlds_round2` 是 junction，后两者复用源仓库输入。
- 用户偏好：主代理只规划、编排和审计；具体代码、实验与操作交给 `gpt-6.1-sol`。不得自动提交、发布、部署或继续参数搜索。
- 原游戏实现目标仍是地点×商品一个持久 `x`＋暂存队列指针。用户只为本轮离线原型明确授权额外地方疲劳 `f`，**不表示游戏 one-x 约束已解决**。

## 当前模型及决策

原结构模型没有独立本地正强化：`rho*x + 邻接 + 已成员市场反馈 + 外部输入`。道路加权早在23中删除，邻接/海峡权均1；商人是常驻份额触发首都/市场中心注入，不是沿可见贸易路线移动。

本轮依次隔离了商品窗口、国家时钟和本地反应，旧结果全部保留：

1. 29是2026-11-04最后登记拟合：单波、1200月商品窗口、统一退潮。简单关 `uniform_ebb` 会恢复多波/国家续期，用户不接受此混合变化。
2. 新增 `allow_wave_reopen`，缺省 `not uniform_ebb` 保持旧行为；显式false允许单波但国家自然退潮。商品截止会停止地点更新，造成里斯本1547–1641冻结，直至1642国别退潮。
3. `disable_wave_expiry=true` 令商品 `wave_end=null`，不是设一个巨大期限；此时仍保留国家首次触达1200+240月上限／全国流行后240月退潮。
4. `local_excitable=true` 才替换旧 `rho/rho_scale` 日常损耗及国家强制退潮、settle与拒收；新增逐地点 `f`。固定习俗区域仍冻结、拒收输入。反应每个日历月一次，h=.5两同步子步，外部输入仍按原队列通道另加。

令 `z=x/100`，T=.2、eps=.002（**未校准假设：1时间单位=1游戏月**）：

```text
g0 = z*(1-z)*(z-T)
A = 原地方亲和*政策倍率/(1+B)
dz = A*max(g0,0) + ban*(min(g0,0)-f*z-B*z/100)
df = eps*(z-f)
β2: s = 1/(1+2*max(0,(z-T)/(1-T)))
      dz与df同时乘每子步旧z算出的s；外部输入不乘s。
```

B为原先占：咖啡/茶互取另一商品国家均值和静态酒类背景的较大值，超过20部分乘preemption；**不含烟草**。地方宗教亲和与国家宗教的远距风险率亲和不是一回事。β0保持此前算式和U路径。弱态 z<=T 原速；β2只延长局部高态，不保证全球传播按同倍数变慢。

低强度持续输入可维持低态；孤点足量刺激可单脉冲后回落，不能只用线性`(r-d)x`解释初始门槛。微实验脚本与JSON均在本工作树 `tmp/` 保留，参数为数学示意而非历史拟合。

## 完成的全球对照

全部为6000月、S×R、seed0、fit_only、omit_wc；未重新拟合，未读留出成绩。计分分母为24个A/B拟合目标，不包含C级起源／开局习俗／排除项。表中数字为**单次运行**，不是30种子中位数。

| 数据目录（均在tmp/） | 到达/24 | tol / 2tol命中 | 次序 | 负约束 | 峰U |
|---|---:|---:|---:|---:|---:|
| obsession_no_wave_expiry_20261111 |19|5 / 9|.690476|2|479995|
| obsession_local_excitable_v2_20261111（原小剂量） |0|0 / 0|0|0|724760|
| obsession_local_excitable_input4x_20261111 |1|0 / 1|.095238|0|765870|
| obsession_local_input4x_p024_20261111 |21|1 / 2|.607143|4|4302995|
| obsession_local_p024_beta2_20261111 |15|2 / 3|.345238|3|3794626|

小剂量为origin=.5/月、contact/ownership=7/次；用户明确增大为2/月和28/次，随后只把p=.00479473改为.024（约5倍）；最新再仅新增β2。T/eps/h及世界/目标不变。p024恢复接力但多数历史年份过早；β2的9个咖啡目标全部未到达，茶7、烟草8到达。

本地反应采用公开原语U账单，非实测Jomini指令/CPU时间。为完成行为观察保留原传播480000调度额度，额外reaction全计总账；地方f各版6000月全部越界，`budget_pass=false`。β2总U16609966544，其中reaction14062088661、其余2547877883，队列峰延迟5月；成本降低伴随咖啡熄灭，不能称优化成功。p024总U19064416602，峰延迟同为5月。

## 最重要的新发现

- p024原曲线：君士坦丁堡1463年3月达到20，锡利夫里/恰塔尔贾1464年12月、于斯屈达尔1465年3月达到20，邻接接力成立；年度1477/1478起降回20以下。
- β2不是这些地点简单更晚：四城从未触达。咖啡源仍为al_mukha节点7348、1319月激活；唯一热源1450年7月达到20、1454年7月70，未达100，周边只维持1–20。
- 同一1445–1467咖啡发源窗口，原曲线YEM茶为0；β2源和四邻居茶长期70–100。用年度分档与固定人口得到的YEM茶加权均值**下界**1445为71.11、1447为87.51、1460为95.50（无屏蔽地点）。支持茶先占压咖啡的路径；没有单独消融，不能唯一量化原因或把下界当精确连续均值。
- `coffee_4`名为君士坦丁堡，但实际判整个 `balkan_region` 360地点至少50%人口达到x>=20；城市达标不等于该目标达标。曾讨论范围不匹配，**未修改目标**。
- 正式S×R L1组件要求次序>=.60且负约束0；26/29的.5/.7也是选参归一化参考，不能混成S×R L1。L1/L2/L3还需各自矩阵与30种子／独立审计，当前均不能宣布通过。旧L2的百年商品窗工程条件已被用户在观察变体中主动取消。

## 来源与保留依赖

最新共同世界hash：`2cd48a8d6784811dc3193354262d27732659d9cd90f1f2bdc22f0f3c2baf55cd`。

- p024 runtime：`6f00d7b02a55d7ffe963bd8975307640f6a8d67159fb4c4e7c29fcdfdec9208e`；frozen：`98991b8e4391776f4ec45d353f129e3dad2d98fc6fe1fa7bdb2ad48a84038617`。
- β2 runtime：`bed73b3cc3cb5f6dc84e3daa52e3c205efed7f95b8a26b0360e513ab65181800`；frozen：`33cc7249d7ad58337305838eb695a82d9a828d72ee19bfdfcf2c2715a96bbec8`。
- 每个上述tmp目录必须保留 `result.json`、`manifest.json`、`runs/*.json`、`replays/*.json`、`inputs/code/*.json`。旧builder可能严格拒绝当前新runtime；旧结果重跑应使用其源码快照，不可绕过hash检查。
- 必需原输入：`tmp/obsession_real/eu5_1337.json`、`tmp/obsession_worlds_round2/*/timeline.json`、共享base参考语料、冻结 `tools/obsession_sim/{frozen_manifest,world_facts,regional_targets,acceptance_spec,world_priors,structural_config}.json`。原源仓库`tmp/obsession_single_wave_20261104`不能删。
- raw JSON／父source snapshot和微网结果多数处于ignored tmp，**不会随普通Git提交自动带走**。新session必须用此现存工作树，不要只checkout分支便假设数据齐全。没有自动Git提交，未提交文件需一并保留。
- 紧凑来源/结果副本和各阶段说明位于 `experiments/single_wave_playback/`；最新 `local_beta2_manifest/summary.json`，直接对照 `local_p024_manifest/summary.json`。

## 下次先看与复现

先遵循根AGENTS读取共享与本地规则、双BRIEF，再读本文、26、29及 `LOCAL_BETA2.md` / `LOCAL_P024.md`。源码入口是 `local_excitable.py`、`structural.py`、`experiment.py`、`export.py`。**不要把最新β2自动当推荐默认继续拟合**；按新session用户指令选择后续方向，不因读取交接而自动启动大规模搜索。

```powershell
$env:PYTHONUTF8='1'
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
& $env:EU5_PYTHON scripts/ai_context.py --files tools/obsession_sim/local_excitable.py
& $env:EU5_PYTHON -m pytest tools/obsession_sim/test_local_excitable.py tools/obsession_sim/test_structural.py -q -p no:cacheprovider
```

后续建议（不是已授权运行）：保留β0 p024直接基线，先单因素验证茶先占对咖啡的影响；审查城市标签与region目标的口径；另行优化active reaction更新及one-x可实现性。

本次85项通过；validate无改动mod文件；PROJECT_OVERVIEW/BRIEF已更新。仅看回放无需全球重跑。以下两个**打包命令**用保留raw JSON重建轻量资产：

```powershell
& $env:EU5_PYTHON -m tools.obsession_sim.fast_p024_playback
& $env:EU5_PYTHON -m tools.obsession_sim.fast_beta2_playback
```

当前树β2可用 `-m tools.obsession_sim.local_beta2_experiment` 复跑，但这会重新计算全部6000月及导出，可能耗时20–40分钟。旧阶段builder的严格runtime断言会在当前树拒绝；不要为了复跑旧结果删除断言。恢复其原source snapshot或另建绑定明确的回归试验。

服务均为本会话临时loopback服务，不是托管站点：8766=旧工作区静态根；8767=fast无商品窗；8768=fast_local小剂量；8769=fast_input4x；**8770=fast_p024直接对照；8771=fast_beta2最新失败对照**。收尾时各根HEAD均200，今后可能停止。端口可用时可重新启动：

```powershell
& $env:EU5_PYTHON -m http.server 8771 --bind 127.0.0.1 --directory docs/design/obsession/experiments/single_wave_playback/fast_beta2
```

内置浏览器曾连109字节健康页也导航超时；shell HTTP正常并不能证明UI已渲染。小外壳+按商品gzip取代巨型内嵌HTML；主代理展示请求queued不应说成已实际播放。

## 安全边界与本轮清理

本会话曾出现共享base文件缺失，现已由用户恢复；恢复不属于本任务成果。主审报告先前自动archive-worktree疑似跟随junction造成损失，因果未由本实验验证。**禁止archive工作树/聊天，禁止删除、移动任何junction/reparsepoint、共享base或.git；不要清整tmp，不要停未知服务。** 新session如base异常先只读报告，不擅自修复或重演归档。

主审批本轮仅删24个已完成run的 `replays/*.html` 重复生成副本，逐文件非递归；同名raw JSON、result/manifest/source snapshots全保留。docs旧HTML、全部fast页面/图片/微网结果均保留，避免交付链接失效。已删24个文件共3650594004字节（约3.400GiB），63个保留JSON/结果/源码快照前后SHA均一致，共享base的CLAUDE.md SHA也一致；实际清单与证据见本工作树 `tmp/obsession_cleanup_actual.json`。没有删目录、没有停服务、没有Git提交。
