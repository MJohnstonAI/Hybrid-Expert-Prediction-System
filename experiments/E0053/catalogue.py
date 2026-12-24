"""Exhaustive four-cell two-colour shapes in a three-by-three stencil."""
from itertools import combinations,product
from collections import defaultdict
from pathlib import Path
BASE=Path(__file__).resolve().parent
def move(cells):
    x=min(i for i,j,k in cells);y=min(j for i,j,k in cells)
    return tuple(sorted((i-x,j-y,k)for i,j,k in cells))
def orbit(sh):
    allsh=set()
    for u,v in product((-1,1),repeat=2):
        allsh.add(move([(u*i,v*j,k)for i,j,k in sh]))
        allsh.add(move([(v*j,u*i,k)for i,j,k in sh]))
    return allsh
def connected(s):
    a=set(s[:1])
    while True:
        b={p for p in s if any(max(abs(p[0]-i),abs(p[1]-j))<=1 for i,j in a)}
        if b==a:return len(a)==4
        a=b
def library():
    ids=set()
    for s in combinations(list(product(range(3),repeat=2)),4):
        if connected(s):
            for anchor in combinations(s,2):
                ids.add(min(orbit([(i,j,int((i,j)in anchor))for i,j in s])))
    return [sorted(orbit(k)) for k in sorted(ids)]
def tag(index):return f'M{index+1:02d}'
def diamond():
    form=min(orbit([(0,1,1),(1,2,1),(2,1,0),(1,0,0)]))
    return [s[0]for s in library()].index(form)
def offsets(st):
    return [3*i+j for i,j,k in st if k]+[3*i+j for i,j,k in st if not k]
if __name__=='__main__':
    shapes=library()
    print(len(shapes),sum(map(len,shapes)),tag(diamond()))
    assert len(shapes)==52 and sum(map(len,shapes))==348
    (BASE/'offsets.txt').write_text(''.join(' '.join(map(str,[i]+offsets(s)))+'\n'for i,S in enumerate(shapes)for s in S))
