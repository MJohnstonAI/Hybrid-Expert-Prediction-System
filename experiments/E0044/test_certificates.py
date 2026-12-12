"""Independent enumeration checks for E0044."""
import json
import math
import unittest
from itertools import combinations

import numpy as np

from packing import verify
from replay import (HERE, NUM, N, CODE, best_sum, inc, fields_for, ledger, labels, rank,
                    slate, union_mass, optimize, upper, packed_mass, greedy)


class Certificates(unittest.TestCase):
    def test_volume(self):
        verify()
        f = inc.SubsetModel([1.]*50)
        self.assertAlmostEqual(upper(f)*N, 4520)
        self.assertEqual(union_mass(f, greedy(range(1,14)))[0], 4488)
        self.assertEqual(union_mass(f, slate(labels(list(NUM))))[0], 4520)
        self.assertAlmostEqual(upper(f, True)*N, 20)

    def test_bound_against_exhaustive_enumeration(self):
        for w in ([1.,1.,1.1,1.2,1.4,1.3,1.,2.,1.25], [1.]*9):
            law = inc.SubsetModel(w)
            lines = list(combinations(range(1,10), 5))
            masses = [law.probability(line) for line in lines]
            balls = [sum(p for x,p in zip(lines,masses) if len(set(line)&set(x)) >= 4)
                     for line in lines]
            self.assertAlmostEqual(best_sum(law), sum(sorted(balls)[-20:]))
            self.assertAlmostEqual(best_sum(law, True), sum(sorted(masses)[-20:]))

    def test_plateau_and_weighted_mass(self):
        f = inc.SubsetModel([1.25]*14+[1.]*36)
        states, p4, p5 = union_mass(f, slate(labels(list(NUM))))
        self.assertEqual(states, 4520)
        self.assertAlmostEqual(upper(f), p4, places=14)
        self.assertAlmostEqual(upper(f, True), p5, places=14)
        mix = inc.Mixture([f, inc.SubsetModel([1+i/50 for i in NUM])], [.5,.5])
        lines, audit = optimize(mix, list(NUM))
        self.assertGreater(audit["final"], audit["start"])
        self.assertLessEqual(audit["final"], upper(mix)+1e-14)
        self.assertAlmostEqual(audit["final"], union_mass(mix, lines)[1])
        self.assertAlmostEqual(packed_mass(mix, np.array(lines)), audit["final"])

    def test_forecast_contract(self):
        gold = json.loads((HERE.parent/"E0039/freezes/2026-12-01.json").read_text())
        for game in ("Main", "XTRA"):
            rows = ledger(game)[:52]
            logs = list(map(math.log, (.8,.1,.1)))
            for t in range(5,52):
                models, _, _ = inc.forecast(rows[:t], logs)
                logs = [a+math.log(m.probability(rows[t]["main_numbers"]))
                        for a,m in zip(logs, models)]
            fields, priority = fields_for(game, rows, logs)
            for arm, key in [("E0030","incumbent"),("E0039","challenger")]:
                expected = gold[game]["fields"][key]
                self.assertEqual(sorted(rank(fields[arm],priority)[:13]), expected["basket"])
                np.testing.assert_allclose(fields[arm].marginals, expected["marginal_inclusion"],
                                           rtol=0, atol=1e-13)


if __name__ == "__main__":
    unittest.main()
