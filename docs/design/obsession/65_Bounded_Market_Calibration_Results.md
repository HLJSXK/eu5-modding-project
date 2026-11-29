# 有界市场曲线校准结果

2026-11-14。唯一D=.003N/up=.20/C96候选，6000月R/S/seed0 fit-only。只跑一档完整世界候选；离线量级检查含否决方案，未按历史score扫参、无新市场调度，不改冻结target或原反应/私人疲劳/邻接；最佳count checkpoint7bee0159/tag保留，不自动提交。

[本轮动画](http://127.0.0.1:8778/?v=559e90f5046183f8-market-calibrated&autoplay=1) · [上一signed直接对照](http://127.0.0.1:8778/signed_phase/) · [最佳count](http://127.0.0.1:8778/count_checkpoint/) · [完整50表/三方关系](experiments/market_phase_calibration/benchmarks.md)。

到达24→18；严格tol0→5；累计2tol4→8。最佳count为21/6/14。三项行为目标分别评估，覆盖不等于日期达标。

**可见交付：主审已实际查看PNG/报告；打开播放只返回queued，未完成可见播放确认，未做桌面控制，不声称已看见播放。**

## 校准契约与证据边界

D从.01N减为.003N，正半段保留.20*max(Δ,0)。负段为-96*z²*(1-z)*min(1,max(-Δ,0)/.01)，z=xM/100，仅下降时输出；96为系数，基础峰≤128/9≈14.222。Δ→0连续归0、低态二次衰减、平台/冷停0，不依赖f制造永久负罚，不引入额外phase/wake状态。接收资格/亲和/policy/B正负同样处理，source+adj+signed市场合计后clip，负量不作正输入证据。

原down4/down8只读量级反例不足跨越新鲜高态。本档fixed-N市场外驱下的真实StructuralRun/star600月cohort验证保留峰覆盖100%/92.41%/98.13%且首负后120月已hot cohort全冷；这是给定上游曲线的地点/队列响应证据，不是世界反馈或历史日期预测。实际full以本报告原始档案为准。

## 真实正负服务与日期校准

|商品|基础输出正/负峰|服务offered累计正/负|负offer净降写回/净升写回|
|---|---|---|---|
|coffee|2.5967/-14.222|201755/-1.62718e+07|2186898/1562928|
|tea|2.6344/-14.222|164965/-1.27446e+07|609118/2351240|
|tobacco|2.6788/-14.222|306730/-9.6442e+06|734140/478387|

独立日期指标：{'paired_reached': 18, 'current_missing': ['coffee_4', 'coffee_5', 'coffee_7', 'coffee_12', 'tea_5', 'tobacco_9'], 'old_median_signed_error_months': -801.0, 'new_median_signed_error_months': -579.5, 'old_median_absolute_error_months': 801.0, 'new_median_absolute_error_months': 579.5, 'current_early_beyond_tolerance': 13, 'old_early_beyond_tolerance': 24, 'scope': 'Frozen24 formal targets; paired error summaries exclude unreached only with missing IDs explicitly shown, never a substitute for reach/tolerance'}


服务net的before是local_reaction之后；source/adj可抵消本次负项，不含此前本地反应，不等于整月升降或市场独立因果。负相位实际cohort退出另行核验。

## 同一月度网格三城比较

![有界校准与上一signed的真实月度市场/地点对照](experiments/market_phase_calibration/market_calibration_locations.png)

本轮与上一signed均有完整6000月x/f/资格，主对照使用同一固定1337非custom roster、同月度网格，不再以旧年度采样冒充月序。年度表只作为额外观察。A=市场首次20前已hot、B=冷但曾hot、C=从未地点hot（非从未接触）；正I可早于市场20，不作A的非市场因果断言。未达/删失/资格变化均保留，首次退出和再热分开。

### London

roster120点，资格分母120–120；全当前市场覆盖资格是否精确=True。
上一signed实际月末：首20观测120、未达0，首达P10–P90宽82.0月；覆盖峰3100月，峰hot cohort120，首退出观测120、右删失0、资格丢失0，退出宽87.0月。
本轮实际月末：首20观测110、未达10，首达P10–P90宽1134.6000000000004月；覆盖峰3973月，峰hot cohort81，首退出观测81、右删失0、资格丢失0，退出宽74.0月。
同期hot地点峰 100.00%→67.50%，地点计数分母而非人口比例。
上一signed负起点3093月：此前hot119点，120月首退0；120月快照{'hot_remaining': 119, 'eligible_remaining': 119, 'original_cohort': 119, 'whole_roster_hot': 120, 'whole_roster_eligible': 120}；240月快照{'hot_remaining': 118, 'eligible_remaining': 119, 'original_cohort': 119, 'whole_roster_hot': 119, 'whole_roster_eligible': 120}。退出P10–P90宽87.0月，right-censor0、lost0；已退出后再热观测3，其中120/240月内0/1，再热right-censor116、lost0。
本轮负起点3976月：此前hot81点，120月首退81；120月快照{'hot_remaining': 0, 'eligible_remaining': 81, 'original_cohort': 81, 'whole_roster_hot': 0, 'whole_roster_eligible': 120}；240月快照{'hot_remaining': 0, 'eligible_remaining': 81, 'original_cohort': 81, 'whole_roster_hot': 0, 'whole_roster_eligible': 120}。退出P10–P90宽74.0月，right-censor0、lost0；已退出后再热观测1，其中120/240月内1/1，再热right-censor80、lost0。
本轮首段市场20月3962，段内市场峰3975，全程市场峰3975，地点覆盖峰3973；首段峰是否全程峰=True。
A已有hot66，不伪计为本段新点燃。
B_cold_previously_hot：0点，段内到20 0、未达0；已达lag P10–P90宽None月。
C_never_hot：54点，段内到20 15、未达39；已达lag P10–P90宽0.0月。
### Lisbon

roster84点，资格分母79–79；全当前市场覆盖资格是否精确=True。
上一signed实际月末：首20观测79、未达0，首达P10–P90宽270.0月；覆盖峰2755月，峰hot cohort74，首退出观测74、右删失0、资格丢失0，退出宽124.90000000000003月。
本轮实际月末：首20观测79、未达0，首达P10–P90宽1440.0月；覆盖峰3216月，峰hot cohort34，首退出观测34、右删失0、资格丢失0，退出宽323.0月。
同期hot地点峰 93.67%→43.04%，地点计数分母而非人口比例。
上一signed负起点2686月：此前hot23点，120月首退1；120月快照{'hot_remaining': 23, 'eligible_remaining': 23, 'original_cohort': 23, 'whole_roster_hot': 74, 'whole_roster_eligible': 79}；240月快照{'hot_remaining': 16, 'eligible_remaining': 23, 'original_cohort': 23, 'whole_roster_hot': 67, 'whole_roster_eligible': 79}。退出P10–P90宽184.0月，right-censor0、lost0；已退出后再热观测1，其中120/240月内1/1，再热right-censor22、lost0。
本轮无可判市场20后负相位，退潮N/A，不能算成功。
### Venice

roster107点，资格分母107–107；全当前市场覆盖资格是否精确=True。
上一signed实际月末：首20观测107、未达0，首达P10–P90宽100.0月；覆盖峰2298月，峰hot cohort106，首退出观测106、右删失0、资格丢失0，退出宽378.0月。
本轮实际月末：首20观测107、未达0，首达P10–P90宽811.0月；覆盖峰2940月，峰hot cohort75，首退出观测75、右删失0、资格丢失0，退出宽80.00000000000004月。
同期hot地点峰 99.07%→70.09%，地点计数分母而非人口比例。
上一signed负起点2244月：此前hot93点，120月首退1；120月快照{'hot_remaining': 92, 'eligible_remaining': 93, 'original_cohort': 93, 'whole_roster_hot': 105, 'whole_roster_eligible': 107}；240月快照{'hot_remaining': 73, 'eligible_remaining': 93, 'original_cohort': 93, 'whole_roster_hot': 86, 'whole_roster_eligible': 107}。退出P10–P90宽378.0月，right-censor0、lost0；已退出后再热观测4，其中120/240月内1/1，再热right-censor89、lost0。
本轮负起点2941月：此前hot75点，120月首退75；120月快照{'hot_remaining': 2, 'eligible_remaining': 75, 'original_cohort': 75, 'whole_roster_hot': 2, 'whole_roster_eligible': 107}；240月快照{'hot_remaining': 4, 'eligible_remaining': 75, 'original_cohort': 75, 'whole_roster_hot': 4, 'whole_roster_eligible': 107}。退出P10–P90宽80.00000000000004月，right-censor0、lost0；已退出后再热观测8，其中120/240月内4/4，再热right-censor67、lost0。
本轮首段市场20月2926，段内市场峰2940，全程市场峰2940，地点覆盖峰2940；首段峰是否全程峰=True。
A已有hot55，不伪计为本段新点燃。
B_cold_previously_hot：21点，段内到20 1、未达20；已达lag P10–P90宽0.0月。
C_never_hot：31点，段内到20 19、未达12；已达lag P10–P90宽14.0月。

## 身份与验收范围

99个唯一测试已有通过证据，含旧count/dynamic/signed归档完整算子逐位回归、新enum quiet/低态/负证据/clip以及新候选完整导出。原始市场N/x/f/D/actual_D/Δx/I与三城x/f/owner/market/eligible完整月序均在本run；无测试数据拼接。

- run：`tmp/obsession_market_calibration_full_20261114`；直接对照：`tmp/obsession_market_phase_full_20261114`。
- runtime：`badaa403ca5ba650572c4554379070a2372d99169642538587f8d65ac7616097`。
- result SHA：`559e90f5046183f8a468994122c5cd8bd100e8ddc89fc8b3fae8c05b08f5f684`。
- source_bundle SHA：`c5e49b0f061deae99428aefccc0b53cc31229cb22c6151d07ac83f9ecb699c68`。

[完整验证](experiments/market_phase_calibration/full_validation.json)、[同步/再热明细](experiments/market_phase_calibration/synchronization.json)、[三方完整50表](experiments/market_phase_calibration/benchmarks.md)、[fixed-N真实队列证据](experiments/market_phase_calibration/cohort_fixture_evidence.json)和[机制64](64_Bounded_Market_Calibration.md)可核验。同步升温、历史日期、120月退潮/再热是三项独立目标；不因其中一项改善就宣称整体通过或单归down分支。

## 三项校准结论：部分成功

1. 退潮显著改善，但不是无复燃。London首负前hot81点，120月0/81仍hot，所有81点都曾退出；有1点先退又再热后再次退，240月0/81，观察尾段仍有再热。Venice75点均在120月内退出，但120月已有2/75再热，240月4/75；全观察期8/75有退出后再热，不能说永久退场。
2. 峰热覆盖损失，未保住上一signed同步暖幅：London100%→67.5%，Venice99.07%→70.09%；Lisbon93.67%→43.04%，市场从未达20，退潮N/A，不能把不点燃算退潮成功。
3. 历史日期有所改善但覆盖失败增多。18个双方都到达的目标中位误差−801→−579.5月（绝对误差801→579.5），严格tol0→5、累计2tol4→8、negative5→2；但到达24→18，另6目标未达，仍13项超容差过早。最佳count仍21/6/14，不自动替换。

本轮D降低和负包络是联合校准；负起点cohort更老（London/Venice f中位.0563/.0708，原约.0014）也不同，不作C96单独因果判定。下一步若用户继续，应分别恢复暖覆盖、延后历史时机及维持已取得退潮改善；本轮不追加任何完整试验或自动提交。三行PNG的I右轴独立量程，Lisbon只低幅摆动且未出现市场热段，不可被曲线尖峰视觉误导。
