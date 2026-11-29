# 市场标记模型：唯一初始J=.18完整试验方法

2026-11-16。用户授权猜一组初始参数跑一轮。采用已验full-fatigue/marker物理runtime683681b6，仅将当前机制配置any_hot_J从.144改为.18，其余lambda、gain.16、D.005、s.5、自然冷却c.5、阈值、疲劳与coffee H.7不变。不扫参、不补源、不据目标日期拟合。

选择.18是尝试恢复可点火的输入量级：Christian coffee单合格热邻由.1152回到.144；旧规则Lisbon曾在该量级逐步过阈。这只是初始猜测，茶烟草邻接与origin/marker语义已改变，不能从旧成绩推断新结果。

注册实验`experiments/market_tradition_J018/full_protocol.json`严格绑定新配置、原.144机制控制配置、当前runtime/observer，以及spread080自有保存graph/R_base/world/source/result。相对当前机制只允许J一项差异。spread080是不同机制的保存输入父与历史参考，不是仅J不同的因果对照；用户best count同样仅参考。

完整入口：`-m tools.obsession_sim.epsilon_experiment --current --candidate-protocol docs/design/obsession/experiments/market_tradition_J018/full_protocol.json --unmasked-playback --months 6000 --out tmp/obsession_market_tradition_J018_full_20261116`。固定R/S/seed0、fit-only、全图显示；完整run无合成residency、forced draw或额外seed。旧1–24月mechanics入口未放宽，不把fixture当历史。

三个针对新注册/observer的门禁通过：真实新协议2月完整热/冷出口（含marker=true/source xM0的实际正回传、origin f255、三good any-hot、茶5月度与接收trace）；额外参数差异拒绝；24月真实小图observer开/关状态、U、FIFO、RNG精确相同。原44物理门禁已验，runtime未改；新测试与preflight绑定最终执行SHA。

## 来源结构预警与观察边界

只读Timeline扫描使用与父manifest完全相同world_hash，扫描750个真实R事实start/end结构边界，仅检查开局origin flag来源的forward/reverse结构资格。茶最早窗口1402-12；烟草在这些边界没有合格来源机会。证据`structural_origin_route_prescan.json`包含全部月份、来源ID、资格数与输入SHA。它不是6000月Bernoulli/到达观察；完整模拟将另报实际尝试、接受、positive delta与非origin新marker，不能拿7个开局烟草来源标记当传播成绩。若烟草不启动，本轮不补seed或路由。

observer导出：全good年度有效x/f/owner/stage与initial_origin_nodes；全市场月N/x/f/名义D/actual_D/有符号I；全good月marker和首次标记；茶波斯实际同期人口hot覆盖；Lisbon/Madrid及直接邻居逐月x/f、实际serve与门控后返回的adj offer、market/source offer与接收门控量。offer与合计clip后的净变化分开，不当独立因果贡献。所有observer只读，不改U/RNG或科学状态。

origin只是开局x0/f1，后续由通用满疲劳接收规则保持；没有origin身份硬锁或membership重置。商人来源判断marker，允许raw xM0；reverse目标未marker；普通实际hot ownership保留。原产人口不从历史目标分母删掉。

## 固定目标与K口径

完整35目标＋8负约束＋7条件逐条保留原定义、实际日期或未达。K1/K7观察旧人口均热度，不是动态市场/marker验收。K4原由开局非零custom识别的origin-country豁免不再自动存在；原material豁免不变，market输入旧日志还可能只是被满f拒收前的offer。K5开局custom国家preseen豁免消失，case人群改变。原输入基准如开局传统地区的强度定义也不等于新marker来源。固定指标可以如实算，但不能据此伪称新来源机制验收通过；详`fixed_K_semantics.json`。

旧完整run、源码/hash、原发布页面与数据保留；新结果完成并独立验证后才切当前动画和工作入口。无提交、删除、reset或桌面浏览器操作。
