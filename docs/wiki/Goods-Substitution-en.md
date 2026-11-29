# Goods Substitution

> 🌐 **Language / 语言**: **English** · [简体中文](Goods-Substitution-zh)

SOL restores price-driven goods substitution on a country-level architecture designed for EU5 1.4. When one good in a category becomes expensive or drops to zero supply in a market, estates automatically shift demand toward cheaper available substitutes in the same group.

*(Note: Legacy 1.1 per-estate Engel curves, cultural/religious preferences, and market-hub scarcity adjustments remain retired.)*

---

## 1. The 20 Substitute Groups (56 Goods / 67 Memberships)

The core mod organizes **56 consumption goods** across **20 substitute groups** arranged into **3 tiers** (`Required`, `Daily`, `Luxury`). Some goods participate in more than one group (67 total memberships).

| Tier | Group | Members |
|---|---|---|
| Required | **Staple** | wheat, rice, millet, maize, potato, legumes |
| Required | **Protein** | fish, wild game, livestock |
| Required | **Clothing** | cloth, leather |
| Required | **Heating** | lumber, coal, beeswax |
| Required | **Crude** | lumber, masonry, tools, pottery |
| Daily | **Seasoning** | sugar, salt, olives |
| Daily | **Household** | furniture, pottery, glass, paper, beeswax |
| Daily | **Fine cloth** | cloth, fine cloth |
| Daily | **Drink** | wine, beer, liquor, tobacco |
| Daily | **Medicine** | medicaments, mercury |
| Daily | **Ritual** | incense, mercury |
| Daily | **Knowledge** | paper, books |
| Luxury | **Delicacy** | fish, wild game, fruit |
| Luxury | **Fine drink** | tea, coffee, wine, cocoa |
| Luxury | **Luxury** | fine cloth, fur, porcelain, lacquerware, marble, glass |
| Luxury | **Spice** | saffron, pepper, cloves, chili |
| Luxury | **Precious** | gold, silver, jewelry |
| Luxury | **Treasure** | amber, gems, ivory, pearls |
| Luxury | **Weapons** | weaponry, firearms |
| Luxury | **Mounts** | horses, camels, elephants |

*(For compatibility expansions — `silk` added to `Luxury` and `lumber`/`victuals` removed in `SOL-PP`, or all 30 extra Just Goods demand goods integrated into these 20 groups in `SOL-JTG` — see [Compatibility & Submods](Compatibility-and-Submods-en).)*

---

## 2. Whole-Group Stratum Subscriptions

Each pop type subscribes to **whole substitute groups**: an estate either consumes every member of a group or none of it, and has zero baseline demand outside its subscribed union.

| Substitute Groups | Nobles | Clergy | Burghers | Laborers | Peasants | Soldiers |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Staple, Protein, Crude, Heating, Household, Seasoning, Drink, Medicine, Delicacy | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Clothing, Weapons | ✓ | | | ✓ | ✓ | ✓ |
| Fine cloth, Luxury, Spice, Knowledge | ✓ | ✓ | ✓ | | | |
| Fine drink | ✓ | ✓ | ✓ | | | ✓ |
| Precious, Treasure | ✓ | | ✓ | | | |
| Ritual | | ✓ | | | | |
| Mounts | ✓ | | | | | |

- **Tribesmen** and **Slaves** have no commodity subscriptions.

---

## 3. Market Price Preferences

Within each market, every good receives a preference weight from its current `market_price / default_price` ratio:

| Market Price / Base Price | Preference Weight | Effect |
|---|---:|---|
| `< 0.40` | `×2.0` | Strongly favored substitute |
| `0.40 – 0.65` | `×1.5` | Favored substitute |
| `0.65 – 0.85` | `×1.25` | Mildly favored substitute |
| `0.85 – 1.30` | `×1.0` | Neutral baseline |
| `1.30 – 1.70` | `×0.75` | Mildly avoided |
| `1.70 – 2.30` | `×0.5` | Avoided |
| `> 2.30` | `×0.25` | Strongly avoided |

- **Zero-supply dropout**: Goods with zero supply in a market drop out of their substitute groups in that market, allowing supplied members to absorb their demand share.
- **Overlapping groups**: Goods belonging to multiple subscribed groups (for example, `fish`, `wild game`, `wine`, `paper`, `glass`, `cloth`, `fine cloth`, `beeswax`, `mercury`, `pottery`, `lumber`) combine their responses across every subscribed group.

---

## 4. Country Calculation & Modifier Application

1. **Country-level aggregation**: On each country's scheduled demand pass (monthly for players; yearly on anniversary by default for AI), SOL aggregates the country's owned population by `(market, pop_type)` and computes the overall substitution multiplier `M` for each good.
2. **Respecting external demand modifiers**: SOL reads each good's current `modifier:global_<good>_pop_demand` (stripping SOL's own previous cached delta `e_prev`) so external modifiers `e` from advances, laws, privileges, or events are preserved and multiplied cleanly (`size = (1 + e) × (M − 1)`), never overwritten.
3. **Lightweight country auto-modifiers**: Results apply through 56 cached **`Goods substitution (<good>)`** country `auto_modifiers`. Zero-delta caches are pruned after evaluation so the auto-modifier pass does zero heavy market or population queries.
4. **Feedback into Purchasing Power**: Seven country-adjusted market spending totals flow into each location's [Purchasing Power](Purchasing-Power-and-Demand-en) denominator, so base spending reflects what pops actually substitute into.
5. **Toggle control**: Controlled in CMF via **`Enable goods substitution?`** (default ON; always ON in `SOL Standalone`). Turning it off clears substitution caches and restores a neutral basket.
