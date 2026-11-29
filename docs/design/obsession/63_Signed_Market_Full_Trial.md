# 市场升温/退潮的有符号曲线试验

2026-11-14。单档D=.01N、I=.20ΔxM，6000月R/S/seed0 fit-only；市场/地点反应、原邻接与调度不变。不新增整市调度、不扫参、不自动提交，最佳count checkpoint7bee0159保持。

[本轮动画](http://127.0.0.1:8778/?v=e8aaaf966eb94adf-market-phase&autoplay=1) · [直接dynamic前版](http://127.0.0.1:8778/dynamic_level/) · [最佳count checkpoint](http://127.0.0.1:8778/count_checkpoint/) · [完整50表及三方关系](experiments/market_phase_output/benchmarks.md)。

到达19→24，严格tol7→0，累计2tol11→4；最佳count为21/6/14。到达不是日期合格，未评分/未判不是通过。

**可见状态：主审已实际查看PNG/报告；open_in_codex只返回queued，尚未完成可见播放确认，未进行桌面自动化，不声称播放已看见。**

## 曲线与边界

每月同一市场完成neutral reaction＋驱动后的xM与上月相减，I=.20ΔxM：上升正、下降负、平台/冷停0，不按retain f施加永久负罚。D从.001N变为.01N是既定单档曲线量级变化，其余算子和h/T/疲劳率不动。接收亲和/policy/(1+B)正负同门控，source+adj+signed市场合计后统一clip0..100/zero_cutoff。负小量也保留真实写回，再用原节点/邻接notify；无全市场push。

负冷却不加入inputs_this_month正接触/商人/K记录。只在原来实际服务的地点作用，未调度地点不会因市场输出自动更新；因此曲线更强也不能保证全市场所有地点严格同步。商人/事件/条件仍用原shared聚合，新曲线仅改内部I。

## 实际正负服务与市场状态

|商品|基础I峰正/负|服务offered累计正/负|负offer服务内净降写回/净升写回|
|---|---|---|---|
|coffee|2.81943/-0.488735|238409/-243995|1184238/5480668|
|tea|2.74497/-0.679619|171366/-161279|613923/2262565|
|tobacco|3.11345/-0.513311|314831/-313119|165156/3826233|

offered是接收修正后、clamp前的分量；net写回是本次serve在本地反应之后的存储前后变化，可能被source/adj抵消，不等于整月净降或市场独立因果。

## London/Lisbon/Venice同步

![市场正负输出、真实地点月序及公平年度对照](experiments/market_phase_output/market_phase_locations.png)

左列市场x及有符号I；中列新run真实地点月度x，含仍冷地点；右列两版同年度网格的地点x≥20占比。旧版年度hot使用未量化stage>=d及owner资格，不以uint16强度bin假定20，也不插值旧月序。占比按地点数非人口；发生membership变化时仅声称明确固定cohort，不能偷换全当前市场分母。

市场首次xM20热段只是分组锚点，正I可在此前已作用。A=到20前已hot，B=冷但曾hot，C=从未地点hot（不等于从未接触）；A不列入新的首热分散，未达不从分母消失。市场x峰与地点覆盖峰分别记录，下降标记为市场峰后首次I<0，不把20边界当真正冷却起点。

### London

cohort 120点，资格分母120–120；market峰98.690，同期hot地点峰100.00%，前版/本轮同年度峰62.50%/100.00%。
市场首20月3075，市场峰月3092，地点覆盖峰月3100，首负I月3093；正输出首月2640。
- A到20前已hot：19点；不伪计为本段新点燃。
- B_cold_previously_hot：0点中本段到20 0、未达0；已达lag P10–P90宽None月，IQRNone月。
- C_never_hot：101点中本段到20 101、未达0；已达lag P10–P90宽8.0月，IQR1.0月。
覆盖峰hot cohort 120点，首退出观测120、右删失0、失去资格0，已观测退出P10–P90宽87.0月。
最早任意负I月2682前hot cohort 0点，退出观测0、右删失0、失资格0，退出P10–P90宽None月；12/60/120月剩余hot/原cohort={'12': {'hot_remaining': 0, 'eligible_remaining': 0, 'original_cohort': 0}, '60': {'hot_remaining': 0, 'eligible_remaining': 0, 'original_cohort': 0}, '120': {'hot_remaining': 0, 'eligible_remaining': 0, 'original_cohort': 0}}。
市场峰后首负I月3093前hot cohort 119点，退出观测119、右删失0、失资格0，退出P10–P90宽87.0月；12/60/120月剩余hot/原cohort={'12': {'hot_remaining': 119, 'eligible_remaining': 119, 'original_cohort': 119}, '60': {'hot_remaining': 119, 'eligible_remaining': 119, 'original_cohort': 119}, '120': {'hot_remaining': 119, 'eligible_remaining': 119, 'original_cohort': 119}}。
前版公平年度：首次观测hot 120点、从未hot 0；首达P10–P90宽1032.0月；峰cohort首观测退出75/75、右删失0，退出宽504.0月。
本轮公平年度：首次观测hot 120点、从未hot 0；首达P10–P90宽84.0月；峰cohort首观测退出120/120、右删失0，退出宽96.0月。
以上年度是观测分散，不是精确月事件；新月度与旧年度不混称同一精度。
### Lisbon

cohort 84点，资格分母79–79；market峰97.242，同期hot地点峰93.67%，前版/本轮同年度峰43.04%/93.67%。
市场首20月2672，市场峰月2685，地点覆盖峰月2755，首负I月2686；正输出首月2109。
- A到20前已hot：21点；不伪计为本段新点燃。
- B_cold_previously_hot：5点中本段到20 0、未达5；已达lag P10–P90宽None月，IQRNone月。
- C_never_hot：53点中本段到20 53、未达0；已达lag P10–P90宽62.0月，IQR47.0月。
覆盖峰hot cohort 74点，首退出观测74、右删失0、失去资格0，已观测退出P10–P90宽124.90000000000003月。
最早任意负I月2234前hot cohort 1点，退出观测1、右删失0、失资格0，退出P10–P90宽0.0月；12/60/120月剩余hot/原cohort={'12': {'hot_remaining': 1, 'eligible_remaining': 1, 'original_cohort': 1}, '60': {'hot_remaining': 1, 'eligible_remaining': 1, 'original_cohort': 1}, '120': {'hot_remaining': 1, 'eligible_remaining': 1, 'original_cohort': 1}}。
市场峰后首负I月2686前hot cohort 23点，退出观测23、右删失0、失资格0，退出P10–P90宽184.0月；12/60/120月剩余hot/原cohort={'12': {'hot_remaining': 23, 'eligible_remaining': 23, 'original_cohort': 23}, '60': {'hot_remaining': 22, 'eligible_remaining': 23, 'original_cohort': 23}, '120': {'hot_remaining': 23, 'eligible_remaining': 23, 'original_cohort': 23}}。
前版公平年度：首次观测hot 79点、从未hot 0；首达P10–P90宽1380.0月；峰cohort首观测退出34/34、右删失0，退出宽312.0月。
本轮公平年度：首次观测hot 79点、从未hot 0；首达P10–P90宽266.4000000000001月；峰cohort首观测退出74/74、右删失0，退出宽128.40000000000003月。
以上年度是观测分散，不是精确月事件；新月度与旧年度不混称同一精度。
### Venice

cohort 107点，资格分母107–107；market峰98.091，同期hot地点峰99.07%，前版/本轮同年度峰69.16%/99.07%。
市场首20月2226，市场峰月2243，地点覆盖峰月2298，首负I月2244；正输出首月1708。
- A到20前已hot：21点；不伪计为本段新点燃。
- B_cold_previously_hot：0点中本段到20 0、未达0；已达lag P10–P90宽None月，IQRNone月。
- C_never_hot：86点中本段到20 86、未达0；已达lag P10–P90宽28.0月，IQR1.0月。
覆盖峰hot cohort 106点，首退出观测106、右删失0、失去资格0，已观测退出P10–P90宽378.0月。
最早任意负I月1833前hot cohort 1点，退出观测1、右删失0、失资格0，退出P10–P90宽0.0月；12/60/120月剩余hot/原cohort={'12': {'hot_remaining': 1, 'eligible_remaining': 1, 'original_cohort': 1}, '60': {'hot_remaining': 1, 'eligible_remaining': 1, 'original_cohort': 1}, '120': {'hot_remaining': 1, 'eligible_remaining': 1, 'original_cohort': 1}}。
市场峰后首负I月2244前hot cohort 93点，退出观测93、右删失0、失资格0，退出P10–P90宽378.0月；12/60/120月剩余hot/原cohort={'12': {'hot_remaining': 93, 'eligible_remaining': 93, 'original_cohort': 93}, '60': {'hot_remaining': 93, 'eligible_remaining': 93, 'original_cohort': 93}, '120': {'hot_remaining': 92, 'eligible_remaining': 93, 'original_cohort': 93}}。
前版公平年度：首次观测hot 107点、从未hot 0；首达P10–P90宽612.0月；峰cohort首观测退出74/74、右删失0，退出宽480.0月。
本轮公平年度：首次观测hot 107点、从未hot 0；首达P10–P90宽96.0月；峰cohort首观测退出106/106、右删失0，退出宽384.0月。
以上年度是观测分散，不是精确月事件；新月度与旧年度不混称同一精度。

## 验证和身份

89个唯一测试已有通过证据，包括原50c结构/核心/反应的旧模式80月逐位对照、正负clip/小量写回/门控/证据隔离，以及正负热fixture全候选出口。全月市场N/x/f/D/Δx/I和三城地点x/f/owner/market/eligible保存在本run压缩NPZ；所有节点与帧由该次6000月真实执行产生。

- run：`tmp/obsession_market_phase_full_20261114`；直接对照：`tmp/obsession_market_dynamic_full_20261114`。
- runtime：`18c8dd33d50f1ad39dd16759e372219d593d8977df64e1f0a8cf86cce3b3cd43`。
- result SHA：`e8aaaf966eb94adf214fa1d1861f376ce12ea3f47e891b3b149f30e91c978217`。
- source_bundle SHA：`f8a780d6279a215c2f04de8d44e76fda690672038b8db50ccc3fcf6a22b7962c`。

[完整验证](experiments/market_phase_output/full_validation.json)、[同步明细](experiments/market_phase_output/synchronization.json)、[配对comparison](experiments/market_phase_output/comparison.json)、[机制62](62_Signed_Market_Phase_Output.md)绑定同一run。最佳count判断不自动改变，冻结targets不改。

## 本档结论

升温在三城明显集中：公平年度首次hot P10–P90宽London1032→84月、Lisbon1380→266.4月、Venice612→96月；同期hot峰占比62.5%→100%、43.04%→93.67%、69.16%→99.07%。这是地点时序结果，不只是市场自身曲线变尖。

负半段尚未实现及时共同退潮。市场峰后首负I开始时已hot cohort，10年后London仍119/119、Lisbon23/23、Venice92/93达到20。公平年度退出宽虽504→96、312→128.4、480→384月缩窄，不能把它等同负项直接冷却或因果锁相；同期出生导致私人疲劳更同龄等机制未被消融区分。大部分负offer服务内仍净升或无写回，source/adj可抵消本次负项；整月反应另算。

历史时间严重过早：24/24均到达，但严格容差0、累计2tol4，negative5；直接dynamic19/7/11，用户最佳count21/6/14。此试验显示“更同步”与“历史日期更准”是不同目标，不作为新的最佳版本。若后续继续，需单独审视负半段/衰退节奏，而非统一放大正向增益；本轮没有追加参数试验。
