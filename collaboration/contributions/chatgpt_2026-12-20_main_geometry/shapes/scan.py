import numpy as np, math, csv, itertools, json, pathlib, collections
from itertools import combinations
base=pathlib.Path(__file__).resolve().parent
src=list(csv.reader((base/'Main.csv').open()))[1:]
dates=[r[0] for r in src];rows=[tuple(map(int,r[1:6])) for r in src];pb=[int(r[6]) for r in src]
assert len(rows)==58 and all(sorted(set(r))==list(r) and len(r)==5 and 1<=min(r)<=max(r)<=50 for r in rows)
assert all(1<=i<=16 for i in pb)
families=['Frame','Vertical','Diagonal','Star']
N=math.comb(50,5)
def windows(m):
 for i in range(m-3):
    for dc in [0,1,-1]:
        for j in range(5):
            if 0<=j+3*dc<5:
                yield (1 if dc==0 else 2),tuple((i+k,j+k*dc) for k in range(4))
 for i in range(1,m-1):
    for j in range(1,4):
        for offsets in (((0,1),(0,-1),(1,0),(-1,0)),((1,1),(-1,-1),(-1,1),(1,-1))):
            yield 3,((i,j),)+tuple((i+a,j+b) for a,b in offsets)
def flags(hist):
 out=[collections.defaultdict(list) for _ in range(4)]
 lit=set(hist[-2])|set(hist[-1])
 for f,ix in windows(len(hist)-2):
    a=[hist[i][j] for i,j in ix]
    missing=tuple(sorted(v for v in a if v not in lit))
    if len(missing)!=2 or missing[0]==missing[1]:continue
    out[f][missing].append(ix)
    if f==1 and a[0]==a[3] and a[0] in lit:out[0][missing].append(ix)
 return out
def mass(edges):
    # count complement as 5-cliques in a graph with forbidden pairs removed
    G=[(1<<50)-(1<<(i+1)) for i in range(50)]
    for i,j in edges:G[i-1]&=~(1<<(j-1))
    count=0
    for i in range(46):
        A=G[i]
        while A:
            j=(A&-A).bit_length()-1;A&=A-1;B=A&G[j]
            while B:
                k=(B&-B).bit_length()-1;B&=B-1;D=B&G[k]
                while D:
                    l=(D&-D).bit_length()-1;D&=D-1;count+=(D&G[l]).bit_count()
    return N-count
def write(name,records):
 with (base/name).open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
def run():
 assert mass([])==0 and mass([(7,12)])==math.comb(48,3)
 table=[];frames=[]
 for t in range(8,58):
    pred=flags(rows[:t])
    for k,g in enumerate(pred):
        nm=mass(g) if g else 0
        q=nm/N
        y=set(rows[t]);hits=sum(a in y and b in y for a,b in g)
        gain=int(hits>0)*math.log(2)-math.log1p(q)
        table.append(dict(date=dates[t],rule=families[k],shapes=sum(map(len,g.values())),pairs=len(g),covered_states=nm,q=q,completed_pairs=hits,hit=int(hits>0),gain=gain))
        if k==0:
            for (a,b),locations in sorted(g.items()):
                for ix in locations:
                    i,j=ix[0];frames.append(dict(target=dates[t],start=dates[i],slot=j+1,outer=rows[i][j],inner1=rows[i+1][j],inner2=rows[i+2][j],hit=int(a in y and b in y)))
 write('replay.csv',table);write('frames.csv',frames)
 for f in families:
    g=[r for r in table if r['rule']==f]
    print(f,dict(active=sum(bool(r['pairs']) for r in g),pairs=sum(r['pairs'] for r in g),shapes=sum(r['shapes'] for r in g),hits=sum(r['hit'] for r in g),exp=sum(r['q'] for r in g),gain=sum(r['gain'] for r in g)))
    print('15 Dec',g[-2])
    print('without',sum(r['hit'] for r in g[:-2]+g[-1:]),sum(r['q'] for r in g[:-2]+g[-1:]),sum(r['gain'] for r in g[:-2]+g[-1:]))
 print('frames',frames[-12:])
 a=set(pb[-3:])
 print('PB',pb[-3:],'equal',sum(i==j for i,j in zip(pb,pb[1:])),'adj',sum(abs(i-j)==1 for i,j in zip(pb,pb[1:])))
 print([(dates[i],dates[i+1],pb[i],pb[i+1])for i in range(54)if pb[i] in a and pb[i+1] in a])
if __name__=='__main__':run()
