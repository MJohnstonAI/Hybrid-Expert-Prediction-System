"""Construct full-support pre-reveal fields and verify their constraints."""
import csv, ctypes as ct
from pathlib import Path
from math import comb,log
from itertools import product
import numpy as np
from fields import prefix_fields,Mixture
from features import partners,edges,groups,matrix,vector

ROOT=Path(__file__).resolve().parent
N=comb(50,5)
L=ct.CDLL(str(ROOT/'laws.so'))
ptr=ct.c_void_p
L.generate.argtypes=[ptr,ct.c_int]+[ptr]*18
L.generate.restype=None
L.enumerate_lines.argtypes=[ptr]
L.balance.argtypes=[ptr]*4+[ct.c_double,ptr,ptr]
L.margins.argtypes=[ptr]*3
L.margins.restype=None
def args(*arr):
    assert all(x.flags.c_contiguous for x in arr)
    return [x.ctypes.data_as(ptr)for x in arr]
LINES=np.empty((N,5),np.uint8)
assert L.enumerate_lines(*args(LINES))==N
CELL=np.arange(726)
K,H,G=CELL//121,CELL%121//11,CELL%11
AB=np.array(list(product((-1,0,1),repeat=2)))
TILT=1.5**(AB[:,0,None]*H+AB[:,1,None]*G)
SIGNS=(1.5,1/1.5)
def load():
    with (ROOT/'main.csv').open()as f:rows=list(csv.reader(f))[1:]
    dates=[r[0] for r in rows]
    hist=[tuple(map(int,r[1:]))for r in rows]
    assert len(hist)==59 and dates==sorted(set(dates)) and dates[0]=='2026-06-02'
    assert dates[36+8]=='2026-11-03' and dates[-1]=='2026-12-22'
    assert all(len(set(r))==5 and r==tuple(sorted(r)) and 1<=r[0]<=r[-1]<=50 for r in hist)
    return dates,hist

def states(hist):
    return prefix_fields([dict(main_numbers=r)for r in hist],with_recency_update=True)

def save(name,data):
    with (ROOT/name).open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(data)

def dist(logs):
    values=np.exp(logs-max(logs))
    return values/sum(values)

def ratios(key,flag):
    idx=np.zeros(50,np.uint8)
    factors=np.ones((50,5,2))
    for b,block in enumerate(groups(key)):
        n,m=len(block),len(block&flag)
        for x in block:idx[x-1]=b
        for j,odds in enumerate(SIGNS):
            last=1.
            for k in range(1,min(5,n)+1):
                now=sum(comb(m,h)*comb(n-m,k-h)*odds**h for h in range(min(k,m)+1))/comb(n,k)
                for x in block:
                    factors[x-1,k-1,j]=(odds if x in flag else 1)*last/now
                last=now
    return idx,factors

def conditional_lr(key,flag,y):
    # Independent direct check for a realized line. Constant blocks have ratio one.
    r=np.ones(2)
    for b in groups(key):
        n,m,h=len(b),len(b&flag),len(b&y)
        if not h or m in (0,n):continue
        for j,odds in enumerate(SIGNS):
            norm=sum(comb(m,k)*comb(n-m,h-k)*odds**k for k in range(min(h,m)+1))/comb(n,h)
            r[j]*=odds**len(b&y&flag)/norm
    return r

def flatten(m,u=1):
    if isinstance(m,Mixture):
        for model,w in zip(m.models,m.weights):
            yield from flatten(model,u*w)
    else:yield m.weights,u/m.z

def marginal(p):
    a=np.zeros(50)
    L.margins(*args(LINES,p,a))
    return a

def cellmass(cell,p):
    return np.bincount(cell,weights=p,minlength=726)

def balanced(cell,inter,C):
    qs=[]
    err1=err2=0.
    m=marginal(C)
    total=cellmass(cell,C)
    iterations=[]
    for factor in SIGNS:
        q=np.empty(N)
        pars=np.zeros(51)
        n=L.balance(*args(LINES,cell,inter,C),factor,*args(q,pars))
        assert n>0, 'marginal matching failed'
        iterations.append(n)
        err1=max(err1,float(max(abs(marginal(q)-m))))
        err2=max(err2,float(max(abs(cellmass(cell,q)-total))))
        qs.append(q)
    assert err1<1e-8 and err2<1e-8
    return qs,dict(iterations=max(iterations),marginal_error=err1,cell_error=err2)

def freeze(hist,f,pr,lp,lc):
    key,P,keyA,A,out,witness=partners(hist,f,pr)
    historical,graph=edges(hist,out)
    base=Mixture([f[k]for k in ('recency_update','hard','recent5')],[.35,.35,.30])
    a,z=zip(*flatten(base))
    wt=np.array(a,dtype=float)
    coef=np.array(z,dtype=float)
    B,p,plus,minus=np.empty((4,N))
    cell=np.empty(N,np.uint16)
    inter,flaghits=np.empty((2,N),np.uint8)
    L.generate(*args(LINES),len(coef),*args(wt,coef,*ratios(key,P),dist(lp),
            *ratios(keyA,A),vector(out),matrix(historical),matrix(graph),B,p,plus,minus,
            cell,inter,flaghits,vector(A)))
    # Normalize h and g laws inside k. Impossible k have no effect.
    pc=cellmass(cell,p)
    pk=pc.reshape(6,121).sum(axis=1)
    norm=(TILT*pc).reshape(9,6,121).sum(axis=2)
    rat=TILT*np.divide(pk,norm,out=np.ones_like(norm),where=norm>0)[:,K]
    assert max(abs(rat@pc-1))<1e-9
    C=p*(dist(lc)@rat)[cell]
    qb,diagnostics=balanced(cell,inter,C)
    laws=((p,plus,minus),(C,*qb))
    for law in (B,*laws[0],*laws[1]):
        assert minmax(law)
    return dict(base=B,laws=laws,pc=pc,rat=rat,cell=cell,inter=inter,flaghits=flaghits,
                key=key,P=P,keyA=keyA,A=A,out=out,witness=witness,historical=historical,graph=graph,
                diagnostics=diagnostics)

def minmax(p):
    return np.min(p)>0 and abs(p.sum()-1)<1e-9

def position(r):
    # Number of earlier lexicographic five-sets.
    i=0
    prev=0
    for j,v in enumerate(r):
        i+=comb(50-prev,5-j)-comb(51-v,5-j)
        prev=v
    assert tuple(LINES[i]+1)==tuple(r)
    return i
