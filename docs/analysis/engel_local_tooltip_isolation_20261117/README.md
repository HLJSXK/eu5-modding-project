# Temporary diagnostic: no location Engel tooltip

> **Round 1 result (2026-11-17):** the user still observed stutter without local Engel. Round 1 has been restored exactly. The current round 2 is [country goods-detail UI isolation](../engel_country_goods_isolation_20261117/README.md); do not use this round 1 restore script to restore round 2. The result does not prove zero local-tooltip cost.

This is an isolation build, not a product removal or a confirmed stutter fix. Rebuild and deploy the base target and compatibility package(s) actually used for this test, then fully exit and restart the game. A hot reload or save reload is not an adequate isolation boundary because old loaded files or tooltip instances may remain. The agent does not build/deploy/launch the game automatically. The outer location purchasing-power/funds tooltip, country Engel/HUD, economics, display caches and goods sorting remain unchanged. Only local Engel attachments and local type definitions are absent; no visible=no gate is used. Do not publish this diagnostic state.

Baseline: local beta `6e8897f3a409c2bf64fb73839f26b1fcc6d85a14`; current HEAD `a5760570ca0ed1bc24b4a86c6b8cf0bde2f6fa8d` plus preserved dirty work. The user reports beta without Engel does not stutter and the current build still does. Physical source definitions and attachment counts are not runtime instance counts.

`verification.json` checks that only the eight intended GUI outputs changed; all other src hashes and other Python-source hashes stay equal. Outer local PP differs only by removed tooltipwidget descriptions. Country types/content and 42 country attachments remain unchanged. `diagnostic.patch` and `inverse.patch` record the exact two-source/eight-output change. The regular product tests are not rewritten to pretend local tooltips were permanently removed.

## Restore

Run from any directory with the EU5 interpreter (check is read-only):

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_local_tooltip_isolation_20261117/restore.py' --check
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_local_tooltip_isolation_20261117/restore.py' --apply
```

Restoration checks all ten after hashes first and refuses to overwrite later edits. It restores only the diagnostic bytes from before.zip; it does not reset the worktree or revert display caches, knowledge conclusions or other dirty work. Rebuild after restoration to compare with local Engel enabled again.

## Interpret the test

After the full restart, use the same save, enabled mods, ordinary political map, game speed and camera interaction as the prior version. Confirm location Engel sub-tooltips are absent while outer local PP and country Engel still work. If stutter remains, this display module is not sufficient to explain it in that test; other Engel economics/cache/country UI paths are still present. If it improves, repeat the restored-vs-isolated comparison before attributing the effect; this alone does not identify one binding or prove a universal tooltip frequency.
