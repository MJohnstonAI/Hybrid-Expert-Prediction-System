from test import *
from functools import lru_cache
from collections import Counter
from fractions import Fraction
from mapstats import conditional
x,rows=data()
# independent matching implementation
def check(x):
    for t in range(8,len(x)):
        rng=np.random.default_rng(460000+t+1)
        labels=rng.permutation(50)
        past=[set(np.flatnonzero(y)) for y in x[:t]]
        A=set.union(*past[-3:])
        C=set.union(set(),*(r for r in past[:-3] if len(r&A)>=2))-A
        cells={}
        for j in labels:
            if j in A:continue
            key=(sum(j in q for q in past),sum(j in q for q in past[-5:]))
            cells.setdefault(key,([],[]))[int(j not in C)].append(j)
        pairs=[p for key in sorted(cells) for p in zip(*cells[key])]
        rr,a,b=match(x[None,:t],t)
        assert list(zip(a,b))==pairs
check(x)
rng=np.random.default_rng(31)
for _ in range(3):
    y=np.zeros_like(x)
    for r in y:r[rng.choice(50,5,replace=False)]=1
    check(y)
print('200 matched designs agree with simple set-based implementation.')
# second check, random permutation tail by exact finite counting of all arrangements of hit counts
stats=json.loads((root/'stats.json').read_text())
@lru_cache(None)
def dp(counts,a,b):
    if sum(counts)==0:return 1
    n=0
    for j,num in enumerate(counts):
        if num and a+b+j<7:
            s=list(counts);s[j]-=1
            n+=dp(tuple(s),b,j)
    return n
cnt=tuple(stats['obs'][:4])
p=1-Fraction(dp(cnt,0,0)*math.prod(math.factorial(c) for c in cnt),math.factorial(55))
print('Exact permutation peak probability',p,float(p))
assert abs(float(p)-stats['peak_p'])<.006
# Verify same-row tail by an independent multinomial sum over histograms.
mult=[math.comb(13,j)*math.comb(37,5-j) for j in range(6)]
tot=0;ge=0
for c5 in range(63//5+1):
 for c4 in range((63-5*c5)//4+1):
  for c3 in range((63-5*c5-4*c4)//3+1):
   for c2 in range((63-5*c5-4*c4-3*c3)//2+1):
    c1=63-5*c5-4*c4-3*c3-2*c2;c0=55-c1-c2-c3-c4-c5
    if c0<0:continue
    v=[c0,c1,c2,c3,c4,c5]
    mass=math.factorial(55)//math.prod(math.factorial(j) for j in v)*math.prod(w**c for w,c in zip(mult,v))
    tot+=mass
    if c2+3*c3+6*c4+10*c5>=25:ge+=mass
assert abs(ge/tot-stats['tail'])<1e-14
print('Two same-row calculations agree at',ge/tot)
assert len(set.union(*(set(np.flatnonzero(r)) for r in x[-3:])))==13
assert len([r for r in csv.DictReader((root/'opportunities.csv').open()) if int(r['splits'])>0])==33
assert not json.loads((root/'gate.json').read_text())['passed']
print('Design stopped at availability. No historical signs scored.')
