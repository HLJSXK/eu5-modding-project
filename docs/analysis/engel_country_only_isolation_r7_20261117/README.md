# Round 7: remove country Engel only; keep local Engel and R5 legacy simplification

Current temporary diagnostic, authorized 2026-11-17. Native result pending. No deployment, game launch, commit or push performed by the agent.

Baseline is the exact current R6 full Engel + R5 beta-style legacy goods combination. R6 user feedback was stutter; R5 was reported smooth. This round removes all 42 country Engel attachments and 24 country tooltip definitions (including 24 country goods datamodels) across shipped GUI packages. It preserves 24 local attachments, 24 local definitions byte for byte, outer country purchasing-power/HUD rows, native Estate tooltips, six legacy HUD goods slots, and R5 combined T/B status-only display. Backend slot selection remains T/E.

Only two generator sources and eleven generated GUI files differ. All other existing src/scripts files match baseline SHA256, including economics, caches, sorting, JTG readiness helpers, R5 legacy sources and subsistence configuration. See verification.json, baseline_hashes.json and diagnostic.patch. This is a deliberate reduced-content diagnostic, not a numerical repair or a measured performance fix. No unique binding or common-ready-check cause is established. A same-control-count fixed-sample test remains a separate unimplemented proposal.

## Restore exactly to pre-round R6

Use the direct EU5 interpreter with UTF-8:

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' docs/analysis/engel_country_only_isolation_r7_20261117/restore.py --check
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' docs/analysis/engel_country_only_isolation_r7_20261117/restore.py --apply
```

The new restore checks all fifteen affected file after hashes (thirteen source/GUI and two current-state documents) before any writes, validates archived before bytes and refuses later edits. It restores R6 complete country Engel while preserving R5 legacy simplification and unrelated dirty files. before.zip contains the exact seventeen R6 GUI/source snapshot entries and two pre-R7 current-state document snapshots; the thirteen changed code entries plus both current-state documents are restored. Never chain old restore scripts. Rebuild/deploy and fully restart only when requested by the user.

## Validation boundary

Generator --check outputs, validation output and differential assertions are recorded alongside this file. Product tests requiring country Engel presence are intentionally not rewritten. Local definitions and attachments are byte-identical; no new rendered-state or native hover/performance acceptance is claimed. User testing should confirm full local Engel, absence of country Engel and retained outer country purchasing power, using the same save/mods/speed/map as R6.
