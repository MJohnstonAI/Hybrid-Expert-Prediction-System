from temporal import *
from itertools import combinations
# Independent enumeration checks against direct block sums.
for n in range(1,15):
    g=list(range(n))
    for h in range(min(5,n)+1):
        for m in range(n+1):
            a=score(set(g[:m]),[g],set(g[n-h:]))
            weights=[2**sum(i<m for i in subset) for subset in combinations(g,h)]
            exp=(max(0,m+h-n)*math.log(2)-math.log(np.mean(weights)))
            assert abs(exp-a['gain'])<1e-11,(h,m,n)
print('Exact normalization checks passed for all blocks up to size 14.')
# Table PB and chronology integrity
from datetime import date
assert all(date.fromisoformat(s).weekday()==(1 if i%2==0 else 4) for i,s in enumerate(dates))
assert all(i<j for i,j in zip(dates,dates[1:]))
print('Main date order and Tue/Fri parity checked.')
