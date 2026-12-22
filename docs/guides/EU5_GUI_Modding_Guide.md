# SOL GUI Modding Guide

> Read the shared guide mounted in `.eu5-base` before any GUI work:
> [`EU5 GUI Modding Guide (Shared)`](../../.eu5-base/docs/guides/EU5_GUI_Modding_Guide.md).
>
> SOL-specific screenshots, scenarios, runtime findings, and design decisions are kept in
> [`EU5_GUI_SOL_Notes.md`](EU5_GUI_SOL_Notes.md). The compatibility renderer entry point remains
> `ai_gui_assessment/renderer/run.py`; it delegates parsing/layout/rendering to the shared renderer
> while retaining the SOL scenario presets.

### Auto-sized boxes (native dumps and vanilla source, 2026-12-22)

**User runtime log and offline layer comparison, 2026-12-22.** Leave the location
container unsized. Put `set_parent_size_to_minimum` on its inner widget's content
`vbox`. Use neutral background layers on the panel. Empty tint overrides passed
offline expansion even when the game reported missing `ExtraTooltipInfo`.

Check descendants for percentage sizes after expanding templates, including
`ignore_layout = yes`. See the [location panel crash evidence and frame layout](EU5_GUI_SOL_Notes.md#location-panel-startup-stack-overflow-2026-12-22).

### Substitution grid (source and offline layout, 2026-12-22)

Vanilla `main_menu/gui/shared/font_icons.gui` lines 2–4, 947–952 and 2084–2140 give each arrow and the equal sign a 16-unit square at fontsize 16. L1 tooltips and the detail panel use size 16 arrows. [L2 cards](EU5_GUI_SOL_Notes.md#read-only-formula-hovers-2026-12-21) use size 14 for the complete multiplier. The quiet equal sign uses size 12 and alpha 0.28. The two backgrounds use `colors.gui` lines 17 and 27. The offline renderer's `RichText.draw` applies alpha to text glyphs but skips inline images. For an icon-only textbox, composite the transparent icon layer with its inherited alpha once.

Offline measurements on 2026-12-22 put the four-column HUD preview at 544×553 including 12 px margins. The widget itself is 520×529. Tooltips and the detail panel share a 500 px grid with 122×59 cards and 4 px gaps. Wrap after six cells, adding 37 px per extra line. Match the tallest card in each row. Only JTG needs a scrollbar with 16 px of clearance. See the [frontend contract](../knowledge/risk_cards/sol_engel_frontend.md).

### Ranking columns (user screenshot report and offline stress test, 2026-12-20)

The outer best-country slot must survive a missing leader. Its 176 px include a 22 px flag, 82 px name, 66 px amount and two 3 px gaps. Disable text autoresizing on both fields. Vanilla `loading_screen/gui/textformatting.gui:633–639` supplies the size 8 minimum and automatic default. Expand the small heading rows and the ellipsis row across their table, as a trailing spacer alone cannot make the row fill its parent. See `in_game/gui/ui_library.gui:379–382` and `test_rank_stress_fixed_columns`. Verify native results separately.

### Vanilla situation panel (source and offline layout, 2026-12-20)

Coffee, tea and tobacco inherit `in_game/gui/panels/situation/common.gui` in both packages. Vanilla supplies the image slot at line 117, the outcome template at 272–273 and 386, the main content at 276 and actions at 350. Keep the six panel overrides in the individual files. Run `ai_gui_assessment/renderer/run.py situation tea` with the project interpreter, substituting `coffee` or `tobacco` as needed. At 100% scale the three 570×950 previews matched the old overlay pixel for pixel with the outcome list both collapsed and expanded. Offline samples cannot establish native click handling.

### Obsession outcome medallions (source and offline layout, 2026-12-18)

Use the guarded player country for both native descriptions. The Swiss event trigger displayed by `laws_and_policies_l_english.yml:2189` includes a conditional branch in `flavor_swi.txt:607–611`. Vanilla `government_conversions.txt:114–133` puts a localized check in the branch limit. The requirements widget consumes the resulting text context (`main_menu_cooltip_types.gui:2147–2150`). Put the effect string in a separate text block as in `western_schism.gui:455–458`.

Vanilla previews can remove a specific modifier (`subject_interaction_events.txt:489–490`) or branch on a limit (`guelphs_and_ghibellines.txt:598–606`). For hypothetical outcomes, show the shared permanent modifier and describe cleanup once. See the [read-only contract and offline test boundary](../knowledge/risk_cards/sol_gui_script_oos.md#outcome-medallion-tooltips-2026-12-18).

### Location action footer (source and offline rendering, 2026-12-20)

In `main_menu/gui/shared/main_menu_cooltip_types.gui` lines 1734–1769 the native
contextual tooltip checks `ExtraTooltipInfo.HasUIAction` and passes its action
to `TooltipUIActionBlock`. The single-click branch uses `UIAction.GetLeftClickName`
and the native mouse graphic. Keep the dynamic title in the button's
`action_tooltip`. See [SOL location details](EU5_GUI_SOL_Notes.md#location-detail-layout-2026-12-20).
