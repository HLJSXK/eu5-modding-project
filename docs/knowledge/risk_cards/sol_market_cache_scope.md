# SOL market cache storage and interpreter fidelity

Evidence date: 2026-11-15. This card applies the existing shared rule `market_scope_set_variable_unsupported`; it does not define a duplicate anti-pattern ID or claim in-game repair acceptance.

## Standalone solver isolation (2026-12-23)

Only stable emits the demand strategy log, its caller and CMF settings gates.
PP, M&T and JTG inherit stable. Standalone uses the no-framework defaults
even when a save contains a `cmm` map from another mod. Generate both A and B
with the same target. Check the packaged text in `test_sol_economy_cadence.py`
and replay exact and singular matrices in `test_sol_solver_replay.py`.
Regenerate the nine fallback languages after changing the English source.

## CMF entry keys (2026-12-22)

The 02:04:40 live log reported five empty scope keys in one demand log entry.
Check the selected key after `_cmf_log_select_key` even below the counter cap.
Guard all map operations and the increment together. See `sol_cmf_log_empty_key`
and the packaged effect checks in `test_sol_economy_cadence.py`.

## Invalid market and inactive country evidence (2026-12-20)

Run c441e32e, game.log:116747–117429 recorded 85 failures on market 4294967295. Filter each present-market iterator with `limit = { exists = this }` before saving, counting or accessing maps. Check `exists = market` from a location and validate the saved single-market scope before use. Verify mixed valid and null markets in all five stacks. Include game.log when error.log rotates. Test project protected markers against a copy of the vanilla rules because the loader canonicalizes its input. Exact rules still apply.

GEN had zero owners in the 1802 location database, last_stat_year 1492 and last_months_population 53.55456. Check `country_exists = this` independently of population. Sweep ranks including inactive records. Live populated banks retain their economics only. Use the actual location owner field, since 883, 5300 and 14726 belonged to BRA, RUS and KHM. Check missed callbacks every ten years through annual GC. The migration starts that clock.

## Active market cache (2026-11-30)

Annual refresh stores supply, spending and substitution factors under actual market keys. It writes zero for unsupplied goods and stamps completion after publishing all factors and unit costs. Stable and standalone share schema 4201. PP uses 4202, M&T 4203 and JTG 4204. Country refresh probes every present market and rebuilds the world tables if any marker is absent or stale. Spending misses on a current market read base costs and nonzero effective-demand adjustments directly. Legacy misses guard individual keys.

A single-market country keeps its seven population totals and twelve adjusted populations in locals. A multi-market country collects the same quantities with 19 market-keyed scratch maps and removes each entry after loading it. Both paths allocate inside the actual market and clear their local totals. Historical diet/profile maps below document earlier storage and macro failures. See [current demand authority](sol_demand_budgets.md).

## Save cleanup and annual rebuild (Round 5.5)

The EU5 1.4.9 playtest of this cleanup logged “This scope does not have the map under gls_goods_countries” at `SOL_state_gc.txt:1986` and the same error for silk at line 2062. Sparse publisher probes also failed in `A_SOL_economy_effects.txt:5849..6125`. A country can reach these paths before anyone consumes the good. Test the matching map's existence before key membership, including during teardown and when reading temporary compaction copies. Keep the two checks together inside an AND when they form one alternative of an OR. The validator and fixture apply this rule to global, regular and local maps.

The world publisher clears each unconditional table and then inserts once per live market. Incremental writers replace existing keys with remove and add. The seven lazy spending payloads preserve live entries, including zero, while a size mismatch triggers orphan compaction.

The first refresh or master-off `sol_economy_global_monthly_pulse` migrates unowned locations and countries including inactive records. It retires obsolete market maps across all targets and foreign published tables before certifying the active schema. A change of compatibility stack triggers migration again. Country goods compaction preserves positive entries for live scopes across the base, PP and JTG goods union. Normal panel publication covers the active basket, changes only differing keys and removes historical explicit zeroes. The annual directory comparison admits existing countries with either land or population.

The owner-change action supplies a location root and former owner via `scope:loser`. Post-annexation supplies the former country via `scope:target` (vanilla `on_action/_hardcoded.txt:4895,934`). Active populated landless countries retain their substitution cache during cleanup. The global monthly display pass includes populated landless human countries.

**B + A2 (2026-12-16)** replaces the Round 5.5 transfer request with [local initialization for warm owners](sol_performance_analysis.md). The acquisition helper reads the seven spending entries only when the market's cached owner matches and every payload key exists. Default AI microstates, other owners and incomplete entries use guarded market base spending. Missing keys and tribesmen contribute zero on this fallback. Never rebuild or overwrite shared maps or read per-good multipliers during acquisition. The next scheduled solve reconciles trade and substitution.

Clear stale Engel state before funds preparation even if ownership GC runs later. Preserve any pending trade weight, remove temporary spending values and clear the six SOL totals. A marketless location clears purchasing power and uses neutral demand. Zero spending gives raw scale one. Zero population leaves living standard absent and clears its feedback. Exercise both callback orders with `scripts/test_sol_economy_cadence.py`.

Read-only audit of the 2237.4.1 save (`bc4ed842-dc5a-4cbe-8d31-91547d6f5668`) identified 887,000 economy scalars among 904,517 SOL-prefixed scalars on 2,291 landless country records. The other 17,517 are `sol_obs_*`. Of 100,739 missing-market references, 100,509 belong to these economy tables and 230 to `sol_obs_mkt_center`. The save has 4,816 country-map references to deleted IDs and two unowned locations with economy state. These are source-save counts. Measured post-migration file size and in-game behavior require a native resave.

## Capability comes before API registration

Official `.eu5-base/reference_official_defines/docs/event_scopes.log:150-155` declares market `Stores Variables: no`. A generic effect entry marked `Supported Scopes: none/any` does not grant persistent storage to a scope whose capability table says no.

Do not use regular persistent `set_variable`, `change_variable`, `clear_variable_map`, `add_to_variable_map`, `remove_from_variable_map`, or a regular-map key iterator with the market as storage owner. Market-identified data must use global_variable_map with the actual market scope as key. This is a hard constraint for transient as well as long-lived SOL market caches. Do not replace it with market-center or another artificial scoped owner, including an owner-stamped temporary-host exception. A flag key does not remedy an invalid map owner.

## Failure chain observed during the diet migration

The new diet population buckets were cleared/written/read directly on market scope. In the audited generated stable substitution effect, regular population-map operations appeared at lines 1339, 1501 and 2057. Missing buckets skip allocation, leaving goods base at zero and the preinitialized multiplier at one. The zero delta is removed, so the country auto modifier's `has_variable = sol_sub_size_<good>` potential is false and the HUD remains neutral. This explains a silent pipeline break without proving that flag literals or the auto-modifier protocol are invalid.

The offline interpreter accepted these operations because its scoped-map dictionary used arbitrary scope identity without checking the official storage capability. It also retained the map owner as the callback scope, whereas native key iterators expose the key as `this`. Source checks and mathematical invariants passed while the native execution path was unsupported. The caller, scope transition and storage capability must be tested, not only the final arithmetic.

## Required regression boundary

- The offline interpreter must reject persistent variable/map operations on unsupported scopes, including market. Do not weaken this guard or bypass it in generation fixtures to make existing tests pass.
- Key iteration must model the native key callback scope. Use the correct named global map and market key; do not silently keep the caller as this or evaluate market prices from a flag/numeric key.
- Exercise the actual generated effects for all five targets after reference overlays, not a manually rewritten substitute effect.
- Keep shared-market multi-country isolation: one country's refresh must not reuse another country's population/Engel buckets. Test sequential refresh, population changes and cleanup without erasing another country's intended persistent outputs.
- Check the observable chain: populated buckets, positive eligible base, nontrivial multipliers under nonneutral prices/preferences, retained nonzero size, active auto modifiers and refreshed HUD. These checks do not require exact per-pop goods delivery.

Native logs, refresh timing and real demand changes remain separate engine acceptance evidence. Do not report a real-game fix from an offline interpreter or a no-error source validator alone.

## Required repair boundary: global maps keyed by market

The market-center scratch-host proposal and its country-owner-stamp exception are withdrawn. They were a planning/audit error, not an approved alternative to the existing shared market-cache rule. No market-center implementation acceptance is claimed. Market population and Engel cache families use global_variable_map with the real market scope as key. The historical profile implementation is recorded below; offline checks and native acceptance remain separate. No alternative scoped host is presumed.

The original rule and concrete update/read example already existed in `docs/technical/EU5_Modding_Knowledge_Base.md:420`. Shared `anti_patterns.yaml:4015-4022` likewise requires global maps keyed by market and explicitly forbids the market-center workaround. Keep remove-before-add semantics because adding an existing global-map key does not overwrite it. Shared-market multi-country isolation and lifecycle cleanup must be demonstrated using this storage model.

At the original market-storage audit, the deployed stable script matched the worktree. Those earlier rotated logs did not show the market-storage scope error, so they are not claimed as confirmation of that first defect. The save contained location-profile map names but no new market-bucket names; that is supporting evidence, not a standalone proof. Official scope capabilities and the generated owner's invalid operations establish the source defect. Source repair and stricter interpreter regressions have separate offline checks recorded below; real in-game replacement activity remains an acceptance observation.

## Historical profile global-family implementation

The implementation generates global-map families sol_diet_<pop>_<population|need|daily|luxury>_<literal profileID>. Every entry key is the actual market scope; there is no market-center host or numeric composite market key. Population/need/daily/luxury fields are the four values initialized for a newly encountered profile across the current refresh's markets, using remove-then-add. Global family identifiers must be literal in emitted quoted lookups. Passing literal profile/pop arguments to a native scripted-effect macro does not make a quoted map-name expression literal; the failed revision relied on exactly that distinction.

The country stores only sol_diet_refresh_markets and sol_diet_active_<pop>, the current market list and per-population active-profile flag scheduling directories, not market numerical values. Collect actual populations in a single traversal. Allocation iterates the active-profile directory and checks current-market population > 0 before using that profile's global fields. This keeps the intended sparse execution without granting persistent storage to market.

Cleanup follows the saved directories and market list to remove the corresponding global keys, then clears those directories. It runs at completion, before the next refresh, when disabled, and for an empty country. Sequential countries sharing a market must therefore never inherit a prior country's numerical buckets. The earlier global-family revision passed 70 necessary offline regressions, five-target generation/check, validation of 150 files and diff checks, but its subsequent native run exposed the quoted-macro defect below. These historical offline results do not validate quoted macro substitution or the next literal-lookup repair. The literal-lookup repair has not yet been deployed or accepted in game.

## Native quoted-macro failure (2026-11-15)

The subsequent stable runtime evidence is different from the earlier no-scope-error audit. In error.1.log at 01:46:59, native lookup reported `Variable 'sol_dietburghers$_population93$' never set` and suggested the correctly stored `sol_diet_burghers_population_93`. The audit counted 15,015 related quoted-read errors and verified eight key deployed stable files against worktree hashes. This is direct evidence of corrupted quoted macro map-name reads in the deployed revision, not an inference from missing log messages. It does not establish that the next repair has already been deployed or works in game.

The existing shared knowledge base `.eu5-base/docs/technical/EU5_Modding_Knowledge_Base.md:607` states that scripted effect/trigger arguments are not expanded inside the quoted map expression. Line 619 rejects dynamic map-name parameters; a dynamic key captured into a variable is a separate supported case. The mature reference `3739393770/in_game/common/scripted_effects/dmsd_apply_demands.txt:20-21` independently records that map reads fail when the map name is a parameter. This card applies those existing rules; it adds no duplicate generic anti-pattern ID.

All five generated targets contained 34 risky quoted map-name occurrences each, with 28 distinct expressions. Four were collection old-value reads across population/need/daily/luxury; six subscribed population allocation helpers each had five occurrences: population-positive guard, population read, and three class reads. A repair that changes only allocation arithmetic, omits the guard, or leaves collection reads parameterized remains incomplete. Zero-basket tribesmen still require consistent collection/clear dispatch even though they have no allocation body.

### Hard generation and fixture gate

Every emitted quoted variable_map/global_variable_map/local_variable_map expression must have a generation-time literal map identifier. No $pop$, $profile$ or other macro parameter may remain inside its map-name segment, in either Node.key or Node.value. Unquoted family writes/removals and flag/list identifiers may use supported native macro parameters only where verified; that does not authorize parameterized quoted reads. Keep the actual market as the global-map key and do not change cache hosts to evade this rule.

The offline interpreter must reject unsupported quoted expressions before doing macro replacement. Its previous blanket replacement of every Node.key and Node.value manufactured successful lookups that the native parser did not perform. Strict guards must inspect both positions, including quoted links used as trigger keys and numeric-value strings; testing only RHS values leaves the population-positive guard unchecked. Generated-output scans and strict regression inputs must cover all five targets' collection, guard, allocation reads and cleanup/name pairing. Global storage capability, native list/key-callback scope and shared-market country isolation remain required independently.

## Historical literal profile IO repair

For every population/profile pair, generation emits short sol_diet_collect_<pop>_<ID>, sol_diet_load_<pop>_<ID> and sol_diet_remove_<pop>_<ID> effects. Their map identifiers in writes, quoted reads and removal are complete literal names, with no macro parameters. sol_diet_clear_market_buckets dispatches to the literal remove effect through the active-profile flags. The actual-market global keys, scheduling directories and lifecycle order remain unchanged.

Each population retains one shared sol_diet_allocate_<pop> group-allocation body. Its literal loader supplies four numeric locals: sol_diet_bucket_population, sol_diet_bucket_need, sol_diet_bucket_daily and sol_diet_bucket_luxury. Population eligibility is tested against the loaded local value > 0, rather than a parameterized quoted lookup in a trigger key. Each allocation loop saves the actual market under both sol_diet_market and sol_sub_market so collection/loading/allocation use synchronized market aliases.

Before macro expansion, the strict fixture rejects dollar-parameter quoted variable_map/global_variable_map expressions in both Node.key and scalar Node.value; direct value reads also reject them. The first three focused regressions passed: old quoted key/value paths fail fast, the new path produces nonzero size/auto/HUD outputs, and shared-market isolation is retained. These are initial offline results only. Full-suite/generation results and deployment status are reported by the implementation owner; do not reuse the earlier 70-test total as this repair's result. No native demand repair acceptance is claimed before a new deployed game run.
