"""Post hoc reference for retaining a uniformly chosen subset of equal size.
Outcomes are fixed. No assumption of independence between overlapping pairs."""
import numpy as np
from math import comb
from reverse import read,save

def compare():
    rows=[]
    data=read('daily.csv')
    for pool in ('single','pair'):
        for period,sl in [('all',slice(None)),('earlier',slice(0,36)),('recent',slice(36,None))]:
            d=[r for r in data if r['pool']==pool and r['source']=='mix'][sl]
            prob=np.array([1.])
            for r in d:
                n,k,y=[int(r[c])for c in ('proposed','seats','hits')]
                p=np.array([comb(y,j)*comb(n-y,k-j)/comb(n,k)for j in range(min(y,k)+1)])
                prob=np.convolve(prob,p)
            observed=sum(float(r['kept'])for r in d)
            expected=sum(float(r['random'])for r in d)
            assert abs(prob.sum()-1)<1e-10 and abs(prob@np.arange(len(prob))-expected)<1e-10
            assert abs(round(observed)-observed)<1e-10
            rows.append(dict(pool=pool,period=period,dates=len(d),kept=observed,expected=expected,
                  at_least_observed=prob[round(observed):].sum(),low=np.searchsorted(prob.cumsum(),.025),
                  high=np.searchsorted(prob.cumsum(),.975)))
    save('random_priority.csv',rows)

if __name__=='__main__':compare()
