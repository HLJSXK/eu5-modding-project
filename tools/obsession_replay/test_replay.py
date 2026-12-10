import copy
import hashlib
import importlib

import numpy as np
import pytest

from . import GOODS, ROOT, TRACE_SCHEMA, TRUTH_SCHEMA, VALUES, read_json, write_json
from .engine import Replay, compare_truth
from .export_previewer import export, read_asset
from .kernels import clear_rejected_incumbents, settlement_mask, stance_drift, substep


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


@pytest.mark.parametrize("policy", [-1, 0, 1])
def test_current_and_legacy_stance(generated, policy):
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
    assert stance_drift(False, *args) == pytest.approx(
        current.resolve("sol_obs_display_stance_drift_coffee", country, None), abs=1e-12)
    # Archived additive rows, including the 1% monthly decay.
    assert stance_drift(True, *args) == pytest.approx(.4 - .3 - .25 - .5 + .09 - .4 + 1.5 * policy)
    assert stance_drift(False, *args) == stance_drift(False, *args[:3], -40, *args[4:])


def test_zombie_incumbent_and_settlement_threshold():
    outcome = np.array([[-1, 1, 2, 2], [2, -1, 1, 2], [2, 2, 2, 2]])
    for legacy, expected in ((True, [1, 2, 2, 0]), (False, [0, 0, 2, 0])):
        incumbent, since = np.array([1, 2, 2, 0]), np.array([30, 60, 75, 0])
        clear_rejected_incumbents(legacy, incumbent, since, outcome)
        assert incumbent.tolist() == expected
        assert since.tolist() == ([30, 60, 75, 0] if legacy else [0, 0, 75, 0])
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


def test_live_export_deduplicates_spill_and_preserves_direct_trade():
    replay = Replay(tiny_trace(), direct_rate=1, spill_rate=1, pin=True)
    assert replay.world.trade_capacity.tolist() == [2.5, 1.5, 2]
    replay.clock = 1
    replay.coffee_origin()
    replay.exports(0)
    assert replay.x[0, :3].tolist() == [4.8, 3.2, 0]
    assert replay.pending[0, 1] == pytest.approx(.7)
    assert replay.active[0].tolist() == [0, 1]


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
