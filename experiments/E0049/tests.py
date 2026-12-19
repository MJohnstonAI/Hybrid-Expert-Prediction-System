"""Run with python -B tests.py, without -O."""
import unittest,json,csv,math,hashlib
from itertools import combinations
from scipy.stats import binom
from frontier import B, matches, ranks
from limits import *
from history import cb
from reconcile import P,coeff,digest
def read(p):
    with (P/p).open() as f:return list(csv.DictReader(f))
class Tests(unittest.TestCase):
    def test_source(self):
        dat=rows()
        self.assertEqual(len(dat),58)
        self.assertEqual(digest(dat[:57]),'6ee1dd1547ff3102e8004f5f3bfc28f28b22570cdacc1b6f584c5bdc8d20e01e')
        for _,x in dat:self.assertTrue(sorted(set(x))==x and len(x)==5 and min(x)>0 and max(x)<=50)
        self.assertEqual(dat[57],['2026-12-18',[6,10,12,26,49]])
    def test_mixture(self):
        a=json.loads((P/'main_extract.json').read_text())['main']
        t=np.array(a['theta']);pi,z=cb(t)
        self.assertTrue(np.allclose(pi.sum(1),5))
        for d in read('reconciled.csv'):
            w=a['weights'][d['form']]
            self.assertAlmostEqual(float(d['p'])*N,w@np.exp(t[:,[5,9,11,25,48]].sum(1)-z)*N,12)
        self.assertAlmostEqual(float(d['LR']),.942904286971529)
        self.assertEqual(len(read('components.csv')),20)
    def test_polynomials(self):
        t=np.array([np.arange(9)/9])
        vals=[math.exp(t[0,list(b)].sum()) for b in combinations(range(9),5)]
        self.assertAlmostEqual(sum(vals),coeff(np.exp(t[0]),5)[5])
        self.assertAlmostEqual(math.log(sum(vals)),cb(t)[1][0])
    def test_acquisition(self):
        # Enumerate every legal five-set once by a combinatorial recurrence on labels.
        for K in (7,10,13,14,20):
            a=np.zeros((6,6),dtype=int);a[0,0]=1
            for i in range(50):
                if i<K:a[1:,1:]+=a[:-1,:-1].copy()
                else:a[1:]+=a[:-1].copy()
            self.assertEqual(sum(a[5]),N)
            self.assertTrue(np.allclose(a[5]/N,law(K)))
            q=law(K);v=tilt(q,.35)
            self.assertAlmostEqual(kl(v,q),(.35*(v@h)-math.log(q@np.exp(.35*h)))/L)
            self.assertGreaterEqual(kl(v,q),binary(sum(v[4:]),sum(q[4:])))
        self.assertAlmostEqual(power_law(law(13),52)@np.arange(261),67.6)
    def test_mde(self):
        for r in read('events.csv'):
            n,k=int(r['n']),int(r['critical']);q=float(r['null']);a=.05/int(r['tests'])
            self.assertLessEqual(binom.sf(k-1,n,q),a+1e-12)
            self.assertGreater(binom.sf(k-2,n,q),a)
            self.assertAlmostEqual(binom.sf(k-1,n,float(r['p80'])),.8,7)
        for r in read('retention.csv'):
            q=law(int(r['K']));k=int(r['critical']);n=int(r['n'])
            self.assertAlmostEqual(sum(power_law(tilt(q,float(r['log_odds'])),n)[k:]),.8,7)
        self.assertEqual(need(20/N,40/N),960067)
    def test_orbit(self):
        # Full enumeration on a smaller 5-of-10 universe, unequal orbit masses.
        sets=list(combinations(range(10),5))
        q=np.array([math.exp(.2*sum(i//2 for i in s)) for s in sets]);q/=q.sum()
        ratio=[]
        for s in sets:
            ratio.append(math.prod(1.2 if j in s else .8 for i,j in [(0,1),(2,3),(4,5)] if (i in s)!=(j in s)))
        self.assertAlmostEqual(q@ratio,1.)
    def test_path_and_actual_signs(self):
        dat=rows();X=np.zeros((58,50))
        for i,(_,y) in enumerate(dat):X[i,np.array(y)-1]=1
        A=B(X)
        self.assertEqual(np.max(abs(A.sum(2))),0)
        S=np.zeros((50,50));D=S.copy()
        scores=read('frontier_main.csv');stream=''
        for t in range(1,58):
            if t>=8:
                # Direct sum of ordered matrix differences, independent of running recursion.
                score=sum((a@(b@X[t-1])-b@(a@X[t-1])) for b,a in combinations(A[:t-1],2))
                self.assertTrue(np.array_equal(score,D@X[t-1]))
                item=scores[t-8];seen=set();signs=''
                for pair in item['ordered_low_high'].split():
                    i,j=[int(z)-1 for z in pair.split('/')]
                    self.assertTrue(not seen.intersection((i,j)) and score[i]<score[j])
                    seen.update((i,j))
                    self.assertEqual(X[t-5:t,i].sum(),X[t-5:t,j].sum())
                    if X[t,i]!=X[t,j]:signs+=str(int(X[t,j]))
                self.assertEqual(signs,item['signs']);stream+=signs
            D+=A[t-1]@S-S@A[t-1];S+=A[t-1]
        self.assertEqual((len(stream),stream.count('1'),stream[:162].count('1')),(201,94,73))
        self.assertAlmostEqual(sum(float(r['increment']) for r in scores),94*math.log(1.2)+107*math.log(.8))
    def test_selection(self):
        rng=np.random.default_rng(42)
        for _ in range(50):
            groups=rng.integers(6,size=(1,50));values=rng.integers(-5,6,size=(1,50));pr=ranks(8)
            _,lo,hi=matches(values,groups,pr);expected=[]
            for g in range(6):
                a=sorted(np.flatnonzero(groups[0]==g),key=lambda i:(values[0,i],pr[i]))
                expected.extend((i,j) for i,j in zip(a,a[::-1]) if values[0,i]<values[0,j])
            # matches returns group order with outermost first
            self.assertEqual(list(zip(lo,hi)),expected)
    def test_e0047(self):
        n=np.arange(1,1054);k=binom.ppf(.05/6,n,.5).astype(int)-1
        pw=binom.cdf(k,n,.55)+binom.sf(n-k-1,n,.55)
        self.assertEqual(int(n[np.flatnonzero(pw>=.80)[0]]),1053)
        self.assertEqual(math.ceil(1053*50/19),2772)
if __name__=='__main__':unittest.main(verbosity=2)
