# Round 5 diagnostic: beta legacy-goods display chain

> **Round 5 feedback (2026-11-17):** the user reports no stutter. Current [round 6](../engel_full_ui_legacy_goods_combination_20261117/README.md) restores complete Engel while preserving this legacy-goods simplification. Do not run this round-5 restore to restore Engel: it would undo the simplification. Use the round-6 comparison instructions.

The user reports the fourth build still stutters with both Engel tooltip levels absent. This round keeps that absence and changes only the old goods UI's newly added binding work. Every existing goods cell, seven-tier arrow, layout, icon, combined-multiplier hover, status and price explanation stays. Arrows temporarily read beta's combined getter with status-only readiness; E/B and T/E decomposition hover and per-good components-ready guards are removed. The one resident HUD goods-area global components-ready guard is also removed. The six cached slots and their backend T/E selection are unchanged. This is an explicit temporary display-semantics change, not beta economics.

All backend effects, scripted values, statistics, sorting, caches, unused component localization/getters, native resolution candidate, JTG readiness repair and subsistence 0.9 remain unchanged. Both local/country Engel definitions/attachments stay absent. No permanent product switch or runtime hidden gate is introduced; do not release this diagnostic.

`verification.json` compares every generated repeated cell to actual beta output: seven-arrow cells have 21 direct ScriptValue references, cell/arrow counts are unchanged, all other GUI content is unchanged outside the allowed cell and single HUD-ready replacement. Only two sources and thirteen GUI files change. All other src and economic Python hashes are unchanged. The one preview is an offline established fixture, not a performance measurement.

Rebuild/deploy the base and compatibility packages actually used, fully exit/restart, and compare the same save/mods/speed/political map with round 4. This isolates the old goods display additions, not backend computation or the unresolved native resolution-preview candidate. If it improves, repeat restored-vs-isolated before attributing cause; if not, this display-chain removal did not eliminate the symptom.

## Restore round 4

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_legacy_goods_ui_isolation_20261117/restore.py' --check
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' 'C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project/docs/analysis/engel_legacy_goods_ui_isolation_20261117/restore.py' --apply
```

The fifteen-file after-hash guard refuses to overwrite later edits. Restore returns to round 4 (newer goods display bindings, both Engel tooltip levels absent). For full UI, then follow round 4, round 3 and round 2 restores in that order. The round-5 before hashes match the round-4 after state. Rebuild/deploy and fully restart after restoration. The agent did not commit, deploy or launch the game.
