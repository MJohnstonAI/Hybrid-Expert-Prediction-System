import unittest
import numpy as np
from itertools import combinations
from math import comb,log
from engine import (N,LINES,position,load,freeze,states,conditional_lr,dist,AB,
                    marginal,cellmass,groups,TILT,K)
from features import edges,partners,U
from summary import read

def independent_geometry(history):
    # No motif library. Choose one anchor from each exclusive group. Try all
    # pairs of unlit positions within two rows/ranks, then check connectivity.
    older=history[:-2]
    new,old=map(set,history[-2:][::-1])
    grid={(i,j):x for i,row in enumerate(older)for j,x in enumerate(row)}
    a=[p for p,x in grid.items() if x in new-old]
    b=[p for p,x in grid.items() if x in old-new]
    out=U-(new|old)
    result=set()
    for p in a:
        for q in b:
            if max(abs(p[0]-q[0]),abs(p[1]-q[1]))>2:continue
            valid=[(i,j) for i in range(max(p[0],q[0])-2,min(p[0],q[0])+3)
                   for j in range(max(p[1],q[1])-2,min(p[1],q[1])+3)
                   if grid.get((i,j))in out]
            for v,w in combinations(valid,2):
                if v[0]==w[0] or grid[v]==grid[w]:continue
                if max(abs(v[0]-w[0]),abs(v[1]-w[1]))>2:continue
                seen={p}
                for _ in range(3):
                    seen|={x for x in (q,v,w) if any(max(abs(x[0]-z[0]),abs(x[1]-z[1]))<=1 for z in seen)}
                if len(seen)==4:result.add(tuple(sorted((grid[v],grid[w]))))
    return result

class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d,cls.h=load()
        cls.states=list(states(cls.h))
    def test_lexicographic_space(self):
        self.assertEqual(N,2118760)
        for idx in [0,N-1,*np.random.default_rng(242).integers(N,size=500)]:
            self.assertEqual(idx,position(tuple(int(x)+1 for x in LINES[idx])))
    def test_partner_witnesses(self):
        for t in range(8,59):
            f,pr,_=self.states[t-5]
            h=self.h[:t]
            key,P,kw,A,out,w=partners(h,f,pr)
            self.assertTrue(A<=out&P)
            for x,(k,p,q,r)in w.items():
                get=lambda z:h[z[0]][z[1]]
                self.assertEqual(get(p),x)
                self.assertEqual(p[0],q[0])
                self.assertNotEqual(p[0],r[0])
                self.assertIn(get(q),set(h[-1])-set(h[-2]))
                self.assertIn(get(r),set(h[-2])-set(h[-1]))
            for b in groups(kw):
                if b&A:
                    self.assertTrue(b<=out&P)
                    self.assertEqual(len({key[x] for x in b}),1)
    def test_exact_pair_inventory(self):
        for t in range(8,59):
            h=self.h[:t]
            out=U-set(h[-1])-set(h[-2])
            H,G=edges(h,out)
            self.assertEqual(set(G),independent_geometry(h))
            self.assertEqual(H,{p for p in combinations(sorted(out),2) if any(set(p)<=set(r)for r in h[:-2])})
    def test_prefixes(self):
        for t in (8,30,44,58):
            f,pr,_=self.states[t-5]
            earlier,order,_=list(states(self.h[:t]))[-1]
            self.assertEqual(pr,order)
            self.assertEqual(partners(self.h[:t],f,pr),partners(self.h[:t],earlier,order))
            for model in ('hard','recency_update','recent5'):
                self.assertEqual(f[model].marginals,earlier[model].marginals)
    def test_full_set_laws(self):
        f,pr,_=self.states[44-5]
        lp=np.array([.3,-.1])
        lc=np.linspace(-.3,.5,9)
        s=freeze(self.h[:44],f,pr,lp,lc)
        (P,up,dn),(C,bp,bm)=s['laws']
        for law in (P,up,dn,C,bp,bm):
            self.assertGreater(law.min(),0)
            self.assertAlmostEqual(law.sum(),1,places=9)
        for law in (bp,bm):
            self.assertLess(np.abs(marginal(law)-marginal(C)).max(),1e-8)
            self.assertLess(np.abs(cellmass(s['cell'],law)-cellmass(s['cell'],C)).max(),1e-8)
        for idx in np.random.default_rng(502).integers(0,N,100):
            y=set(map(int,LINES[idx]+1))
            base=sum(f[k].probability(sorted(y))*w for k,w in zip(('recency_update','hard','recent5'),(.35,.35,.3)))
            self.assertAlmostEqual(P[idx]/base,dist(lp)@conditional_lr(s['key'],s['P'],y),places=11)
            np.testing.assert_allclose([up[idx]/P[idx],dn[idx]/P[idx]],conditional_lr(s['keyA'],s['A'],y),rtol=1e-11)
            pairs=set(combinations(sorted(y),2))
            i=len(pairs&s['historical']&set(s['graph']))
            self.assertEqual(i,s['inter'][idx])
            k=len(y&s['out'])
            h=len(pairs&s['historical'])
            g=len(pairs&set(s['graph']))
            self.assertEqual(s['cell'][idx],121*k+11*h+g)
            self.assertAlmostEqual(C[idx]/P[idx],dist(lc)@s['rat'][:,s['cell'][idx]],places=10)
    def test_control_reproduction(self):
        r=read('scores')
        self.assertEqual(len(r),51)
        self.assertAlmostEqual(sum(float(x['P'])for x in r),.7310837274139378,places=9)
        self.assertAlmostEqual(sum(float(x['reference']) for x in r),.5883718331441591,places=9)
        for k,base in [('A','P'),('B','C')]:
            sums=np.array([sum(float(x[k+'_'+sign+'_delta']) for x in r) for sign in ['up','down']])
            self.assertAlmostEqual(np.logaddexp(*sums)-log(2),sum(float(x[k])-float(x[base])for x in r),places=9)
    def test_exposures(self):
        for csvfile,count,wits in [('direct','flagged','single_witnesses'),('pairs','joint','pair_witnesses')]:
            self.assertEqual(sum(int(r[count])for r in read(csvfile)),len(read(wits)))
        for b in read('pairs'):
            self.assertEqual(sum(int(b[k]) for k in ('joint','old_only','geo_only','neither')),int(b['possible']))
            self.assertEqual(sum(int(b[k+'_hits']) for k in ('joint','old_only','geo_only','neither')),comb(int(b['unlit_hits']),2))
        self.assertEqual(len(read('recent')),15)
        self.assertEqual([r['date'] for r in read('seals')],self.d[8:])
if __name__=='__main__':unittest.main()
