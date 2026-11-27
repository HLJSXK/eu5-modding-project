# 最新原生profiling：热点在文化profile识别与替代计算

2026-11-18。原始日志只读；没有改源码、恢复、生成、部署、启动游戏或操作profiler。本报告只写新分析工件，不修改旧handoff或恢复manifest。

## 直接结论

本次记录确有明显脚本热点：文化ID getter `sol_diet_culture_id` 调用 **30,009次，含子调用Total 9.486U**。当前JTG生成文件第50行展开了44个偏好文化组的全部两两组合：**946个AND分支、1,892个has_culture_group源码引用，单行101,738字符**。这段节点被记录24,880次、Total 4.543U。原生是否短路、每次实际检查几个条件未知，**不能把24,880×1,892说成实测条件执行数**。

这比继续删beta原来已有的PP界面更有针对性：新增diet/profile逻辑已成为采样中的大头。它不证明UI零成本、一个函数就是全部卡顿，也不能仅凭“以前profiler不卡”计算回归倍数。

## 记录范围与口径

- 原始输入：`C:\Users\Hades\Documents\Paradox Interactive\Europa Universalis V\logs\profiling.csv`（895,670字节，02:33:42）和`C:\Users\Hades\Documents\Paradox Interactive\Europa Universalis V\logs\profiling_roots.csv`（14,496,588字节，02:33:44）。分号CSV，header为File Location、Bottleneck Time、Call Count、Max Time、Min Time、Self Time、Total Time、Average Time (Inclusive)、Average Time (Exclusive)。
- debug.log记02:32:42 Start、02:33:34 Stop，输出“176405 samples over 52.776 s (762 frames, 0 ticks)”。detail CSV恰好176,405行；summary 11,186行。SOL situation月入口effect:15计数1，与用户录一个月一致；不由后续1338.1.9自动存档反推精确录制日期起止。154次AI周年pulse是这个窗口的实测，不是全世界国家数，也不乘12外推全年。
- **U直接采用CSV原数，没有任何缩放，时间单位未声明。** 52.776秒是debug墙钟窗口，不能当单线程脚本时间。Self总和42.799U作为下面文件份额分母；Total含子调用，父子不可加。Bottleneck Time原样保留，不猜其特殊定义。导出平均值舍入严重，下面均次用Total/Count重新算。

原始行例（按上述header）：

```text
on_actions (effect) @ common/on_action/SOL_economy_on_actions.txt:78;38.02;154;20.125;0.017;0.001;38.02;0.247;0
effect @ common/scripted_effects/A_SOL_economy_effects.txt:5454;38.825;157;20.12;0.017;0.001;38.825;0.247;0
named_script_value @ common/script_values/SOL_diet_profile_values.txt:3;9.486;30009;0.018;0;0.014;9.486;0;0
```

三行均按原始字段顺序逐项复制；未将四舍五入为0的Average当作零成本。

## 热点数表

文件Self可在同一detail视图内相加，不能把下面文件Self再加函数Total：

| detail文件 | Self U | 占42.799U |
|---|---:|---:|
| C_SOL_substitution.txt | 16.431 | 38.39% |
| SOL_diet_profile_values.txt | 9.789 | 22.87% |
| SOL_diet_factor_values.txt | 5.819 | 13.60% |
| 三文件合计 | 32.039 | 74.86% |
| B_SOL_country_demand_solver.txt（核心文件） | 0.333 | 0.78% |

三文件热点不是严格互斥的完整“三类机制”归因：C文件也包含PP等共享helper。它们的Self是按源码文件计量；不是把country driver的38.825U再加入32.039U。

| 记录入口／函数（含子调用） | 调用数 | Total U | 重新计算均次U | Max U |
|---|---:|---:|---:|---:|
| AI年度pulse，SOL_economy_on_actions:78 | 154 | 38.020 | 0.246883 | 20.125 |
| 国家solve，A:5454 | 157 | 38.825 | 0.247293 | 20.120 |
| 替代refresh，C:1123 | 157 | 24.537 | 0.156287 | 12.166 |
| 文化ID getter，profile_values:3 | 30,009 | 9.486 | 0.000316105 | 见原CSV |
| 宗教ID getter，记录位置profile_values:177 | 30,009 | 0.376 | 0.000012530 | 见原CSV |
| profile组合getter，记录位置profile_values:191 | 30,009 | 0.134 | 0.000004465 | 见原CSV |
| factor记录位置:40（sol_diet_factor_cheese） | 22,522 | 1.205 | 0.000053503 | 见原CSV |
| factor记录位置:187（sol_diet_factor_livestock） | 22,522 | 1.036 | 0.000046000 | 见原CSV |
| factor记录位置:399（sol_diet_factor_wine） | 22,522 | 1.013 | 0.000044978 | 见原CSV |

三个factor是**各自**22,522次，不是总共22,522次；它们读取已算出的profile ID做goods-specific分派，不是每good再次算完整culture/religion ID。summary月pulse:15另有1,591次、Total0.871U（max0.733U）。年度大入口明显，不等于每个月154个相同国家；最大20.125U对应哪个国家无法识别，CSV没有scope。

## 一条可追溯调用链

原生AI周年pulse → sol_update_local_pop_demand_modifiers → sol_solve_country_pop_demand → sol_refresh_country_substitution → every_owned_location → every_pop → 三个ID getter → profile分派/market bucket收集 → 每market/profile/good factor和allocation。

- 当前生成源 `scripts/sol_substitution.py:421–429` 明确每pop先设置culture_id、religion_id、profile_id，随后才做独立profile-ID if分派。记录C:1958的culture缓存写30,009次、Total9.497U；C:1959的religion缓存写30,009次、0.382U，与三个getter各30,009次吻合，支持这次主要是每pop一次的身份解析，不支持“每good都重新解析文化”的说法。无caller-ID，不能重建精确原生调用栈。
- 最大文化判定生成源为 `scripts/sol_diet_profiles.py:225–240`：`combinations(sorted(groups), 2)` 构造任意双组组合；已知文化覆盖逻辑还会检查其44组membership以保留动态变化后的禁忌。JTG实际文件：`C:\Program Files (x86)\Steam\steamapps\common\Europa Universalis V\game\mod\sol_jtg_compatibility_submod\in_game\common\script_values\SOL_diet_profile_values.txt:50`。第135行也是带44项group检查的文化匹配节点；其对应记录Total1.394U，嵌套trigger1.368U不能再次相加。
- profile-ID的117/546独立if分派、global map写入和每good factor仍是候选开销，但这次已有更精确的第一靶点：文化getter内部的巨型组判定。map写入属于C文件热点，当前未把所有source-offset精确拆开，不能把C的16.431U都归为global map。

## 三类机制的边界

1. **地点级基础计算**：资金、PP等仍执行；A文件Self0.549U不是其完整成本，因为调用了C文件helper。不能由此排除C++ modifier/人口/市场更新开销。
2. **国家求解器**：B核心Self0.333U；相关部分inclusive热点如B:528 Total0.556U/48次与其子函数重叠。它是country driver中的一部分，driver 38.825U包含替代、准备、收尾，不可全算“矩阵求解”。
3. **替代组计算**：文化/宗教/profile识别、经济Engel因素、market/profile聚合、goods factor/allocation主要位于上述三热点文件。实证优先级高于继续删旧PP UI；但本轮没有强行把所有C节点划为互斥三类总量。

## 部署、其他mod与版本限制

当前active playset（playsets.json早于采集，02:25写入）为CMF2.5.0、Glorp、Great Projects、stable261118、Just Goods1.1、SOL-JTG261118、OGAS。debug的mount列表也列standalone及SOL v1.3备份，那更像发现/挂载清单，不能据此宣称启用了多个SOL或多包冲突。原版、CMF、其他mod都在采样中；native nanbokuchou_resolution的summary Total1.212U/762,120次也可见，但不是本次最大SOL热点。

已把已部署stable A/B/C、stable profile值、JTG effects/profile/factor和两HUD文件与当前工作树逐SHA256核对；具体逐文件结果见evidence.json（不能把metadata版本名称等同源码）。录制后没有对游戏进程或日志做操作。

CSV里一些REPLACE函数仍报告base文件名/行号，不能直接把当前base C:1957当成那个热节点的物理源码；当前JTG body与记录有行号偏移，未强行猜offset。文化函数第3行与巨型第50行具可核对文本；其余宗教/profile记录行177/191与当前物理声明167/181也有差异，报告保留记录地址与生成逻辑对应，不声称全部逐行版本已证明。CSV本身无源码hash，磁盘hash相同不单独证明编译中的每条行映射。

旧profiling输入位于主检出tmp/profiler_reports/hun-1337-1y/inputs：旧20个月累计、1.4.4及不同mod/机制，不是这次同条件beta基线。不能计算一个可靠“比beta慢几倍”。profiling本身的采样开销和引擎C++工作也不能从脚本Self完全分离。

## 唯一建议的下一步（未实施）

先研究**文化profile resolver的等价优化**：避免每pop重做946组对组合，改为一次组扫描/复用membership结果判断是否至少两组；必须保留已知/动态文化、clergy差别、继承变动及全部zero-mask语义。先做源逻辑和离线等价核验，再经用户授权实施并以相同存档/设置录制验证。不能直接删禁忌、强制neutral profile或改需求目标，也不再推荐删除beta本来已有的PP显示。本轮没有实施优化。
