"""Exploratory follow-up. Exact four-plus coverage of band-admissible outcomes, not predictions."""
from itertools import combinations_with_replacement
from collections import Counter
from math import comb, prod
from functools import lru_cache
import csv
from replay import root,N,near
import numpy as np
@lru_cache(None)
def geometry(prior):
    r=Counter()
    for d in combinations_with_replacement(range(10),5):
        s=sum(d)
        counts=Counter(d)
        def good(x):return 11<=abs(x-prior)<=13
        h=int(good(s))+sum((5-counts[y])*good(s-x+y) for x in d for y in range(10))
        r[good(s),h]+=prod(comb(5,n) for n in counts.values())
    m=sum(n for (v,h),n in r.items() if v)
    assert sum(r.values())==N
    assert sum(h*n for (_,h),n in r.items())==226*m
    best_in=max(h for v,h in r if v)
    best_out=max(h for v,h in r if not v)
    return m,best_in,best_out,r[False,best_out],r[False,0]
if __name__=='__main__':
    data=list(csv.DictReader((root/'Main.csv').open()))
    detail=list(csv.DictReader((root/'detail.csv').open()))
    report=[]
    for i in range(27,58):
        a,b=data[i-1],data[i]
        p=sum(int(a['n'+str(j)])%10 for j in range(1,6))
        m,inside,outside,n,zero=geometry(p)
        d=next(r for r in detail if r['date']==b['date'] and r['screen']=='LDSAD')
        assert int(d['M'])==m
        w=np.array([int(b['n'+str(j)]) for j in range(1,6)])
        pool=near(w)
        delta=np.abs((pool%10).sum(axis=1)-p)
        eligible=pool[(delta>=11)&(delta<=13)]
        assert len(eligible)==int(d['h'])
        report.append(dict(target=b['date'],prior_digit_sum=p,band_size=m,best_inside=inside,best_outside=outside,outside_attaining_best=n,zero_coverage=zero,actual_ldsad=int(delta[0]),eligible_neighbors=len(eligible)))
    with (root/'geometry.csv').open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(report[0]));out.writeheader();out.writerows(report)
    print('Distinct prior sums',len({r['prior_digit_sum'] for r in report}))
    print('Outside better, equal, worse',Counter(np.sign(r['best_outside']-r['best_inside']).item() for r in report))
    print(report[-1])
