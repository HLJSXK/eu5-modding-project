"""Three-layer diffusion on dynamic worlds, using the original FIFO/x core.

The rule controller holds only good/country/market state. Monthly diagnostic
scans, parent labels and K cases are explicitly separate from simulated state.
"""
from __future__ import annotations

from collections import defaultdict, deque
from copy import deepcopy
from dataclasses import dataclass
import math
import random

import numpy as np

from .core import Params, Simulation
from .graph import MapGraph
from .worlds import canonical_hash, weighted_means, foreign_merchants
from .conditional import ConditionalEvaluator
from .acceptance import RunMetrics

GOODS = ("coffee", "tea", "tobacco")
COUNTRY_CAP_MODE = "country_incumbency_cap"
PREEMPTION_MODES = ("legacy", "capacity_ceiling", "capacity_hysteresis", COUNTRY_CAP_MODE)
SUBTHRESHOLD_MODES = ("capacity_hysteresis", COUNTRY_CAP_MODE)
FIT_PARAMS = ("p", "rho", "lambda_contact", "lambda_ownership", "preemption", "internal_rate")
PARAM_LIMITS = {"rho":(0,1),"p":(0,1),"delta":(0,100),"hold_T":(0,12000),
                "decay_factor":(0,1),"habit_floor":(0,1),"theta":(.001,100),
                "lambda_contact":(0,300),"lambda_ownership":(0,300),"contact_amount":(0,100),"preemption":(0,10),
                "internal_rate":(0,1)}


def validate_params(values):
    for name,value in values.items():
        if (name not in PARAM_LIMITS or isinstance(value,bool) or not isinstance(value,(int,float))
                or not math.isfinite(value) or not PARAM_LIMITS[name][0]<=value<=PARAM_LIMITS[name][1]
                or (name=="hold_T" and int(value)!=value)):
            raise ValueError("invalid shared parameter: "+name)
    return {k:int(v) if k=="hold_T" else v for k,v in values.items()}


def validate_fit_params(values):
    if set(values) - set(FIT_PARAMS):
        raise ValueError("only six historical fit parameters may vary: " + ", ".join(FIT_PARAMS))
    return validate_params(values)


def model_params(config):
    return {**{k:v for k,v in config.get("fixed", {}).items() if k in PARAM_LIMITS}, **config["params"]}


def event_weight(event, intensity, front=False, blocked=False, *, weights):
    """Stage/kind weights depend only on current state, never geography/date."""
    if event["kind"] == "spread":
        return (weights["spread_front"] if front else 1.)*(weights["spread_low"] if intensity < 45 else weights["spread_high"])
    if event["kind"] == "impact":
        return (weights["impact_high"] if intensity >= 45 else weights["impact_low"])*(weights["impact_blocked"] if blocked else 1.)
    return 1.


def simulation_graph(graph):
    """Copy mutable containers, share immutable geography/raster evidence.

    Structural runs never edit adjacency tuples, coordinates, names or static
    attribute columns. Dynamic columns and road weights are replaced outright.
    """
    return MapGraph(incoming=list(graph.incoming),outgoing=list(graph.outgoing),
                    in_weight=list(graph.in_weight) if graph.in_weight is not None else None,
                    owner=list(graph.owner) if graph.owner is not None else None,
                    group_names=list(graph.group_names) if graph.group_names else None,
                    names=graph.names,coords=graph.coords,attrs=dict(graph.attrs),meta=dict(graph.meta))


def opening_values(good,graph,state,config):
    values={}
    for row in config.get("initial_customs",{}).get(good,()):
        columns=graph.attrs
        for key in row["where"]:
            if key not in columns:
                raise ValueError("unknown opening-custom attribute: "+key)
        for v in range(graph.n):
            if all(columns[key][v] in (val if isinstance(val,list) else [val]) for key,val in row["where"].items()):
                values[v]=max(values.get(v,0.),float(row["value"]))
    return list(values.items())


class RuleSimulation(Simulation):
    def __init__(self, graph, params, good, controller):
        self.good, self.controller = good, controller
        self.calendar_fifo = controller.calendar_fifo
        self.any_hot_adjacency=controller.config['fixed'].get('any_hot_adjacency',good=='coffee' and controller.config['fixed'].get('coffee_any_hot_adjacency',False))
        self.coffee_any_hot_adjacency=self.any_hot_adjacency # legacy interface for archived observers
        if not isinstance(self.any_hot_adjacency,bool):raise ValueError('any-hot switch must be boolean')
        if self.any_hot_adjacency and (params.p<=0 or not self.calendar_fifo or not controller.config['fixed'].get('local_excitable',False)):raise ValueError('any-hot prototype requires positive p and local calendar mode')
        self.any_hot_J=float(controller.config['fixed'].get('any_hot_J',controller.config['fixed'].get('coffee_any_hot_J',.18)))
        if self.any_hot_adjacency and (not math.isfinite(self.any_hot_J) or self.any_hot_J<=0):raise ValueError('any-hot J must be positive and finite')
        self.sender_snapshot=None;self.sender_snapshot_month=None;self.adjacency_sample=None
        self.any_hot_audit=dict(services=0,neighbor_checks=0,positive_services=0,offered_total=0.)
        fixed = controller.config['fixed']
        self.market_internal_mode = fixed.get('market_internal_mode', 'legacy')
        if self.market_internal_mode not in ('legacy', 'count', 'dynamic'):
            raise ValueError('market_internal_mode must be legacy, count or dynamic')
        self.market_count_threshold = float(fixed.get('market_count_threshold', 20.))
        self.market_count_per_location = float(fixed.get('market_count_per_location', .001))
        self.endogenous_time_scale = float(fixed.get('endogenous_time_scale', 1.))
        if not math.isfinite(self.endogenous_time_scale) or not 0 < self.endogenous_time_scale <= 1:
            raise ValueError('endogenous_time_scale must be finite and in(0,1]')
        if self.endogenous_time_scale != 1. and not (self.calendar_fifo and fixed.get('local_excitable',False) and self.market_internal_mode=='dynamic' and self.any_hot_adjacency):
            raise ValueError('endogenous time scaling requires current calendar/local/dynamic/any-hot model')
        self.market_time_scale = float(fixed.get('market_time_scale', 1.))
        if self.endogenous_time_scale != 1.:self.market_time_scale *= self.endogenous_time_scale
        if 'market_excitable_T' in fixed:
            raise ValueError('Retired mistaken market T setting; use its archived source for reproduction')
        self.market_natural_cooling_scale = float(fixed.get('market_natural_cooling_scale', 1.))
        if not math.isfinite(self.market_natural_cooling_scale) or not 0 <= self.market_natural_cooling_scale <= 1:
            raise ValueError('market natural cooling scale must be in [0,1]')
        self.market_low_heat_fatigue_floor = fixed.get('market_low_heat_fatigue_floor', 1.)
        if (type(self.market_low_heat_fatigue_floor) not in (int, float)
                or not 0 < self.market_low_heat_fatigue_floor <= 1.):
            raise ValueError('Low-heat market fatigue floor must be in (0, 1]')
        if self.market_low_heat_fatigue_floor != 1. and (
                self.market_internal_mode != 'dynamic'
                or not 0 < 100*fixed.get('local_excitable_T', 0.) < fixed.get('theta', 0.)):
            raise ValueError('Low-heat market fatigue scaling requires dynamic market thresholds')
        self.preemption_mode = fixed.get('preemption_mode', 'legacy')
        if self.preemption_mode not in PREEMPTION_MODES:
            raise ValueError('unknown preemption_mode: ' + str(self.preemption_mode))
        self.preemption_subthreshold_cap = float(fixed.get('preemption_subthreshold_cap', .55))
        if not math.isfinite(self.preemption_subthreshold_cap) or self.preemption_subthreshold_cap < 0.:
            raise ValueError('preemption_subthreshold_cap must be finite and nonnegative')
        self.market_stage3_fatigue_floor = fixed.get('market_stage3_fatigue_floor')
        if self.market_stage3_fatigue_floor is not None:
            if (isinstance(self.market_stage3_fatigue_floor, bool)
                    or not isinstance(self.market_stage3_fatigue_floor, (int, float))
                    or not 0. < float(self.market_stage3_fatigue_floor) <= 1.
                    or self.market_internal_mode != 'dynamic'):
                raise ValueError('Market Stage-3 fatigue floor requires dynamic market and value in (0, 1]')
            self.market_stage3_fatigue_floor = float(self.market_stage3_fatigue_floor)
        if self.market_natural_cooling_scale != 1. and self.market_internal_mode != 'dynamic':
            raise ValueError('non-unit market natural cooling requires dynamic market')
        if not math.isfinite(self.market_time_scale) or self.market_time_scale <= 0:
            raise ValueError('market time scale must be positive and finite')
        if self.market_time_scale != 1. and self.market_internal_mode != 'dynamic':
            raise ValueError('non-unit market time scale requires dynamic market')
        if self.market_internal_mode in ('count', 'dynamic'):
            if not (self.calendar_fifo and fixed.get('local_excitable', False)):
                raise ValueError('count market input requires local calendar mode')
            if not math.isfinite(self.market_count_threshold) or not 0 < self.market_count_threshold <= 100:
                raise ValueError('market count threshold must be in (0,100]')
            if not math.isfinite(self.market_count_per_location) or self.market_count_per_location < 0:
                raise ValueError('market count increment must be finite and nonnegative')
        readers = fixed.get('contact_market_readers', {})
        if not isinstance(readers, dict) or any(g not in GOODS for g in readers):
            raise ValueError('contact market readers must map known goods')
        self.contact_market_reader = readers.get(good, 'shared_market')
        if self.contact_market_reader not in ('shared_market', 'market_x'):
            raise ValueError('unknown contact market reader')
        if self.contact_market_reader == 'market_x' and self.market_internal_mode != 'dynamic':
            raise ValueError('market_x contact reader requires dynamic market')
        self.market_hot_count = np.zeros(len(controller.timeline.market_names), dtype=np.int64)
        self.market_strength = np.zeros(len(self.market_hot_count))
        self.market_output_curve = fixed.get('market_output_curve', 'level')
        self.market_phase_gain = float(fixed.get('market_phase_gain', .20))
        if self.market_output_curve not in ('level','phase_delta','phase_bounded','phase_late_blend'):
            raise ValueError('market output curve must be level, phase_delta, phase_bounded or phase_late_blend')
        if self.market_output_curve in ('phase_delta','phase_bounded','phase_late_blend'):
            if self.market_internal_mode != 'dynamic':raise ValueError('phase curve requires dynamic market')
            if not math.isfinite(self.market_phase_gain) or self.market_phase_gain <= 0:raise ValueError('phase gain must be positive and finite')
        self.market_cooling_coefficient = float(fixed.get('market_cooling_coefficient',96.))
        self.market_cooling_delta_scale = float(fixed.get('market_cooling_delta_scale',.01))
        if self.market_output_curve in ('phase_bounded','phase_late_blend'):
            if not math.isfinite(self.market_cooling_coefficient) or self.market_cooling_coefficient<=0:raise ValueError('cooling coefficient must be positive and finite')
            if not math.isfinite(self.market_cooling_delta_scale) or self.market_cooling_delta_scale<=0:raise ValueError('cooling delta scale must be positive and finite')
        self.market_positive_output = fixed.get('market_positive_output', 'phase_delta')
        self.market_heat_level_rate = float(fixed.get('market_heat_level_rate', .6))
        if self.market_positive_output not in ('phase_delta', 'heat_level'):
            raise ValueError('Unknown positive market output mode')
        if self.market_positive_output == 'heat_level':
            if self.market_output_curve != 'phase_late_blend' or not math.isfinite(self.market_heat_level_rate) or self.market_heat_level_rate <= 0:
                raise ValueError('Heat-level output requires phase_late_blend and positive finite rate')
        self.market_heat_rise_per_month=float(fixed.get('market_heat_rise_per_month',0.))
        if not math.isfinite(self.market_heat_rise_per_month) or self.market_heat_rise_per_month<0:
            raise ValueError('Market heat rise must be finite and nonnegative')
        if self.market_heat_rise_per_month and self.market_positive_output!='heat_level':
            raise ValueError('Heat rise limiter requires heat-level positive output')
        self.market_response_heat=np.zeros(len(self.market_hot_count))
        self.market_native_positive = np.zeros(len(self.market_hot_count))
        self.market_native_cooling = np.zeros(len(self.market_hot_count))
        self.market_delta = np.zeros(len(self.market_hot_count))
        self.market_strength_month = None
        self.market_x = np.zeros(len(self.market_hot_count))
        self.market_fatigue = np.zeros(len(self.market_hot_count))
        self.merchant_location_pulse = fixed.get('merchant_location_pulse')
        if 'merchant_location_pulse' in fixed and (
                not fixed.get('local_excitable', False)
                or type(self.merchant_location_pulse) not in (int, float)
                or not 0 < self.merchant_location_pulse < min(100*fixed['local_excitable_T'], fixed['theta'])):
            raise ValueError('Merchant location pulse requires local excitation and a positive subcritical dose')
        self.merchant_market_pulse=float(fixed.get('merchant_market_pulse',0.))
        self.market_receipts_active = bool(self.merchant_market_pulse or controller.domestic_market_relay
                                          or controller.capital_ownership_relay)
        if controller.capital_ownership_relay:
            self.ownership_calls = defaultdict(int)
            self.ownership_acceptances = defaultdict(int)
        self.merchant_market_wake=bool(fixed.get('merchant_market_wake',False))
        self.merchant_market_live_source = fixed.get('merchant_market_live_source', False)
        if not isinstance(self.merchant_market_live_source, bool):
            raise ValueError('Invalid merchant live-source flag')
        if self.merchant_market_live_source and not (
                0 < self.merchant_market_pulse < min(100*fixed['local_excitable_T'], fixed['theta'])
                and not self.merchant_market_wake):
            raise ValueError('Accumulating receipts require a subcritical per-return dose and wake off')
        self.merchant_contact_reader = ('native_market_x_or_origin' if self.merchant_market_live_source
                                        else 'market_marker' if fixed.get('market_tradition', False)
                                        else self.contact_market_reader)
        self.merchant_market_receipt_gain=float(fixed.get('merchant_market_receipt_gain',self.market_phase_gain))
        if not math.isfinite(self.merchant_market_receipt_gain) or self.merchant_market_receipt_gain<=0:raise ValueError('Invalid merchant receipt gain')
        if not math.isfinite(self.merchant_market_pulse) or self.merchant_market_pulse<0:raise ValueError('Invalid merchant market pulse')
        if self.market_receipts_active and not (self.calendar_fifo and self.market_internal_mode=='dynamic' and fixed.get('local_excitable',False) and fixed.get('market_tradition',False)):raise ValueError('Merchant market receipt requires dynamic calendar model')
        if self.merchant_market_wake and not self.merchant_market_pulse:raise ValueError('Wake requires merchant market receipt')
        self.merchant_market_pending={}
        self.merchant_market_ledger=[]
        self.merchant_market_sequence=0
        self.merchant_seen_countries=set()
        self.merchant_month_seen_countries=set()
        self.merchant_europe_receipt_seen=False
        self.merchant_evidence_catalog={}
        self.merchant_batch_records={}
        self.merchant_native_strength=np.zeros(len(self.market_hot_count))
        self.merchant_external_strength=np.zeros(len(self.market_hot_count))
        self.merchant_external_delta=np.zeros(len(self.market_hot_count))
        self.market_tradition=bool(fixed.get('market_tradition',False))
        if self.market_tradition and self.market_internal_mode!='dynamic':raise ValueError('Market tradition requires dynamic markets')
        origin_ids=controller.config.get('origin_markets',{}).get(good,[]) if self.market_tradition else []
        if len(set(origin_ids))!=len(origin_ids) or any(m not in controller.timeline.market_names for m in origin_ids):raise ValueError('Invalid stable origin market IDs')
        self.origin_market_mask=np.array([m in origin_ids for m in controller.timeline.market_names],dtype=bool)
        self.market_marker=self.origin_market_mask.copy()
        self.market_fatigue[self.origin_market_mask]=1.
        self.origin_node_mask=np.zeros(graph.n,dtype=bool)

        self.market_drive = np.zeros(len(self.market_hot_count))
        self.market_actual_drive = np.zeros(len(self.market_hot_count))
        self.calendar_service_audit = []
        self._calendar_served = set()
        self.zones = dict(params.initial_values) if "R1" not in controller.rollbacks else {}
        if self.market_tradition and self.zones:raise ValueError("Market tradition replaces all fixed location customs")
        self.zone_mask = np.array([v in self.zones for v in range(graph.n)])
        if self.zones:
            graph.incoming = [tuple(u for u in incoming if u not in self.zones) for incoming in graph.incoming]
            graph.outgoing = [() if v in self.zones else out for v,out in enumerate(graph.outgoing)]
        self.zone_rejected_inputs = 0
        self.zone_adjacency_arrivals = 0
        self.zone_values_constant = True
        self.clock_history, self.clock_current = [], {}
        self.arrival_kind = [None] * graph.n
        self.direct_kind = "opening"
        self.nonlocal_log = []
        self.arrivals_this_month = []
        self.internal_logged = set()
        self.land_speeds = []
        self.task_terms = None
        # First-membership ancestry is diagnostic only; never read by rules.
        self.fact_ancestry = {}
        self.market_evidence, self.country_evidence = defaultdict(set), defaultdict(set)
        self.direct_evidence = set()
        self.distance_signature = None
        self.distance_cache = None
        if self.preemption_mode != COUNTRY_CAP_MODE:
            self.ever_stage3 = np.zeros(graph.n, dtype=bool)
        super().__init__(graph, params)
        self.direct_kind = None
        # All countries in the timeline have stable slots, including unborn ones.
        extra = len(controller.timeline.country_names) - self.ng
        for name, default in (("deadline", -1), ("decay_start", -1), ("finished_month", -1), ("S", 1.),
                              ("decaying", False), ("finished", False), ("habit", params.habit_floor)):
            getattr(self, name).extend([default] * extra)
        self.members_of.extend([[] for _ in range(extra)])
        self.ng += extra
        self.entries = {v: 0 for v, t in enumerate(self.arrival) if t >= 0}
        self.wave_start = None
        self.first_wave_start = None
        self.spreading = False
        self.contact_started = False
        self.wave_end = None
        # Single-wave diagnosis: one wave per good, no per-country mid-wave ebb.
        # The whole country set ebbs together once the wave window closes.
        self.uniform_ebb = bool(controller.config["fixed"].get("uniform_ebb", False))
        self.allow_wave_reopen = bool(controller.config["fixed"].get("allow_wave_reopen", not self.uniform_ebb))
        self.renew_cursor = self.ng
        self.wake_cursor = self.n
        self.cleanup_pending = False
        self.waves = []
        self.seen_pairs = set()
        self.seen_ownership = set()
        self.source_market = None
        self.origin_node = None
        self.origin_month = round((controller.origin_year - 1337) * 12)
        self.contact_rng = random.Random(canonical_hash([controller.seed, good, "contact"]))
        self.ownership_rng = random.Random(canonical_hash([controller.seed, good, "ownership"]))
        self.origin_rng = random.Random(canonical_hash([controller.seed, good, "origin"]))
        self.origin_groups = None
        self.external_stage2 = None
        self.capital_stage2 = {}  # Diagnostic observations only; never read by propagation.
        self.shared_country = np.zeros(self.ng)
        self.shared_country_fatigue = np.zeros(self.ng)
        self._fatigue_sums = np.zeros(self.ng)
        self.shared_market = np.zeros(len(controller.timeline.market_names))
        self.shared_open_country = np.zeros(self.ng)
        self.shared_open_market = np.zeros(len(self.shared_market))
        sizes = [self.ng, len(self.shared_market)] * 2
        self._aggregate_sums = [np.zeros(n) for n in sizes]
        self._aggregate_weights = [np.zeros(n) for n in sizes]
        self._aggregate_lower = [np.full(n,np.inf) for n in sizes]
        self._aggregate_upper = [np.full(n,-np.inf) for n in sizes]
        self.shared_country_source = [-1]*self.ng
        self.shared_front = [False]*self.ng
        self._front_work = np.zeros(self.ng,dtype=bool)
        self._source_work = np.full(self.ng,-1,dtype=int)
        self._max_work = np.zeros(self.ng)
        self.owned_hot_population = np.zeros(self.ng)
        self.ownership_source = [-1]*self.ng
        self._owned_hot_work = np.zeros(self.ng)
        self._ownership_source_work = np.full(self.ng,-1,dtype=int)
        self.country_wake_until = [-1]*self.ng
        self.market_wake_until = [-1]*len(self.shared_market)
        self.aggregate_cursor = 0

    def init_country_clocks(self, count):
        self.deadline = [-1] * count

    def clock_joined(self, country):
        return self.deadline[country] != -1

    def clock_first_touch(self, country, month):
        self.deadline[country] = month + self.P.hold_T + (0 if "R2" in self.controller.rollbacks else self.controller.config["fixed"]["first_touch_limit"])
        row = dict(country=int(country), first_touch_month=int(month), national_month=None,
                   decay_start_month=None, finished_month=None, deadline=self.deadline[country])
        self.clock_history.append(row)
        self.clock_current[country] = row

    def clock_due(self, country, month):
        return month >= self.deadline[country]

    def apply_ban(self, country, month, scale):
        deadline = math.ceil(month + scale * max(0, self.deadline[country] - month))
        self.deadline[country] = -2 if deadline == -1 else deadline
        if country in self.clock_current:
            self.clock_current[country]["deadline"] = self.deadline[country]

    def materialize_node(self, node):
        return node not in self.zones

    def initialize_origin_state(self):
        # Origin identity supplies opening conditions only, never a runtime lock.
        markets=self.controller.state.market
        self.origin_node_mask=(markets>=0)&self.origin_market_mask[np.maximum(markets,0)]
        self.x[self.origin_node_mask]=0.;self.fatigue[self.origin_node_mask]=1.
        self.market_x[self.origin_market_mask]=0.;self.market_fatigue[self.origin_market_mask]=1.

    def full_fatigue_blocked(self,v):
        return bool(self.controller.config['fixed'].get('full_fatigue_receiving_gate',False) and v>=0 and hasattr(self,'fatigue') and self.fatigue[v]>=1.)

    def owned_transmission(self):
        return self.controller.config["fixed"].get("require_owned_transmission", False)

    def edge_allowed(self, source, target):
        owner = self.controller.state.owner
        return not self.owned_transmission() or (owner[source] >= 0 and owner[target] >= 0)

    def eff(self, v):
        if self.owned_transmission() and self.controller.state.owner[v] < 0:
            return 0.
        return self.zones[v] if v in self.zones else super().eff(v)

    def _push(self, v):
        return self.price["push_rejected"] if v in self.zones else super()._push(v)

    def stage_string(self):
        stages = list(super().stage_string())
        for v in self.zones:
            if ord(stages[v]) >= ord('a') + 7:
                stages[v] = chr(ord(stages[v]) - 7)
        return ''.join(stages)

    def _clocks(self, t):
        if self.uniform_ebb:
            self._uniform_clocks(t)
            return
        for c in range(self.ng):
            if not self.clock_joined(c) or self.decaying[c] or self.finished[c]:
                continue
            if "R2" not in self.controller.rollbacks and self.shared_open_country[c] >= self.controller.config["params"]["theta"]:
                self.deadline[c] = min(self.deadline[c], t + self.P.hold_T)
                row = self.clock_current.get(c)
                if row is not None and row["national_month"] is None:
                    row["national_month"] = t
            row = self.clock_current.get(c)
            if row is not None:
                row["deadline"] = self.deadline[c]
        super()._clocks(t)
        for c, row in self.clock_current.items():
            if self.decaying[c] and row["decay_start_month"] is None:
                row["decay_start_month"] = t
            if self.finished[c] and row["finished_month"] is None:
                row["finished_month"] = t

    def _uniform_clocks(self, t):
        """Single wave: no per-country mid-wave ebb and no renewal.

        Every joined country that has not settled ebbs together once the wave
        window closes. The standard decay/settle path then runs unchanged, so
        kappa is applied exactly once per good life.
        """
        ebbing = self.wave_end is not None and t >= self.wave_end
        for c in range(self.ng):
            if not self.clock_joined(c) or self.finished[c]:
                continue
            if ebbing and not self.decaying[c]:
                self.decaying[c] = True
                self.decay_start[c] = t
                self.S[c] = 1.0
        super()._clocks(t)
        for c, row in self.clock_current.items():
            if self.decaying[c] and row["decay_start_month"] is None:
                row["decay_start_month"] = t
            if self.finished[c] and row["finished_month"] is None:
                row["finished_month"] = t

    def _note(self, v, y, t):
        was = self.arrival[v] if hasattr(self, "arrival") else -1
        super()._note(v, y, t)
        if (self.preemption_mode == 'capacity_hysteresis'
                and y >= self.controller.habit_stage3_threshold and not self.zone_mask[v]
                and self.eff(v) >= self.controller.habit_stage3_threshold):
            self.ever_stage3[v] = True
        if was < 0 and y >= 1:
            kind = self.direct_kind
            if kind is None:
                ctl = self.controller
                p, internal = self.task_terms[1:] if self.task_terms and self.task_terms[0] == v else (self.pp[v],0.)
                if self.any_hot_adjacency:
                    sample=self.adjacency_sample;adj=sample[1] if sample and sample[0]==v else 0.
                else:
                    adj = sum(p * w * self.eff(u) for u, w in zip(
                        self.g.incoming[v], self.w[v] if self.w else [1.] * len(self.g.incoming[v])) if self.edge_allowed(u,v))
                parts = {"adjacency": adj, "origin": self.sources.get(v, 0.),
                         "market": internal}
                kind = 'local_unattributed' if self.any_hot_adjacency and not any(value>0 for value in parts.values()) else max(parts,key=parts.get)
            self.arrival_kind[v] = kind
            if kind == "adjacency" and self.arrival_parent[v] in self.zones:
                self.zone_adjacency_arrivals += 1
            evidence=set(self.direct_evidence)
            if kind == "adjacency":
                evidence.update(self.fact_ancestry.get(self.arrival_parent[v],()))
            elif kind == "market" and hasattr(self,"shared_market"):
                evidence.update(self.market_evidence[int(self.controller.state.market[v])])
            self.fact_ancestry[v]=frozenset(evidence)
            state=self.controller.state
            self.market_evidence[int(state.market[v])].update(evidence)
            self.country_evidence[int(state.owner[v])].update(evidence)
            self.arrivals_this_month.append(v)
            if kind not in ('adjacency','local_unattributed') and hasattr(self, "entries"):
                self.entries.setdefault(v, t)

    def local_terms(self, v, p, retention, old=None):
        ctl, state = self.controller, self.controller.state
        cfg, profile = ctl.config["params"], ctl.config["profiles"][self.good]
        c, m = int(state.owner[v]), int(state.market[v])
        affinity = profile.get("affinity", 1.) * profile.get("religion_group", {}).get(state.religion_group[v], 1.)
        affinity *= profile.get("culture", {}).get(state.culture[v], 1.)
        if self.preemption_mode in SUBTHRESHOLD_MODES:
            eff_barrier = ctl.preemption_subthreshold_load(self.good, v)
        else:
            barrier=ctl.preemption_load(self.good,v)
            eff_barrier=(min(barrier,self.preemption_subthreshold_cap)
                         if getattr(self,'preemption_mode','legacy')=='capacity_ceiling' else barrier)
        multiplier = ctl.multiplier(self.good, int(c), self.t)
        self.U += 2 * len(ctl.effects.get((self.good,int(c)),()))
        p *= affinity * multiplier / (1. + eff_barrier)
        retention = min(1., retention * profile.get("rho_scale", 1.))
        retention *= max(0.,1-eff_barrier/100.)
        ban=max((e.get('decay_scale',1.) for e in ctl.effects.get((self.good,c),()) if e.get('policy')=='P3'),default=1.)
        retention=max(0.,1-(1-retention)*ban)
        member=(self.eff(v) if old is None else old)>=1
        if self.market_internal_mode in ('count', 'dynamic'):
            if self.market_strength_month != self.t:
                raise RuntimeError('Missing monthly market strength snapshot')
            # Cold nodes already on the normal frontier may receive; no market broadcast.
            internal = (float(self.market_strength[m]) if m >= 0 and c >= 0
                        and not self.zone_mask[v] and "market" not in ctl.disabled_rules else 0.)
            self.U += 5
            if (self.market_receipts_active or self.market_positive_output=='heat_level') and m>=0 and c>=0 and not self.zone_mask[v] and 'market' not in ctl.disabled_rules:
                native=float(self.merchant_native_strength[m] if self.market_receipts_active else self.market_strength[m]);external=float(self.merchant_external_strength[m])
                # Gate components BEFORE summing: positive delivery must never
                # hide native negative cooling at a full-fatigue receiver.
                blocked=self.full_fatigue_blocked(v)
                negative=(float(self.market_native_cooling[m]) if self.market_positive_output == 'heat_level' else min(0.,native))
                internal=negative if blocked else native+external
                if self.market_positive_output == 'heat_level':self.U+=3
                if external>0:
                    factor=affinity*multiplier/(1.+eff_barrier)
                    before_country=(self.country_value(c) if ctl.evaluator is not None and self.good=='tobacco' and c not in ctl.evaluator.seen['K5'] and c not in self.merchant_seen_countries else None)
                    self._merchant_service_sample=dict(node=int(v),native_offer=(negative if blocked else native)*factor,external_offer=0. if blocked else external*factor,external_raw=external*factor,full_fatigue_blocked=blocked,country=int(c),country_x_before=before_country,market=m)
                self.U+=6
        else:
            internal = (cfg["internal_rate"] * float(self.shared_open_market[m])
                        if member and m >= 0 and (not self.owned_transmission() or c >= 0) and "market" not in ctl.disabled_rules else 0.)
        # Shared market input also obeys incumbent competition.
        internal *= affinity * multiplier / (1. + eff_barrier)
        if internal > 0 and c >= 0 and c not in self.internal_logged and not (self.market_receipts_active and m>=0 and self.merchant_external_strength[m]>0):
            row={"good": self.good, "country": int(c), "month": self.t,"type": "market", "node": v}
            if self.market_internal_mode in ('count', 'dynamic'):
                row.update(market_mode=self.market_internal_mode, market=m, hot_count=int(self.market_hot_count[m]),
                           market_strength=float(self.market_strength[m]))
            ctl.inputs_this_month.append(row)
            self.internal_logged.add(int(c))
        self.task_terms = (v,p,internal)
        return p, retention, internal

    def _serve(self, t):
        if self.calendar_fifo:
            v = self.head
            if v in self._calendar_served:
                raise RuntimeError('calendar FIFO served a node twice in one month')
            self._calendar_served.add(v)
        try:
            if not self.market_receipts_active:return super()._serve(t)
            v=self.head;old=float(self.x[v]);self._merchant_service_sample=None
            result=super()._serve(t)
            sample=self._merchant_service_sample
            if sample is not None and sample['node']==v:
                self.record_merchant_location_receipt(v,old,float(self.x[v]),sample)
            return result
        finally:
            # Calculation scratch is never carried to the next node/month.
            self.task_terms = None
            self.adjacency_sample = None

    def record_merchant_location_receipt(self,v,old,new,sample):
        # This is component bookkeeping at the actual service/clamp, not a
        # second write or a whole-world counterfactual contribution claim.
        external=sample['external_offer'];native=sample['native_offer'];m=sample['market'];batch=self.merchant_batch_records.get(m)
        if batch is not None:
            batch['receiver_services']=batch.get('receiver_services',0)+1
            batch['receiver_full_fatigue_blocks']=batch.get('receiver_full_fatigue_blocks',0)+int(sample['full_fatigue_blocked'])
            batch['receiver_positive_offered_sum']=batch.get('receiver_positive_offered_sum',0.)+external
        if external<=0:return
        adj=self.adjacency_sample[1] if self.adjacency_sample is not None and self.adjacency_sample[0]==v else 0.
        raw=old+native+external+self.sources.get(v,0.)+adj
        def clamp(x):return 0. if x<self.P.eps else min(100.,x)
        accepted=max(0.,clamp(raw)-clamp(raw-external));self.U+=8
        if accepted<=0:return
        c=sample['country'];is_europe=self.g.attrs['continent'][v]=='europe'
        if batch is not None:
            batch['received_services']=batch.get('received_services',0)+1
            batch['receiver_accepted_component_sum']=batch.get('receiver_accepted_component_sum',0.)+accepted
            batch['receiver_net_delta_sum']=batch.get('receiver_net_delta_sum',0.)+new-old
            batch.setdefault('first_real_receiver',dict(node=int(v),country=c,old_x=old,new_x=new,accepted_component=accepted,country_x_before=sample['country_x_before']))
        if c not in self.merchant_month_seen_countries:
            self.merchant_month_seen_countries.add(c)
            self.controller.inputs_this_month.append(dict(type='contact_market_monthly',scope='country',good=self.good,country=c,node=None,month=int(self.t)))
        need_country=c not in self.merchant_seen_countries;need_europe=is_europe and not self.merchant_europe_receipt_seen
        if not (need_country or need_europe):return
        self.merchant_seen_countries.add(c)
        if is_europe:self.merchant_europe_receipt_seen=True
        row=dict(type='contact_market_received',scope='location',good=self.good,country=c,node=int(v),market=int(m),month=int(self.t),amount=accepted,offered_amount=external,native_offer=native,old_x=old,new_x=new,actual_net_delta=new-old,evidence_ref=batch.get('evidence_ref') if batch else None,source=dict(kind='merchant_market_receipt',market=int(m),batch_id=batch.get('batch_id') if batch else None),first_country_receipt=need_country,first_europe_receipt=need_europe,bookkeeping='Actual accepted component witness; all actual service counts/doses aggregated by batch, no representative-node broadcast fiction')
        if sample['country_x_before'] is not None:row['country_x_before']=sample['country_x_before']
        self.nonlocal_log.append(row);self.input_log.append(row);self.controller.inputs_this_month.append(row)

    def shared_input_requires_write(self, v, old, new, shared_input):
        # Count input replaces legacy internal; preserve real doses below delta.
        # Core still applies its existing saturation/eps and normal node/edge notify.
        # Slow-clock offers must not disappear below the numerical delta tariff.
        # Physical intensity/heat thresholds and full-fatigue gates are unchanged.
        if self.endogenous_time_scale != 1. and new != old:return True
        return (self.market_internal_mode in ('count', 'dynamic') and new != old
                and (shared_input > 0 or (self.market_output_curve in ('phase_delta','phase_bounded','phase_late_blend') and shared_input < 0)))

    def queue_merchant_market_receipt(self,target,contact_pair_market,reverse,location_accepted,source_markets,facts,resident,
                                      channel="contact",requested_pulse=None):
        pulse = self.merchant_market_pulse if requested_pulse is None else requested_pulse
        if not pulse:return
        state=self.controller.state;self.merchant_market_sequence+=1;seq=self.merchant_market_sequence
        m=int(state.market[target]) if 0<=target<self.n else -1
        event=dict(type='merchant_market_queue',id=seq,month=int(self.t),good=self.good,target_node=int(target),target_market=m,contact_pair_market=int(contact_pair_market),source_markets=list(map(int,source_markets)),facts=list(facts),resident=int(resident),reverse=bool(reverse),location_accepted=bool(location_accepted),location_full_fatigue=bool(self.full_fatigue_blocked(target)) if target>=0 else None,requested=pulse)
        # Keep historical queue records byte-identical outside the new mode.
        if self.controller.domestic_market_relay or self.controller.capital_ownership_relay or channel != "contact":
            event['channel'] = channel
        self.U+=12
        if m<0 or m>=len(self.controller.timeline.market_names) or state.owner[target]<0 or self.zone_mask[target]:
            event['status']='invalid_target_or_market';self.merchant_market_ledger.append(event);return
        key=self.controller.timeline.market_names[m];event['target_market_name']=key;event['delivery_month']=int(self.t+1)
        batch=self.merchant_market_pending.setdefault(key,dict(delivery_month=int(self.t+1),amount=0.,events=[],facts=set(),ancestry=set(),source_markets=set()))
        if batch['delivery_month']!=self.t+1:raise RuntimeError('Unconsumed merchant batch')
        accumulating = self.merchant_market_live_source
        if accumulating:
            batch['amount'] += pulse
        else:
            batch['amount'] = max(batch['amount'], pulse)
        batch['events'].append(seq);batch['facts'].update(facts);batch['ancestry'].update(facts);batch['source_markets'].update(source_markets)
        for source_m in source_markets:batch['ancestry'].update(self.market_evidence[source_m])
        if reverse:batch['ancestry'].update(self.country_evidence[resident])
        event['ancestry_scope']='Stored once at accepted market batch';event['status']='queued_accumulating_market_month' if accumulating else 'queued_max_per_market_month';self.merchant_market_ledger.append(event)

    def consume_merchant_market_receipts(self):
        self.merchant_external_strength.fill(0.);self.merchant_external_delta.fill(0.);self.merchant_batch_records={};self.merchant_month_seen_countries.clear()
        state=self.controller.state;names=self.controller.timeline.market_names
        consumed=[]
        for key,batch in sorted(self.merchant_market_pending.items()):
            if batch['delivery_month']>self.t:continue
            if batch['delivery_month']<self.t:raise RuntimeError('Stale merchant batch; never silently redirect')
            consumed.append(key)
            m=self.controller.timeline.market_index.get(key,-1)
            row=dict(type='merchant_market_consume',month=int(self.t),good=self.good,market_name=key,market=m,requested=batch['amount'],batch_id=int(self.t*len(names)+max(m,0)),event_ids=batch['events'],merged_calls=len(batch['events']),actual_delta=0.,wake_members=0,new_queue_entries=0)
            self.U+=12+len(batch['events'])
            if m<0:row['status']='market_no_longer_exists';self.merchant_market_ledger.append(row);continue
            members=self.controller.market_members[m];eligible=[v for v in members if state.owner[v]>=0 and not self.zone_mask[v]];self.U+=5*len(members)
            row.update(eligible_members=len(eligible),native_x=float(self.market_x[m]),native_delta=float(self.market_delta[m]),market_f=float(self.market_fatigue[m]),native_strength=float(self.merchant_native_strength[m]))
            if not eligible:row['status']='no_eligible_members'
            elif self.controller.config['fixed'].get('full_fatigue_receiving_gate',False) and self.market_fatigue[m]>=1.:row['status']='market_full_fatigue'
            else:
                before=float(self.market_x[m]);after=min(100.,before+batch['amount']);delta=after-before
                self.market_x[m]=after;self.merchant_external_delta[m]=delta
                self.merchant_external_strength[m]=self.merchant_market_receipt_gain*delta
                self.market_strength[m]+=self.merchant_external_strength[m];self.market_delta[m]+=delta;self.U+=7
                if delta>0:
                    self.market_evidence[m].update(batch['ancestry'])
                    evidence=sorted(batch['ancestry']);evidence_ref=canonical_hash(evidence);self.merchant_evidence_catalog.setdefault(evidence_ref,evidence);row['evidence_ref']=evidence_ref;self.merchant_batch_records[m]=row
                    arrival=dict(type='contact_market_arrival',scope='market',good=self.good,country=-1,node=None,market=int(m),month=int(self.t),amount=delta,facts=sorted(batch['facts']),evidence_ref=evidence_ref,source_markets=sorted(batch['source_markets']),event_ids=batch['events'],native_x=before,new_market_x=after,market_f=float(self.market_fatigue[m]))
                    self.controller.inputs_this_month.append(arrival);self.input_log.append(arrival)
                    for fact in batch['facts']:
                        self.controller.fact_contact_market_inputs[fact]+=1;self.controller.fact_contact_market_by_good[self.good][fact]+=1
                row.update(facts=sorted(batch['facts']),evidence_ref=row.get('evidence_ref'),source_markets=sorted(batch['source_markets']),actual_delta=delta,after_x=after,merchant_strength=float(self.merchant_external_strength[m]),status='absorbed' if delta>0 else 'saturated_no_absorption')
                if delta>0 and self.merchant_market_wake:
                    self.open_wave('merchant_market_receipt')
                    for v in eligible:
                        fresh=self.q[v]==-1;before_length=self.length;self.U+=1+self._push(v);row['new_queue_entries']+=int(fresh and self.length>before_length)
                    row['wake_members']=len(eligible)
            self.merchant_market_ledger.append(row)
        for key in consumed:del self.merchant_market_pending[key]

    def snapshot_market_strength(self):
        if self.market_internal_mode not in ('count', 'dynamic'):
            return
        if self.market_strength_month == self.t:
            return
        state = self.controller.state
        values = self.effective_values(0, self.n)
        base_eligible = (state.market >= 0) & (state.owner >= 0) & ~self.zone_mask
        eligible = (values >= self.market_count_threshold) & base_eligible
        self.market_hot_count = np.bincount(state.market[eligible], minlength=len(self.market_hot_count))
        mania_gate = None
        mode = getattr(self, 'preemption_mode', 'legacy')
        country_cap = mode == COUNTRY_CAP_MODE
        if (getattr(self, 'market_stage3_fatigue_floor', None) is not None
                and mode in ('capacity_ceiling', *SUBTHRESHOLD_MODES)
                and self.good in ('coffee', 'tea')
                and (not country_cap or 'preemption' not in self.controller.disabled_rules)):
            active_mkts = np.flatnonzero((self.market_x > 0.) | (self.market_hot_count > 0))
            if len(active_mkts):
                b_cap = self.preemption_subthreshold_cap
                fl = self.market_stage3_fatigue_floor
                mkt_elig = np.bincount(state.market[base_eligible], minlength=len(self.market_hot_count))
                mkt_st3 = np.bincount(state.market[base_eligible & (values >= 45.)], minlength=len(self.market_hot_count))
                gates = np.ones(len(self.market_hot_count))
                any_gated = False
                for m in active_mkts:
                    m_int = int(m)
                    if mkt_elig[m_int] <= 0:
                        continue
                    st3_sh = mkt_st3[m_int] / mkt_elig[m_int]
                    if st3_sh >= 0.25:
                        continue
                    if country_cap:
                        center = state.markets[m_int]["center"]
                        owner = int(state.owner[center]) if center >= 0 else -1
                        supp = float(owner >= 0 and self.controller.country_cap[self.good][owner] < 1.)
                        self.U += 2
                    else:
                        members = [v for v in self.controller.market_members[m_int]
                                   if state.owner[v] >= 0 and not self.zone_mask[v]]
                        if not members:
                            continue
                        supp = sum(1 for v in members if self.controller.preemption_load(self.good, int(v)) > b_cap) / len(members)
                        self.U += 4 * len(members) + 8
                    if supp > 0.:
                        raw_gate = fl + (1. - fl) * min(1., st3_sh / 0.25)
                        gates[m_int] = 1. - supp * (1. - raw_gate)
                        any_gated = True
                if any_gated:
                    mania_gate = gates
        drive = self.market_count_per_location * self.market_hot_count
        if self.market_internal_mode == 'dynamic':
            from .local_excitable import excitable_substep
            fixed = self.controller.config['fixed']
            h = fixed['local_excitable_h']
            if self.market_time_scale == 1.:
                # Keep the archived unit-speed arithmetic and cost exactly intact.
                steps = round(1/h)
                if abs(steps*h-1)>1e-9:raise ValueError('market substeps must cover one month')
            else:
                # Internal market time advances s per calendar month; h is a maximum.
                steps = math.ceil(self.market_time_scale/h)
                h = self.market_time_scale/steps
                drive = self.market_time_scale*drive
                self.U += len(self.market_hot_count)
            previous_market_x = self.market_x.copy() if self.market_output_curve in ('phase_delta','phase_bounded','phase_late_blend') else None
            z = self.market_x/100.; f = self.market_fatigue.copy()
            for _ in range(steps):
                fatigue_scale = None
                if self.market_low_heat_fatigue_floor != 1.:
                    threshold = fixed['local_excitable_T']
                    progress = np.clip((z-threshold)/(fixed['theta']/100.-threshold),0.,1.)
                    smooth = progress*progress*(3.-2.*progress)
                    floor = self.market_low_heat_fatigue_floor
                    fatigue_scale = floor + (1.-floor)*smooth
                    self.U += 10*len(z)
                if mania_gate is not None:
                    fatigue_scale = mania_gate if fatigue_scale is None else fatigue_scale * mania_gate
                    self.U += 2*len(z)
                z,f,_ = excitable_substep(z,f,h=h,heps=h*fixed['local_excitable_eps'],
                                         T=fixed['local_excitable_T'],rule='retain',fatigue_scale=fatigue_scale,
                                         natural_cooling_scale=self.market_natural_cooling_scale)
                self.U += 31*len(z)
                if self.market_natural_cooling_scale != 1.:self.U += len(z)
            reaction_x = z*100.
            reaction_x[reaction_x < self.P.eps] = 0.
            accepted_drive=(np.where(f>=1.,0.,drive) if fixed.get('full_fatigue_receiving_gate',False) else drive)
            self.market_x = np.minimum(100.,reaction_x+accepted_drive)
            self.market_x[self.market_x < self.P.eps] = 0.
            self.market_actual_drive = self.market_x-reaction_x
            self.market_fatigue = f
            self.market_drive = drive
            if self.market_output_curve in ('phase_delta','phase_bounded','phase_late_blend'):
                self.market_delta = self.market_x-previous_market_x
                if self.market_output_curve in ('phase_bounded','phase_late_blend'):
                    stage=self.market_x/100.
                    internal_delta = (self.market_delta if self.market_time_scale == 1.
                                      else self.market_delta/self.market_time_scale)
                    if self.market_time_scale != 1.:self.U += len(self.market_hot_count)
                    cooling_speed=np.minimum(1.,np.maximum(-internal_delta,0.)/self.market_cooling_delta_scale)
                    envelope=self.market_cooling_coefficient*stage*stage*(1.-stage)
                    if self.market_output_curve == 'phase_late_blend':
                        late=self.market_cooling_coefficient*(19683./64.)*stage**4*(1.-stage)**8
                        t=np.clip((stage-.2)/.1,0.,1.);w=t*t*(3.-2.*t)
                        envelope=(1.-w)*np.minimum(envelope,late)+w*late
                        self.U += 20*len(z)
                    if self.market_time_scale != 1.:
                        # Calendar cooling dose scales once; q uses internal-time speed.
                        envelope = self.market_time_scale*envelope
                        self.U += len(self.market_hot_count)
                    if self.market_positive_output == 'heat_level':
                        # Sustained positive dose from native heat, not its derivative.
                        # Keep cooling separate so full-fatigue rejection cannot hide it.
                        supply_x=self.market_x
                        if self.market_heat_rise_per_month:
                            # Calendar response, independent of direct merchant pulses.
                            # The min clamp sheds falling heat immediately: no hot afterglow.
                            self.market_response_heat=np.minimum(self.market_x,self.market_response_heat+self.market_heat_rise_per_month)
                            supply_x=self.market_response_heat
                            self.U+=6*len(z)
                        heat=np.clip((supply_x-20.)/80.,0.,1.)
                        self.market_native_positive=self.market_time_scale*self.market_heat_level_rate*heat*heat*(3.-2.*heat)
                        self.market_native_cooling=-envelope*cooling_speed
                        self.market_strength=self.market_native_positive+self.market_native_cooling
                        self.U += 20*len(z)
                    else:
                        self.market_strength=(self.market_phase_gain*np.maximum(self.market_delta,0.)
                            -envelope*cooling_speed)
                    self.U += 12*len(z)
                else:
                    self.market_strength = self.market_phase_gain*self.market_delta
                self.U += 3*len(z)
            else:
                self.market_strength = self.controller.config['params']['internal_rate'] * self.market_x
            self.U += 12*len(z)+1
        else:
            self.market_strength = drive
        if self.market_receipts_active:
            self.merchant_native_strength=self.market_strength.copy();self.U+=len(self.market_strength)
            self.consume_merchant_market_receipts()
        if self.market_tradition:
            self.market_marker |= self.market_x>=20.
            self.U+=6*len(self.market_x)
        self.market_strength_month = self.t
        # Extra snapshot traversal is explicit, not a free incremental cache.
        self.U += 7 * self.n + 2 * len(self.market_hot_count)

    def snapshot_any_hot_senders(self):
        if not self.any_hot_adjacency:return
        owner=self.controller.state.owner
        self.sender_snapshot=(self.effective_values(0,self.n)>=20)&(owner>=0)&~self.zone_mask
        self.sender_snapshot_month=self.t
        self.U+=6*self.n  # Full temporary eligibility bitmap; not event-cache savings.

    def any_hot_adjacency_input(self,v,p):
        if self.sender_snapshot_month!=self.t:raise RuntimeError('Missing monthly sender snapshot')
        witness=None;checks=0
        for k,u in enumerate(self.g.incoming[v]):
            checks+=1
            if self.sender_snapshot[u] and self.edge_allowed(u,v) and (self.w is None or self.w[v][k]>0):witness=int(u);break
        amount=self.any_hot_J*(p/self.P.p) if witness is not None else 0.
        if witness is not None:
            # Exposure is not attenuated a second time by competition; B still
            # acts in local reaction and shared-market input. B0 stays exact.
            if self.preemption_mode in SUBTHRESHOLD_MODES:
                eff_barrier = self.controller.preemption_subthreshold_load(self.good, v)
            else:
                barrier=self.controller.preemption_load(self.good,v)
                eff_barrier=(min(barrier,self.preemption_subthreshold_cap)
                             if getattr(self,'preemption_mode','legacy')=='capacity_ceiling' else barrier)
            if eff_barrier>0:amount*=1+eff_barrier;self.U+=1
            self.U+=2
        if self.endogenous_time_scale != 1.:amount *= self.endogenous_time_scale;self.U+=1
        self.adjacency_sample=(v,float(amount),witness)
        self.any_hot_audit['services']+=1;self.any_hot_audit['neighbor_checks']+=checks
        self.any_hot_audit['positive_services']+=witness is not None;self.any_hot_audit['offered_total']+=amount
        return amount

    def clock_decay_multiplier(self, country):
        multiplier = 1.
        for effect in self.controller.effects.get((self.good,country),()):
            if self.t < effect["until"]:
                multiplier = max(multiplier,effect.get("decay_scale", 1.))
                self.U += 2
        g=self.P.decay_factor
        desired=max(0.,1-(1-g)*multiplier)
        return math.log(desired)/math.log(g) if 0<g<1 and desired>0 else math.inf if 0<g<1 else 1.

    def reservation(self, v):
        return super().reservation(v) + 2*len(self.controller.effects.get((self.good,self.owner[v]),()))

    def inject(self, v, amount, kind, source=None):
        if amount>0 and self.full_fatigue_blocked(v):return False
        if self.owned_transmission() and (v < 0 or self.controller.state.owner[v] < 0):
            return False
        if v in self.zones:
            self.zone_rejected_inputs += 1
            return False
        if v < 0 or not self.spreading:
            return False
        c = self.owner[v]
        if self.clock and c >= 0 and self.decaying[c]:
            return False
        old = self.eff(v)
        if min(100.,old+amount) == old:
            self.U += 1
            return False
        before = self.country_value(c) if self.controller.evaluator is not None and self.good == "tobacco" and c not in self.controller.evaluator.seen["K5"] else None
        self.x[v] = min(100., old + amount)
        self.direct_kind = kind
        self.direct_evidence=set((source or {}).get("facts",()))
        if kind == "ownership":
            self.direct_evidence.update(self.fact_ancestry.get((source or {}).get("node"),()))
        elif kind == "contact":
            if (source or {}).get("reverse"):
                self.direct_evidence.update(self.country_evidence[(source or {})['resident']])
            else:
                self.direct_evidence.update(self.market_evidence[(source or {})['market']])
        self._note(v, self.x[v], self.t)
        if self.clock and c>=0 and self.x[v]>=1 and not self.clock_joined(c):
            self.clock_first_touch(c, self.t)
            self.U+=self.price['join_write']
        self.direct_kind = None
        self.direct_evidence=set()
        self.U += 3 + self._push(v)
        for u in self.g.outgoing[v]:
            self.U += 1 + self._push(u)
        row = {"good": self.good, "country": int(c), "node": int(v), "month": self.t,
               "type": kind, "source": source, "amount": amount}
        if before is not None:
            row["country_x_before"] = before
        self.nonlocal_log.append(row)
        self.controller.inputs_this_month.append(row)
        self.input_log.append(row)
        return True

    def country_value(self, c):
        """Exact pre-effect observation, used by diagnostics only."""
        if c < 0:
            return 0.
        vs=self.members_of[c]
        weights=self.controller.state.population[vs]
        total=float(weights.sum())
        values=np.fromiter((self.eff(v) for v in vs),dtype=float,count=len(vs))
        return float(values@weights/total) if total else 0.

    def effective_values(self, a, b):
        if self.phase == 'lazy':
            return np.fromiter((self.eff(v) for v in range(a,b)),dtype=float,count=b-a)
        values = np.asarray(self.x[a:b],dtype=float)
        if self.clock:
            habit,S = np.asarray(self.habit),np.asarray(self.S)
            scales = np.r_[np.where(self.decaying,habit+(1-habit)*S,1.),1.]
            values = values*scales[np.asarray(self.owner[a:b],dtype=int)]
        if self.zones:
            values[self.zone_mask[a:b]] = np.asarray(self.x[a:b])[self.zone_mask[a:b]]
        if self.owned_transmission():
            values = values.copy()
            values[self.controller.state.owner[a:b] < 0] = 0.
        return values

    def refresh_aggregates(self):
        """A sliced, charged world traversal; no per-location contribution cache."""
        state, parts = self.controller.state, self.controller.config["fixed"]["aggregate_slices"]
        width = max(1, math.ceil(self.n / parts))
        a, b = self.aggregate_cursor, min(self.n, self.aggregate_cursor + width)
        values = self.effective_values(a,b)
        for k, groups in enumerate((state.owner[a:b], state.market[a:b]) * 2):
            valid = groups >= 0
            if self.owned_transmission():
                valid &= state.owner[a:b] >= 0
            if k >= 2:
                valid &= ~self.zone_mask[a:b]
            self._aggregate_sums[k] += np.bincount(groups[valid], weights=state.population[a:b][valid] * values[valid],
                                                  minlength=len(self._aggregate_sums[k]))
            self._aggregate_weights[k] += np.bincount(groups[valid], weights=state.population[a:b][valid],
                                                     minlength=len(self._aggregate_weights[k]))
            positive=valid & (state.population[a:b]>0)
            np.minimum.at(self._aggregate_lower[k],groups[positive],values[positive])
            np.maximum.at(self._aggregate_upper[k],groups[positive],values[positive])
        owners,markets,vertices = state.owner[a:b],state.market[a:b],np.arange(a,b)
        preemption_mode = getattr(self, 'preemption_mode', 'legacy')
        if preemption_mode == 'capacity_ceiling' and hasattr(self, 'fatigue'):
            valid_c = owners >= 0
            self._fatigue_sums += np.bincount(
                owners[valid_c],
                weights=state.population[a:b][valid_c] * np.asarray(self.fatigue[a:b], dtype=float)[valid_c],
                minlength=self.ng,
            )
            self.U += 2 * (b - a)
        valid = owners>=0
        if np.any(valid):
            hot = valid & (values>=20) & (state.population[a:b]>0)
            hot &= (self.controller.capital_market[owners] != -2) & (markets != self.controller.capital_market[owners])
            np.add.at(self._owned_hot_work,owners[hot],state.population[a:b][hot])
            np.maximum.at(self._ownership_source_work,owners[hot],vertices[hot])
            self._front_work[owners[valid & (values>0) & (values<1)]] = True
            previous = self._max_work.copy()
            np.maximum.at(self._max_work,owners[valid],values[valid])
            better = valid & (values>previous[owners]) & (values==self._max_work[owners])
            first = np.full(self.ng,self.n,dtype=int)
            np.minimum.at(first,owners[better],vertices[better])
            improved = self._max_work>previous
            self._source_work[improved] = first[improved]
        country_dirty = np.r_[np.asarray(self.country_wake_until)>=self.t,False]
        market_dirty = np.r_[np.asarray(self.market_wake_until)>=self.t,False]
        if self.market_internal_mode in ('count', 'dynamic'):
            market_dirty[:] = False
        dirty = country_dirty[owners] | ((values>=1) & market_dirty[markets])
        for v in vertices[dirty].tolist():self.U += self._push(v)
        self.U += self.controller.config['fixed']['aggregate_node_cost'] * (b-a)
        self.aggregate_cursor = b
        if b == self.n:
            country,market,open_country,open_market = [np.where(w>0,np.clip(np.divide(s,w,out=np.zeros_like(s),where=w>0),lo,hi),0.)
                              for s,w,lo,hi in zip(self._aggregate_sums,self._aggregate_weights,self._aggregate_lower,self._aggregate_upper)]
            new_cf = None
            if preemption_mode == 'capacity_ceiling' and hasattr(self, 'fatigue'):
                w0 = self._aggregate_weights[0]
                new_cf = np.where(w0 > 0, np.clip(np.divide(self._fatigue_sums, w0, out=np.zeros_like(w0), where=w0 > 0), 0., 1.), 0.)
            if self.market_internal_mode == 'legacy':
                for m in np.flatnonzero(np.abs(market-self.shared_market)>1e-9):
                    self.market_wake_until[int(m)] = self.t+parts
            if self.good in ("coffee","tea"):
                other=self.controller.sims.get("tea" if self.good == "coffee" else "coffee")
                if other:
                    changed_c = np.abs(country-self.shared_country)>1e-9
                    if new_cf is not None:
                        changed_c = changed_c | (np.abs(new_cf - self.shared_country_fatigue) > 1e-9)
                    for c in np.flatnonzero(changed_c):
                        other.country_wake_until[int(c)] = self.t+parts
            if new_cf is not None:
                self.shared_country_fatigue = new_cf
                self.U += 2 * len(self.controller.current_countries)
            self.shared_country,self.shared_market = country,market
            self.shared_open_country,self.shared_open_market = open_country,open_market
            self.shared_country_source = self._source_work.tolist()
            self.owned_hot_population = self._owned_hot_work.copy()
            self.ownership_source = self._ownership_source_work.tolist()
            self.shared_front = self._front_work.tolist()
            self.U += 4*(len(self.controller.current_countries)+len(self.controller.current_markets))
            self.reset_aggregation()

    def reset_aggregation(self):
        self.aggregate_cursor = 0
        for array in self._aggregate_sums + self._aggregate_weights:
            array.fill(0.)
        if hasattr(self, '_fatigue_sums'):
            self._fatigue_sums.fill(0.)
        for array in self._aggregate_lower:array.fill(np.inf)
        for array in self._aggregate_upper:array.fill(-np.inf)
        self._max_work.fill(0.)
        self._source_work.fill(-1)
        self._front_work.fill(False)
        self._owned_hot_work.fill(0.)
        self._ownership_source_work.fill(-1)

    def begin_month(self):
        if self.done or self.t >= self.P.max_months:
            return False
        self.month_start_U = self.U
        self.internal_logged.clear()
        self.arrivals_this_month.clear()
        self.snapshot_market_strength()
        self.controller.prepare_good(self)
        self.refresh_aggregates()
        if self.clock:
            self._clocks(self.t)
        return True

    def serve_month(self):
        if not self.spreading:
            self._finish_month(self.month_start_U,0)
            return True
        if not self.calendar_fifo:
            return super().serve_month()
        # Snapshot exactly one FIFO frontier. Appended work belongs to next month.
        frontier = set()
        v = self.head
        for _ in range(self.length):
            if v in frontier:
                raise RuntimeError('duplicate node in calendar frontier')
            frontier.add(v)
            v = self.q[v]
        required = set(map(int,np.flatnonzero((np.asarray(self.x)>0) & ~self.zone_mask)))
        for active in tuple(required):
            required.update(self.g.outgoing[active])
        required.difference_update(self.zones)
        if not required <= frontier:
            raise RuntimeError('active calendar node or direct neighbor missing from frontier')
        self._calendar_served.clear()
        self.round_remaining = 0
        self.P.budget = None
        t = self.t
        result = super().serve_month()
        if self.round_remaining or self._calendar_served != frontier:
            raise RuntimeError('calendar FIFO did not complete its monthly frontier')
        self.calendar_service_audit.append((t,len(frontier),len(self._calendar_served)))
        return result

    def open_wave(self, reason="origin"):
        if self.spreading and self.wave_start is not None:
            return
        # Single-wave mode: a good has exactly one wave. Later contact or
        # ownership links may still inject, but they never reopen the window.
        if not self.allow_wave_reopen and self.wave_start is not None:
            return
        self.wave_start = self.t
        if self.first_wave_start is None:
            self.first_wave_start=self.t
        fixed = self.controller.config["fixed"]
        months = fixed.get("wave_window_months", {}).get(self.good, fixed["wave_months"])
        self.wave_end = None if fixed.get("disable_wave_expiry", False) else self.t + months
        self.waves.append([self.t, self.wave_end])
        self.controller.wave_log[self.good].append(dict(start_month=self.t,end_month=self.wave_end,reason=reason))
        self.spreading = True
        self.contact_started = True
        self.renew_cursor = self.wake_cursor = 0
        self.cleanup_pending = False

    def serve_shared_tasks(self, budget):
        """Admit atomic country renewals and bounded frontier/cleanup walks.

        Progress is good-level cursors. No per-location dirty or visited flag
        is introduced; all writes and queue primitives enter the same ledger.
        """
        start=self.U
        if self.cleanup_pending:
            while self.length and (budget is None or self.U-start+3 <= budget):
                self._pop();self.U += 3
            self.cleanup_pending = self.length > 0
            return self.U-start
        if not self.spreading:
            return 0
        while self.renew_cursor < self.ng and self.allow_wave_reopen:
            c=self.renew_cursor
            if c not in self.controller.current_countries:
                self.renew_cursor+=1
                continue
            materialise=(self.decaying[c] and not self.finished[c] if "R2" in self.controller.rollbacks else
                         self.decaying[c] or self.finished[c])
            nodes = [v for v in self.members_of[c] if v not in self.zones] if materialise else ()
            cost=7+4*len(nodes)
            if budget is not None and self.U-start+cost > budget:
                return self.U-start
            if materialise:
                for v in nodes:
                    self.x[v]=self.eff(v)
                self.deadline[c] = -1
                self.clock_current.pop(c, None)
            if "R2" in self.controller.rollbacks and self.clock_joined(c) and self.deadline[c] - self.P.hold_T < self.wave_start:
                self.deadline[c] = -1
                self.clock_current.pop(c, None)
            self.S[c],self.habit[c] = 1.,self.P.habit_floor
            self.decaying[c]=self.finished[c]=False
            self.U += cost
            self.renew_cursor += 1
        while self.wake_cursor < self.n:
            v=self.wake_cursor
            if v in self.zones:
                self.wake_cursor += 1
                continue
            reserve=1+(self.price['push_new']*(1+len(self.g.outgoing[v])) if self.x[v]>0 else 0)
            if budget is not None and self.U-start+reserve > budget:
                break
            self.U += 1
            if self.x[v]>0:
                self.U += self._push(v)
                for u in self.g.outgoing[v]:
                    self.U += self._push(u)
            self.wake_cursor += 1
        return self.U-start


class StructuralRun:
    def __init__(self, graph, timeline, config, spec, *, events="none", seed=0, disabled_events=(),
                 frames_every=0, end_month=None, cancel=None, mechanics_only=False):
        if events not in ("none", "historical", "generic", "mixed"):
            raise ValueError("events must be none, historical, generic or mixed")
        config = deepcopy(config)
        config["params"] = model_params(config)
        validate_params(config["params"])
        if config["fixed"].get("preemption_mode", "legacy") == "capacity_ceiling":
            f_ref = config["fixed"].get("habit_fatigue_ref")
            if isinstance(f_ref, bool) or not isinstance(f_ref, (int, float)) or not math.isfinite(f_ref) or f_ref <= 0.:
                raise ValueError("habit_fatigue_ref must be a positive finite float for capacity_ceiling preemption")
        fixed = config["fixed"]
        self.preemption_mode = fixed.get("preemption_mode", "legacy")
        if self.preemption_mode not in PREEMPTION_MODES:
            raise ValueError("unknown preemption_mode: " + str(self.preemption_mode))
        ng = len(timeline.country_names)
        self.incumbent_good = [None] * ng
        if self.preemption_mode == COUNTRY_CAP_MODE:
            self._init_country_incumbency(fixed, ng)
        if self.preemption_mode == "capacity_hysteresis":
            for key in (
                "preemption_k_min", "preemption_b_mid", "preemption_power",
                "preemption_subthreshold_cap", "preemption_active_sub_cap",
                "incumbency_acquire_threshold", "incumbency_release_threshold", "incumbency_active_floor",
                "habit_stage3_threshold", "habit_fatigue_min", "habit_fatigue_ref",
                "capacity_fatigue_floor", "market_stage3_fatigue_floor",
            ):
                value = fixed.get(key)
                if type(value) not in (float, int) or not math.isfinite(value):
                    raise ValueError(f"{key} must be a finite number for capacity_hysteresis")
                setattr(self, key, float(value))
            if not 0.2 <= self.preemption_k_min < 0.45:
                raise ValueError("preemption_k_min must be in [0.2, 0.45)")
            if self.preemption_b_mid <= 0. or self.preemption_power < 1.:
                raise ValueError("preemption_b_mid must be positive and preemption_power must be >= 1")
            if not 0. <= self.preemption_active_sub_cap <= self.preemption_subthreshold_cap:
                raise ValueError("preemption_active_sub_cap must be in [0, preemption_subthreshold_cap]")
            if not 0. < self.incumbency_release_threshold <= self.incumbency_acquire_threshold < 45.:
                raise ValueError("incumbency thresholds must satisfy 0 < release <= acquire < 45")
            if self.incumbency_active_floor < 36.:
                raise ValueError("incumbency_active_floor must be >= 36")
            if not 20. < self.habit_stage3_threshold <= 100.:
                raise ValueError("habit_stage3_threshold must be in (20, 100]")
            if not 0. <= self.habit_fatigue_min < self.habit_fatigue_ref <= 1.:
                raise ValueError("habit fatigue settings must satisfy 0 <= min < ref <= 1")
            if not 0. < self.capacity_fatigue_floor <= 1. or not 0. < self.market_stage3_fatigue_floor <= 1.:
                raise ValueError("capacity and market Stage-3 fatigue floors must be in (0, 1]")
        execution_mode = config['fixed'].get('execution_mode','budgeted_fifo')
        if execution_mode not in ('budgeted_fifo','calendar_fifo'):
            raise ValueError('unknown execution_mode: '+str(execution_mode))
        self.calendar_fifo = execution_mode == 'calendar_fifo'
        self.timeline, self.config, self.spec, self.seed = timeline, config, spec, seed
        self.state, _ = timeline.at(timeline.start)
        self.events_mode, self.disabled_events = events, set(disabled_events)
        self.end = min(timeline.end, end_month) if end_month is not None else timeline.end
        self.cancel = cancel
        self.inputs_this_month, self.bans_this_month, self.event_log = [], [], []
        self.contact_signal_diagnostics = []
        self.cooldowns, self.event_done, self.global_cooldown, self.effects = {}, set(), {}, {}
        self.disabled_rules = set(config.get("disabled_rules",()))
        self.ownership_mode = fixed.get("ownership_mode", "legacy")
        capital_relay_modes = ("sovereign_capital_relay", "intercontinental_enclave_relay")
        if self.ownership_mode not in ("legacy", "domestic_market_relay", *capital_relay_modes):
            raise ValueError(f"Unknown ownership mode: {self.ownership_mode}")
        self.capital_component = {}
        self.domestic_market_relay = self.ownership_mode == "domestic_market_relay" and "ownership" not in self.disabled_rules
        self.sovereign_capital_relay = (self.ownership_mode == "sovereign_capital_relay"
                                        and "ownership" not in self.disabled_rules)
        self.intercontinental_enclave_relay = (self.ownership_mode == "intercontinental_enclave_relay"
                                               and "ownership" not in self.disabled_rules)
        self.capital_ownership_relay = self.sovereign_capital_relay or self.intercontinental_enclave_relay
        if self.ownership_mode == "domestic_market_relay":
            for key in ("ownership_location_pulse", "ownership_market_pulse",
                        "ownership_colonial_inbound_scale", "ownership_enclave_outbound_scale"):
                value = fixed.get(key)
                if type(value) not in (int, float) or not math.isfinite(value):
                    raise ValueError(f"{key} must be a finite number")
                setattr(self, key, float(value))
            pulse_limit = min(100 * fixed["local_excitable_T"], fixed["theta"])
            if not (0 < self.ownership_location_pulse < pulse_limit and 0 < self.ownership_market_pulse < pulse_limit):
                raise ValueError("Ownership pulses must be positive and subcritical")
            if not (0 <= self.ownership_colonial_inbound_scale <= 1 and 0 <= self.ownership_enclave_outbound_scale <= 1):
                raise ValueError("Ownership relay scales must be in [0, 1]")
        if self.ownership_mode in capital_relay_modes:
            for key in ("ownership_location_pulse", "ownership_enclave_market_pulse",
                        "ownership_land_inbound_scale", "ownership_colonial_inbound_scale",
                        "ownership_enclave_outbound_scale"):
                value = fixed.get(key)
                if type(value) not in (int, float) or (type(value) is float and not math.isfinite(value)):
                    raise ValueError(f"{key} must be a finite number")
                setattr(self, key, value)
            pulse_limit = min(100 * fixed["local_excitable_T"], fixed["theta"])
            if not (0 < self.ownership_location_pulse < pulse_limit
                    and 0 <= self.ownership_enclave_market_pulse < pulse_limit):
                raise ValueError("Ownership location pulse must be positive and the enclave market pulse nonnegative, both subcritical")
            if not all(0 <= scale <= 1 for scale in (
                    self.ownership_land_inbound_scale, self.ownership_colonial_inbound_scale,
                    self.ownership_enclave_outbound_scale)):
                raise ValueError("Ownership relay scales must be in [0, 1]")
        self.rollbacks = set(config.get("rollbacks", ()))
        self.mechanics_only = mechanics_only
        self.wave_log = {g: [] for g in GOODS}
        self.fact_contacts = defaultdict(int)
        self.fact_contact_inputs = defaultdict(int)
        self.fact_contact_market_inputs = defaultdict(int)
        self.fact_contact_market_by_good = {g:defaultdict(int) for g in GOODS}
        self.fact_contact_by_good = {g:defaultdict(int) for g in GOODS}
        self.event_rng = {}
        self.eligible_months = []
        self.candidate_bursts = []
        self.events_abandoned_budget = 0
        self.world_log = []
        self.country_neighbors = {}
        self.country_markets = {}
        self.country_links = {}
        self.current_countries,self.current_markets=set(),set()
        self.market_members = []
        self.country_faith = {}
        self.foreign_members = {}
        self.market_faith = []
        self.tobacco_possession_seen = False
        self.ledger = []
        self.overruns = []
        self.sims = {}
        self.origin_year = random.Random(canonical_hash([seed, "recipe"])).uniform(*config["fixed"]["origin_start"])
        self.evaluator = None if mechanics_only else ConditionalEvaluator(spec["K"], timeline.kind, timeline.start)
        self.metrics = None if mechanics_only else RunMetrics(graph, spec.get("targets", []), timeline.kind)
        self.raw_nodes = {good: [v for v, r in enumerate(self.state.raw_material) if r == good] for good in GOODS}
        self.observations = []
        self.region_series = []
        for good in GOODS:
            g = simulation_graph(graph)
            g.group_names = list(timeline.country_names)
            g.owner = self.state.owner.tolist()
            initial = opening_values(good,g,self.state,config)
            p = config["params"]
            effective = {k: p[k] for k in ("rho", "p", "delta", "hold_T", "decay_factor")}
            effective["habit_floor"] = config["profiles"][good].get("habit_floor", p["habit_floor"])
            params = Params(**effective,
                            initial_values=initial, max_months=self.end, stop_when_calm=False, series_every=12 if frames_every else 0,
                            frames_every=frames_every, coefficient_cost=config['fixed']['coefficient_cost'])
            simulation_type = RuleSimulation
            if config["fixed"].get("local_excitable", False):
                from .local_excitable import LocalExcitableSimulation
                simulation_type = LocalExcitableSimulation
            sim = simulation_type(g, params, good, self)
            sim.t = timeline.start
            for col in sim.threshold_arrival.values():
                for v, t in enumerate(col):
                    if t == 0:
                        col[v] = timeline.start
            sim.first_positive = [timeline.start if t == 0 else t for t in sim.first_positive]
            sim.entries = {v: timeline.start for v, t in enumerate(sim.arrival) if t >= 0}
            self.sims[good] = sim
        self.apply_state(first=True)
        # Opening customs are already nonlocal input at the left boundary,
        # even when the country's weighted mean is below stage2.
        if self.evaluator is not None:
            self.evaluator.seen["K5"].update(self.sims["tobacco"].owner[v]
                for v,value in self.sims["tobacco"].P.initial_values if value > 0 and self.sims["tobacco"].owner[v] >= 0)
        self.last_diagnostic = None
        # Existing customs are settled facts, not a new 1337 enthusiasm wave.
        # Learn the opening contact/ownership frontier without activating it.
        # A later change in eligible structural links can awaken any good.
        for good in ("tea","tobacco"):
            sim=self.sims[good]
            for _ in range(self.config["fixed"]["aggregate_slices"]):
                sim.refresh_aggregates()
            sim.deadline[:]=[-1]*sim.ng
            sim.decaying[:]=[False]*sim.ng
            customs={sim.owner[v] for v,value in sim.P.initial_values if value>=1 and sim.owner[v]>=0}
            sim.finished[:]=["R1" in self.rollbacks and c in customs for c in range(sim.ng)]
            self.prepare_good(sim,opening=True)
            sim.wave_start=sim.wave_end=None
            sim.first_wave_start=None
            sim.spreading=False
            sim.waves.clear()
            self.wave_log[good].clear()
            sim.renew_cursor,sim.wake_cursor=sim.ng,sim.n
            sim.sources={}
            sim.U=0
            while sim.length:
                sim._pop()
            sim.round_remaining=0
            if sim.market_tradition:sim.open_wave('market_tradition')
        self.update_incumbency_latches(opening=True)

    def _init_country_incumbency(self, fixed, ng):
        ranges = {
            "preemption_k_min": (0.2, 0.45),
            "preemption_subthreshold_cap": (0., None),
            "preemption_active_sub_cap": (0., fixed.get("preemption_subthreshold_cap")),
            "capacity_fatigue_floor": (0., 1.),
            "market_stage3_fatigue_floor": (0., 1.),
            "incumbency_acquire_share": (0., 1.),
            "incumbency_stage3_acquire_share": (0., 1.),
            "incumbency_capital_acquire_x": (20., 100.),
            "incumbency_capital_min_share": (0., 1.),
            "incumbency_active_share": (0., 1.),
            "tea_pivot_min_months": (0, None),
            "tea_pivot_coffee_max_share": (0., 1.),
            "tea_pivot_tea_min_share": (0., 1.),
            "tea_pivot_coffee_retain": (0., 1.),
            "tea_pivot_tea_pulse": (0., 100.),
            "tea_pivot_multiplier": (1., None),
            "tea_pivot_duration": (1, None),
        }
        for key, (low, high) in ranges.items():
            value = fixed.get(key)
            if (type(value) not in (float, int) or not math.isfinite(value)
                    or value < low or (high is not None and value > high)):
                raise ValueError(f"invalid {key} for {COUNTRY_CAP_MODE}")
            if key in ("tea_pivot_min_months", "tea_pivot_duration"):
                if value != int(value):
                    raise ValueError(f"{key} must be a whole number of months")
                value = int(value)
            setattr(self, key, value)
        if self.preemption_k_min == 0.45:
            raise ValueError("preemption_k_min must be in [0.2, 0.45)")
        if not self.capacity_fatigue_floor or not self.market_stage3_fatigue_floor:
            raise ValueError("capacity and market Stage-3 fatigue floors must be in (0, 1]")
        self.incumbent_since = [-1] * ng
        self.country_cap = {g: np.ones(ng) for g in ("coffee", "tea")}
        self.country_active_sub = {g: np.zeros(ng) for g in ("coffee", "tea")}
        self.country_f_scale = {g: np.ones(ng) for g in ("coffee", "tea")}
        self.tea_pivot_done = set()
        self.tea_pivot_log = []

    def update_incumbency_latches(self, month=None, *, opening=False):
        if self.preemption_mode == COUNTRY_CAP_MODE:
            if 'preemption' not in self.disabled_rules:
                self._update_country_incumbency(month, opening)
            return
        if self.preemption_mode != 'capacity_hysteresis' or 'preemption' in self.disabled_rules:
            return
        coffee, tea = self.sims['coffee'], self.sims['tea']
        owner, population = self.state.owner, self.state.population
        cx_cof, weights = weighted_means(coffee.effective_values(0, coffee.n), owner, population, coffee.ng)
        cx_tea, _ = weighted_means(tea.effective_values(0, tea.n), owner, population, tea.ng)
        release, acquire = self.incumbency_release_threshold, self.incumbency_acquire_threshold
        for c, inc in enumerate(self.incumbent_good):
            if weights[c] <= 0.:
                self.incumbent_good[c] = None
                continue
            co, te = cx_cof[c], cx_tea[c]
            if (inc == 'coffee' and co < release) or (inc == 'tea' and te < release):
                inc = None
            if inc is None and (co >= acquire or te >= acquire):
                inc = 'coffee' if co >= te else 'tea'
            self.incumbent_good[c] = inc
        # Charge both reductions and the shared country latch traversal once.
        coffee.U += 12 * coffee.n + 5 * coffee.ng
        tea.U += 12 * tea.n + 5 * tea.ng

    def _update_country_incumbency(self, month, opening):
        state = self.state
        owner = state.owner
        coffee, tea = self.sims["coffee"], self.sims["tea"]
        drinks = ("coffee", "tea")
        ng = len(self.incumbent_good)
        month = coffee.t if month is None else month
        valid, owned, values, hot20, hot45 = {}, {}, {}, {}, {}
        for sim in (coffee, tea):
            good = sim.good
            valid[good] = (owner >= 0) & ~sim.zone_mask
            owned[good] = np.bincount(owner[valid[good]], minlength=ng)
            values[good] = sim.effective_values(0, sim.n)
            for threshold, shares in ((20., hot20), (45., hot45)):
                count = np.bincount(owner[valid[good] & (values[good] >= threshold)], minlength=ng)
                shares[good] = count / np.maximum(owned[good], 1)
            # Jomini maintains these counts incrementally at heat and owner changes.
            sim.U += 5 * ng

        asian_access = None
        for c in range(ng):
            incumbent = self.incumbent_good[c]
            cap = state.capitals.get(c)
            has_capital = cap is not None and cap >= 0 and int(owner[cap]) == c
            if not (owned["coffee"][c] or owned["tea"][c]):
                incumbent = None
                self.incumbent_since[c] = -1
            elif (not opening and incumbent == "coffee" and c not in self.tea_pivot_done
                  and self.country_faith.get(c) != "muslim" and has_capital and self.wine_background(cap) <= 0.
                  and self.incumbent_since[c] >= 0 and month - self.incumbent_since[c] >= self.tea_pivot_min_months
                  and hot20["coffee"][c] <= self.tea_pivot_coffee_max_share
                  and hot20["tea"][c] >= self.tea_pivot_tea_min_share):
                if asian_access is None:
                    asian_access = self._asian_tea_access(tea, valid["tea"])
                if c in asian_access:
                    self._pivot_to_tea(c, month, valid, hot20, asian_access[c])
                    incumbent = "tea"
                    self.incumbent_since[c] = month

            if incumbent is None:
                qualified = [
                    g for g in drinks if owned[g][c] and (
                        hot20[g][c] >= self.incumbency_acquire_share
                        or hot45[g][c] >= self.incumbency_stage3_acquire_share
                        or (has_capital and values[g][cap] >= self.incumbency_capital_acquire_x
                            and hot20[g][c] >= self.incumbency_capital_min_share))
                ]
                if qualified:
                    incumbent = max(qualified, key=lambda g: (hot20[g][c], hot45[g][c]))
                    self.incumbent_since[c] = month

            self.incumbent_good[c] = incumbent
            for good in drinks:
                rival_locks = incumbent is not None and incumbent != good
                self.country_cap[good][c] = self.preemption_k_min if rival_locks else 1.
                self.country_f_scale[good][c] = self.capacity_fatigue_floor if rival_locks else 1.
                self.country_active_sub[good][c] = (
                    self.preemption_active_sub_cap if rival_locks and hot20[incumbent][c] >= self.incumbency_active_share else 0.)

    def _asian_tea_access(self, tea, valid):
        state = self.state
        theta = self.config["params"]["theta"]
        contact_heat, _ = self._contact_market_heat(tea, theta)
        continent = np.asarray(self.timeline.graph.attrs["continent"])
        asian_holdings = valid & (continent == "asia")
        access = defaultdict(list)
        for m, rec in enumerate(state.markets):
            center = rec["center"]
            if center < 0 or continent[center] != "asia" or contact_heat[m] < theta:
                continue
            if state.regional_merchants is None:
                residents = {c for c, share in foreign_merchants(state, m).items() if share > 0}
            else:
                residents = {e["c_home"] for e in state.regional_merchants["by_market"][m] if e["share"] > 0}
            residents.update(state.owner[asian_holdings & (state.market == m)])
            for c in residents:
                access[c].append(m)
        return access

    def _pivot_to_tea(self, c, month, valid, hot20, asian_markets):
        self.tea_pivot_done.add(c)
        self.incumbent_good[c] = "tea"
        self.incumbent_since[c] = month
        coffee, tea = self.sims["coffee"], self.sims["tea"]
        before_coffee, before_tea = hot20["coffee"][c], hot20["tea"][c]
        coffee_count = tea_count = 0
        owned = self.state.owner == c
        for v in np.flatnonzero(owned & valid["coffee"] & (coffee.x > 0.)):
            new_x = coffee.x[v] * self.tea_pivot_coffee_retain
            coffee.x[v] = 0. if new_x < coffee.P.eps else new_x
            if coffee.x[v] > 0.:
                coffee.U += coffee._push(int(v))
            coffee_count += 1
        for v in np.flatnonzero(owned & valid["tea"] & (tea.x > 0.)):
            v = int(v)
            if tea.full_fatigue_blocked(v):
                continue
            old_x = float(tea.x[v])
            new_x = min(100., old_x + self.tea_pivot_tea_pulse)
            if new_x > old_x:
                tea.x[v] = new_x
                tea._note(v, new_x, month)
                tea.U += 1 + tea._push(v)
                for u in tea.g.outgoing[v]:
                    tea.U += 1 + tea._push(u)
                tea_count += 1
        for sim in (coffee, tea):
            ids = np.flatnonzero(owned & valid[sim.good])
            hot20[sim.good][c] = np.count_nonzero(sim.effective_values(0, sim.n)[ids] >= 20.) / max(1, len(ids))
        coffee.shared_country[c] *= self.tea_pivot_coffee_retain
        self.effects.setdefault(("tea", c), []).append({
            "good": "tea", "country": int(c), "multiplier": self.tea_pivot_multiplier,
            "decay_scale": 1., "policy": None, "until": int(month + self.tea_pivot_duration),
        })
        name = self.timeline.country_names[c]
        self.tea_pivot_log.append(dict(
            country=int(c), tag=self.state.countries.get(name, {}).get("tag") or name,
            month=int(month), year=1337 + month / 12.,
            coffee_share_before=float(before_coffee), tea_share_before=float(before_tea),
            affected_coffee_nodes=coffee_count, boosted_tea_nodes=tea_count, asian_tea_markets=asian_markets,
        ))

    def multiplier(self, good, country, month):
        value,policy = 1.,1.
        for effect in self.effects.get((good,country),()):
            if month < effect["until"]:
                if effect.get('policy')=='P3':
                    policy=min(policy,effect['multiplier'])
                else:
                    value *= effect["multiplier"]
        return value*policy

    def preemption_load(self,good,v):
        if self.preemption_mode in SUBTHRESHOLD_MODES:
            return self._preemption_pair(good, v)[0]
        if good not in ('coffee','tea') or 'preemption' in self.disabled_rules:
            return 0.
        c=int(self.state.owner[v])
        if c<0:
            return 0.
        other=self.sims.get('tea' if good=='coffee' else 'coffee')
        if self.config['fixed'].get('preemption_mode','legacy')!='capacity_ceiling':
            rival=max(float(other.shared_country[c]) if other else 0.,self.wine_background(v))
            return self.config['params']['preemption']*max(0.,rival-20.)
        active_rival=max(float(other.shared_country[c]),float(other.eff(v))) if other else 0.
        u_act=min(1.,max(0.,(active_rival-36.)/6.))
        active_gate=u_act*u_act*(3.-2.*u_act)
        active_excess=active_gate*max(0.,active_rival-20.)
        settled_rival=0.
        if other is not None and hasattr(other,'fatigue'):
            f_ref=float(self.config['fixed']['habit_fatigue_ref'])
            f_val=max(float(other.shared_country_fatigue[c]),float(other.fatigue[v]))
            if f_val>0.:
                oprof=self.config['profiles'][other.good]
                faith=self._receiver_faith(self.state,c,v)
                oaff=oprof.get('affinity',1.)*oprof.get('religion_group',{}).get(faith,1.)
                settled_rival=100.*float(other.P.habit_floor)*max(1.,oaff)*min(1.,f_val/f_ref)
        rival_excess=max(active_excess,max(0.,settled_rival-20.))
        wine_excess=max(0.,self.wine_background(v)-20.)
        if good in self.sims:
            self.sims[good].U+=6
        return self.config['params']['preemption']*(rival_excess+wine_excess)

    def preemption_subthreshold_load(self, good, v):
        if self.preemption_mode in SUBTHRESHOLD_MODES:
            return self._preemption_pair(good, v)[1]
        barrier = self.preemption_load(good, v)
        if self.preemption_mode == 'capacity_ceiling':
            return min(barrier, float(self.config['fixed']['preemption_subthreshold_cap']))
        return barrier

    def _preemption_pair(self, good, v):
        """Return the diagnostic capacity load and below-threshold damping."""
        if good not in ('coffee', 'tea') or 'preemption' in self.disabled_rules:
            return 0., 0.
        c = int(self.state.owner[v])
        if c < 0:
            return 0., 0.
        if self.preemption_mode == COUNTRY_CAP_MODE:
            wine_b = self._wine_preemption(v)
            b_sub = min(self.preemption_subthreshold_cap, wine_b + self.country_active_sub[good][c])
            proxy = max(1., math.nextafter(self.preemption_subthreshold_cap, math.inf))
            return (proxy if self.country_cap[good][c] < 1. else wine_b), b_sub
        other = self.sims.get('tea' if good == 'coffee' else 'coffee')
        inc = self.incumbent_good[c]
        active_excess = settled_rival = 0.
        if other is not None:
            if inc == other.good:
                active_rival = max(float(other.shared_country[c]), float(other.eff(v)), self.incumbency_active_floor)
                active_excess = max(0., active_rival - 20.)
            elif inc is None:
                loc_r = float(other.eff(v))
                u_act = min(1., max(0., (loc_r - 36.) / 6.))
                active_excess = u_act * u_act * (3. - 2. * u_act) * max(0., loc_r - 20.)
            if hasattr(other, 'fatigue') and other.ever_stage3[v]:
                f_loc = float(other.fatigue[v])
                u_hab = min(1., max(0., (f_loc - self.habit_fatigue_min)
                                   / (self.habit_fatigue_ref - self.habit_fatigue_min)))
                hab_gate = u_hab * u_hab * (3. - 2. * u_hab)
                oprof = self.config['profiles'][other.good]
                faith = self._receiver_faith(self.state, c, v)
                oaff = oprof.get('affinity', 1.) * oprof.get('religion_group', {}).get(faith, 1.)
                settled_rival = hab_gate * 100. * float(other.P.habit_floor) * max(1., oaff)
        wine_excess = max(0., self.wine_background(v) - 20.)
        rival_ceiling_excess = max(active_excess, max(0., settled_rival - 20.))
        preemption = self.config['params']['preemption']
        b_ceiling = preemption * (rival_ceiling_excess + wine_excess)
        wine_b = preemption * wine_excess
        active_b = min(preemption * active_excess, self.preemption_active_sub_cap)
        b_sub = min(self.preemption_subthreshold_cap, wine_b + active_b)
        if good in self.sims:
            self.sims[good].U += 14
        return b_ceiling, b_sub

    def _wine_preemption(self, v):
        return self.config["params"]["preemption"] * max(0., self.wine_background(v) - 20.)

    def wine_background(self, v):
        if "wine" in self.disabled_rules:
            return 0.
        cfg = self.config["wine_background"]
        geographic = (self.timeline.graph.attrs["continent"][v] == "europe" if "R3" in self.rollbacks else
                      self.timeline.graph.attrs["region"][v] in cfg["regions"])
        return float(cfg["value"]) if geographic and self.state.religion_group[v] == cfg["religion_group"] else 0.

    def ownership_evidence(self,c,v):
        """Diagnostic labels for the current political input, never a rule."""
        name=self.timeline.graph.names[v]
        out=[]
        for fact in self.timeline.facts:
            if fact['id'] not in self.state.facts_active or fact['kind'] not in ('ownership','ownership_region'):
                continue
            if self.timeline.resolve_actor(fact, self.state.owner, self.state.countries)!=c:
                continue
            if fact['kind']=='ownership':
                matches=fact['location']==name
            else:
                matches=(name not in fact.get('exclude_locations',()) and all(self.timeline.graph.attrs[k][v] in
                    (value if isinstance(value,list) else [value]) for k,value in fact['where'].items()))
                if fact.get('previous_owner_tag'):
                    previous=self.timeline.graph.attrs.get('owner_tag')
                    matches &= previous is not None and previous[v]==fact['previous_owner_tag']
            if matches:
                out.append(fact['id'])
        return out

    def apply_state(self, first=False):
        state = self.state
        previous_sim = next(iter(self.sims.values()))
        old = previous_sim.g.attrs
        physical = (first or not np.array_equal(state.owner, previous_sim.owner)
                    or not np.array_equal(state.population, old.get('population'))
                    or not np.array_equal(state.market, old.get('market'))
                    or state.culture != old.get('culture') or state.religion != old.get('religion')
                    or state.religion_group != old.get('religion_group')
                    or state.capitals != getattr(self, 'applied_capitals', None))
        market_demography = (first or not np.array_equal(state.population,old.get('population'))
                             or not np.array_equal(state.market,old.get('market'))
                             or state.religion_group != old.get('religion_group'))
        previous_countries,previous_markets=self.current_countries,self.current_markets
        self.current_countries={self.timeline.country_index[name] for name in state.countries}
        self.current_markets={m for m,rec in enumerate(state.markets) if rec.get('present',rec['center']>=0)}
        reset_groups=len(previous_countries|self.current_countries)+len(previous_markets|self.current_markets)
        self.raw_nodes = {good:[v for v,r in enumerate(state.raw_material) if r == good] for good in GOODS}
        valid = state.owner >= 0
        self.country_population = np.bincount(state.owner[valid], weights=state.population[valid],
                                               minlength=len(self.timeline.country_names))
        self.capital_market = np.full(len(self.timeline.country_names)+1,-2,dtype=int)
        for c,v in state.capitals.items():self.capital_market[c] = state.market[v]
        self.country_faith = {}
        for c, v in state.capitals.items():
            rec = state.countries.get(self.timeline.country_names[c], {})
            self.country_faith[c] = (None if rec.get('no_state_religion') else
                rec.get('religion_group') or self.timeline.faith_groups.get(rec.get('religion')) or state.religion_group[v])
        self.country_markets = {c: [] for c in state.capitals}
        self.country_links=defaultdict(list)
        for link in state.links:self.country_links[link['actor']].append(link)
        for m, rec in enumerate(state.markets):
            for c in rec["merchants"]:
                if c in self.country_markets:
                    self.country_markets[c].append(m)
        if not physical:
            # Marriage/residency/official-faith metadata cannot discard a
            # partially completed physical population/x aggregation.
            for sim in self.sims.values():
                sim.U += 2*reset_groups
            self.record_world_state()
            return
        if self.domestic_market_relay or self.capital_ownership_relay:
            component_changed = (first or state.capitals != self.applied_capitals
                                 or not np.array_equal(state.owner, previous_sim.owner))
            self._apply_ownership_relay_state(component_changed)
        self.country_neighbors = {c: set() for c in state.capitals}
        for v, neighbors in enumerate(self.timeline.graph.incoming):
            c = int(state.owner[v])
            if c in self.country_neighbors:
                self.country_neighbors[c].update(int(state.owner[u]) for u in neighbors
                                                 if state.owner[u] >= 0 and state.owner[u] != c)
        self.market_members=[[] for _ in state.markets]
        for v,m in enumerate(state.market):
            if m>=0:
                self.market_members[int(m)].append(v)
        new_owner = state.owner.tolist()
        moved = np.flatnonzero(state.owner != np.asarray(previous_sim.owner,dtype=int)).tolist()
        members = [[] for _ in range(previous_sim.ng)]
        for v,c in enumerate(new_owner):
            if c>=0:members[c].append(v)
        continent = self.timeline.graph.attrs["continent"]
        self.foreign_members = {c:[v for v in members[c] if continent[v] != continent[cap]]
                                for c,cap in state.capitals.items()}
        if market_demography:
            faith = [defaultdict(float) for _ in state.markets]
            for v,m in enumerate(state.market):
                if m>=0 and state.religion_group[v] is not None:
                    faith[m][state.religion_group[v]] += state.population[v]
            self.market_faith = [max(row,key=row.get) if row else None for row in faith]
        population_list,market_list = state.population.tolist(),state.market.tolist()
        for sim in self.sims.values():
            changed = [v for v in moved if v not in sim.zones]
            # Materialise incoming land before changing the owner. Rebase a new
            # country's lazy scale if division would overflow the one-x range.
            incoming_values = {v: sim.eff(v) for v in changed}
            rebase = set()
            for v, value in incoming_values.items():
                c = int(state.owner[v])
                if c >= 0 and sim.decaying[c] and value > 100 * (sim.habit[c] + (1-sim.habit[c])*sim.S[c]):
                    rebase.add(c)
            for c in rebase:
                factor=sim.habit[c]+(1-sim.habit[c])*sim.S[c]
                for v in sim.members_of[c]:
                    if v in sim.zones:
                        continue
                    sim.x[v] = sim.eff(v)
                    sim.U += 4
                sim.habit[c] = min(1.,sim.habit[c]/factor) if factor > 0 else 0.
                sim.S[c] = 1.
                sim.U += 3
            sim.owner = new_owner
            sim.g.owner = sim.owner
            sim.members_of = [vs.copy() for vs in members]
            for v, value in incoming_values.items():
                c = sim.owner[v]
                scale = (sim.habit[c] + (1-sim.habit[c])*sim.S[c]) if c >= 0 and sim.decaying[c] else 1.
                sim.x[v] = value / scale
                sim.U += 7 + sim._push(v)
            sim.g.attrs.update(population=population_list, market=market_list,
                               culture=state.culture, religion=state.religion, religion_group=state.religion_group)
            sim.g.in_weight = sim.w = None  # Every adjacency, including straits, has weight one.
            if hasattr(sim,"reset_aggregation"):
                sim.reset_aggregation()
            # These are imported engine relationships, not simulated state.
            # Only the effects of ownership hooks and shared-aggregate reset
            # are simulated work; copying a Python snapshot is not an EU5 scan.
            if not first:
                sim.U += 2*reset_groups
        self.applied_capitals = dict(state.capitals)
        self.record_world_state()

    def _apply_ownership_relay_state(self, component_changed):
        state = self.state
        graph = self.timeline.graph
        meter = next(iter(self.sims.values()))
        if component_changed:
            self.capital_component = {}
            self._capital_connected = np.zeros(len(state.owner), dtype=bool)
            meter.U += len(state.owner)
            for c, cap in sorted(state.capitals.items()):
                meter.U += 2
                if cap < 0 or int(state.owner[cap]) != c:
                    continue
                component = {cap}
                frontier = deque([cap])
                while frontier:
                    u = frontier.popleft()
                    self._capital_connected[u] = True
                    meter.U += 2 + len(graph.outgoing[u])
                    for v in graph.outgoing[u]:
                        if state.owner[v] == c and v not in component:
                            component.add(v)
                            frontier.append(v)
                self.capital_component[c] = component

        # Reindex after demographic or market changes without rerunning BFS.
        centers = [(m, rec["center"]) for m, rec in enumerate(state.markets) if rec["center"] >= 0]
        self._ownership_centers = defaultdict(list)
        self._ownership_center_owner = np.full(len(state.markets), -1, dtype=int)
        for m, v in centers:
            c = int(state.owner[v])
            self._ownership_center_owner[m] = c
            if c >= 0 and self._capital_connected[v]:
                self._ownership_centers[c].append((m, v))

        self._ownership_nodes = np.flatnonzero((state.owner >= 0) & (state.market >= 0) & (state.population > 0))
        members = defaultdict(list)
        for u in self._ownership_nodes.tolist():
            members[int(state.owner[u]), int(state.market[u])].append(u)
        groups = sorted(members)
        self._ownership_groups = defaultdict(list)
        self._ownership_group_index = np.full(len(state.owner), -1, dtype=int)
        for i, (c, m) in enumerate(groups):
            self._ownership_groups[c].append((m, i))
            self._ownership_group_index[members[c, m]] = i
        self._ownership_group_count = len(groups)
        meter.U += 5 * len(state.owner) + 5 * len(centers) + 3 * len(groups)
        if self.intercontinental_enclave_relay:
            continent = graph.attrs["continent"]
        for sim in self.sims.values():
            outbound = {}
            for i, key in enumerate(groups):
                nodes = np.asarray(members[key], dtype=int)
                if self.capital_ownership_relay:
                    sim.U += 2 * len(nodes)
                    nodes = nodes[~self._capital_connected[nodes] & ~sim.zone_mask[nodes]]
                    if self.intercontinental_enclave_relay:
                        c, _ = key
                        cap = state.capitals.get(c, -1)
                        sim.U += 2
                        if cap < 0 or int(state.owner[cap]) != c:
                            nodes = nodes[:0]
                        elif nodes.size:
                            home_continent = continent[cap]
                            sim.U += 1 + 2 * len(nodes)
                            overseas = np.fromiter((continent[int(u)] != home_continent for u in nodes),
                                                   dtype=bool, count=len(nodes))
                            nodes = nodes[overseas]
                else:
                    nodes = nodes[~sim.zone_mask[nodes]]
                sim.U += 3 * len(members[key]) + 2 * len(nodes)
                if nodes.size:
                    population = state.population[nodes]
                    outbound[i] = (int(nodes[population.argmax()]), float(population.sum()))
            sim.ownership_outbound = outbound

    def _ownership_relay_candidates(self, sim, contact_heat, theta):
        state = self.state
        nodes = self._ownership_nodes
        vals = sim.effective_values(0, sim.n)
        hot = vals[nodes] >= theta
        if sim.merchant_market_live_source:
            hot |= sim.origin_node_mask[nodes]
        sources = nodes[hot]
        group = self._ownership_group_index[sources]
        contig = self._capital_connected[sources]
        market = state.market[sources]
        colonial = (~contig & (state.owner[sources] == self._ownership_center_owner[market])
                    & (contact_heat[market] >= theta))
        size = self._ownership_group_count
        contig_pop = np.bincount(group[contig], weights=state.population[sources[contig]], minlength=size)
        colonial_pop = np.bincount(group[colonial], weights=state.population[sources[colonial]], minlength=size)
        contig_witness = np.full(size, -1, dtype=int)
        colonial_witness = np.full(size, -1, dtype=int)
        any_witness = np.full(size, -1, dtype=int)
        np.maximum.at(contig_witness, group[contig], sources[contig])
        np.maximum.at(colonial_witness, group[colonial], sources[colonial])
        np.maximum.at(any_witness, group, sources)
        sim.U += 4 * sim.n + 3 * len(nodes) + 15 * len(sources) + 5 * size

        candidates = []
        for c, cap in sorted(state.capitals.items()):
            sim.U += 5
            if c not in self.capital_component:
                continue
            m_cap = int(state.market[cap])
            total = self.country_population[c]
            if m_cap < 0 or total <= 0:
                continue
            targets = {}
            if not sim.zone_mask[cap] and (contact_heat[m_cap] < theta or vals[cap] < theta):
                targets[m_cap] = cap
            for m, v in self._ownership_centers[c]:
                sim.U += 4
                if m != m_cap and not sim.zone_mask[v] and contact_heat[m] < theta:
                    targets[m] = v
            hot_domestic, hot_colonial = [], []
            cap_witness = cap
            groups = self._ownership_groups[c]
            for m, i in groups:
                sim.U += 4
                if contig_pop[i] > 0:
                    hot_domestic.append((m, i))
                if m != m_cap and colonial_pop[i] > 0:
                    hot_colonial.append((m, i))
                if m == m_cap and any_witness[i] >= 0:
                    cap_witness = int(any_witness[i])
            for m_dst, target in sorted(targets.items()):
                domestic = [(m, i) for m, i in hot_domestic if m != m_dst]
                colonies = hot_colonial if m_dst == m_cap else []
                land_pop = sum(contig_pop[i] for _, i in domestic)
                overseas_pop = sum(colonial_pop[i] for _, i in colonies)
                effective = land_pop + self.ownership_colonial_inbound_scale * overseas_pop
                sim.U += 4 + len(hot_domestic) + 3 * (len(domestic) + len(colonies))
                if effective > 0:
                    witness = max([contig_witness[i] for _, i in domestic] + [colonial_witness[i] for _, i in colonies])
                    source_markets = sorted({m for m, _ in domestic} | {m for m, _ in colonies})
                    candidates.append((c, target, m_dst, int(witness), source_markets, effective / total,
                                       (land_pop + overseas_pop) / total, "domestic_inbound"))
            if contact_heat[m_cap] >= theta:
                for m, i in groups:
                    sim.U += 4
                    if m == m_cap or m in targets or contact_heat[m] >= theta or i not in sim.ownership_outbound:
                        continue
                    target, owned_pop = sim.ownership_outbound[i]
                    raw = owned_pop / total
                    effective = raw * self.ownership_enclave_outbound_scale
                    if effective > 0:
                        candidates.append((c, target, m, cap_witness, [m_cap], effective, raw,
                                           "capital_to_enclave_outbound"))
        return candidates

    def _sovereign_capital_relay_candidates(self, sim, contact_heat, native_x, theta):
        state = self.state
        nodes = self._ownership_nodes
        vals = sim.effective_values(0, sim.n)
        live_hot = vals[nodes] >= theta
        connected = self._capital_connected[nodes]
        contig = nodes[connected & live_hot]
        colonial_hot = live_hot | sim.origin_node_mask[nodes] if sim.merchant_market_live_source else live_hot
        colonial = nodes[~connected & colonial_hot]
        markets = state.market[colonial]
        overseas = colonial[(state.owner[colonial] == self._ownership_center_owner[markets])
                            & (contact_heat[markets] >= theta)]
        size = self._ownership_group_count
        land_groups = self._ownership_group_index[contig]
        sea_groups = self._ownership_group_index[overseas]
        contig_pop = np.bincount(land_groups, weights=state.population[contig], minlength=size)
        colonial_pop = np.bincount(sea_groups, weights=state.population[overseas], minlength=size)
        witness_by_group = np.full(size, -1, dtype=int)
        np.maximum.at(witness_by_group, land_groups, contig)
        np.maximum.at(witness_by_group, sea_groups, overseas)
        sim.U += (4 * sim.n + (8 + 2 * sim.merchant_market_live_source) * len(nodes)
                  + 6 * len(colonial) + 7 * (len(contig) + len(overseas)) + 3 * size)

        candidates = []
        home_heat = native_x if sim.merchant_market_live_source else contact_heat
        for c, cap in sorted(state.capitals.items()):
            sim.U += 5
            if c not in self.capital_component:
                continue
            m_cap = int(state.market[cap])
            total = self.country_population[c]
            if m_cap < 0 or total <= 0:
                continue
            if vals[cap] < theta and not sim.zone_mask[cap]:
                land_pop = overseas_pop = 0.
                witness = -1
                sources = []
                for m, i in self._ownership_groups[c]:
                    sim.U += 5
                    if m == m_cap or witness_by_group[i] < 0:
                        continue
                    land_pop += contig_pop[i]
                    overseas_pop += colonial_pop[i]
                    witness = max(witness, witness_by_group[i])
                    sources.append(m)
                    sim.U += 5
                effective_pop = (self.ownership_land_inbound_scale * land_pop
                                 + self.ownership_colonial_inbound_scale * overseas_pop)
                sim.U += 4
                if effective_pop > 0:
                    # The owner/market index already lists each country's markets in sorted order.
                    candidates.append((c, cap, m_cap, int(witness), sources, effective_pop / total,
                                       (land_pop + overseas_pop) / total, "domestic_inbound"))
                    sim.U += 5
            if vals[cap] >= theta and home_heat[m_cap] >= theta:
                for m, i in self._ownership_groups[c]:
                    sim.U += 4
                    if m == m_cap or contact_heat[m] >= theta or i not in sim.ownership_outbound:
                        continue
                    target, owned_pop = sim.ownership_outbound[i]
                    raw = owned_pop / total
                    effective = raw * self.ownership_enclave_outbound_scale
                    sim.U += 4
                    if effective > 0:
                        candidates.append((c, target, m, int(cap), [m_cap], effective, raw,
                                           "capital_to_enclave_outbound"))
                        sim.U += 4
        return candidates

    def _deliver_ownership_relay(self, sim, candidates, cfg):
        state = self.state
        profile = self.config["profiles"][sim.good]
        for c, target, market, witness, sources, effective, raw, direction in candidates:
            culture = state.countries.get(self.timeline.country_names[c], {}).get("culture") or state.culture[target]
            affinity = (profile.get("affinity", 1.) * profile.get("religion_group", {})
                        .get(self._receiver_faith(state, c, target), 1.) * profile.get("culture", {}).get(culture, 1.))
            barrier = self.preemption_subthreshold_load(sim.good, target)
            probability = -math.expm1(-cfg["lambda_ownership"] * effective * affinity / (12. * (1. + barrier)))
            sim.U += 8
            if sim.ownership_rng.random() < probability:
                outbound = direction == "capital_to_enclave_outbound"
                capped = self.intercontinental_enclave_relay and outbound
                if capped:
                    sim.U += 2
                    below_stage2 = sim.eff(target) < cfg["theta"]
                    if below_stage2 and not sim.spreading:
                        sim.open_wave("ownership_success")
                elif not sim.spreading and sim.eff(target) < cfg["theta"]:
                    sim.open_wave("ownership_success")
                evidence = list(dict.fromkeys(self.ownership_evidence(c, witness) + self.ownership_evidence(c, target)))
                source = {
                    "node": witness, "population_share": float(raw), "effective_share": float(effective),
                    "direction": direction, "target_market": market, "source_markets": sources, "facts": evidence,
                }
                accepted = False
                if not capped or below_stage2:
                    accepted = sim.inject(target, self.ownership_location_pulse, "ownership", source)
                elif hasattr(sim, "observe_ownership_skip"):
                    sim.observe_ownership_skip(target, self.ownership_location_pulse, source)
                if self.capital_ownership_relay:
                    key = (direction, c, target)
                    sim.ownership_calls[key] += 1
                    sim.ownership_acceptances[key] += int(accepted)
                    sim.U += 3
                    if (outbound and self.ownership_enclave_market_pulse > 0
                            and (not capped or not sim.full_fatigue_blocked(target))):
                        sim.queue_merchant_market_receipt(target, market, False, accepted, sources, evidence, c,
                                                          channel="ownership", requested_pulse=self.ownership_enclave_market_pulse)
                else:
                    sim.queue_merchant_market_receipt(target, market, False, accepted, sources, evidence, c,
                                                      channel="ownership", requested_pulse=self.ownership_market_pulse)

    def record_world_state(self):
        if not any(sim.P.frames_every for sim in self.sims.values()):
            return
        state = self.state
        self.world_log.append({"month": next(iter(self.sims.values())).t, "date": state.snapshot_date,
                               "owner": state.owner.tolist(), "market": state.market.tolist(),
                               "group_labels": [state.countries.get(c,{}).get("tag") or c for c in self.timeline.country_names],
                               "facts": state.facts_active})

    def _receiver_faith(self, state, country_idx, loc_idx):
        if country_idx in self.country_faith:
            return self.country_faith[country_idx]
        rec = state.countries.get(self.timeline.country_names[country_idx], {})
        if rec.get("no_state_religion"):
            return None
        return rec.get("religion_group") or self.timeline.faith_groups.get(rec.get("religion")) or state.religion_group[loc_idx]

    def _regional_contact_pairs(self, state, contact_heat, cfg):
        """Construct forward and reverse merchant contact candidates from merged regional entries."""
        theta = cfg["theta"]
        regional = state.regional_merchants
        pairs = []
        hot_center_markets_by_owner = defaultdict(list)
        for j, rec_j in enumerate(state.markets):
            if contact_heat[j] >= theta and rec_j["center"] >= 0:
                owner_j = int(state.owner[rec_j["center"]])
                if owner_j >= 0:
                    hot_center_markets_by_owner[owner_j].append(int(j))
        for m, rec in enumerate(state.markets):
            center = rec["center"]
            if center < 0 or contact_heat[m] < theta:
                continue
            center_owner = int(state.owner[center])
            for e in regional["by_market"][m]:
                v_home = e["v_home"]
                c_home = e["c_home"]
                if (v_home >= 0 and int(state.owner[v_home]) == c_home
                        and center_owner != c_home and int(state.market[v_home]) != m):
                    ev = list(e["res_facts"]) + list(e["arch_ids"])
                    pairs.append((m, c_home, e["share"], v_home, c_home, ev, [int(m)]))
        for m, rec in enumerate(state.markets):
            center = rec["center"]
            if center < 0 or contact_heat[m] >= theta:
                continue
            center_owner = int(state.owner[center])
            if center_owner < 0:
                continue
            rev_by_res = {}
            for e in regional["reverse_by_market"][m]:
                c_home = e["c_home"]
                if c_home == center_owner:
                    continue
                bucket = None
                if e["arch_ids"] and e["v_home"] >= 0:
                    m_home = int(state.market[e["v_home"]])
                    if m_home >= 0 and state.markets[m_home]["center"] == e["v_home"] and contact_heat[m_home] >= theta:
                        bucket = rev_by_res.setdefault(c_home, dict(res_share=0.0, arch_sum=0.0, res_ev=[], arch_ev=[], src_mkts=set()))
                        bucket["arch_sum"] += e["arch_share"]
                        bucket["arch_ev"].extend(e["arch_ids"])
                        bucket["src_mkts"].add(m_home)
                if e["res_facts"] and c_home in hot_center_markets_by_owner:
                    if bucket is None:
                        bucket = rev_by_res.setdefault(c_home, dict(res_share=0.0, arch_sum=0.0, res_ev=[], arch_ev=[], src_mkts=set()))
                    bucket["res_share"] = max(bucket["res_share"], e["res_share"])
                    bucket["res_ev"].extend(e["res_facts"])
                    bucket["src_mkts"].update(hot_center_markets_by_owner[c_home])
            for c_home, bucket in sorted(rev_by_res.items()):
                rev_share = max(bucket["res_share"], bucket["arch_sum"])
                if rev_share <= 0.0 or not bucket["src_mkts"]:
                    continue
                src_sorted = sorted(bucket["src_mkts"])
                ev = sorted(set(bucket["res_ev"])) + bucket["arch_ev"]
                pairs.append((m, center_owner, rev_share, center, c_home, ev, src_sorted))
        return pairs

    def prepare_good(self, sim, opening=False):
        t, state, cfg, fixed = sim.t, self.state, self.config["params"], self.config["fixed"]
        # At most 100 years in one wave; no named or calendar wave registry.
        if sim.wave_end is not None and t >= sim.wave_end and sim.spreading:
            sim.spreading = False
            sim.cleanup_pending = sim.length > 0
            sim.round_remaining = 0
            sim.renew_cursor,sim.wake_cursor=sim.ng,sim.n
        if sim.good == "coffee" and sim.origin_node is None and t >= sim.origin_month:
            where=self.config["profiles"]["coffee"].get("origin_where",{})
            candidates = [v for v in self.raw_nodes["coffee"] if self.country_faith.get(int(state.owner[v])) == "muslim"
                          and all(sim.g.attrs[k][v] in (val if isinstance(val,list) else [val]) for k,val in where.items())]
            sim.U += len(self.raw_nodes["coffee"]) * 4
            if candidates:
                sim.origin_node = sim.origin_rng.choices(candidates, weights=[max(fixed['minimum_origin_population'], state.population[v]) for v in candidates])[0]
                sim.origin_month=t  # The finite source lasts from actual activation, including delayed conditions in O.
                sim.source_market = int(state.market[sim.origin_node]) if state.market[sim.origin_node] >= 0 else None
                sim.open_wave()
        if (sim.good == "coffee" and sim.origin_node is not None and
                sim.origin_month <= t and (t-sim.origin_month)*sim.endogenous_time_scale < fixed["origin_duration"] and
                state.raw_material[sim.origin_node] == "coffee" and
                self.country_faith.get(int(state.owner[sim.origin_node])) == "muslim"):
            source_amount=fixed['origin_amount']
            if sim.endogenous_time_scale != 1.:source_amount *= sim.endogenous_time_scale;sim.U+=1
            sim.sources = {sim.origin_node: source_amount}
            sim.U += 2 + sim._push(sim.origin_node)
        else:
            sim.sources = {}
        if self.evaluator is not None and sim.good=='coffee' and sim.origin_node is not None:
            c=int(state.owner[sim.origin_node])
            self.evaluator.origin_countries['coffee']={c} if c>=0 else set()
        contact_heat, native_x = self._contact_market_heat(sim, cfg['theta'])
        if sim.merchant_market_live_source:
            sim.U += 4 * len(contact_heat)
        if not opening and (sim.market_tradition or sim.contact_market_reader == 'market_x') and sim.market_strength_month != t:
            raise RuntimeError('Contact requires the current monthly market snapshot')
        if state.regional_merchants is not None:
            pairs = self._regional_contact_pairs(state, contact_heat, cfg)
        else:
            pairs = [(m, c, share, state.capitals[c], c, None, None)
                     for m, rec in enumerate(state.markets) if contact_heat[m] >= cfg["theta"]
                     for c, share in foreign_merchants(state, m).items() if c in state.capitals
                     and rec["center"] >= 0 and state.owner[rec["center"]] != c
                     and state.market[state.capitals[c]] != m]
            # Reverse residency: the owner of an obsessed market has residents abroad.
            source_countries = {int(state.owner[rec["center"]]) for m,rec in enumerate(state.markets)
                                if contact_heat[m] >= cfg["theta"] and rec["center"] >= 0 and state.owner[rec["center"]] >= 0}
            for m, rec in enumerate(state.markets):
                for c, share in foreign_merchants(state, m).items():
                    if c in source_countries and rec["center"] >= 0 and contact_heat[m] < cfg["theta"]:
                        center_owner = int(state.owner[rec["center"]])
                        if center_owner >= 0 and center_owner != c:
                            pairs.append((m, center_owner, share, rec["center"], c, None, None))
        merchant_scan = (len(state.regional_merchants["entries"]) if state.regional_merchants is not None
                         else sum(len(m["merchants"]) for m in state.markets))
        sim.U += 3*len(self.current_markets)+4*merchant_scan
        if "contact" in self.disabled_rules:
            pairs = []
        ownership = []
        if self.domestic_market_relay or self.capital_ownership_relay:
            relay = (self._sovereign_capital_relay_candidates(sim, contact_heat, native_x, cfg["theta"])
                     if self.capital_ownership_relay else self._ownership_relay_candidates(sim, contact_heat, cfg["theta"]))
            ownership_pairs = {(c, m, src) for c, _, m, _, sources, *_ in relay for src in sources}
        else:
            for c, cap in state.capitals.items():
                sim.U += 5
                source=sim.ownership_source[c]
                if ("ownership" not in self.disabled_rules and source >= 0 and state.owner[source] == c and
                        state.market[source] != state.market[cap] and sim.eff(cap) < 20 and sim.eff(source) >= 20
                        and self.country_population[c] > 0 and sim.owned_hot_population[c] > 0):
                    ownership.append((c,cap,source,sim.owned_hot_population[c]/self.country_population[c]))
            ownership_pairs = {(c,int(state.market[source])) for c,_,source,_ in ownership}
        new_pairs = {(m,c,target,resident) for m,c,_,target,resident,_,_ in pairs} - sim.seen_pairs
        new_ownership = ownership_pairs - sim.seen_ownership
        if not opening and (new_pairs or new_ownership):
            sim.open_wave("contact_pair" if new_pairs else "ownership_pair")
        sim.seen_pairs.update((m,c,target,resident) for m,c,_,target,resident,_,_ in pairs)
        sim.seen_ownership.update(ownership_pairs)
        if opening:
            return
        contact_amount = (cfg['contact_amount'] if sim.merchant_location_pulse is None
                          else sim.merchant_location_pulse)
        for m, c, share, cap, resident, explicit_evidence, explicit_sources in pairs:
            profile = self.config["profiles"][sim.good]
            affinity = profile.get("affinity",1.) * profile.get("religion_group", {}).get(self._receiver_faith(state, c, cap), 1.)
            culture = state.countries.get(self.timeline.country_names[c],{}).get("culture") or state.culture[cap]
            affinity *= profile.get("culture",{}).get(culture,1.)
            subthreshold = self.preemption_mode in SUBTHRESHOLD_MODES
            if subthreshold:
                ceiling_barrier, barrier = self._preemption_pair(sim.good, cap)
            else:
                barrier=self.preemption_load(sim.good,cap)
            sim.U += 8
            if sim.contact_rng.random() < -math.expm1(-cfg["lambda_contact"] * share * affinity / (12*(1+barrier))):
                if not sim.spreading and sim.eff(cap) < cfg['theta']:
                    sim.open_wave("contact_success")
                reverse = bool(contact_heat[m] < cfg['theta'])
                if explicit_evidence is not None:
                    evidence = list(explicit_evidence)
                    if reverse and explicit_sources:
                        src_center = state.markets[explicit_sources[0]]['center']
                        if src_center >= 0 and int(state.owner[src_center]) == resident:
                            evidence += self.ownership_evidence(resident, src_center)
                else:
                    evidence=[f['id'] for f in self.timeline.facts if f['id'] in state.facts_active and f['kind']=='residency'
                              and self.timeline.resolve_actor(f, state.owner, state.countries)==resident
                              and state.market[self.timeline.names[f['location']]]==m]
                    center=state.markets[m]['center']
                    if center>=0 and state.owner[center]==resident:
                        evidence+=self.ownership_evidence(resident,center)
                for fact_id in evidence:
                    self.fact_contacts[fact_id] += 1
                before_contact = sim.eff(cap) if sim.market_tradition or 'contact_market_readers' in fixed else None
                accepted = sim.inject(cap, contact_amount, "contact", {"market":m,"facts":evidence,"resident":int(resident),
                           "reverse":reverse})
                if sim.market_tradition or 'contact_market_readers' in fixed:
                    source_markets = (list(explicit_sources) if explicit_sources is not None else
                                      ([int(j) for j,rec in enumerate(state.markets)
                                        if contact_heat[j] >= cfg['theta'] and rec['center'] >= 0
                                        and state.owner[rec['center']] == resident] if reverse else [int(m)]))
                    if sim.merchant_market_pulse:sim.queue_merchant_market_receipt(cap,m,reverse,accepted,source_markets,evidence,resident)
                    # Reverse m is the cold destination, never the hot-source witness.
                    self.contact_signal_diagnostics.append(dict(good=sim.good,month=int(t),
                        reader=sim.merchant_contact_reader,reverse=reverse,resident=int(resident),
                        target_node=int(cap),target_market=int(state.market[cap]),
                        source_markets=source_markets,source_witness=source_markets[0] if source_markets else None,
                        source_market_x=[float(sim.market_x[j]) for j in source_markets],
                        source_shared_market=[float(sim.shared_market[j]) for j in source_markets],
                        source_signal=[float(contact_heat[j]) for j in source_markets],
                        source_markers=[bool(sim.market_marker[j]) for j in source_markets] if sim.market_tradition else None,
                        **(dict(source_origin_markets=[bool(sim.origin_market_mask[j]) for j in source_markets],
                                source_native_market_x=[float(native_x[j]) for j in source_markets])
                           if sim.merchant_market_live_source else {}),
                        target_marker=bool(sim.market_marker[state.market[cap]]) if sim.market_tradition and state.market[cap]>=0 else None,
                        target_signal=float(contact_heat[int(state.market[cap])]) if state.market[cap]>=0 else None,
                        probability=-math.expm1(-cfg['lambda_contact']*share*affinity/(12*(1+barrier))),
                        offered_amount=float(contact_amount),accepted=bool(accepted),actual_delta=float(sim.eff(cap)-before_contact),
                        **(dict(target_location_x_before=float(before_contact), target_location_x_after=float(sim.eff(cap)),
                                target_location_fatigue=float(sim.fatigue[cap]),
                                target_location_rival_barrier=float(ceiling_barrier if subthreshold else barrier),
                                facts=evidence) if sim.merchant_location_pulse is not None else {}),
                        **(dict(target_location_subthreshold_barrier=float(barrier)) if subthreshold else {})))
                if accepted:
                    for fact_id in evidence:
                        self.fact_contact_inputs[fact_id] += 1
                        self.fact_contact_by_good[sim.good][fact_id] += 1
        if self.domestic_market_relay or self.capital_ownership_relay:
            self._deliver_ownership_relay(sim, relay, cfg)
            return
        # Ownership is an actual-intensity channel, never raw-material => habit.
        for c,cap,source,fraction in ownership:
            profile = self.config["profiles"][sim.good]
            affinity = profile.get("affinity", 1.) * profile.get("religion_group", {}).get(self.country_faith.get(c), 1.)
            culture = state.countries.get(self.timeline.country_names[c], {}).get("culture") or state.culture[cap]
            affinity *= profile.get("culture", {}).get(culture, 1.)
            sim.U+=8
            if sim.ownership_rng.random() < -math.expm1(-cfg["lambda_ownership"] * fraction * affinity / (12*(1+(
                    self.preemption_subthreshold_load(sim.good,cap) if self.preemption_mode in SUBTHRESHOLD_MODES
                    else self.preemption_load(sim.good,cap))))):
                if not sim.spreading:
                    sim.open_wave("ownership_success")
                sim.inject(cap, cfg["contact_amount"], "ownership", {"node":int(source), "population_share":float(fraction),
                           'facts':self.ownership_evidence(c,source)})

    @staticmethod
    def _contact_market_heat(sim, theta):
        if sim.merchant_market_live_source:
            # The newest external receipts cannot activate another trade link.
            native_x = sim.market_x - sim.merchant_external_delta
            return np.where(sim.origin_market_mask, theta, native_x), native_x
        contact_heat = (sim.market_marker.astype(float) * theta if sim.market_tradition else
                        sim.market_x if sim.contact_market_reader == 'market_x' else sim.shared_market)
        return contact_heat, contact_heat

    def diagnostics(self):
        state, country_x, market_x, capital_x, values = self.state, {}, {}, {}, {}
        market_population = np.zeros(len(state.markets))
        ng = len(self.timeline.country_names)
        for good, sim in self.sims.items():
            x = sim.effective_values(0, sim.n)
            values[good] = x
            reached = [v for v in sim.arrivals_this_month if sim.arrival_kind[v] == "adjacency"]
            if reached:
                entries = [(v, t) for v, t in sim.entries.items() if x[v] >= 1 and t <= sim.t-1]
                signature = (tuple(entries), (state.owner>=0).tobytes()) if sim.owned_transmission() else tuple(entries)
                if signature != sim.distance_signature:
                    dist, root = [-1]*sim.n, [-1]*sim.n
                    queue = deque()
                    for v, t in sorted(entries, key=lambda row: (row[1], row[0])):
                        dist[v], root[v] = 0, v
                        queue.append(v)
                    while queue:
                        v = queue.popleft()
                        for u in sim.g.outgoing[v]:
                            if dist[u] < 0 and sim.edge_allowed(v,u):
                                dist[u], root[u] = dist[v]+1, root[v]
                                queue.append(u)
                    sim.distance_signature, sim.distance_cache = signature, (dist, root)
                dist, root = sim.distance_cache
                for v in reached:
                    if root[v] >= 0:
                        dt = sim.arrival[v] - sim.entries[root[v]]
                        if dt >= 12:
                            sim.land_speeds.append(dist[v] * 12 / dt)
            country_x[good], _ = weighted_means(x, state.owner, state.population, ng)
            market_weights = np.where(state.owner>=0,state.population,0.) if sim.owned_transmission() else state.population
            market_x[good], market_population = weighted_means(x, state.market, market_weights, len(state.markets))
            cap_x = np.zeros(ng)
            for c, v in state.capitals.items():
                cap_x[c] = x[v]
                if x[v] >= 20:
                    sim.capital_stage2.setdefault(int(c), dict(month=sim.t-1, node=int(v)))
            capital_x[good] = cap_x
        market_faith = self.market_faith
        raw_countries = {g: {int(state.owner[v]) for v in vs if state.owner[v] >= 0} for g, vs in self.raw_nodes.items()}
        t = next(iter(self.sims.values())).t - 1
        if self.evaluator is not None:
            self.evaluator.observe(t, state, country_x, market_x, capital_x, raw_countries,
                                   self.inputs_this_month, self.bans_this_month, self.sims["coffee"].source_market,
                                   market_population, market_faith)
        for good, sim in self.sims.items():
            if sim.origin_groups is None and sim.wave_start is not None and np.any(country_x[good] >= 20):
                sim.origin_groups = set(np.flatnonzero(country_x[good] >= 20))
            if sim.origin_groups is not None and sim.external_stage2 is None:
                if any(c not in sim.origin_groups for c in np.flatnonzero(country_x[good] >= 20)):
                    sim.external_stage2 = t
        self.last_diagnostic = (country_x, market_x, capital_x, values, market_population, market_faith)
        return country_x, market_x, capital_x, values

    def event_candidates(self, event, good, countries=None):
        state = self.state
        sim = self.sims[good]
        cx, mx = sim.shared_country, sim.shared_market
        condition = event["condition"]
        out = []
        for c in (state.capitals if countries is None else countries):
            cap=state.capitals.get(c)
            if cap is None:
                continue
            if event["effect"] == "boost" and sim.decaying[c]:
                continue
            linked = any(mx[m] >= 20 for m in self.country_markets.get(c, ()))
            source = sim.shared_country_source[c]
            linked |= source >= 0 and sim.eff(source) >= 1
            neighbors = self.country_neighbors.get(c, ())
            linked |= any(cx[n] >= 20 for n in neighbors)
            links = [r for r in self.country_links.get(c,()) if r.get("good") in (None,good)]
            ok = False
            if condition in ("marriage_to_stage2_country", "diplomacy_to_stage2_country"):
                kind = "marriage" if condition.startswith("marriage") else "diplomacy"
                ok = any(r["kind"] == kind and r["other"] is not None and cx[r["other"]] >= 20 for r in links)
            elif condition == "religious_capital_with_contact":
                rec = state.countries.get(self.timeline.country_names[c], {})
                ok = 'catholic' in rec.get('religious_leader_for', ()) and rec.get('religion')=='catholic' and any(cx[n]>=event['min_intensity']
                    for n in state.capitals if state.countries.get(self.timeline.country_names[n],{}).get('religion')=='catholic')
            elif condition == "declared_ban_at_stage2":
                ok = any(r["kind"] == "ban" for r in links) and cx[c] >= 20
            elif condition == 'muslim_stage3':
                ok = self.country_faith.get(c)=='muslim' and cx[c]>=event['min_intensity']
            elif condition == 'culture_stage':
                rec=state.countries.get(self.timeline.country_names[c],{})
                ok = rec.get('culture') in event['cultures'] and cx[c]>=event['min_intensity']
            elif condition == "declared_ceremony_at_stage2":
                ok = any(r["kind"] == "ceremony" for r in links) and cx[c] >= 20
            elif condition == "linked_stage2_source":
                ok = linked and cx[c] < 30
            elif condition == "linked_source_and_local_contact":
                ok = linked and 0 < cx[c] < 20
            elif condition == "local_stage2":
                ok = cx[c] >= 20
            elif condition == "local_stage3":
                ok = cx[c] >= 45
            if ok:
                out.append((c, cap, bool(linked or links)))
        return out

    def live_event_probe(self,event,good,c,evidence=None):
        """Charge and independently recheck current intensities at activation.

        Shared sliced aggregates discover candidates. An admitted effect uses
        exact current values, so aggregation lag cannot make a historical event
        violate its declared condition. No per-location cache is introduced.
        """
        sim,state=self.sims[good],self.state
        condition=event['condition']
        links=[r for r in self.country_links.get(c,()) if r.get('good') in (None,good)]
        countries={c}
        if condition=='religious_capital_with_contact':
            countries.update(n for n in state.capitals if state.countries.get(self.timeline.country_names[n],{}).get('religion')=='catholic')
        if condition in ('marriage_to_stage2_country','diplomacy_to_stage2_country'):
            countries.update(r['other'] for r in links if r.get('other') is not None)
        generic=event['pool']=='generic'
        markets=self.country_markets.get(c,()) if generic else ()
        if generic:
            countries.update(self.country_neighbors.get(c,()))
        cost=20+3*len(links)+sum(8*len(sim.members_of[n])+8 for n in countries)+sum(8*len(self.market_members[m])+8 for m in markets)
        base=getattr(self,'month_base_U',{g:s.U for g,s in self.sims.items()})
        spent=sum(s.U-base[g] for g,s in self.sims.items())
        cap=state.capitals[c]
        reserve=(20+3+sim.price['push_new']*(1+len(sim.g.outgoing[cap]))+len(sim.g.outgoing[cap])+sim.price.get('join_write',0)
                 if event['effect']=='boost' else 20+5*(len(countries) if event.get('religion_scope') else 1))
        if not self.calendar_fifo and spent+cost+reserve>self.config['fixed']['budget']:
            self.events_abandoned_budget += 1
            return False
        sim.U+=cost
        cx={n:sim.country_value(n) for n in countries}
        own=any(sim.eff(v)>=1 for v in sim.members_of[c])
        linked=own or any(cx[n]>=20 for n in self.country_neighbors.get(c,()) if n in cx)
        for m in markets:
            vs=self.market_members[m];weights=state.population[vs];total=float(weights.sum())
            mean=sum(sim.eff(v)*w for v,w in zip(vs,weights))/total if total else 0.
            linked |= mean>=20
        if evidence is not None:
            evidence['linked']=bool(linked or any(r.get('other') in cx and cx[r['other']]>=20 for r in links))
        if condition in ('marriage_to_stage2_country','diplomacy_to_stage2_country'):
            kind='marriage' if condition.startswith('marriage') else 'diplomacy'
            return any(r['kind']==kind and r.get('other') in cx and cx[r['other']]>=20 for r in links)
        if condition=='religious_capital_with_contact':
            rec=state.countries.get(self.timeline.country_names[c],{})
            return 'catholic' in rec.get('religious_leader_for', ()) and rec.get('religion')=='catholic' and any(cx[n]>=event['min_intensity'] for n in countries)
        if condition in ('declared_ban_at_stage2','declared_ceremony_at_stage2'):
            kind='ban' if condition.startswith('declared_ban') else 'ceremony'
            return cx[c]>=20 and any(r['kind']==kind for r in links)
        if condition=='muslim_stage3':
            return self.country_faith.get(c)=='muslim' and cx[c]>=event['min_intensity']
        if condition=='culture_stage':
            rec=state.countries.get(self.timeline.country_names[c],{})
            return rec.get('culture') in event['cultures'] and cx[c]>=event['min_intensity']
        if condition=='linked_stage2_source':
            return linked and cx[c]<30
        if condition=='linked_source_and_local_contact':
            return linked and 0<cx[c]<20
        if condition=='local_stage2':
            return cx[c]>=20
        if condition=='local_stage3':
            return cx[c]>=45
        raise ValueError('unknown event condition: '+condition)

    def process_events(self, month):
        if self.events_mode == "none":
            return
        pools = {"historical", "generic"} if self.events_mode == "mixed" else {self.events_mode}
        qualified = {good: False for good in GOODS}
        audit = {}
        for good,sim in self.sims.items():
            # This full observation is diagnostic only. It does not supply the
            # event scheduler's bounded, charged country service.
            values = sim.effective_values(0, sim.n)
            cx,_ = weighted_means(values,self.state.owner,self.state.population,sim.ng)
            mx,_ = weighted_means(values,self.state.market,self.state.population,len(self.state.markets))
            members = {int(c) for c in self.state.owner[values >= 1] if c >= 0}
            audit[good] = (cx,mx,members)
        countries = sorted(self.state.capitals)
        country_order={c:i for i,c in enumerate(countries)}
        width = self.config['fixed']['event_country_slice']
        selected = {countries[(month * width + k) % len(countries)] for k in range(min(width, len(countries)))} if countries else set()
        per_event = defaultdict(int)
        candidates_by_row, eligible = {}, defaultdict(list)
        for event in self.config["events"]:
            if event["pool"] not in pools:
                continue
            for good in event["goods"]:
                sim = self.sims[good]
                if (not sim.spreading or sim.wave_start is None) and event['effect']!='flavor':
                    continue
                candidates = self.event_candidates(event,good,selected)
                sim.U += sum(14 + len(self.country_neighbors.get(c,())) + len(self.country_markets.get(c,()))
                             +3*len(self.country_links.get(c,())) for c in selected)
                candidates_by_row[event["id"],good] = candidates
                for c,_,_ in candidates:
                    if ((event["id"],good,c) in self.event_done or (event.get("global_unique") and any(k[0]==event["id"] for k in self.event_done)) or self.cooldowns.get((good,c),-1)>month
                            or self.global_cooldown.get(c,-1)>month):
                        continue
                    eligible[good,c,event["pool"]].append(event)
        chosen = {}
        for good,c,_ in eligible:
            if (good,c) in chosen:
                continue
            sim = self.sims[good]
            rng = random.Random(canonical_hash([self.seed,good,self.timeline.country_names[c],month,"event"]))
            x = sim.shared_country[c]
            weights = self.config['event_weights']
            stage_scale = weights['stage_finished'] if sim.finished[c] else weights['stage_cold'] if x<20 else weights['stage_member'] if x<45 else weights['stage_fashion'] if x<70 else weights['stage_high']
            phase_scale = weights['phase_finished'] if sim.finished[c] or sim.decaying[c] else weights['phase_cold'] if x<20 else weights['phase_member'] if x<45 else weights['phase_high']
            blocked = any(e.get("multiplier",1)<1 for e in self.effects.get((good,c),()))
            policy_scale = weights['policy_blocked'] if blocked else 1.
            sim.U += 10
            if rng.random() >= min(1.,self.config["fixed"]["event_rate"]*stage_scale*phase_scale*policy_scale):
                chosen[good,c] = None
                continue
            available = [p for p in ("historical","generic") if eligible.get((good,c,p))]
            pool = ("historical" if rng.random()<self.config['fixed']['historical_pool_share'] else "generic") if len(available)==2 else available[0]
            rows = eligible[good,c,pool]
            kinds = sorted({e["kind"] for e in rows})
            kind_weights = [event_weight({"kind":kind},x,sim.shared_front[c],blocked,weights=weights) for kind in kinds]
            kind = rng.choices(kinds,weights=kind_weights)[0]
            chosen[good,c] = rng.choice([e for e in rows if e["kind"]==kind])["id"]
        pre_cap = defaultdict(set)
        for (good, c), event_id in chosen.items():
            if event_id is not None:
                pre_cap[event_id].add(c)
        self.candidate_bursts.extend(len(cs) for cs in pre_cap.values())
        for event in self.config["events"]:
            if event["pool"] not in pools:
                continue
            for good in event["goods"]:
                sim = self.sims[good]
                if (not sim.spreading or sim.wave_start is None) and event['effect']!='flavor':
                    continue
                candidates = candidates_by_row.get((event["id"],good),[])
                if event["pool"] == "generic" and event["kind"] == "spread":
                    # E_gap concerns every eligible country, including those
                    # outside the scheduler slice in this particular month.
                    acx,amx,members = audit[good]
                    linked_all = set(members)
                    for m,rec in enumerate(self.state.markets):
                        if amx[m] >= 20:
                            linked_all.update(rec["merchants"])
                    linked_all.update(c for c,neighbors in self.country_neighbors.items()
                                      if any(acx[n] >= 20 for n in neighbors))
                    available={c for c in linked_all if c in self.state.capitals and not sim.decaying[c]
                               and (event['id'],good,c) not in self.event_done
                               and self.cooldowns.get((good,c),-1)<=month and self.global_cooldown.get(c,-1)<=month}
                    if event["condition"] == "linked_stage2_source":
                        qualified[good] |= any(acx[c] < 30 for c in available)
                    elif event["condition"] == "linked_source_and_local_contact":
                        qualified[good] |= any(0 < acx[c] < 20 for c in available)
                # Fair cyclic service; at most three countries per event/month.
                candidates.sort(key=lambda row: (country_order[row[0]]-month)%max(1,len(countries)))
                for c, cap, linked in candidates:
                    key = (event["id"], good, c)
                    if key in self.event_done or self.cooldowns.get((good, c), -1) > month or self.global_cooldown.get(c, -1) > month:
                        continue
                    if chosen.get((good,c)) != event["id"]:
                        continue
                    sim.U += 5
                    if per_event[event["id"]] >= self.config["fixed"]["event_cap_per_month"]:
                        continue
                    proof={}
                    condition_valid = self.live_event_probe(event,good,c,proof)
                    if not condition_valid:
                        continue
                    if event["id"] in self.disabled_events:
                        # Effect-only ablation retains discovery/admission U.
                        # A never-activated event is then exactly identical.
                        continue
                    row = {"id": event["id"], "good": good, "month": month, "country": c, "node": cap,
                           "kind": event["kind"], "pool": event["pool"], "linked": linked, "condition_valid": condition_valid,
                           "condition": event["condition"],'phase':'active' if sim.spreading else 'customs'}
                    row['linked']=proof['linked']
                    if event["effect"] == "boost":
                        evidence=[r['fact_id'] for r in self.country_links.get(c,())]
                        sim.inject(cap, self.config["fixed"]["event_amount"], "event", {"event":event['id'],"facts":evidence})
                    elif event["effect"] in ("multiplier", "ban"):
                        fixed = self.config['fixed']
                        scale = fixed['ban_multiplier'] if event["effect"] == "ban" else fixed["event_multiplier"]
                        if event['effect']=='ban' and not sim.decaying[c] and sim.clock_joined(c) and not any(e.get('policy')=='P3' for e in self.effects.get((good,c),())):
                            sim.apply_ban(c, month, fixed['ban_hold_scale'])
                            sim.U+=5
                        targets=([n for n in self.state.capitals if self.state.countries.get(self.timeline.country_names[n],{}).get('religion')==event['religion_scope']]
                                 if event.get('religion_scope') else [c])
                        for target in targets:
                            sim.U+=5
                            self.effects.setdefault((good,target),[]).append({"good": good, "country": target, "multiplier": scale,
                                             "decay_scale": fixed['ban_decay_scale'] if event["effect"] == "ban" else 1.,
                                             "policy":'P3' if event['effect']=='ban' else None,
                                             "until": month + fixed["event_duration"] * (fixed['ban_duration_scale'] if event["effect"] == "ban" else 1)})
                            sim.country_wake_until[target] = month+self.config["fixed"]["aggregate_slices"]
                        if event["effect"] == "ban":
                            self.bans_this_month.append({"good":good,"country":c,"initial":sim.country_value(c),"event":event['id']})
                    self.event_done.add(key)
                    self.cooldowns[(good, c)] = month + self.config["fixed"]["event_cooldown"]
                    self.global_cooldown[c] = month + self.config["fixed"]["country_cooldown"]
                    self.event_log.append(row)
                    per_event[event["id"]] += 1
        self.eligible_months.append((month, qualified))

    def mechanics_report(self):
        return dict(zone_rejected_inputs={g:s.zone_rejected_inputs for g,s in self.sims.items()},
            zone_values_constant={g:s.zone_values_constant for g,s in self.sims.items()},
            zone_adjacency_arrivals={g:s.zone_adjacency_arrivals for g,s in self.sims.items()},
            zone_sizes={g:len(s.zones) for g,s in self.sims.items()},
            clocks={g:dict(history=s.clock_history,final_deadlines=s.deadline) for g,s in self.sims.items()},
            waves=self.wave_log, fact_contacts=dict(self.fact_contacts), fact_contact_inputs=dict(self.fact_contact_inputs),
            fact_contact_by_good={g:dict(rows) for g,rows in self.fact_contact_by_good.items()},
            ever_member={g:sum(t>=0 for t in s.arrival) for g,s in self.sims.items()},
            peak_U=max(self.ledger,default=0), peak_round_delay_months=max(s.peak_round_delay for s in self.sims.values()),
            events_abandoned_budget=self.events_abandoned_budget,
            clock_counts={g:dict(national=len({r['country'] for r in s.clock_history if r['national_month'] is not None}),
                cap=len({r['country'] for r in s.clock_history if r['national_month'] is None and r['decay_start_month'] is not None}),
                national_episodes=sum(r['national_month'] is not None for r in s.clock_history),
                cap_episodes=sum(r['national_month'] is None and r['decay_start_month'] is not None for r in s.clock_history)) for g,s in self.sims.items()})

    def run(self, progress=None):
        for month in range(self.timeline.start, self.end):
            if self.cancel and self.cancel.is_set():
                raise InterruptedError("simulation cancelled")
            self.inputs_this_month, self.bans_this_month = [], []
            all_sims = self.sims
            before = {g: sim.U for g, sim in all_sims.items()}
            self.month_base_U=before
            for key in list(self.effects):
                self.sims[key[0]].U += 2*len(self.effects[key])
                self.effects[key] = [e for e in self.effects[key] if month < e["until"]]
                if not self.effects[key]:
                    del self.effects[key]
            self.state, changed = self.timeline.at(month)
            if changed:
                self.apply_state()
            self.update_incumbency_latches(month)
            prepared = []
            for sim in self.sims.values():
                sim.begin_month()
                prepared.append(sim)
            self.process_events(month)
            spent = sum(sim.U - before[g] for g, sim in all_sims.items())
            reaction_U=sum(getattr(sim,"reaction_month_U",0) for sim in prepared)
            spread_budget=self.config["fixed"]["budget"]+reaction_U if self.config["fixed"].get("diagnostic_reaction_overrun",False) else self.config["fixed"]["budget"]
            for k in range(len(prepared)):
                sim=prepared[(month+k)%len(prepared)]
                spent += sim.serve_shared_tasks(None if self.calendar_fifo else max(0,spread_budget-spent))
            for k in range(len(prepared)):
                sim = prepared[(month + k) % len(prepared)]
                maintenance = sim.U - before[sim.good]
                # State changes precede begin_month, but belong in the same ledger.
                sim.month_start_U = before[sim.good]
                sim.P.budget = None if self.calendar_fifo else maintenance + max(0, spread_budget - spent)
                old = sim.U
                sim.serve_month()
                spent += sim.U - old
            self.ledger.append(spent)
            if spent > self.config["fixed"]["budget"]:
                self.overruns.append({"month": month, "U": spent})
            if self.metrics is not None:
                self.metrics.observe(month, self, self.diagnostics())
            for sim in self.sims.values():
                sim.zone_values_constant &= all(sim.x[v] == value for v,value in sim.zones.items())
            # A first observer snapshot can be in April rather than January.
            # Include that real starting month in replay-only diagnostics.
            if month==self.timeline.start:
                for sim in self.sims.values():
                    if sim.P.frames_every and not sim.frames:
                        sim.frames.append((month,sim.stage_string()))
                    if sim.P.series_every and not sim.series:
                        sim.series.append({**sim.snapshot_counts(),'month':month})
            if progress and month % 120 == 0:
                progress(month, self)
        for sim in self.sims.values():
            if sim.P.frames_every and (not sim.frames or sim.frames[-1][0] != sim.t-1):
                sim.frames.append((sim.t-1, sim.stage_string()))
        return self
