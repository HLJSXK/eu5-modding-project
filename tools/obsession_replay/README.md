# Obsession replay

Run these commands from the workspace root with the EU5 Python environment active.

```powershell
python -m tools.obsession_replay.extract_trace --workers 6
python -m tools.obsession_replay.engine --ruleset legacy_0761c49e --pin-origin --compare-truth tmp/obsession_replay/ground_truth_0761c49e.json.gz
python -m tools.obsession_replay.engine --ruleset current --pin-origin --compare-truth tmp/obsession_replay/ground_truth_0761c49e.json.gz
python -m tools.obsession_replay.export_previewer tmp/obsession_replay/current-1.json.gz
pytest -p no:cacheprovider --basetemp tmp/pytest_replay tools/obsession_replay/test_replay.py
```

The extractor reads the 47 plaintext saves and the installed game's full-resolution map. Use `--game` for a different install and `--archive` for a different save folder. The trace and truth contain dates in Previewer format and months on the saved `sol_obs_month` clock. Trade records preserve both saved `size` and `capacity`. Positive `production_supplied.RawMaterials` or `Buildings` identifies local market production. Imported goods and stockpiles contribute to supply but do not mark a production source.

The replay uses positive `trade_manager.database` `size` from completed trades as `every_export`'s `trade_capacity` in the export hazard. The saved integer `capacity` is a merchant bucket retained in the trace for diagnostics. In the 1342 save, trade 234881025 has `capacity=10`, `size=1.44516` and `cached=1.44515`. The pinned-origin seed 1 backtest against the real `0761c49e` run supports this mapping. World hot20 MAE fell from 419.7 to 111.7 for tea (73.4%) and from 484.9 to 275.9 for coffee (43.1%).

The replay accepts `--seeds 1,2,3` for multiple runs. `--direct-rate` overrides the direct export hazard rate for every good. `--pin-origin` uses the recorded origin pair from the trace. The legacy ruleset keeps the 0.10 direct rate, 0.015 general-cargo spillover capped at 3 capacity, 1.6 heat, and 0.35 pending receipt. Coffee production worldwide qualifies once the Yemen origin starts or completes. `--spill-rate` and `--spill-cap` apply to legacy runs. Legacy also keeps Christian Coffee affinity at 0.8, the wine background for both drinks, additive stance rows, 1% monthly stance decay, the hot-location drift gate, the wave latch for threshold settlement, and the retained rejected incumbent.

Current uses the following parameters for same-good export contacts.

| Good | Quarterly rate | Center heat per hit | Pending receipt per hit |
| --- | ---: | ---: | ---: |
| Coffee | 0.035 | 1.0 | 0.25 |
| Tea | 0.060 | 1.5 | 0.75 |
| Tobacco | 0.75 | 5.0 | 2.0 |

Coffee export sources qualify through market contact of at least 20, a market center owner with Coffee Obsession, or current Coffee production after the Yemen origin starts. The completion flag requires an actual origin and preserves the production source after the origin location is cleared. Christian Coffee affinity is 0.75, and the wine background applies to Tea alone. Before 1600, Tea export contact is blocked at centers in Western Europe, Eastern Europe, and the Middle East. A market crossing heat 60 on a non-cooling pass gives owned cold locations below full fatigue a 0.05 pulse.

Tea applies fallback pulses after quarterly exports in the Low Countries in 1600–1639 and in Great Britain in 1645–1684. Each pulse adds 1.2 local heat and a 2.0 market receipt. A location reaching heat 20 permanently disables the fallback for its region. Archived traces without a coastal column use the shared reference map's port definitions for the random coastal fallback. Incumbency requires Obsession, a tea origin without Rejection, or an active unsettled drink whose rival has no Obsession. Heat-based acquisition excludes Tradition and Rejection. A newly obsessed drink taking over from a non-obsessed rival without tea-origin protection recovers full capacity before the fatigue check.

The current `B2_split_k12` calibration multiplies the monthly domestic spread (`0.12 × heat-20 share + 0.06 × heat-45 share`) by the sum of the attitude rows. Base attitude contributes +0.25, Promote +2.6, Ignore 0, and Restrict −2.8. Each good applies three months of drift on its quarterly update.

The current AI restricts below 15, promotes above 80, and ignores scores from 15 through 80. Historical bias is clamped to [−35, +45] before adding the roll and societal values. Core tags take precedence over the fallback for each good.

| Good | Core tag bonus | Fallback bonus | Penalties |
| --- | ---: | --- | --- |
| Coffee | +40 | +15 for a listed culture group | −25 for PAP or Tea incumbency |
| Tea | +45 | +35 for a listed culture group | −20 for Coffee incumbency or capital wine background |
| Tobacco | +40 | +20 for a listed culture group or owned Tobacco production | −10 for a restriction tag or group and −10 for Muslim religion group |

The archived `legacy_0761c49e` ruleset restricts below 35 and promotes above 65, with the original historical biases and a [−35, +35] clamp.

The backtest reports per-date errors for world and subcontinent counts, pivot errors, and major-tag outcome agreement. It preserves the distinction between unresolved and Tradition.

Decade saves supply exogenous world inputs, held between frames. The first saved world and its startup origin and fatigue stamps cover the 1337–1342 warm-up. Between saves the replay cannot reconstruct the native trade network, economic feedback, random stream, scheduler phases or iterator order. Tobacco's `add_temporary_demand` changes the live EU5 economy and can prompt AI trade. Frozen trade traces cannot synthesize that response, so the replay omits the Tobacco bootstrap. Exact native neighbor order has no in-game probe here. Generic and legacy events are human-only, so the observer replay skips them. Historical DHEs can shift stance, policy and the economy, and are omitted. The replay tests compare the ODE and current stance arithmetic to the shipped script and verify the requested legacy behavior separately.

The Previewer exporter checks carrier geometry, dates and hashes. If access to carrier files in `data` is restricted, pass `--carrier-assets` pointing to an identical checksummed build, such as the Previewer's `dist/data`. The output run uses the carrier's atlas, detail and trajectories, with simulated Fashion heat, outcomes and world summaries in the map and summary assets.
