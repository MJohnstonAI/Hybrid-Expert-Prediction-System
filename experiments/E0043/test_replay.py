"""Synthetic checks and reconstruction of external branch controls."""
import math
import unittest
from itertools import combinations, islice

import numpy as np

from model import NUMBERS, PairField, TOTAL, energy, null
from replay import (coverage, load, masses, portfolio, prefixes, ranking, tail)
from scripts.structural_null import basket_null


class Checks(unittest.TestCase):
    def setUp(self):
        self.field = PairField([dict(main_numbers=range(i, i+5)) for i in range(1, 6)])

    def test_full_law(self):
        # All legal states, independent of the compression formula.
        states = combinations(NUMBERS, 5)
        marginal = np.zeros(51)
        hist = np.zeros(6)
        while batch := list(islice(states, 50000)):
            lines = np.array(batch)
            p = self.field.masses(lines)
            self.assertTrue(np.all(p > 0))
            self.assertAlmostEqual(p[0]*TOTAL, self.field.probability(batch[0])*TOTAL)
            marginal += np.bincount(lines.ravel(), weights=p.repeat(5), minlength=51)
            hist += np.bincount((lines <= 10).sum(axis=1), weights=p, minlength=6)
        np.testing.assert_allclose(marginal[1:], .1, atol=1e-11)
        np.testing.assert_allclose(hist, self.field.distribution(range(1, 11)), atol=1e-11)
        self.assertAlmostEqual(hist.sum(), 1)

    def test_optimum_and_ties(self):
        priority = list(range(15, 0, -1))
        for k in (7, 10, 13):
            def score(b):
                return energy(k, self.field.overlaps(b))
            best = max(combinations(priority, k), key=score)
            self.assertEqual(sorted(best), self.field.optimum(k, priority))
            self.assertAlmostEqual(null(k, 4)+null(k, 5),
                                   basket_null(k)["four_plus_survival_probability"])

    def test_assembly(self):
        for k in (6, 7, 10, 13):
            lines = portfolio(list(range(1, k+1)))
            self.assertEqual(len(set(lines)), min(20, math.comb(k, 5)))
            self.assertTrue(all(len(set(l)) == 5 for l in lines))
            union = coverage(lines)
            self.assertIn(tuple(sorted((*lines[0][:4], 50))), union)
            internal = sum(max(w) <= k for w in union)
            quartets = len({q for line in lines for q in combinations(line, 4)})
            self.assertEqual(internal + (50-k)*quartets, len(union))
            if k in (7, 10, 13):
                self.assertEqual((internal, quartets),
                                 {7: (21, 35), 10: (251, 87), 13: (788, 100)}[k])

    def test_controls(self):
        # K13 freezes at 0174eab (both games) and 64917db (Main).
        gold = {
            ("Main", 52): {"E0030": [4,7,9,14,16,21,24,31,36,37,39,43,45],
                           "E0039": [2,3,17,18,26,27,29,30,33,38,40,42,46]},
            ("XTRA", 52): {"E0030": [5,19,20,21,23,24,33,37,39,40,45,47,49],
                           "E0039": [3,14,18,25,29,31,34,35,36,41,46,48,50]},
            ("Main", 54): {"E0042_adapt": [4,7,12,14,17,19,21,30,33,36,39,43,46],
                           "E0039": [2,3,12,14,17,19,27,30,33,34,36,37,38],
                           "RECENT5": [4,7,13,15,17,19,21,31,36,39,43,45,46]}}
        for (game, t), arms in gold.items():
            _, order, fields = next(x for x in prefixes(load(game), game) if x[0] == t)
            for arm, expected in arms.items():
                self.assertEqual(sorted(ranking(fields[arm], order)[:13]), expected)
            for field in fields.values():
                basket = sorted(order[:7])
                lines = np.array(list(combinations(basket, 5)))
                self.assertAlmostEqual(tail(field, basket, 5)*TOTAL,
                                       masses(field, lines).sum()*TOTAL)
                self.assertAlmostEqual(tail(field, basket, 5)*TOTAL,
                                       sum(field.probability(l)*TOTAL for l in lines))


if __name__ == "__main__":
    unittest.main()
