# R10: isolate PP dynamic display consumers only

Current temporary diagnostic, 2026-11-18. User reports R9 still stutters. R10 native result is pending. No deployment, game launch, commit or push performed. This is a reduced-content diagnostic, not the previously proposed same-control-count fixed-sample experiment.

## Visible differences

- Location tooltip and country panel no longer show the total plus five-estate purchasing-power table, bars, percentage, funds/reference-basket pair or ruler. Those tables' native Estate label tooltips disappear with the table; Estate tooltips in the separate living-standard table remain.
- Only HUD section 2 (purchasing-power value/button and its attached tooltip) is removed. Living standard/YoY, six goods slots and ranking remain as sections 1/3/4, with their original map actions and attached tooltips. The location SOL entry still opens its retained goods content.
- The purchasing-power map entry remains selectable but uses the default neutral color and the explicit bilingual static message “Temporary comparison: purchasing-power display disabled.” Both hover and map-menu description state the diagnostic status. Its dedicated location-tooltip attachment is removed. The other three SOL maps and their AST are unchanged.

## Exact boundary

Only three generator/design sources changed: gen_sol_ls_gui.py::balance_sections returns no PP table; living_standard_4sections/build.py omits section 2 and its tooltip; sol_map_modes_source.py emits the static PP map and diagnostic localization. Actual output changes are 13 GUI files, two base/standalone map-definition files and four BOM-localized map files, plus the three sources: 22 existing files total. All other source files are byte-identical, including 200 backend common files.

PP preparation is shared with economics: sol_engel_runtime.py's economic sol_engel_prepare_location reads raw sol_pp_<estate>_basket and location liquid funds to calculate class-factor inputs. R10 therefore keeps every PP producer, ready/schema getter, location funds/basket and ratio/bar/cursor cache, country accumulation and finalize byte-for-byte unchanged. Pure PP ratios could be isolated separately, but this round changes only consumers to keep one distinguishable factor. No stale/paused PP cache is shown as a current value because its UI consumers are disconnected; production continues normally.

R9 ENGEL_DISPLAY_STATS=False, both Engel tooltip removals, R5 combined T/B status-only goods display, backend T/E six-slot selection, identity/profile/diet, economic class factors, demand T, coefficients, solver and funds-prepared cleanup all remain. No settings changes or new state writes. Old unused PP localization/getter definitions remain but have no explicit selected PP UI/map consumer in this diagnostic; this is not a claim about all native engine scheduling.

## Checks and evidence

verification.json records: exact subtraction AST for all 13 changed GUI outputs; after deleting only the specified PP table/section-2/template/PP-map-tooltip subtrees, all remaining generated GUI AST equals R9. The other three map modes are AST-identical; the PP map's remaining registration/counter fields are preserved. Only the PP map-menu description and one new diagnostic key change in each localization, with UTF-8 BOM and ordinary ASCII quote syntax.

Actual generated GUI files have zero PP purchasing-power binding references after excluding comments. Existing HUD renderer fixtures expand stable/standalone in English/Chinese, verifying all three remaining actual attached tooltips and HUD sections 1/3/4 with no PP reads. Four row review PNGs are saved; the Chinese stable row was visually checked. These are offline fixture/render checks, not native hover/FPS acceptance or equal-widget-count comparison.

Five generator consistency checks (GUI all, HUD all, PP, JTG, M&T) and validate --changed passed, exit 0; 166 files validated with no errors. Unmodified product tests which require section 2 or PP tables were not rewritten or counted as acceptance. No backend runtime rerun was needed because every backend producer/value/trigger/on-action output and source is byte-identical. See diagnostic.patch, audit_ui.py, check_results.json and logs.

Reference verification: .eu5-base/reference_official_defines/types/map_modes.txt:4–6 defines map_color and scripted tooltip_key; installed vanilla game/in_game/gfx/map/map_modes/map_modes.txt:7291–7292 uses tooltip_key = { value = WINTER_POWER_MAPMODE_TT }. Neutral value = define:NMapColors|DEFAULT_COLOR follows the existing valid SOL map fallback. Localization is generated through the unchanged BOM writer.

## Guarded restoration

Use direct EU5 Python with UTF-8 to run this directory's restore.py --check, then --apply only when authorized. All 23 after hashes and all archived before hashes are checked before any write; later changes are refused. The 22 source/output files restore exact pre-round R9 bytes. The handoff restores R9 with the now-known “R9 still stutters” feedback, intentionally retaining the user's correction instead of reverting to R9 pending-test wording. The original pre-round document bytes and additional unchanged source snapshots remain in before.zip; restore_before.zip contains only the 23 explicit restore entries. This distinction is intentional and recorded in verification.json.

The restore preserves R9 display-statistics isolation, R5 simplification, economics and unrelated dirty/untracked work. It does not run generation/deployment or launch a game. Never chain older restore scripts. R10 does not stop PP cache production, so returning to R9 does not require a special cache-repair write; follow the usual rebuild/deploy/restart procedure only when authorized.
