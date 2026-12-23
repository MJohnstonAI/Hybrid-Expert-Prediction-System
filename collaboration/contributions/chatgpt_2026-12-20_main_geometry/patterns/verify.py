"""Independent checks of target neighborhoods, overlap accounting, and sign/magnitude screens."""
from replay import *
import itertools
def read(p):
    with (root/p).open() as f:return list(csv.DictReader(f))
obs=read('Main.csv')
w=[tuple(int(r['n'+str(k)]) for k in range(1,6)) for r in obs]
detail=read('detail.csv')
assert len(detail)==155
ds=lambda u:sum(i%10 for i in u)
hlr=lambda a,b:tuple((j>i)-(j<i) for i,j in zip(a,b))
vvd=lambda a,b:tuple(abs(j-i) for i,j in zip(a,b))
for t in range(27,58):
    signs={hlr(a,b) for a,b in zip(w[:t-1],w[1:t])}
    moves={vvd(a,b) for a,b in zip(w[:t-1],w[1:t])}
    pp={p for block in w[:t] for p in combinations(block,2)}
    prev=w[t-1]
    neighborhood={tuple(sorted((*core,j))) for core in combinations(w[t],4) for j in range(1,51) if j not in core}
    assert len(neighborhood)==226
    flags={'All':lambda u:True,'HLR':lambda u:hlr(prev,u) in signs,'VVD':lambda u:vvd(prev,u) in moves,'LDSAD':lambda u:11<=abs(ds(u)-ds(prev))<=13,'Pair':lambda u:any(p in pp for p in combinations(u,2))}
    possible=set()
    for m in moves:
        for s in itertools.product([-1,1],repeat=5):
            u=tuple(i+j*k for i,j,k in zip(prev,s,m))
            if min(u)>0 and max(u)<=50 and tuple(sorted(set(u)))==u:possible.add(u)
    for r in detail:
        if r['date']!=obs[t]['date']:continue
        f=flags[r['screen']]
        h=sum(map(f,neighborhood));M=int(r['M'])
        assert h==int(r['h']) and int(f(w[t]))==int(r['exact'])
        if r['screen']=='VVD':assert M==len(possible)
        if M>=20:assert abs(1-math.prod(1-h/(M-j) for j in range(20))-float(r['P4plus']))<1e-13
bounds=read('bounds.csv')
assert sorted(int(r[k]) for k in ['prior','mirror'] for r in bounds)==list(range(46))
for r in bounds:
    assert int(r['pack_out'])==20 and int(r['upper_inside'])<=1380 and 1490<=int(r['lower_unrestricted'])<=1500
    assert int(r['max_out'])==75
print('PASS: 155 neighborhood counts and survival flags, all VVD pool sizes and all feasible hypergeometric estimates. Bound table covers all 46 digit sums.')
