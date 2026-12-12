import json
import math
import unittest
from itertools import combinations

import numpy as np

from model import HERE, Conditional, counts, forecast, inc, ledger, masses, order
from replay import freeze


class TestIdentity(unittest.TestCase):
    def test_enumeration(self):
        lines = np.array(list(combinations(range(1,10),5)))
        for g in (set(),{1},{2,4,5,7},set(range(1,10))):
            r = np.array([len(g.intersection(l)) for l in lines])
            q = counts(inc.SubsetModel(list(range(1,10))),g)
            for w in (np.ones(9),np.arange(9,0,-1)):
                m = Conditional(w,g,q)
                p = masses(m,lines)
                np.testing.assert_allclose(np.bincount(r,p,minlength=6),q,atol=1e-12)
                np.testing.assert_allclose([p[(lines==i).any(axis=1)].sum() for i in range(1,10)],
                                           m.marginals,atol=1e-12)
                if w[0]==1:
                    np.testing.assert_allclose(p,q[r]/np.bincount(r)[r])

    def test_december_freeze(self):
        gold = json.loads((HERE.parent/"E0039/freezes/2026-12-01.json").read_text())
        for game in ("Main","XTRA"):
            h = ledger(game)[:52]
            logs = list(map(math.log,(.8,.1,.1)))
            for t in range(5,52):
                models,_,_ = inc.forecast(h[:t],logs)
                logs = [a+math.log(m.probability(h[t]["main_numbers"])) for a,m in zip(logs,models)]
            f,p,g,q,z = forecast(game,h,logs,np.full(3,1/3))
            expected = gold[game]["fields"]["challenger"]
            self.assertEqual(sorted(order(f["E0039"],p)[:13]),expected["basket"])
            np.testing.assert_allclose(f["E0039"].marginals,expected["marginal_inclusion"])
            self.assertAlmostEqual(q.sum(),1.)
            for m in f["E0045"].models:
                self.assertAlmostEqual(sum(m.marginals[i-1] for i in g),q@np.arange(6))
            plans = freeze(f,p)
            self.assertAlmostEqual(plans["uniform"]["14"]["p4"],4520/inc.TOTAL)


if __name__=="__main__":
    unittest.main()
