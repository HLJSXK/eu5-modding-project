"""Run the staggered SOL Obsession simulation on an extracted world trace."""

import argparse
import hashlib
from pathlib import Path
from time import perf_counter

import numpy as np

from . import (GOODS, MAJOR_TAGS, OUTCOMES, OUTPUT, REPLAY_SCHEMA, ROOT, TRACE, TRACE_SCHEMA, TRUTH_SCHEMA,
               VALUES, read_json, write_json)
from .kernels import UNSET, fixed, literal, settlement_mask, smoothstep, stance_drift, substep, valid_incumbents

RULESETS = ("legacy_0761c49e", "current")
EPS = .005
CONFIG = ROOT / "data/sol_obsession_config.json"
PORTS = ROOT / ".eu5-base/reference_game_files/game/in_game/map_data/ports.csv"
EXPORT_CONTACT = {  # Quarterly hazard rate, location dose, pending market heat.
    "coffee": (.035, 1.0, .25),
    "tea": (.060, 1.5, .75),
    "tobacco": (.75, 5.0, 2.0),
}
TEA_EXPORT_DELAYED_SUBCONTINENTS = ("western_europe", "eastern_europe", "middle_east")
TEA_WESTERN_EUROPE = (
    (1600, 1640, "area", ("holland_area", "brabant_area", "flanders_area"), ("amsterdam", "antwerp", "bruges")),
    (1645, 1685, "region", ("great_britain_region",), ("london",)),
)

LEGACY_POLICY_BIASES = (
    (("TUR", "YEM", "ETH", "VEN", "FRA", "HAB"),
     ("arabic", "arabian", "ethiopian", "turkic", "iranian", "italian", "french", "german", "netherlandish")),
    (("ENG", "MNG", "JAP", "KOR", "MOS", "POR", "HOL"),
     ("chinese", "japanese", "jurchen", "tibetan", "mongolian", "british", "russian", "netherlandish")),
    (("TUR", "PAP", "MNG", "ENG", "MOS", "JAP"), ("chinese", "british", "russian", "japanese")),
    (("CAS", "POR", "HOL"), ("iberian", "netherlandish")),
)
CURRENT_POLICY_BIASES = (
    (("TUR", "YEM", "MAM", "ETH", "VEN", "FRA", "HAB"),
     ("arabic", "arabian", "ethiopian", "turkic", "italian", "french", "german")),
    (("ENG", "GBR", "MNG", "QNG", "JAP", "KOR", "MOS", "RUS", "POR", "HOL", "NED", "MOR"),
     ("chinese", "japanese", "jurchen", "tibetan", "mongolian", "british", "russian", "netherlandish", "iranian")),
    (("TUR", "PAP", "MNG", "QNG", "ENG", "GBR", "MOS", "RUS", "JAP"),
     ("chinese", "british", "russian", "japanese")),
    (("CAS", "SPA", "POR", "HOL", "NED"), ("iberian", "netherlandish")),
)
PIVOT_BIASES = (
    (("FRA", "HAB", "VEN", "TUR", "MAM", "YEM"), ("french", "german", "italian", "iberian")),
    (("ENG", "GBR", "HOL", "NED", "POR", "MOS", "RUS"),
     ("british", "netherlandish", "russian", "chinese", "japanese")),
)
LIMITATIONS = (
    "Decade snapshots are held until the next save, with the first world also used from 1337 to 1342.",
    "Initialization uses the first save's origin and full-fatigue stamps, with no saved heat or outcomes injected.",
    "Native RNG, trade iteration ordering, policy scheduling and situation lifecycle timing use offline equivalents.",
    "Human-only generic events and historical DHEs are omitted. Native economy feedback is represented by saved inputs.",
    "Export trade_capacity uses saved size, supported by lower hot20 MAE against the 0761c49e observer run.",
    "Pixel-derived topology lacks a live equivalence probe.",
)


def compact_ids(rows):
    return {key: i for i, key in enumerate(dict.fromkeys(int(key) for row in rows for key in row))}


def tendency(country, tags, groups):
    return country["tag"] in tags or any(group.removesuffix("_group") in groups
                                        for group in country["culture_group"])


def first_indices(values):
    """Indices of first occurrences, in the order they were visited."""
    return np.sort(np.unique(values, return_index=True)[1])


class World:
    """Dense and sentinel-padded projection of a single save."""

    def __init__(self, frame, location_ids, country_ids, market_ids, config, wine_regions, *, legacy):
        self.date, self.month, self.age3 = frame["date"], frame["month"], frame["is_age_3_plus"]
        loc = frame["locations"]
        ncountry, nmarket = len(country_ids) + 1, len(market_ids) + 1
        self.owner = np.array([country_ids.get(k, -1) for k in loc["owner_cid"]] + [-1], dtype=np.int32)
        self.market = np.array([market_ids.get(k, -1) for k in loc["market_id"]] + [-1], dtype=np.int32)
        self.raw = np.array(loc["raw_good"] + [0], dtype=np.int8)
        self.size = np.bincount(self.owner[self.owner >= 0], minlength=ncountry)
        self.wine = np.append(wine_regions & (np.array(loc["religion_group"]) == config["wine_background"]["religion_group"]), False)
        self.capital = np.full(ncountry, -1, dtype=np.int32)
        self.values = np.zeros((3, ncountry))
        self.political = np.zeros(ncountry)
        self.policy_bias = np.zeros((4, ncountry), dtype=bool)
        if not legacy:
            self.policy_tags = np.zeros_like(self.policy_bias)
        self.pivot_bias = np.zeros((2, ncountry), dtype=bool)
        self.muslim = np.zeros(ncountry, dtype=bool)
        self.pap = np.zeros(ncountry, dtype=bool)
        self.tags = {}
        faith = [None] * ncountry
        for key, c in frame["countries"].items():
            cid = country_ids[int(key)]
            self.capital[cid] = location_ids.get(c["capital_loc"], -1)
            self.values[:, cid] = [c["societal_values"][axis] for axis in VALUES]
            self.political[cid] = c["political_influence"]
            faith[cid] = c["religion_group"]
            self.pap[cid] = c["tag"] == "PAP"
            if legacy:
                self.policy_bias[:, cid] = [tendency(c, *bias) for bias in LEGACY_POLICY_BIASES]
            else:
                self.policy_tags[:, cid] = [c["tag"] in tags for tags, _ in CURRENT_POLICY_BIASES]
                self.policy_bias[:, cid] = [tendency(c, (), groups) for _, groups in CURRENT_POLICY_BIASES]
            self.pivot_bias[:, cid] = [tendency(c, *bias) for bias in PIVOT_BIASES]
            self.pivot_bias[0, cid] |= faith[cid] == "muslim"
            self.pivot_bias[1, cid] |= faith[cid] == "buddhist" or c["culture"] == "korean_culture"
            self.muslim[cid] = faith[cid] == "muslim"
            self.tags[cid] = c["tag"]
        self.capital_market = self.market[self.capital]
        self.owns_capital = (self.capital >= 0) & (self.owner[self.capital] == np.arange(ncountry))
        self.policy_bias[3, self.owner[self.raw == 4]] = True
        self.policy_bias[:, -1] = False
        self.affinity = np.ones((3, len(self.owner)))
        self.remote = np.ones_like(self.affinity)
        faith_loc = np.array(loc["religion_group"] + [None])
        faith_owner = np.array(faith)[self.owner]
        for good, gi in zip(GOODS, range(3)):
            profile = config["profiles"][good]
            default = profile.get("affinity", 1)
            self.affinity[gi] = default
            self.remote[gi] = default
            for key, value in profile.get("religion_group", {}).items():
                self.affinity[gi, faith_loc == key] = value
                self.remote[gi, faith_owner == key] = value
            no_owner_faith = np.equal(faith_owner, None)
            self.remote[gi, no_owner_faith] = self.affinity[gi, no_owner_faith]
        self.center = np.full(nmarket, -1, dtype=np.int32)
        self.produced = np.zeros(nmarket, dtype=np.uint8)
        self.market_size = np.zeros(nmarket, dtype=np.int32)
        self.supply = np.zeros((3, nmarket))
        self.demand = np.zeros_like(self.supply)
        market_order = {}
        for order, (key, m) in enumerate(frame["markets"].items()):
            mid = market_ids[int(key)]
            market_order[mid] = order
            self.center[mid] = location_ids.get(m["center_loc"], -1)
            self.produced[mid] = m["produced_mask"]
            self.market_size[mid] = m["location_count"]
            self.supply[:, mid], self.demand[:, mid] = m["supply"], m["demand"]
        self.center_owner = self.owner[self.center]
        paths = {int(key): [market_ids.get(m, -1) for m in val] for key, val in frame["trade_paths"].items()}
        routes = []
        for _, path, good, size, _capacity, happened in frame["trades"]:
            src, dst = paths.get(path, (-1, -1))
            if src != dst and src in market_order and dst in market_order and size > 0 and happened:
                routes.append((src, dst, GOODS.index(good) if good in GOODS else -1, size))
        routes.sort(key=lambda route: market_order[route[0]])
        data = np.asarray(routes, dtype=np.float64).reshape(-1, 4)
        self.src, self.dst, self.cargo = data[:, :3].astype(np.int32).T
        self.trade_capacity = data[:, 3]
        self.routes = []
        for gi in range(3):
            direct = self.cargo == gi
            routes = np.flatnonzero(direct)
            if legacy:
                spill = np.flatnonzero(~direct)
                pair = self.src[spill] * nmarket + self.dst[spill]
                routes = np.sort(np.concatenate((routes, spill[first_indices(pair)])))
            self.routes.append(routes)


class Replay:
    def __init__(self, trace, ruleset="current", seed=1, direct_rate=None, spill_rate=.015, spill_cap=3, pin=False):
        if trace["schema"] != TRACE_SCHEMA or ruleset not in RULESETS or not trace["frames"]:
            raise ValueError("Unsupported trace or ruleset")
        self.config = read_json(CONFIG)
        self.ruleset, self.legacy = ruleset, ruleset == RULESETS[0]
        if self.legacy:
            # Preserve the archived affinity for local kinetics and export contact.
            self.config["profiles"]["coffee"]["religion_group"]["christian"] = .8
        self.seed, self.rng = seed, np.random.default_rng(seed)
        self.direct_rate = .10 if self.legacy and direct_rate is None else direct_rate
        self.spill_rate, self.spill_cap = (spill_rate, spill_cap) if self.legacy else (0, 0)
        self.wine_sensitive = (self.legacy, True, False)
        self.static = trace["static"]
        self.trace_frames = trace["frames"]
        self.archive = trace["archive"]
        self.location_ids = {key: i for i, key in enumerate(self.static["location_ids"])}
        self.country_ids = compact_ids(f["countries"] for f in self.trace_frames)
        self.market_ids = compact_ids(f["markets"] for f in self.trace_frames)
        nloc, ncountry, nmarket = len(self.location_ids) + 1, len(self.country_ids) + 1, len(self.market_ids) + 1
        self.neighbors = np.full((nloc, max(map(len, self.static["neighbors"]), default=0)), -1, np.int32)
        for loc, row in enumerate(self.static["neighbors"]):
            self.neighbors[loc, :len(row)] = row
        self.yemen = np.isin(self.static["area"], self.config["profiles"]["coffee"]["origin_where"]["area"])
        self.yemen = np.append(self.yemen, False)
        self.old_world = np.append(np.isin(self.static["continent"], ["europe", "asia", "africa"]), False)
        self.wine_regions = np.isin(self.static["region"], self.config["wine_background"]["regions"])
        self.x, self.f = np.zeros((3, nloc)), np.zeros((3, nloc))
        self.spread_done = np.zeros((3, nloc), dtype=bool)
        self.active = [np.zeros(0, dtype=np.int32) for _ in GOODS]
        self.incumbent, self.since = np.zeros(ncountry, dtype=np.int8), np.zeros(ncountry, dtype=np.int32)
        self.pivot_done, self.pivot_offered = np.zeros(ncountry, dtype=bool), np.zeros(ncountry, dtype=bool)
        self.pivots = np.zeros(2, dtype=np.int32)
        self.pivot_queue = []
        self.mult_until = np.zeros((3, ncountry), dtype=np.int32)
        self.policy = np.zeros((3, ncountry), dtype=np.int8)
        self.ai_roll = np.zeros((3, ncountry), dtype=np.int8)
        self.outcome = np.full((3, ncountry), UNSET, dtype=np.int8)
        self.outcome_month, self.wave_months = np.zeros((3, ncountry), dtype=np.int32), np.zeros((3, ncountry), dtype=np.int32)
        self.wave_seen = np.zeros((3, ncountry), dtype=bool)
        self.stance = np.zeros((3, ncountry))
        self.hot20, self.hot45 = np.zeros((3, ncountry), dtype=np.int32), np.zeros((3, ncountry), dtype=np.int32)
        self.cap = np.full((3, ncountry), 100.0)
        self.sub, self.fscale, self.mult = np.zeros_like(self.cap), np.ones_like(self.cap), np.ones_like(self.cap)
        self.mx = np.zeros((3, nmarket))
        self.mf, self.pending, self.net, self.neg, self.contact = (np.zeros_like(self.mx) for _ in range(5))
        self.mhot, self.mhot45 = np.zeros_like(self.mx), np.zeros_like(self.mx)
        self.morigin = np.zeros_like(self.mx, dtype=bool)
        self.sit_started, self.sit_ended = np.zeros(3, dtype=bool), np.zeros(3, dtype=bool)
        self.sit_age, self.sit_quiet = np.zeros(3, dtype=np.int32), np.zeros(3, dtype=np.int32)
        self.tobacco_arrived = False
        self.tea_fallback_done = [False] * len(TEA_WESTERN_EUROPE)
        if not self.legacy:
            self.tea_export_delayed = np.append(
                np.isin(self.static["subcontinent"], TEA_EXPORT_DELAYED_SUBCONTINENTS), False)
            names = {name: idx for idx, name in enumerate(self.static["names"])}
            self.tea_fallback_regions = [
                (np.flatnonzero(np.isin(self.static[level], divisions)), [names[p] for p in ports if p in names])
                for _, _, level, divisions, ports in TEA_WESTERN_EUROPE
            ]
            self.coastal = self.static.get("coastal")
            if self.coastal is None and any(len(nodes) for nodes, _ in self.tea_fallback_regions):
                # The original trace includes script IDs but no coastal column.
                with PORTS.open(encoding="utf-8-sig") as file:
                    port_names = {line.split(";", 1)[0] for line in file}
                self.coastal = np.isin(self.static["names"], list(port_names))
            if self.coastal is not None:
                self.coastal = np.asarray(self.coastal, dtype=bool)
        self.coffee_done = False
        self.origin_loc = -1
        self.origin_record = None
        self.clock = 0
        self.fixed = f = self.config["fixed"]
        self.threshold = literal(100 * f["local_excitable_T"])
        self.dt = literal(3 * f["local_excitable_h"] * f["endogenous_time_scale"])
        self.market_dt = literal(f["market_time_scale"] * f["endogenous_time_scale"])
        self.heps = literal(self.dt * f["local_excitable_eps"])
        self.market_heps = literal(self.market_dt * f["local_excitable_eps"])
        self.strength = literal(3 * f["any_hot_J"] * f["endogenous_time_scale"])
        self.wine_barrier = literal(self.config["params"]["preemption"] * (self.config["wine_background"]["value"] - 20))
        self.pinned = trace.get("pin_origin") if pin else None
        if pin and (not self.pinned or self.pinned["location"] not in self.location_ids):
            raise ValueError("--pin-origin requires a recorded origin month and land location")
        start, stop = f["origin_start"]
        self.origin_month = (self.pinned["month"] if self.pinned else
                             12 * (int(self.rng.integers(start, stop + 1)) - 1337) + int(self.rng.integers(12)))
        self.load_world(self.trace_frames[0])
        self.initialize(self.trace_frames[0].get("bootstrap"))

    def load_world(self, frame):
        old = getattr(self, "world", None)
        self.world = w = World(frame, self.location_ids, self.country_ids, self.market_ids, self.config,
                               self.wine_regions, legacy=self.legacy)
        if old is not None:
            # Center fields travel with the market. A returning market cannot
            # inherit fields from a disbanded market that occupied its center.
            reset = (w.center < 0) | (old.center < 0)
            for values in (self.mx, self.mf, self.pending, self.net, self.neg, self.contact, self.mhot, self.mhot45, self.morigin):
                values[:, reset] = 0
        for gi in range(3):
            self.recount(gi)

    def initialize(self, bootstrap):
        w = self.world
        for gi in (1, 2):
            if bootstrap is None:
                self.morigin[gi] = ((w.produced & (1 << gi)) != 0) & (w.center >= 0)
                self.f[gi, self.morigin[gi, w.market]] = 100
            else:
                origin_ids = set(bootstrap["origin_centers"][gi])
                self.morigin[gi] = np.isin(w.center, [self.location_ids[key] for key in origin_ids])
                self.f[gi, bootstrap["fatigue100"][gi]] = 100
            self.mf[gi, self.morigin[gi]] = 100
            self.contact[gi, self.morigin[gi]] = 20
        self.incumbent[self.morigin[1, w.capital_market]] = 2
        if bootstrap is not None:
            for country, value in bootstrap["incumbent"].items():
                self.incumbent[self.country_ids[int(country)]] = value

    def recount(self, gi):
        owner = self.world.owner
        nodes = self.active[gi]
        nodes = nodes[owner[nodes] >= 0]
        owners = owner[nodes]
        heat = self.x[gi, nodes]
        for threshold, counts in ((20, self.hot20), (45, self.hot45)):
            counts[gi] = np.bincount(owners[heat >= threshold], minlength=len(self.incumbent))

    def visible(self, gi):
        w = self.world
        capital_heat = self.x[gi, w.capital]
        capital_visible = capital_heat >= (EPS if self.legacy else 20)
        unresolved = self.outcome[gi] == UNSET
        return ((self.hot20[gi] > 0) | capital_visible | (self.wave_seen[gi] & unresolved)
                | (~unresolved & (self.clock - self.outcome_month[gi] < 24)))

    def resolve(self, gi, mask):
        w = self.world
        code = np.select((self.stance[gi] >= 100, self.stance[gi] <= -100), (1, -1), 0)
        self.outcome[gi, mask] = code[mask]
        self.outcome_month[gi, mask] = self.clock
        self.policy[gi, mask] = 0
        if not self.legacy and gi < 2:
            other = 1 - gi
            tea_origin = self.morigin[1, w.capital_market]
            own_origin = (gi == 1) & tea_origin
            rival_origin = (other == 1) & tea_origin
            release = mask & (self.incumbent == gi + 1) & ((code == -1) | ((code == 0) & ~own_origin))
            self.incumbent[release] = self.since[release] = 0
            promote = (mask & (code == 1) & (self.incumbent == other + 1)
                       & (self.outcome[other] != 1) & ~rival_origin)
            self.incumbent[promote], self.since[promote] = gi + 1, self.clock
            self.cap[gi, promote] = 100
        self.f[gi, (mask & ((code != 1) | (self.cap[gi] < 100)))[w.owner]] = 100

    def update_country(self, gi):
        w, f = self.world, self.fixed
        landed = w.size > 0
        no_land = ~landed
        self.incumbent[no_land] = self.since[no_land] = 0
        self.pivot_offered[no_land] = self.pivot_done[no_land] = False
        self.mult_until[:, no_land] = 0
        self.wave_seen[gi, no_land] = False
        self.wave_months[gi, no_land] = self.policy[gi, no_land] = 0
        self.stance[gi, no_land] = 0
        size = np.maximum(w.size, 1)
        at20 = self.hot20 * 100 >= size * literal(f["incumbency_acquire_share"] * 100)
        cap_share = self.hot20 * 100 >= size * literal(f["incumbency_capital_min_share"] * 100)
        cap_heat = self.x[:, w.capital]
        domestic = at20 | (cap_share & (cap_heat >= 20) & w.owns_capital)
        rival = np.zeros(len(size), dtype=bool)

        if gi < 2:
            other = 1 - gi
            active_floor = self.hot20 * 100 >= size * literal(f["incumbency_active_share"] * 100)
            tea_origin = self.morigin[1, w.capital_market]
            if not self.legacy:
                valid = valid_incumbents(self.outcome, active_floor, tea_origin)
                invalid = ((self.incumbent == 1) & ~valid[0]) | ((self.incumbent == 2) & ~valid[1])
                self.incumbent[invalid] = self.since[invalid] = 0
            strength = at20[other] | (self.outcome[other] == 1)
            if other == 1:
                strength |= tea_origin
            offer = ((self.incumbent == other + 1) & ~self.pivot_offered & ~self.pivot_done
                     & strength & domestic[gi] & (self.outcome[gi] == UNSET))
            if offer.any():
                self.pivot_offered[offer] = True
                self.pivot_queue.extend((int(cid), gi) for cid in np.flatnonzero(offer))
            at45 = self.hot45[:2] * 100 >= size * literal(f["incumbency_stage3_acquire_share"] * 100)
            at_cap = cap_share[:2] & (cap_heat[:2] >= f["incumbency_capital_acquire_x"]) & w.owns_capital
            qualifies = (at20[:2] | at45 | at_cap) & landed
            if not self.legacy:
                qualifies &= valid & ((self.outcome[:2] == UNSET) | (self.outcome[:2] == 1))
            q0, q1 = qualifies
            tea_wins = q1 & (~q0 | (self.hot20[1] > self.hot20[0]) |
                            ((self.hot20[1] == self.hot20[0]) & (self.hot45[1] > self.hot45[0])))
            acquire = (self.incumbent == 0) & (q0 | q1)
            self.incumbent[acquire] = np.where(tea_wins[acquire], 2, 1)
            self.since[acquire] = self.clock
            rival = self.incumbent == other + 1
            overtaken = ((self.incumbent == gi+1) & ~active_floor[gi] & at20[other])
            if not self.legacy:
                overtaken &= self.outcome[other] != -1
            self.cap[gi] = np.where(rival | overtaken, 100 * f["preemption_k_min"], 100)
            self.sub[gi] = np.where(rival & active_floor[other], f["preemption_active_sub_cap"], 0)
            low_fatigue = rival & (self.outcome[gi] == UNSET) & (self.outcome[other] != 1) & (self.wave_months[gi] < 240)
            self.fscale[gi] = np.where(low_fatigue, f["capacity_fatigue_floor"], 1)

        unresolved = landed & (self.outcome[gi] == UNSET)
        seen = self.wave_seen[gi]
        seen |= unresolved & (at20[gi] if self.legacy else domestic[gi])
        self.wave_months[gi, seen & unresolved] += 3
        self.policy[gi, ~self.visible(gi)] = 0
        hot = unresolved & (self.hot20[gi] > 0)
        if not self.legacy:
            hot &= np.abs(self.stance[gi]) < 100
        if hot.any():
            mid = w.capital_market[hot]
            drift = stance_drift(self.legacy, self.hot20[gi, hot], self.hot45[gi, hot], size[hot],
                                 self.stance[gi, hot], self.policy[gi, hot], w.supply[gi, mid], w.demand[gi, mid],
                                 w.affinity[gi, w.capital[hot]], w.wine[w.capital[hot]] & self.wine_sensitive[gi],
                                 rival[hot], w.values[:, hot], w.age3)
            self.stance[gi, hot] = fixed(np.clip(self.stance[gi, hot] + 3 * drift, -100, 100))
        settle = unresolved & settlement_mask(self.legacy, self.stance[gi], seen, self.wave_months[gi],
                                               self.hot20[gi], self.sit_ended[gi])
        if settle.any():
            self.resolve(gi, settle)
        roll = self.visible(gi) & landed & (self.ai_roll[gi] == 0)
        self.ai_roll[gi, roll] = 5 + 10 * self.rng.integers(10, size=np.count_nonzero(roll))
        self.mult[gi] = self.policy_multiplier(gi)

    def policy_multiplier(self, gi):
        pivot = np.where(self.mult_until[gi] > self.clock, self.fixed["tea_pivot_multiplier"], 1)
        return fixed(pivot * (1 + .35 * self.policy[gi]))

    def run_ai(self):
        w = self.world
        if not np.any(self.sit_started & ~self.sit_ended):
            return
        traditionalist, outward, spiritualist = w.values
        values = np.clip(fixed(traditionalist * .12) - w.age3 * fixed(outward * .08) + fixed(spiritualist * .05), -25, 25)
        if self.legacy:
            enthusiast, tobacco_restrict, tobacco_muslim = 30, -35, -15
            bias_max, restrict_below, promote_above = 35, 35, 65
            biases = (enthusiast * w.policy_bias[0] - 25 * (w.pap | (self.incumbent == 2)),
                      enthusiast * w.policy_bias[1] - 20 * ((self.incumbent == 1) | w.wine[w.capital]),
                      tobacco_restrict * w.policy_bias[2] + tobacco_muslim * w.muslim + enthusiast * w.policy_bias[3])
        else:
            bias_max, restrict_below, promote_above = 45, 15, 80
            coffee = np.where(w.policy_tags[0], 40, np.where(w.policy_bias[0], 15, 0))
            tea = np.where(w.policy_tags[1], 45, np.where(w.policy_bias[1], 35, 0))
            tobacco = np.where(w.policy_tags[3], 40, np.where(w.policy_bias[3], 20, 0))
            tobacco_restrict = w.policy_tags[2] | w.policy_bias[2]
            biases = (coffee - 25 * (w.pap | (self.incumbent == 2)),
                      tea - 20 * ((self.incumbent == 1) | w.wine[w.capital]),
                      tobacco - 10 * tobacco_restrict - 10 * w.muslim)
        for gi in np.flatnonzero(self.sit_started & ~self.sit_ended):
            # One policy evaluation per country per year, with a stable phase
            # per country. Currency is an exogenous snapshot input.
            eligible = ((np.arange(len(w.size)) % 12 == self.clock % 12) & (w.political >= 35)
                        & (self.outcome[gi] == UNSET) & self.visible(gi) & (w.size > 0))
            score = np.where(self.ai_roll[gi] > 0, self.ai_roll[gi], 50) + np.clip(biases[gi], -35, bias_max) + values
            self.policy[gi, eligible] = np.select(
                (score[eligible] < restrict_below, score[eligible] > promote_above), (-1, 1), 0
            )

    def change_stance(self, gi, cid, amount):
        if self.outcome[gi, cid] == UNSET:
            self.stance[gi, cid] = np.clip(self.stance[gi, cid] + amount, -100, 100)

    def run_pivot_events(self):
        queue, self.pivot_queue = self.pivot_queue, []
        w, f = self.world, self.fixed
        for cid, gi in queue:
            if w.size[cid] == 0:
                continue
            other = 1 - gi
            yes, no = np.where(w.pivot_bias[:, cid], 3, 1)[[gi, other]]
            accept = self.rng.random() * (yes + no) < yes
            self.pivot_done[cid] = True
            if accept:
                if self.legacy or self.outcome[gi, cid] != -1:
                    self.incumbent[cid], self.since[cid] = gi + 1, self.clock
                    self.mult_until[gi, cid] = self.clock + f["tea_pivot_duration"]
                    self.pivots[gi] += 1
                    owned = w.owner == cid
                    self.x[other, owned] = fixed(self.x[other, owned] * f["tea_pivot_coffee_retain"])
                    retired = owned & (self.x[other] < EPS)
                    self.x[other, retired] = 0
                    self.spread_done[other, retired] = False
                    self.active[other] = self.active[other][self.x[other, self.active[other]] >= EPS]
                    nodes = np.flatnonzero(owned & (self.x[gi] >= EPS) & (self.f[gi] < 100))
                    self.pulse(gi, nodes, f["tea_pivot_tea_pulse"])
                    hot = nodes[self.x[gi, nodes] >= 20]
                    self.wake(gi, hot, self.policy_multiplier(gi), self.strength / 3)
                    self.recount(gi)
                    self.recount(other)
                self.change_stance(gi, cid, 15)
                self.change_stance(other, cid, -15)
            else:
                self.change_stance(other, cid, 15)
                self.change_stance(gi, cid, -15)

    def update_market(self, gi):
        w, f = self.world, self.fixed
        active = ((w.center >= 0) & ((self.mx[gi] > 0) | (self.mhot[gi] > 0)
                                     | (self.pending[gi] > 0) | self.morigin[gi]))
        self.net[gi].fill(0)
        self.neg[gi].fill(0)
        self.contact[gi].fill(0)
        if not active.any():
            return
        if not self.legacy:
            prev_mx = self.mx[gi].copy()
        prev = self.mx[gi, active]
        x, fatigue = prev, self.mf[gi, active]
        mania = 1
        if gi < 2:
            size = w.market_size[active]
            capped = (size > 0) & (self.cap[gi, w.center_owner[active]] < 100)
            mania_floor = f["market_stage3_fatigue_floor"]
            intensive = self.mhot45[gi, active] * 4
            mania = np.where(capped & (intensive < size),
                             fixed(fixed(intensive / np.maximum(size, 1)) * (1 - mania_floor)) + mania_floor, 1)
        floor = f["market_low_heat_fatigue_floor"]
        for _ in range(3):
            progress = fixed(np.clip((x - self.threshold) / 14, 0, 1))
            scale = fixed((fixed(smoothstep(progress) * (1 - floor)) + floor) * mania)
            x, fatigue = substep(x, fatigue, scale, self.market_dt, self.market_heps, self.threshold,
                                 cooling=f["market_natural_cooling_scale"])
        native = np.where(x < EPS, 0, x)
        per_hot = literal(3 * self.market_dt * f["market_count_per_location"])
        native = fixed(np.minimum(native + np.where(fatigue < 100, self.mhot[gi, active] * per_hot, 0), 100))
        native[native < EPS] = 0
        neg = np.zeros_like(native)
        cooling = native < prev
        if cooling.any():
            stage = fixed(native[cooling] * .01)
            sq, inverse = fixed(stage * stage), 1 - stage
            o2 = fixed(inverse * inverse)
            o4 = fixed(o2 * o2)
            coef = f["market_cooling_coefficient"]
            early = fixed(fixed(coef * sq) * inverse)
            late = fixed(fixed(fixed(fixed(literal(coef * 19683 / 64) * sq) * o4) * sq) * o4)
            weight = smoothstep(fixed(np.clip((stage - .2) / .1, 0, 1)))
            blend = fixed((1 - weight) * np.minimum(early, late)) + fixed(weight * late)
            loss = fixed(np.clip((prev[cooling] - native[cooling]) /
                                 literal(self.market_dt * f["market_cooling_delta_scale"]), 0, 1))
            neg[cooling] = fixed(fixed(loss * blend) * literal(-3 * self.market_dt))
        self.neg[gi, active] = neg
        self.contact[gi, active] = np.where(self.morigin[gi, active], 20, native)
        accepted = np.where(fatigue < 100, np.minimum(self.pending[gi, active], 100 - native), 0)
        self.pending[gi, active] = 0
        progress = fixed(np.clip((native - 20) / 80, 0, 1))
        self.net[gi, active] = (fixed(smoothstep(progress) * literal(3 * self.market_dt * f["market_heat_level_rate"]))
                                + neg + fixed(accepted * f["merchant_market_receipt_gain"]))
        self.mx[gi, active] = fixed(native + accepted)
        self.mf[gi, active] = fatigue
        if not self.legacy:
            crossed = (prev_mx < 60) & (self.mx[gi] >= 60) & (self.neg[gi] == 0) & (w.center >= 0)
            for mid in np.flatnonzero(crossed):
                cold = (w.market == mid) & (w.owner >= 0) & (self.x[gi] < EPS) & (self.f[gi] < 100)
                self.pulse(gi, np.flatnonzero(cold), .05)

    def pulse(self, gi, nodes, dose):
        if not len(nodes):
            return
        nodes = nodes[self.f[gi, nodes] < 100]
        new = np.unique(nodes, return_index=True, return_counts=True)
        unique, first, count = new
        arrived = (self.x[gi, unique] < EPS) & (dose * count >= EPS)
        self.x[gi, unique] = fixed(np.minimum(self.x[gi, unique] + dose * count, 100))
        self.active[gi] = np.concatenate((self.active[gi], unique[arrived][np.argsort(first[arrived])]))

    def coffee_origin(self):
        w = self.world
        age = self.clock - self.origin_month
        if 0 <= age < 300:
            eligible = self.yemen & (w.raw == 1) & w.muslim[w.owner]
            if self.origin_loc < 0:
                if self.pinned and (self.legacy or eligible[self.location_ids[self.pinned["location"]]]):
                    self.origin_loc = self.location_ids[self.pinned["location"]]
                    if not self.legacy:
                        self.origin_month = self.clock
                elif not self.pinned:
                    candidates = np.flatnonzero(eligible)
                    if len(candidates):
                        self.origin_loc = int(self.rng.choice(candidates))
                        self.origin_month = self.clock
                if self.origin_loc >= 0:
                    self.origin_record = dict(month=self.origin_month,
                                              location=self.static["location_ids"][self.origin_loc])
            if self.origin_loc >= 0 and eligible[self.origin_loc]:
                dose = literal(3 * self.fixed["origin_amount"] * self.fixed["endogenous_time_scale"])
                self.pulse(0, np.array([self.origin_loc]), dose)
        if age >= 300:
            self.origin_loc = -1
        if (self.legacy or self.origin_loc >= 0) and self.clock - self.origin_month >= self.fixed["origin_duration"]:
            self.coffee_done = True

    def exports(self, gi):
        w = self.world
        produced = (w.produced & (1 << gi)) != 0
        if gi == 0 and not (self.origin_loc >= 0 or self.coffee_done):
            produced.fill(False)
        source = (w.center >= 0) & ((self.contact[gi] >= 20) | produced | (self.outcome[gi, w.center_owner] == 1))
        dest = (w.center_owner >= 0) & (self.f[gi, w.center] < 100)
        if not self.legacy and gi == 1 and self.current_year() < 1600:
            dest &= ~self.tea_export_delayed[w.center]
        ids = w.routes[gi]
        ids = ids[source[w.src[ids]] & dest[w.dst[ids]]]
        self.export_hits(gi, ids)
        if gi == 1 and not self.legacy:
            self.tea_we_fallback()

    def export_hits(self, gi, ids):
        if not len(ids):
            return
        w = self.world
        dst = w.dst[ids]
        loc = w.center[dst]
        cap = w.trade_capacity[ids]
        rate, dose, receipt = (.10, 1.6, .35) if self.legacy else EXPORT_CONTACT[GOODS[gi]]
        if self.direct_rate is not None:
            rate = self.direct_rate
        effort = fixed(cap * rate)
        if self.legacy:
            direct = w.cargo[ids] == gi
            effort = np.where(direct, effort, fixed(np.minimum(cap, self.spill_cap) * self.spill_rate))
        barrier = np.minimum(self.sub[gi, w.owner[loc]] + self.wine_barrier * (w.wine[loc] & self.wine_sensitive[gi]),
                             self.fixed["preemption_subthreshold_cap"]) if gi < 2 else 0
        effort = fixed(fixed(effort * w.remote[gi, loc]) / (1 + barrier))
        probability = np.minimum(fixed(effort * 100 / (1 + fixed(effort * .5))), 100)
        hit = self.rng.random(len(ids)) * 100 < probability
        if self.legacy:
            # Direct exports retain their own rolls after a spillover hit.
            spill_hit = np.flatnonzero(hit & ~direct)
            hit[spill_hit] = False
            hit[spill_hit[first_indices(dst[spill_hit])]] = True
        self.pulse(gi, loc[hit], dose)
        np.add.at(self.pending[gi], dst[hit], receipt)
        self.pending[gi, dst[hit]] = fixed(self.pending[gi, dst[hit]])

    def current_year(self):
        w = self.world
        year, month = map(int, w.date.split("-")[:2])
        return year + (month - 1 + self.clock - w.month) // 12

    def tea_we_fallback(self):
        w = self.world
        year = self.current_year()
        for index, (first, last, *_geography) in enumerate(TEA_WESTERN_EUROPE):
            if self.tea_fallback_done[index] or not first <= year < last:
                continue
            nodes, preferred = self.tea_fallback_regions[index]
            if np.any(self.x[1, nodes] >= 20):
                self.tea_fallback_done[index] = True
                continue
            ready = (w.owner >= 0) & (self.f[1] < 100)
            target = next((node for node in preferred if ready[node]), None)
            if target is None:
                if not len(nodes):
                    continue
                candidates = nodes[ready[nodes] & self.coastal[nodes]]
                if not len(candidates):
                    continue
                target = self.rng.choice(candidates)
            self.pulse(1, np.array([target]), 1.2)
            market = w.market[target]
            if market >= 0 and w.center[market] >= 0:
                self.pending[1, market] = fixed(self.pending[1, market] + 2.0)

    def wake(self, gi, sources, multiplier, strength, rank=None, previous_active=None):
        """One successful wake per neighbor, in active-list then neighbor order."""
        if not len(sources) or not self.neighbors.shape[1]:
            return
        w = self.world
        candidates = self.neighbors[sources]
        eligible = (w.owner[candidates] >= 0) & (self.x[gi, candidates] < EPS) & (self.f[gi, candidates] < 100)
        if rank is not None:
            # A node that retired in this walk was still warm until its own turn.
            eligible &= (rank[candidates] < rank[sources, None]) | (rank[candidates] < 0)
        rows, cols = np.nonzero(eligible)
        targets = candidates[rows, cols]
        first = first_indices(targets)
        targets = targets[first]
        ignition = fixed(fixed(strength * w.affinity[gi, targets]) * multiplier[w.owner[targets]])
        ignited = ignition >= EPS
        self.x[gi, targets[ignited]] = ignition[ignited]
        spread = np.ones(len(sources), dtype=bool)
        spread[rows[first][ignited]] = False
        if rank is not None:
            self.spread_done[gi, sources[spread]] = True
            nodes = targets[ignited]
            # Retired then rewoken entries retain their original queue slot.
            self.active[gi] = np.concatenate((previous_active[self.x[gi, previous_active] >= EPS],
                                              nodes[rank[nodes] < 0]))
        else:
            self.active[gi] = np.concatenate((self.active[gi], targets[ignited]))

    def service(self, gi):
        w, f = self.world, self.fixed
        self.mhot[gi].fill(0)
        self.mhot45[gi].fill(0)
        previous = self.active[gi]
        if not len(previous):
            return
        owner = w.owner[previous]
        valid = owner >= 0
        retired = previous[~valid]
        self.x[gi, retired] = 0
        self.spread_done[gi, retired] = False
        nodes, owner = previous[valid], owner[valid]
        old = self.x[gi, nodes]
        x, fatigue = old, self.f[gi, nodes]
        affinity = w.affinity[gi, nodes]
        mult = self.mult[gi, owner]
        cap, scale = self.cap[gi, owner], self.fscale[gi, owner]
        barrier = np.minimum(self.sub[gi, owner] + self.wine_barrier * (w.wine[nodes] & self.wine_sensitive[gi]),
                             f["preemption_subthreshold_cap"]) if gi < 2 else 0
        if gi == 0:
            norm = fixed(affinity / 2)
            scale = fixed(scale * norm)
            scale = np.where((old >= 20) & (norm < 1), fixed(scale * f["coffee_hot_fatigue_multiplier"]), scale)
        power = fixed(affinity * mult)
        gain = fixed(power / (1 + barrier)) if gi < 2 else power
        for _ in range(2):
            x, fatigue = substep(x, fatigue, scale, self.dt, self.heps, self.threshold,
                                 gain=gain, cap=cap, barrier=barrier, uncapped=gi == 2)
        market = w.market[nodes]
        dose = np.where(fatigue >= 100, self.neg[gi, market], self.net[gi, market])
        base = fixed(x + fixed(gain * dose))
        receptive = np.flatnonzero((old < 20) & (fatigue < 100))
        rank = np.full(len(w.owner), -1, dtype=np.int32)
        order = np.arange(len(nodes), dtype=np.int32)
        rank[nodes] = order
        if len(receptive) and self.neighbors.shape[1]:
            n_rank = rank[self.neighbors[nodes[receptive]]]
            before = (n_rank >= receptive[:, None])
            read_rank = np.maximum(0, n_rank)
            adjacency = fixed(fixed(self.strength * affinity[receptive]) * mult[receptive])
            # Only pass-order dependencies matter. Earlier threshold rises
            # can help later nodes, while earlier drops remove their contact.
            old_hot, new_hot = old >= 20, base >= 20
            conditional = (base[receptive] < 20) & (base[receptive] + adjacency >= 20 - 1e-8)
            later_hot = before & old_hot[read_rank]
            earlier = ~before & (n_rank >= 0)
            adjacent = np.any(later_hot | (earlier & new_hot[read_rank]), axis=1)
            newly_hot = conditional & adjacent
            while newly_hot.any():
                new_hot[receptive[newly_hot]] = True
                updated = np.any(later_hot | (earlier & new_hot[read_rank]), axis=1)
                newly_hot = conditional & updated & ~adjacent
                adjacent = updated
            base[receptive] += adjacency * adjacent
        heat = fixed(np.clip(base, 0, 100))
        dead = heat < EPS
        heat[dead] = 0
        self.x[gi, nodes] = heat
        self.f[gi, nodes] = fatigue
        self.spread_done[gi, nodes[dead]] = False
        hot = heat >= 20
        hot_nodes = nodes[hot]
        if gi == 2 and not self.tobacco_arrived and self.old_world[hot_nodes].any():
            self.tobacco_arrived = True
            self.sit_age[gi] = self.sit_quiet[gi] = 0
        market_counts = self.mhot[gi]
        hot_market = market[hot & (market >= 0)]
        market_counts[:] = np.bincount(hot_market, minlength=len(market_counts))
        if gi < 2:
            self.mhot45[gi] = np.bincount(market[(heat >= 45) & (market >= 0)], minlength=len(market_counts))
        sources = hot_nodes[~self.spread_done[gi, hot_nodes]]
        self.active[gi] = nodes[~dead]
        self.wake(gi, sources, self.mult[gi], self.strength, rank=rank, previous_active=nodes)
        self.recount(gi)

    def situations(self):
        hot = self.hot20.any(axis=1)
        running = self.sit_started & ~self.sit_ended
        self.sit_age[running] += 1
        self.sit_quiet[running] = np.where(hot[running], 0, self.sit_quiet[running] + 1)
        endings = running & (self.sit_age >= 240) & (self.sit_quiet >= 24) & (self.coffee_done, True, self.tobacco_arrived)
        for gi in np.flatnonzero(endings):
            settle = self.wave_seen[gi] & (self.outcome[gi] == UNSET) & (self.world.size > 0)
            if not self.legacy:
                settle &= self.hot20[gi] == 0
            self.resolve(gi, settle)
            self.policy[gi].fill(0)
        self.sit_ended |= endings
        self.sit_started |= hot

    def step(self):
        self.clock += 1
        self.run_pivot_events()
        gi = (self.clock - 1) % 3
        self.update_country(gi)
        self.update_market(gi)
        if gi == 0:
            self.coffee_origin()
        self.exports(gi)
        self.service(gi)
        self.situations()
        self.run_ai()

    def frame(self):
        w = self.world
        regions = np.asarray(self.static["subcontinent"])
        present = w.size > 0
        outcomes = {str(key): [None if value == UNSET else int(value) for value in self.outcome[:, cid]]
                    for key, cid in self.country_ids.items() if present[cid]}
        tags = {tag: self.outcome[:, cid] for cid, tag in w.tags.items() if present[cid] and tag in MAJOR_TAGS}
        world, subcontinent, majors = {}, {}, {}
        for gi, good in enumerate(GOODS):
            x, fatigue = self.x[gi, :-1], self.f[gi, :-1]
            counts = {str(code): int(np.count_nonzero(self.outcome[gi, present] == code)) for code in OUTCOMES}
            heated = int(np.count_nonzero(x))
            world[good] = dict(hot20=int(np.count_nonzero(x >= 20)), f_gt0=int(np.count_nonzero(fatigue > 0)),
                               resolved=counts, active_heat_locations=heated, heat_coverage=heated,
                               land_fraction_with_heat=heated / len(x),
                               hot_countries=int(np.count_nonzero(self.hot20[gi, present])),
                               resolved_countries=sum(counts.values()))
            subcontinent[good] = {}
            for region in sorted(set(self.static["subcontinent"]) - {None}):
                mask = regions == region
                subcontinent[good][region] = dict(hot20=int(np.count_nonzero(x[mask] >= 20)),
                                                  f_gt0=int(np.count_nonzero(fatigue[mask] > 0)))
            majors[good] = {tag: None if value[gi] == UNSET else int(value[gi]) for tag, value in tags.items()}
        return dict(date=w.date, month=self.clock, world=world, subcontinent=subcontinent, major_tags=majors,
                    tea_pivot_total=int(self.pivots[1]), coffee_pivot_total=int(self.pivots[0]),
                    coffee_origin_month=self.origin_record["month"] if self.origin_record else None,
                    coffee_origin_loc=self.static["location_ids"][self.origin_loc] if self.origin_loc >= 0 else None,
                    heat={good: self.x[i, :-1].tolist() for i, good in enumerate(GOODS)}, country_outcomes=outcomes)

    def run(self):
        frames = []
        for index, frame in enumerate(self.trace_frames):
            if index:
                # The save is a sample at the boundary. Publish the maps
                # against that date's ownership, so joins match the carrier.
                while self.clock < frame["month"] - 1:
                    self.step()
                self.load_world(frame)
            while self.clock < frame["month"]:
                self.step()
            frames.append(self.frame())
        return dict(schema=REPLAY_SCHEMA, archive=self.archive, ruleset=self.ruleset, seed=self.seed,
                    parameters=dict(direct_rate=self.direct_rate, spill_rate=self.spill_rate, spill_cap=self.spill_cap),
                    config_sha256=hashlib.sha256(CONFIG.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                    coffee_origin=self.origin_record, pinned_origin=bool(self.pinned),
                    limitations=LIMITATIONS if self.legacy else (*LIMITATIONS,
                        "Frozen trade traces omit Tobacco temporary demand and the resulting EU5 AI trade response."),
                    location_names=self.static["names"], frames=frames)


def error_metrics(actual, expected):
    differences = np.asarray(actual, dtype=float) - np.asarray(expected, dtype=float)
    if not len(differences):
        return dict(samples=0, mae=None, rmse=None, bias=None)
    return dict(samples=len(differences), mae=float(np.abs(differences).mean()),
                rmse=float(np.sqrt((differences ** 2).mean())), bias=float(differences.mean()))


def compare_truth(replay, truth):
    if truth["schema"] != TRUTH_SCHEMA or truth["archive"] != replay["archive"]:
        raise ValueError("Ground truth schema or archive does not match replay")
    frames = {f["date"]: f for f in truth["frames"]}
    matched = [(f, frames[f["date"]]) for f in replay["frames"] if f["date"] in frames]
    if not matched:
        raise ValueError("Replay and ground truth have no dates in common")

    def metric(read, samples=matched):
        pairs = [(read(sim), read(real)) for sim, real in samples]
        pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
        return error_metrics(*zip(*pairs)) if pairs else error_metrics([], [])

    world, regions, majors = {}, {}, {}
    for good in GOODS:
        world[good] = {field: metric(lambda f: f["world"][good].get(field)) for field in ("hot20", "f_gt0")}
        world[good]["resolved"] = {str(code): metric(lambda f: f["world"][good]["resolved"].get(str(code))) for code in OUTCOMES}
        names = {name for _, real in matched for name in real["subcontinent"][good]}
        regions[good] = {name: {field: metric(lambda f: f["subcontinent"][good].get(name, {}).get(field))
                                for field in ("hot20", "f_gt0")} for name in sorted(names)}
        majors[good] = {}
        for tag in MAJOR_TAGS:
            pairs = [(sim["major_tags"][good][tag], real["major_tags"][good][tag]) for sim, real in matched
                     if tag in sim["major_tags"][good] and tag in real["major_tags"][good]]
            if pairs:
                agree = sum(a == b for a, b in pairs)
                majors[good][tag] = dict(samples=len(pairs), matches=agree, accuracy=agree / len(pairs),
                                         final_simulated=pairs[-1][0], final_observed=pairs[-1][1])
    origin = replay.get("coffee_origin")
    recorded = truth.get("coffee_origin")
    return dict(matched_dates=len(matched), world=world, subcontinent=regions, major_tags=majors,
                pivots={good: metric(lambda f: f[good + "_pivot_total"]) for good in GOODS[:2]},
                coffee_origin=dict(simulated=origin, observed=recorded,
                                   month_error=origin["month"] - recorded["month"] if origin and recorded else None,
                                   location_matches=origin["location"] == recorded["location"] if origin and recorded else None))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path, default=TRACE)
    parser.add_argument("--ruleset", choices=RULESETS, default="current")
    seeds = parser.add_mutually_exclusive_group()
    seeds.add_argument("--seed", type=int, default=1)
    seeds.add_argument("--seeds", help="Comma-separated seed list")
    parser.add_argument("--direct-rate", type=float,
                        help="Override the export hazard rate for all goods (coffee .035, tea .060, tobacco .75;"
                             " legacy .10)")
    parser.add_argument("--spill-rate", type=float, default=.015, help="Legacy spillover rate")
    parser.add_argument("--spill-cap", type=float, default=3, help="Legacy spillover capacity cap")
    parser.add_argument("--pin-origin", action="store_true")
    parser.add_argument("--out-json", type=Path)
    parser.add_argument("--compare-truth", type=Path)
    args = parser.parse_args(argv)
    try:
        seeds = [int(seed) for seed in args.seeds.split(",")] if args.seeds is not None else [args.seed]
    except ValueError:
        parser.error("--seeds expects comma-separated integers")
    if min(seeds) < 0 or len(seeds) != len(set(seeds)):
        parser.error("seeds must be unique nonnegative integers")
    rates = [rate for rate in (args.direct_rate, args.spill_rate, args.spill_cap) if rate is not None]
    if not np.all(np.isfinite(rates)) or min(rates) < 0:
        parser.error("export rates and cap must be finite and nonnegative")
    trace = read_json(args.trace)
    truth = read_json(args.compare_truth) if args.compare_truth else None
    for seed in seeds:
        started = perf_counter()
        result = Replay(trace, args.ruleset, seed, args.direct_rate, args.spill_rate, args.spill_cap,
                        pin=args.pin_origin).run()
        elapsed = perf_counter() - started
        if truth:
            result["backtest"] = compare_truth(result, truth)
            print("World hot20 MAE " + ", ".join(f"{good}={metrics['hot20']['mae']:.1f}"
                                                   for good, metrics in result["backtest"]["world"].items()))
        path = args.out_json or OUTPUT / f"{args.ruleset}-{seed}.json.gz"
        if args.out_json and len(seeds) > 1:
            suffix = "".join(path.suffixes[-2:]) if path.name.endswith(".json.gz") else path.suffix
            stem = path.name.removesuffix(suffix) if suffix else path.name
            path = path.with_name(f"{stem}-{seed}{suffix}")
        write_json(path, result)
        print(f"Seed {seed} simulated {result['frames'][-1]['month']} months in {elapsed:.2f}s. Wrote {path}.", flush=True)


if __name__ == "__main__":
    main()
