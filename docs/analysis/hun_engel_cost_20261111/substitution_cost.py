"""Actual HUN topology; current runtime and explicit neutral planned helper cost."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'scripts'))
from measure_sol_substitution_performance import CountingRuntime
from gen_market_unit_consumption import _load_good_rows
from sol_substitution import CORE, POPS
from gen_whole_group_baskets import groups_for_pop
from test_sol_substitution import Scope


class AtomicRuntime(CountingRuntime):
    def test(self, node, scope):
        if node.key not in ('OR','AND','NOT'):
            self.atomic += 1
        return super().test(node, scope)


def main():
    records = [r for r in csv.DictReader((HERE/'inputs/locations.csv').open(encoding='utf-8-sig')) if r['owner_tag']=='HUN']
    rt = AtomicRuntime(_load_good_rows())
    rt.atomic = 0
    country = Scope('country', human=True)
    markets = {m:rt.market(dict.fromkeys(CORE,1)) for m in {r['market_id'] for r in records}}
    country.locations = [Scope('location',owner=country,market=markets[r['market_id']],pops={p:float(r.get('population_'+p) or 0) for p in POPS}) for r in records]
    detail = rt.measure('sol_refresh_country_substitution',[country])
    effects = sum(rt.operations.values())
    baseline = effects + rt.atomic
    # Emit explicit abstract instructions; arithmetic inside a set expression
    # remains one effect. Existing location/market traversals are reused.
    cost = Counter()
    pools = [('nobles',),('clergy',),('burghers',),('laborers','peasants','soldiers')]
    active_pools = active_types = 0
    category_groups = [set('basic_clothing crude_goods staple heating protein medicine'.split()),
                       set('condiments household standard_clothing intoxicants ritual weapons mounts knowledge'.split()),
                       set('luxury_food luxury_drinks luxury_goods spices precious treasures'.split())]
    for pop in ('nobles','clergy','burghers','laborers','peasants','soldiers'):
        assert all(set(groups_for_pop(pop)) & category for category in category_groups), pop
    for row in records:
        for pool in pools:
            cost['pool_presence_conditions'] += 1
            if not any(float(row.get('population_'+p) or 0)>0 for p in pool):
                continue
            active_pools += 1
            # Four-level balanced lookup, then three a*x+b set expressions.
            for depth in range(4): cost['segment_conditions'] += 1
            for category in range(3): cost['curve_set_effects'] += 1
            for p in pool:
                cost['type_presence_conditions'] += 1
                if float(row.get('population_'+p) or 0)<=0: continue
                active_types += 1
                for category in range(3):
                    # set local (map getter + population*factor), remove, add.
                    cost['aggregate_effects'] += 3
            for category in range(3): cost['curve_cleanup_effects'] += 1
    slots = len(markets)*6*3
    cost['map_lifecycle_effects'] = slots*3
    cost['market_load_cleanup_effects'] = slots*2
    added = sum(cost.values())
    report = dict(provenance='CSV 1337.8.2.9 game1.3.11; current1191ca8 runtime; all subscribed goods supported,w=E=1. Not recovered save prices.',
                  unit='effect node excluding if/else dispatch + atomic condition; no expression/getter double count',
                  locations=len(records),markets=len(markets),active_pools=active_pools,active_types=active_types,
                  structural_scenario=dict(effect_nodes=effects,atomic_conditions=rt.atomic,total=baseline,detail=detail),
                  planned_added=dict(cost),planned_added_total=added,planned_total=baseline+added,
                  assumptions=['All three categories per populated type; 4-depth lookup; neutral factors.',
                               'Pool guards4 per location; type guard only inside present parent pool.',
                               'Three factor locals cleaned after each active pool; single reused aggregate temporary cleaned once per country.',
                               'Existing location/market traversal reused; group contribution multiplier folded into existing expression: zero additional effect nodes.',
                               'B0/F preparation belongs to location base and excluded here.'])
    cost['aggregate_temporary_cleanup'] += 1
    report['planned_added'] = dict(cost)
    report['planned_added_total'] += 1
    report['planned_total'] += 1
    # Independent actual execution of the spending cache child for the other
    # analyst; it must not be reported as the whole location-base category.
    for market in markets.values():
        for good, price, quantities in _load_good_rows():
            for pop in POPS:
                if round(quantities[pop],5)>0:
                    rt.maps[(f'sol_market_good_spending_{pop}_{good}',id(market))] = round(quantities[pop],5)*price
    rt.atomic=0
    spending_detail=rt.measure('sol_compute_substitute_unit_spending',country.locations)
    report['spending_child_only'] = dict(effect_nodes=sum(rt.operations.values()),atomic_conditions=rt.atomic,
                                       total=sum(rt.operations.values())+rt.atomic,detail=spending_detail)
    output=Path(__file__).with_name('substitution_cost.json')
    output.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
