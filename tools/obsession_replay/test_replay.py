import copy
import hashlib
import importlib

import numpy as np
import pytest

from . import GOODS, ROOT, TRACE_SCHEMA, TRUTH_SCHEMA, VALUES, read_json, write_json
from .engine import Replay, compare_truth
from .export_previewer import export, read_asset
from .kernels import UNSET, fixed, settlement_mask, stance_drift, substep


@pytest.fixture
def generated(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return importlib.import_module("test_sol_obsession_situations")


@pytest.mark.parametrize("kind,x,f,cap,barrier,gain,scale", [
    ("capped", .0949, .009, 30, .56, .93747, .024),
    ("capped", 25.99661, 10.22341, 30, .2, 1.35213, .315),
    ("capped", 45.96723, 100, 30, .2, 2.11542, 1),
    ("tobacco", 20.12345, 17.12345, 100, 0, 1.3, 1),
    ("tobacco", .00509, 100, 100, 0, 1.3, 1),
    ("market", 4.17231, .21342, 100, 0, 1, .31),
    ("market", 75.1265, 6, 100, 0, 1, .25003),
])
def test_ode_matches_shipped_fixed_point(generated, kind, x, f, cap, barrier, gain, scale):
    mirror = generated.Mirror(fixed_point=True)
    name = "market_substep" if kind == "market" else f"node_substep_{kind}"
    dt, heps = (.2, .00035) if kind == "market" else (1.2, .0021)
    mirror.local.update(sol_obs_x=x, sol_obs_f=f, sol_obs_cap_x=cap, sol_obs_barrier=barrier,
                        sol_obs_gain=gain, sol_obs_fatigue_scale=scale)
    for _ in range(3):
        mirror.effect("sol_obs_" + name, generated.Scope())
        x, f = substep(x, f, scale, dt, heps, 6, gain=gain, cap=cap, barrier=barrier,
                       cooling=.2 if kind == "market" else None, uncapped=kind == "tobacco")
        assert x == pytest.approx(mirror.local["sol_obs_x"], abs=1e-12)
        assert f == pytest.approx(mirror.local["sol_obs_f"], abs=1e-12)


@pytest.mark.parametrize("policy,monthly", [(-1, -.30902), (0, -.12254), (1, .05061)])
def test_current_and_legacy_stance(generated, policy, monthly):
    current = generated.situation_mirror(fixed_point=True, age=3)
    market = generated.Scope(**{'"goods_supply_in_market(goods:coffee)"': 2,
                                '"goods_demand_in_market(goods:coffee)"': 10})
    capital = generated.Scope(market=market, test_affinity=.8, test_wine=1)
    country = generated.Scope(capital=capital, num_locations=100, **{
        "societal_value:traditionalist_vs_innovative": 50, "societal_value:outward_vs_inward": 30,
    })
    country.variables.update(sol_obs_hot20_coffee=45, sol_obs_hot45_coffee=21,
                             sol_obs_incumbent=2, sol_obs_stance_coffee=40)
    if policy:
        country.variables["sol_obs_policy_coffee"] = policy
    current.values["sol_obs_affinity_coffee"] = "test_affinity"
    current.triggers["sol_obs_wine_background"] = (("test_wine", "=", "1"),)
    args = (45, 21, 100, 40, policy, 2, 10, .8, True, True, (50, 30, 0), True)
    # Archived additive rows, including the 1% monthly decay.
    assert stance_drift(True, *args) == pytest.approx(.4 - .3 - .25 - .5 + .09 - .4 + 1.5 * policy)
    current_args = (*args[4:8], False, *args[9:])
    assert stance_drift(False, *args[:4], *current_args) == monthly
    for hot20, hot45, size in ((45, 21, 100), (1, 1, 3), (3, 2, 7), (9, 8, 7)):
        country.links["num_locations"] = size
        country.variables.update(sol_obs_hot20_coffee=hot20, sol_obs_hot45_coffee=hot45)
        counts = (hot20, hot45, size)
        drift = stance_drift(False, *counts, 40, *current_args)
        assert drift == current.resolve("sol_obs_display_stance_drift_coffee", country, None)
        assert drift == stance_drift(False, *counts, -40, *current_args)


def test_settlement_threshold():
    args = (np.array([-100, 100, 15, 15]), np.array([False, True, True, True]),
            np.array([0, 3, 24, 21]), np.array([1, 0, 0, 0]), False)
    assert settlement_mask(False, *args).tolist() == [True, True, True, False]
    assert settlement_mask(True, *args).tolist() == [False, True, True, False]


def tiny_trace():
    return dict(schema=TRACE_SCHEMA, archive="fixture",
                static=dict(location_ids=[1, 2, 3], names=["a", "b", "c"], neighbors=[[1], [0, 2], [1]],
                            area=["north_yemen_area"] * 3, region=["yemen_region"] * 3,
                            continent=["asia"] * 3, subcontinent=["middle_east"] * 3),
                pin_origin=dict(month=1, location=1),
                frames=[dict(date="1337-07-01", month=3, is_age_3_plus=False,
                             locations=dict(owner_cid=[3, 4, 4], market_id=[0, 1, 1], culture=[None] * 3,
                                            religion_group=["muslim"] * 3, raw_good=[1, 0, 0]),
                             countries={str(cid): dict(capital_loc=loc, tag=tag, religion_group="muslim",
                                                       culture=None, culture_group=[],
                                                       societal_values=dict.fromkeys(VALUES, 0), political_influence=0)
                                        for cid, loc, tag in [(3, 1, "TUR"), (4, 2, "FRA")]},
                             markets={str(mid): dict(center_loc=mid+1, produced_mask=int(mid == 0),
                                                     location_count=mid+1, supply=[2, 0, 0], demand=[1, 0, 0])
                                      for mid in range(2)},
                             trade_paths={"9": [0, 1]},
                             trades=[[1, 9, "tea", 2.5, 10, True], [2, 9, "wine", 1.5, 30, True],
                                     [3, 9, "coffee", 2, 60, True], [4, 9, "coffee", 0, 40, True],
                                     [5, 9, "coffee", 3, 50, False]])])


@pytest.mark.slow
@pytest.mark.parametrize("good,tag,group,incumbent,muslim,producer,current_bias,legacy_bias", [
    ("coffee", "ZZZ", None, 0, False, False, 0, 0),
    ("coffee", "MAM", None, 0, False, False, 40, 0),
    ("coffee", "YEM", "arabic", 2, False, False, 15, 5),
    ("coffee", "ZZZ", "german", 0, False, False, 15, 30),
    ("coffee", "ZZZ", "iranian", 0, False, False, 0, 30),
    ("coffee", "PAP", None, 0, False, False, -25, -25),
    *(("tea", tag, None, 0, False, False, 45, 0) for tag in ("GBR", "QNG", "RUS", "NED", "MOR")),
    ("tea", "QNG", "jurchen", 1, False, False, 25, 10),
    ("tea", "ZZZ", "jurchen", 0, False, False, 35, 30),
    ("tea", "ZZZ", "iranian", 0, False, False, 35, 0),
    *(("tobacco", tag, None, 0, False, False, -10, 0) for tag in ("GBR", "QNG", "RUS")),
    *(("tobacco", tag, None, 0, False, False, 40, 0) for tag in ("SPA", "NED")),
    ("tobacco", "POR", "iberian", 0, True, True, 30, 15),
    ("tobacco", "ENG", "british", 0, False, False, -10, -35),
    ("tobacco", "TUR", None, 0, True, False, -20, -35),
    ("tobacco", "ZZZ", None, 0, True, False, -10, -15),
    ("tobacco", "ZZZ", "japanese", 0, False, True, 10, -5),
    ("tobacco", "ZZZ", "iberian", 0, False, False, 20, 30),
    ("tobacco", "ZZZ", None, 0, False, True, 20, 30),
])
def test_ai_policy_matches_generated_targets_and_legacy_rules(
        generated, good, tag, group, incumbent, muslim, producer, current_bias, legacy_bias):
    trace = tiny_trace()
    frame = trace["frames"][0]
    faith = "muslim" if muslim else "christian"
    frame["countries"]["3"].update(tag=tag, religion_group=faith, political_influence=35,
                                   culture_group=[f"{group}_group"] if group else [])
    if producer:
        frame["locations"]["raw_good"][0] = 4
    mirror = generated.situation_mirror(fixed_point=True)
    country = generated.Scope(
        tag=tag, culture=generated.Scope(groups=[f"culture_group:{group}_group"] if group else []),
        religion=generated.Scope(group=f"religion_group:{faith}"),
        every_owned_location=[generated.Scope(raw_material="goods:tobacco" if producer else None)],
    )
    country.variables["sol_obs_incumbent"] = incumbent
    roll_var = f"sol_obs_ai_roll_{good}"
    gi = GOODS.index(good)
    for ruleset, bias, low, high in (("current", current_bias, 15, 80),
                                    ("legacy_0761c49e", legacy_bias, 35, 65)):
        replay = Replay(trace, ruleset=ruleset)
        cid = replay.country_ids[3]
        replay.clock = cid % 12
        replay.sit_started[gi] = True
        replay.hot20[gi, cid] = 1
        replay.incumbent[cid] = incumbent
        for roll in (0, 5, low - bias - 1, low - bias, high - bias, high - bias + 1, 95):
            if not 0 <= roll <= 100:
                continue
            replay.ai_roll[gi, cid] = roll
            replay.run_ai()
            score = (roll or 50) + bias
            target = -1 if score < low else 1 if score > high else 0
            assert replay.policy[gi, cid] == target
            if not replay.legacy:
                if roll:
                    country.variables[roll_var] = roll
                else:
                    country.variables.pop(roll_var, None)
                assert mirror.resolve(f"sol_obs_ai_score_{good}", country, None) == score
                assert mirror.resolve(f"sol_obs_ai_target_{good}", country, None) == target


class FixedRoll:
    def __init__(self, *rolls):
        self.rolls = rolls
        self.calls = []

    def random(self, size):
        self.calls.append(size)
        return np.broadcast_to(self.rolls, (size,))


def test_legacy_export_defaults_and_hit_doses():
    replay = Replay(tiny_trace(), ruleset="legacy_0761c49e", pin=True)
    assert (replay.direct_rate, replay.spill_rate, replay.spill_cap) == (.10, .015, 3)
    assert replay.world.trade_capacity.tolist() == [2.5, 1.5, 2]
    replay.clock = 1
    replay.coffee_origin()
    replay.rng = FixedRoll(0)
    replay.exports(0)
    assert replay.x[0, :3].tolist() == [4.8, 3.2, 0]
    assert replay.pending[0, 1] == .70
    assert replay.active[0].tolist() == [0, 1]


@pytest.mark.parametrize("gi,rate,dose,receipt", [(0, .035, 1.0, .25), (1, .060, 1.5, .75), (2, .75, 5.0, 2.0)])
@pytest.mark.parametrize("override", [None, .2, 0])
def test_current_export_hazard_dose_and_receipt(gi, rate, dose, receipt, override):
    trace = tiny_trace()
    trace["static"]["subcontinent"][1] = "east_asia"
    frame = trace["frames"][0]
    frame["trades"] = [[i, 9, GOODS[gi], .5, 10, True] for i in (1, 2)]
    replay = Replay(trace, direct_rate=override)
    replay.contact[gi, 0] = 20
    affinity = (2, 1, 1.3)[gi]
    effort = fixed(.5 * (rate if override is None else override))
    effort = fixed(effort * affinity)
    threshold = fixed(effort * 100 / (1 + fixed(effort * .5))) / 100
    replay.rng = FixedRoll(max(0, threshold - .000001), threshold + .000001)
    replay.exports(gi)
    assert replay.rng.calls == [2]
    assert replay.x[gi, 1] == (dose if threshold else 0)
    assert replay.pending[gi, 1] == (receipt if threshold else 0)


@pytest.mark.parametrize("region", ["western_europe", "eastern_europe", "middle_east", "east_asia"])
@pytest.mark.parametrize("legacy", [False, True])
def test_tea_export_guard_uses_destination_center_and_frame_calendar(region, legacy):
    trace = tiny_trace()
    trace["static"]["subcontinent"][1] = region
    frame = trace["frames"][0]
    frame["date"] = "1599-12-01"
    frame["trades"] = [[1, 9, "tea", 2, 10, True]]
    replay = Replay(trace, ruleset="legacy_0761c49e" if legacy else "current", direct_rate=10)
    replay.contact[1, 0] = 20
    replay.rng = FixedRoll(0)
    replay.clock = frame["month"]
    replay.exports(1)
    allowed_before_1600 = legacy or region == "east_asia"
    dose, receipt = (1.6, .35) if legacy else (1.5, .75)
    assert replay.rng.calls == ([1] if allowed_before_1600 else [])
    assert replay.x[1, 1] == (dose if allowed_before_1600 else 0)
    replay.clock += 1
    replay.exports(1)
    assert replay.x[1, 1] == dose * (1 + allowed_before_1600)
    assert replay.pending[1, 1] == receipt * (1 + allowed_before_1600)


@pytest.mark.parametrize("gi", [0, 1])
@pytest.mark.parametrize("legacy", [False, True])
def test_wine_background_in_export_service_and_stance(gi, legacy, monkeypatch):
    trace = tiny_trace()
    trace["frames"][0]["locations"]["religion_group"][1] = "christian"
    trace["frames"][0]["countries"]["4"]["religion_group"] = "christian"
    trace["frames"][0]["trades"] = [[1, 9, GOODS[gi], 2, 10, True]]
    results = []
    for wine in (False, True):
        trace["static"]["region"][1] = "italy_region" if wine else "yemen_region"
        replay = Replay(trace, ruleset="legacy_0761c49e" if legacy else "current")
        w = replay.world
        assert w.wine[1] == wine
        coffee_affinity = .8 if legacy else .75
        assert w.affinity[0, 1] == w.remote[0, 1] == coffee_affinity
        rate = .10 if legacy else (.035, .060)[gi]
        plain_effort = 2 * rate * (coffee_affinity if gi == 0 else 1)
        wine_effort = plain_effort / (1 + replay.wine_barrier)
        # Choose a roll between the two export probabilities.
        roll = (plain_effort / (1 + plain_effort * .5) + wine_effort / (1 + wine_effort * .5)) / 2
        with monkeypatch.context() as patch:
            patch.setattr(replay, "rng", FixedRoll(roll))
            replay.export_hits(gi, w.routes[gi])
        receipt = replay.pending[gi, 1]
        replay.active[gi] = np.array([1])
        replay.x[gi, 1] = 6
        replay.service(gi)
        heat = replay.x[gi, 1]
        # Hold affinity neutral to isolate the wine contribution to cultural resistance.
        w.affinity[gi, 1] = 1
        cid = w.owner[1]
        replay.hot20[gi, cid] = 1
        replay.update_country(gi)
        results.append((receipt, heat, replay.stance[gi, cid]))
    plain, wine = results
    assert plain[0] == (.35 if legacy else (.25, .75)[gi])
    if legacy or gi == 1:
        assert wine[0] == 0
        assert wine[1] < plain[1]
        assert wine[2] < plain[2]
    else:
        assert wine == plain


@pytest.mark.parametrize("gi", [0, 1, 2])
@pytest.mark.parametrize("old,fatigue,receipt,legacy,wakes", [
    (0, 0, 59, False, False),
    (0, 0, 60, False, True),
    (60, 0, 0, False, False),
    (59, 75, 20, False, False),
    (0, 0, 60, True, False),
])
def test_market_rising_edge_wake(gi, old, fatigue, receipt, legacy, wakes):
    replay = Replay(tiny_trace(), ruleset="legacy_0761c49e" if legacy else "current")
    replay.mx[gi, 1] = old
    replay.mf[gi, 1] = fatigue
    replay.pending[gi, 1] = receipt
    replay.f[gi, 2] = 100
    replay.update_market(gi)
    assert (replay.mx[gi, 1] >= 60) == (old >= 59 or receipt >= 60)
    assert (replay.neg[gi, 1] < 0) == (fatigue > 0)
    assert replay.x[gi, :3].tolist() == [0, .05 if wakes else 0, 0]
    assert replay.active[gi].tolist() == ([1] if wakes else [])
    if wakes:
        replay.f[gi, 2] = 0
        replay.update_market(gi)
        assert replay.x[gi, 2] == 0


@pytest.mark.parametrize("ruleset,receipt", [("current", .25), ("legacy_0761c49e", .35)])
def test_coffee_production_unlock_follows_origin_start_and_completion(ruleset, receipt):
    trace = tiny_trace()
    frame = trace["frames"][0]
    frame["locations"]["market_id"][2] = 2
    frame["markets"]["2"] = dict(center_loc=3, produced_mask=1, location_count=1,
                                 supply=[2, 0, 0], demand=[1, 0, 0])
    frame["trade_paths"]["10"] = [2, 1]
    frame["trades"].append([6, 10, "coffee", 2, 80, True])
    replay = Replay(trace, ruleset=ruleset, direct_rate=10, spill_rate=0, pin=True)

    def received():
        replay.pending[:] = 0
        replay.exports(0)
        return replay.pending[0, 1]

    replay.clock = 1
    assert received() == 0
    replay.outcome[0, replay.world.center_owner[0]] = 1
    assert received() == receipt
    replay.outcome[0, replay.world.center_owner[0]] = UNSET
    replay.coffee_origin()
    assert replay.origin_loc >= 0
    assert received() == 2 * receipt
    replay.world.produced[0] = 0
    assert received() == receipt
    replay.clock = 241
    replay.coffee_origin()
    assert replay.coffee_done
    replay.clock = 301
    replay.coffee_origin()
    assert replay.origin_loc == -1
    assert received() == receipt
    replay.world.produced[2] = 0
    assert received() == 0
    replay.contact[0, 2] = 20
    assert received() == receipt


def test_current_coffee_never_marks_done_without_eligible_origin():
    trace = tiny_trace()
    trace["frames"][0]["locations"]["raw_good"] = [0, 0, 0]
    replay = Replay(trace)
    replay.origin_month = 1
    for clock in (1, 241, 301):
        replay.clock = clock
        replay.coffee_origin()
        assert replay.origin_loc == -1 and not replay.coffee_done
    assert replay.origin_record is None


@pytest.mark.parametrize("first,last,names,areas,regions,index", [
    (1600, 1640, ["amsterdam", "bruges", "coast"], ["holland_area", "flanders_area", "brabant_area"],
     ["north_german_region"] * 3, 0),
    (1645, 1685, ["london", "inland", "coast"], ["home_counties_area"] * 3,
     ["great_britain_region"] * 3, 1),
])
@pytest.mark.parametrize("mode", ("cold", "warm", "alternate", "legacy"))
def test_replay_tea_fallback_repeats_until_regional_ignition_or_window_end(first, last, names, areas, regions, index, mode):
    trace = tiny_trace()
    trace["static"].update(names=names, area=areas, region=regions, coastal=[True, False, True])
    frame = trace["frames"][0]
    frame["date"] = f"{first - 1}-12-01"
    frame["trades"] = []
    replay = Replay(trace, ruleset="legacy_0761c49e" if mode == "legacy" else "current")
    if mode == "warm":
        replay.x[1, 2] = 20
    elif mode == "alternate":
        replay.f[1, :2] = 100
    for clock in (frame["month"], frame["month"] + 1 + (last - first) * 12):
        replay.clock = clock
        replay.exports(1)
        assert not replay.tea_fallback_done[index]
        assert not np.any(replay.pending)
    first_quarter = frame["month"] + 1
    if mode in ("cold", "alternate"):
        target = 0 if mode == "cold" else 2
        market = replay.world.market[target]
        pre_service_heat = []
        for clock in range(first_quarter, first_quarter + 60, 3):
            replay.clock = clock
            replay.update_country(1)
            replay.update_market(1)
            before = replay.x[1, target]
            replay.exports(1)
            assert not replay.tea_fallback_done[index]
            assert replay.pending[1, market] == 2.0
            pre_service_heat.append(replay.x[1, target])
            assert pre_service_heat[-1] == pytest.approx(before + 1.2)
            replay.service(1)
            if replay.x[1, target] >= 20:
                break
        assert pre_service_heat[0] == 1.2
        assert len(pre_service_heat) > 1 and max(pre_service_heat) > replay.threshold
        assert replay.x[1, target] >= 20
        replay.clock += 3
        replay.update_market(1)
        ignited = replay.x[1, target]
        replay.exports(1)
        assert replay.tea_fallback_done[index]
        assert replay.x[1, target] == ignited and not np.any(replay.pending)
    else:
        replay.clock = first_quarter
        replay.exports(1)
        assert replay.tea_fallback_done[index] == (mode == "warm")
        assert not np.any(replay.pending)
    replay.x[1] = 0
    replay.clock += 3
    replay.exports(1)
    assert not np.any(replay.x[1]) and not np.any(replay.pending)


def test_current_rejected_rival_cannot_hold_cap_or_reacquire():
    for ruleset in ("legacy_0761c49e", "current"):
        replay = Replay(tiny_trace(), ruleset=ruleset)
        cid = replay.country_ids[4]
        replay.incumbent[cid] = 2
        replay.outcome[1, cid] = -1
        replay.hot20[0, cid] = replay.hot20[1, cid] = 1
        replay.update_country(0)
        expected = (2, 30) if replay.legacy else (1, 100)
        assert (replay.incumbent[cid], replay.cap[0, cid]) == expected


@pytest.mark.parametrize("hot,outcome,rival_outcome,origin,keeps_tea", [
    (0, UNSET, UNSET, False, False),
    (1, 0, UNSET, False, False),
    (1, UNSET, 1, False, False),
    (0, 1, 1, False, True),
    (0, UNSET, 1, True, True),
    (0, 0, UNSET, True, True),
    (1, -1, UNSET, True, False),
])
@pytest.mark.parametrize("ruleset", ["current", "legacy_0761c49e"])
def test_replay_country_update_validates_incumbent(hot, outcome, rival_outcome, origin, keeps_tea, ruleset):
    replay = Replay(tiny_trace(), ruleset=ruleset)
    cid = replay.country_ids[4]
    replay.clock = 120
    replay.incumbent[cid], replay.since[cid] = 2, 90
    replay.outcome[:2, cid] = rival_outcome, outcome
    replay.morigin[1, replay.world.capital_market[cid]] = origin
    replay.hot20[1, cid] = hot

    replay.update_country(0)

    expected = (2, 90, 30) if keeps_tea or replay.legacy else (0, 0, 100)
    assert (replay.incumbent[cid], replay.since[cid], replay.cap[0, cid]) == expected


@pytest.mark.parametrize("gi,origin,stance,keeps_incumbent", [
    (0, True, 0, False), (1, False, 0, False), (1, True, 0, True), (1, True, -100, False),
])
def test_replay_tradition_or_rejection_updates_incumbent(gi, origin, stance, keeps_incumbent):
    replay = Replay(tiny_trace(), ruleset="current")
    cid = replay.country_ids[4]
    replay.incumbent[cid], replay.since[cid] = gi + 1, 90
    replay.stance[gi, cid] = stance
    replay.morigin[1, replay.world.capital_market[cid]] = origin
    owned = replay.world.owner == cid

    replay.resolve(gi, np.arange(len(replay.incumbent)) == cid)

    assert replay.outcome[gi, cid] == (-1 if stance < 0 else 0)
    assert (replay.incumbent[cid], replay.since[cid]) == ((2, 90) if keeps_incumbent else (0, 0))
    assert np.all(replay.f[gi, owned] == 100)
    if not keeps_incumbent:
        replay.x[gi, owned] = 60
        replay.recount(gi)
        replay.update_country(gi)
        assert replay.incumbent[cid] == 0


@pytest.mark.parametrize("ruleset,rival_outcome,origin,promotes", [
    ("current", UNSET, False, True),
    ("current", 1, False, False),
    ("current", 0, True, False),
    ("legacy_0761c49e", UNSET, False, False),
])
def test_replay_coffee_obsession_promotes_before_fatigue_saturation(ruleset, rival_outcome, origin, promotes):
    replay = Replay(tiny_trace(), ruleset=ruleset)
    cid = replay.country_ids[4]
    replay.clock = 120
    replay.incumbent[cid], replay.since[cid] = 2, 90
    replay.stance[0, cid], replay.cap[0, cid] = 100, 30
    replay.outcome[1, cid] = rival_outcome
    replay.morigin[1, replay.world.capital_market[cid]] = origin
    owned = replay.world.owner == cid
    replay.f[0, owned] = 7

    replay.resolve(0, np.arange(len(replay.incumbent)) == cid)

    assert replay.outcome[0, cid] == 1
    expected = (1, 120, 100) if promotes else (2, 90, 30)
    assert (replay.incumbent[cid], replay.since[cid], replay.cap[0, cid]) == expected
    assert np.all(replay.f[0, owned] == (7 if promotes else 100))


def test_replay_backtest_metrics_and_unresolved_distinction():
    sim = Replay(tiny_trace(), pin=True).run()
    expected = copy.deepcopy(sim["frames"][0])
    expected["world"]["coffee"]["hot20"] = 4
    expected["world"]["tea"]["resolved"]["0"] = 2
    expected["major_tags"]["coffee"]["TUR"] = 0
    expected["tea_pivot_total"] = 3
    truth = dict(schema=TRUTH_SCHEMA, archive=sim["archive"], frames=[expected], coffee_origin=sim["coffee_origin"])
    diff = compare_truth(sim, truth)
    assert diff["matched_dates"] == 1
    assert diff["world"]["coffee"]["hot20"] == dict(samples=1, mae=4, rmse=4, bias=-4)
    assert diff["world"]["tea"]["resolved"]["0"]["mae"] == 2
    assert diff["major_tags"]["coffee"]["TUR"]["accuracy"] == 0
    assert diff["pivots"]["tea"]["mae"] == 3
    assert diff["coffee_origin"]["location_matches"]
    with pytest.raises(ValueError, match="no dates"):
        compare_truth({**sim, "frames": []}, truth)


def test_carrier_exports_only_requested_fields(tmp_path):
    def asset(name, payload):
        path = tmp_path / name
        write_json(path, payload)
        data = path.read_bytes()
        return dict(path=name, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())

    sim = Replay(tiny_trace(), pin=True).run()
    frame = sim["frames"][0]
    frame["heat"]["tea"] = [20, 0, 60]
    frame["country_outcomes"]["3"] = [1, None, 0]
    date = frame["date"]
    carrier_map = dict(date=date, null=None, scales={f"fashion_{good}": 1 for good in GOODS},
                       columns=dict(owner_idx=[1, 0, 1], fashion_tea=[7, 8, 9], pop=[10, 20, 30]),
                       countries=[dict(country_id="3", tag="TUR", fashion_outcomes=[None] * 3)])
    summary = dict(dates=[date], world=[dict(gdp=10, fashion={"tea": {}})], goods=[{}])
    carrier = dict(label_zh="Raw", label_en="Raw", atlas={"geometry": asset("atlas.gz", {
        "names": ["c", "a", "b", "sea"], "land_count": 3,
    })}, summary=asset("summary.gz", summary), trajectories=asset("trajectories.gz", {}),
        frames=[dict(date=date, map=asset("map.gz", carrier_map), detail=asset("detail.gz", {}))])
    manifest = dict(schema="observer.manifest/1", runs={"carrier": carrier, "another": carrier, "third": carrier})
    manifest_path = tmp_path / "manifest.json"
    write_json(manifest_path, manifest)
    raw = {p.name: p.read_bytes() for p in tmp_path.glob("*.gz")}
    run = export(sim, tmp_path, "carrier")
    assert export(sim, tmp_path, "carrier") == run
    result = read_json(manifest_path)
    assert all(result["runs"][key] == entry for key, entry in manifest["runs"].items())
    assert all((tmp_path / name).read_bytes() == data for name, data in raw.items())
    derived = result["runs"][run]
    assert derived["frames"][0]["detail"] == carrier["frames"][0]["detail"]
    assert derived["atlas"] == carrier["atlas"] and derived["trajectories"] == carrier["trajectories"]
    projected = read_asset(tmp_path, derived["frames"][0]["map"])
    assert projected["columns"]["fashion_tea"] == [60, 20, None]
    assert projected["columns"]["pop"] == carrier_map["columns"]["pop"]
    assert projected["countries"][0] == dict(country_id="3", tag="TUR", fashion_outcomes=[1, None, 0])
    projected_summary = read_asset(tmp_path, derived["summary"])
    assert projected_summary["world"][0]["gdp"] == 10
    assert projected_summary["world"][0]["fashion"]["coffee"]["reach"] == 0
