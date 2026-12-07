"""Explicit snapshot measurement operators; intensity is not an adoption rate."""
import math
import numpy as np

SELECTORS = ("nodes", "names", "group", "where")
OPERATORS = ("population_share", "any_location", "all_locations")

def measurement_spec(row):
    if sum(key in row for key in SELECTORS) != 1:
        raise ValueError("milestone requires exactly one unambiguous selector")
    operator = row.get("operator", "population_share")
    if operator not in OPERATORS:
        raise ValueError(f"unknown measurement operator: {operator}")
    if row.get("aggregation", "current_population_weighted_median") != "current_population_weighted_median":
        raise ValueError("unsupported legacy aggregation")
    if "aggregation" in row and operator != "population_share":
        raise ValueError("aggregation conflicts with explicit operator")
    fraction = row.get("population_fraction", .5)
    if isinstance(fraction, bool) or not isinstance(fraction, (int, float)) or not math.isfinite(fraction) or not 0 < fraction <= 1:
        raise ValueError("population_fraction must be in (0, 1]")
    return {"operator": operator, "population_fraction": fraction,
            "semantics": "model_contact_proxy" if row["threshold"] == "positive" else "model_intensity_threshold",
            "time_semantics": "simultaneous current-month values; first qualifying month",
            "intensity_is_population_adoption_rate": False}

def snapshot_met(row, values, population):
    spec = measurement_spec(row)
    x, w = np.asarray(values), np.asarray(population)
    met = x > 0 if row["threshold"] == "positive" else x >= row["threshold"]
    if len(x) == 0 or len(x) != len(w):
        raise ValueError("measurement requires nonempty matching values/population")
    if not np.all(np.isfinite(w)) or np.any(w < 0):
        raise ValueError("population must be finite and nonnegative")
    if spec["operator"] == "any_location":
        return bool(np.any(met))
    if spec["operator"] == "all_locations":
        return bool(np.all(met))
    return bool(w.sum() > 0 and w[met].sum() >= spec["population_fraction"] * w.sum())
