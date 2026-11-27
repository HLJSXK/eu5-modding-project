# Round 2 diagnostic: country Engel without goods detail

> **Round 2 result (2026-11-17):** the user still observed stutter without country goods detail. The current [round 3](../engel_country_tooltip_isolation_20261117/README.md) removes the remaining country Engel UI as well. Restore round 3 first before using this round 2 restore to return to the full UI. This does not prove zero goods-UI cost.

Round 1 removed location Engel tooltips and the user still observed stutter. This does not prove those tooltips have zero cost; removing them did not eliminate the reported symptom. Round 1 has now been restored byte-for-byte. This temporary round 2 removes only the country Engel goods-detail subtree, including its datamodel, rows, bars, shares and amounts. Country title, pie, three category budgets and total remain. Complete location Engel, outer location PP/funds, all country HUD callers, backend goods statistics, sorting, display caches and economy remain enabled.

Rebuild and deploy the base target and compatibility package(s) actually used, then fully exit and restart the game. A hot reload or save reload does not provide a clean loaded-widget boundary. Use the same save, mods, speed, ordinary political map and camera interaction as before. The agent did not deploy or start the game. Do not publish this temporary diagnostic state.

`verification.json` checks that only one generator source and four Engel GUI files change from the restored full-UI baseline; local definitions/attachments are restored, and country non-goods content is byte-identical. All other src and Python-source hashes are unchanged. Existing regular goods-list product tests were not changed to hide the intentional diagnostic omission.

## Restore full country goods UI

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_country_goods_isolation_20261117/restore.py' --check
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_country_goods_isolation_20261117/restore.py' --apply
```

The restore checks the five after hashes and refuses to overwrite later edits. It restores only this round's source and four GUI outputs from before.zip. It does not undo cache code, local restoration, economy or unrelated dirty work. Rebuild/deploy and fully restart after restoration before comparing.

If stutter remains, omitting this country goods UI did not eliminate it; backend goods computation/sorting and other UI paths were intentionally not removed. If it improves, repeat the restored-vs-isolated comparison before attributing the change to a particular binding or widget. Beta `6e8897f3` without Engel being smooth is the user's baseline observation, not proof of this module's mechanism.
