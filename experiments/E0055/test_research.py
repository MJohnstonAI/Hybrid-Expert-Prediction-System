import hashlib, math, unittest
from collections import Counter
from itertools import combinations
import numpy as np
from bonus import Z,posterior,twin_counts,measure,disjoint_slots
from report import read
from study import load,plans,pb_fields,laws,counts,INPUTS,TOTAL


class Research(unittest.TestCase):
    def test_calendars(self):
        self.assertEqual([r['draw_date'] for r in load('main')],
                         [r['draw_date'] for r in load('xtra')])
        for g in INPUTS:
            h=load(g)
            self.assertEqual((len(h),h[44]['draw_date'],h[-1]['draw_date']),(59,'2026-11-03','2026-12-22'))
            with self.assertRaises(ValueError):
                plans(g,h,'2026-12-25')
            with self.assertRaises(ValueError):
                plans(g,h[:45],h[44]['draw_date'])
        with self.assertRaises(ValueError):
            laws('main',load('xtra')[:44])

    def test_conditional_means(self):
        for a in (-.5,0,.5):
            transition=(1+a*Z)/16
            self.assertTrue(transition.min()>=1/32)
            np.testing.assert_allclose(transition.sum(0),1)
            np.testing.assert_allclose(transition.sum(1),1)
        # Independent power-series integration against the continuous prior.
        for g in INPUTS:
            x=np.array([r['powerball']-1 for r in load(g)[:58]])
            poly=np.array([1.])
            for a,b in zip(x[:-1],x[1:]):
                poly=np.convolve(poly,[1,Z[a,b]])
            def integral(offset):
                return sum(c*.5**(i+offset)/(1+i+offset) for i,c in enumerate(poly) if (i+offset)%2==0)
            self.assertAlmostEqual(posterior(x)[0],integral(1)/integral(0),places=12)
            for p in pb_fields(g,load(g)[:58])[0].values():
                self.assertAlmostEqual(sum(measure(p,i)['top3'] for i in range(1,17)),3)

    def test_reference_archive(self):
        h=load('main')
        p=plans('main',h[:57],h[57]['draw_date'])
        z=[([i+1 for i in range(50) if v&(1<<i)],b)
           for v,b in zip(p['boards'],p['schedules']['reference'])]
        self.assertEqual(hashlib.sha256(str(z).encode()).hexdigest(),
            'b7dc060e39513be7205a8e1cde53d77ba947be2b7733ac693735937f7f64c914')

    def test_prefix_hashes(self):
        for g in INPUTS:
            h=load(g)
            t=51
            dt=h[t]['draw_date']
            h[t:] = []
            p=plans(g,h,dt)
            expected=next(r for r in read('boards.csv') if r['design']==g and r['date']==dt)
            self.assertEqual(p['fingerprint'],expected['digest'])
            s=p['schedules']
            self.assertEqual(Counter(s['matched']),Counter(s['reference']))
            self.assertEqual(len(set(s['matched'])),16)
            for i,j in combinations(range(20),2):
                if s['matched'][i]==s['matched'][j]:
                    self.assertFalse(p['boards'][i]&p['boards'][j])

    def test_unseen_counts(self):
        f,_,_,s=laws('xtra',load('xtra')[:51])
        m=len(s)
        uniform=np.array([math.comb(m,j)*math.comb(50-m,5-j)/TOTAL for j in range(6)])
        np.testing.assert_allclose(counts(f['uniform'],s),uniform)
        tilt=uniform*1.25**np.arange(6)
        expected=.5*(np.array(counts(f['incumbent'],s))+tilt/tilt.sum())
        np.testing.assert_allclose(counts(f['E0039'],s),expected)

    def test_joint_exact_enumeration(self):
        # Independently check all three possible intersections over every legal five-set.
        counts=np.zeros((3,6),dtype=np.int64)
        for a in combinations([1<<j for j in range(50)],5):
            m=sum(a)
            left=(m&31).bit_count()
            for j,right in enumerate((992,496,248)):
                counts[j,max(left,(m&right).bit_count())]+=1
        for j in range(3):
            self.assertEqual(sum(counts[j]),TOTAL)
            np.testing.assert_array_equal(counts[j,::-1].cumsum()[:5][::-1],twin_counts(j))

    def test_totals(self):
        self.assertEqual(len(read('boards.csv')),60)
        self.assertEqual(len(read('five.csv')),195)
        self.assertEqual(len(read('bonus.csv')),135)
        for r in read('coverage.csv'):
            self.assertEqual((int(r['joint4']),int(r['joint5'])),(4520,20))
        for row in read('bonus_summary.csv'):
            if row['model']=='uniform':
                self.assertAlmostEqual(float(row['log_gain']),0)
                self.assertAlmostEqual(float(row['brier']),15/16)
        self.assertEqual(sum(int(r['n']) for r in read('simulation.csv')),60000)


if __name__=='__main__':
    unittest.main()
