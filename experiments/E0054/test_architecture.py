import csv
from itertools import combinations
from math import comb,log
import unittest
import numpy as np
from check_freeze import source_report
from portfolio import values,validate,exposure,partitions,outcomes,ARMS
from reference import ROOT,TOTAL,load
from replay import layout,coverage,SINGLE4,preflight,state,tie_score
from tie_audit import schedule,signatures


def rows(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


class Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h=load()

    def test_cutoff(self):
        r=preflight(self.h)
        self.assertEqual(r['main_boards_built'],0)
        for malformed in [self.h[:-1],self.h+self.h[-1:],self.h[::-1]]:
            with self.assertRaises(ValueError):
                preflight(malformed)
        with self.assertRaises(ValueError):
            layout(self.h,'2026-12-25')
        with self.assertRaises(ValueError):
            layout(self.h[:45],'2026-11-03')

    def test_separate_hashes(self):
        sample=[dict(r,draw_id=i,game_format='powerball_50_16',macro_sum=sum(r['main_numbers']),
                     data_quality_flags=[]) for i,r in enumerate(self.h,1)]
        a=source_report(sample,'2026-12-25')
        sample[0]['notes']='updated'
        b=source_report(sample,'2026-12-25')
        self.assertEqual(a['draw_values_sha256'],b['draw_values_sha256'])
        self.assertNotEqual(a['source_sha256'],b['source_sha256'])
        sample[-1]['powerball']=1
        with self.assertRaises(ValueError):
            source_report(sample,'2026-12-25')

    def test_coverage(self):
        b=set(range(1,14))
        self.assertEqual(coverage([b]*3)['any4_lines'],SINGLE4)
        self.assertEqual(coverage([b,set(range(14,27)),set(range(27,40))])['any4_lines'],3*SINGLE4)
        _,bs,specs=state(self.h)
        d=coverage(bs)
        masks=[sum(1<<(i-1) for i in group) for group in bs]
        result=[0]*6
        for v in combinations([1<<j for j in range(50)],5):
            x=sum(v)
            result[max((x&m).bit_count() for m in masks)]+=1
        self.assertEqual((sum(result),sum(result[4:]),result[5]),(TOTAL,d['any4_lines'],d['any5_lines']))

    def test_all_partitions(self):
        for shared in (0,1,2):
            a,b=31,31<<(5-shared)
            sides=partitions(a,b)
            self.assertEqual(len(set(sides)),comb(10-2*shared,5-shared)//2-1)
            for x,y in sides:
                self.assertLess(values(x),values(y))
                self.assertEqual(exposure((a,b)),exposure((x,y)))

    def test_archive_and_invariants(self):
        import hashlib
        _,_,_,old,new,pb,_,_=layout(self.h[:57],'2026-12-18')
        self.assertEqual(exposure(old),exposure(new))
        for boards in (old,new):
            a,b=outcomes(boards)
            self.assertEqual((len(a),len(b)),(4520,20))
            with self.assertRaises(ValueError):
                validate((boards[1],)+boards[1:])
        ref=[(list(values(mask)),p) for mask,p in zip(old,pb)]
        self.assertEqual(hashlib.sha256(str(ref).encode()).hexdigest(),
                         'b7dc060e39513be7205a8e1cde53d77ba947be2b7733ac693735937f7f64c914')

    def test_tie_distribution(self):
        f,_,specs=state(self.h)
        self.assertEqual(signatures(f,specs[1][1],ARMS+('frequency','incumbent')),1)
        labels,table,kl,var=schedule(f,specs[2])
        self.assertGreater(kl,0)
        self.assertGreater(var,0)
        for k,(p,a,g) in table.items():
            self.assertEqual(len(a),comb(len(labels),k))
            self.assertAlmostEqual(float(np.exp(g).mean()),1.,places=12)
        # At k=5 the subset is the whole winning set. Verify without symmetric sums.
        line=[labels[i] for i in table[5][1][0]]
        prob=lambda w:sum(f[key].probability(w) for key in ARMS[:2])/2
        self.assertAlmostEqual(table[5][2][0],log(prob(line)*comb(15,5)/
                              sum(prob(w) for w in combinations(labels,5))),places=11)
        p=tie_score(specs[2],set(labels[:4])|{next(iter(set(range(1,51))-set(labels)-specs[2][0]))})
        self.assertAlmostEqual(p['tie_p4'],comb(8,4)/comb(15,4))

    def test_all_metrics(self):
        d=rows('daily.csv')
        self.assertEqual([a['date']for a in d],[r['draw_date']for r in self.h[44:]])
        self.assertEqual(len(rows('mass.csv')),210)
        for row in rows('mass.csv'):
            if row['field'] in ARMS:
                self.assertGreaterEqual(float(row['relative_gain']),-1e-12)
            if row['field']=='uniform':
                self.assertAlmostEqual(float(row['original']),(4520 if row['event']=='4' else 20)/TOTAL,places=14)
                self.assertAlmostEqual(float(row['relative_gain']),0,places=12)
        self.assertEqual(len(rows('conditional.csv')),15)
        self.assertEqual(len(rows('acquisition.csv')),45)


if __name__=='__main__':
    unittest.main()
