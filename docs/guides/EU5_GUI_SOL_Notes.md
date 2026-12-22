# SOL GUI Modding Notes

Read the [shared EU5 GUI guide](../../.eu5-base/docs/guides/EU5_GUI_Modding_Guide.md) first. This file records SOL-specific screen behavior, experiments, runtime evidence, and design decisions.



## Location panel startup stack overflow (2026-12-22)

**Native crash evidence.** Both dumps in `tmp/crash_diag_20261222/proof.txt` show
`0xC00000FD STACK_OVERFLOW` after 3,904 layout cycles. The 570 px panel and
its 1 px edge reached the same height of 5,740,352.5 px. Under an auto-height
`vbox`, `size = { 1 100% }` can feed the parent's height back into measurement
even with `ignore_layout = yes`. The offline renderer skips those children
during measurement and cannot establish startup safety.

**Source and offline regression.** Vanilla `backgrounds.gui:4015` supplies
three backgrounds. At line 4076, `bg_tooltip_frame` also sizes its host to
`{ 100% 100% }`. Follow `ContextualTooltipType` and `tv_location_wonders_frame`.
Use an unsized `container`. Inside its free-positioned widget only the content
`vbox` sizes the parent. The frame is its sibling. The 02:04:40 runtime log
rejected size on the container and `set_parent_size_to_minimum` on the widget.
It also reported missing tint context at the panel mount. Keep the neutral
body, header and frame layers in `sol_location_detail.py`. Compare them with
vanilla after removing its five tooltip tints. Real hover cards keep their own
tooltip context.
Inset gold backgrounds on the header, footer and frame draw the four 1 px rules.
As a precaution, check both axes of every auto-sized SOL `hbox` and `vbox`
after template expansion, including hidden and ignored children. See
`scripts/test_sol_location_window.py` and `tmp/crash_fix_verify_20261222/01_panel_after_fix.png`.

## Read-only formula hovers (2026-12-21)

**Evidence from generated sources and caller-driven offline rendering.** Use the live row's single-child tooltip binding and a matching instance header derived from `sol_l2_nested`. The vanilla title icon is 42×42. All three SOL L2 families use a 36×36 icon beside a 16 pt title and a 12 pt subtitle in an 18 px box. L1 keeps its existing sizing. Vanilla `main_menu_cooltip_types.gui` defines the icon at line 6, the list at 1573, the contextual frame at 1734 and alternating manual fields at 1921. No click action or script execution is involved.

- The HUD, purchasing-power map and detail tab 2 expose one whole-row budget target. Both label and funds pair pass mouse input through. Keep the 12 budget types and their named elements. The 440 px frame holds a 68 px chart beside three 23 px tier rows with 18 px icons and the F/B reconciliation. Missing baskets suppress ratios. Independent PP, budget and target readiness gates still apply. The four local factor rows read the saved class factors. Commoners use separate population snapshots for laborers, peasants and soldiers.
- The national goods header stays above a 207 px viewport with nine 23 px rows. Each 88×8 bar is relative to the largest allocated item. The inline goods icon occupies a separate 18 px cell at font size 10, rounded from 32 × 10 / 18 per vanilla `loading_screen/common/defines/jomini/icons.txt` lines 4–6. This leaves 128 px for the full 13 pt name, including JTG Precision Instruments. The share denominator is the allocated reference value. The amount cell is transparent. The six lists in the offline test yield 238 rows in total, a fixture count that can vary by save.
- The national total and yearly change use the same 420 px calculation. All formula and reconciliation rows override the native 30 px minimum and maximum (`main_menu_cooltip_types.gui` lines 1901–1903) to 22 px. Use 13 pt for headings and operands, 12 pt for notes and the math line. Local Engel factors have three 128 px columns. Divide saved estate numerators by national population even for a nonzero numerator without a mean. Check the stored total numerator separately. Missing previous-year data and a nonpositive base have distinct messages.
- The detail hero, total and estate numbers show funds and local effects. Current population and modifiers can differ from the last monthly record. Maintenance is negative, trade uses the matching cache owner and the national savings snapshot can refresh independently. Historical tax bills are unavailable. Keep native estate hover on the leftmost 146 px label.
- Rank numbers use the relevant list's country count. Use Player in the HUD and Scope.GetCountry on the map. A single entrant has a recorded percentile of zero. Keep flags and names native. The local goods summary maps the cached market weight back to its price band. In ascending price order the intervals are r < 0.4, [0.4, 0.65), [0.65, 0.85), [0.85, 1.3], (1.3, 1.7], (1.7, 2.3] and r > 2.3. The comparison rows remain numeric.

Only the GUI reads the 14 new scalar projections in `SOL_formula_values.txt`. They use guarded divisions and fixed five-term sums. No simulation pass, cache field or persistent variable is added. See `test_sol_engel_ui.py`, `test_sol_substitution_ui.py` and `test_sol_location_window.py`. Offline layout checks do not measure native input handling or refresh frequency.

## Native visibility restored after redeployment (2026-11-16)

**[User-confirmed current stable visibility; root cause unconfirmed.]** The outer purchasing-power tooltip worked while the user reported missing estate-row Engel sub-tooltips at both HUD and location entries. Inspected current stable deployment files matched the `engel-curves` worktree and the session was freshly started; no Engel-specific construction/API errors were found. A child-widget transparency/hit-chain hypothesis was investigated but no such source change or generation occurred. The user then redeployed and confirmed the tooltips were visible again. Do not attribute the recovery to an unimplemented transparency fix, or assert a deployment-mismatch cause that the evidence did not establish.

Keep the accepted sorted goods/target-amount columns and the screenshot-directed removals unchanged. This report confirms visibility in the user's current stable session only; broader native numerical, migration, other-target and multiplayer behavior remains unverified. The earlier offline caller-driven previews continue to document layout and data-binding tests separately.

## Country-goods budget sorting (2026-11-16)

**[Source and offline runtime caller-driven previews; native behavior beyond user-confirmed stable visibility remains pending.]** Country Engel goods rows now consume the economic refresh's descending persistent goods list, using `Scope.GetGoods` and a country amount map keyed by `Goods.MakeScope`. The GUI does not sort. Inline `Goods.GetIcon` preserves engine-registered goods icons and the existing tier palette is read from target-schema global metadata. Shares and bar lengths retain allocated-sum and max-good denominators.

A target/goods/tier-specific v3 schema protects cached typed goods across compatibility changes. The datamodel selects the actual or reserved-empty list name before calling `GetList`, so even early evaluation cannot fetch a stale target's goods. Regression tests exercise the actual binding with an invalid stale list, rather than merely hiding the row. Native persistent-list write/read provenance and exact API references are recorded in `docs/knowledge/risk_cards/sol_engel_frontend.md`.

## Engel funds budgets and country allocation targets (2026-11-16)

**[Source and offline caller-driven rendering; native behavior beyond user-confirmed stable visibility remains pending.]** The existing Engel tooltip types now show funds-budget tiers at locations and countries. Only countries show goods rows with independent target schema readiness. The scope subtitle and calculation notes follow the December design above. The allocated subtotal stays internal. The funds-budget total remains visible and allocated_sum stays internal for percentages. Goods retain the existing allocated T contributions; shares divide by allocated T, not by the funds-budget total. Zero funds with a positive basket remain numeric zero; absent baskets show dashes and an explicit explanation.

The country goods container is visible when either schema is ready, so a standalone substitution refresh can expose valid target data while the funds budget remains pending. Layout retains the existing pie, tier colors, scroll area and goods bars. `test_sol_engel_ui.py` checks the interface separation and generated consumers; actual HUD row lazy-tooltip expansion is exercised by `test_unified_power_and_engel_actual_hud_attachments` in `test_sol_lshud_ui.py`. The UI performs no script execution or economic cache writes. See the current contract in `docs/knowledge/risk_cards/sol_engel_frontend.md` for schema and sum semantics.

## Goods tier icon startup availability (2026-11-03)

**[Runtime log + shipped assets; native reload acceptance pending.]** The Required,
Daily and Luxury icons were still referenced, but `goods_details.gui` loads from
`main_menu` while the three DDS files were only in `in_game`. The runtime log
reported missing `gfx/interface/sol_proto/tier_need.dds`, `tier_daily.dds` and
`tier_lux.dds` from the shared goods tooltip. Stable and standalone now ship the
unchanged artwork under `main_menu/gfx/interface/sol_proto`; their virtual paths
remain unchanged for location, country, HUD, map and compatibility surfaces.
The packaging regression explicitly checks this early asset root: the offline
renderer searches both roots and previously hid the failure.

## GUI script execution and multiplayer OOS (2026-11-01)

**[User-confirmed runtime cause.]** GUI execution of scripts causes the reported SOL
multiplayer OOS. Do not use `GetScriptedGui(...).Execute(...)` lifecycle callbacks
for initialization, migration or economic writes, or substitute CMF's GUI-backed
load hooks. Host/visibility guards and idempotence are not evidence of a fix.
See [the lifecycle risk card](../knowledge/risk_cards/sol_gui_script_oos.md) for
the three old callbacks and native hook evidence. The SOL migration was implemented
on 2026-11-02: native new-game stamping, post-lobby economic initialization and
monthly old-save notification replace all three GUI entrypoints. Runtime multiplayer
acceptance remains pending. `on_game_start` is not a save-load callback.

## SOL scenario adapter

### Public location-button integration (2026-12-20)

**[Source and offline layout. Native hover and missing-provider behavior remain unverified.]**
`gen_sol_ls_gui.py` exports the same `sol_location_living_standard_button` in
stable and standalone `in_game/gui/SOL_location_widgets.gui`. PP, M&T and JTG
inherit the base button and panel. The button opens `sol_compact_hover`. The
purchasing-power map still uses `StandardofLiving_tooltip` in `SOL_economy_local.gui`
and its PP/JTG overrides. These two consumers have independent layout budgets.

With the selected `Location` already in scope, insert this line directly before
the population `header_button_left` inside the main card's
`blockoverride "location_card_population_button"` in the winning window.

```text
sol_location_living_standard_button = {}
```

All four generators use `location_window_integrations.add_living_standard`.
Keep the reusable `location_card` and `pp_location_card` types and the demography
tab free of this reference. Keep the call bare and inherit `Location`. Place `sol_location_detail_panel = {}`
beside the wonder panel at the `location_window` root. The panel binds
`LocationView.GetLocation` and checks ownership. Its three tabs use `sol_detail_tab`
in `LocationView.Vars`. Only `sol_detail_open` clears on X, queue entry or the
wonder button's visibility transition. The SOL action closes the queue, clears
the wonder flag and toggles the detail flag in that order. Leave `location_card_market_size` expanding
at `{ -1 30 }`. On an unowned location the button disappears and the market
reclaims the 82 px button and 1 px gap.

The SOL button uses the same `button_tab_toggle_properties_template` as the
construction hammer in `location_window.gui`. Keep the native blue background
in both states and leave out the gold overlay when the panel opens.

The fixed 82×30 `header_button_left` has a 22×22 icon and a centered 48×24
value. Read `sol_location_sol` to one decimal when set, including zero.
Otherwise show a weak em dash. Disable autoresizing and allow the font to
shrink from 14 to 8, with right elision for longer values. Vanilla examples
include `location_window.gui:4323–4342`, `declare_war_lateralview.gui:1354`
and `cooltip_types.gui:888` under `in_game/gui`.

### Construction Manager 2.2.21 (2026-12-22)

**[Source and offline expansion.]** Load CMF, then CM (`3736668860`), then SOL.
The whole-file winner must be SOL. Commit `a3ca9fa` reused a split generator
during the Glorp switch. Commit `78b6715` restored separate vanilla support.
Neither current upstream supplies a separate `Glorp_location_window_types.gui`.
Both SOL targets now keep CM's `row_building_card` and `location_card` inline.
The generated `vanilla/cmfg_location_window_vanilla_types.gui` still replaces
Glorp's same-path support file. Extract all 14 other types and 16 templates
from EU5 1.4.10. The old copy lacked `location_card_town_rights` and changed
`location_background`. Use the registered `TooltipStringPairList` spelling
from `cooltip_types.gui:417` for the two inherited lowercase-L calls.

The 1.4 migration returns CM unchanged. Stable and standalone preserve all
seven CM `.Execute` calls verbatim. Four `cm_set_auto_expand_for_*` actions
toggle auto-expand. The three `cm_check_for_auto_expand_when_upgrading_building`
callbacks follow the normal, Ctrl-click and Shift-click upgrade actions
(CM lines 8214, 8226 and 8239) to carry the setting to the new building tier.
SOL adds no `.Execute` calls.

CMF restores `market_card` and `flag_estate_building_card` when CM replaces
`production_lateralview.gui`. With vanilla and SOL alone the game provides both.
The Expander omits CM's food and RGO widgets, building badge and zoom button
when undefined, just as it omits GP's button and panel. With GP absent the
six queue templates each log one missing optional reference. Offline expansion
cannot establish native behavior of missing scripted GUIs or CM click actions.
See `test_sol_location_window.py` and `tmp/cm_location_window_20261222/01_cm_location_window_verify.png`.

Stable and standalone start from CM. PP and M&T keep their own
windows. Standalone and M&T retain their separate `local_sol_total_income`
substitution. The winning complete file determines the button's position.
External windows, including GP, must move any older invocation themselves.
SOL generators never read or write GP. At 1:1 the market measured 181/264 px
with/without SOL on Glorp and the temporary GP copy, and 163/246 px on the
vanilla-based control, PP and M&T. See `test_sol_location_window.py` and
`test_sol_substitution_ui.py`.

### Location detail layout (2026-12-20)

**[Vanilla source and offline 1:1 samples.]** `sol_location_detail.py` emits two
`TooltipListBase` groups with six `TooltipManualTableField` rows. The title
uses the registered SOL map mode. The button supplies a localized action title.
The native `TooltipUIActionBlock` consumes it and draws the left mouse glyph.
With the Vienna fixture the hover measures 445×343 including the 425×62 action
area. Check the inherited action with the clicked widget’s title in both states.

The 520 px panel starts at (570, 85) on a 570 px host. Its 500 px body has
10 px side margins. The tab widths are 165, 182 and 151 px with two 1 px rules.
Center each icon and its natural-width label together in both languages.
Four/five estates yield heights of 459/487 for living standard and 396/441
for purchasing power. Tab 2 matches the national 64 px total, 42 px estate
rows and 244 px track. National comparisons use the corresponding
estate. Eight read-only Location values in `SOL_living_standard_values.txt`
supply five estate means, the world-relative tier, migration and growth.
The row hover on each purchasing power total or estate holds the three Engel budgets.

Only `SOL_location_detail_goods.gui` changes for PP and JTG. Offline on 2026-12-22,
the base and PP grids fit without scrolling at panel heights of 568 and 591 px.
PP matches its national 1 px vertical spacing. JTG uses a 516×540 scrollbox
at x=2 in a 520 px wrapper, giving a 654 px panel. The 16 px gutter leaves
500 px for cards and banners and the first five rows fit above the fold.
Putting the viewport directly in a 500 px layout would reduce the grid to 484 px.

The preview uses sample bindings, including UIAction and map-mode state. It cannot
establish click order, native scrolling, live economics or multiplayer behavior.
See `tmp/unify_detail_width_520_20261222/` for both languages and all five targets.

### Optional Great Projects integration (2026-10-30)

**[Provider source and offline checks; missing-provider behavior reported by the
user for Glorp/CM, native GP acceptance pending.]** `location_window_integrations.py`
adds `tv_location_wonders_button = {}` inside the city-scene widget, outside its
layout boxes, and `tv_location_wonders_panel = {}` directly under `lateralview`.
The provider owns the button's LocationView context, visibility, position and
click behavior, plus the panel's default `{ 0 163 }` offset. No fixed-size wrapper,
empty fallback type, copied GP implementation, metadata dependency or GP checkout
is required. This follows Glorp's bare `cm_is_auto_expand_on_icon = {}` reference
(`reference_mods/3812518640/in_game/gui/location_window.gui:8262`).

Stable, standalone, M&T, and PP compose `tv_location_wonders_close_on_queue` and
`sol_location_detail_close_on_queue` in that order before all six existing `LocationView.OpenConstructionQueue` actions, preserving
their queue ids and arguments. GP's button closes the queue in the other direction.
PP keeps its own location-window layout and also uses the public SOL button
integration; JTG inherits its chosen SOL base window.

Provider contract checked with `guidef.py` against
`../eu5-great-projects/src/in_game/gui/tv_location_wonder_widgets.gui:8,2505,2532`
and `../eu5-great-projects/docs/guides/Location_GUI_Integration.md` on 2026-10-30.
Without GP, missing definitions are deliberately left for the native loader to
report and omit, as requested. Offline parsing/rendering does not establish
native error counts, absent-provider geometry, hover hit testing or click order.
Verify GP enabled/disabled and construction-queue mutual exclusion in game.

Offline verification: `test_sol_substitution_ui.py` checks all four consumer
trees, direct parents, single instances and unchanged queue actions. Provider-source
previews for one wonder and no wonders are saved in `tmp/gp_location_preview/`;
the GP button and panel align with the city scene in all three layouts. Stable
has no unknown bindings, contexts or textures in these samples. Standalone/M&T
retain unrelated sample gaps for SOL income and M&T's native data/tooltips; the
provider's GP bindings resolve. These previews do not execute queue clicks.

### Glorp compatibility declaration scope (2026-10-24)

**[Runtime error log + vanilla source; native reload pending.]** The 17:11:07
log rejected `template` at line 6 of `SOL_lshud_glorp_compat.gui`, followed by
cascading `{` and `=` errors. `gen_sol_lshud.py` now emits the preserved
`SOL_lshud_legislative_efficiency_tooltip` at file scope before
`Types SOLLivingStandardGlorpCompat`. Both Glorp widget bodies, their 36px
offset and the legislative tooltip reference remain intact in stable and
standalone. The shared parser rejects templates directly inside type groups;
the local UI regression checks the declaration tree and tooltip composition.
See the shared `gui_template_inside_types_group` rule for reusable evidence.

### Estate hover, row visibility and ownerless locations (2026-10-24)

**[Vanilla source + offline binding/layout tests; no in-game hot test, as requested.]**
`gen_sol_ls_gui.py` owns the cache/display-name to estate-key map and shared
`estate_context`, `estate_visible`, and `estate_tooltip` helpers. Living-standard and rank labels bind the government estate object and use the native estate tooltip. Purchasing-power rows have a single budget hover.
Whole estate rows use `ExistsForCountry`, as vanilla `shared/cards.gui:3908`
does, so existing zero-population estates remain visible. This applies to
stable/standalone location and country panels, PP/JTG overrides, HUD SOL/power/
rank tables, and the map country ranking tooltip. Contexts are respectively
`Location.GetOwner`, `Player`, and retained primary `Scope.GetCountry`.

The stable, standalone, M&T and PP location-window generators hide the entire SOL
button with `Location.HasOwner`; ownerless locations have no SOL hover entry.
Offline fixtures explicitly model estate existence independently of population.
`test_sol_substitution_ui.py` checks shipped label contexts and buttons across
targets; `test_sol_lshud_ui.py` checks HUD/map contexts and contradictory
population/existence cases. Both retain Chinese/English render checks. Review
images are in `../../ai_gui_assessment/images/estate_tooltips_20261024/`.
Reusable API evidence, including `ShowGoodsName('key')`, lives in the shared
anti-pattern registry and GUI guide; this update does not change goods labels.

### Map modes and four-section navigation (2026-10-23)

**[Source + offline scope execution/rendering; native hover/selection pending.]**
`gen_sol_lshud.py` now owns all four `SOL_map_modes.txt` entries through
`sol_map_modes_source.py`. The living-standard map reads `sol_location_sol`: annual liquid funds per thousand + SOL modifier. Values display directly; colors are red at 0, yellow at the population-weighted world average and green at 3× average (fallback reference 6 until a positive average exists). The situation data map uses the same factors and relative tooltip tiers (0.5× / 1× / 2×). Zero-baseline populations retain SOL.
The local purchasing-power map uses liquid funds / baseline spending − 1,
red/yellow/green at −100%/0%/+200%, neutral gray without baseline consumption.
Its number is uncapped; only its color saturates.

Substitution and rankings use country names and country tooltip contexts at all
zoom levels. Substitution uses `owner.country_color`; ranking uses the cached
overall percentile (best green, worst red; a sole ranked country is green).
`SOL_map_tooltips.gui` registers `CountryMapTooltip_sol_substitution` and
`CountryMapTooltip_sol_ranking`, reusing the third/fourth tooltip builders.
A parent `[Country.MakeScope]` retains a primary `Scope`; adapting primary
`Player` references to `Scope.GetCountry` keeps them stable when ladder rows bind
peer `Country` objects. The country map builds section 3 with the map scope before adapting the remaining player bindings and localized title.

Each HUD section keeps its existing tooltip, previews its map with
`onmousehierarchyenter = "[PdxGuiWidget.PushMapModeOverride('...')]"`, and selects
it through `GetMapMode('...').SetMapMode` on a single left click, following
Glorp UI `location_window.gui:2617–2633`. Native dispatch examples are in
`.eu5-base/reference_game_files/game/in_game/gui/cooltip.gui`; typed scope
promotion is documented by `data_types_script.txt:438,1776`.
Map menu icons are looked up by key (`MAP_MODES_ICON_PATH` + key + `.dds`). `gen_sol_lshud.py` builds all four from `assets/icons/sol_living_standard.png` via `compose_sol_mapmode_icons.variant_dds()`: the bowl, plus a lower-right badge (coins / up arrow / ⇄) for purchasing power, ranking and substitution. It must not copy the base DDS; the old copy step silently erased the badges (2026-10-24).

`test_sol_map_modes.py` executes the shipped income/power/rank value paths,
varies applied solver scales independently, and checks both targets' map
contexts and icons. `test_sol_lshud_ui.py` renders foreign-country map tooltips
in both languages, checks their primary identity and distinct spending/summary
bindings, and retains all existing HUD/Glorp layout checks. Mock review images
are in `../../ai_gui_assessment/images/map_modes_20261023/`.

### Living Standard left-panel row (2026-10-18)

**[Source and offline rendering; in-game acceptance pending.]** The latest design moves the persistent summary into a 570×36 row at `{ 0 130 }`, below the left panel's nine navigation buttons, and keeps the adopted contextual tooltip unchanged. Stable and standalone register a separate `layer = bottom` scripted widget. It hides while `LeftView.IsShown` or `LeftView.IsSideAttached`, follows `Animation_Show_Hide_UI`, and stable's SOL master switch still disables it. `scripts/gen_sol_lshud.py` owns both target GUIs, bilingual localization, ranking outputs and the Glorp UI compatibility shim.

The current first-section contract is SOL and its same-month annual change, superseding the historical income readout. Population accumulation shares the SOL pass, current values are available immediately, and new `sol_ls_sol_sample_*` histories cannot read legacy income baselines. See `SOL_Topbar_HUD_Implementation_20261017.md` for the runtime contract.

When Glorp UI is installed, the generated `SOL_lshud_glorp_compat.gui` wraps its current `left_panel_info_bar` and `left_panel_info_toggle` source type bodies and shifts them down 36px. SOL must load after Glorp UI so its duplicate type names win; no vanilla or Glorp path is replaced, and the shim is unused without Glorp. **[实机错误日志 + 源, 2026-10-23]** Current vanilla comments out `legislative_efficiency_tooltip`, so the generator restores its still-supported modifier/localization content as `SOL_lshud_legislative_efficiency_tooltip` and rewrites that one copied reference. The old reference produced an empty tooltipwidget in our shim. The offline UI regression renders the actual Glorp composition, checks the shifted bar/toggle, and requires the legislative tooltip and its modifier-source textcontext without the missing-template warning. Native hover, UI scaling, scripted-widget hit testing, hide/show animation, and actual Workshop load order still require in-game confirmation.

`ai_gui_assessment/renderer/run.py` retains the SOL presets `situation`, `location`, `tooltip`, `goods_tooltip`, `event`, `market`, `government`, `battle`, `ui_library`, and `proto`. It loads the reusable renderer from `.eu5-base`, reads the installed game's textures, fonts, and localization, and overlays `src/stable` GUI files. Render output and element trees go to `ai_gui_assessment/images/` by default; set `EU5_RENDER_OUTPUT_ROOT` to choose another directory. Set `RENDER_EXTRA_ROOTS` for compatibility DDS assets outside the selected mod root. At 1080p and UI scale 100%, the situation preset previews coffee, tea or tobacco and parts of the location window match in-game screenshots, and the SOL location tooltip frame is approximately 550px wide; no screen-wide pixel-accuracy claim applies. For new SOL screens, add mock data to `renderer/scenarios.py` or `renderer/scen_location.py`.

### Four-section HUD migration (2026-10-18)

The formal `SOL_lshud.gui` output now uses the reviewed four-section row from `ai_gui_assessment/prototypes/living_standard_4sections`: living standard/YoY, purchasing power, discounted goods/substitution, and world ranking, each with its own contextual tooltip. `gen_sol_lshud.py` emits the same GUI, bilingual localization, registration, and Glorp compatibility shim for stable and standalone; custom tier DDS assets are shipped in both targets. The new estate ranking caches are generated by `sol_lshud_ranking_source.py` and covered by the ranking tests.

Section 3 shows the first six goods with country substitution multiplier > 1. Selection runs in `sol_refresh_substitution_hud_goods` after the existing country substitution refresh, in fixed goods order, and stores at most six localized icon flags (`sol_sub_hud_good_1..6`). The HUD has only six text slots: one substitution-status script value, six existence checks and at most six localized flag reads; it does not evaluate goods multipliers or count earlier matches during GUI refreshes. `GetFlagName` is consumed as display text through localization, never as a raw texture/key. Rebuilds clear unused slots, and the existing country cleanup/CMF toggle clears the cache; old saves fill it on their next substitution refresh. No new world, market or location traversal is added. Fewer qualifying goods produce fewer icons; inactive/pending/no-positive-goods states stay empty while retaining the tooltip and map actions. Six 24-unit slots with 1-unit gaps fit the 168-unit section. Offline tests execute the generated cache effects and render their localized results for both targets/languages; native performance/hover acceptance remains pending.

```powershell
$env:PYTHONUTF8='1'
& $env:EU5_PYTHON ai_gui_assessment/renderer/run.py situation coffee
& $env:EU5_PYTHON ai_gui_assessment/renderer/run.py ui_library windows windows=tooltips
& $env:EU5_PYTHON ai_gui_assessment/renderer/run.py proto <file.gui> <template_or_type> <mocks.json> [out]
```

The `proto` JSON supports `script_values`, `gvm`, `paths`, and `scenario`; explicit mock keys override the scenario. Missing script-value mocks are reported rather than replaced with zero. The actual game remains the authority when a static render differs; record comparisons in `ai_gui_assessment/08_round2_results.md`.

### Historical income tooltip table bounds (superseded by SOL, 2026-10-23)

**[User runtime screenshot + source arithmetic; corrected layout verified offline, runtime acceptance pending.]**
The income table's columns and left spacer totaled 418 units while its gold outline and
zebra backgrounds were 460 units wide. The screenshot's approximately 21-unit left gap
agrees with half of that shortfall; the exact engine centering path remains inferred.
The header and all data rows now explicitly expand across the same 460-unit content
width with zero spacing: 6-unit padding, columns of 96/64/108/90/90 units, and 6-unit
right padding. The last column right-aligns the arrow immediately before the annual
percentage in one text run. Missing annual data replaces that column with a 90-unit
placeholder, preserving the budget. The tooltip retains its native 10-unit content margins.
The narrower estate column frees space for annual income and per-capita income, whose
textboxes also reserve a 6-unit left gutter. Nine-digit annual income and per-capita
values of 99999.99 retain their coin icons and fit at 11-point type in offline checks.

`test_income_table_fills_content_and_stays_inside_frame` checks the shipped stable and
standalone GUIs in Chinese and English, with and without annual data. It verifies
intrinsic in-flow widths as well as declared rectangles, large-number ink widths, header alignment, and all row
descendants including decorative borders. Review images are saved under
`../../ai_gui_assessment/images/income_columns_20261023/`.

### Separate substitution-level icon row (2026-10-23)

**[User screenshot + native icon definitions; offline rendering, runtime acceptance pending.]**
The HUD, map and local tooltips use 18×36 cells in 122×59 cards with a 37-unit pitch between goods lines. See the [current grid dimensions](EU5_GUI_Modding_Guide.md#substitution-grid-source-and-offline-layout-2026-12-20).
The seven icons are `arrow_malus_tier_3/2/1`, `price_stable`, and
`arrow_bonus_tier_1/2/3`, registered in vanilla `font_icons.gui:947,2084-2134`.
The row contains icons only. Parent hover still exposes the existing country multiplier.

The L1 grid and both L2 tables use the unrounded country demand multiplier
`m = sol_substitute_<good>_display`. Market price weights have their own scale.
The 2026-12-22 scale uses powers of two. Each boundary belongs to the milder tier.

| Country multiplier | Icon | L1 and L2 regression values |
| --- | --- | --- |
| `m < 0.125` | `arrow_malus_tier_3` | 0, 0.12499 |
| `0.125 <= m < 0.25` | `arrow_malus_tier_2` | 0.125, 0.24999 |
| `0.25 <= m < 0.5` | `arrow_malus_tier_1` | 0.25, 0.49999 |
| `0.5 <= m <= 2` | `price_stable` | 0.5, 0.75, 1, 1.35, 1.5, 2 |
| `2 < m <= 4` | `arrow_bonus_tier_1` | 2.00001, 4 |
| `4 < m <= 8` | `arrow_bonus_tier_2` | 4.00001, 8 |
| `m > 8` | `arrow_bonus_tier_3` | 8.00001, 10 |

Below 0.5× the L1 cell has a red tint and L2 uses `#color_red`. Above 2×
the tint is light green and L2 uses `#color_green`. Both tints use alpha 0.18.
Throughout [0.5, 2], L1 shows a dim equal sign at alpha 0.28 on an untinted
cell. The L2 summary and peer row both use `#high` with `@price_stable!`.
The local market price weight keeps its own color comparison against 1.

Every CORE grouped good gets its country indicator after
initialization, including unavailable local goods, whose image remains dim. Disabled
and pending calculations show no level; compatibility-only ungrouped goods have no
substitution indicator. Icon brightness alone indicates supply. Memberships and contextual hovers remain intact.

The shared renderer feeds stable, standalone, PP/JTG, the HUD and country-map tooltips;
M&T inherits the base UI. Regressions cover all seven icons and exact boundaries,
initialization, actual visible pixels, separate row alignment and complete tooltip bounds.
Review images are saved under `../../ai_gui_assessment/images/substitution_levels_20261023/`.

### SOL first-section migration (2026-10-23)

**[Source + offline scope execution/rendering; in-game alignment pending.]** The first section and tooltip now read SOL and its annual change, with a four-column estate/population/SOL/change table. Population weights share the SOL accumulator; national income aggregation and retired GUI/localization emitters are removed. The new `sol_ls_sol_sample_<month>_*` namespace prevents old income baselines from producing false SOL changes. Missing population or comparisons retain their pending states. Building bonuses affect SOL change without changing demand.

The existing approved house DDS is registered in `SOL_font_icons.gui` (20×20, offset 0/4, font 16), matching native `font_icons.gui` defaults and the verified custom-texticon pattern in `reference_mods/3599735023/in_game/gui/IV2_texticons.gui:7`. The first-section badge needs no additional unit icon; tooltip 1 and ranking amounts use `@sol_living_standard!`. The active prototype and shipped-target UI tests render Chinese/English, large values and pending comparisons. Native baseline alignment, hover and scaling still need game screenshots.

## SOL examples behind shared rules

- Each grouped cell owns one `tooltipwidget` child. See the [second-level goods cards](#second-level-goods-cards-2026-12-21).
- Final-row spacer widgets in SOL goods grids keep fixed children aligned when an `hbox` distributes extra space. A six-icon SOL group row uses 154 px including gaps; check descendant positions as well as its measured width. Estate mini-cards set `autoresize = no` and separate funds from baseline to preserve large figures.
- An inherited `blockoverride` cannot carry five different values into five siblings: each retains its own default. SOL uses a per-row `block "sol_cells" {}` so each emitted child carries its own override. An earlier attempt appended five cells beside five defaults and silently rendered ten.

2026-10-13 SOL dashboard corrections:

- **[实机错误日志 + 源] GUI arithmetic is typed.** Scope.ScriptValue returns CFixedPoint; Multiply_float returns float. Feeding the latter to FixedPointToInt causes FetchData failures. Keep dial calculations in *_CFixedPoint until integer conversion. The renderer now reports this mismatch.
- **[实机错误日志 + 源] A bare numeric binding such as max = "[1]" is invalid.** It produces an empty function call. Use max = 1; constants inside function arguments use explicit typed literals.
- **[实机错误日志 + 源] Text formatting is not valid inside numeric properties.** Population slices using `ScriptValue(...)|+0` produced ten statement-parser errors in the 16:53 log. Use `[FixedPointToFloat(Scope.ScriptValue(...))]` for each slice value (vanilla location_window.gui:1455); keep `|+0` in legend text. The renderer now rejects unquoted format suffixes in numeric bindings.
- **[实机错误日志 + 源] Separate a format tag from punctuation with whitespace.** `#R-[expense|+2]#!` and `#E/[target|+0]#!` produced unknown formatting tags when the ledger opened at 17:03. Use `#R -[expense|2]#!` (vanilla cooltip.gui:3479) and `#E /[target|0]#!`; plain number formats keep the enclosing colour. The renderer now flags these missing separators.
- **[实机错误日志] Generated and handwritten vocabulary must not define the same key.** SOL_GUI_SECTION_POP and SOL_GUI_SECTION_CONSUMPTION now have one owner in SOL_ls_ui localization, for each language and target.
- **[1.4.3 changelog + 源] SOL resolution messages use `main_menu/gui/messagetypes/SOL_messages.txt`.** `gen_sol_messages.py` emits only SOL's recalculation type for stable/standalone and removes its old generated `gui/messagetypes.txt`. Vanilla now uses `gui/messagetypes/00_messagetypes.txt`; copying vanilla entries into the new folder would produce duplicate ids. Compatibility submods inherit registration from SOL. The previous fixed-path advice applied to older versions; native registration still needs a fresh runtime check. See the shared knowledge base's Generic Action Message Types section for the engine contract.
- **[截图症状 + 源] Supply noprogresstexture explicitly.** Vanilla supplies the empty texture; the installed progressbar shader samples Texture1 for the empty region. A parent background does not supply this sampler. Missing it accompanied solid lime bars; the exact fallback colour is not established as a general rule.
- **[源] SOL tax/power weights are amounts.** Divide effective weights by local_total_tax_share before percent formatting; use the singular commoner key. A zero consumption baseline displays “无消费” with a neutral dial.
- **[推，渲染检查] Budget the complete framed tooltip.** The F dashboard initially measured 1244px high. Compact repeated figures, use a two-column population legend and split oversized compatibility goods groups. Chinese/English previews at 100% measure 484×1003 (stable/standalone), 484×1028 (PP) and 484×1078 (JTG), including the frame. These are static previews, not new in-game measurements; larger UI scales need in-game checking.
- **[源] Diagnostics refresh independently of optional solver preparation.** gls_accumulate_panel_stats aggregates estate display caches in its existing traversal, including small countries and disabled solvers.
- **[工具检查] Missing SOL script-value mocks are reported, not defaulted to zero.** A zero unknown-expression count must not hide missing estate funds/baseline data.
- **[源] Standalone must ship its shared GUI types.** The build mirrors only the selected target directory. `gen_sol_ls_gui.py` copies stable's shared kit into standalone and includes it in `--check`; loading stable types during preview does not prove standalone packaging.

2026-10-13 substitution integration:

- **[源 + 渲染像素检查] Full and dim icons must be mutually exclusive.** Drawing an alpha-0.3 copy over an opaque icon leaves the original bright. Bind the full copy to the cached supply condition and the dim copy to its inverse; verify the pixels as well as the properties. SOL's `sol_market_consumes_*` maps record supply, so dimming means no cached supply, not a shortage or zero demand.
- **[数据源 + 渲染检查] Labelled groups show every membership.** `goods_weights.csv` contains 56 unique goods and 67 memberships across 20 groups. `ordered()` uses the primary group to order a unique list; `group_rows()` shows an overlapping good in each of its groups. Repeated icons do not repeat spending. PP and JTG supply their own group memberships. PP adds silk and excludes lumber.

`scripts/test_sol_substitution_ui.py` reads the shipped templates and installed game assets. It checks
all memberships, supply pixels, localized hover content, missing-cache text, pending and disabled states, and
Chinese/English framed tooltip bounds for stable, standalone, PP and JTG. M&T inherits the base goods UI.
It uses mock values and does not execute engine hover or demand updates. To save review images:

```powershell
$env:PYTHONUTF8='1'
$env:SOL_UI_PREVIEW_OUT='../../ai_gui_assessment/images/substitution_integration'
& $env:EU5_PYTHON scripts/test_sol_substitution_ui.py
```
## 5. Engine behaviour of SOL's screens

| Rule | Level |
|---|---|
| Lateral panel at 1080p / UI scale 100%: 570 × 950 (1080 − topbar 40 − panel bar 90). | 实机 |
| A tooltip taller than the space below its anchor is shifted up so its bottom edge touches the screen bottom; it is not clipped or scaled. | 实机 |
| Situation panel action cards come from `generic_actions` with `type = situation`, **not** from resolutions. A resolution appears only via the situation's `resolution =` / `voters =` or a custom `scripted_action_tooltip` button. | 源 |
| Situation mapmode switching must use `trigger_on_create` + `PdxGuiWidget.PushMapModeOverride`; `_show` does not fire for a widget created visible. | 源 |
| In Observer Mode with no selected country, calling `Player.MakeScope.ScriptValue(...)` can log an invalid country scope at `exists = this`. Fashion panels gate the country cards with `GetPlayer.IsValid` in the GUI and read world totals from the active situation scope. | User-reported EU5 1.4.9 runtime error and vanilla source |
| Panel structure of SOL's three screens: [`ai_gui_assessment/03_sol_screens_anatomy.md`](../../ai_gui_assessment/03_sol_screens_anatomy.md). | 源 |
### 2026-10-14 F runtime screenshot corrections

- **[Runtime screenshot + official API]** Fractional float stretch weights made all estate markers coincide. Vanilla `SocietalValueItem.GetInertiaCapWeight` returns int32. Use scaled integer weights and hide zero-weight spacers; give population/income markers independent full tracks. Renderer rejects float weights; boundary positions are regression tested. New in-game confirmation is pending.
- **[Runtime screenshot; cause inferred from layout/source]** A fixed label in an unconstrained `size = { -1 17 }` header collapsed to ellipsis. Set the header and its single label to the same positive inner width. Fixed card policy prevents a lone card expanding to full row width. Width/height checks alone do not prove visible labels or non-overlapping descendants.
- **[Mod source]** Funds/baseline minus one is distinct from the final country-solver demand coefficient. By explicit user decision, all SOL GUI consumption balances use raw location alpha (displayed as alpha minus one); the country panel aggregates raw funds and baseline. Do not display country-solver beta or final/applied demand in panels or their tooltips. The location modifier retains the actual applied result. Goods count/gold line reflect cached supply, not consumption.


### Current SOL layout decision: compact sheet C balances (2026-10-15)

**User-directed design, source-backed bars, offline preview checked; new runtime confirmation pending.**
SOL shows three purchasing-power values per row: raw alpha minus one, available funds, baseline consumption. The total and five estates use centered signed bars with a linear scale on each side of zero and one shared numeric ruler (-100%, -50%, 0%, +100%, +200%) above the estate rows. Every track keeps two short minor ticks and a fixed two-unit-wide zero line. Labels, tracks and right-aligned values share columns. Estate rows are 42 units high with 18-point percentages and an 11-point gray funds / baseline pair underneath; its bilingual tooltip explains the ordering. The 64-unit total row has a faint gold background and one-unit gold outline, a 12-unit bar (estate bars: 8), and a 24-point percentage. No numeric scale is repeated inside individual rows. For funds/base `q` in 0..1, negative fill is `1-q` and cursor position is `q/2`; positive raw balance `c=q-1` in 0..2 uses fill `c/2` and cursor position `1/2+c/4`. Zero funds reaches -100%, baseline reaches centered 0%, and three times baseline reaches +200%. A zero baseline shows no consumption and a neutral bar. Preserve alpha-only scope; beta is visible via the actual location modifier, not these rows.

All dials, population/income charts, steel/gold share markers, income/population ratios and explanatory paragraphs are temporarily removed. Required/daily/luxury goods tiers are retained. The compatibility filename data/sol_ui_f_spec.yaml now describes this sheet C + F goods layout (schema 2); do not restore F charts solely because older audit documents request them. Current bilingual previews are in ../../ai_gui_assessment/images/purchasing_power_fix_20261022/linear/; these use mock data, and new in-game confirmation is pending.

### Purchasing-power axis correction (2026-10-22)

**[Runtime screenshot + generator source; corrected layout checked offline, in-game acceptance pending.]**
The screenshot exposed a ruler shifted to the right, labels using a linear negative branch,
and positive labels/ticks using half the fill's raw input. The shared generator now places
the ruler in a fixed full-width row at the same explicit column origin as every track.
The suspected runtime handling of the former unsized hbox spacer remains an inference;
the replacement does not depend on it. After the user's subsequent request for linear halves, the ruler, ticks, fill and cursor
use one piecewise-linear mapping: -100%, -50%, 0%, +100%, +200% are at 0%, 25%, 50%, 75%,
100% of track width. Zero stays centered while -50% and +100% bisect their respective halves.
Endpoint labels stay centered on the ends; 10-point labels have 40-unit text boxes above
the 244-unit track within the 500-unit row. Values retain their right edge and full raw values.
Minor ticks, zero line, cursor and fill share a vertical center. With no baseline,
both fills are empty and the cursor stays at 0%, including the 0 / 0 case.

`gen_sol_ls_gui.py` and its HUD consumer regenerate stable/standalone, country/location
surfaces, and PP/JTG overrides together; M&T inherits the base UI. Bilingual layout
regressions compare all labels and ticks with the linear fill, cover its endpoints and
no-consumption state, and save review images under
`../../ai_gui_assessment/images/purchasing_power_fix_20261022/linear/`.

### Second-level goods cards (2026-12-21)

**Evidence from vanilla GUI and offline rendering.** The HUD and country map open the country version. Location detail page 3 and the purchasing-power map share the local version. Each 24×45 cell passes its own group and good into a single child such as `sol_l2_hud_heating_lumber`. The same lumber cell under crude goods uses that group's comparison table. Keep each of the 20 headings mouse-transparent with its original label and no tooltip.

| Entry | Country display values | Consumption map key |
| --- | --- | --- |
| HUD section 3 | `Player.MakeScope` | Player |
| Substitution map | `Scope.GetCountry.MakeScope` | Hovered country |
| Both location grids | `Location.GetOwner.MakeScope` | `Location.GetMarket.MakeScope` |

`SOL_substitution_tooltips.gui` uses a 380 px `ContextualTooltipType` (360 px list, 338 px usable cells) with two `TooltipListBase` tables. See vanilla `production_tooltips.gui` line 406 and `main_menu_cooltip_types.gui` lines 1016 and 1899–1931. Apply `SOL_l2_headers.gui` templates **inside** the child instance to restore the icon, title, tier/group subtitle and 10 px margins under inherited overrides. Per-scope rows are shared across groups. Each group owns an ordered table with one focus slot per member. The leaf fills only the hovered member's slot with a gold Current marker, including when greyed out.

The first table reads the existing supply-based consumption flags. They do not measure trades. Show the country multiplier and seven-level arrow only for initialized substitution. Pending and disabled states show a short note and dashes in the comparison rows. Locations also read each market weight independently. A missing entry yields pending in the summary and a dash in the row. The market label uses `Location.GetMarket.GetNameWithNoTooltip` from vanilla `context_menu.gui` line 1040. The comparison columns end at x=276 and x=359. Body labels and weights use 13 pt, multipliers 14 pt and secondary headings, states and price hints 12 pt. JTG's Precision Instruments keeps its full title and uses its localized short chip label in the 130 px row name slot.

Keep the explicit consumption status in the summary. In a 22 px comparison row, an unconsumed good uses an 18 px icon at 0.33 opacity. Draw `sol_l2_unused` after the values so its 0.58 opacity dark layer dims the name, price, multiplier and inline arrow together. The 346 × 1 px strike crosses the icon and both numeric columns. Draw the 48×16 backing and 11 pt `sol_l2_current` label last so the gold text stays clear of the line. Both layers ignore layout and pointer input.

Stable and standalone ship both GUI files. PP and JTG replace both at identical relative paths using their own group memberships. M&T inherits the base pair. Verify with `test_sol_substitution_ui.py`, `test_sol_lshud_ui.py` and both renderer languages. Native tooltip locking, pointer handling and hidden binding cost require in-game observation.

### Sheet C goods tooltips (2026-10-15)

**[Vanilla/official source; offline bilingual previews; in-game confirmation pending.]**
The vanilla goods sheet and the SOL grid cards have distinct data contexts.
`goods_details` is shared by `Goods_tooltip`, `Goods_Cards_tooltip` and
`SpecificGoodsMarket_tooltip` (production_tooltips.gui:458/495; market_tooltips.gui:1515).
It shows tier/group labels and all member icon/name chips, including the hovered good,
plus the seven static price preferences. Goods outside the membership table hide
the complete substitution section: heading, dividers, membership rows, price
preferences and the substitution market-price ratio. Gate on static membership,
not a market's current supply or cached consumption, so grouped goods still show
their alternatives when locally unavailable. The static membership allowlist also hides
the section for unknown, default and empty goods keys. Bilingual regressions cover all three tooltip types.

`block "sol_goods_price_context"` defaults to the static legend. Only the market
use site supplies its override: vanilla already binds `Market.GetMarketEntry(Goods.Self)`.
The generator owns that complete vanilla path and preserves every other block.
The live ratio divides `Market.GetPrice(Goods.Self)` by `Goods.GetDefaultMarketPrice`
(both CFixedPoint, official data_types_uncategorized.txt:98436/76572); guard zero base price
and invalid markets. It is a live reference price, not the cached applied country
multiplier. Preference boundaries match sol_substitution.py:29, including strict
comparisons at 0.40/0.65/0.85/1.30/1.70/2.30; column tooltips spell out full intervals.
The market-only `SOL_goods_market_price_tiers` highlights exactly one current
tier with a 1 GUI-unit gold outline and a faint gold fill, drawn as a sized
`ignore_layout = yes` child before the text. Four flat edge widgets use
`color_gold_texture` (window_components.gui:26); the beveled `bg_square_gold_tile`
was too heavy in the user's runtime screenshot. Compare the live price directly
against `Multiply_CFixedPoint(base_price, threshold)`, matching the runtime;
formatting or rounding the ratio first can select the wrong boundary tier.
Generic/card legends have no active tier, and invalid markets, zero base prices
and ungrouped goods have no highlight. Regression checks cover all seven tiers,
every boundary and the actual selected-column pixels. In-game confirmation remains pending.
Review images are in `../../ai_gui_assessment/images/sheet_c_goods/`. Generate them with
`SOL_UI_PREVIEW_OUT` and `scripts/test_sol_substitution_ui.py`; the renderer CLI also
accepts `run.py goods_tooltip wine 1.42` for a market preview.

### Engel consumption frontend demo (2026-11-13)

User-approved presentation-only demo: each location/country purchasing-power row opens an Engel tooltip; the total aggregates all estate amounts before computing shares. The actual purchasing-power bar, estate-label tooltip and funds/base explanation remain intact. Twelve generated tooltip types use illustrative monthly amounts, explicitly marked DEMO DATA in both languages; zero-basket tribesmen have no pie. Country and total rows show no segment. Ownership and user constraints are in `../knowledge/risk_cards/sol_engel_frontend.md`; preview artifacts are in `../design/engel_ui/implemented/` (relative from docs). Offline render checks do not establish live hover/lock behavior; that still requires in-game acceptance.

### Engel tooltip attachment repair (2026-11-13)

User runtime errors at SOL_lshud.gui:250/292/316/340 exposed an invalid item description. Instantiate each sol_engel_*_tooltip type as the single child of tooltipwidget. The shared row generator and all 11 consumers are repaired; native Estate_tooltip templates are preserved. Shared renderer now enforces the item-description boundary. Offline rendering from the actual HUD attachment succeeds; native confirmation after rebuild/relaunch remains pending.

### Target-specific display getters must survive compatibility packaging (2026-11-17)

**[User-reported native regression; source and final-package offline reproduction; user-confirmed native display repair on 2026-11-17.]** Caching PP/Engel formulas added target-specific ready helpers. JTG's final values filter omitted the two new helpers, inheriting base schema 517559921 while its runtime wrote 393609861. A normal solve could therefore not restore location/country purchasing-power or budget display. Preserve all three target-ready helpers as explicit REPLACE definitions, and test the final base+compatibility composition, both scope levels and the real HUD caller; validating the shared renderer or goods-ready getter alone misses this failure.

The user's earlier improvement report was followed by the missing-display report, and then by explicit confirmation that the repair succeeded. Purchasing-power restoration is user-confirmed. Preserve this sequence as qualitative feedback, without claiming a new timed post-repair A/B test. Unopened tooltips and the offline renderer's lazy behavior must not be used to exclude binding evaluation; a ScriptValue ending in display is not automatically cached. This case identifies a packaging regression, not the unique cause of stutter or a measured native evaluation frequency. See the Engel frontend risk card and the 2026-11-17 schema-fix evidence.

### Cache-first GUI rule adopted after repair confirmation (2026-11-17)

**[User qualitative feedback and final native repair confirmation; official per-evaluation formula contract.]** The user confirmed “的确是修复了” and asked to reuse the rule that UI should preferentially display cached final results. Retain their every-expandable-tooltip-per-frame engine experience as a design constraint, including hidden/unopened bindings; the unresolved causal test concerns this scene's location Engel module. Do not use an offline renderer's lazy behavior to dismiss that path. The shared rule is `gui_display_formulas_need_precomputed_cache`, documented in `.eu5-base/docs/knowledge/risk_cards/gui.md` and the shared GUI guide. Necessary cheap cache reads, guards, formatting and type conversions remain allowed; cache production stays out of GUI Execute and includes full invalidation/compatibility lifecycle. The final JTG display repair is confirmed, but no FPS/ms, uniquely guilty getter/bar, independent per-widget cadence or universal mod/save/multiplayer result was measured. See `../analysis/engel_pp_schema_fix_20261117/root_cause.json` for the chronological evidence.

### Performance conclusion withdrawn; local-tooltip isolation (2026-11-17)

Latest user feedback supersedes the earlier improvement impression: the scene still stutters, while their non-Engel local beta baseline does not. Purchasing-power restoration remains confirmed; display caching remains implemented and recommended generally, but is not a demonstrated fix for this stutter. Retain the user's expandable/unopened-tooltip engine experience as the potentially per-frame design constraint. Whether the location Engel module causes this scene's stutter is the hypothesis under test; no independent native cadence was measured. This temporary worktree diagnostic disconnects **only local Engel** attachments and definitions, retains outer location PP/funds and country Engel/HUD plus all economics/caches, and must be restored after the test. See the risk-card warning and `../analysis/engel_local_tooltip_isolation_20261117/` for hash-protected restoration; do not release the diagnostic as a product deletion.
