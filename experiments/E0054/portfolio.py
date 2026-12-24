"""E0054 fixed-exposure, two-board exchanges. No outcome input."""
from functools import lru_cache
from itertools import combinations
from collections import Counter
from math import comb
import numpy as np
from reference import ARMS, MASK, TOTAL, Mixture

BLEND = np.array([.35, .35, .30])
PAIRS = list(combinations(range(20), 2))
EPS = 1e-12


def values(x):
    a = []
    while x:
        low = x & -x
        a.append(low.bit_length())
        x -= low
    return tuple(a)


def exposure(boards):
    return Counter(i for m in boards for i in values(int(m)))


def validate(boards):
    if len(boards) != 20 or any(v <= 0 or v >= 2**50 or v.bit_count() != 5 for v in boards):
        raise ValueError("Illegal Main layout")
    if any((v & w).bit_count() > 2 for v,w in combinations(boards,2)):
        raise ValueError("Repeated triple or duplicate board")


def line_mass(field, a):
    """Each row is an ascending five-set. Return [P(>=4), P(5)] per line."""
    if isinstance(field, Mixture):
        return sum(c*line_mass(m,a) for c,m in zip(field.weights,field.models))
    w = np.array(field.weights, dtype=float)[a-1]
    p5 = w.prod(1)/field.z
    p4 = p5 * (1 + (sum(field.weights)-w.sum(1))*(1/w).sum(1))
    return np.column_stack((p4,p5))


def mass_table(fields, masks, keys=ARMS):
    a = np.array([values(int(x)) for x in masks],dtype=int)
    return np.stack([line_mass(fields[k],a) for k in keys], axis=1)


@lru_cache(maxsize=16000)
def partitions(a, b):
    """Unordered pairs. Keep the smallest element of the symmetric difference on the left."""
    same, free = a & b, a ^ b
    low = free & -free
    bits = tuple(1 << (i-1) for i in values(free - low))
    sides = []
    for subset in combinations(bits, 4-same.bit_count()):
        x = low + sum(subset)
        v, w = same | x, same | (free ^ x)
        if v not in (a,b):
            sides.append((v,w))
    assert len(sides) == comb(len(bits),4-same.bit_count())-1
    return sides


def legal_changes(boards):
    pairs = []
    for p,(i,j) in enumerate(PAIRS):
        pairs.extend((p,x,y) for x,y in partitions(boards[i],boards[j]))
    p, x, y = np.array(pairs,dtype=np.int64).T
    c = np.asarray(boards)
    i,j = np.array(PAIRS)[p].T
    clash = (np.bitwise_count(x[:,None] & c)>2) | (np.bitwise_count(y[:,None] & c)>2)
    r = np.arange(len(x))
    clash[r,i] = False
    clash[r,j] = False
    ok = ~clash.any(1)
    return i[ok],j[ok],x[ok],y[ok]


def objectives(masses, base):
    # One entry per proposal, three protected laws, two nested events.
    return np.round(np.column_stack((
        (masses[:,:,0]/base[:,0]-1).min(axis=1),
        (masses[:,:,0]@BLEND)/(base[:,0]@BLEND)-1,
        (masses[:,:,1]@BLEND)/(base[:,1]@BLEND)-1)),12)


def improve(boards, fields):
    validate(boards)
    initial = boards
    base = mass_table(fields,boards).sum(0)
    key = (0.,0.,0.)
    examined = moves = 0
    for _ in range(10):
        i,j,x,y = legal_changes(boards)
        if not len(i):
            break
        examined += len(i)
        masks, ind = np.unique(np.concatenate([boards,x,y]),return_inverse=True)
        masses = mass_table(fields,masks)[ind]
        current, left, right = np.split(masses,[20,20+len(x)])
        before = current.sum(0)
        trial = before-current[i]-current[j]+left+right
        keep = np.flatnonzero((trial >= (1-EPS)*np.maximum(before,base)).all(axis=(1,2)))
        if not len(keep):
            break
        scores = objectives(trial[keep],base)
        # Stable first index on complete ties.
        indices = np.arange(len(scores))
        for col in scores.T:
            indices = indices[col[indices] == col[indices].max()]
        pick = indices[0]
        if tuple(scores[pick]) <= key:
            break
        key = tuple(scores[pick])
        idx = keep[pick]
        new = list(boards)
        new[i[idx]],new[j[idx]] = int(x[idx]),int(y[idx])
        boards = tuple(new)
        moves += 1
    validate(boards)
    if exposure(initial) != exposure(boards):
        raise ValueError("Exposure changed")
    if (mass_table(fields,boards).sum(0) < base*(1-EPS)).any():
        return initial,0,examined,True
    return boards,moves,examined,False


def outcomes(boards):
    """Independent support enumeration, including all replacements by outside labels."""
    validate(boards)
    exact = set(boards)
    near = exact.copy()
    for b in boards:
        for inside in values(b):
            for outside in values((2**50-1)^b):
                near.add(b ^ int(MASK[inside]) ^ int(MASK[outside]))
    if len(near)!=20*226:
        raise ValueError("Non-disjoint neighborhoods")
    return near,exact


def audit(fields, old, new):
    """Directly sum set probabilities on each event, its additions and removals."""
    keys = ARMS + ('incumbent','frequency','uniform')
    out = []
    d = len(exposure(old))
    support = sum(1<<(j-1) for j in exposure(old))
    for event,a,b in zip((4,5), outcomes(old),outcomes(new)):
        assert len(a)==len(b)
        if event==4:
            for lines,boards in ((a,old),(b,new)):
                counts = exposure(lines)
                allocated = exposure(boards)
                assert all(counts[j]==100+176*allocated[j] for j in range(1,51))
                assert sum((v & support).bit_count()==4 for v in lines)==100*(50-d)
                assert sum((v & support).bit_count()==5 for v in lines)==20*(1+5*(d-5))
        masks = sorted(a|b)
        lines = np.array([values(k) for k in masks])
        # Product probabilities only. Do not use the P4 formula for verification.
        from reference import probabilities
        table = np.stack([probabilities(fields[k],lines) for k in keys],axis=1)
        table = np.column_stack((table,table[:,:3] @ BLEND))
        am = np.array([k in a for k in masks])
        bm = np.array([k in b for k in masks])
        before,after = table[am].sum(0),table[bm].sum(0)
        add,loss = table[bm & ~am].sum(0),table[am & ~bm].sum(0)
        for boards,totals in ((old,before),(new,after)):
            calc = mass_table(fields,boards,keys).sum(0)[:,event-4]
            np.testing.assert_allclose(totals[:-1],calc,rtol=1e-12,atol=0)
        assert np.all(after[:3] >= (1-EPS)*before[:3])
        for r,key in enumerate(keys+('B',)):
            s = add[r]+loss[r]
            out.append(dict(event=event,field=key,original=before[r],regrouped=after[r],
                relative_gain=(after[r]-before[r])/before[r],changed_each_way=len(b-a),
                added=add[r],lost=loss[r],relative_margin=(add[r]-loss[r])/s if s else '',
                iid_disagreement=2*len(b-a)/TOTAL))
    return out
