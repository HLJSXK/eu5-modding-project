# Overview

> 🌐 **Language / 语言**: **English** · [简体中文](Overview-zh)
>
> **Mod Name**: `[v1.4] Standard of Living` (`hades.sol`) · **Current Release**: `v261118` · **Target Game**: EU5 `1.4.*` beta
> **Required Dependency**: [Community Mod Framework (CMF) 2.x](https://steamcommunity.com/sharedfiles/filedetails/?id=3692202776) *(not required for `SOL Standalone`)* · **Campaign Advice**: New campaign strongly recommended after major updates.

## Why This Mod Exists

In vanilla EU5, population commodity demand is largely fixed at low baseline levels and scaled primarily by development. Because estates cannot spend what they earn, they accumulate enormous idle gold reserves while market demand depends heavily on the state repeatedly building end-consumer workshops.

**Standard of Living (SOL)** rebuilds this economic loop from the ground up:

- **Income-funded consumption**: Pops spend what they can actually afford from local untaxed wealth, non-crown trade income, building upkeep, and national estate savings pressure — without development inflating or gating demand.
- **Price-driven goods substitution**: Pops subscribe to whole categories of goods and shift spending from expensive or scarce items toward cheaper available substitutes across 20 groups.
- **Living standard beyond money**: A distinct Living Standard score accounts for money alongside healthcare, clean water, industrial pollution, and cultural buildings, feeding migration attraction, population growth, and annual world rankings.
- **Anti-snowballing & harsher-war balance**: Age escalation, stricter construction and road costs, food-prosperity feedback, and higher war costs prevent runaway mid-to-late-game scaling.

## Release Targets

| Target | Mod ID | What It Contains | Requires CMF? |
|---|---|---|---|
| **[v1.4] Standard of Living** | `hades.sol` | Full mod: purchasing-power demand, country solver, goods substitution, living standard, 4-section HUD & 4 map modes, and all economic, food, and war balance changes | Yes (`2.*`) |
| **SOL Standalone** | `hades.sol_standalone` | Core SOL systems only (demand, solver, substitution, living standard, HUD/UI, and map modes). No economic/food/war balance changes. Never enable alongside the full mod | No |
| **SOL-PP Compatibility Submod** | — | Compatibility layer for **Prosper or Perish (`0.10.0`)**, preserving PP economic authority by default while adapting `silk`, `lumber`, and `victuals` | Yes (`2.*`) |
| **SOL-M&T Compatibility Submod** | — | Compatibility layer for **MEIOU and Taxes (`0.2.13`)**, preserving M&T economic balance and EPBM maintenance accounting | Yes (`2.*`) |
| **SOL-JTG Compatibility Submod** | — | Compatibility layer for **Just Goods (`1.1`)**, taking over all 30 direct-demand goods and expanding substitution and UI to 86 goods | Yes (`2.*`) |

> **Warning on `SOL Standalone`**: Running `SOL Standalone` without the full mod's anti-snowballing balance layer will noticeably accelerate economic snowballing. Unless you specifically want only the demand/substitution/UI core alongside your own balance setup, use the full **Standard of Living** target.

> **EU5 `1.3` Release**: Players still on the default `1.3` branch should use [Standard of Living (v1.3)](https://steamcommunity.com/sharedfiles/filedetails/?id=3698931463) and never enable both `1.3` and `1.4` items together.

## A Short History

- **EU5 1.1 (`SOL 1.1`)**: Shipped with substitute groups and per-estate Engel curves.
- **EU5 1.2–1.3**: Engine changes broke the original interface used by those curves, so SOL ran on pure income-closed purchasing-power demand. Engel curves, cultural/religious preferences, and market-hub scarcity corrections were retired.
- **EU5 1.4 (`beta`)**: Restores **goods substitution** on a country-level architecture, splits **Living Standard** from **Purchasing Power**, replaces the legacy situation screen with the **four-section left-panel bar** and **four map modes**, adds **direct location wealth** and **capacity-weighted trade income**, tunes **food-prosperity feedback**, integrates **Construction Manager 2.2.21** and **Great Projects** in the location window, and eliminates load-time multiplayer OOS triggers.

## Acknowledgements

SOL builds substantially on the foundations and ideas of two now-discontinued EU5 mods:

- [SoL Based Pop Demands](https://steamcommunity.com/sharedfiles/filedetails/?id=3618308174) by **1onepower**
- [Anti Snowballing](https://steamcommunity.com/sharedfiles/filedetails/?id=3644897537) by **Ethereal**

## Community & Links

- **Wiki Home**: [Home](Home)
- **Changelog**: [Release History](Changelog-en)
- **Steam Compatibility Submod Collection**: [Workshop Collection](https://steamcommunity.com/workshop/filedetails/?id=3769554515)
- **Discord**: [Join the SOL Discord](https://discord.gg/Yy87G2hBHz)
- **QQ Group**: `1070041687`
- **Bilibili Video Guide (Chinese)**: [BV17uDKBuEXX](https://www.bilibili.com/video/BV17uDKBuEXX/)
