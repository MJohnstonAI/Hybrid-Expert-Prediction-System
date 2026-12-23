"""HEPS Main synergy audit. No forecasting mode. Run after compiling census.cpp."""
import numpy as np
import csv, ctypes as ct, math, itertools, pathlib, sys
from collections import Counter
from functools import lru_cache
from itertools import combinations
root=pathlib.Path(__file__).resolve().parent
def read(p):
    with (root/p).open() as f:return list(csv.DictReader(f))
def write(p,records):
    with (root/p).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
N=math.comb(50,5)
def ptr(t):return np.ctypeslib.ndpointer(dtype=t,ndim=1,flags='C_CONTIGUOUS')
lib=ct.CDLL(str(root/'census.so'))
lib.census.argtypes=[ptr(np.int32),ct.c_uint64,ptr(np.uint64)]+[ptr(np.uint8)]*5
lib.census.restype=ct.c_int
lib.neighbourhood.argtypes=[ptr(np.float64)]*2
lib.neighbourhood.restype=None
def edges(hist):
    data=hist[:-2];anchor=set(hist[-2])|set(hist[-1]);n=len(data);out=set()
    def add(values):
        q=[v for v in values if v not in anchor]
        if len(q)==2 and q[0]!=q[1]:out.add(tuple(sorted(q)))
    for i in range(n-3):
        for slope in [-1,0,1]:
            for j in range(5):
                if 0<=j+3*slope<5:add([data[i+a][j+a*slope] for a in range(4)])
    for i in range(1,n-1):
        for j in range(1,4):
            for offset in [[(1,0),(-1,0),(0,1),(0,-1)],[(1,1),(-1,1),(1,-1),(-1,-1)]]:
                add([data[i][j]]+[data[i+a][j+b] for a,b in offset])
    return anchor,out
def census(hist):
    anchor,e=edges(hist) if len(hist)>=8 else (set(),set())
    adj=np.zeros(51,dtype=np.uint64)
    for a,b in e:adj[a]|=np.uint64(1<<b);adj[b]|=np.uint64(1<<a)
    feats=[np.empty(N,dtype=np.uint8) for _ in range(5)]
    assert lib.census(np.array(hist[-1],np.int32),sum(1<<z for z in anchor),adj,*feats)==N
    return feats,anchor,e
def rank(x):
    # zero-based lexicographic index
    return N-1-sum(math.comb(50-v,5-j) for j,v in enumerate(x))
def rate(c,ex):return (c-ex)/(c+ex+2.)
def assoc(b):
    """For a 2x2 positive table b, increase diagonal by z, decrease off-diagonal by z.
    q00*q11*b01*b10 = 2*q01*q10*b00*b11. Return within-cell multipliers."""
    out=np.ones_like(b)
    for i,row in enumerate(b):
        if min(row)<=0:continue
        a,c,d,e=row
        lo,hi=0.,min(c,d)
        for _ in range(64):
            z=(lo+hi)/2
            if (a+z)*(e+z)*c*d<2*(c-z)*(d-z)*a*e:lo=z
            else:hi=z
        w=row+lo*np.array([1,-1,-1,1])
        assert np.allclose(row.reshape(2,2).sum(0),w.reshape(2,2).sum(0),atol=1e-7,rtol=1e-11)
        assert np.allclose(row.reshape(2,2).sum(1),w.reshape(2,2).sum(1),atol=1e-7,rtol=1e-11)
        out[i]=w/row
        assert abs(out[i,0]*out[i,3]/out[i,1]/out[i,2]-2)<1e-9
    return out
def binmass(code,w=None):
    return np.bincount(code,weights=w,minlength=24).reshape(6,4).astype(float)
def normalizer(weights,n):
    den=weights.sum(1)
    return np.divide(n,den,out=np.ones(6),where=den>0)[:,None]
def make(score,r,g):
    """Q/U on cell (R,G,F) = multiplier times 1 or (1+score)."""
    code=(4*r+2*g+(score>0)).astype(np.uint8)
    u=binmass(code);s=1.+score
    w=binmass(code,s)
    n=u.sum(1)
    f=np.array([1.,1.,2.,2.])[None,:]
    P=normalizer(w,n)*np.ones((1,4))
    G=normalizer(u*f,n)*f
    B=normalizer(w*f,n)*f
    I=B*assoc(w*B)
    pure=assoc(u)
    maps={'P':P,'G':G,'B':B,'I':I,'Pure':pure,'RawG':np.tile(f,(6,1))*N/(u*f).sum()}
    for name,coef in maps.items():
        a=(w if name in ('P','B','I') else u)*coef
        assert min(coef.flat)>0 and abs(a.sum()/N-1)<1e-10
        if name!='RawG':assert np.allclose(a.sum(1),n,rtol=1e-10,atol=1e-7)
    return code,s,maps,u,w
def evaluation(group,idx):
    code,s,maps,u,w=group
    i=code[idx];p=s[idx]
    lr={name:float(coef.flat[i]*(p if name in ('P','B','I') else 1.)) for name,coef in maps.items()}
    lr['Blend']=(lr['G']+lr['P'])/2
    kl=np.sum(w*maps['I']*np.log(maps['I']/maps['B']))/N
    return lr,kl
def boardbound(x,law,date):
    y=np.ascontiguousarray(x/x.sum(),dtype=np.float64)
    sums=np.empty_like(y)
    lib.neighbourhood(y,sums)
    assert abs(sums.sum()-226)<1e-7 and sums.min()>-1e-12
    top=lambda z:np.partition(z,-20)[-20:].sum()
    return dict(date=date,law=law,states=int((x>0).sum()),best_single_4plus=sums.max(),upper20_4plus=min(1.,top(sums)),best20_five=top(y))
def run():
    src=read('Main.csv')
    rows=[tuple(int(z['s'+str(i)]) for i in range(1,6)) for z in src]
    assert len(rows)==58 and all(len(set(q))==5 and min(q)>0 and max(q)<=50 and sorted(q)==list(q) for q in rows)
    dates=[q['date'] for q in src];assert sorted(set(dates))==dates and dates[-1]=='2026-12-18'
    archive=(root/'archived_edges.txt').read_text().splitlines()
    masses=read('archived_counts.csv')
    count=[np.zeros(n)for n in [243,226,46]];ex=[a.copy() for a in count]
    rec=[];caps=[];attr=[];bins=[]
    for t in range(1,58):
        (h,v,d,r,k),anchor,e=census(rows[:t])
        codes=(h,v,d)
        mus=[np.bincount(j,minlength=len(a))/N for j,a in zip(codes,count)]
        assert all(abs(q.sum()-1)<1e-12 for q in mus)
        if t>=8:
            orig=archive[t-8].split()
            assert orig[0]==dates[t] and set(zip(map(int,orig[2::2]),map(int,orig[3::2])))==e
            assert np.array_equal(np.bincount(k,minlength=6),[int(masses[t-8]['c'+str(j)]) for j in range(6)])
            assert not ((k==5)&(r>0)).any()
            nr=np.bincount(r,minlength=6)
            assert nr.tolist()==[math.comb(len(anchor),i)*math.comb(50-len(anchor),5-i) for i in range(6)]
            H,V,D=[rate(a,b)[c] for a,b,c in zip(count,ex,codes)]
            P=(H+V+D)/3
            # All fitted residuals and all normalizers fixed from the prefix.
            a5=make(P,r,k==5);a2=make(P,r,k>=2)
            without={name:make(s,r,k==5) for name,s in [('noH',(V+D)/2),('noV',(H+D)/2),('noD',(H+V)/2)]}
            single=[np.divide(nr,np.bincount(r,weights=1+score,minlength=6)) for score in [H,V,D]]
            for key,pack in [('G5',a5),('G2',a2)]:
                _,_,c,u,w=pack
                for g in range(6):
                    for j in range(4):bins.append(dict(date=dates[t],rule=key,R=g,G=j//2,F=j%2,lines=int(u[g,j]),Bmass=w[g,j]*c['B'][g,j]/N,Imass=w[g,j]*c['I'][g,j]/N))
            if dates[t] in ('2026-11-20','2026-12-15'):
                code,s,c,u,w=a5
                caps.append(boardbound((k==5).astype(float),'Flat given G5',dates[t]))
                for nm in ['B','I']:caps.append(boardbound((k==5)*s*c[nm].ravel()[code],nm+' given G5',dates[t]))
        # Reveal only here. No new scores fitted to this observation.
        y=rows[t];idx=rank(y)
        if t>=8:
            info=dict(date=dates[t],edges=len(e),R=int(r[idx]),linked=int(k[idx]),G5states=int((k==5).sum()),F=int(P[idx]>0),HLR_resid=H[idx],VVD_resid=V[idx],LDSAD_resid=D[idx])
            rec0=dict(date=dates[t],U=0.)
            for key,pack in [('G5',a5),('G2',a2)]:
                lr,kl=evaluation(pack,idx);info[key+'_kl']=kl
                for name,val in lr.items():rec0['P' if name=='P' else key+'_'+name]=math.log(val)
            for nm,pack in without.items():
                lr,kl=evaluation(pack,idx)
                for name in ['P','B','I']:rec0[nm+'_'+name]=math.log(lr[name])
            for nm,score,norm in zip(['H','V','D'],[H,V,D],single):rec0[nm]=math.log((1+score[idx])*norm[r[idx]])
            rec.append(rec0);attr.append(info)
            del a5,a2,without
        for z,q,code,inc in zip(count,ex,codes,mus):
            z[code[idx]]+=1;q+=inc
    write('increments.csv',rec);write('exposure.csv',attr);write('bounds.csv',caps);write('cells.csv',bins)
if __name__=='__main__':run()
