# Living Standard

> 🌐 **Language / 语言**: **English** · [简体中文](Living-Standard-zh)

In EU5 1.4, SOL separates **Living Standard (`SOL`)** from **Purchasing Power** into two distinct economic layers.

---

## 1. Living Standard vs. Purchasing Power

| Metric | Question Answered | Unit | Drives Pop Goods Demand? |
|---|---|---|---|
| **Purchasing Power** | "How much of the baseline goods basket can this estate afford?" | Percentage (`−100%` to `+200%+`) | **Yes — sole input** |
| **Living Standard (`SOL`)** | "How well do people actually live?" | Score (`0.0+`, 1 decimal in UI) | **No — never creates spendable gold or alters demand** |

---

## 2. Exact Formula

For each estate in an owned land location:

```text
Estate SOL total = max(
    0,
    flat_modifier × pop_k + max(0, 1 + percent_modifier) × (monthly_liquid_funds × 12)
)
```

Equivalently, per 1,000 people:

```text
Estate SOL = max(0, flat_bonuses + max(0, 1 + sum_of_percentage_bonuses) × annual_liquid_funds_per_1,000_pops)
```

- **Flat bonuses** (`local_sol_living_standard`) are denominated in annual gold-equivalent per 1,000 pops and apply directly to the survival floor (meaning they have the largest relative impact on poor commoners).
- **Percentage bonuses** (`local_sol_living_standard_modifier`) sum additively, clamp at zero minimum (`max(0, 1 + sum)`), and multiply **only** the annualized liquid-funds term (meaning they matter most where disposable income is already high).
- **Population weighting**: Every estate's total is floored at `0`, then summed across all 5 estates (including zero-baseline estates such as tribesmen) and divided by location/country population in thousands.

---

## 3. Native Modifier Types & 17 Building Sources

SOL registers two native location modifier types and applies minimal `TRY_INJECT` deltas to **17 vanilla buildings**. Because these sit inside native building `modifier = { ... }` blocks, **they scale automatically with building level and input goods access**:

- `local_sol_living_standard` — **Local Living Standard** (flat, 2 decimals)
- `local_sol_living_standard_modifier` — **Local Living Standard Modifier** (percentage)

| Category | Building | Effect |
|---|---|---|
| Healthcare & Water (Flat) | **Hospital** | `+0.05` |
| Healthcare & Water (Flat) | **Lazaretto**, **Pest House** | `+0.03` |
| Healthcare & Water (Flat) | **Aqueduct System** | `+0.02` |
| Healthcare & Water (Flat) | **Darüşşifa** | `+0.08` |
| Healthcare & Water (Flat) | **Charité**, **Magistrato alla Sanità** | `+0.06` |
| Industrial Pollution (Flat) | **Tanning Workshop** / **Tanning Manufactory** / **Tannery Mill** | `−0.01` / `−0.02` / `−0.03` |
| Industrial Pollution (Flat) | **Putrefaction Works** / **Putrefaction Mill** | `−0.02` / `−0.03` |
| Industrial Pollution (Flat) | **Iron Mill**, **Steel Mill** | `−0.02` |
| Culture & Knowledge (`%`) | **Theater** | `+2%` |
| Culture & Knowledge (`%`) | **Opera House** | `+3%` |
| Culture & Knowledge (`%`) | **Library** | `+1%` |

*(Additional non-monetary sources such as war, disease, and institutions are planned for future batches. Modders can also inject `local_sol_living_standard` and `local_sol_living_standard_modifier` into their own buildings in any submod that depends on SOL.)*

---

## 4. Gameplay Effects, Tiers & World Rankings

Living Standard is not cosmetic — it drives local demographic feedback and global status:

| Effect / System | Exact Rule |
|---|---|
| **Migration Attraction** | `clamp(0.02 × local_SOL, 0, 0.50)` — grants `+0.02` local migration attraction per SOL point, reaching the **`+0.50`** cap at local SOL `25` |
| **Population Growth** | **`−0.1`** percentage points (`-0.001`) when `local_SOL < 0.1`; **`+0.1`** percentage points (`+0.001`) when `local_SOL > 10`; `0.1` to `10` inclusive is neutral |
| **National Tier Medallion** | Compares national SOL to the population-weighted world average: **Low** (`< 75%`), **Medium** (`75%–133%`), **High** (`> 133%`) |
| **Year-over-Year Trend** | Compares current national and estate SOL against the same month one year earlier (`> +0.05` strong rise, `+0.05`..`0` rise, `0`..`−0.05` fall, `< −0.05` strong fall) |
| **Annual World Ranking** | Rebuilt every **`1 January`** (plus post-lobby initialization and manual global recalculation) for overall national SOL and separately for each of the 5 estates |
| **Single-Location Countries** | Receive local SOL, gameplay feedback, and a Low/Medium/High tier badge, but are **excluded** from world averages, percentiles, and rankings (`Unranked`) |

*(All living-standard feedback modifiers apply as 1-month non-stacking `replace` location modifiers and clear automatically if SOL is disabled in CMF.)*
