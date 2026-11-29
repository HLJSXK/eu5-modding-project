# R8: both Engel levels absent; return to effective R5 UI

User reports R7 still stutters. R8 removes the remaining 24 local attachments and 24 local types; country remains absent. All Engel attachments/types/goods datamodels are zero. Outer location/country purchasing power, native Estate tooltips, R5 combined T/B status-only goods display and six slots are preserved. Backend selection remains T/E; all economics, caches, sorting, JTG helpers and subsistence configuration are unchanged. No deployment/game launch/commit/push performed. Native R8 test pending; retain original R5 smooth feedback without concluding the earlier test was mistaken.

R6 before.zip holds the real R5 snapshot: all 15 GUI hashes match exactly. Every entry in the original R5 restore_manifest also matches its after hash, including legacy sources and map tooltips. gen_sol_ls_gui text matches R5 after newline normalization. sol_engel_ui uses the identical unconditional R5 early return; it retains the complete R6 unreachable implementation instead of copying old R2/R3 dead-code omissions. Source bytes are therefore not all identical, but effective generated output is. Tier assets and all other existing src/scripts files are byte-identical to pre-round R7.

Only two sources and eight GUI outputs changed from R7. verification.json and diagnostic.patch record checks and comparisons. Existing product tests requiring Engel types are not rewritten; targeted difference assertions and generator checks validate this temporary state.

## Guarded restoration

Use EU5 Python with UTF-8 to run this directory's restore.py --check, then --apply only when authorized. It verifies all twelve affected after hashes and every archived before hash before any writes, then restores ten source/GUI files plus both current-state documents to exact pre-round R7. Unrelated dirty work is preserved. before.zip also includes unchanged snapshot entries; they are not restored. Never run or chain an older restore. Rebuild/deploy/restart only on user instruction.
