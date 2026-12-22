# SOL Standalone

This deployment target contains only the Standard of Living income and demand pipeline, plus the related SOL UI:

- calibrated pop demand baseline
- market unit-spending cache
- location income and liquid-funds calculation
- monthly `local_pop_demand` location modifier
- Four-section Living Standard HUD and four map modes
- Location purchasing-power and goods tooltip

It intentionally excludes the broader stable mod systems such as war balance, migration compatibility events, CMM toggles, age escalation, GDP-to-development, diplomacy costs, difficulty rebalance, and other non-SOL economy tweaks.

## Generated Files

Run the active SOL generation chain with:

```cmd
python scripts/gen_sol_chain.py --target sol_standalone
python scripts/gen_sol_chain.py --target sol_standalone --check
```

Generated standalone files:

- `in_game/common/goods/z_SOL_pop_goods.txt`
- `in_game/common/script_values/SOL_market_unit_consumption_values.txt`
- `in_game/gui/location_window.gui`

The standalone generator uses Construction Manager 2.2.21 (`3736668860`) and
the EU5 1.4.10 location definitions. It adds local SOL income, the living
standard button, the docked panel and optional Great Projects controls.
Load SOL after CM to use CM automation. Without CM, the automation widgets are absent.
`build.bat sol_standalone` and `build.bat all` run the chain automatically.
