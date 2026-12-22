# CMF Settings & FAQ

> 🌐 **Language / 语言**: **English** · [简体中文](CMF-and-FAQ-zh)

All settings in **Standard of Living** (except `SOL Standalone`, which runs with fixed defaults and does not require CMF) are exposed in-game via [Community Mod Framework (CMF) 2.x](https://steamcommunity.com/sharedfiles/filedetails/?id=3692202776).

---

## 1. CMF Settings Reference

### Tab 1: `Features`

| Group | Setting | Type & Range | Default | Description |
|---|---|---|---|---|
| **SOL-Pop Demands** | `Enable SOL-Pop Demands?` | Toggle | **ON** | Master switch for SOL demand, living standard, and background calculations. Disabling pauses computation and clears SOL demand/living-standard modifiers |
| **SOL-Pop Demands** | `Enable map coloring?` | Toggle | **ON** | Enables custom coloring on SOL map modes (disabling saves minor UI evaluation cost while calculations continue) |
| **SOL-Pop Demands** | `Enable goods substitution?` | Toggle | **ON** | Adjusts country goods demand by market price across the 20 substitute groups; disabling clears substitution caches |
| **SOL-Economic Balance** | `Enable SOL-Economic Balance?` | Toggle | **ON** | Master switch for trigger-gated economic balance rules (`Base tax efficiency` .. `AI prosperity recovery`) |
| **SOL-Economic Balance** | `Enable SOL Economic Balance with PP?` / `… with M&T?` | Toggle *(compat only)* | **OFF** | Shown only when `SOL-PP` or `SOL-M&T` is loaded; replaces the normal master switch and leaves overhaul balance authoritative until turned ON |
| **SOL-Economic Balance** | `Base tax efficiency` | Slider (`−30%..+30%`, step `1%`) | **`−15%`** | Global baseline tax efficiency adjustment |
| **SOL-Economic Balance** | `Age economic escalation` | Toggle | **ON** | Applies Age 1–6 prosperity, building efficiency, RGO expansion, and city/town upgrade modifiers |
| **SOL-Economic Balance** | `Stabilization cost discount` | Slider (`−20%..0%`, step `1%`) | **`−5%`** | Maximum stability investment discount scaled by cultural tradition |
| **SOL-Economic Balance** | `Diplomatic cost adjustment` | Slider (`−20%..0%`, step `1%`) | **`−5%`** | Diplomatic spending adjustment scaled by used diplomatic capacity |
| **SOL-Economic Balance** | `Difficulty tax nerf` | Toggle | **ON** | Halves vanilla tax bonuses on AI Hard/Very Hard and Player Easy/Very Easy |
| **SOL-Economic Balance** | `GDP-to-development` | Toggle | **ON** | Updates monthly development growth each year based on local potential tax base |
| **SOL-Economic Balance** | `AI prosperity recovery` | Slider (`0%..2.0%`, step `0.1%`) | **`0.5%`** | Grants AI countries devastation recovery (`0%` disables) |
| **SOL-War Acceleration** | `Enable SOL-War Acceleration?` | Toggle | **ON** | Master switch for trigger-gated war exhaustion rules below |
| **SOL-War Acceleration** | `Higher war exhaustion` | Toggle | **ON** | Adds `+0.2` monthly war exhaustion while your capital is occupied during war |
| **SOL-War Acceleration** | `More severe war exhaustion` | Toggle | **ON** | Adds harsher levy, control, stability, legitimacy, and fort-defense penalties per WE plus `+1.6/mo` for total occupation |
| **SOL-War Acceleration** | `Forbid reducing war exhaustion during war` | Toggle | **ON** | Blocks the `Reduce War Exhaustion` cabinet action while at war |

### Tab 2: `Performance`

| Group | Setting | Default | Description |
|---|---|---|---|
| **Calculation Frequency** | `Reduce AI calculation frequency` | **ON** | AI countries run the country-level economic solve **once per year on their anniversary** instead of monthly (the single biggest performance saver; turning OFF restores monthly AI solving) |
| **Country-level Solver** | `Player exact solve` | **ON** | Runs the 4×4 exact country solve for human-controlled countries |
| **Country-level Solver** | `Player approximation solve` | **ON** | Runs the strict no-worsen 209-vertex sweep for human countries when exact solving fails |
| **Country-level Solver** | `AI exact solve` | **ON** | Runs the 4×4 exact country solve for AI-controlled countries |
| **Country-level Solver** | `AI approximation solve` | **ON** | Runs the shared strict no-worsen 209-vertex sweep for AI countries when exact solving fails |

*(If both `exact` and `approx` toggles are OFF for a side, that side skips country-level classification and matrix solving completely and applies raw location coefficients directly.)*

---

## 2. Frequently Asked Questions

**Should I use `Standard of Living` or `SOL Standalone`?**
Use **`Standard of Living`** unless you specifically want to pair SOL's core demand/substitution/UI system with another balance setup. Without the anti-snowballing layer, late-game economies scale noticeably faster. Never enable both together.

**Why does an estate or a whole location class sit at `−100%` purchasing power?**
Either that location genuinely has zero net disposable funds (e.g., high tax + building maintenance exceeding local + trade income), or the country-level solver hit a non-negative boundary optimum (`multiplier = 0`) because an estate's national demand target lies outside the feasible cone. Both are mathematically real outcomes rather than clamping bugs.

**Do Hospitals, Aqueducts, or Theaters make pops buy more goods?**
No. Those buildings modify **Living Standard (`SOL`)**, which affects migration attraction, population growth, and world rankings — **Purchasing Power** alone drives pop commodity demand.

**Why didn't numbers update immediately when I loaded a save or conquered a province?**
By design (to keep multiplayer synchronized and avoid load-time OOS), loading a save reuses persisted caches until the next scheduled pulse. Newly conquered locations without a cached coefficient receive a neutral `0` (`+0%` demand delta) until your next monthly (or AI anniversary) solve.

**Should I turn off `Exact solve` to gain FPS?**
**No!** The 4×4 exact solve costs roughly `0.2%` of a sweep and *saves* running the expensive 209-vertex approximation whenever it succeeds. Keep `Reduce AI calculation frequency` **ON** instead; if you need even lower overhead, disable **both** `AI exact solve` and `AI approximation solve` together so AI runs in raw location-only mode.

**Is SOL safe for multiplayer?**
Yes. Both `stable` and `sol_standalone` mark `multiplayer_synchronized = true`, and legacy GUI load callbacks that caused OOS were removed in November 2026.

**Does SOL work with Glorp UI or Great Projects?**
Load SOL below Glorp UI, Construction Manager and Great Projects when present. SOL uses CM's location window, shifts Glorp's HUD and includes Great Projects' wonder button and panel hooks.

**How do I report a bug or compatibility issue?**
Please post on [Discord](https://discord.gg/Yy87G2hBHz), QQ group **`1070041687`**, or Steam Workshop comments and include:
- EU5 version and SOL `YYMMDD` release version
- Whether it is a new campaign or loaded from an older save
- Country and in-game year
- Active mod list, load order, and any changed CMF settings
- Screenshots and `error.log` if available
