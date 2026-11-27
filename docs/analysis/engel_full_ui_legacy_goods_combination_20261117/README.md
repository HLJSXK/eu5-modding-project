# Round 6: full Engel UI plus simplified legacy goods UI

> **Subsequent user outcome (2026-11-17):** after this verified restoration, the user reports R6 stutters again. Original source/hash/layout validation below remains historical evidence, not a native performance pass. See the [latest session handoff](../../knowledge/SOL_Engel_Performance_Handoff_20261117.md) for the current unresolved state.

The user reports round 5 no longer stutters with all Engel tooltips absent and the old goods display chain simplified. Current round 6 restores complete local and country Engel, including country goods lists, while retaining the exact fifth-round sol_goods_ui and HUD status-only source bytes. This tests the combination; it does not establish a unique cause or a particular binding's native cost.

Only the two Engel generator sources were restored from the verified full-UI snapshot, then GUI outputs were regenerated against the current simplified legacy goods module. No old GUI ZIP was copied over the combination and no round-5 restore was applied. Old goods arrows still show beta combined T/B, while backend six-slot selection remains T/E. All backend calculations, caches, E/B/T/E statistics, sorting, JTG readiness and subsistence 0.9 are unchanged; metadata was not stamped.

`verification.json` confirms six local and six country types per package, 24/42 attachments, country cached-goods datamodels restored, old seven-arrow cells still identical to beta with 21 direct ScriptValue references and no active old components/decomposition refs. Only two sources and fifteen GUI outputs change. The two legacy UI sources and all backend/non-GUI hashes are preserved. The preview pair uses executed offline cache fixtures, not native performance measurements.

Rebuild and deploy the actual base and compatibility packages, fully exit/restart the game, and compare the same save/mods/speed/political map with round 5. Confirm both local Engel and country goods detail reappear. Do not treat the combination as a confirmed performance result until tested; the agent did not deploy, launch, commit or push.

## Return to round 5 without undoing its simplification

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_full_ui_legacy_goods_combination_20261117/restore.py' --check
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_full_ui_legacy_goods_combination_20261117/restore.py' --apply
```

The seventeen-file after-hash guard refuses to overwrite later edits. It restores round 5: no Engel tooltips, beta-style legacy goods UI retained. Do not use the older round-5 restore unless intentionally undoing the legacy simplification; do not chain old restores or copy old GUI ZIPs over this mixed combination. Rebuild/deploy and fully restart after returning to the comparison state.
