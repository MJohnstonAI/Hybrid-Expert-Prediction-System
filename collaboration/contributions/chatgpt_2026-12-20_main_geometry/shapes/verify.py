from scan import *
import numpy as np
from collections import Counter
import math
records=list(csv.DictReader((base/'replay.csv').open()))
perm=np.loadtxt(base/'permuted.csv',delimiter=',',skiprows=1,dtype=int)
assert np.array_equal(perm[0],np.array([int(i['hit'])for i in records]).reshape(-1,4).sum(0))
print('counts, shuffled averages, MC upper tails, Bonferroni:')
print(perm[0],perm[1:].mean(0),(perm>=perm[0]).mean(0),np.minimum(1,(perm>=perm[0]).mean(0)*4))
def popcounts():
    # direct brute force check all December 15 outcomes. Index edges of each legal result.
    edges=[(i,j) for i in range(5) for j in range(i+1,5)]
    f=flags(rows[:56])
    maps=np.zeros((4,51,51),np.uint8)
    for k,g in enumerate(f):
        for a,b in g:maps[k,a,b]=1
    print('Distinct eligible pairs and actors',len(set.union(*(set(g) for g in f))),len(set(v for g in f for pair in g for v in pair)))
    for k in range(4):
        print(families[k],len(f[k]),len({z for p in f[k]for z in p}))
    hist=Counter()
    counts=np.zeros(4,dtype=int)
    any3=0
    overlap=0
    for i in range(1,47):
        lines=np.fromiter((x for u in combinations(range(i+1,51),4) for x in u),dtype=np.int16,count=4*math.comb(50-i,4)).reshape(-1,4)
        a=np.column_stack([np.full(len(lines),i,dtype=np.int16),lines])
        v=np.zeros_like(a,dtype=bool)
        seen=np.zeros((4,len(a)),dtype=bool)
        for x,y in edges:
            z=maps[:,a[:,x],a[:,y]]
            seen|=z.astype(bool)
            v[:,x]|=z.any(0);v[:,y]|=z.any(0)
        counts+=seen.sum(1)
        hist.update(v.sum(1).tolist())
        any3+=seen[1:].all(0).sum()
        overlap+=(seen[1:].all(0)&v.all(1)).sum()
    print('all state checks',counts,'covered main labels',hist,'each type',any3,'each type and all labels',overlap)
    assert sum(hist.values())==N
    assert np.array_equal(counts,[int(r['covered_states']) for r in records if r['date']==dates[56]])
    return hist
def breakdown():
    report=[]
    for t in range(8,58):
        a=flags(rows[:t])
        e=set().union(*a)
        win=set(rows[t])
        hit=[p for p in e if set(p)<=win]
        done={x for p in hit for x in p}
        report.append(dict(date=dates[t],unique_pairs=len(e),labels=len({j for p in e for j in p}),complete_pairs=len(hit),covered_winners=len(done),links=' | '.join('%02d-%02d'%p for p in sorted(hit))))
    print(Counter(r['covered_winners'] for r in report))
    print([r for r in report if r['covered_winners']>=4])
    write('exploratory.csv',report)
if __name__=='__main__':
    breakdown();popcounts()
