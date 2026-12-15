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

The replay accepts `--seeds 1,2,3` for multiple runs and `--direct-rate` for calibration. `--pin-origin` uses the recorded origin pair from the trace. The legacy ruleset keeps the 0.10 direct rate, 0.015 general-cargo spillover capped at 3 capacity, 1.6 heat, and 0.35 pending receipt. Coffee production worldwide qualifies once the Yemen origin starts or completes. `--spill-rate` and `--spill-cap` apply to legacy runs. Legacy also keeps the additive stance rows, 1% monthly stance decay, hot-location drift gate, wave latch for threshold settlement, and retained rejected incumbent.

Current uses a 0.05 rate for same-good exports, 1.0 heat, and 0.25 pending receipt. Coffee export sources need market contact of at least 20, a market center owned by a country with Coffee Obsession, or the active Yemen origin in the market. The completion flag requires an actual origin. Tea applies fallback pulses after quarterly exports in the Low Countries in 1600–1639 and in Great Britain in 1645–1684. Each fallback pulses until any location in its region reaches heat 20, then is permanently disabled. The date windows cap both fallbacks. Archived traces without a coastal column use the shared reference map's port definitions for the random coastal fallback. Current uses the beta multiplicative attitude rows. Incumbency requires Obsession, a tea origin without Rejection, or an active unsettled drink whose rival has no Obsession. Heat-based acquisition excludes Tradition and Rejection. A newly obsessed drink taking over from a non-obsessed rival without tea-origin protection recovers full capacity before the fatigue check.

The backtest reports per-date errors for world and subcontinent counts, pivot errors, and major-tag outcome agreement. It preserves the distinction between unresolved and Tradition.

Decade saves supply exogenous world inputs, held between frames. The first saved world and its startup origin and fatigue stamps cover the 1337–1342 warm-up. Between saves the replay cannot reconstruct the native trade network, economic feedback, random stream, scheduler phases or iterator order. Tobacco's `add_temporary_demand` changes the live EU5 economy and can prompt AI trade. Frozen trade traces cannot synthesize that response, so the replay omits the Tobacco bootstrap. Exact native neighbor order has no in-game probe here. Generic and legacy events are human-only, so the observer replay skips them. Historical DHEs can shift stance, policy and the economy, and are omitted. The replay tests compare the ODE and current stance arithmetic to the shipped script and verify the requested legacy behavior separately.

The Previewer exporter checks carrier geometry, dates and hashes. If access to carrier files in `data` is restricted, pass `--carrier-assets` pointing to an identical checksummed build, such as the Previewer's `dist/data`. The output run uses the carrier's atlas, detail and trajectories, with simulated Fashion heat, outcomes and world summaries in the map and summary assets.
