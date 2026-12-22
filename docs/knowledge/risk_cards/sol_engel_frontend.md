# Engel frontend contract

> **Verified 2026-11-18:** the no-profile baseline restored complete location/country Engel tooltips, sorted goods details, purchasing power, the HUD and dynamic maps. The user confirmed smoothness in the final EU5 1.4.9 sample. See the [current handoff](../SOL_Religion_Culture_Replan_Handoff_20261119.md).

## L2 tooltip scale (2026-12-22)

The 1:1 offline comparison uses the 520 px location panel as the reference. Keep the 380 px substitution, 440 px Engel and 420 px formula cards at 13 pt body, 12 pt notes and 18 px goods and tier icons. Override both dimensions of the native row height constraint to avoid 30 px rows. Keep the 36 px title icon and 18 px subtitle slot in the instance header. Use [the GUI notes](../../guides/EU5_GUI_SOL_Notes.md#read-only-formula-hovers-2026-12-21), `data/sol_ui_f_spec.yaml` and `test_l2_bilingual_geometry` in `scripts/test_sol_substitution_ui.py`. Check both language catalogs including JTG goods, the Vienna market bands, each visible and scrollable row, and the current badge over the unused veil.

## Location window source (2026-12-22)

Use Construction Manager 2.2.21 for stable and standalone. Preserve all seven
CM `.Execute` calls. Four toggle auto-expand and three preserve it on normal,
Ctrl-click and Shift-click upgrades (CM lines 8214, 8226 and 8239). SOL adds none.
Audit both inline cards and every vanilla declaration against the game snapshot.
Verify CMF + CM + SOL and vanilla + SOL with `test_sol_location_window.py`. Keep the Glorp HUD
independent. See [CM integration](../../guides/EU5_GUI_SOL_Notes.md#construction-manager-2221-2026-12-22).

## Location panel startup crash (2026-12-22)

The later 02:04:40 log rejected sizing on the container and parent sizing on
a widget. Only the vbox drives height. Compare the neutral panel layers to
vanilla without the five ExtraTooltipInfo tints. Empty overrides alone passed
offline expansion before the live error. Keep actual hover contexts separate.

Two minidumps showed 3,904 layout cycles. Keep percentage decorations outside
auto-sized boxes even with `ignore_layout = yes`. Only content drives height.
Run the five-target AST regression in `test_sol_location_window.py` and compare
the three rendered tabs. A clean preview alone missed the crash. See the
[dump evidence and frame layout](../../guides/EU5_GUI_SOL_Notes.md#location-panel-startup-stack-overflow-2026-12-22).

## Bilingual UI showcase (2026-12-22)

The user's fourth poster review requires the Engel Curve tooltip on the left, Age of Coffeehouses in the centre and the new local Living Standard detail tab on the right. Check `git diff main` alongside `git ls-files -o --exclude-standard` before identifying new interfaces. The main branch already displayed grouped goods and multipliers. Keep the inactive native tabs intact and describe the active tab in the caption.

The follow-up review requires the native location window above its detail tab. Expand stable `location_window.gui` with the shared renderer at 2×. Locate `sol_location_living_standard_button` within the main `location_card` and cut the continuous header just below the card bevel, before the 3D viewer. Use the window's own `sol_location_detail_panel` with the toggle open for the second view. Preserve the SOL icon and value inside the gold rim and point one thin gold arrow from the button to the detail header. Keep the caption baseline common to all three columns.

Use the same Vienna estate data in both states. The default location preset has 31.6K people and Chinese city, market and province names. Override those fields and the rank title for the poster. Verify 64.0K, 11.8 and the high tier against the rendered table and its weighted mean. The [audit](../../analysis/SOL_ui_poster_audit_20261222.md) records the crop, footprint and SOL-only optional queue hook.

Composite all six shadows before placing any panel. The initial offline comparison found shadow bleed across the neighbouring situation panel's right edge. Verify every panel after drawing captions, rules and arrows. Allow changes only along the protected rims and clear paths below them.

Keep the entire button face untouched beyond the 3 px rim. In the [poster generator](../../../scripts/gen_sol_ui_infographic.py), Pillow's 5 px corner radius intruded by one pixel at each inner corner. A 4 px radius passes the same mask check. Keep the arrow continuous from the bottom centre of the button and leave both ends free of dots and diamonds.

The left column follows two hovers. In [SOL_lshud.gui](../../../src/stable/in_game/gui/SOL_lshud.gui), hover `sol_lshud4_section_2` to show `SOL_LSHUD4_tooltip_2`. Clicking selects the map mode. Hover the whole `sol_balance_total_row` to show `sol_engel_country_total_tooltip` with `sol_budget_header_country_total` and `sol_l2_nested`. Render the entire HUD row and primary tooltip, then take the 500×64 total row from its measured bounds. The [audit](../../analysis/SOL_ui_poster_audit_20261222.md) compares the two crops. On the poster only, scale the 500 px primary row and 440 px Engel card to the same display width. Use the same 3 px gold rim and open arrow for all three links.

Drive every purchasing-power value and the asymmetric bar from the same national and estate snapshots. Compare the actual HUD and row percentages with the nested formula, funds and basket. Use the same national standard, world average and substitution weights for Vienna. Check the national and local tiers separately. Divide goods shares by allocated funds and scale their bars to the largest target. Keep all eight rows inside the native viewport.

Run `scripts/gen_sol_ui_infographic.py --lang all --audit` to rebuild the [fourth poster](../../analysis/SOL_ui_poster_audit_20261222.md). Read the current stable panels with the workspace renderer. Use a fresh process per language because the renderer binds language at import. Override the Chinese-only Vienna name from `scen_location.location()` for English and supply the detail view's estate populations in people, with the total in thousands. Keep the full renders proportional, use only five external labels and check the rendered UI text as well as the captions for decorative marks. Never paint replacement UI, dots or diamond patterns.

The [situation generator](../../../scripts/gen_sol_obsession_situations.py) and all three packages' heat maps share `SITUATION_TITLES` in [gen_sol_obsession_trial.py](../../../scripts/gen_sol_obsession_trial.py). Keep the middle caption identical to the localized situation title, including the English article when present. The poster checks the rendered title against its caption. [Title and map regression](../../../scripts/test_sol_obsession_situations.py) covers both languages.

## Bilingual UI labels (2026-12-21)

The user wants concise labels without middle dots or bullets. Omit the estate on total rankings. Use localized parentheses around goods groups and three equal centered cells for local Engel factors. The PP population line comes from its upstream window and needs the same treatment in the compatibility generator. Scan all five generated packages with test_no_dot_separators_in_deployed_ui in scripts/test_sol_engel_ui.py. Preserve transliterated names in historical event prose.

## Calculation hovers (2026-12-21)

Keep all formula work in read-only GUI scalar projections. No monthly or yearly logic, new persisted state, loops or Execute calls. The HUD, purchasing-power map and detail page use the whole row. Make both child labels transparent. On SOL and ranking pages keep native estate and flag targets separate from numeric hovers. Route headers through sol_l2_nested. Use the retained SOL numerators and rank-specific counts. Never recompute historical taxes from current values. Derive price bands only from the cached market weight, respecting the closed middle interval. The 238 removed amount targets are a fixture count. Verify the generated caller trees in both languages and the five effective packages with test_sol_engel_ui.py and test_sol_substitution_ui.py. See the 2026-12-21 formula section in EU5_GUI_SOL_Notes.md.

## Location card living standard (2026-12-20)

Keep one bare `sol_location_living_standard_button` before population in the main card override. Preserve inherited `Location`, the native compact hover and a fixed 82×30 frame. Distinguish unset `sol_location_sol` (—) from zero (0.0). Hidden or absent widgets must leave no spacer. At 1:1 the expanding market recovers 83 px. Its full width depends on the card's left group (82 px on Glorp, 100 px on vanilla). Verify with `test_sol_location_window.py`, `test_sol_substitution_ui.py` and the offline renderer. See the public integration section of `docs/guides/EU5_GUI_SOL_Notes.md`.

The main card action owns the localized open/close title. Leave `tooltip_ui_action_block` inherited in `sol_compact_hover`. Vanilla `location_tooltips.gui:1555–1593` supplies the manual row pattern and `main_menu_cooltip_types.gui:1734–1769` binds the action. Keep `StandardofLiving_tooltip` for the map. Only view-local tab and open state may change. The three Engel amounts stay in the purchasing-power row hovers. Detail grids use the local market scope. Center the JTG 516×540 viewport at x=2 inside the 520 px panel. Reserve 16 px on the right so cards use all 500 px. Verify row count, scroll clipping and both action titles using the generated files.

## Second-level goods cards (2026-12-21)

Pass the actual grid group into each hover. Lumber and paper have multiple memberships. Keep 20 transparent group labels free of duplicate tooltip bindings. The 380 px summary and comparison tables use only existing country and market caches. Local cells keep both price weight and country multiplier, with independent missing states. Keep the gold current marker visible for unconsumed goods. Apply the nested header template on the tooltip instance to isolate it from parent overrides. Base, PP and JTG use identical relative file names. See `scripts/sol_substitution_tooltips.py`, `GoodsHoverBindings` in `scripts/test_sol_substitution_ui.py` and the bilingual offline checks in `docs/guides/EU5_GUI_SOL_Notes.md`.

## Substitution grid and local purchasing power (2026-12-22)

Compare the unrounded country demand multiplier at 0.125, 0.25, 0.5, 2, 4 and 8. Exact powers of two stay in the milder tier. Throughout [0.5, 2] show the dim equal sign without L1 tint and use `#high` with `@price_stable!` in both L2 tables. Red applies below 0.5 and green above 2. Keep market price weights and HUD selection independent. Run `test_seven_substitution_levels_in_grid_and_hover` for the [15 boundary samples and three interior checks](../../guides/EU5_GUI_SOL_Notes.md#separate-substitution-level-icon-row-2026-10-23) on local, HUD and map views.

Fill each row from the left with up to four cards. Start each tier on a new row. Required uses 4+1, Daily uses 4+3 and Luxury uses 4+4. Use the same 500 px grid for tooltips and detail, with 122×59 cards, 4 px gaps and 18×36 cells. Keep DETAIL identical to COMPACT except for the detail flag. Match the national vertical spacing per target, including PP’s 1 px gaps. Tab 2 shares the HUD’s 500 px rows, 244 px track and 64 px total row. Keep the combined location map’s 52 px total. See the [offline panel measurements](../../guides/EU5_GUI_SOL_Notes.md#sol-scenario-adapter). Wrap after six goods and add 1 px between cells. Keep the 24 px bands and dim neutral markers. Offline checks in `test_sol_substitution_ui.py` cover card placement and all seven marker bounds.

Keep a single `# SOL_UI_SECTION country_goods` immediately before the HUD and country map goods vbox. Both start with Required. Only locations use `SOL_GUI_SECTION_LOCAL_GOODS`. The purchasing-power map reuses the local tooltip. Keep its 500×52 total and 500×32 estate rows in one column, with one shared ruler. The 500 px HUD purchasing-power surface is independent. Base four/five-estate views must fit within 1000 px without scrolling, including 12 px preview margins. Only JTG scrolls. Fit the first five rows above the fold and keep the last row reachable. Reserve 16 px for the 12 px native scrollbar and clearance inside the original frame budget. PP country views fit by tightening vertical gaps. Check `test_single_estate_column_and_scroll_bounds` and `test_tier_banners_and_section_titles`. M&T inherits the base UI.

### HUD and country rank alignment (2026-12-20)

The user observed row drift with rank 405 and leaders of different name lengths. The old inner leader textbox was automatic even though the other data cells disabled autoresize. Lock the 520 px table, every column and the three nested leader cells. Keep the outer leader slot when the inner content is hidden. Give headings and the ellipsis expanding rows, with the ellipsis right-aligned inside the first 42 px. Use the same fixed cell helper on the 460 px living-standard table. Check actual columns in `test_rank_stress_fixed_columns` and both compatibility outputs in `test_compatibility_tables_match_the_shipped_base`. Native acceptance remains pending.

Show supply through the bright and dim goods icons alone. Keep the entire header for the group label. Omit the fraction, gold progress bar and their per-group sums from the kit and all generated overrides. Retain the shared bar textures and the purchasing-power tracks. See `scripts/sol_goods_ui.py`, `data/sol_ui_f_spec.yaml` and the rendered card bounds in `scripts/test_sol_substitution_ui.py`.

The seven levels read the initialized country multiplier. Use the same readiness and direction for the two background layers. Keep the two supply images mutually exclusive. See `scripts/test_sol_substitution_ui.py`, `scripts/test_sol_lshud_ui.py` and the [GUI guide](../../guides/EU5_GUI_Modding_Guide.md). Evidence is offline only.

## Round 4.3 snapshot contract (2026-11-30)

Every eligible location keeps its PP funds and fixed baskets, including the total balance used by the map. The location Engel snapshot adds the six subscribed occupation counts beside the twelve economic factors. Laborers, peasants and soldiers have individual class costs even though they share a commoner curve. Tooltip ScriptValues read the snapshot, preserve the tiny-weight endpoint fallback and compute luxury from the remaining funds. The GUI keeps its existing read-only entry points. Native hidden-widget evaluation frequency still requires measurement.

Country PP and Engel budget rows bind to Player.MakeScope. The foreign-country map tooltip uses the separate country goods dataset. Human countries accumulate normalized amounts during their economic refresh. Demotion retires the country display once and keeps foreign location tooltips available. The economic consumer clears sol_engel_funds_prepared independently of these display paths. Target-specific PP and Engel schemas reject pre-A2 display data until the next refresh.

## Historical UI isolation rounds R6–R8 (2026-11-17)

R8 removed both Engel levels after R7 still stuttered. R7 had removed country Engel alone. The round-specific manifests remain available for diagnosis. [R8 record](../../analysis/engel_all_tooltips_r8_return_r5_20261117/README.md), [R7 record](../../analysis/engel_country_only_isolation_r7_20261117/README.md).

User results: the first four UI removals still left stutter; round 5, with all Engel UI absent and legacy goods cells/status/hover returned to beta's chain, was reported **not stuttering**. Round 6 restored all local/country Engel types, attachments and country goods detail while preserving the fifth-round sol_goods_ui and four-section HUD source bytes. The user subsequently reported that R6 stutters again. No unique binding or root cause is proved. A same-control-count fixed-sample comparison was proposed but is not implemented/confirmed; flattening ready guards is only an alternative, not the decided next action.

Old goods cells still use combined T/B and status-only guards without E/B/T/E decomposition hover; the historical R6 six-slot selection used T/E. The restored beta path uses combined T/B. All economics, caches, statistics/sorting, JTG readiness repair and subsistence 0.9 remain unchanged. Restore was source-only from a verified full-UI snapshot followed by regeneration, not old GUI replacement. Local/country 6 types each and 24/42 attachments return; old goods cells remain beta-identical at 21 direct references per seven-arrow cell.

The round-6 record and guarded restoration script are historical recovery evidence. Current session work starts from the verified no-profile tag.

## JTG presentation-schema packaging regression (2026-11-17)

Timeline: the user first reported noticeably less stutter, then reported that purchasing power no longer displayed. That intermediate improvement alone was confounded by the display failure. After the JTG readiness repair, the user explicitly confirmed on 2026-11-17, “的确是修复了”, and endorsed a reusable cache-first UI rule. Purchasing-power restoration is now user-confirmed; retain the qualitative improvement feedback and final confirmation without inventing an additional post-repair FPS/ms or A/B measurement. No single binding or native per-widget frequency was isolated, and this is not acceptance for every mod/save/multiplayer combination.

Root cause verified from actual generated packages: JTG's runtime published `sol_pp_ui_schema = 393609861`, but `_new_substitution_blocks` omitted `sol_pp_ui_ready_display` and `sol_engel_ui_ready_display`. They inherited the base getters requiring `517559921`, so both location/country purchasing-power and budget readiness remained false even after a full economic refresh. The shipped JTG goods-ready override was present, which is why the previous five-target test's goods-only assertions passed. Deployment files in the game's `game/mod/stable` and `game/mod/sol_jtg_compatibility_submod` matched the affected worktree files; recent logs mounted both, but mount records alone are not a complete active-playset proof.

The JTG packaging filter must preserve all three target-specific readiness helpers as explicit `REPLACE` definitions. Regression checks compose the final generated base/compatibility value and effect files, match the producer and consumer identities, then run the actual country driver and assert country **and** location PP readiness, funds, y/balance and Engel readiness/shares. Never substitute unfiltered `render_values(profile)` output or manually inject a matching schema into a fixture. This repair changes no cache arithmetic, lifecycle, migration, economic demand or GUI write behavior. Offline final-package and actual-caller checks passed, followed by the user's native display-repair confirmation. Shared engineering guidance is now `gui_display_formulas_need_precomputed_cache`; the audit records the evidence sequence.

## Cached presentation and hidden-tooltip constraint (2026-11-17)

**User report / implementation requirement:** the user reports frame stutter while time advances, including without opening tooltips; pausing removes it on the political map. The user explicitly requires treating unopened/hidden tooltip bindings as potentially evaluated. Do not dismiss this path because an offline renderer expands tooltips lazily, or because a tooltip is closed. Retain the user's engine experience that expandable/unopened tooltips should be budgeted as potentially per-frame work; no independent native cadence was measured. Latest feedback says the scene still stutters while beta without Engel does not. Whether location-level Engel tooltip evaluation causes this stutter is the hypothesis under test; keep caching code while isolating modules. Official `_script_values.info:13–14` independently states formulas are recomputed each time evaluated.

Presentation arithmetic now belongs to the existing economic refresh. PP caches y, balance, negative/positive fills and both integral cursor stretch weights for each of six pools at each location and once after country accumulation. Engel caches three category shares per pool. The existing positive-goods ordered-key callback writes country typed share/bar maps after sums and maxima are final; no extra population, market or country-solver traversal is added. GUI rows retain the cached positive goods order and read the three amount/share/bar maps; three verified static-texture bars remain, with no live normalization. `sol_pp_ui_schema`, `sol_engel_ui_schema` and `sol_engel_goods_ui_schema` are versioned target identities. Missing/old/wrong-target caches show unavailable until the normal refresh; no live formula fallback is permitted. PP remains independent of substitution, and all clear/reset paths invalidate matching presentation state. Empty-map cleanup checks guarded sizes across amounts/shares/bars.

This deliberately trades storage for less work at unknown GUI refresh frequency: 54 numeric fields plus two schema values per eligible location; 54 numeric fields plus three schema values per country; and two numeric typed-map entries per positive country goods row. Existing economic targets, pool funds, budget amounts, sorted order and refresh cadence are unchanged. The user's qualitative improvement feedback and final display-repair confirmation are recorded above. Exact native costs, per-binding attribution, fixed-point engine boundaries and broader hover/multiplayer acceptance remain separate; fewer expressions is not a CPU-time measurement.

## Native visibility report and redeployment outcome (2026-11-16)

The user initially reported that the outer purchasing-power tooltip opened normally but its estate-row Engel sub-tooltips did not appear at either the HUD or location entry. Investigation used the `engel-curves` worktree and found matching current stable deployment hashes and a fresh game process, with no Engel-specific GUI creation/API errors in the inspected session logs. Child-widget hover interception was considered only as a hypothesis: no transparency fix was written, generated, deployed or tested before the user redeployed and confirmed that the tooltips were visible again. The root cause is unconfirmed; do not record this as a proved transparency bug/fix or as proof that stale deployed files caused it.

The accepted UI remains descending country allocated-budget goods with percentage followed by the existing target amount, plus location/country funds-budget tiers. The user-deleted subtitle, second subtotal and explanatory note remain removed. The user confirmation establishes current stable tooltip visibility after redeployment, not exhaustive numerical, migration, compatibility-target or multiplayer acceptance. Offline caller-driven rendering and schema/geometry tests are separate evidence, not a substitute for native mouse-hover testing.

## Current budget-target display contract (2026-11-16)

Evidence: the user authorized the direct reuse of the existing dynamic allocation target after the whole-save cost/error audit. This section supersedes the older post-solver/current-price display semantics below; the economic allocation and purchasing-power system remain independent of this display change.

- Locations show only the three Engel funds-budget amounts and their funds-budget total. They have no per-good rows or per-location good/max caches. Reuse the existing factors and fixed class reference costs, combine laborers/peasants/soldiers inside the shared commoner funds pool, then normalize class budget amounts to the eligible pool's funds F. Aggregate amounts before country/total shares. This normalization is display-only, not a new economic demand coefficient.
- Human countries retain per-estate and total goods rows. AI countries retain the three budget categories and clear stale goods detail on their scheduled refresh. Reuse each already computed target contribution for its estate; retain the existing refresh-local `sol_sub_target_<good>` rather than recomputing quantity, market price, preference, supply or location finalscale. These are allocated budgets T, not post-solver demand expenditure or actual purchases. Unmet group budgets remain unmet, so allocated goods totals can be below the funds budget; never transfer that difference into another group or force goods totals to F.
- Existing `sol_engel_<pool>_{need,daily,luxury,sum}_display` now reads funds budgets. Goods use `sol_engel_<pool>_allocated_sum_display` as the percentage denominator, while the bar uses the maximum allocated good amount in the same country/estate. The screenshot-directed user simplification removes the visible allocated-goods subtotal and explanatory note; allocated_sum remains internal for percentages. Do not recreate a second subtotal or the deleted explanation elsewhere.
- `sol_engel_budget_v2_ready` and country-only `sol_engel_target_goods_v2_ready` are independent schema markers. The read-only interfaces are `sol_engel_ready_display` and `sol_engel_target_goods_ready_display`. Old saves missing the new schema show pending until a normal synchronized refresh. A budget-ready country with target data pending shows a pending goods section; a target-ready country with budget data pending still shows its valid goods section. Never use positive sums/maxima as schema readiness.
- With a positive reference basket, valid zero funds display numeric zero amounts and undefined-share dashes. A zero basket has no budget allocation, undefined shares and no pie; do not create a tribesmen basket from its nonzero funds. The independent sol_pp funds/basket metric is unchanged.
- Keep the native estate-label tooltips, existing row-owned single-child tooltip attachments, target-specific goods lists, tier colors and bar textures. All UI getters stay read-only; no GUI Execute or economic writes. Backend generation owns the target schema and migrations; normal refreshes must not repeatedly initialize or clear retired location-good arrays.

Source owners: `scripts/sol_engel_ui.py` and `scripts/test_sol_engel_ui.py`; native type references were resolved with `guidef.py`. Offline review expands the actual HUD purchasing-power row's commoner tooltip in both languages, including old-schema pending, partial readiness, zero funds and zero basket states. Native hover, multiplayer and engine refresh acceptance remain separate checks.



- Prioritize implementing the UI so gameplay and runtime interfaces can be reviewed against it.
- Total row shows all estates combined, never a commoner proxy. Sum category amounts first, then compute shares; never average estate percentages.
- Until the backend exists, show explicitly labeled DEMO DATA in game, not invented live values. Keep it presentation-only: no economic cache writes or GUI Execute calls.
- Historical demo-stage rule, superseded by the authorized live unification below: the bar did not adopt demonstration y or amounts. Current purchasing-power surfaces read the real fixed-reference y cache.
- Keep native estate-label tooltips and funds/baseline explanations. The parent row owns the Engel tooltip.
- Country/total aggregates have no unique curve segment. A zero basket means undefined y/shares, zero amounts, no pie, and no new tribesmen demand.
- Source: scripts/sol_engel_ui.py, generated by gen_sol_ls_gui.py. Stable/standalone own types and localization; PP/JTG regenerate their row hooks, M&T inherits base UI.
- Before live integration, decide B0, shared-commoner allocation and price conversion. Do not infer these from sample numbers. See docs/technical/SOL_Engel_Curves_Implementation_Plan_20261111.md.
- Ask the user promptly when implementation raises a product question; do independent work while awaiting replies.


## Screenshot-directed compact tooltip (2026-11-16)

The user explicitly removed the shared subtitle above the pie, the country allocated-goods subtotal row including its currency amount, and the grey explanatory note, in both languages. Do not restore these elsewhere. Keep the top title, pie/three classes, funds-budget total, divider, sorted goods and independent pending/empty/schema states. allocated_sum stays internal; backend and sorting are unchanged. Removed widgets leave no placeholder spacing; localization keys may remain unused.

The user subsequently requested each country goods row's existing allocated target amount after its percentage. Read the same amount-map value with two-decimal formatting and the currency icon, in a separate fixed-width right-aligned cell. This is display-only, with no new backend amount, arithmetic, allocation or sorting; it does not restore the deleted subtotal or explanation.

## Cached descending country-goods rows (2026-11-16)

The user authorized descending allocated-budget rows without a special tie key. Each economic refresh builds country-owned `sol_engel_<pool>_goods_amounts` maps and `sol_engel_<pool>_goods_order` persistent goods-scope lists. The native ordered-key iterator sorts actual amounts, then appends positive entries to the list. GUI rows read that list; they never perform sorting, recompute ranks or execute scripts.

`sol_engel_target_goods_ready_display` requires the target budget schema plus `sol_engel_goods_order_v3_ready` matching the compiled target/goods/tier identity, not just a v3 boolean. Old v2 caches and another target's typed-goods list remain pending. The GUI first selects a literal list name with `Select_CString`: ready uses the actual list, unavailable uses reserved `sol_engel_empty_goods_order`. Only then does it call `GetList`. Never fetch two lists before selecting, or rely on visibility to stop an invalid old goods scope from materializing. Budget-v2 readiness stays independent.

Rows bind `Scope.GetGoods`, read the country literal-estate amount map with `Goods.MakeScope` as key, and use native `Goods.GetIcon` and `Goods.GetNameWithNoTooltip`. The existing `good_bar_texture` palette is compiled by `good_tier_ids` into a schema-initialized global `sol_engel_goods_tier` map; legacy numeric tier IDs map to the current green/blue/purple Engel palette through three static-texture comparisons. Historically shares and bars divided amounts in the GUI. The 2026-11-17 cache revision stores amount/allocated_sum and amount/max_good in typed maps at refresh; no UI division remains; their cost is separate from economic refresh sorting. Equal-valued order has no additional guarantee.

Source chain: vanilla `common/expedition_types/treasure_fleet.txt:168-171` writes persistent `visited_countries` with `add_to_variable_list`, and `gui/panels/organization/middle_kingdom.gui:350-353` reads the same leader-owned list via `MakeScope.GetList`/`Scope.GetCountry`. DMSD `gui/shared/aaa_dmsd_expense_tooltip.gui:327-345` demonstrates goods datamodel promotion and amount-map lookup. Official `data_types_script.txt` declares `GetVariableFromGlobalVariableMap` (:34), `Scope.GetGoods` (:1896), `Scope.GetVariableFromVariableMap` (:2352) and `Scope.GetList` (:3274). Native localization `main_menu/localization/simp_chinese/interfaces_l_simp_chinese.yml:4914` uses `Goods.GetIcon` inline; `data_types_common.txt:1123` and native `character_lateralview.gui:1419` establish `Select_CString`.

Offline tests bridge these verified APIs to effect-interpreter output; the bridge neither invents nor sorts list entries. Tests force evaluation of the actual tooltip datamodel with an invalid stale list and assert that only the empty list is read while unavailable. Caller-driven English/Chinese previews use real allocated runtime budgets and verify descending positive rows, native icons/localized names, tier colors and scrolling. This does not establish native game list-order or tooltip acceptance; a live native smoke check remains separate.

## Historical backend display decisions (2026-11-13; superseded by budget-target display)

User approved full implementation: powers .5/1/1.5, 16 segments 0..10, last-segment linear extrapolation, retain the country solver and no new per-location budget normalization. Frontend now reads final demand expenditure, explicitly not fulfilled purchases. Demo values are offline fixtures only.

B0 uses final fixed emitted quantities and fixed reference prices, not current market prices; shared commoner funds and y are prepared once. Curve f=S/C uses equal subscribed-membership alpha, also used by the offline explorer. Quantize shared endpoints rather than separate slope/intercept pairs to preserve boundary continuity. Category-adjusted population maps scale the fixed group budgets once, never cancel inside weight normalization. Country goods modifiers and cultural/religious factors affect weights, never B0 or the fixed group budget. Display attributes final goods costs by fixed alpha; aggregate amounts before shares. Finalize display after the solver. Standalone panel aggregation must not recompute and overwrite final location scales. Clear maps and ready markers through native economic lifecycle; inactive repeated cleanup is a no-op. Code: sol_engel_runtime.py and test_sol_engel_runtime.py. Native fixed-point range, save migration timing, multiplayer and performance remain in-game acceptance items.

## Runtime tooltip attachment correction (2026-11-13)

User runtime log reports malformed item descriptions in SOL_lshud.gui at total/nobles/clergy/burghers rows. Engel tooltip names are types, so the row must contain `tooltipwidget = { sol_engel_country_nobles_tooltip = {} }`, not `using = sol_engel_country_nobles_tooltip`. Keep native Estate_tooltip wrappers intact. Shared rule gui_tooltipwidget_type_inlined_instead_of_single_child owns the engine finding. gen_sol_ls_gui.py is the single row owner; regenerate HUD, location/country and compatibility consumers. Regression checks the four local and four HUD consumers; manual offline validation expands all six actual HUD attachments and renders their true tooltip root. A previous standalone content render did not validate the attachment and cannot prove native tooltip creation.

The row instance also overrides title_icon, title_text and concept_link_obj, so outer HUD tooltip overrides cannot replace the estate-specific Engel heading. Actual HUD lazy expansion verified all six estate/total titles; attached_nobles_zh.png is the caller-driven preview.

## Historical market-price normalization stage (2026-11-14; E-budget authority superseded)

User approved the scoped change costed in docs/analysis/market_budget_cost_20261114: keep B from existing supplied/subscribed q*p0*E slices, use W=sum(b*w*p/p0), then apply the existing Engel average once. Current production AST reproduces the estimate (2.1075% extra substitution arithmetic, 0.3316% extra country-round effect/condition nodes under the declared HUN heavy-path scenario). No shortage-budget transfer, per-location normalization, solver replacement or purchasing-power UI unification was authorized by this change. Five-target market-price shock and lifecycle tests use an independent money-constraint oracle. Do not claim national/per-stratum final or fulfilled-consumption conservation from the group identity.

## Historical full-group cache stage (2026-11-14; shortage boundary retained, dynamic budget authority superseded)

User explicitly requires group target budgets to remain unchanged under shortages; when a whole group cannot allocate, retain it as unmet budget, with no transfer to other groups. B sums full subscribed members, W only counts supported positive-weight costs. Cache static quantity numerators at generation time, but read default prices and external E each country refresh. Lazily build each population's slices/group totals on first use and reuse across its markets; cleanup afterward. Do not silently retain these dynamic budgets across refreshes. Persist unmet amounts per group plus total, reset before every solve and clear when disabled; they are not final actual spending. Current conservative HUN structural model shows -7.1244% substitution arithmetic and -1.9302% whole-round effect/condition nodes versus the prior market-budget implementation; see docs/analysis/fixed_group_budget_20261114. This is not engine timing and does not establish final per-location/stratum conservation after aggregation/solver scaling.

## Historical fixed-budget and live Engel contract (2026-11-14)

The following design was recorded on 2026-11-14. The current runtime is documented in `sol_demand_budgets.md`. Group slices, reference budgets and Engel C/B0 costs are generated from each target's final quantities and fixed reference prices. Runtime prices only normalize weights and value final demand. Goods modifier percentages add into a nonnegative weight factor; native nonzero culture/religion preferences move into target-resolved profile weights, while original zero prohibitions remain.

Retain the old live UI: funds are prepared once, commoners share one funds pool/y, class factors are applied once, and the existing country solver finalizes the same location coefficients before display. Tooltips report post-solve model demand expenditure at full current prices, not actual purchases. Aggregate amounts before shares; a country/total has no single segment. Purchasing-power surfaces now use the authorized fixed-reference y cache described below. Caller-driven tooltip attachment verification remains required.

The user does not require precise delivery of goods to individual populations. Acceptance concerns nominal fixed-budget construction, group allocation, four-stratum country-solver expenditure/error diagnostics, and accurate final model-demand UI. Country goods aggregation and common location coefficients create known approximation errors; report those errors objectively, without adding per-pop/profile exact-consumption acceptance or a new location budget normalization.

The performance numbers in the two historical sections describe their recorded source snapshots only. They do not measure the combined fixed-budget/diet/Engel backend. Preserve the three-category reporting and actual-save provenance policy in `sol_performance_analysis.md`; do not extrapolate these percentages to the current tree.

## Unified live purchasing power (user-approved 2026-11-14)

Location, country, HUD and purchasing-power map use the same live Engel input: y = consumable funds F / fixed reference basket B0. The bar percentage is (y - 1) * 100%; presentation bounds do not clamp the statistic. Country and total values divide summed funds by summed B0; never average location or estate percentages. Laborers, peasants and soldiers share the commoner pool once. The same generation-time quantity/reference-price helper defines Engel and purchasing-power B0.

Independent sol_pp statistics remain available when substitution is off. sol_pp_prepare_location runs with existing funds preparation; sol_pp_reset_country and sol_pp_accumulate_country use existing raw/solver location passes. Only eligible land locations with an owner and market prepare ready data; country aggregation follows the same ready-location selection. This adds no location traversal and changes neither solver raw costs, matrices nor goods allocation.

Cache ownership: location/country sol_pp_<pool>_funds and sol_pp_<pool>_basket, plus sol_pp_ready. Pools are nobles, clergy, burghers, commoners, tribesmen and total. Read-only sol_pp_*_{funds,basket,y}_display and sol_pp_ready_display are the presentation interface. Engel reuses these reference baskets. Master SOL-off or ownership/location cleanup clears PP caches. Ranking and annual history remain the separate SOL amount metric.

Require ready data and positive B0 for numeric ratios, funds/basket pairs and bar cursors. Missing/not-ready/zero-basket rows show a dash; maps use default color. Internal fallback zero must not turn unknown data into -100%. Valid zero funds with positive B0 is y=0 and legitimately displays -100%. Do not insert a GUI denominator floor such as 0.0001 that invents a ratio for a zero basket.

The current UI displays location/country category budgets from available funds and separates country-only reference-price goods targets from those budgets. This unification does not require exact per-pop goods delivery. Runtime checks cover shared input identity, amount-first country aggregation, substitution-off, master-off cleanup, undefined guards and unchanged SOL ranking/history. Report test counts and engine acceptance only from actual checks.

## Separate Engel and substitution display components (2026-11-15)

Country per-good displays decompose the existing baseline B, an Engel-only original-basket amount E, and the existing allocated target T. Show E/B as Engel and T/E as substitution/price-weight adjustment; retain T/B as the combined country modifier. Here B is the price-weighted per-good country baseline, distinct from fixed-reference purchasing-power B0. These amounts describe demand targets, never actual purchases.

Substitution arrows and the HUD's up-to-six enhanced goods select from T/E, not T/B. Goods tooltips label the Engel component, substitution component and combined result separately. Missing/old component caches or a zero denominator do not license a fallback to the combined result; display an unavailable component rather than inventing a pure effect. Engel expansion alone must not populate substitution gains.

The added E accumulation reuses existing active-cohort/good traversal and shared half-half class mixtures. No new population/market pass, global map or solver behavior is part of this display change. Preserve the existing purchasing-power input y and the final post-solver/current-price category amounts; neither is replaced by these component ratios. Final field names and validation status follow the confirmed implementation, not the historical combined-only tooltip contract.

### Confirmed presentation interfaces and ownership

Use sol_substitute_<good>_engel_display for E/B and sol_substitute_<good>_allocation_display for T/E, guarded by sol_substitute_<good>_components_ready and the country sol_sub_components_initialized lifecycle marker. There is no per-good readiness flag; both component caches must exist. The original sol_substitute_<good>_display remains total T/B. Pending old saves and zero-reference cases stay unavailable until the next normal refresh rather than reusing a total as a pure effect.

The enhanced-goods HUD keeps its existing order and six-slot limit, changing only the selection to T/E. The seven substitution arrows also use T/E. Country colors on the substitution map remain unchanged; a map goods hover explicitly binds the country being viewed. Location/player/map tooltip fragments retain their correct scope bindings and distinguish Engel, substitution/price-weight and total. Final backend/UI test counts and native acceptance are reported separately by the implementation owner.
