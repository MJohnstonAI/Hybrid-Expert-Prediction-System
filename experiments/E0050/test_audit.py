import unittest, subprocess
from extension import *
from audit import run as mainrun
from catalogue import offsets
class Checks(unittest.TestCase):
    def test_catalogue(self):
        self.assertEqual(len(S),52)
        self.assertEqual(len({tuple(a)for st in S for a in st}),348)
        self.assertEqual(sum(map(len,S)),348)
        self.assertEqual([len(ids(sets[x])) for x in ('L4','T4')],[6,4])
        self.assertEqual(tag(diamond()),'M51')
    def test_no_label_dependence(self):
        dates,H=history()
        for t in [8,20,58]:
            # Reflect ranks by reversing all 50 labels and re-sorting.
            g,A=graphs(H[:t]);h,B=graphs([tuple(51-x for x in r[::-1])for r in H[:t]])
            self.assertEqual(h,{51-x for x in g})
            for a,b in zip(A,B):self.assertEqual(b,{(51-y,51-x)for x,y in a})
    def test_probability(self):
        # Independent enumeration on small universes, including no graphs,
        # highly unequal degrees and complete graphs. Every w and k.
        for n in (6,8,10):
            edges=set(itertools.combinations(range(n),2))
            for E in [set(),edges,{(0,1)},{p for p in edges if p[0]==0},{(0,1),(1,2),(3,4)}]:
                for k in range(6):
                    p=[];b=[];x=[]
                    for group in itertools.combinations(range(n),k):
                        h=len(E.intersection(itertools.combinations(group,2)))
                        deg=sum((a in group)+(c in group)for a,c in E)
                        r,s=ratios(n,k,len(E),h,deg)
                        p.append(r);b.append(s);x.append([i in group for i in range(n)])
                    for u in [p,b]:
                        np.testing.assert_allclose(np.mean(u,axis=0),1,atol=1e-12)
                        self.assertGreater(np.min(u),0)
                    np.testing.assert_allclose(np.array(x).T@np.array(p),np.array(x).T@np.array(b),atol=1e-10)
    def test_slot(self):
        yy=[{(32,4),(1,1),(45,5),(32,2)},{(13,1),(28,3),(36,4),(46,4),(44,5)}]
        for y in yy:
            total=0
            for line in itertools.combinations(range(1,51),5):
                total+=any(line[j-1]==x for x,j in y)
            self.assertAlmostEqual(total/N,rankprob(y),places=12)
    def test_diamond(self):
        d,H=history();lit,G=graphs(H[:-1]);E=G[diamond()]
        self.assertEqual(E,{(int(v['a']),int(v['b']))for v in read('discovery_cells.csv')})
        self.assertEqual(len(E),12)
        self.assertEqual([a['date']for a in read('opportunities.csv')if a['type']=='M51'and int(a['complete_edges'])],['2026-09-29','2026-12-22'])
    def test_extension(self):
        score=[float(r['log_gain'])for r in read('placement_summary.csv')]+[float(r[k])for r in read('swap_summary.csv')for k in ['event_log_gain','matched_log_gain']]
        ref=[float(r['observed'])for r in read('supplement_calibration.csv')]
        np.testing.assert_allclose(ref,score*2,atol=1e-11)
        d,H=history()
        for t in (8,35,57,58):
            a=masks(H[:t]);_,g=graphs(H[:t])
            for kind in ['L4','T4']:
                union=set().union(*(g[int(id[1:])-1] for id in ids(sets[kind])))
                self.assertEqual(union,a[kind,2])
    def test_weight_path(self):
        a=read('opportunities.csv')
        for t in range(51):
            self.assertAlmostEqual(sum(float(x['prior_mass']) for x in a[52*t:52*(t+1)]),1)
        z=read('daily.csv')
        self.assertEqual(len(z),51)
        self.assertEqual(sum(int(x['diagnostic'])for x in z),1)
        self.assertEqual(z[-1]['date'],'2026-12-22')
        s=np.array([[float(r['log_lr_'+k])for k in ('02','10','25')]for r in read('types.csv')])
        self.assertAlmostEqual(log(np.exp(s).mean()),sum(float(r['pair'])for r in z[:-1]))
    def test_two_engines(self):
        actual=list(map(float,subprocess.check_output([str(BASE/'simulate')],text=True).split()))
        models={r['model']:float(r['log_ratio'])for r in read('scores.csv')}
        types=read('types.csv')
        expected=[models[k]for k in ('pair','projected','reset')]+[max(float(r['log_lr_'+k])for r in types for k in ('02','10','25')),1+int(np.argmax([float(r['final_mass']) for r in types]))]
        np.testing.assert_allclose(actual,expected,atol=1e-10)
    def test_independent_runs(self):
        a=read('simulation.csv')
        self.assertEqual([int(r['repeats'])for r in a],[4999,4999,1500,1500,1500])
        for r in a:
            self.assertTrue(float(r['low'])<=float(r['rate'])<=float(r['high']))
if __name__=='__main__':unittest.main()
