import unittest, hashlib, random, itertools, math
import numpy as np
from bench import load, ARMS, prefix_fields, ranked, basket, assemble, TOTAL
from conditional import COEF, freeze, normalizers, flags
from report import read
from robust import p4
from coverage import best
from robust import quality
from fractions import Fraction

class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h=load()
        cls.f=list(prefix_fields(cls.h,with_recency_update=True))
    def test_shape_reference(self):
        ctr=hits=0
        for t in range(8,58):
            _,old=flags([tuple(r['main_numbers'])for r in self.h[:t]])
            ctr+=len(old)
            hits+=len(old.intersection(self.h[t]['main_numbers']))
        self.assertEqual((ctr,hits),(448,43))
    def test_prefix(self):
        for t in (8,44,57,58):
            f,p,_=self.f[t-5]
            g,q,_=list(prefix_fields(self.h[:t],with_recency_update=True))[-1]
            self.assertEqual(p,q)
            for k in ARMS:self.assertEqual(f[k].marginals,g[k].marginals)
            def key(fields,priority):
                return freeze(self.h[:t],self.h[t]['draw_date'],fields,priority,np.zeros(len(COEF)))[-1]
            self.assertEqual(key(f,p),key(g,q))
    def test_exact(self):
        w=np.exp(np.random.default_rng(84).normal(size=(243,7)))
        z=normalizers(w,[list(range(7))])[0]
        for i in range(6):
            means=np.mean([w[:,list(a)].prod(axis=1) for a in itertools.combinations(range(7),i)],axis=0)
            np.testing.assert_allclose(means,np.exp(z[:,i]),rtol=1e-12)
    def test_december_archive(self):
        f,pr,_=self.f[57-5]
        arms=[ranked(f[k],basket(f[k].marginals,pr)) for k in ARMS]
        sel,repair=assemble(arms)
        self.assertFalse(repair)
        rng=random.Random(20261218)
        p=rng.sample(range(1,17),16)+rng.sample(range(1,17),4)
        pairs=[([i+1 for i in range(50)if v&(1<<i)],pb) for v,pb in zip(sel,p)]
        self.assertEqual(hashlib.sha256(str(pairs).encode()).hexdigest(),
                         'b7dc060e39513be7205a8e1cde53d77ba947be2b7733ac693735937f7f64c914')
        for k in ARMS:
            for v,(a,_) in zip(sel,pairs):
                lines=[a]+[sorted(set(a)-{i}|{j}) for i in a for j in range(1,51) if j not in a]
                self.assertEqual(len(lines),226)
                self.assertAlmostEqual(sum(f[k].probability(b)for b in lines),p4(f[k],v),places=15)
    def test_maximin(self):
        self.assertEqual(quality(5,best(5)),Fraction(9,280))
        self.assertEqual(quality(6,best(6)),Fraction(1,35))
    def test_integrity(self):
        self.assertEqual(len(read('benchmark.csv')),51*385)
        self.assertEqual(len(read('recent.csv')),15)
        for r,s in zip(read('default.csv'),read('assembly.csv'),strict=True):
            self.assertEqual((r['date'],r['best'],r['best_same_pb']),(s['date'],s['old_best'],s['old_pb']))
            self.assertLessEqual(float(s['old_min']),float(s['new_min']))
        self.assertEqual(len({r['date'] for r in read('scores.csv')}),51)
        self.assertTrue(all(int(x['best'])<4 for x in read('default.csv')))

if __name__=='__main__':unittest.main()
