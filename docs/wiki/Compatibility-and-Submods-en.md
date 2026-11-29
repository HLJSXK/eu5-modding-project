# Compatibility & Submods

> 🌐 **Language / 语言**: **English** · [简体中文](Compatibility-and-Submods-zh)

---

## 1. General Compatibility & Save Rules

- **New campaigns recommended**: Existing saves load cleanly without load-time global recalculation (caches update on scheduled monthly/yearly pulses, and an update notice fires once for human players). Market prices and cached totals may take a few months to settle on migrated saves.
- **Never combine `Standard of Living` and `SOL Standalone`**: `SOL Standalone` is an alternative core-only build, not an add-on.
- **At most ONE overhaul compatibility submod at a time**: `SOL-PP`, `SOL-M&T`, and `SOL-JTG` each replace shared SOL script entry points and cannot be stacked together without a dedicated combined patch.
- **Mods altering pop demand or goods**: Any mod that edits vanilla pop goods or population demand without an official compatibility submod will conflict with SOL's calibration. Requests for new patches are welcome on Discord / QQ / Workshop.

---

## 2. UI Integration: Glorp UI, Great Projects & Third-Party Windows

- **Built-in Glorp UI 1.4 Location Window & HUD Shim**: Both `Standard of Living` and `SOL Standalone` generate their location window from **Glorp UI (`1.4` beta)** with the SOL Living Standard button injected. Glorp UI is optional — if you enable [Glorp UI](https://steamcommunity.com/sharedfiles/filedetails/?id=3812518640), load SOL **below** it. SOL's 4-section bar also automatically shifts Glorp UI's own stats bar and collapse toggle down one row. *(Note: Construction Manager automation controls are not bundled in the 1.4 window.)*
- **Built-in Great Projects Integration**: `Standard of Living`, `SOL Standalone`, and `SOL-M&T` directly include [Towards Victory - Great Project](https://github.com/HLJSXK/eu5-towards-victory/wiki)'s public wonder button, side-panel hook, and queue-close composition (`tv_location_wonders_button`, `tv_location_wonders_panel`). Load SOL (or `SOL-M&T`) **below** Great Projects and both mods' location controls work together out of the box with no extra patch.
- **For Mod Authors (Reusable SOL Hooks)**:
  - **Location button**: Any third-party location window that inherits a `Location` data context can embed `sol_location_living_standard_button = {}` (from `SOL_location_widgets.gui`) so SOL tooltips work even when another mod overrides `location_window.gui`.
  - **Building Living Standard hooks**: Submods declaring SOL as a dependency can add `local_sol_living_standard` (flat) and `local_sol_living_standard_modifier` (percentage) inside building `modifier = { ... }` blocks.

---

## 3. Official Compatibility Submods

Subscribe to all official patches via the [SOL Compatibility Submod Collection](https://steamcommunity.com/workshop/filedetails/?id=3769554515). Every submod **must load below both SOL and the overhaul**.

### A. SOL-PP Compatibility Submod (`Prosper or Perish 0.10.0`)

- **Required Mods & Load Order**:
  1. Community Mod Framework (`2.*`)
  2. [Prosper or Perish](https://steamcommunity.com/sharedfiles/filedetails/?id=3613232232) (`0.10.0`)
  3. Standard of Living
  4. **SOL-PP Compatibility Submod**
- **Economic Authority**:
  - PP keeps full ownership of economic balance, food, climate, base location values, road prices, and overlapping war location modifiers by default.
  - All 7 trigger-gated SOL Economic Balance groups are **OFF by default** and exposed behind one opt-in CMF toggle: **`Enable SOL Economic Balance with PP?`**.
- **Goods, Substitution & UI Rules**:
  - Re-calibrates SOL baskets from a 1340 PP+SOL reference (`nobles ×2`, `clergy ×2`, `burghers ×1.537383`, commoners `×1.706804`).
  - Adds PP's **`silk`** as a 7th member of the **`Luxury`** substitute group (`1/7` initial luxury budget share).
  - Sets SOL population demand and accounting for **`lumber`** and **`victuals`** to **zero** (preserving PP's `victuals` as a trade/building/logistics good without conflicting pop demand).
  - Injects the shared SOL Living Standard button directly into PP's custom `pp_location_card` location window.

### B. SOL-M&T Compatibility Submod (`MEIOU and Taxes 0.2.13`)

- **Required Mods & Load Order**:
  1. Community Mod Framework (`2.*`)
  2. [MEIOU and Taxes](https://steamcommunity.com/sharedfiles/filedetails/?id=3735059838) (`0.2.13`)
  3. Standard of Living
  4. **SOL-M&T Compatibility Submod**
- **Economic Authority**:
  - M&T retains full ownership of goods, prices, food, RGOs, buildings, roads, and static economic/weather/food-price modifiers.
  - SOL's trigger-gated economic balance toggles sit **OFF by default** behind **`Enable SOL Economic Balance with M&T?`** in CMF.
- **Goods, EPBM & UI Rules**:
  - Rebuilds all 56 SOL goods from complete M&T definitions (using current EU5 1.4 vanilla fallback for new goods such as `camels`), applies a compatibility-only **`×2` noble basket multiplier**, inversely scales quantities by M&T default prices, zeroes slave demand, keeps `maize`/`millet`/`rice` equalized, and sets `tools` laborer demand to `0.002`.
  - Integrates directly with M&T's **EPBM** building maintenance calculation: without altering M&T's own country deductions, it caches attributable domestic estate building maintenance into SOL's five location variables.
  - Ships a merged M&T location window combining M&T controls, the SOL Living Standard button, and Great Projects wonder hooks.

### C. SOL-JTG Compatibility Submod (`Just Goods 1.1` / EU5 `1.4`)

- **Required Mods & Load Order**:
  1. Community Mod Framework (`2.*`)
  2. [Just Goods](https://steamcommunity.com/sharedfiles/filedetails/?id=3785316314) (`1.1`)
  3. Standard of Living
  4. **SOL-JTG Compatibility Submod**
- **86-Good Substitution & Demand Calibration**:
  - Takes over all **30 direct-demand Just Goods goods** (leaving 12 industrial/demand-free goods untouched), completely negating all recorded wealth, development, and continent/sub-continent demand gates as well as all slave commodity demand.
  - Recalibrates all **86 demand goods** to 1340 JTG country medians (`nobles ×1.2329`, `clergy ×0.8648`, `burghers ×0.8361`, commoners `×0.8650`), integrates all 30 JTG goods into SOL's **20 substitute groups**, and expands all location/situation/goods tooltips and the 6-slot HUD to cover all 86 goods:
    - **Crude**: `+ plaster`
    - **Protein**: `+ meat, cheese`
    - **Seasoning**: `+ ginger, turmeric`
    - **Heating**: `+ candles, tallow, palm oil, whale oil`
    - **Household**: `+ soap, pewterware, candles, tallow, palm oil, whale oil`
    - **Ritual**: `+ aromatics, bells`
    - **Knowledge**: `+ optics, precision instruments`
    - **Luxury**: `+ brassware, clocks, cosmetics, mirrors, ornaments, perfume, silverware, aromatics, bells`
    - **Spice**: `+ cardamom, cinnamon, nutmeg, star anise, vanilla, ginger, turmeric`
    - **Treasure**: `+ jade, diamonds, obsidian`
  - Preserves JTG's current `lazaretto` definition while synchronizing SOL's living-standard hook. *(New campaigns recommended; old-save conversion is unverified.)*
