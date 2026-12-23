"""Full law on five-sets by conditional reweighting inside exchangeable groups."""
from collections import Counter, defaultdict
from datetime import date
from itertools import product
import hashlib, math
import numpy as np
from fields import prefix_fields, basket, NUMBERS
from geometry import flags
from bench import TOTAL, ARMS, load, save

CODES=('G','P','W','GP','GW','PW','GPW')
MAIN=list(product((-1,0,1),repeat=3))
COEF=np.array([a+(0,)*4 for a in MAIN]+
              [a+tuple(s*int(i==j) for i in range(4))
               for a in MAIN for j in range(4) for s in (-1,1)])
GROUPS={'additive':np.arange(27),'interaction':np.arange(27,len(COEF))}
for j,n in enumerate(CODES):
    sel=COEF[:,j]!=0
    if j<3:sel&=(np.abs(COEF).sum(axis=1)==1)
    GROUPS[n]=np.flatnonzero(sel)

def features(past,dt,f,priority):
    hist=[tuple(r['main_numbers'])for r in past]
    geo,old=flags(hist)
    last=set(hist[-1])
    linked={x for row in hist[:-1]for x in row if (set(row)&last)-{x}}
    same=date.fromisoformat(dt).weekday()
    weekdays=Counter(v for r in past if date.fromisoformat(r['draw_date']).weekday()==same
                     for v in r['main_numbers'])
    freq=Counter(v for row in hist for v in row)
    rec=Counter(v for row in hist[-5:]for v in row)
    core=set(basket(f['incumbent'].marginals,priority))
    blocks=defaultdict(list)
    X=[]
    for n in NUMBERS:
        blocks[freq[n],rec[n],int(n in core)].append(n-1)
        g,p,w=(1 if x else -1 for x in (n in geo,n in linked,2*weekdays[n]>freq[n]))
        X.append([g,p,w,g*p,g*w,p*w,g*p*w])
    return np.array(X),list(blocks.values()),old

def normalizers(weights,blocks):
    result=[]
    for b in blocks:
        m=min(len(b),5)
        z=np.zeros((len(weights),m+1))
        z[:,0]=1
        for i in b:
            z[:,1:]+=z[:,:-1]*weights[:,i,None]
        z/=np.array([math.comb(len(b),k)for k in range(m+1)])
        result.append(np.log(z))
    return result

def freeze(past,dt,f,priority,logs):
    X,blocks,old=features(past,dt,f,priority)
    logw=(math.log(1.5)/2)*(COEF@X.T)
    z=normalizers(np.exp(logw),blocks)
    q={}
    for name,ids in GROUPS.items():
        w=np.exp(logs[ids]-logs[ids].max())
        q[name]=w/w.sum()
    for b in blocks:
        for k in ARMS:
            assert np.ptp(np.asarray(f[k].marginals)[b])<1e-12
    digest=hashlib.sha256(repr((past,dt,blocks,X.tolist(),logs.round(12).tolist())).encode()).hexdigest()
    return X,blocks,old,logw,z,q,digest

def reveal(state,line):
    X,blocks,old,logw,z,q,digest=state
    y={n-1 for n in line}
    gains=logw[:,sorted(y)].sum(axis=1)
    for b,normal in zip(blocks,z):
        gains-=normal[:,len(y.intersection(b))]
    scores={k:math.log(float(q[k]@np.exp(gains[ids]))) for k,ids in GROUPS.items()}
    return gains,scores

def run():
    h=load()
    logs=np.zeros(len(COEF))
    daily=[]
    for t,(f,pr,_) in enumerate(prefix_fields(h,with_recency_update=True),5):
        if t<8:continue
        if t==len(h):break
        dt=h[t]['draw_date']
        state=freeze(h[:t],dt,f,pr,logs)
        X,blocks,old,_,_,_,digest=state
        line=h[t]['main_numbers']
        gains,scores=reveal(state,line)
        ratio={k:f[k].probability(line)*TOTAL for k in ('uniform','frequency','incumbent','hard','recency_update','recent5')}
        ref=sum(w*ratio[k]for w,k in zip((.35,.35,.30),ARMS))
        base=math.log(ref)
        row=dict(date=dt,**{k:math.log(v)for k,v in ratio.items()},reference=base,
                 **{k:base+s for k,s in scores.items()})
        row.update(vs_B=scores['interaction'],vs_add=scores['interaction']-scores['additive'])
        for j,k in enumerate(CODES[:3]):
            selected=set(np.flatnonzero(X[:,j]>0)+1)
            row[k+'_flags']=len(selected)
            row[k+'_hits']=len(selected.intersection(line))
        row['G_original']=len(old)
        row['G_original_hits']=len(set(line)&old)
        row['rule_hash']=digest
        daily.append(row)
        logs+=gains
    for k,ids in GROUPS.items():
        assert abs(math.log(np.exp(logs[ids]).mean())-sum(r[k]-r['reference']for r in daily))<1e-9
    save('scores.csv',daily)

if __name__=='__main__':
    run()
