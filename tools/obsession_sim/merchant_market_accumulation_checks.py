"""Repeatable isolated merchant-return checks for the accumulating market experiment."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import argparse
import json
import math
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import numpy as np

from .merchant_market_probe import fixture, read, ROOT
from .structural import StructuralRun
from .worlds import Timeline

EXPERIMENT = ROOT / 'docs/design/obsession/experiments/merchant_market_accumulation_20261118'
SPEC = ROOT / 'tmp/market_heat_response_20y_full_20261118/inputs/registered_world/acceptance_spec.json'


def make_run(good, dose, wine, persistent, reverse=False, months=900,
             resident_share=None, stop_after=None, native_drive=True):
    base, _, _ = fixture(wine, .008, reverse=reverse, months=months)
    config = read(EXPERIMENT / 'config.json')
    config['fixed']['merchant_market_pulse'] = dose
    if not native_drive:
        config['fixed']['market_count_per_location'] = 0.
    config['origin_markets'] = {g: ['m0'] if g == good else [] for g in base.sims}
    graph = deepcopy(base.sims['coffee'].g)
    graph.incoming = [()] + [tuple(j for j in (i - 1, i + 1) if 1 <= j <= 30)
                             for i in range(1, 31)]
    graph.outgoing = deepcopy(graph.incoming)
    snapshots = deepcopy(base.timeline.snapshots)
    if resident_share is not None:
        market, merchant = ('m1', 'A') if reverse else ('m0', 'B')
        snapshots[0]['markets'][market]['merchants'][merchant] = resident_share
    if stop_after is not None:
        end = deepcopy(snapshots[1])
        end['metadata']['date'] = f'{1337 + stop_after // 12}.{1 + stop_after % 12}.1'
    if persistent:
        snapshots[1]['markets'] = deepcopy(snapshots[0]['markets'])
    if stop_after is not None:
        snapshots.append(end)
    timeline = Timeline(graph, snapshots, kind='O', faith_groups=base.timeline.faith_groups)
    timeline.end = months
    return StructuralRun(graph, timeline, config, read(SPEC), end_month=months,
                         seed=0, events='none', mechanics_only=True)


def first_month(mask):
    indexes = np.flatnonzero(mask)
    return int(indexes[0]) if len(indexes) else None


def trial(good, dose, wine, persistent, reverse=False, months=900, resident_share=None):
    run = make_run(good, dose, wine, persistent, reverse, months, resident_share)
    sim = run.sims[good]
    market = run.timeline.market_names.index('m1')
    rows = []

    def observe(month, _, __):
        rows.append((sim.market_x[market], sim.market_fatigue[market],
                     sim.merchant_external_delta[market], sim.market_marker[market],
                     sim.market_native_positive[market], sim.market_native_cooling[market],
                     np.mean(sim.x[1:] >= 20)))

    run.metrics = SimpleNamespace(observe=observe)
    run.run()
    x, fatigue, absorbed, marker, positive, cooling, coverage = np.asarray(rows).T
    events = sim.merchant_market_ledger
    queued = {row['id']: row for row in events if row['type'] == 'merchant_market_queue'}
    batches = [row for row in events if row['type'] == 'merchant_market_consume']
    accepted = [row for row in batches if row['actual_delta'] > 0]
    first_receipt = first_month(absorbed > 0)
    first_x6 = first_month(x > 6)
    first_marker = first_month(marker > 0)
    first_half = first_month(coverage >= .5)

    assert first_receipt is not None and abs(absorbed[first_receipt] - dose) < 1e-12
    assert x[first_receipt] < 6 and marker[first_receipt] == positive[first_receipt] == 0
    assert all(row['month'] == queued[i]['month'] + 1 for row in batches for i in row['event_ids'])
    assert all(abs(row['requested'] - dose * len(row['event_ids'])) < 1e-12 for row in batches)
    assert all(row['wake_members'] == row['new_queue_entries'] == 0 for row in batches)
    assert all(front == served for _, front, served in sim.calendar_service_audit)
    if persistent and resident_share is None:
        assert first_x6 < first_marker <= first_month(positive > 0) < first_half
        assert max(coverage) == 1 and (cooling < 0).any() and max(fatigue) > 0
    elif not persistent:
        assert len(accepted) == 1 and first_x6 is first_marker is first_half is None

    return dict(good=good, per_return_dose=dose, wine=wine, persistent_residency=persistent,
                reverse_residency=reverse,
                **({'resident_share': resident_share,
                    'monthly_contact_probability': run.contact_signal_diagnostics[0]['probability']}
                   if resident_share is not None else {}),
                first_absorbed_month=first_receipt,
                absorbed_batches=len(accepted), first_market_above_6_month=first_x6,
                first_market_marker_month=first_marker, first_native_positive_month=first_month(positive > 0),
                first_market_90_month=first_month(x >= 90), first_half_population_month=first_half,
                months_from_first_receipt_to_half=first_half-first_receipt if first_half is not None else None,
                returns_by_first_above_6=sum(row['merged_calls'] for row in accepted
                                             if first_x6 is not None and row['month'] <= first_x6),
                market_peak=float(max(x)), hot_population_peak_share=float(max(coverage)),
                hot_population_final_share=float(coverage[-1]), peak_fatigue=float(max(fatigue)),
                lowest_native_cooling=float(min(cooling)), peak_native_positive=float(max(positive)))


def isolated_gates(dose):
    run = make_run('coffee', dose, False, True, months=4)
    sim = run.sims['coffee']
    source = run.timeline.market_names.index('m0')
    receiver = run.timeline.market_names.index('m1')
    sim.contact_rng = SimpleNamespace(random=lambda: 0.)

    # The original opening marker is preserved even with zero dynamic heat.
    sim.snapshot_market_strength()
    run.prepare_good(sim)
    assert len(run.contact_signal_diagnostics) == 1
    opening = run.contact_signal_diagnostics[0]
    assert opening['source_origin_markets'] == [True] and opening['source_native_market_x'] == [0.]

    # A non-origin marker alone cannot support a successful contact. A current
    # receipt lifting post-receipt x above 20 also cannot make it a source.
    sim.origin_market_mask[source] = False
    sim.market_fatigue[source] = 0.
    for x, external, expected in ((0., 0., 0), (20., dose, 0), (20., 0., 1)):
        sim.market_x[source] = x
        sim.merchant_external_delta[source] = external
        run.contact_signal_diagnostics.clear()
        run.prepare_good(sim)
        assert len(run.contact_signal_diagnostics) == expected
    assert sim.market_marker[source]

    # Three booked doses from this admission fixture merge into one delivery.
    sim.queue_merchant_market_receipt(2, source, False, False, [source], [], 0)
    sim.t += 1
    sim.market_x[receiver] = 0.
    sim.snapshot_market_strength()
    delivery = next(row for row in sim.merchant_market_ledger if row['type'] == 'merchant_market_consume')
    assert delivery['merged_calls'] == 3 and abs(delivery['actual_delta'] - 3*dose) < 1e-12
    assert not sim.market_marker[receiver]

    sim.queue_merchant_market_receipt(2, source, False, False, [source], [], 0)
    sim.market_fatigue[receiver] = 1.
    sim.t += 1
    sim.snapshot_market_strength()
    state = sim.merchant_market_ledger[-1]
    assert state['status'] == 'market_full_fatigue' and state['actual_delta'] == 0

    # Confirm positive market components are independently blocked and negative
    # cooling survives at a full-fatigue receiver even in accumulating mode.
    sim.market_native_positive[receiver] = .24
    sim.market_native_cooling[receiver] = -.05
    sim.merchant_external_strength[receiver] = .02
    sim.merchant_native_strength[receiver] = .24 - .05
    sim.market_strength[receiver] = .24 - .05 + .02
    sim.fatigue[2] = 1.
    full = sim.local_terms(2, sim.P.p, 1., float(sim.x[2]))[2]
    sim.fatigue[2] = .5
    partial = sim.local_terms(2, sim.P.p, 1., float(sim.x[2]))[2]
    assert full < 0 < partial
    assert abs(partial / -full - ((.24 - .05 + .02) / .05)) < 1e-12

    sim.market_x[receiver] = 100.
    sim.market_fatigue[receiver] = 0.
    sim.t += 1
    sim.snapshot_market_strength()
    assert abs(sim.market_native_positive[receiver] - .24) < 1e-12
    return dict(opening_origin_can_source=True, acquired_cold_marker_cannot_source=True,
                current_receipt_cannot_trigger_relay=True, live_non_origin_can_source=True,
                three_offer_admission_delivery=delivery['actual_delta'],
                full_fatigue_market_absorption=state['actual_delta'],
                full_fatigue_net_market_offer=full, partial_fatigue_net_market_offer=partial,
                mature_native_output=float(sim.market_native_positive[receiver]))



def cessation(dose, native_drive):
    """Remove a repeated resident route before the receiver reaches x=20."""
    stop_month = 43
    run = make_run('coffee', dose, False, True, months=720,
                   stop_after=stop_month, native_drive=native_drive)
    sim = run.sims['coffee']
    market = run.timeline.market_names.index('m1')
    rows = []

    def observe(month, _, __):
        x = float(sim.market_x[market])
        external = float(sim.merchant_external_delta[market])
        drive = float(sim.market_actual_drive[market])
        previous = rows[-1]['x'] if rows else 0.
        rows.append(dict(month=month, x=x, external=external, drive=drive,
                         native_reaction=x-external-drive-previous,
                         fatigue=float(sim.market_fatigue[market]),
                         native_positive=float(sim.market_native_positive[market]),
                         native_cooling=float(sim.market_native_cooling[market])))

    run.metrics = SimpleNamespace(observe=observe)
    run.run()
    arrivals = [row for row in sim.merchant_market_ledger
                if row['type'] == 'merchant_market_consume' and row['actual_delta'] > 0]
    assert len(arrivals) > 1 and arrivals[-1]['month'] <= stop_month
    before = rows[stop_month]
    T = run.config['fixed']['local_excitable_T']
    threshold = 50 * (1 + T - math.sqrt((1-T)**2 - 4*before['fatigue']))
    after = rows[stop_month+1:]
    assert 0 < before['x'] - threshold < 4 and before['x'] < 20
    assert all(row['external'] == 0 for row in after)
    if not native_drive:
        assert all(row['drive'] == 0 for row in rows)
    assert all(row['native_reaction'] > 0 for row in after[:60])
    first20 = next(row for row in after if row['x'] >= 20)
    peak = max(after, key=lambda row: row['x'])
    first_cooling = next(row for row in after if row['native_cooling'] < 0)
    assert peak['x'] >= 90 and first_cooling['month'] > first20['month']
    return dict(native_location_drive_enabled=native_drive, route_removed_month=stop_month,
                last_absorption_month=arrivals[-1]['month'],
                actual_absorbed_return_count=sum(row['merged_calls'] for row in arrivals),
                actual_absorbed_total=sum(row['actual_delta'] for row in arrivals),
                market_at_cutoff=before, fatigue_adjusted_lower_threshold_at_cutoff=threshold,
                months_with_no_later_absorption=len(after), continued_rise_months_verified=60,
                first_month_after_cutoff=after[0], after_60_months=after[59],
                x_change_over_60_months=after[59]['x']-before['x'], first20=first20, peak=peak,
                first_negative_native_cooling=first_cooling, final=after[-1])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--cadence', action='store_true', help='Compare weaker persistent resident links')
    parser.add_argument('--cessation', action='store_true', help='Remove a real route after accumulating heat')
    args = parser.parse_args()
    dose = read(EXPERIMENT / 'config.json')['fixed']['merchant_market_pulse']
    if args.cessation:
        report = dict(scope='Two isolated 720-month runs using the normal resident contact scheduler. The route is removed after actual contacts cross the lower fatigue-adjusted reaction threshold, before x=20. The causal control disables endogenous market drive from hot locations in the fixture.',
                      caveat='The fixture route is stronger than weak lanes in the historical R world. This is a mechanism check, with historical timing and weak-route limits measured separately.',
                      cases=[cessation(dose, True), cessation(dose, False)])
    elif args.cadence:
        cases = [trial(good, candidate, False, True, months=1200, resident_share=share)
                 for share in (.016066, .03213)
                 for candidate in (dose, .5, 1.)
                 for good in ('coffee', 'tea', 'tobacco')]
        report = dict(scope='Isolated receiver chain with weak persistent residency, 1200 months, seed 0. Imported share values approximate low and high contact hazards observed in the retained historical parent.',
                      cases=cases)
    else:
        selected = [trial(good, dose, wine, persistent)
                    for good in ('coffee', 'tea', 'tobacco')
                    for wine in (False, True) if good == 'coffee' or not wine
                    for persistent in (False, True)]
        selected.append(trial('coffee', dose, False, True, reverse=True))
        screen = [trial('coffee', candidate, wine, True)
                  for candidate in (.5, 1., 2.) for wine in (False, True)]
        report = dict(scope='Isolated 30-member receiver chain, 900 months, seed 0, real contact scheduler',
                      unit_gates=isolated_gates(dose), selected=selected, faster_dose_screen=screen)
    with args.out.open('x', encoding='utf-8', newline='\n') as file:
        json.dump(report, file, ensure_ascii=False, indent=2)
        file.write('\n')


if __name__ == '__main__':
    main()

