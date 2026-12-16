"""Five-decimal ODE operations emitted by gen_sol_obsession_trial.py."""

import numpy as np


UNSET = 2


def fixed(value):
    """Truncate toward zero, allowing for binary representation of grid points."""
    scaled = value * 100_000
    return np.trunc(scaled + np.copysign(1e-8, scaled)) / 100_000


def literal(value):
    return float(f"{value:.5f}")


def smoothstep(value):
    return fixed(fixed(value * value) * (3 - fixed(value * 2)))


def substep(x, f, scale, dt, heps, threshold, *, gain=1, cap=100, barrier=0, cooling=None, uncapped=False):
    if cooling is not None:
        cap_term = fixed((100 - x) * .01)
    elif uncapped:
        cap_term = 1 - fixed(x / 100)
    else:
        cap_term = np.where(x <= cap, 1 - fixed(x / cap), fixed((cap - x) * .01))
    dx = fixed(fixed(fixed(x * cap_term) * (x - threshold)) * .01)
    if cooling is not None:
        dx = np.where(dx < 0, fixed(dx * cooling), dx)
    else:
        dx = np.where(dx >= 0, fixed(dx * gain), dx)
    dx -= fixed(fixed(f * x) * .01)
    if cooling is None and not uncapped:
        dx -= fixed(fixed(np.minimum(x, threshold) * barrier) * .01)
    excess = np.maximum(x - f, 0)
    if not uncapped:
        excess = fixed(excess * scale)
    return fixed(np.clip(x + fixed(dx * dt), 0, 100)), fixed(np.clip(f + fixed(excess * heps), f, 100))


def stance_drift(legacy, hot20, hot45, size, stance, policy, supply, demand, affinity, wine, rival, values, age3):
    traditionalist, outward = values[:2]
    fraction = fixed(np.clip(supply / np.where(demand > 0, demand, 1), 0, 1))
    plentiful = np.where(demand > 0, fraction >= .85, supply > 0)
    scant = (demand > 0) & (fraction < .35)
    resistant = (affinity < .9) | wine
    if legacy:
        established = np.minimum(hot20, hot45)
        spread = np.select((established * 100 >= size * 40, established * 100 >= size * 20,
                            hot20 * 100 >= size * 35), (.8, .4, .25), 0)
        market = np.select((plentiful, scant), (.2, -.3), 0)
        culture = np.select((affinity >= 1.4, resistant), (.3, -.25), 0) - .5 * rival
        opinion = np.clip(fixed(traditionalist * .003) - age3 * fixed(outward * .002), -.5, .5)
        return fixed(spread + market + culture + opinion - fixed(stance * .01) + 1.5 * policy)
    spread = fixed(fixed(np.minimum(hot20, size) / size) * .12) + fixed(fixed(np.minimum(hot45, size) / size) * .06)
    policy_term = np.select((policy == -1, policy == 1), (-2.8, 2.6), 0.0)
    market = np.select((plentiful, scant), (.3, -.6), 0)
    culture = np.select((affinity >= 1.4, resistant), (.5, -.6), 0) - rival
    opinion = np.clip(fixed(traditionalist * .004) - age3 * fixed(outward * .003), -.6, .6)
    return fixed(spread * (.25 + policy_term + market + culture + opinion))


def valid_incumbents(outcome, active, tea_origin):
    coffee, tea = outcome[:2]
    coffee_valid = (coffee == 1) | ((coffee == UNSET) & active[0] & (tea != 1))
    tea_valid = (tea == 1) | (tea_origin & (tea != -1)) | ((tea == UNSET) & active[1] & (coffee != 1))
    return np.stack((coffee_valid, tea_valid))


def settlement_mask(legacy, stance, seen, months, hot20, ended):
    threshold = np.abs(stance) >= 100
    if legacy:
        threshold &= seen
    return threshold | (seen & (hot20 == 0) & ((months >= 24) | ended))
