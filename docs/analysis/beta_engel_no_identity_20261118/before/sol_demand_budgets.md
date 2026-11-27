# SOL fixed group budgets, Engel demand and diet profiles

Evidence date: 2026-11-14. This is the current SOL implementation contract, not a claim of engine acceptance or historical calibration.

## Budget and preference authority

Each subscribed group has a fixed budget built at generation from final emitted target quantities and reference prices. A good shared across subscribed groups contributes an equal membership slice. Availability, market prices, country goods modifiers, culture and religion never increase that reference budget. Empty/ineligible groups retain an unmet-budget diagnostic; they must not silently transfer their budget into other groups. The existing seven strata and twenty group subscriptions remain authoritative.

Goods-specific demand bonuses are migrated into `sol_<good>_weight` preferences. They change the distribution inside a group. The native universal `global_pop_demand` channel is removed at its recorded sources, and native industry `pop_demand` is neutralized with the corresponding goods weight preserved. Preserve every unrelated source effect. Do not regenerate the retired blanket demand stripper.

## Engel axis and tables

The axis is nominal consumable funds divided by a fixed reference basket cost, with laborers/peasants/soldiers sharing the commoner funds pool. This same live y supplies purchasing-power bars, numeric statistics, HUD and map; percentage change is y-1, and country/total y divides summed funds by summed fixed baskets. It is not liquid funds divided by current market prices and not a separately measured real-income series. Three classes use the illustrative, uncalibrated powers 0.5 / 1 / 1.5 in `data/engel_curves.json`. Sixteen segments span x=0..10; the final segment extends linearly, preserving monotonic class spending. Tables are generated separately for each target's final quantities. Do not label the old calibrated quantities or inherited JTG demand calibration as calibration of these new Engel powers.

Class factors are applied once to each group's budget, after market-price preference normalization. Overlapping goods receive the sum of their group contributions. Budgets and the Engel denominator exclude goods preferences: a religious or cultural preference cannot change a population's nominal funds.

## Population identities and native masks

`scripts/sol_diet_profiles.py` parses all four native directories: culture_groups, cultures, religion_groups, religions. SOL explicitly multiplies independent relative preferences across the assigned groups, specific culture, religion group and religion, with clergy-only factors applied to clergy. This is a SOL composition choice; native cross-layer precedence has not been established by script-data inspection.

User-approved change (2026-11-18): each eligible location uses its native `dominant_culture` and `dominant_religion` as an explicit approximation. Resolve the ordinary and clergy vectors once each per location, then aggregate each supported `num_pop_type` amount into market x stratum x profile. No individual-pop scan, identity read or fallback is permitted in this pipeline. Missing dominant links use neutral preferences; never substitute the owner country identity. Population fragmentation and minority identities do not affect these approximate inputs. Allocation still visits only active profiles. Location profile caches carry a semantic-version/target-resolved schema; reject old per-pop or other-target maps and rebuild at the existing synchronized lifecycle or the guarded location consumer. Do not introduce a world refresh to migrate old saves.

Native nonzero demand factors are removed through complete REPLACE definitions; zero-valued entries stay at their original layer. Other source fields, including compatibility modifications, survive. INJECT appends top-level source content; do not assume recursive database deep merge. This compiler collects disjoint demand entries across appended blocks and fails on duplicate goods rather than guessing precedence.

Known native identity vectors are exact for the checked-in resolved target sources. Unknown/dynamic cultures with one relevant known preference group inherit its complete vector through runtime `has_culture_group`. Unknown compound preference groups retain every known zero mask and fall back to neutral positive preferences. A known culture whose relevant group membership changes uses that same conservative fallback. Unknown religions are outside the resolved source corpus and currently have neutral SOL preferences; their native effects remain outside this support claim.

## Target resolution

| Target | Resolved identity overlay | Profiles |
| --- | --- | --- |
| stable / standalone | Native 1.4 source | 117 |
| PP | 3613232232: five religion definition-modifier injections | 117 |
| M&T | 3735059838: orthodox replacement | 117 |
| JTG | 3785316314: 51 culture-group demand injections in four files | 546 |

All counts include conservative dynamic-culture mask fallback profiles. JTG adds cheese/meat/jade/obsidian/plaster preferences and cheese prohibitions; the native Japanese beer prohibition survives. PP and M&T change unrelated religion fields that complete SOL replacements must preserve. Use `load_target_profiles(target)` consistently for runtime, factors and native overrides.

## Country output and acceptance boundaries

Country goods demand multipliers approximate a heterogeneous population using each good's country target and eligible reference populations, with both sides valued at each market's actual price. Country modifier percentages are added and clamped at zero before multiplication with the profile factor in group weights. Zero-masked populations must not dilute this denominator. Location unit-spending caches also weight active profiles by eligible population so the spending input does not reintroduce forbidden demand through total-population accounting. Runtime regressions must keep country denominators and location spending accounting consistent with retained masks; diet parser tests alone do not validate these application paths. Exact delivery to each population/profile is not a user acceptance requirement. One country multiplier cannot reproduce the exact market-by-market or profile-by-profile native distribution; market/profile allocations are internal model inputs, while native application remains a country aggregate approximation; the later existing location coefficient solver still changes the applied outcome.

Native zero-mask precedence across layers remains an explicit engine QA gate: verify whether a positive child factor can override a parent zero, and that retained zeros still suppress native demand under the generated country multiplier. Offline masks implement SOL's any-zero prohibition, not a proved engine rule. Also verify fixed-point rounding, actual demand refresh timing, high-x tails, multiplayer determinism and the native cost and economic approximation of dominant-location identities. Do not claim in-game acceptance from the float oracle or source parser.

## Evidence and checks

- Official `event_targets.log:157,1602,1734` gives pop_type, religion and culture links from pop; `triggers.log:5118` documents culture.has_culture_group.
- Native `religion_groups/00_default.txt:22` contains Muslim alcohol zeros; `religions/dharmic.txt:57` contains Jain zeros; `culture_groups/00_culture_groups.txt:136` contains Japanese beer zero.
- Compatibility evidence: `.eu5-base/reference_mods/3785316314/in_game/common/culture_groups/just_cheese_culture_groups.txt` and sibling just_meat/just_stone files; PP `religions/pp_rgo_building_cost_redirects.txt`; M&T `religions/MnT_christian.txt`.
- `test_sol_diet_profiles.py`: resolved identities, all-layer clergy composition, preservation, target counts, dynamic masks, invalid/ambiguous input.
- Run the generated chain checks and the Engel/substitution/weight regressions. Runtime acceptance remains separate.

## Live Engel UI and country-solver review

The restored Engel frontend displays final post-solve model demand at full current prices, not fulfilled purchases or a precise per-pop consumption ledger. Preserve amount-first aggregation, shared-commoner funds, zero-basket/ready guards and read-only tooltip attachments from `sol_engel_frontend.md`. Curve tables and reference costs follow the fixed reference axis above; no current-market-price B0 or legacy global-demand budget probe is restored. Four-stratum country spending residuals and per-good aggregate errors are legitimate diagnostics. The user does not request exact delivery by consumer identity, and these diagnostics must not become an additional per-pop acceptance gate.

Purchasing power is an independent ready-guarded statistic even when substitution is off; master SOL-off clears it. Missing data and zero reference baskets show dashes/default map color, never an invented -100%; valid zero funds with a positive basket may display -100%. The sol_pp caches and shared reference helper supply both Engel input and purchasing-power UI. This display unification does not alter raw solver costs, matrices, goods allocation or the separate SOL ranking/history series. See sol_engel_frontend.md for cache lifecycle and read-only interfaces.

## Market storage capability gate (2026-11-15)

Logical market/profile aggregation must use global_variable_map keyed by the actual market scope. Market has no persistent variable storage; neither a market-center/other scoped owner nor a temporary-host exception is permitted. Apply the existing shared `market_scope_set_variable_unsupported` rule and read [the market cache scope card](sol_market_cache_scope.md) before changing runtime buckets or offline fixtures. The interpreter must reject unsupported writes and model key-callback scope, and generated-effect regressions must cover shared-market country isolation. Passing mathematical oracles cannot validate unsupported native storage; this is an execution boundary, not a new per-pop delivery requirement.

## Country goods display decomposition (user-approved 2026-11-15)

For each good, B is the existing eligible-population country baseline amount, E is the same original basket amount with only Engel class factors applied, and T is the existing allocated country target. B/E/T use the same market-price amount convention and eligible-population basis. This display B is not Engel's fixed-reference B0 and not a fixed group budget. T is a model target, not fulfilled purchases.

The three ratios have distinct meanings: Engel component E/B; substitution/price-weight adjustment T/E; combined country modifier T/B. Their product identity holds when the denominators are positive. The engine modifier, internal actual effective demand and existing solver continue to use the combined T/B result. HUD substitution arrows and the top enhanced-goods selection use T/E only; Engel expansion alone must not advertise a substitution gain. Goods tooltips distinguish both components and the combined multiplier.

E adds an amount accumulator inside the existing active-cohort/good path. Reuse each cohort's non-unit class-share mixtures rather than recomputing them for every good. There is no additional population or market traversal, no new global map, and no solver or group-allocation change. Preserve the global-map/actual-market-key and literal quoted-name constraints in the market cache card.

Old saves, missing component caches and zero denominators must show an undefined component as unavailable. Never substitute the combined multiplier for a missing pure component. A genuine E=0 makes T/E incomparable; do not divide by a fabricated floor or label combined growth as pure substitution. Current post-solver category-spending amounts and fixed-reference purchasing-power y remain separate statistics.

### Confirmed component interfaces

sol_sub_engel_only_<good> is the temporary E amount accumulator, initialized per refresh and removed afterward. The two presentation caches are sol_sub_engel_multiplier_<good> = E/B and sol_sub_allocation_multiplier_<good> = T/E. Existing sol_sub_multiplier_<good>, size/effective values, auto modifiers and solver accounting retain the combined T/B behavior.

Read-only getters are sol_substitute_<good>_engel_display, sol_substitute_<good>_allocation_display and sol_substitute_<good>_components_ready; the original sol_substitute_<good>_display remains combined. A country sol_sub_components_initialized marker protects old HUD selections, and per-good readiness checks the presence of both caches without adding a per-good flag. Old saves missing the marker, missing component caches or nonpositive B/E references remain pending/unavailable until a normal economic refresh; total is never a pure-component fallback. Refresh initialization removes both component caches per good before recomputation; clear/disabled/empty-country paths remove them, the E accumulator and the country marker.


## Exact budget-target display (user-authorized 2026-11-16; current contract)

This supersedes historical Engel post-solver/current-price display descriptions above. Economic group allocation, native demand modifiers, country solving, PP inputs and refresh cadence are unchanged. Three-category tooltips now describe funds budgets, not reconstructed purchases: recover relative category weights from generated class reference costs and existing per-pop Engel factors, normalize within each shared income pool, and assign the final category the nonnegative remainder. Valid zero funds with a positive reference basket are a ready zero budget; a zero reference basket remains undefined. Total budgets sum valid pools, counting laborer/peasant/soldier funds once.

Only country tooltips contain per-good detail. Observe `scope:sol_sub_target_amount` in the existing cohort allocation and add it to the statically known estate cache; copy country `sol_sub_target_<good>` before its existing removal. These are exact allocated budget targets. They are not fulfilled purchases or post-solver location expenditures. `sol_engel_<estate>_allocated_sum` is their denominator; `sol_engel_<estate>_sum` is the distinct Engel budget. Preserve unmet-group diagnostics rather than forcing these sums to agree.

`sol_engel_budget_v2_ready` guards budget getters and `sol_engel_target_goods_v2_ready` independently guards country goods getters. Legacy `sol_engel_ready` alone must never expose old post-solver values. The target marker is removed at refresh start and published only after target observation is complete; finalization must not reset or overwrite those goods. Existing native disable/empty cleanup clears both schemas. Local old goods/max caches are retired once via `sol_engel_local_goods_retired_v2`, and bulk removal runs only when a legacy max/good sentinel exists. No normal per-location good writes, extra pop/market traversal, GUI execution or new global maps are required.

Implementation owners: `scripts/sol_substitution.py`, `scripts/sol_engel_runtime.py`; UI source and current labels: `scripts/sol_engel_ui.py`. Relevant regressions: `scripts/test_sol_engel_runtime.py`, `scripts/test_sol_substitution_components.py`, `scripts/test_sol_purchasing_power.py`, and the Engel UI suite. Before/after source hashes and temporary independent economic-state/oracle evidence are recorded in the session audit directory; tests and current-source whole-world counts do not establish native CPU timings or engine acceptance.


### Descending country goods order (user-authorized 2026-11-16)

The allocated country goods section now publishes `sol_engel_<estate>_goods_amounts` (typed goods keys to exact existing T amounts) and `sol_engel_<estate>_goods_order` (only positive goods, descending amount). The same estate denominator applies to every good, so amount order equals percentage order without extra division. Native `ordered_key_in_variable_map` uses an exact positive count as `max`; its candidate is a goods scope, and a dedicated script value enters the saved country owner and reads the literal map with `prev` as the goods key. Never write variables to a goods scope, read the owner's map directly from the key scope, omit `max` expecting all records, or use parameterized quoted map names. Equal amounts have no guaranteed secondary order; no tie-key arithmetic is added.

`sol_engel_goods_order_v3_ready` stores the current target/goods/tier schema identity and is published only after all lists and amount maps are complete. The public goods-ready getter checks v2 target presence in an outer guard, then the current v3 identity; old v2-only and wrong-target lists remain pending. Compatibility generators explicitly replace that getter for PP, M&T and JTG. GUI chooses the valid list name or a never-filled empty-list name before materializing typed goods, rather than relying on visibility to protect invalid scopes. Budget-v2 readiness remains independent.

A single global `sol_engel_goods_tier_schema` identity controls generation-time goods-to-tier metadata; a target switch invalidates it even if the target was used previously. No per-row 86-way good-key dispatch or GUI economic execution is used. Country reset/clear removes old ordering state. Native `clear_variable_map` may retain an empty container: cleanup uses independently guarded `variable_map_size > 0`, not container existence as proof of data, so repeated disabled/empty cleanup does not repeat the bulk location/good retirement. The strict offline fixture preserves empty maps and models callback goods and owner/prev scope explicitly.

## Location approximation evidence (2026-11-18)

The user explicitly replaced the unrequested per-pop identity design with location culture/religion approximation. This supersedes the previous per-pop aggregation contract, not the fixed budgets, goods preferences, clergy composition, native zero masks, lifecycle or country-output approximation. Native retained zero masks can still differ for minority pops from the location-approximated SOL spending denominator; this is an acknowledged approximation, not exact per-pop delivery. Official links: `.eu5-base/reference_official_defines/docs/event_targets.log:1850–1858`; `num_pop_type`:84–89. Vanilla location usage: `common/building_types/manpower_buildings.txt:357–364`, `foreign_buildings.txt:153`. Regression: `scripts/test_sol_location_identity.py`. R9/R10 display diagnostics remain active; this change does not restore them or claim measured stutter resolution.
