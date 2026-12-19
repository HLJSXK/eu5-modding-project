# SOL GUI Modding Guide

> Read the shared guide mounted in `.eu5-base` before any GUI work:
> [`EU5 GUI Modding Guide (Shared)`](../../.eu5-base/docs/guides/EU5_GUI_Modding_Guide.md).
>
> SOL-specific screenshots, scenarios, runtime findings, and design decisions are kept in
> [`EU5_GUI_SOL_Notes.md`](EU5_GUI_SOL_Notes.md). The compatibility renderer entry point remains
> `ai_gui_assessment/renderer/run.py`; it delegates parsing/layout/rendering to the shared renderer
> while retaining the SOL scenario presets.

### Obsession outcome medallions (source and offline layout, 2026-12-18)

Use the guarded player country for both native descriptions. The Swiss event trigger displayed by `laws_and_policies_l_english.yml:2189` includes a conditional branch in `flavor_swi.txt:607–611`. Vanilla `government_conversions.txt:114–133` puts a localized check in the branch limit. The requirements widget consumes the resulting text context (`main_menu_cooltip_types.gui:2147–2150`). Put the effect string in a separate text block as in `western_schism.gui:455–458`.

Vanilla previews can remove a specific modifier (`subject_interaction_events.txt:489–490`) or branch on a limit (`guelphs_and_ghibellines.txt:598–606`). For hypothetical outcomes, show the shared permanent modifier and describe cleanup once. See the [read-only contract and offline test boundary](../knowledge/risk_cards/sol_gui_script_oos.md#outcome-medallion-tooltips-2026-12-18).
