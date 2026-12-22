# SOL / Construction Manager / Glorp UI Compatibility Check

Audited offline on 2026-12-22 against EU5 1.4.10, Construction Manager
2.2.21 (`3736668860`) and CMF 2.5.0 (`3692202776`).

## Which file wins

EU5 takes one complete `in_game/gui/location_window.gui`. Load CMF before
CM and SOL after CM. If Glorp UI is enabled, place it before CM and SOL.
Glorp's older location window lacks the current CM automation controls.
The independent `SOL_lshud_glorp_compat.gui` still shifts Glorp's top-left
statistics bar and toggle down 36 px. Neither Glorp nor CM is a new SOL dependency.

| Target | Window source | SOL integration |
|---|---|---|
| Stable and JTG | CM through `sync_location_window.py` | JTG inherits stable without another override |
| Standalone | Same CM generator | Also replaces the income readout with `local_sol_total_income` |
| PP | PP | Uses the main `pp_location_card` |
| M&T | M&T | Keeps its own migration and local income |

All four owners place the 82×30 button before population and dock the 520 px
detail panel at the root. Great Projects supplies its own scene button and
panel. Six queue actions close both panels before opening the queue.

## Definitions and actions

CM's two cards remain inline. The historical Glorp split has no same-path
file to shadow in either upstream. The separate `vanilla/cmfg_location_window_vanilla_types.gui`
still shadows Glorp's incomplete copy. The generator takes 14 types and 16
templates from vanilla and uses the registered `TooltipStringPairList` spelling.
See [the GUI notes](../guides/EU5_GUI_SOL_Notes.md#construction-manager-2221-2026-12-22).

Stable and standalone each preserve all seven CM 2.2.21 `.Execute` calls in
source order. Four `cm_set_auto_expand_*` actions handle Alt-click toggles.
Three `cm_check_for_auto_expand_when_upgrading_building` callbacks carry the
auto-expand setting to the new building tier. The regression test compares
every call with CM and checks that each callback immediately follows its
normal, Ctrl-click or Shift-click upgrade action. SOL adds no `.Execute` calls.

## Offline evidence

`test_sol_location_window.py` resolves relative paths before registering
declarations in layer order. The test normalizes CMF's `types = CMMGenericTypes`
header in memory for the parser. Both SOL editions pass both combinations.

| Layers | Result |
|---|---|
| Vanilla + SOL | All vanilla references resolve. The food and RGO widgets, building badge and zoom button have no provider and occupy no space in the Expander. |
| Vanilla + CMF + CM + SOL | All four CM widgets expand. CMF restores the two production-view types used by the location window. Both cards come from SOL's CM-derived file. |

Without GP the two GP widgets are absent and the Expander logs six missing
`tv_location_wonders_close_on_queue` uses. No other template is missing.
The renderer does not execute scripted GUIs. Native click behavior and log
noise without CM remain unverified.

The [offline preview](../../tmp/cm_location_window_20261222/01_cm_location_window_verify.png)
uses sample Vienna data and the Chinese roads label. The city scene is a
placeholder. The panel starts at (570, 85). The two 18 px RGO controls have
a 3 px gap and clear the sampled text. The SOL button has 1 px on each side.

## Historical error log classification (2026-10-06)

The October `docs/error_log/error.log` contained both real 1.4/API problems and
expected optional-definition failures. The distinction is based on the
enabled-mod combination, not on the presence of a `cm_` prefix alone.

| Log entries | Classification | Meaning |
|---|---|---|
| `SOL_lshud_glorp_compat.gui:54` / property widgets must specify exactly one widget | SOL-owned copied Glorp tooltip error; source corrected, native hover pending | Glorp referenced legislative_efficiency_tooltip, which current vanilla comments out. The generator restores its still-valid modifier/localization content under a SOL-owned name and rewrites the copied reference. Composition tests now inspect this tooltip and the missing-template warning. |
| Metadata parse error for `src/sol_standalone/.metadata/metadata.json` | Real error | Standalone metadata is missing the required `relationships` member. |
| `OnMouseEnterBuildRoadButton`, `OnMouseLeaveBuildRoadButton` callbacks | Real error | Legacy Glorp/1.3 callbacks are not present in the verified 1.4 API. |
| `ShowRoadbuilder` | Real error in the logged deployment | 1.4 uses `ShowRoadBuilder`; the current generator migrates this, so this line indicates an old deployed window or stale log and must be rechecked after deployment. |
| `GetArmyLevyPercentage`, `GetNavyLevyPercentage` | Real error | The current 1.4 API exposes the `...ForCountry(Arg0)` forms; old getter calls remain in the affected GUI snapshot. |
| Glorp UI and Construction Manager location-window controls | Included in the vendored Glorp-based source | Stable and standalone preserve the Glorp UI 1.4 layout, including its integrated Construction Manager call sites. |
| `use_global_input_instance` | Historical Glorp compatibility issue | The stable window no longer copies Glorp's zoom-button type or its extracted shared types. The separate HUD compatibility shim only applies when Glorp UI is loaded. |
| `PERFORM_global_living_standard_recalculate_ACTION` | Message registration migrated for 1.4.3; native registration still needs runtime retest | Older builds required gui/messagetypes.txt; EU5 1.4.3 reads the messagetypes/ directory. gen_sol_messages.py now emits only SOL's type in main_menu/gui/messagetypes/SOL_messages.txt for stable/standalone, with no vanilla copy. Compatibility submods inherit this registration. |
