# 一个月profiling：实际存档与调用入口对账

用户明确只录了一月，并允许用1338退出档近似当月人口/地点分布。本轮按此计算，不再把月份未知当阻塞。原始存档、CSV、日志、源码均未改。

## 先回答

**157次完整solve没有未解释的额外入口**：本月实测154次AI年度callback＋1次正常月度solve＋2次缺solve-status的一次性兜底，精确等于157。不能把3都称作人类，也不能把条件检查5376次当作5376次求解。

30,009次文化查询不足一次适用全世界遍历的四分之一，并且和per-pop缓存写调用数精确一致，不支持“每天重新算全世界”。退出档的人口分布完全容许一次含大国的AI子集刷新产生这个量；**尚未从结束档独立还原那154个具体国家，所以没有伪造精确国家名单或声称人口总数逐项零差额**。局部fallback/多查是否存在，不能仅靠这个数量级绝对排除，但完整solve入口不存在计数盈余。

## 独立存档规模

- 输入 `C:\Users\Hades\Documents\Paradox Interactive\Europa Universalis V\save games\autosave_f89fc9ca-97d2-4d99-868e-8ce5995c2bb9.eu5`，mtime2026-11-18 02:35:01，739,791,005字节，日期1338.1.9，1.4.7，playthrough f89fc9ca-97d2-4d99-868e-8ce5995c2bb9，玩家奥地利。
- 2378个country记录；有地1592国（正人口有地1592）；人类cache=1仅HAB，AI有地1591。人类归属同时由metadata及played_country片段交叉检查，非旧档HUN样本。
- 28,573地点；有主且有market地点13,588。129,072个pop实体；这些有主market地点上120,571个，其中支持七类型113,112个，另7,459个非支持类型对象。missing/duplicate pop引用均0。
- **every_pop身份getter发生在pop_type支持分支之前**，所以预期查询必须按120,571个全部对象计，不能只用113,112个支持类型；非支持对象也可先查身份再不collect。
- HAB：68地点、4市场、461个pop实体（全支持，clergy97）；AI合计120,110个适用pop对象。

| 国家 | 地点 | 全pop对象 | 支持对象 | clergy |
|---|---:|---:|---:|---:|
| CHI | 1668 | 20165 | 20164 | 3417 |
| GLH | 740 | 6282 | 4909 | 996 |
| JAP | 339 | 3228 | 3228 | 530 |
| HAB（人类） | 68 | 461 | 461 | 97 |

逐国数据在countries.json，未用人口size代替pop对象数。存档全局布尔别名：SOL=1、substitution=1、AI reduced frequency=1；解码规则来自现有parser。没有用国家ID取模猜年度名单。

## 正常调用与实测对账

| 机制 | 独立来源／预期 | profiler实测 | 差额／解释 |
|---|---|---:|---|
| 正常月度完整刷新 | 存档1个人类，且AI减频开 | on_action:48 = 1 | 与1个人类一致 |
| 缺状态首次补齐 | 源码只在缺sol_country_demand_solve_status时solve | on_action:58 = 2 | 两次独立fallback入口，不是两个人类 |
| 减频AI月度apply-only | on_action else不触发身份查询，缺状态兜底除外 | on_action:60 = 1590 | 与1591个月度effect中1个走正常solve分支吻合 |
| AI年度完整刷新 | native yearly_country_pulse，减频开；具体国家bucket未从save找到 | 年度callback = 154 | 条件使用实测154，不伪称从save独立预测 |
| 完整国家solve | 154＋1＋2 = 157 | A:5454 = 157 | **0** |
| 文化缓存写／文化getter | 每次main every_pop先写culture_id | C:1958 = 30009；getter =30009 | **0个具名getter超出该写点次数** |
| 宗教缓存写／getter | 同一个per-pop收集入口 | C:1959 =30009；getter =30009 | **0** |
| profile组合getter | 同一per-pop入口，接着组合ID | getter =30009 | 与另外两ID一致 |

月度维护缓存的首次初始化callsite:28/:29也各2次，和上述缺solve-status兜底数量相符，但不据此编造是哪两国。退出档有地国家数1592与月入口1591差1，是允许用退出分布近似窗口的边界；不能把后来的owner/国家变化强行按月初完全相同。年度国家清单、两兜底国家身份及窗口内细小人口变动仍未知。

## 30,009应是什么量级

- 30009/157 = **191.14对象/solve**，不是每次都处理全世界。一次最大CHI就20,165个对象，刷新集合显著受大国是否轮到周年影响。
- 30009/120571 = **24.89%**的一次适用全世界扫描；每日全世界30日模型则为**3,617,130次**，约实测120.54倍。完整solve若每天所有1592国应约47,760次，也远超157。
- 每日人类30日模型为13,830次，但单靠总量不足以排除此候选；更直接证据是人类正常solve callsite本月只执行1次，不是30次。没有看到每天人类重新求解入口。
- 独立退出档按最小/最大154个不同AI国家选择，外加HAB，一轮pop对象界为**1,168–83,254**（还没计那两次fallback）；30,009落在此范围内。这个范围只证明**不必要求重复全世界才能得到30k**，不假称已经重建真实154国集合。若CHI在当月集合中，CHI＋HAB后剩9,383个对象分给其余155次调用，均次60.54，人口分布上也合理；这是示例条件，不是确认CHI就是20.125U那次。
- 大OR非clergy分支24,880次，clergy分支5,129次，和30,009总query正好相加。最终逐pop-type collect函数计数因REPLACE源行号归属不能可靠一键按函数名分类，本轮未把猜测映射当实测。getter在支持类型之前，collect总数本来就不应无条件等于全部query。

## 路径与三类成本

1. 地点级基础：资金/PP准备在正常经济solve路径；月apply-only的A:5779–5814仅遍历写cached modifier和生活水平反馈，不进入身份查询/经济prepare。
2. 国家求解器：入口157已由三个正常分支完整解释，B矩阵核心另是其子工作，不把trigger重查、parent/child记录重复算国家刷新。
3. 替代组：sol_substitution.py:421–429在每owned land＋market地点内every_pop，依次读取culture/religion/profile，之后才按type收集。一次同profile所属多market不会再把单个pop按market数复制扫描；location缺diet cache才有另一个fallback every_pop入口。当前具名getter总数等于main缓存写点次数，不见独立命名getter盈余；没有证明所有历史scope完全无fallback。

原生年度callback在本月实际出现154次，游戏推进天数时出现错峰年度工作与“新增每天重算”是不同概念。官方defines只证明yearly_country_pulse是native country入口；存档未找到可独立还原其154国周年bucket的字段，本轮不猜调度算法。CSV无国家scope/时间戳，不能证明是否某个局部多查，但可以明确：**没有多出的完整solve；现在最有证据的问题是正常157次solve中，每次文化resolver展开过重，而不是已证实每天偷偷重算世界。**

两份原profile CSV重新SHA256核验均未覆盖，见summary.json。所有时间热点仍按上一份profiling报告原U，不因本次计数比较转换单位。下一步仍是研究946文化组对判定的等价减负，不实施新删除或经济变更。
