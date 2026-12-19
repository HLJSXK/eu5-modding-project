# EU5 Script Profiler · Bottleneck Time first, always include Vanilla (原版)

**Required by the user on 2026-12-16 for every profile, including new series.**
Use this contract for chat answers, single-run summaries and every multi-run or
cross-year comparison table. The economy cost-model card covers a separate question.

1. **Lead with Grouped Entry BN Sum** (Σ `profiling.csv` Bottleneck Time, the 108 index).
   Show **Vanilla (原版), SOL（不含痴迷）, SOL（总计）, Obsession / Fashion（痴迷）**
   in the same table. Divide each sum by the same run’s Vanilla sum for **% vs Vanilla**
   and by the sum of all entry rows for **% of All Entries**. Each row contributes
   once to the latter denominator. SOL total already includes Fashion. Use — for
   missing observations or zero denominators. Include this footnote every time.

   入口表 BN 汇总（含少量嵌套重叠，用于横向对比各模块总瓶颈体量，不可直接等同精确帧时间占比）

2. **Peak single-entry BN** follows with the entry name, source row and multiple
   vs Vanilla’s peak. This spike is the largest aggregate row over the capture.
   The exporter’s Max Time is a separate field. Vanilla spreads work across
   thousands of rows. SOL concentrates it in wrappers such as the yearly AI demand
   pulse and the monthly Obsession pulse. Show the Top 12 entries side by side
   for Vanilla, other SOL and Fashion. Trace `sol_obs_month_step` in detail.
3. **Multithreaded Σ Self** from `profiling_roots.csv` and its multiple vs Vanilla
   are auxiliary. Only exclusive detail Self supports additive time comparisons,
   subject to rounding. BN and Total include descendants. Never add the two views,
   subtract shared children or infer thread attribution or elapsed time. The
   non-SOL bucket can include DLC and other mods. Shared pulses can dispatch
   other work. These ratios cannot measure incremental slowdown against a separate game.
4. Preserve both CSVs and their hashes. Use `scripts/parse_sol_profiler.py SERIES --archive YEAR`
   for new exports. For an already copied pair with no manifest, use `RUN --init-archive run2`
   to freeze the workspace source index and observed counts offline. Keep `year: null`
   until supplied. Pass `RUN` alone to verify and reparse, then `SERIES --compare`.
   Check counters and capture windows first. Restart can retain earlier samples
   ([October §0](../../technical/SOL_Profiler_Analysis_20261027.md)). Year labels
   are external. Keep the undeclared raw unit U.

## B+A2 campaign graphic (2026-12-17)

For the bilingual poster pair, run `scripts/gen_sol_perf_infographic.py --lang all --audit`.
The default `zh` and separate `en` output share the 2560×1440 canvas, KPI centers,
bar geometry and footer-free layout. The [2026-12-19 poster audit](../../analysis/SOL_poster_audit_20261219.md)
records the user's preference for plain fills and no dot or diamond decorations.
Use a vertical bar after the version and natural punctuation in notes. Preserve
decimal points and abbreviations. All three generators use the same text,
layout, font coverage and PNG checks even without `--audit`.

Use the [1692 retest](../../../data/perf_logs/obsession_20261216_post_ba2/prof_1692_20261216_223543/)
for all three 1692 segments. For the other nine windows keep measured Vanilla
and Fashion, estimate the removed share of monthly L14 by location visits,
and charge each L74 acquisition the retest A4679 mean BN. Keep the distinction
in the legend. The baseline trigger L47 counts checks. Subtract L48 misses
and verify against A4715 clears. L74 has two equal-count rows for one write.
The annual human land snapshot and cold-owner attribution are proxies because
the CSV has no caller IDs. Check raw and Vanilla-normalized errors separately.

## Evidence from the [1342 archive](../../../data/perf_logs/obsession_20261216/prof_1342_20261216_194117/)

Twelve monthly steps, four services per good, one January call. All 13,457 entry
records recur verbatim in the 116,834 detail rows, including duplicate multiplicity.
For reconciliation, raw entry columns sum to BN 16.561 U and Total 76.532 U.
Detail Σ Self is 69.554 U. The 6.978 U difference alone cannot quantify overlap.

- Within detail, rows 26739 (pulse), 12097 (wrapper) and 16871 (month step)
  each report 0.496 U BN. Only the pulse appears in the entry view (row 3139).
- Within the entry view, rows 1182 and 962 cover 1,480 yearly and 19 monthly
  effects. Their shared update has 1,499 calls (detail 74322). Follow stable
  `A_SOL_economy_effects.txt` L4712 → L4277/L4298 and `C_SOL_substitution.txt`
  L3878 → L3906. **55** named scales in the entry dump also have **482** internal
  reads each in this path (26,510 reads). For example entry 11671 records cloth
  scale L69, 4,710 calls and 0.003 U BN. Detail 70023 shows the L3954 read
  inside substitution. The auto modifier also uses cloth scale at
  `SOL_substitute_global_modifiers.txt` L54. No caller IDs allocate the 0.003 U
  between callers. Matching counts and source identify nesting, not its exact cost.

| Group | Grouped Entry BN Sum U | % vs Vanilla | % of All Entries | Peak single-entry BN U (× Vanilla) | Peak entry | Multithreaded Σ Self U (auxiliary, × Vanilla) |
|---|---:|---:|---:|---:|---|---:|
| Vanilla (原版) | 8.156 | 100.00% | 49.25% | 0.242 (1.0000×) | `support_elective_heir.txt L10` | 60.821 (1.0000×) |
| SOL（不含痴迷） | 7.854 | 96.30% | 47.42% | 6.212 (25.6694×) | `sol_ai_yearly_pop_demand_pulse` | 8.046 (0.1323×) |
| SOL（总计） | 8.405 | 103.05% | 50.75% | 6.212 (25.6694×) | `sol_ai_yearly_pop_demand_pulse` | 8.733 (0.1436×) |
| Obsession / Fashion（痴迷） | 0.551 | 6.76% | 3.33% | 0.496 (2.0496×) | `sol_obs_monthly_pulse` | 0.687 (0.0113×) |

入口表 BN 汇总（含少量嵌套重叠，用于横向对比各模块总瓶颈体量，不可直接等同精确帧时间占比）

Vanilla has 13,165 entry rows in 1342. Comparing only the two largest rows would
hide the difference between 2.05× for the Fashion peak and 6.76% for its volume.
In [run2 (year TBD)](../../../data/perf_logs/obsession_20261216/prof_run2_20261216_201520/),
Fashion volume drops to 0.523 U while Vanilla falls to 6.730 U, raising the ratio
to 7.77%. Both captures show 12 steps, four passes per good and one January call.
Tea node service rises from 36 to 5,252 visits across four passes. Divide by passes
to estimate mean visits per pass. The CSVs provide no unique node or country IDs.

The [October report §§1–2, 8.1, 8.3](../../technical/SOL_Profiler_Analysis_20261027.md)
used detail Self and inclusive Total, with a Vanilla example. The [December 108
series](../../design/obsession/108_InGame_Live_Verification_And_Profiling_20261207.md)
reproduces entry BN indices and detail Self in all three archives. Neither report
established disjoint entrypoints or a standing four-group reporting rule.
