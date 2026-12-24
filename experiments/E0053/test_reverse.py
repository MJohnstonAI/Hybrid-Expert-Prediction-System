from reverse import *
from itertools import combinations
import unittest

class Audit(unittest.TestCase):
    def test_signature(self):
        # Independently compute conditional masses and the tie-aware half filter on a toy example.
        y=list(combinations(range(1,9),4))
        edges={(1,2),(2,3),(1,3),(3,4),(5,7)}
        options=sorted(mask(pair) for pair in edges)
        hits=[frozenset(o for o in options if o&mask(row)==o)for row in y]
        labels=np.array([sum({1<<(j-1)for j in row if any(o&(1<<(j-1)) for o in h)})
                         for row,h in zip(y,hits)],dtype=np.uint64)
        for i,x in enumerate(labels):
            for j,z in enumerate(labels):self.assertEqual(x==z,hits[i]==hits[j])
        keys,idx=np.unique(labels,return_inverse=True)
        sizes=np.array([len(hits[list(labels).index(k)])for k in keys])
        u=np.arange(1,len(y)+1,dtype=float)
        u/=u.sum()
        import reverse
        old=reverse.N
        try:
            reverse.N=len(y)
            lr,kl,seats=project((idx,keys,sizes),options,{'sample':u})['sample']
        finally:reverse.N=old
        for i,h in enumerate(hits):
            same=[j for j,b in enumerate(hits)if b==h]
            k=[j for j,b in enumerate(hits) if len(b)==len(h)]
            self.assertAlmostEqual(np.exp(lr[idx[i]]),u[same].sum()/u[k].sum()*len(k)/len(same))
        self.assertAlmostEqual(np.exp(lr[idx]).mean(),1)
        self.assertGreaterEqual(kl,0)
        scores=[sum(a for a,b in zip(u,hits)if x in b)for x in options]
        np.testing.assert_allclose(seats,half(scores))

    def test_ties(self):
        np.testing.assert_allclose(half([1,2,2,3]),[0,.5,.5,1])
        np.testing.assert_allclose(half([1]*7),[4/7]*7)
        np.testing.assert_allclose(half([]),[])

    def test_totals(self):
        data=read('daily.csv')
        self.assertEqual(len(data),51*2*9)
        for kind,m,h in [('single',296,33),('pair',2117,25)]:
            for name in set(r['source']for r in data):
                a=[r for r in data if r['pool']==kind and r['source']==name]
                self.assertEqual(sum(int(r['proposed'])for r in a),m)
                self.assertEqual(sum(int(r['hits'])for r in a),h)
                self.assertTrue(all(float(r['KL'])>-1e-9 for r in a))
                self.assertTrue(all(abs(float(r['log_gain']))<1e-8 for r in a if r['hits']=='0'))

    def test_source(self):
        data=read('source.csv')
        self.assertEqual(len(data),51)
        for col,want in [('blend',.5883718331441591),('partner',.7310837274139378)]:
            self.assertAlmostEqual(sum(float(r[col])for r in data),want,places=9)

    def test_prefix(self):
        d,h=load()
        def states(rows):return prefix_fields([{'main_numbers':v} for v in rows],with_recency_update=True)
        before=list(states(h[:50]))[-1]
        after=list(states(h))[45]
        self.assertEqual(before[1],after[1])
        for k in ['hard','incumbent','recency_update','recent5']:
            self.assertEqual(before[0][k].marginals,after[0][k].marginals)
        self.assertEqual(partners(h[:50],*before[:2]),partners(h[:50],*after[:2]))

if __name__=='__main__': unittest.main()
