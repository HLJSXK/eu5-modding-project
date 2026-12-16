"""Exact interpolation contract tests."""
import csv
import json
from unittest.mock import patch
from decimal import Decimal
import sys
import unittest
from fractions import Fraction


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import pytest

from gen_engel_curves import ROOT, generate, evaluate, SCALE, baselines, read_csv

class EngelTests(unittest.TestCase):
    def test_baseline_counts_each_good_once(self):
        config=json.loads((ROOT/'data/engel_curves.json').read_text(encoding='utf-8-sig'))
        prices={r['good']:Decimal(r['price']) for r in read_csv('demand_price_table.csv')}
        for pop,(values,fallback) in baselines(config).items():
            expected=sum(Decimal(row[pop])*prices[row['good']] for row in read_csv('target_demand.csv'))
            self.assertAlmostEqual(sum(values),expected,places=20)
        self.assertEqual(sum(baselines(config)['tribesmen'][0]),0)

    @pytest.mark.slow
    def test_contract(self):
        config=json.loads((ROOT/'data/engel_curves.json').read_text(encoding='utf-8-sig'))
        data=generate(config)
        self.assertEqual(data,generate(config))
        points = list(map(Fraction, data['breakpoints']))
        self.assertEqual(points, [Fraction(str(x)) for x in config['breakpoints']])
        self.assertEqual(len(points), 17)
        self.assertEqual(points[8], 1)
        align_ticks = data['budget_quantization']['baseline_alignment_ticks']
        self.assertEqual(align_ticks, 20)
        self.assertEqual(Fraction(data['budget_quantization']['absolute_error_bound']), Fraction(align_ticks, SCALE))
        samples = sorted(set(points) | {Fraction(k, 160) for k in range(1601)})
        for record in data['populations'].values():
            self.assertEqual(record['baseline_ticks'] % align_ticks, 0)
            for x, node in zip(points, record['nodes_ticks']):
                self.assertEqual(evaluate(record, x), node)
            previous=[Fraction(0)]*3
            previous_shares=None
            for x in samples:
                values=evaluate(record,x)
                self.assertEqual(sum(values),record['baseline_ticks']*x)
                self.assertTrue(all(v>=p for v,p in zip(values,previous)))
                if x and sum(values):
                    shares=[v/sum(values) for v in values]
                    if previous_shares:
                        self.assertLessEqual(shares[0],previous_shares[0])
                        self.assertGreaterEqual(shares[2],previous_shares[2])
                    previous_shares=shares
                previous=values
            with self.assertRaises(ValueError): evaluate(record,11)
            self.assertLess(abs(Fraction(record['raw_baseline'])-Fraction(record['baseline_ticks'],SCALE)),Fraction(align_ticks,SCALE))
        self.assertEqual(data['populations']['tribesmen']['baseline_ticks'],0)

    def test_export_and_empty_categories(self):
        artifact=json.loads((ROOT/'docs/analysis/engel_curves/tables.json').read_text())
        with (ROOT/'docs/analysis/engel_curves/nodes.csv').open() as f:
            for row in csv.DictReader(f):
                r=artifact['populations'][row['population']]
                actual=sum(Decimal(row[c]) for c in ('necessity','daily','luxury'))
                self.assertEqual(actual,Decimal(row['total']))
                self.assertEqual(Fraction(actual)*SCALE,r['baseline_ticks']*Fraction(row['x']))
        config=json.loads((ROOT/'data/engel_curves.json').read_text(encoding='utf-8-sig'))
        with patch('gen_engel_curves.baselines',return_value={'synthetic':([Decimal('1'),Decimal('1'),Decimal(0)],Decimal(0))}):
            r=generate(config)['populations']['synthetic']
            self.assertTrue(all(node[2]==0 for node in r['nodes_ticks']))
        self.assertEqual(generate(config),artifact)
        for r in artifact['populations'].values():
            self.check_segments(r)
        r=artifact['populations']['nobles']
        with self.assertRaises(ValueError): evaluate(r,-1)

    def check_segments(self,r):
        for i,segment in enumerate(r['segments']):
            self.assertTrue(all(Fraction(m)>=0 for m in segment['slope_ticks']))
            self.assertEqual(sum(map(Fraction,segment['slope_ticks'])),r['baseline_ticks'])
            self.assertEqual(sum(map(Fraction,segment['intercept_ticks'])),0)
            for j in range(3):
                self.assertEqual(Fraction(segment['intercept_ticks'][j])+Fraction(segment['x0'])*Fraction(segment['slope_ticks'][j]),r['nodes_ticks'][i][j])
                self.assertEqual(Fraction(segment['intercept_ticks'][j])+Fraction(segment['x1'])*Fraction(segment['slope_ticks'][j]),r['nodes_ticks'][i+1][j])
        with self.assertRaises(ValueError): evaluate(r,-1)
if __name__=='__main__': unittest.main()
