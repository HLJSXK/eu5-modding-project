"""Read-only dynamic market coverage and merchant/native output observation."""
from pathlib import Path
import hashlib
import json
import numpy as np


class MerchantMarketObserver:
    """Observe effective month-end location x with current world membership.

    All markets keep timeline.market_names order. Full-fatigue, cold and
    unreachable eligible members remain in the coverage denominator.
    """
    def __init__(self, run, months):
        if not isinstance(months, int) or months < 1:
            raise ValueError('months must be a positive integer')
        self.run = run
        self.months = months
        self.observed = 0
        self.market_names = list(run.timeline.market_names)
        self.goods = tuple(run.sims)
        self.arrays = {}
        shape = (months, len(self.market_names))
        fields = {'eligible_nodes': np.int32, 'positive_nodes': np.int32,
                  'hot_nodes': np.int32, 'eligible_population': np.float64,
                  'hot_population': np.float64, 'market_x': np.float64,
                  'market_f': np.float64, 'native_strength': np.float64, 'native_positive': np.float64, 'native_supply_heat': np.float64, 'native_market_x': np.float64, 'native_cooling': np.float64,
                  'merchant_external_strength': np.float64,
                  'merchant_external_delta': np.float64,
                  'total_market_delta': np.float64, 'marker': np.bool_}
        for good in self.goods:
            for field, dtype in fields.items():
                self.arrays[good + '_' + field] = np.empty(shape, dtype=dtype)

    def observe(self, month, values):
        if month != self.observed or month >= self.months:
            raise ValueError('Observe every month exactly once in order, beginning at zero')
        if list(self.run.timeline.market_names) != self.market_names:
            raise ValueError('Market index changed during observation')
        state = self.run.state
        market = np.asarray(state.market)
        owner = np.asarray(state.owner)
        population = np.asarray(state.population)
        n = len(self.market_names)
        valid = (market >= 0) & (market < n) & (owner >= 0)
        for good in self.goods:
            sim = self.run.sims[good]
            x = np.asarray(values[good])
            eligible = valid & ~np.asarray(sim.zone_mask, dtype=bool)
            hot = eligible & (x >= 20)
            positive = eligible & (x > 0)
            fields = {
                'eligible_nodes': np.bincount(market[eligible], minlength=n),
                'positive_nodes': np.bincount(market[positive], minlength=n),
                'hot_nodes': np.bincount(market[hot], minlength=n),
                'eligible_population': np.bincount(market[eligible], weights=population[eligible], minlength=n),
                'hot_population': np.bincount(market[hot], weights=population[hot], minlength=n),
                'market_x': sim.market_x, 'market_f': sim.market_fatigue,
                'native_strength': sim.merchant_native_strength,
                'native_supply_heat': (sim.market_response_heat if sim.market_heat_rise_per_month else sim.market_x-sim.merchant_external_delta),
                'native_market_x': sim.market_x-sim.merchant_external_delta,
                'native_positive': (sim.market_native_positive if sim.market_positive_output=='heat_level' else np.maximum(sim.merchant_native_strength,0.)),
                'native_cooling': (sim.market_native_cooling if sim.market_positive_output=='heat_level' else np.minimum(sim.merchant_native_strength,0.)),
                'merchant_external_strength': sim.merchant_external_strength,
                'merchant_external_delta': sim.merchant_external_delta,
                'total_market_delta': sim.market_delta, 'marker': sim.market_marker}
            for field, array in fields.items():
                self.arrays[good + '_' + field][month] = array
        self.observed += 1

    def save(self, out):
        if self.observed != self.months:
            raise ValueError('Cannot save incomplete monthly market observation')
        out = Path(out)
        path = out / 'merchant_market_monthly.npz'
        np.savez_compressed(path, months=np.arange(self.months, dtype=np.int32), **self.arrays)
        first = {}
        for good in self.goods:
            row = {}
            for label, numerator, denominator in (
                    ('hot_nodes_share', 'hot_nodes', 'eligible_nodes'),
                    ('hot_population_share', 'hot_population', 'eligible_population')):
                a = self.arrays[good + '_' + numerator]
                b = self.arrays[good + '_' + denominator]
                attained = (b > 0) & (a >= .5 * b)
                row[label] = np.where(attained.any(axis=0), attained.argmax(axis=0), -1).tolist()
            first[good] = row
        metadata = dict(format='merchant-market-monthly/1', months=self.months,
            goods=list(self.goods), market_names=self.market_names,
            phase='Effective month-end location x after all three goods monthly services; current world membership, owner and population. Private market arrays are frozen monthly output-stage state, before location receipt effects.',
            eligibility='0 <= state.market < market_count AND state.owner >= 0 AND NOT sim.zone_mask; includes full-fatigue, cold and unreachable members; no origin exclusion',
            thresholds=dict(positive='x > 0', hot='x >= 20'),
            shares=dict(hot_nodes_share='hot_nodes / eligible_nodes', hot_population_share='hot_population / eligible_population', empty_denominator=0),
            first_at_least_half_month=first, missing_first_month=-1,
            components=dict(native_supply_heat='Effective supply heat H, or native Mx without a response filter; external merchant pulses never jump H', native_market_x='Real native Mx before current external absorption; cooling follows this real state', native_positive='Heat-level positive dose before receiver factor; legacy positive part otherwise', native_cooling='Independent negative cooling, preserved at full-fatigue receivers', native_strength='Exact native signed market I captured by kernel before merchant external absorption', merchant_external_strength='Receipt gain times actual merchant market absorption', merchant_external_delta='Actual external market x absorption', total_market_delta='Native plus external market x delta; no independent exact native_delta is claimed'),
            readonly='Observer reads arrays and writes its own buffers; no scheduling, RNG or U changes',
            array_dtypes={key: str(value.dtype) for key, value in self.arrays.items()},
            npz_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        fixed = self.run.config['fixed']
        if fixed.get('merchant_market_live_source'):
            metadata['market_receipts'] = dict(
                per_return=fixed['merchant_market_pulse'],
                zero_fatigue_self_excitation_threshold=100*fixed['local_excitable_T'],
                source_threshold=fixed['theta'],
                source_reader='native_market_x_or_origin',
                origins={good: [name for name, origin in zip(self.market_names, self.run.sims[good].origin_market_mask) if origin]
                         for good in self.goods})
        (out / 'merchant_market_metadata.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
