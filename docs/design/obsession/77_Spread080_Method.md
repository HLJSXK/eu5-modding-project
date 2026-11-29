# 单候选传播减速：五渠道×0.8

2026-11-15。科学父为 `tmp/obsession_market_cooling050_full_20261115`（result433327a0/runtimeaf416）；用户选定best仍count checkpoint7bee，仅参考，不覆盖。

配置严格仅五项：p .003→.0024，coffee_any_hot_J .18→.144，lambda_contact 28.18096032→22.544768256，lambda_ownership 222.72370962→178.178967696，market_phase_gain .20→.16。source/events与固定+28保持。商人与ownership改hazard而非成功概率；概率仍1-exp(-hazard/12)。coffee any-hot基础p在p/P.p消去，故必须单独改J；当前phase输出不使用internal_rate。

保持自然冷却c=.5、自然零点x6、D=.005N/内部月、s=.5、实际历月D=.0025N、地点/市场疲劳与retain、负包络、拓扑、eligibility、调度。规则同态不变不意味着完整轨迹负输出或f相同，真实N与回流可变。

运行只一档6000月R/S/seed0 fit-only，all-location display；复用父自己的graph/R_base/world_bindings，不扫参、不重跑父、不提交。注册版本spread-slowdown080/1严格还原五项并拒绝额外改动；旧协议和旧科学输出保留。

22项相关门禁：18自然冷却维护；4新增分别覆盖真实注册候选热正/负市场全出口、额外时钟差异拒绝、实际同态p/J/正market及负I/x/f、真实prepare_good商人和ownership的expm1参数。通过证据和新观察器hash见experiments/spread_slowdown080/preflight_validation.json与full_protocol.json。物理runtime仍af416；改的是注册/观察入口，不是算子。

执行入口：`-m tools.obsession_sim.epsilon_experiment --current --candidate-protocol docs/design/obsession/experiments/spread_slowdown080/full_protocol.json --unmasked-playback --months 6000 --out tmp/obsession_spread080_full_20261115`。

独立review复用已有纯benchmark/contact/synchronization/response函数，输出完整35+8+7、直接父与best关系、24目标逐项延迟/提前/未达、按good的年度端点空间前沿与覆盖、商人/ownership实际成功触发、三城各自首次M20 episode市场峰后首负锚点的退出/再热/删失（first-negative-any仅诊断）。接触档案没有所有失败抽样或总eligible对数，不声称测量完整成功率。年度前沿不冒充精确月到达或人口权重覆盖。

播放先staging逐身份与501帧/原owner/custom核验；发布前备份当前完整根页面/数据/导航到新run自己的parent_playback_backup，direct previous为cooling050/，best为count_checkpoint/。current_working只在完整核验后更新为最新实验，不改变最佳地位。82件父/best原文件发布后再次逐SHA复核。
