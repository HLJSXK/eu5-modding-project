# Interface & Map Modes

> 🌐 **Language / 语言**: **English** · [简体中文](Interface-and-Map-Modes-zh)

In EU5 1.4, SOL shows economic data in the **four-section left-panel bar**, **economic and fashion map modes**, **goods and market tooltips**, and the **location window**. The Living Standard situation and manual recalculation resolution have been removed. The game’s monthly pulse now schedules market cache updates and world rankings.

---

## 1. The Four-Section SOL Bar

Located directly beneath the nine left-panel country buttons (`570×36`), the bar includes an automatic **Glorp UI compatibility shim** that shifts Glorp UI's stats bar and collapse toggle down cleanly when both mods are active.

**Hover any section to preview its map mode; left-click to switch to it.**

| Section | Displayed on Bar | Contextual Tooltip Contents |
|---|---|---|
| **1. Living Standard** | National SOL (1 decimal + house icon), Low/Medium/High medallion, and YoY trend arrow | Nation + 5-estate table: Population (k), Living Standard, and Year-over-Year change |
| **2. Purchasing Power** | National raw purchasing power percentage | Nation row (gold highlight) + 5 compact estate rows with centered `−100%..+200%` dual-linear bars, shared ruler (`−100%`, `−50%`, `0%`, `+100%`, `+200%`), unclamped raw `%`, and `Funds / Base` breakdown on hover |
| **3. Goods Substitution** | **Up to 6 goods icons** whose active country substitution multiplier is `> 1` (positively weighted substitutes, in fixed order) | All 20 substitute group cards organized by `Required` / `Daily` / `Luxury`, with bright icons for supplied goods, dimmed icons for unavailable goods and a 7-level substitution marker beneath each good |
| **4. World Ranking** | Global `#Rank / Total` (or `Unranked` for single-location nations) | Neighbors above and below you in the global leaderboard, plus a 5-estate ranking table showing `World rank`, `Percentile` bar, and the `World best` country's SOL |

*(Annual YoY arrows wait until data from the same month in the previous year exists; world rankings appear after `1 January`, initialization, or manual recalculation.)*

---

## 2. Economic and Fashion Map Modes

The four SOL bar map modes appear in the map-mode selector with custom hand-drawn icons (`SOL_map_modes.txt`):

| Map Mode | Coloring Rule | Hover Tooltip |
|---|---|---|
| **SOL Living Standard** | Local SOL: **red** at `0`, **yellow** at world average (fallback `6`), **green** at `3×` world average | Location SOL value vs. world-average tier |
| **SOL Purchasing Power** | Local raw purchasing power: **red** at `−100%` (no funds), **yellow** at `0%` (baseline affordable), **green** at `+200%+` | Location purchasing power percentage (`available funds / baseline consumption − 1`) |
| **SOL Goods Substitution** | Uses each country's own map color | Displays **that hovered country's** main substitution overview and all 20 substitute group cards |
| **SOL Rankings** | Colors countries **red → green** by overall rank; single-location unranked countries are **striped** via `secondary_map_color` | Displays **that hovered country's** national rank, percentile, and 5-estate ranks |

### Fashion Situations and Heat Maps

**Age of Coffeehouses**, **The Great Tea Trade**, and **The Tobacco Craze** track coffee, tea, and tobacco respectively. Open the map mode with the same name as the situation to see local heat. Hover over a location to check accumulated fatigue. The situation panel shows global reach, domestic spread, supply and demand in the capital market, and national stance.

---

## 3. Goods & Market Tooltips

- **Goods Details Tooltip**: Appends a **Goods Substitution** block listing every substitute group the good belongs to, all members of each group, and the 7 price-preference tiers (`×2.0` .. `×0.25`). Ungrouped goods automatically omit this block.
- **Market Goods Tooltip** (`SpecificGoodsMarket_tooltip`): Shows everything above **plus** the live `market_price / base_price` ratio and highlights the active price-preference tier in gold.

---

## 4. Location Window Integration

The **living standard** button (82×30) sits just left of population on every location tab. It shows one decimal place and displays “—” until the first calculation. Unowned locations hide the button and panel. Hover for the local tier, national and world averages, purchasing power, migration attraction and population growth.

Left-click to open or close the right panel. The × button, construction queue and Great Projects also close it. Reopening the panel restores the last tab.

- **Living standard** compares the local total with the national average and each estate with its national counterpart. Local effects appear below the table.
- **Purchasing power** compares available funds with the fixed reference basket cost. Hover the total or an estate row for the three Engel budgets. A dash indicates a missing or zero reference cost.
- **Substitution** groups goods by spending tier. Hover any good to inspect its substitution note and current multiplier. Scroll to see the additional groups and goods in PP and JTG.

- **Construction Manager and Great Projects**. Both SOL editions use the Construction Manager 2.2.21 window. CM supplies auto-food and auto-expand widgets. [Great Projects](https://github.com/HLJSXK/eu5-towards-victory/wiki) supplies the wonder button, panel and queue-close action when enabled.
- **Other Window Owners**: `SOL-PP` injects the SOL button into Prosper or Perish's `pp_location_card`, `SOL-M&T` merges M&T's location window with SOL + Great Projects, and `SOL_location_widgets.gui` exports `sol_location_living_standard_button = {}` for any third-party location window mod.
