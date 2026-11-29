# Changelog

> 🌐 **Language / 语言**: **English** · [简体中文](Changelog-zh) · [Wiki Home](Home)
>
> **Release Versioning**: Releases use `YYMMDD` date stamps across all five EU5 `1.4.*` beta targets (`Standard of Living`, `SOL Standalone`, `SOL-PP`, `SOL-M&T`, and `SOL-JTG`).

---

## `v261118` (2026-11-18)

### Trade Income & Purchasing Power
- **Capacity-weighted non-crown trade income** ([Purchasing Power & Demand](Purchasing-Power-and-Demand-en)):
  - Added each country's non-crown monthly trade pool (`max(0, monthly_trade_income / modifier:trade_income − monthly_trade_income)`) into estate disposable budgets.
  - Distributed across owned land locations proportional to effective local merchant capacity (`max(0, 1 + local_merchant_capacity_modifier) × local_merchant_capacity`) and divided within each location among the 5 non-crown estates by `local_relative_estate_power`.
  - Uses owner-guarded caches so acquired locations never expose a previous owner's trade share, feeding purchasing power, annualized per-capita Living Standard, and country-level solver targets on the existing player-monthly / AI-yearly schedule.

### Food & Action Price Tuning
- **Subsistence agriculture output raised** ([Economic & War Balance](Economic-and-War-Balance-en)):
  - Set `NLocation.SUBSISTENCE_AGRICULTURE = 0.9` food/month per 1,000 subsistence pops in `Standard of Living` and `SOL-JTG` (vanilla `0.8`). Excluded from `SOL Standalone`; shadowed in `SOL-PP` and `SOL-M&T` so each overhaul retains its own coefficient.
- **Action price overrides cleaned up**:
  - Removed SOL's `TRY_REPLACE` price overrides on `pilgrimage_action`, `head_of_cabinet_promotion`, `rtr_rein_in_area_price`, and `intervene_in_italian_campaign_price` (along with the matching `SOL-M&T` price-authority entries), restoring vanilla `1.4` resource costs for those actions.

### Targets & Migration
- Synchronized metadata versions and old-save migration markers across all five targets (`Standard of Living`, `SOL Standalone`, `SOL-PP`, `SOL-M&T`, and `SOL-JTG`) to `v261118`.

---

## `v261113` (2026-11-13)

### Multiplayer OOS Fix & Lifecycle Refactor
- **Eliminated load-time OOS callbacks** ([Purchasing Power & Demand](Purchasing-Power-and-Demand-en)):
  - Removed all three legacy GUI lifecycle callers and registrations (`SOL_migration_caller.gui`) that caused multiplayer desynchronizations on save load.
  - Moved new-game world cache initialization to native `on_game_started_after_lobby` and new-save migration stamping (`SOL_migration_<YYMMDD>_seen`) to `on_game_start`.
  - Loading an existing save now reuses persisted caches until the next scheduled monthly/yearly pulse instead of triggering a world recalculation; newly conquered/settled locations without a cached coefficient receive neutral `0` until the owner's next scheduled solve; older saves notify all human players once on the first human monthly pulse.
  - Added opt-in OOS trace and comparison diagnostics in the repository (`scripts/sol_oos.py`).

### Direct Wealth & Tax Accounting
- **Replaced floored-control wealth inference**:
  - Reads EU5 `1.4` `location_potential_tax_base` directly as location wealth and deducts actual estate tax payments (`location_tax_base × estate_tax_rate`), accurately preserving untaxed local wealth in low- and zero-control locations.

### Food, Climate & Age Escalation Rebalance
- **Prosperity ↔ food consumption feedback** ([Economic & War Balance](Economic-and-War-Balance-en)):
  - Injected `local_pop_food_consumption = 0.40` into native `prosperity` and `devastation` in `Standard of Living` and `SOL-JTG`: all population types consume `+40%` food at full prosperity and `−40%` food at full devastation.
- **Food-price & starvation prosperity calibration** (`Standard of Living` & `SOL-JTG`):
  - Added `+0.005` / `−0.004` `local_monthly_prosperity` to `cheap_food_in_location` / `expensive_food_in_location` and `−0.01` (`−1` percentage point/month) `local_monthly_prosperity` to `province_starving`.
- **Normal winter debuff reverted**:
  - Removed SOL's extra normal-winter food penalty, restoring vanilla normal winter modifiers while keeping harsher `raised_levies` and softened Little Ice Age modifiers.
- **Age economic escalation updated**:
  - Removed the Age 2–6 `+10%..+50%` population food consumption penalty.
  - Adjusted Age 1–6 global monthly prosperity from `−0.15%..+0.10%` to `−0.25%`, `−0.20%`, `−0.15%`, `−0.10%`, `−0.05%`, and `0%`.

### UI & Compatibility Overhauls
- **Glorp UI `1.4` & Great Projects location window** ([Interface & Map Modes](Interface-and-Map-Modes-en)):
  - Rebased `Standard of Living` and `SOL Standalone` location windows onto clean **Glorp UI `1.4`** (`3601047146`) and pre-integrated **[Great Projects](https://github.com/HLJSXK/eu5-towards-victory/wiki)** wonder button, side-panel, and queue-close hooks (`SOL-M&T` location window updated as well).
- **Compatibility submods** ([Compatibility & Submods](Compatibility-and-Submods-en)):
  - **`SOL-PP`**: Rebuilt for **Prosper or Perish `0.10.0`** (`967cadbe`). PP keeps default economic ownership (all 7 SOL Economic Balance groups sit behind default-OFF CMF toggle `Enable SOL Economic Balance with PP?`); added PP `silk` to `Luxury`, set SOL pop demand for `victuals` and `lumber` to zero, recalibrated baskets to a 1340 PP+SOL save, and injected the SOL button into PP's `pp_location_card`.
  - **`SOL-JTG`**: Updated for **Just Goods `1.1`** / EU5 `1.4`. Expanded from 26 neutral extra goods to **all 30 direct-demand Just Goods goods (86 goods total)** integrated into SOL's 20 substitute groups, recalibrated all 86 goods to 1340 country medians, expanded panels/tooltips/HUD to 86 goods, and preserved JTG's `lazaretto` alongside SOL's living-standard hook.
  - **`SOL-M&T`**: Validated for **M&T `0.2.13`**, added a compatibility-only `×2` noble basket multiplier before M&T price scaling, and aligned `province_starving` authority with M&T.

---

## `v261024` (2026-10-24 — October Major Update)

### Goods Substitution Restored
- **Country-level price substitution** ([Goods Substitution](Goods-Substitution-en)):
  - Rebuilt substitution for EU5 `1.4` across **56 goods** and **20 substitute groups** (`Required`, `Daily`, `Luxury`; 67 memberships) with whole-group stratum subscriptions, **7 market-price tiers** (`×2.0` down to `×0.25`), and automatic zero-supply dropout.
  - Applied via lightweight cached `Goods substitution (<good>)` country `auto_modifiers` that preserve and multiply external demand modifiers; toggleable in CMF (`Enable goods substitution?`).

### Living Standard System
- **Separated Living Standard from Purchasing Power** ([Living Standard](Living-Standard-en)):
  - Purchasing Power alone drives pop commodity demand; Living Standard (`SOL = flat_bonuses + max(0, 1 + percent_bonuses) × annual_liquid_funds_per_1,000_pops`) measures overall life quality without creating spendable funds.
  - Added two native location modifier types (`local_sol_living_standard` and `local_sol_living_standard_modifier`) across **17 buildings** (hospitals, lazarettos, pest houses, aqueducts, famous medical institutions, polluting tanneries/putrefaction/iron & steel mills, theaters, opera houses, and libraries), scaling natively with building level and goods access.
  - Added local demographic feedback: migration attraction (`+0.02` per SOL, capped at `+0.50` at SOL `25`) and population growth (`−0.1` pp below `0.1` SOL; `+0.1` pp above `10` SOL), plus Low/Medium/High tiers and annual `1 January` national & 5-estate world rankings.

### New Interface & Map Modes
- **Four-section SOL bar & four map modes** ([Interface & Map Modes](Interface-and-Map-Modes-en)):
  - Hid the legacy Living Standard situation (`visible = { always = no }`) and replaced it with the `570×36` left-panel **four-section SOL bar** (Living Standard + YoY, Purchasing Power, Goods Substitution with up to 6 positively weighted substitute icons, and World Ranking; Glorp UI compatible).
  - Added **4 custom map modes** (`SOL Living Standard`, `SOL Purchasing Power`, `SOL Goods Substitution`, `SOL Rankings`) with hover-preview and click-to-switch, custom hand-drawn icons, substitute-group breakdowns in goods/market tooltips, and hidden SOL buttons on unowned locations.

### Basket Calibration, Solver & Cadence
- **1340 calibration & zero slave demand** ([Purchasing Power & Demand](Purchasing-Power-and-Demand-en)):
  - Recalibrated the 56-good baseline basket to 1340 country medians (`nobles ×1`, `clergy ×2`, `commoners ×4`, `burghers ≈ ×0.66`), disabled development scaling (`DEVELOPMENT_SCALE_ON_DEMAND = 0`, `POP_NEEDS_INCOME_SCALE = 1`), negated vanilla wealth/development gates, and zeroed slave commodity demand across all targets.
  - Enabled default yearly anniversary AI solving (`Reduce AI calculation frequency` in CMF `Performance`) alongside the 4-class `4×4` exact + 209-vertex strict no-worsen country solver, and updated `SOL Standalone`, `SOL-PP`, `SOL-M&T`, and `SOL-JTG` for EU5 `1.4.*` beta.
