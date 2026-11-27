# Round 3 diagnostic: no country Engel tooltip

> **Round 3 result (2026-11-17):** stutter remained without country Engel. Current [round 4](../engel_all_tooltips_isolation_20261117/README.md) also omits local Engel. Restore round 4 first before using this round 3 restore. This does not prove zero country-tooltip cost.

Round 1 removed local Engel and stutter remained; local was restored. Round 2 removed country goods detail and stutter remained. Current round 3 removes all country Engel tooltip attachments and type definitions. It retains complete local Engel, the outer country/location purchasing-power and funds UI, native estate tooltips, and all economics, goods statistics, sorting, display caches, JTG readiness repair and subsistence 0.9. This is temporary UI isolation, not a product removal or a root-cause conclusion.

Rebuild and deploy the base target and compatibility package(s) actually used, then fully exit/restart the game. Compare the same save, mods, speed and ordinary political map. Do not use hot reload/save reload as a clean widget boundary. The agent did not deploy or launch the game. Do not publish this diagnostic state.

`verification.json` confirms country references/types/attachments are zero, all local type bodies and 24 local attachments are preserved, and the seven outer PP callers differ only by the 42 removed country tooltipwidget descriptions. Only two generator sources and eleven GUI files change. Every other src and Python-source hash stays equal. Normal product tests were not edited to accept temporary missing country content.

## Restore this round to round 2

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_country_tooltip_isolation_20261117/restore.py' --check
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_country_tooltip_isolation_20261117/restore.py' --apply
```

The thirteen-file after-hash guard refuses to overwrite later changes. This returns to round 2: complete local Engel plus the country pie/budgets/total, with country goods detail still absent. It does not reset unrelated dirty work or economic/cache code.

## Restore the full UI

First restore round 3 as above, then run the round 2 restore (the snapshot hashes match that chain):

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_country_goods_isolation_20261117/restore.py' --apply
```

Then rebuild/deploy actual targets and fully restart before retesting. If stutter remains in round 3, removal of country Engel UI did not eliminate it; backend calculations and other UI remain intentionally enabled. If it improves, repeat a restored-vs-isolated comparison before attributing a cause. The user's smooth non-Engel beta baseline is `6e8897f3`; neither unsuccessful removal proves zero cost in the removed module.
