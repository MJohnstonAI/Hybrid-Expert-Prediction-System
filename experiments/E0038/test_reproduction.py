import json
from collections import Counter
from itertools import combinations
from math import comb
import random
import unittest

import numpy as np

from boundary_audit import alternate, maxent_marginals
from championship import Universe, incumbent
from fields import BASE, N, TOTAL, Field, active, index, neighbors, rewire
from reproduce import BENCH, HERE, load_game, tie_hits


class ModelTests(unittest.TestCase):
    def test_completion_normalization_and_marginals(self):
        lines = Universe().lines
        seeds = {(0,):7, (0,1):3, (0,1,49):5}
        field = Field(seeds,11)
        reference = np.full(TOTAL,11/26)
        for s,mass in seeds.items():
            mask = np.ones(TOTAL,bool)
            for x in s:
                mask &= (lines==x).any(axis=1)
            self.assertEqual(mask.sum(),comb(N-len(s),5-len(s)))
            reference[mask] += mass/26*TOTAL/mask.sum()
        self.assertAlmostEqual(reference.mean(),1)
        self.assertGreater(reference.min(),0)
        marginal = np.bincount(lines.ravel(),weights=np.repeat(reference,5),minlength=N)/TOTAL
        np.testing.assert_allclose(field.marg,marginal,atol=1e-10)
        for i in (0,47,TOTAL-1):
            self.assertAlmostEqual(field.ratio(tuple(lines[i])),reference[i])

    def test_neighbors_and_fallback(self):
        self.assertFalse(neighbors((10,11),"contraction",3))
        self.assertEqual(len(neighbors((10,30),"smooth",3)),24)
        self.assertEqual(alternate({(10,11):1},"contraction","hold_empty").edges,
                         Field({(10,11):1}).edges)
        self.assertEqual(alternate({(10,11):1},"contraction","drop_empty").flat,1)

    def test_window_boundary(self):
        hist = [(0,1,2,3,4)]*2+[(5,6,7,8,9)]*3
        counts = index(hist,2)
        self.assertEqual(active(index(hist[:4],2),4,3)[0,1],1)
        self.assertNotIn((0,1),active(counts,5,3))

    def test_rewiring_and_same_marginal_ablation(self):
        src = {(0,1):2,(2,3):1,(4,5):3}
        alt = rewire(src,random.Random(9))
        self.assertTrue(all(a<b for a,b in alt))
        def degrees(edges):
            d = Counter()
            for (a,b),w in edges.items():
                d[a]+=w
                d[b]+=w
            return d
        self.assertEqual(degrees(src),degrees(alt))
        field = Field(src)
        w,z = maxent_marginals(field.marg)
        check = incumbent.SubsetModel(w.tolist())
        self.assertAlmostEqual(z,check.z,places=7)
        np.testing.assert_allclose(check.marginals,field.marg,atol=1e-12,rtol=0)
        self.assertAlmostEqual(tie_hits(np.full(50,.1),np.array([1]*5+[0]*45)),1.3)

    def test_scores_and_frozen_budget(self):
        audit = json.loads((HERE/"boundary_audit.json").read_text())
        for game in BENCH:
            rows,_ = load_game(game)
            truths = {r["draw_date"]:set(r["main_numbers"]) for r in rows[8:]}
            self.assertTrue(all(audit[game][f"{m}_w3_hold_empty"]["matches_supplied_precision"] for m in BASE))
            cards = [json.loads(s) for s in (HERE/(game+"_championship.jsonl")).read_text().splitlines()]
            self.assertEqual(len(cards),44*7)
            for r in cards:
                slate = [set(line) for line in r["slate"]]
                self.assertEqual(len(slate),3 if game=="Main" else 2)
                self.assertTrue(all(len(a&b)<=2 for a,b in combinations(slate,2)))
                self.assertEqual([len(s & truths[r["date"]]) for s in slate],r["line_matches"])
                if r["basket"]:
                    self.assertEqual(len(set(r["basket"])),13)
                    self.assertTrue(all(s<=set(r["basket"]) for s in slate))


if __name__=="__main__":
    unittest.main()
