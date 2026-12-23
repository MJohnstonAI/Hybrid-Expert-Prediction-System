"""Python 3.10+, NumPy. Enumerate masks in batches of one target. No slate selection."""
import csv, math
from itertools import combinations
from pathlib import Path
import numpy as np
from statistics import mean
root=Path(__file__).resolve().parent
N=math.comb(50,5)
pairs=list(combinations(range(5),2))
def success(m,h):
    if m<20: return None
    return (math.comb(m,20)-math.comb(m-h,20))/math.comb(m,20)
def scores(draws):
    digits=(draws%10).sum(axis=1)
    return (np.abs(np.diff(digits))>=11)&(np.abs(np.diff(digits))<=13)
def encode(x,base):
    z=x[:,0].astype('int32')
    for i in range(1,5):z=z*base+x[:,i]
    return z
def near(w):
    a=[w.tolist()]
    for i in range(5):
        for x in set(range(1,51))-set(w.tolist()):
            b=w.tolist();b[i]=x;a.append(sorted(b))
    assert len(set(map(tuple,a)))==226
    return np.array(a,dtype='int16')
def condense(data,end):
    for key in ['All','LDSAD','HLR','VVD','Pair']:
        g=[r for r in data if r['screen']==key and r['date']<=end]
        if any(r['M']<20 for r in g):
            print(key,len(g),'under 20:',sum(r['M']<20 for r in g),'mean fraction',mean(r['M']/N for r in g),'exact',sum(r['exact'] for r in g),'reachable',sum(r['h']>0 for r in g),'no full-period matched estimate');continue
        print(key,len(g),'mean fraction %.7f'%mean(r['M']/N for r in g),'exact',sum(r['exact'] for r in g),'reachable',sum(r['h']>0 for r in g),'avg h %.3f'%mean(r['h'] for r in g),'4+ %.9f'%mean(r['P4plus'] for r in g),'5 %.10f'%mean(r['P5'] for r in g),'mean delta nats',mean(r['delta'] for r in g) if key=='LDSAD' else '-')
def run():
    with (root/'Main.csv').open() as f:src=list(csv.DictReader(f))
    draws=np.array([[int(x['n'+str(k)]) for k in range(1,6)] for x in src],dtype='int16')
    dates=[x['date'] for x in src]
    assert sorted(set(dates))==dates and len(dates)==58 and dates[26]=='2026-09-01'
    assert np.all(np.diff(draws,axis=1)>0) and draws.min()>=1 and draws.max()<=50
    assert scores(draws[:27]).sum()==11
    all5=np.fromiter((i for a in combinations(range(1,51),5) for i in a),dtype=np.int16,count=N*5).reshape(N,5)
    lines=encode(all5,51)
    assert np.all(np.diff(lines)>0)
    lastdigits=(all5%10).sum(axis=1)
    data=[]
    for t in range(27,len(src)):
        prefix=draws[:t]
        prev=prefix[-1]
        move=np.diff(prefix,axis=0)
        match=np.zeros((51,51),dtype=bool)
        for i,j in pairs:match[prefix[:,i],prefix[:,j]]=True
        anypair=np.zeros(N,dtype=bool)
        for i,j in pairs:anypair|=match[all5[:,i],all5[:,j]]
        d=all5-prev
        sld=np.abs(lastdigits-int((prev%10).sum()))
        signs=np.zeros(243,dtype=bool)
        signs[encode(np.sign(move)+1,3)]=True
        masks={'All':np.ones(N,dtype=bool),'LDSAD':(sld>=11)&(sld<=13),'HLR':signs[encode(np.sign(d)+1,3)],'VVD':np.isin(encode(np.abs(d),50),encode(np.abs(move),50),kind='sort'),'Pair':anypair}
        # Target first used for scoring. Evaluate every legal board within one swap.
        w=draws[t]
        close=near(w)
        ids=np.searchsorted(lines,encode(close,51))
        assert np.array_equal(all5[ids],close)
        for key,v in masks.items():
            M=int(v.sum());h=int(v[ids].sum());exact=int(v[ids[0]])
            if key=='LDSAD':
                p=(11/26)/M if exact else (15/26)/(N-M)
                delta=-math.log(p*N)
                assert 0<M<N
            else:delta=''
            data.append(dict(date=dates[t],prior=dates[t-1],screen=key,M=M,h=h,exact=exact,P4plus=success(M,h),P5=success(M,exact),delta=delta))
    with (root/'detail.csv').open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(data[0]));out.writeheader();out.writerows(data)
    print('Discovery LDSAD 11/26')
    for end in dates[-2:]:
        print('Through',end);condense(data,end)
if __name__=='__main__':run()
