# 当前诊断：beta替代组运算＋Engel查表预算，不含身份profile系统

2026-11-18，用户明确授权。工作树engel-curves／codex/engel-curves，保留所有其他dirty工作。未部署、启动游戏、提交或运行任何旧restore。

## 实际做了什么

`scripts/sol_substitution.py`现在只有一套活跃实现：来自本地beta `6e8897f3`的Algorithm A，保留原价格权重、供应／external gate、历史组大小N、跨组current/neutral、T/B、`size=(m-1)*external`、effective、六槽筛选和country-market单位支出缓存。没有继续使用固定参考金额／当前价归一的新版allocation，也没有E/B/T/E额外组件链。

曲线只在原地点遍历里准备五资金池、16段三类因子；按人口类型汇总普通人口n和`A_class=sum(num_pop_type*class_factor)`到实际market键。市场里取A/n作为该组的预算倍率，仅乘beta的current贡献；neutral=N/count保持不变。所有倍率=1时复现beta。非中性保留beta原组内权重规则；beta的per-good转译／跨组／国家与地点统一系数不保证最终实际货币总额严格等于曲线预算，本轮不增加该承诺。

身份profile整个运行链已停：无culture/religion getter、地点profile准备、117/546分派、profile map/list/global bucket、商品diet factor、禁忌支出扣除、profile清理或回填。Target Goods profile（JTG商品、分组、数量和cache schema）是beta已有兼容配置，仍保留，不能与退役身份profile混为一谈。

108份本mod身份／weight覆盖文件生成为注释空壳，包括native REPLACE、getter/factor、types/icons/localization。这样增量部署会覆盖旧文件，让vanilla／PP／M&T／JTG原生文化、宗教、普通及商品需求modifier恢复作用；不是只删workspace文件而让部署目录旧覆盖继续生效。beta原goods/development/slave和其他兼容覆盖未删。共118个生成文件变化，逐文件before/after哈希见manifest。

旧存档profile map／变量可以惰性留存，但没有活跃读者；未为清字节追加世界／地点扫描。beta刷新仍减掉自身上一轮scale，并失效unitspending owner缓存，避免刷新后复用旧禁忌成本。减频AI可等原周年更新。R9统计和R10动态PP显示仍停，PP原始篮子／资金和经济曲线继续；未偷偷恢复显示。

## 验证与可复核文件

- [verification.json](verification.json)：新独立诊断5tests通过，含五目标实际生成effects对冻结beta、非中性独立方程、同市场加权、真实曲线连通及无profile检查。冻结beta不是重新照抄当前实现计算期望。
- [source.diff](source.diff)、[beta原始源](beta_source_6e8897f3.py)、[生成manifest](generated_manifest.json)、before/与before_generated/：本轮前精确备份与增量；不提供会越过新改动的旧restore。
- 五目标生成check通过；validate --changed 167文件零错误。历史固定金额预算／地点profile测试属于被用户替代的合同；未把旧经济断言悄悄改成“新实现仍相同”。地点profile suite在当前诊断明确skip。
- 仍需实机需求刷新／定点、多人和性能验收；本轮没有原生加速结论。

## 一月profiling准备

按通常授权部署流程，务必连同空壳覆盖文件更新并**完整退出重启游戏**，不能依靠hot reload停止旧compiled定义。本次执行者没有部署或启动游戏。保持同一存档、active playset、日期起点、速度和视角，记录SOL开关、solver／AI减频；注明首次旧档重算还是warm steady-state。

正常开始推进前执行 `Script.Profiling.Start`，跑一个月，暂停后依次 `Script.Profiling.Stop`、`Script.Profiling.Dump`、`Script.Profiling.DumpAll`。另存当次profiling.csv／profiling_roots.csv及debug录制起止、文件哈希；它们会被下一次录制覆盖。记录开头/结束日期及实际国家、地点访问次数，不只比较文件总量。

应看到identity/profile/factor文件没有有效调用，Engel准备仍按地点触发、beta价格替代与unitspending继续。分开比较地点基础、国家求解器、替代组三类；不能把Total与Self或父子函数相加，也不把脚本计时当整机占比。若结果改变，先保留原始证据再解释，不自动恢复旧轮次或继续删功能。
