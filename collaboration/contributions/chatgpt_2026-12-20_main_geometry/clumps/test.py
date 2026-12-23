"""Main only. Python 3.10+, numpy, scipy."""
import numpy as np, csv, math, json
from scipy.stats import binom
from pathlib import Path
root=Path(__file__).resolve().parent
def data():
    rows=list(csv.reader((root/'Main.csv').open()))[1:]
    assert [int(r[0]) for r in rows]==list(range(1,59))
    x=np.zeros((58,50),np.int8)
    for i,r in enumerate(rows):
        v=list(map(int,r[2:]))
        assert len(set(v))==5 and v==sorted(v) and min(v)>0 and max(v)<=50
        x[i,np.array(v)-1]=1
    return x,rows
def threshold():
    for n in range(1,500):
        k=int(binom.isf(.05,n,.5))+1
        a=float(binom.sf(k-1,n,.5));p=float(binom.sf(k-1,n,2/3))
        if a<=.05 and p>=.8:return n,k,a,p
N,K,alpha,theory=threshold()
def match(hist,t):
    m=len(hist)
    prev=hist[:,:t]
    anchor=prev[:,-3:].any(1)
    older=prev[:,:-3]
    marked=(older@anchor.astype(np.int8)[:,:,None])[:,:,0]>=2
    comp=(marked[:,None,:].astype(np.int8)@older)[:,0,:]>0
    group=prev.sum(1)*6+prev[:,-5:].sum(1)
    rank=np.argsort(np.random.default_rng(460000+t+1).permutation(50))
    order=np.argsort(((group*2+(~comp))*50+rank)+anchor*100000,axis=1)
    rr=np.arange(m)[:,None]
    g=group[rr,order]
    flag=comp[rr,order]&~anchor[rr,order]
    j=np.arange(50)[None,:]
    first=np.maximum.accumulate(np.where(np.diff(g,axis=1,prepend=-1)!=0,j,0),axis=1)
    end=np.minimum.accumulate(np.where(~flag,j,50)[:,::-1],axis=1)[:,::-1]
    ix=end+j-first
    other=order[rr,np.minimum(49,ix)]
    valid=flag&(ix<50)&(g==group[rr,other])&~anchor[rr,other]&~comp[rr,other]
    r,c=np.where(valid)
    return r,order[r,c],other[r,c]
def simulate(p,seed,m=3000):
    rng=np.random.default_rng(seed)
    h=np.zeros((m,58,50),np.int8)
    n=np.zeros(m,int);w=n.copy()
    for t in range(58):
        if t>=8:r,a,b=match(h,t)
        current=h[:,t]
        np.put_along_axis(current,np.argpartition(rng.random((m,50)),4,axis=1)[:,:5],1,axis=1)
        if t<8:continue
        split=current[r,a]!=current[r,b]
        ri=r[split];v=rng.random(len(ri))<p
        current[ri,a[split]]=v;current[ri,b[split]]=~v
        s=np.bincount(ri,minlength=m)
        pos=np.arange(len(ri))-(s.cumsum()-s)[ri]+n[ri]
        np.add.at(w,ri,v&(pos<N));n+=s
    assert (h.sum(2)==5).all()
    return dict(p=p,paths=m,complete=int(sum(n>=N)),reject=int(sum((n>=N)&(w>=K))),mean=float(n.mean()),q=np.quantile(n,[.025,.5,.975]).tolist())
def gate():
    f=simulate(.5,20801);g=simulate(2/3,20802)
    result=dict(n=N,k=K,alpha=alpha,theory=theory,null=f,alternative=g,passed=bool(g['reject']>=.8*g['paths'] and f['reject']<=.065*f['paths']))
    (root/'gate.json').write_text(json.dumps(result,indent=2));print(result)
if __name__=='__main__':gate()
