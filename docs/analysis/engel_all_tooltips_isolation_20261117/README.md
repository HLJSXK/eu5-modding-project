# Round 4 diagnostic: no local or country Engel tooltip

> **Round 4 result (2026-11-17):** stutter remained with both Engel tooltip levels absent. Current [round 5](../engel_legacy_goods_ui_isolation_20261117/README.md) retains that absence and isolates the newly added legacy-goods guards/decomposition display. Restore round 5 before using this round-4 restore.

The user still reported stutter after round 1 (local Engel omitted), round 2 (country goods detail omitted), and round 3 (all country Engel omitted). Current round 4 keeps country Engel disconnected and also disconnects local Engel. It retains outer location/country PP and funds, native estate tooltips, all economic calculations, goods statistics/sorting, display caches, JTG ready helpers and subsistence 0.9. The four Engel type files are written as comments only, overwriting their normal paths rather than leaving old definitions on disk. No visible=no or empty tooltip is used. This is temporary isolation, not a product deletion or root-cause finding.

Rebuild and deploy the base target and compatibility package(s) actually used, then fully exit/restart the game. Use the same save, mods, speed and ordinary political map. Hot reload/save reload does not provide a clean loaded-tooltip boundary. The agent did not deploy or launch the game; do not publish this diagnostic.

`verification.json` checks all local/country Engel refs/types/attachments are zero, comment-only GUI parses to zero declarations, and outer PP differs only by removed local tooltipwidget descriptions. Only two source files and eight GUI outputs change; every other src and Python-source hash stays equal. Regular product tests were not edited for the temporary omission.

## Restore this round to round 3

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_all_tooltips_isolation_20261117/restore.py' --check
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_all_tooltips_isolation_20261117/restore.py' --apply
```

The ten-file after-hash guard refuses to overwrite later edits. This restores round 3: local Engel present, country Engel absent. To restore the full UI, apply round 4 restore first, then round 3 restore, then round 2 restore. The snapshot chain matches:

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_country_tooltip_isolation_20261117/restore.py' --apply
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_country_goods_isolation_20261117/restore.py' --apply
```

Rebuild/deploy and fully restart after restoration. If stutter remains, removing both Engel UI levels did not eliminate it; all backends and outer PP were intentionally retained. If it improves, repeat the restored-vs-isolated comparison before attributing cost. Prior unsuccessful removals do not prove zero cost, and the smooth beta baseline remains a user comparison.
