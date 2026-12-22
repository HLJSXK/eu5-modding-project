# Standard of Living — Feature Summary

> 🌐 **Language / 语言**: **English** · [简体中文](mod特性列表) · [Wiki Home](Home) · [Changelog](Changelog-en)
>
> **Target**: Europa Universalis V `1.4.*` beta (`v261118`) · **Dependency**: [Community Mod Framework (CMF) 2.x](https://steamcommunity.com/sharedfiles/filedetails/?id=3692202776) *(not required for `SOL Standalone`)* · **Campaign Advice**: New campaign recommended after major updates.

Standard of Living (SOL) is an economy and balance overhaul for EU5 1.4. It replaces vanilla's static pop demand with income-closed purchasing power, restores price-driven goods substitution across 20 groups, separates a building-aware Living Standard score from purchasing power, and adds an anti-snowballing and harsher-war balance layer.

> For deep breakdowns, formulas, load orders, and FAQs, see the 8 full chapters linked in each section or via [Wiki Home](Home).

## Release Targets

| Target | What It Is |
|---|---|
| **Standard of Living** | Full mod: purchasing-power demand, country solver, goods substitution, living standard, HUD/map modes, balance layer, and CMF controls |
| **SOL Standalone** | Core demand, solver, substitution, living standard, HUD, and map modes only — no economic/food/war balance changes and no CMF dependency (do not enable alongside the full mod) |
| **SOL-PP / SOL-M&T / SOL-JTG** | Official compatibility submods for Prosper or Perish (`0.10.0`), MEIOU and Taxes (`0.2.13`), and Just Goods (`1.1`) — always load below both main mods |

→ *Deep dive: [Overview](Overview-en)*

---

## 1. Income-Based Demand (Purchasing Power)

- **Calibrated 56-good basket**: Recalibrated to 1340 country medians (`nobles ×1`, `clergy ×2`, `commoners ×4`, `burghers ≈ ×0.66`), including EU5 1.4 `camels`. Development scaling (`DEVELOPMENT_SCALE_ON_DEMAND = 0`) and vanilla wealth/development gates are negated; `POP_NEEDS_INCOME_SCALE = 1` removes vanilla's 33% purchase surcharge; slaves have zero commodity demand.
- **Market base spending**: Refreshed annually per market using `quantity × min(market_price, default_price)`.
- **Estate liquid funds**: Reads `location_potential_tax_base` directly minus `location_tax_base × estate_tax_rate`, adds capacity-weighted non-crown **trade income** split by local estate political power, subtracts estate building upkeep (`1` gold/building yearly, or M&T EPBM in `SOL-M&T`), and applies national estate savings pressure (`−25%` to `+50%`).
- **Country-level solver**: Monthly `local_pop_demand` is scaled by `liquid_funds / base_spending` (`−100%` at `0` funds, `0%` at baseline, `+200%` at `3×`). Countries with `5+` locations run a 4-class `4×4` exact solve followed by a strict no-worsen 209-vertex sweep.
- **OOS-safe scheduling**: Players solve monthly; AI solves yearly on anniversary by default (switchable in CMF `Performance`). Save loads reuse cached data without triggering a world recalculation; new acquisitions hold a neutral `0` until the next scheduled solve.

→ *Deep dive: [Purchasing Power & Demand](Purchasing-Power-and-Demand-en)*

---

## 2. Goods Substitution

- **20 substitute groups across 3 tiers** (`Required`, `Daily`, `Luxury`; 56 goods / 67 memberships). Each pop type subscribes to whole groups and shifts spending according to **7 market-price tiers** (`< 0.40` `×2.0` up to `> 2.30` `×0.25`), dropping zero-supply goods automatically.
- Evaluated per country on the demand schedule and applied via lightweight **`Goods substitution (<good>)`** country auto-modifiers that preserve and multiply external demand modifiers. Can be toggled off in CMF.

→ *Deep dive: [Goods Substitution](Goods-Substitution-en)*

---

## 3. Living Standard

- **Separate from Purchasing Power**: Living Standard (`SOL`) does not create spendable gold or change commodity demand.
  ```text
  SOL = flat_bonuses + max(0, 1 + percent_bonuses) × annual_liquid_funds_per_1,000_pops
  ```
- **17 building sources**: Healthcare & aqueducts add flat bonuses (`Hospital +0.05`, `Darüşşifa +0.08`, `Charité` / `Magistrato alla Sanità +0.06`, `Lazaretto` / `Pest House +0.03`, `Aqueduct System +0.02`); polluting industry subtracts (`Tanning` `−0.01/0.02/0.03`, `Putrefaction` `−0.02/0.03`, `Iron/Steel Mill −0.02`); culture adds percentage bonuses (`Opera House +3%`, `Theater +2%`, `Library +1%`), scaling natively with building level and goods access.
- **Demographic & ranking effects**: Local migration attraction `+0.02` per SOL (capped at `+0.50` at SOL `25`); population growth `−0.1` percentage points when `SOL < 0.1` and `+0.1` when `SOL > 10`. Multi-location countries receive annual `1 January` national and 5-estate world rankings; all countries receive Low / Medium / High tiers vs. world average.

→ *Deep dive: [Living Standard](Living-Standard-en)*

---

## 4. Interface & Map Modes

- **Four-section SOL bar** below the left-panel buttons (Glorp UI compatible): Living Standard + YoY, Purchasing Power, Goods Substitution (showing up to 6 positively weighted substitute good icons on the bar and all 20 group cards on hover), and World Ranking. Hover to preview, left-click to open.
- **Four map modes**: `SOL Living Standard`, `SOL Purchasing Power`, `SOL Goods Substitution` (country colors with hovered-country substitution tooltip), and `SOL Rankings` (unranked single-location countries striped).
- **Tooltips & Location Window**: Enriched goods and live market-price tooltips; Construction Manager 2.2.21 location window with the SOL button and native **Great Projects** wonder integration.

→ *Deep dive: [Interface & Map Modes](Interface-and-Map-Modes-en)*

---

## 5. Economic, Food & War Balance

*(Full `Standard of Living` only; excluded from `SOL Standalone`; off by default in `SOL-PP` / `SOL-M&T`.)*

- **Age economic escalation**: By Age 6 reaches `−100%` global building efficiency, `+100%` RGO expansion cost, and `+50%` city/town upgrade cost; monthly prosperity scales from `−0.25%` in Age 1 to `0%` in Age 6. **Does not** raise pop food consumption.
- **Anti-snowballing & prices**: Base max RGO size `1`, reduced total-pop RGO scaling, `−50%` construction efficiency penalty at `0%` control, road prices raised (`×2/×2/×3/×5`), default `−15%` base tax efficiency, halved difficulty tax bonuses, capacity-scaled diplomatic spending, cultural-tradition stability discount, yearly GDP-to-development, AI devastation recovery (`+0.5%`), rebalanced gold/advisor/commander/diplomatic costs (`30` favors to call allies to war).
- **Food & prosperity feedback** (`stable` & `SOL-JTG`): `±40%` food consumption at `100%` prosperity / devastation, `0.9` subsistence agriculture (`SUBSISTENCE_AGRICULTURE`), food-price monthly prosperity feedback, `−1` pp/month starvation prosperity penalty, `raised_levies` `−30%` raw/food, softened Little Ice Age penalties, and unchanged vanilla normal winters.
- **Harsher wars**: Higher war exhaustion (`+1.6/mo` total occupation, `+0.2/mo` capital occupation), stronger WE penalties, optional peacetime-only war exhaustion reduction, harsher blockades/sieges/occupation/looting/raids. *(Legacy AI colonial charter restrictions are awaiting migration to EU5 `1.4` beta's new colonization path.)*

→ *Deep dive: [Economic & War Balance](Economic-and-War-Balance-en)*

---

## 6. Compatibility, CMF & Feedback

- **UI & Submods**: Construction Manager 2.2.21 location window and [Great Projects](https://github.com/HLJSXK/eu5-towards-victory/wiki) hooks. Dedicated patches adapt **`SOL-PP`** (`PP 0.10.0`: PP balance default, `silk` in `Luxury`, zero `victuals`/`lumber` pop demand), **`SOL-M&T`** (`M&T 0.2.13`: `×2` noble calibration, EPBM integration), and **`SOL-JTG`** (`Just Goods 1.1`: all 30 direct-demand goods integrated into 86-good substitution & UI).
- **CMF**: Two tabs (`Features` and `Performance`), including AI yearly anniversary frequency (`Reduce AI calculation frequency` ON by default) and per-side exact/approximation solver toggles.

→ *Deep dive: [Compatibility & Submods](Compatibility-and-Submods-en) · [CMF Settings & FAQ](CMF-and-FAQ-en)*

- **Feedback**: [Discord](https://discord.gg/Yy87G2hBHz) · QQ Group `1070041687` · [Compatibility Submod Collection](https://steamcommunity.com/workshop/filedetails/?id=3769554515) · [Bilibili Video Guide](https://www.bilibili.com/video/BV17uDKBuEXX/)
