"""One-parameter stationary alternative and frozen controls, separately fitted."""
import math
from itertools import combinations
from functools import lru_cache
from collections import Counter
import numpy as np
from xtra_pb import run_model
from reference import TOTAL, save

U = np.full(16, 1/16)
d = np.abs(np.subtract.outer(np.arange(16),np.arange(16)))
A = d.mean(0)[None,:] + d.mean(1)[:,None] - d.mean() - d
Z = A / np.max(np.abs(A))
nodes,weights = np.polynomial.legendre.leggauss(32)
nodes *= .5
weights *= .5
HURDLE = math.log(80)


def posterior(pbs):
    # 32 nodes integrate all polynomials through degree 63.
    assert 1 <= len(pbs) <= 59
    z = Z[pbs[:-1],pbs[1:]]
    w = weights*np.prod(1+np.outer(z,nodes),axis=0)
    w /= w.sum()
    return float(w@nodes),float(w@(nodes**2)-(w@nodes)**2)


def pb_fields(game,history):
    assert all(r['game']==game for r in history)
    p = np.array([r['powerball']-1 for r in history])
    count = np.bincount(p,minlength=16)
    alpha = (count+2)/(len(p)+32)
    theta,var = posterior(p)
    fields = dict(uniform=U,alpha2=alpha,distance=U*(1+theta*Z[p[-1]]))
    if game=='main':
        odds = .2/.8
        for i in range(5,len(p)):
            odds *= 16*(2+int(np.sum(p[:i]==p[i])))/(i+32)
        fields['E0040'] = U + .5*odds/(1+odds)*(alpha-U)
    elif game=='xtra':
        old = run_model(history)
        for name,key in [('alpha1','p_global'),('E0015','p_convergence')]:
            fields[name] = np.array([old[key][str(i)] for i in range(1,17)])
    else:
        raise ValueError('unknown game')
    assert all(abs(sum(v)-1)<1e-12 and min(v)>0 for v in fields.values())
    return fields,theta,math.sqrt(var)


def measure(p,actual):
    ix = actual-1
    rounded = np.round(p,14)
    ahead = int((rounded>rounded[ix]).sum())
    tied = int((rounded==rounded[ix]).sum())
    def top(k):
        return min(1,max(0,(k-ahead)/tied))
    return dict(p=float(p[ix]),log_gain=math.log(16*p[ix]),brier=float(p@p+1-2*p[ix]),
                rank=1+ahead+(tied-1)/2,top1=top(1),top3=top(3),top4=top(4))


def disjoint_slots(boards,schedule):
    """Minimize total coincidence over four nonintersecting pairs of positions."""
    pairs = [(i,j,(boards[i]&boards[j]).bit_count()) for i,j in combinations(range(20),2)]
    def pick(start,used,need,budget):
        if need==0:
            return ()
        for k in range(start,len(pairs)):
            i,j,cost = pairs[k]
            if i in used or j in used or cost>budget:
                continue
            rest = pick(k+1,used|{i,j},need-1,budget-cost)
            if rest is not None:
                return ((i,j),)+rest
        return None
    for cap in range(9):
        result = pick(0,set(),4,cap)
        if result is not None:
            break
    counts = Counter(schedule)
    out = [None]*20
    repeats = [x for x in counts if counts[x]==2]
    singles = iter(x for x in counts if counts[x]==1)
    for (i,j),x in zip(result,repeats,strict=True):
        out[i]=out[j]=x
    out = [x if x else next(singles) for x in out]
    assert Counter(out)==counts
    return out


@lru_cache(maxsize=3)
def twin_counts(overlap):
    """Count outcomes hitting either board of a repeated PowerBall."""
    from math import comb
    m = [0]*5
    for shared in range(overlap+1):
        for left in range(6-overlap):
            for right in range(6-overlap):
                outside = 5-shared-left-right
                if outside<0:
                    continue
                count = (comb(overlap,shared)*comb(5-overlap,left)*
                         comb(5-overlap,right)*comb(40+overlap,outside))
                best = shared+max(left,right)
                for k in range(best):
                    m[k] += count
    return np.array(m,dtype=np.int64)


def joint_counts(boards,schedule):
    from math import comb
    singleton = np.array([sum(comb(5,j)*comb(45,5-j) for j in range(k,6))
                          for k in range(1,6)])
    total = np.zeros(5,dtype=np.int64)
    overlap = []
    for v in range(1,17):
        group = [b for b,x in zip(boards,schedule) if x==v]
        if len(group)==1:
            total += singleton
        else:
            a,b = group
            overlap.append((a&b).bit_count())
            total += twin_counts(overlap[-1])
    assert len(overlap)==4 and tuple(total[3:])==(4520,20)
    return dict(overlap_total=sum(overlap),disjoint_pairs=overlap.count(0),
                **{'joint'+str(i+1):int(v) for i,v in enumerate(total)})


def power():
    rng = np.random.default_rng(20261224)
    n = 20000
    out = []
    for theta in (0.,-.5,.5):
        matrix = U*(1+theta*Z)
        cdf = matrix.cumsum(1)
        current = rng.integers(16,size=n)
        lrs = np.tile(weights,(n,1))
        oracle = np.zeros(n)
        for i in range(1,59):
            if i==44:
                base = lrs.sum(1)
            nxt = (cdf[current]<rng.random((n,1))).sum(1)
            z = Z[current,nxt]
            lrs *= 1+np.outer(z,nodes)
            if i>=44:
                oracle += np.log1p(theta*z)
            current = nxt
        learned = np.log(lrs.sum(1)/base)
        out.append(dict(theta=theta,n=n,oracle_mean=oracle.mean(),learner_mean=learned.mean(),
            positive=int((learned>0).sum()),oracle_clears=int((oracle>=HURDLE).sum()),
            learner_clears=int((learned>=HURDLE).sum()),q025=np.quantile(learned,.025),
            q975=np.quantile(learned,.975)))
    return out


if __name__=='__main__':
    save('simulation.csv',power())
