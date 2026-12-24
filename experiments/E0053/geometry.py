"""Adapted from PR 16 convergence/study.py and PR 17 E0050/catalogue.py."""
import itertools as it, collections as C
from itertools import product
def move(cells):
    x=min(i for i,j,k in cells);y=min(j for i,j,k in cells)
    return tuple(sorted((i-x,j-y,k)for i,j,k in cells))
def orbit(sh):
    allsh=set()
    for u,v in product((-1,1),repeat=2):
        allsh.add(move([(u*i,v*j,k)for i,j,k in sh]))
        allsh.add(move([(v*j,u*i,k)for i,j,k in sh]))
    return allsh

U=set(range(1,51))
names=['Chevron','Diagonal','Square','Bridge','Cross/star']
around=[x for x in it.product(range(-1,2),repeat=2) if any(x)]
def neighbours(p):
    return {(p[0]+x,p[1]+y) for x,y in around}
def original(h):
    for i in range(h):
        for j in range(5):
            for a,b in [(1,0),(0,1),(-1,0),(0,-1)]:
                yield 0, [(i,j),(i+a-b,j+b+a),(i+a+b,j+b-a)]
            for s in [-1,1]:
                yield 1,[(i,j),(i+1,j+s),(i+2,j+2*s)]
            yield 2,[(i,j),(i+1,j),(i,j+1),(i+1,j+1)]
            for corner in [True,False]:
                yield 4,[(i,j)]+[(i+a,j+b)for a,b in around if bool(a*b)==corner]
def geometry(hist,w):
    grid=hist[:-w];L=set().union(*hist[-w:])
    G={(i,j):x for i,r in enumerate(grid)for j,x in enumerate(r)}
    V={p for p,x in G.items()if x in L}
    D=C.defaultdict(lambda:C.defaultdict(list))
    for k,shape in make(len(grid)):
        if not set(shape)<=G.keys():continue
        miss=set(shape)-V
        if len(miss)!=1 or (k==1 and shape[1] in miss):continue
        p=miss.pop()
        D[p][k].append(tuple(sorted(set(shape)-{p})))
    comp={};left=V.copy();cnt=0
    while left:
        todo=[left.pop()];part=set(todo)
        while todo:
            near=neighbours(todo.pop())&left;left-=near;part|=near;todo.extend(near)
        if len({G[p] for p in part})>=2:
            cnt+=1
            for p in part:comp[p]=cnt
    for p in G.keys()-V:
        for a,b in it.combinations(sorted(neighbours(p)&comp.keys()),2):
            if comp[a]!=comp[b]:D[p][3].append((a,b))
    A={n:[] for n in U}
    for p,ev in sorted(D.items()):
        sep=[]
        for a,b in it.combinations(sorted(ev),2):
            if any(set(map(G.get,v)).isdisjoint(map(G.get,z)) for v in ev[a] for z in ev[b]):sep.append((a,b))
        A[G[p]].append((p,dict(ev),sep))
    return L,A,comp


def make(h):
    yield from original(h)
    for k,template in enumerate([[(0,0),(1,0),(2,0),(2,1)],[(0,0),(0,1),(0,2),(1,1)]],5):
        for sh in sorted(orbit([(i,j,0)for i,j in template])):
            for i in range(h-max(x for x,y,_ in sh)):
                for j in range(5-max(y for x,y,_ in sh)):
                    yield k,[(i+x,j+y)for x,y,_ in sh]

def flags(hist):
    _,cells,_=geometry(hist,2)
    original_flags=set()
    flags=set()
    for n,listings in cells.items():
        for pos,ev,_ in listings:
            types={k for k in ev if k<5}
            if len(types)>=2:original_flags.add(n)
            for k in (5,6):
                if any(len({n}|{hist[i][j] for i,j in row})==4 for row in ev.get(k,[])):
                    types.add(k)
            if len(types)>=2:flags.add(n)
    return flags,original_flags
