"""Estimate sensitivity to final tie choices, holding upstream fields fixed."""
import csv, hashlib, random, math
from datetime import date
from itertools import combinations
from pathlib import Path
import numpy as np
from fields import prefix_fields, basket, NUMBERS, Mixture

ROOT = Path(__file__).resolve().parent
ARMS = ('recency_update','hard','recent5')
TOTAL = math.comb(50,5)
IDX = np.array(list(combinations(range(13),5)))
MASK = np.array([0]+[1<<i for i in range(50)],dtype=np.int64)
NSEED = 128

def load():
    with (ROOT/'observations.csv').open() as f:
        rows = [dict(draw_date=r[0],main_numbers=list(map(int,r[1:6])),powerball=int(r[6]))
                for r in list(csv.reader(f))[1:]]
    assert len(rows)==59 and rows[0]['draw_date']=='2026-06-02' and rows[-1]['draw_date']=='2026-12-22'
    assert [r['draw_date'] for r in rows]==sorted(set(r['draw_date']for r in rows))
    for i,r in enumerate(rows):
        a=r['main_numbers']
        assert len(set(a))==5 and a==sorted(a) and 1<=a[0]<=a[-1]<=50 and 1<=r['powerball']<=16
        assert date.fromisoformat(r['draw_date']).weekday()==(1,4)[i%2]
    return rows

def save(name, rows):
    with (ROOT/name).open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def probabilities(m, a):
    if isinstance(m,Mixture):
        return sum(w*probabilities(sub,a) for w,sub in zip(m.weights,m.models))
    return np.asarray(m.weights)[a-1].prod(axis=1)/m.z

def ranked(m,b):
    # Input masks are lexicographic. Match Python's round even at decimal boundaries.
    a=np.array(b)[IDX]
    mass=probabilities(m,a)*TOTAL
    u, pos=np.unique(mass,return_inverse=True)
    score=-np.array([round(float(x),12)for x in u])[pos.reshape(-1)]
    return MASK[a].sum(axis=1),score

def assemble(arms, permutation=None):
    queues=[]
    choices=[]
    for i,(mask,score) in enumerate(arms):
        order=(np.argsort(score,kind='stable') if permutation is None else
               np.lexsort((permutation[i],score)))
        choices.append(mask[order].tolist())
        queues.append(iter(choices[-1]))
    selected=[]
    for i in range(20):
        for v in queues[i%3]:
            if all((v&b).bit_count()<=2 for b in selected):
                selected.append(v)
                break
        else:
            def viable(opts,needs):
                # Exact look-ahead, trying the most constrained remaining arm first.
                if not any(needs):
                    return True
                k=min((i for i,v in enumerate(needs) if v),key=lambda i:len(opts[i])/needs[i])
                left=needs.copy()
                left[k]-=1
                for pos,x in enumerate(opts[k]):
                    nxt=advance(opts,k,pos,x,left)
                    if nxt and viable(nxt,left):return True
                return False
            def advance(opts,k,pos,x,left):
                nxt=[]
                for arm,a in enumerate(opts):
                    rest=a[pos+1:] if arm==k else a
                    valid=[v for v in rest if (v&x).bit_count()<=2] if left[arm] else []
                    if len(valid)<left[arm]:return None
                    nxt.append(valid)
                return nxt
            opts=choices
            needs=[7,7,6]
            selected=[]
            for d in range(20):
                k=d%3
                needs[k]-=1
                for pos,x in enumerate(opts[k]):
                    nxt=advance(opts,k,pos,x,needs)
                    if nxt and viable(nxt,needs):
                        selected.append(x)
                        opts=nxt
                        break
                else:raise ValueError('no feasible allocation')
            if selected is None:raise ValueError('no feasible allocation')
            return tuple(selected),1
    assert len(set(selected))==20 and all(x.bit_count()==5 for x in selected)
    return tuple(selected),0

def freeze(t,dt,f,priority):
    rng=random.Random(int(dt.replace('-','')))
    pb=rng.sample(range(1,17),16)+rng.sample(range(1,17),4)
    cache={}
    def pools(order):
        return tuple(tuple(basket(f[k].marginals,order)) for k in ARMS)
    def scores(bs):
        out=[]
        for i,b in enumerate(bs):
            if (i,b) not in cache:
                cache[i,b]=ranked(f[ARMS[i]],b)
            out.append(cache[i,b])
        return out
    std=pools(priority)
    ranks=scores(std)
    cases=[('default',0,std,assemble(ranks))]
    for j in range(1,NSEED+1):
        seed=202612230000+t*1000+j
        bs=pools(random.Random(seed).sample(NUMBERS,50))
        ranks2=scores(bs)
        npgen=np.random.default_rng(seed+10000000)
        perm=[npgen.permutation(1287)for _ in ARMS]
        cases.extend([('basket',j,bs,assemble(ranks2)),('board',j,std,assemble(ranks,perm)),
                      ('both',j,bs,assemble(ranks2,perm))])
    return cases,pb

def score(cases,pb,r):
    y=set(r['main_numbers'])
    mask=sum(1<<(n-1) for n in y)
    rows=[]
    for typ,j,bs,(boards,repair) in cases:
        assert len(boards)==20 and all((a&b).bit_count()<=2 for a,b in combinations(boards,2))
        hits=[(v&mask).bit_count()for v in boards]
        h=[len(set(b)&y) for b in bs]
        u=set().union(*bs)
        exposed=int(np.bitwise_or.reduce(boards))
        rows.append(dict(date=r['draw_date'],mode=typ,seed=j,repair=repair,adaptive=h[0],hard=h[1],recent5=h[2],
            union_hits=len(y&u),max_k13=max(h),exposed=exposed.bit_count(),
            exposed_hits=(exposed&mask).bit_count(),best=max(hits),
            best_same_pb=max(v for v,p in zip(hits,pb) if p==r['powerball']),
            four_plus=int(max(hits)>=4),five=int(max(hits)==5)))
    return rows

def run():
    h=load()
    out=[]
    for t,(f,pr,_) in enumerate(prefix_fields(h,with_recency_update=True),5):
        if t<8:continue
        if t==len(h):break
        dt=h[t]['draw_date']
        cases,pb=freeze(t,dt,f,pr)
        digest=hashlib.sha256(repr((cases,pb)).encode()).hexdigest()
        r=score(cases,pb,h[t])
        r[0]['batch_hash']=digest
        out.extend(r)
    save('benchmark.csv',out)
    save('default.csv',[r for r in out if r['mode']=='default'])

if __name__=='__main__':
    run()
