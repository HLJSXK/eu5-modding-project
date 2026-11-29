# SOL demand budgets and identity preferences
> 2026-11-18 用户批准身份近似更新：以地点原生 dominant_culture / dominant_religion 和 num_pop_type 取代逐POP身份扫描；普通/神职各解析一次，旧schema于原同步生命周期失效重建。历史逐pop设计/估计不再是当前实现合同。固定预算、禁忌、偏好、共同资金池与R9/R10诊断保持；详见需求预算风险卡。


> 当前 Engel tooltip UI 合同已由[2026-11-16 交接](../knowledge/SOL_Engel_Tooltip_Handoff_20261116.md)取代：F 三类预算 + 国家精确 T 商品明细，降序且显示百分比/金额。下方 post-solver 市价显示与旧尺寸/验收描述保留为历史，不改变底层经济曲线/组预算历史。

Implementation and source-evidence date: 2026-11-14. The authoritative maintenance contract is [the demand budget risk card](../knowledge/risk_cards/sol_demand_budgets.md).

For stratum p and subscribed group G, each good has fixed reference slice b(g)=q(p,g)*reference_price(g)/subscribed_membership_count(p,g). Group budget B(G) is the sum of these slices. A current price/preference denominator normalizes allocation inside G; a zero preference removes the good from that denominator without changing B(G). If no goods remain eligible, the budget is recorded as unmet.

Let C(c) be the reference spending in class c. The illustrative power model uses S(c,x)=C(total)*x*C(c)*x^power(c)/sum_d(C(d)*x^power(d)). Generated target-local lookup factors S(c,x)/C(c) multiply the appropriate groups once. The origin is zero; the final segment extends linearly past x=10. Here x is nominal estate liquid funds / fixed estate reference basket, with a shared commoner pool for laborers, peasants and soldiers. These curves are not calibrated to save medians or empirical expenditure shares.

Country refresh approximates each location with its native dominant culture/religion, resolves ordinary/clergy vectors once each, and aggregates num_pop_type quantities into active market/stratum/diet profiles with population-weighted class factors. Individual-pop identities and fragmentation are not read. Goods weights combine price preference, migrated country bonuses and SOL's multiplicative culture/religion preference design. Native masks remain in complete target-resolved identity overrides. The final country multiplier is normalized by eligible reference populations, with target and reference valued at their actual market prices. Location unit-spending caches likewise weight eligible active profiles instead of charging forbidden goods to all populations; heterogeneous market allocations cannot be represented exactly by one country modifier. Preserve this approximation boundary when interpreting the native consumption display.

The risk card records target counts, dynamic-culture fallback and source citations. No new engine behavior is asserted: in particular, source inspection cannot establish whether native positive child factors override parent zeros. Real-game acceptance must check the retained mask, country application, refresh timing, fixed-point error and runtime cost.

Live Engel tooltips retain the restored frontend and report final model demand expenditure at current market prices after the existing country solver. They do not report fulfilled purchases. The user does not require exact individual-population delivery; review country four-stratum spending residuals and per-good aggregate errors as objective approximation diagnostics. See the [Engel frontend contract](../knowledge/risk_cards/sol_engel_frontend.md) for aggregation and attachment details.

## Purchasing-power display alignment (2026-11-14)

All purchasing-power surfaces share Engel input y=F/B0, with B0 from final emitted quantities and fixed reference prices. Country/total ratios are sum(F)/sum(B0), not averages of percentages; the commoner pool is counted once. The signed bar presents (y-1)*100%. Ready flags and positive-basket guards distinguish undefined data from valid zero funds. Undefined rows show a dash, maps use default color, and no GUI denominator floor fabricates -100%.

Independent sol_pp statistics are prepared with existing funds calculation and aggregated in existing location passes. Substitution-off leaves purchasing power available; master SOL-off clears it. The same reference helper feeds Engel and these statistics. Raw solver costs, matrices, goods allocation, SOL annual history and SOL rankings retain their meanings. Final category-spending UI remains post-solver demand valued at full current market prices, not actual transactions.

## Per-good B/E/T display split (2026-11-15)

B is the existing per-good country baseline amount on eligible populations, valued at their market prices. E sums those same original-basket amounts after only the population-weighted Engel class factor, using fixed subscribed-membership class shares. T remains the existing allocated country target. Thus E/B reports Engel; T/E reports substitution/price-weight adjustment; T/B remains the engine's combined country multiplier. B is distinct from fixed-reference B0 and group budgets. These are model demand amounts, not fulfilled transactions; later location-solver scaling remains separate.

The existing good-contribution loop accumulates E alongside B/T, with unique half-half class mixtures computed once per active cohort and reused. There is no new population/market traversal or global-map family, and no solver/allocation change. Components require their own present caches and valid denominators; unavailable old-save components are never filled with the combined multiplier. HUD arrows and enhanced-goods selection use T/E; tooltips identify both components plus total.

The implementation accumulates E in temporary sol_sub_engel_only_<good>, and caches E/B and T/E in sol_sub_engel_multiplier_<good> and sol_sub_allocation_multiplier_<good>. The engel_display/allocation_display/components_ready getters under sol_substitute_<good> expose these values; the unsuffixed display getter and native modifier remain combined. Both caches plus country sol_sub_components_initialized own readiness; no per-good flag is added. Cache removal at refresh start prevents stale values surviving a zero B/E reference. Existing disabled/empty-country cleanup clears the components and marker; normal scheduled refresh makes an old save ready. HUD order/limit and map country colors stay unchanged, and hovered-country tooltip data remains explicitly scoped.
