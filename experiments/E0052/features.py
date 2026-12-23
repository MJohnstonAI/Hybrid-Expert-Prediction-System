"""All features depend only on completed, sorted historical rows."""
from collections import Counter, defaultdict
from itertools import combinations
import numpy as np
from catalogue import library
from geometry import geometry
from fields import basket
U=set(range(1,51))
TEMPLATES=library()

def partners(hist,f,priority):
    grid=hist[:-2]
    newest,prior=map(set,[hist[-1],hist[-2]])
    L=newest-prior
    D=prior-newest
    out=U-(newest|prior)
    freq=Counter(v for row in hist for v in row)
    recent=Counter(v for row in hist[-5:] for v in row)
    core=set(basket(f['incumbent'].marginals,priority))
    links={x:set()for x in U}
    for row in hist[:-1]:
        for x in row:
            links[x]|=(newest&set(row))-{x}
    P={x for x in U if links[x]}
    key={x:(freq[x],recent[x],int(x in core))for x in U}
    _,cells,_=geometry(hist,2)
    def val(p):return grid[p[0]][p[1]]
    conv=set()
    witnesses={}
    for x,arr in cells.items():
        for pos,ev,_ in arr:
            types=set()
            for k,events in ev.items():
                for support in events:
                    labels=set(map(val,support))
                    if k>=5 and len(labels|{x})!=4:continue
                    types.add(k)
                    last=[p for p in support if p[0]==pos[0] and val(p)in L]
                    pen=[p for p in support if p[0]!=pos[0] and val(p)in D]
                    if last and pen:
                        witnesses.setdefault(x,(k,pos,last[0],pen[0]))
            if len(types)>=2:conv.add(x)
    A=set(witnesses)
    assert A<=out&P
    keyA={x:key[x]+(int(x in conv),min(2,len(links[x]))) if x in out&P else ('outside',) for x in U}
    return key,P,keyA,A,out,witnesses

def edges(hist,out):
    grid=hist[:-2]
    L=set(hist[-1])-set(hist[-2])
    D=set(hist[-2])-set(hist[-1])
    H={pair for row in grid for pair in combinations(row,2) if set(pair)<=out}
    G={}
    for n,orientations in enumerate(TEMPLATES,1):
        for shape in orientations:
            (a,b),(c,d),(u,v),(x,y)=[(i,j)for role in (1,0) for i,j,k in shape if k==role]
            if u==x:continue
            for r in range(len(grid)-max(a,c,u,x)):
                for z in range(5-max(b,d,v,y)):
                    l,m=grid[r+a][z+b],grid[r+c][z+d]
                    if not ((l in L and m in D)or(l in D and m in L)):continue
                    i,j=grid[r+u][z+v],grid[r+x][z+y]
                    if i==j or i not in out or j not in out:continue
                    pair=tuple(sorted((i,j)))
                    G.setdefault(pair,(n,tuple((r+i,z+j,k)for i,j,k in shape)))
    return H,G

def matrix(pairs):
    a=np.zeros((50,50),dtype=np.uint8)
    for i,j in pairs:a[i-1,j-1]=a[j-1,i-1]=1
    return a

def vector(labels):
    return np.array([x in labels for x in range(1,51)],dtype=np.uint8)

def groups(key):
    d=defaultdict(set)
    for x in sorted(U):d[key[x]].add(x)
    return list(d.values())
