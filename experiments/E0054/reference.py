"""Reference implementation extracted from E0051 bench.py."""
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

