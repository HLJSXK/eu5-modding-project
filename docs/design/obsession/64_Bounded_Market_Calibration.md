# 有界市场曲线：单档校准

2026-11-14。用户同意signed脉冲能同步升温，但历史过早、负后十年仍热，要求校准。只一档D=.003N/up=.20/C96，不进行历史score扫参，不新增市场调度，不自动提交；最佳checkpoint7bee0159/tag保留。完整结果见[65](65_Bounded_Market_Calibration_Results.md)。

## 独立目标和公式

三项分开验收：保持广泛且集中的升温；减少历史日期过早；改善负相位后120月的热cohort存留、退出离散及再热。覆盖/总分不能替代任何一项。

D=.003N（原.01N减弱），市场neutral反应、T=.06、h=.5、fatigue ε_f=.00175/retain和zero_cutoff=1e-5不改。正I=.20*max(ΔxM,0)保留已成功的暖脉冲。令z=xM/100，负分量为−96*z²*(1−z)*q，q=min(1,max(−ΔxM,0)/.01)。96是包络系数，不是峰值；基础负峰≤96*4/27=14.222…，出现在z=2/3。

Δ为本月reaction+drive后市场x与上月post-state之差。q的.01单位是市场x点/月的冷却速度尺度，既不是地点写回delta=.01，也不是疲劳率。Δ→0连续归0，低态按z²弱化，平台/冷停0；无负floor、无永久−f惩罚、无新增记忆/阶段状态。

正负接收继续affinity*policy/(1+B)，source+adj+market合计后统一clip0..100/zero_cutoff。负小量保留真实写回及原节点/邻接notify，负量不作正contact/K证据。只给原正常服务点读市场值，不遍历市场调度全员；无新λ/公共分量。共享旧聚合仍用于商人、事件和评分，未换成market x。

## 为什么不选机械down4/down8

旧首负前London/Venice已hot点中位f仅约.0014。固定旧N重演D003、用实际初态加持续热邻受控计算，down4在120月仍119/119、23/23、92/93 hot；down8也几乎一样，只在240月才全冷。年轻excitable高态的局地正反应势垒明显大于原小负量。此为量级反例，非全世界拟合。

C96在高态峰后逐渐加强、有限负峰，又在低态/静止时弱化，是本轮主审基于反应量级指定的唯一完整世界候选；此前离线量级检查有被否决的down4/down8及tanh方案，未按历史score扫参。

## fixed-N与真实队列门禁边界

[fixture代码](../../../tools/obsession_sim/market_calibration_fixture.py)与[收据](experiments/market_phase_calibration/cohort_fixture_evidence.json)固定上一signed真实N来生成市场曲线，然后通过真实StructuralRun的地点反应/H=.7/B/FIFO/star热邻运行600个实际月；没有市场push。London120点峰hot100%，首负hot120→120月后0、首退中位46月；Lisbon79点峰92.41%，73→0、中位84月；Venice107点峰98.13%，105→0、中位94月，退出无右删失。

这是外驱曲线条件下的全cohort地点/调度应答，不是市场—地点闭环世界预测。它排除了只强灭原hot点、忽略晚到cold点的伪成功；真实full仍须验证新N反馈、源输入/邻接、再热和历史时机。

99个唯一测试已有通过证据，包括旧legacy/count/dynamic/phase真实归档完整算子逐位回归、C96边界/静止/冷停、fresh晚接触的900月低态尾段不永久锁死、正负证据/clip/正常notify及新enum完整候选导出。导出真实记录D/up/C/qscale、全市场月序和三城地点资格/归属；不改旧协议/hash冒充新执行。

## 正式单档和可追溯性

- run：`tmp/obsession_market_calibration_full_20261114`；直接对照：`tmp/obsession_market_phase_full_20261114`（上一signed e8aa），R/S/seed0、6000月、fit-only。
- runtime：`badaa403ca5ba650572c4554379070a2372d99169642538587f8d65ac7616097`。
- [配置](experiments/market_phase_calibration/candidate_config.json)、[协议](experiments/market_phase_calibration/full_protocol.json)、[门禁](experiments/market_phase_calibration/preflight_validation.json)。

全量双方均有三城完整月度x/f/资格，比较同一个1337 roster与同月度网格；旧bestcount只保原年度/完整50表参照，不插值。首次负开始前hot cohort按前一月末确定，允许当月退出lag0；再热、未达、资格丢失和观察尾端删失分开。首个市场20热段峰和全程峰不混称，positive I早于20的事实明确保留。

最终动画与完整50表（三方关系）、真实地点曲线、原始市场/地点NPZ绑定新run。最佳count未自动替换，结果不单归负半段：D与down包络是联合校准。主代理负责可见交付，queued不等于看见。
