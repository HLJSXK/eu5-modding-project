# 47 当前基线、实验历史与原始结果清理

状态：已完成2026-11-12清理。219/219清单目标已清除，剩余0；移除清单逻辑字节4,822,672,524（约4.491GiB，含准备smoke），不是宣称磁盘free_delta精确增加同值。原始执行/保留SHA/文件锁处置见cleanup_execution_20261112.json。

## 唯一保留的离线工作基线

p=.00375、T=.06、epsilon=.00175、retain、当前owner门控、contact_amount=28；6000月、同R世界seed0。模型没有新增地点状态。生产默认和冻结历史目标未改变，尚未完成历史验收。

当前完整run：tmp/obsession_epsilon00175_full_20261112。纯工作配置和绑定metadata：experiments/current_working_config.json、current_working_baseline.json。当前自包含结果摘要：experiments/epsilon_slowdown/current_summary.json；不读取旧baseline即可查看正式24fit、城市诊断、两区月峰与源/城市接力。8778现有回放已改为只读当前3商品，不保留旧eps对照包。

正式23/24到达、2/24容差内、8/24两倍容差内、order=.738095；仍缺coffee7意大利同步半人口。Venice单城1475.25已热，不能把该null写成城市未传播。三负约束仍是早期欧洲咖啡、早期东亚咖啡、安纳托利亚茶阶段3。

Balkan月峰55.830%（1540年8月），1535年1月首次过50%，累计84月；Guinea月峰53.119%（1551年12月），1550年2月首次过50%，连续43月。源热期569→645月，源/Lisbon/London首波全达，也门114点1600年后无hot。代价：Lisbon第一跳160→128月，吃回原41月减速中的32月；城市部分落点提前，日期8好8坏5同。详见46，不能称全面更优。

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

## 当前独立复现与检查

当前入口：`python -m tools.obsession_sim.epsilon_experiment --current --out tmp/obsession_current_reproduction`；可加`--months 2`作短检，已有run_started的输出目录拒绝覆盖。显式读取工作配置、当前run本地inputs/graph/eu5_1337.json、inputs/R_base.json、当前world_bindings和保留的冻结facts/priors/faiths。提供保存快照时跳过observer glob与historical_base重建，不依赖旧p00375结果或observer导出。

旧SingleWave/比较CLI源码保留为历史入口，若原始数据已清理不可直接运行；不为它们伪造旧baseline。原current run source_bundle/runner_executed/config/results原文保留；loader/orchestration改动使当前runtime hash不同，物理核心未改，不修改原hash冒充原执行代码。

102项相关测试与33 subtests通过（另有主审独立74项通过）；当前两月重放world/graph/config完全一致，3商品frame0 stages/x/f/owner逐项相同。删后再次初始化当前loader，world/graph/config匹配、R_base字节未改；8778 HTTP200、3商品501帧，旧baseline_coffee返回404。未重新跑6000月，也无留下新的独立smoke结果目录。

17项准备后关键SHA在删除后全核对。随后当前metadata仅主动加入“清理完成/删后重放检查”状态，其前后SHA及原因独立记录，16项不可变模拟/输入数据SHA仍一致。最终manifest另存执行时原文及SHA，不能把最后一次只删1个锁文件的deleted_count当成总量；累计已清219项。free_space_delta_estimate仅最后一次尝试，不代表总物理回收。

8775/8776/8777按PID与绝对目录核验后停止；唯一锁文件no_expiry_light.html由Restart Manager确认50556旧8766只读HTTP server持有，再核CIM命令后仅停该进程并删最后一项。8778保留，8772–8774及其余未列入停止清单的进程保持，未安装psutil或改全局设置。

复现输入例外：源码/tests/fixtures、冻结5文件、primary实验脚本/README、小protocol与selected输入、test_core两JSON锚点、test_server immunity_lock_viz保留。所有*_baseline*源码审计原文备份保留；外部obsession_real/worlds_round2 junction和目标未动。本轮清理审计JSON/PowerShell留作当前操作记录，不复用2026-11-11旧清单。
