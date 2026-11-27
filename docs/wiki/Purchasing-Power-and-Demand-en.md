# Purchasing Power & Demand

> 🌐 **Language / 语言**: **English** · [简体中文](Purchasing-Power-and-Demand-zh)

SOL replaces static population demand with a monthly, income-closed purchasing-power model. **Purchasing power is the sole input to pop commodity demand** (Living Standard is a separate derived metric — see [Living Standard](Living-Standard-en)).

---

## 1. Calibrated 56-Good Baseline Basket

SOL recalibrates `demand_add` across **56 goods** (including EU5 1.4 `camels`) based on 1340 country medians, rounded to one or two significant digits per good:

- **Nobles**: `×1`
- **Clergy**: `×2`
- **Commoners** (Laborers, Peasants, Soldiers): `×4`
- **Burghers**: `≈ ×0.66` (`×0.6555`)
- **Tribesmen**: no baseline commodity basket (they participate in Living Standard via flat/percentage bonuses and any net income, but carry zero baseline goods demand).
- **Slaves**: **zero income and zero commodity demand** across all 5 release targets (vanilla native slave multipliers and generic `all` demand are cancelled; native population food consumption is unchanged).

### Engine Defines & Gates

| Define / Gate | Vanilla | SOL | Effect |
|---|---|---|---|
| `NPop.DEVELOPMENT_SCALE_ON_DEMAND` | `0.05` | `0` | Removes the engine-wide `(1 + development / 20)` demand multiplier |
| Per-good `development_threshold` & wealth gates | Active | Fully negated | Development and wealth gates (including 1.4 wine) no longer restrict or inflate pop demand |
| `NPop.POP_NEEDS_INCOME_SCALE` | `1.33` (33% surcharge) | `1` | Pops pay the **nominal market cost** of purchased goods so spending matches estate income accounting |
| `NPop.PERFORMANCE_UPDATE_DEMANDS_MIN / MAX` | Vanilla daily cap | `100 / 100` | Keeps full pop-demand refresh cycles closer to ~1 year in late-game campaigns (~60k+ pops) |

---

## 2. Market Base Spending

Once per year, SOL scans every market in the world and caches how much one unit of each pop type's basket costs in that market:

```text
unit_cost(good) = consumption_quantity × min(market_price, default_price)
```

- Goods with **zero supply** in that market are excluded from its baseline cost.
- Cheap goods (`market_price < default_price`) lower the baseline basket cost, making goods easier to afford.
- Expensive goods never inflate baseline spending above the vanilla `default_price`, preventing price spikes from artificially suppressing demand twice.
- When [Goods Substitution](Goods-Substitution-en) is enabled, country-adjusted market spending replaces neutral base spending for each owned location's denominator.

---

## 3. Estate Liquid Funds (Step-by-Step)

For every owned land location, SOL computes how much disposable gold each estate has available to spend each month:

### Step 1: Direct Location Wealth & Estate Tax Deduction

```text
estate_income_pool = location_potential_tax_base − (location_tax_base × estate_tax_rate)
```

- SOL reads **`location_potential_tax_base`** directly as location wealth (`W`) rather than dividing actual tax base by floored control.
- Each estate's actual tax contribution (`location_tax_base × estate_tax_rate`) is deducted from `W`, so **untaxed wealth in low- or zero-control locations remains available to local estates** instead of vanishing.

### Step 2: Estate Share Weights & Peasant Enfranchisement

Location wealth pools are divided among the five estates using per-1,000-pop share weights:

| Estate | Base Share Weight | Notes |
|---|---:|---|
| Nobles | `150` | Also receives oppressed commoner share |
| Burghers | `40` | — |
| Clergy | `25` | — |
| Commoners | `1` | Sum of laborers, peasants, and soldiers |
| Tribesmen | `0.01` | — |

- **Peasant Enfranchisement**: `clamped_enfranchisement = clamp(local_peasant_enfranchisment + global_peasant_enfranchisment, 0.1, 1.0)`. The oppressed fraction `1 − clamped_enfranchisement` transfers directly from Commoners' share to Nobles' share.

### Step 3: Capacity-Weighted Non-Crown Trade Income

Every economic refresh allocates a country's non-crown monthly trade income to locations and estates:

1. **Country non-crown trade pool**: `max(0, monthly_trade_income / modifier:trade_income − monthly_trade_income)` (excludes all crown trade revenue and extra trade-income modifiers).
2. **Location share**: Distributed across owned land locations in proportion to effective local merchant capacity:
   ```text
   location_trade_weight = max(0, 1 + modifier:local_merchant_capacity_modifier) × max(0, modifier:local_merchant_capacity)
   ```
3. **Estate split inside each location**: Divided among the 5 non-crown estates proportionally to `max(0, local_relative_estate_power(estate))`, added after local wealth taxes and before building maintenance.

### Step 4: Estate Building Maintenance

- Gross local + trade income per estate subtracts **estate building maintenance**, floored at `0`.
- In normal targets (`stable` / `sol_standalone` / `SOL-PP` / `SOL-JTG`), a yearly scan counts every estate-owned building in the location and deducts **`1 gold` per building** from its owning estate.
- In **`SOL-M&T`**, M&T's own EPBM domestic building charges feed those same five location maintenance variables.

### Step 5: National Savings Pressure

Total net location income is scaled by the country's aggregate estate savings relative to target reserves (`200 + 8×anchor` for Nobles, `100 + 3×anchor` for Clergy/Burghers, `2×anchor` for Commoners, `1×anchor` for Tribesmen, with `anchor = max(0, monthly_income_trade_and_tax)` and minimums `80/60/60/45/35`):

```text
savings_adjustment = min(0.50, (total_savings / total_savings_target − 1) × 0.25)
liquid_funds = net_income × max(0, 1 + savings_adjustment)
```

- When estates hoard gold well above target reserves, spending increases by up to **`+50%`** (reached at `3×` target savings).
- When estates hold zero gold, the adjustment lowers spending by **`−25%`** (`0.75×`).

---

## 4. Purchasing Power & the Country-Level Solver

Raw location purchasing power is:

```text
raw_coefficient (α) = liquid_funds / base_spending
display_delta = α − 1
```

- `liquid_funds = 0` → `α = 0` → **`−100%`** (`local_pop_demand = -1`)
- `liquid_funds = base_spending` → `α = 1` → **`0%`** (baseline basket exactly affordable)
- `liquid_funds = 3 × base_spending` → `α = 3` → **`+200%`**

Applied every month via the one-month `sol_local_pop_demand_modifier` (`local_pop_demand`).

### Why a Country-Level Solver Is Needed

Because EU5 only lets scripts apply **one** `local_pop_demand` value per location (rather than separate modifiers for Nobles vs. Peasants inside the same province), a wealthy noble center mixed with poor peasants can cause total national spending per estate to drift away from its national liquid funds.

For any country with **5 or more owned locations**, SOL runs a two-stage country-level solver (`B_SOL_country_demand_solver.txt`):

1. **4-Class Location Partition**: Each owned location with baseline spending is assigned to the most over-represented of 4 classes (`Nobles`, `Clergy`, `Burghers`, or `Lower = Commoners + Tribesmen`) using confidence-ordered capacity buckets (a `1%` anchor per class plus `96%` of remaining capacity divided by downward spending pressure).
2. **Stage 1 — Exact `4×4` Linear Solve**: Solves for 4 non-negative class multipliers `M_c` so national estate totals match national liquid funds. If every multiplier is valid and non-negative, it is adopted immediately.
3. **Stage 2 — 209-Vertex Strict No-Worsen Sweep**: When an exact non-negative solution does not exist inside the nonnegative cone, both human and AI countries run a single shared 209-vertex sweep minimizing mean relative stratum error (scaled L1, with worst-stratum error scaled L-infinity as a 1% tie-break).
   - **Strict No-Worsen Rule**: A candidate is accepted **only if neither scaled L1 nor scaled L-infinity is worse than the raw baseline**. Otherwise the country keeps multiplier `1` (`raw_fallback`).
4. **Size Gate (`< 5` locations)**: Countries with 1–4 locations skip classification and the solver completely, using raw location coefficients directly (below 4 locations, at most 3 classes can be populated, leaving negligible gains for the overhead).

*(Every stage can be toggled per side in the CMF **Performance** tab — see [CMF Settings & FAQ](CMF-and-FAQ-en).)*

---

## 5. Calculation Frequency & Multiplayer-Safe Lifecycle

| Subject | Default Behavior | Notes |
|---|---|---|
| **Player countries** | Solved **monthly** | Always current on monthly pulse |
| **AI countries** | Solved **yearly** on each country's own anniversary | Greatly reduces late-game CPU cost; switchable back to monthly in CMF `Performance` tab (`SOL Standalone` uses yearly AI permanently) |
| **Monthly modifier pass** | Runs **every month** for all countries | Re-applies the 1-month `local_pop_demand` modifier from cached values so AI demand never lapses |
| **New game start** | `on_game_started_after_lobby` initializes world caches | `on_game_start` stamps `SOL_migration_<YYMMDD>_seen` |
| **Loading an existing save** | **Reuses persisted caches** until the next scheduled pulse | No load-time GUI world recalculation — prevents multiplayer load/hotjoin OOS |
| **Newly conquered / settled locations** | Neutral `0` (`+0%` demand delta) until owner's next scheduled solve | Existing cached coefficients in other locations are untouched |
| **Old-save migration popup** | Fires once for all human players on the first human monthly pulse if the current version marker is absent | Prompts players to check compatibility/changelog |
