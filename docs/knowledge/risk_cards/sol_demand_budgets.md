# SOL current demand authority: beta substitution + Engel budgets, no identity profiles

## Current user authority (2026-11-19)

Keep native culture and religion demand modifiers in vanilla, PP, M&T and JTG. SOL feeds location/pool Engel class factors into local beta Algorithm A. The alternative A/B/C identity designs remain unimplemented. Obsession is a future design.

## Active economic rule

`scripts/sol_substitution.py` is the single active runtime generator. Its Algorithm A is taken from local beta `6e8897f3a409c2bf64fb73839f26b1fcc6d85a14`. For each group and eligible good: current contribution is historical group size times price weight / sum weights; neutral contribution is historical group size / eligible count. Preserve supplied-good, external-demand and positive-weight gates, cross-group accumulation, default-price reference base, T/B, `(multiplier-1)*external`, effective output, beta six-slot selection and country/market unit-spending owner cache. Do not silently replace this with the retired current-price fixed-money allocation.

The only budget extension is a multiplier on each group's current contribution. Existing location loops prepare consumable funds and the five shared pools, query the sixteen-segment three-class Engel table and accumulate `sum(num_pop_type * class_factor)` into actual-market-keyed temporary global maps. At market/pop-type allocation use adjusted population / population once per class. Do not multiply the neutral denominator, which would cancel Engel. Laborers/peasants/soldiers share the commoner funds pool; zero-reference tribes and slaves retain their original demand rules.

Neutral class factors = 1 must reproduce frozen beta goods multipliers, native size/effective, HUD and unit spending across all targets. Non-neutral factors change beta group contributions while preserving its original within-group weight ratios. Beta's translation through overlapping per-good response and country/location coefficients does not guarantee exact final money conservation; do not promise a property beta did not have.

## Identity and native modifier authority

No runtime culture/religion getter, diet-profile dispatch, profile map/list/global bucket, per-good diet factor, location taboo-cost correction or profile fallback/cleanup is permitted in the active flow. Never implement this merely by returning a neutral factor while retaining profile machinery. Native/upstream culture, religion, goods-specific and generic demand modifiers regain authority: the verified tag had 108 transitional comment tombstones to cover obsolete overrides in an incremental installation. Keep the retired generators and outputs out of the current source tree. When deployment is authorized, verify the destination actually mirrors the current package and restart the game to unload old compiled definitions. Preserve beta goods/development/slave and unrelated compatibility files. Target Goods profiles (JTG goods, memberships, quantities, schema) are unrelated to retired identity profiles and remain required.

Old saved diet containers/variables may remain inert; do not add repeated world/location scans just to erase them. No active consumer reads them. Beta refresh still subtracts own prior cached auto scale before rebuilding external demand and invalidates the spending-owner cache so stale profile-adjusted totals are not reused after refresh. Old AI may wait until its existing anniversary update. No GUI Execute, immediate world recalculation or new pulse.

## Verified baseline and acceptance

`engel-no-profile-tooltips-smooth-20261118` (`cc0abf236f45`) is the last runtime baseline confirmed smooth by the user with the full tooltip restored. The EU5 1.4.9 native sample at 23:42 recorded 133 country solves / 2.253 U and 1,018 location visits / 0.183 U for unit spending, with no profile rows. The post-cleanup package still needs native verification. See the [current session handoff](../SOL_Religion_Culture_Replan_Handoff_20261119.md).

Display observers read the existing beta target scalar before cleanup. Country goods amounts are fixed-reference-price targets; actual purchases and current-price spending have separate semantics. Goods shares use observed target sums. The three-class budget uses available funds. A separate Engel semantic schema guards old R6/profile amounts while PP uses its own schema. Sorting and statistics run in the scheduled refresh. Warm and first-refresh old-save work have separate profiling boundaries.

Tests: `scripts/test_sol_beta_engel_diagnostic.py` uses frozen beta source plus actual generated five-target effects, neutral/price/supply/external/refresh/switch cases, independent non-neutral group equations, same-market population weighting and real curve preparation. Historical fixed-budget and location-profile tests are different contracts; do not rewrite their economic expectations to masquerade as unchanged behavior. Offline passing does not prove native fixed-point, demand timing, multiplayer or stutter resolution.

References: `docs/analysis/beta_engel_no_identity_20261118/`; `docs/knowledge/risk_cards/sol_market_cache_scope.md`; `docs/knowledge/risk_cards/sol_performance_analysis.md` (retain the three performance categories and actual-save cadence).
