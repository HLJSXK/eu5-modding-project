# Economic & War Balance

> 🌐 **Language / 语言**: **English** · [简体中文](Economic-and-War-Balance-zh)
>
> **Scope Note**: Everything on this page applies in **Standard of Living (Full)**. It is **absent** from `SOL Standalone`, and **disabled by default** in `SOL-PP` and `SOL-M&T` (where the overhaul owns economic balance unless you opt in via CMF). `SOL-JTG` inherits SOL's economic, food, and war balance rules.

---

## 1. Age Economic Escalation (CMF Toggleable)

As a campaign progresses through the six ages, construction and expansion grow steadily harder while early-game prosperity drag eases toward zero:

| Age | Monthly Prosperity | Global Building Efficiency | RGO Expansion Cost | City & Town Upgrade Cost |
|---|---:|---:|---:|---:|
| Age 1 — Traditions | `−0.25%` (`-0.0025`) | `0%` | `0%` | `0%` |
| Age 2 — Renaissance | `−0.20%` (`-0.0020`) | `−20%` | `+20%` | `+10%` |
| Age 3 — Discovery | `−0.15%` (`-0.0015`) | `−40%` | `+40%` | `+20%` |
| Age 4 — Reformation | `−0.10%` (`-0.0010`) | `−60%` | `+60%` | `+30%` |
| Age 5 — Absolutism | `−0.05%` (`-0.0005`) | `−80%` | `+80%` | `+40%` |
| Age 6 — Revolutions | `0%` | `−100%` | `+100%` | `+50%` |

- Age escalation **does not** increase population food consumption.

---

## 2. Anti-Snowball Construction, Roads & Location Baselines

Always-on static balance adjustments in `Standard of Living`:

- **Base RGO & Population Scaling**:
  - `location_base_values`: Base max RGO size halved from `2` to **`1`** (`-1`); base monthly control `+0.0005 → +0.001`; pop promotion speed `0.001 → 0.01`.
  - `total_population`: RGO scaling per population reduced from `0.025` to **`0.020`** (`-0.005`); free building levels raised from `0.05` to **`0.20`** (`+0.15`).
  - `inverse_control`: Locations with missing control suffer up to **`−50%`** local building construction efficiency (`local_build_buildings_efficiency = -0.50` at `0%` control).
- **Road Construction Prices**:
  - **Gravel Road**: `10 → 20` gold (`×2`)
  - **Paved Road**: `25 → 50` gold (`×2`)
  - **Modern Road**: `50 → 150` gold (`×3`)
  - **Railroad**: `100 → 500` gold (`×5`)

---

## 3. Taxes, Diplomacy, Stability, Development & Action Prices

### Country Balance Levers (CMF Adjustable)

- **Base Tax Efficiency**: **`−15%`** by default (CMF slider `−30%` to `+30%`).
- **Difficulty Tax Nerf**: Halves vanilla tax-efficiency bonuses on non-normal difficulties — AI Hard `+5% → +2.5%`, AI Very Hard `+20% → +10%`, Player Easy `+5% → +2.5%`, Player Very Easy `+25% → +12.5%`.
- **Diplomatic Spending Adjustment**: Scales `diplomatic_spending_cost` by `ds_coeff × (1 − used_diplomatic_capacity / 10)` (at default `−5%`: `−5%` at `0` capacity, `0%` at `10` capacity, `+5%` at `20` capacity; CMF slider `−20%..0%`).
- **Stability Investment Discount**: Cultural tradition grants up to `c` stability-cost efficiency (`c − c / (cultural_tradition / 500 + 1)`; default cap `5%`, CMF slider `−20%..0%`).
- **GDP-to-Development**: Each year, owned land locations with a positive potential tax base gain `0.00002 × location_potential_tax_base` monthly development for one year.
- **AI Prosperity Recovery**: Grants AI countries **`+0.5%`** `global_devastation_recovery` by default (CMF slider `0%..2.0%`, set `0%` to disable) to help devastated AI provinces recover.

### Rebalanced Action & Diplomatic Prices

- **Commanders, Advisors & Artists**: Training generals/admirals and hiring advisors/artists costs **`+25` gold** (`hire_advisor` also adds `+15` government power, totaling `20`). Recruiting explorers costs `25` base + `5` scaled gold (capped at `250`, down from `1000`).
- **Gold Transfers & Actions**: Global `change_gold_effect` / `change_estate_gold_effect` caps lowered 10× from vanilla (`10,000 → 1,000 × scale`). `send_gift` minimum scale lowered (`25 → 5`), `embrace_institution` capped at `3000`, `capital_movement` capped at `2500`, and numerous religious/event/campaign actions rebalanced.
- **Join War for Favors**: Asking an ally to join a war costs **`30` favors** (vanilla `10`).

---

## 4. Food, Climate & Prosperity Feedback

*(Active in **Standard of Living** and **`SOL-JTG`**; excluded from `SOL Standalone`; overridden by `PP` and `M&T` in their compatibility submods.)*

- **Prosperity ↔ Food Consumption Feedback**:
  - Both `prosperity` (`0` to `+1`) and `devastation` (`0` to `−1`) inject `local_pop_food_consumption = 0.40`.
  - Every pop class (including slaves and tribesmen) consumes **`+40%` food at `100%` prosperity** and **`−40%` food at `100%` devastation**.
- **Subsistence Agriculture**: `NLocation.SUBSISTENCE_AGRICULTURE` increased from vanilla `0.8` to **`0.9` food/month per 1,000 subsistence pops**.
- **Food-Price Prosperity Calibration**: `cheap_food_in_location` adds `+0.005` `local_monthly_prosperity` and `expensive_food_in_location` adds `−0.004` `local_monthly_prosperity` (approx. `+0.20` percentage points/month at cheap `0.01` food price, `0` at `0.05` baseline, and `−0.20` percentage points/month at `0.10+`).
- **Starvation Prosperity Penalty**: `province_starving` adds **`−0.01`** (`−1` percentage point/month) `local_monthly_prosperity` while starvation lasts.
- **Raised Levies, Winter & Little Ice Age**:
  - `raised_levies`: Local raw material output and local monthly food worsened from `−20%` to **`−30%`**.
  - **Normal winters** retain vanilla values (no extra winter food debuff).
  - **Little Ice Age**: Extreme event/location/country penalties (`harsh_winters_modifier`, `reduced_wool_production_modifier`, `fewer_fisheries_modifier`, `livestock_suffers_modifier`, `wineries_suffering_modifier`, `great_frost_modifier`, `short_harvest_modifier`, `recent_white_storm_modifier`) are softened roughly by half to prevent unrecoverable collapse spirals.

---

## 5. War & Expansion (Harsher Wars)

### War Exhaustion & Wartime Rules (CMF Toggleable)

- **More Severe War Exhaustion**: Each point of war exhaustion adds `−5%` levy size, `−0.0001` monthly control, `+0.0001` stability decay, `−0.01` monthly legitimacy, and `−5%` fort defense; `total_occupied` adds **`+1.6`** monthly war exhaustion (`0.4 → 2.0/mo`).
- **Higher War Exhaustion**: Having your capital occupied while at war adds **`+0.2`** monthly war exhaustion (`0.1 → 0.3/mo`).
- **Peacetime-Only War Exhaustion Reduction**: The `Reduce War Exhaustion` cabinet action is blocked while at war.

### Local War Trauma (Static Deltas)

| Modifier | SOL Effects (Totals After Injection) |
|---|---|
| `is_blockaded_by_enemies` | `−0.05` monthly prosperity, `−5.0` maritime presence, `−30%` max control, `−30%` construction speed, `−0.5` migration attraction |
| `under_siege` | Vanilla prosperity decay replaced with **`−0.05` flat monthly prosperity** |
| `is_occupied` | `−0.005` monthly control, `−1.5` garrison growth, `−75%` construction speed, `−10%` monthly development |
| `hostile_troops` | `−0.03` monthly prosperity (vanilla food/prosperity decay tweaks zeroed) |
| `looted` | Vanilla prosperity decay replaced with **`−0.025` flat monthly prosperity** |
| `recently_raided_by_horde` / `recently_razed` | **`−25%` raw material output**, **`−30%` monthly food** |

### Colonial Charter Restrictions (`1.4` Beta Notice)

SOL includes a legacy `TRY_REPLACE:create_colonial_charter` restriction requiring AI countries to hold `> 500` tax base to charter colonies (exempting historical colonizers `CAS`, `POR`, `SPA`, `SWE`, `KUR`, `ENG`, `GBR`, `FRA`, `NED`, `RUS`, `DAN`, restricting colonial nations to their capital region, and leaving players unrestricted). **However, because EU5 `1.4` beta removed vanilla's scripted `create_colonial_charter` generic action, this restriction is currently pending migration and verification against the new `1.4` colonization path.**
