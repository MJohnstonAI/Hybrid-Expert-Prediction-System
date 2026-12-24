"""E0053. Freeze exact subset distributions, then score the revealed result."""
import ctypes as ct
import csv, hashlib
from pathlib import Path
from math import comb,log
import numpy as np
from fields import prefix_fields
from features import partners,edges,groups
ROOT=Path(__file__).resolve().parent
N=comb(50,5)
SIGNS=(1.5,1/1.5)
fn=ct.CDLL(str(ROOT/'partition.so')).partition_sets
fn.argtypes=[ct.c_void_p,ct.c_uint64,ct.c_uint64]+[ct.c_void_p]*11
fn.restype=ct.c_int

def read(file):
    with open(ROOT/file)as f:return list(csv.DictReader(f))

def save(file,rows):
    with open(ROOT/file,'w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def load():
    rows=read('main.csv')
    dates=[r['date']for r in rows]
    h=[tuple(int(r['n'+str(i)])for i in range(1,6))for r in rows]
    assert len(h)==59 and dates==sorted(set(dates)) and dates[44]=='2026-11-03'
    assert all(tuple(sorted(set(r)))==r and 1<=min(r)<=max(r)<=50 for r in h)
    return dates,h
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

def mask(values):
    return sum(1<<(v-1)for v in values)

def rank(line):
    return N-1-sum(comb(50-v,5-i)for i,v in enumerate(line))

def all_sets(last,out,flags,pairs,f,key,P):
    prior=np.array(last,dtype=np.int32)
    adj=np.zeros(50,np.uint64)
    for x,y in pairs:
        adj[x-1]|=np.uint64(1<<(y-1))
        adj[y-1]|=np.uint64(1<<(x-1))
    c=[f['frequency'],f['recent5'],f['hard'].models[1],f['recency_update'].models[1]]
    wt=np.asarray([m.weights for m in c],dtype=float)
    coef=np.array([1./m.z for m in c])
    ids,fac=ratios(key,P)
    mass=np.empty((6,N))
    trans=np.empty((4,N),np.uint8)
    indices=np.empty((2,N),np.int32)
    keys=np.empty((2,N),np.uint64)
    sizes=np.empty((2,N),np.uint8)
    lengths=np.empty(2,np.int32)
    fields=(adj,wt,coef,ids,fac,mass,trans,indices,keys,sizes,lengths)
    assert all(x.flags.c_contiguous for x in fields)
    assert fn(prior.ctypes.data,(1<<50)-1-mask(out),mask(flags),*(x.ctypes.data for x in fields))==N
    return mass,trans,[(indices[j],keys[j,:l],sizes[j,:l])for j,l in enumerate(lengths)]

def movement(hist,counts,expected,tx):
    raw=np.ones(N)
    mus=[]
    for code,c,e in zip(tx[:3],counts,expected):
        mus.append(np.bincount(code,minlength=len(c))/N)
        raw+=((c-e)/(c+e+2))[code]/3
    rep=tx[3]
    scales=np.bincount(rep)/np.maximum(np.bincount(rep,weights=raw),1e-35)
    return raw*scales[rep]/N,mus

def warmup(hist,counts,expected):
    # Census of initial transitions before target 9. No model score recorded.
    for t in range(1,8):
        _,tx,_=all_sets(hist[t-1],set(range(1,51)),set(),set(),warmfields(),
                        {x:(0,)for x in range(1,51)},set())
        ix=rank(hist[t])
        for c,e,a in zip(counts,expected,tx[:3]):
            e+=np.bincount(a,minlength=len(c))/N
            c[a[ix]]+=1

def warmfields():
    from fields import SubsetModel,Mixture
    m=SubsetModel([1.]*50)
    w=Mixture([m,m],[.5,.5])
    return dict(frequency=m,recent5=m,hard=w,recency_update=w)

def half(priority):
    n=len(priority)
    if not n:return np.zeros(0)
    k=(n+1)//2
    scores=np.array([round(float(v),12)for v in priority])
    cut=np.sort(scores)[-k]
    above=scores>cut
    tie=scores==cut
    return above.astype(float)+(k-above.sum())/tie.sum()*tie

def project(part,options,models):
    idx,keys,sizes=part
    u=np.bincount(idx)/N
    uk=np.bincount(sizes,weights=u)
    probs={}
    for name,p in models.items():
        v=np.bincount(idx,weights=p)
        den=np.bincount(sizes,weights=v)
        q=v*uk[sizes]/den[sizes]
        assert np.all(v>0) and abs(v.sum()-1)<1e-9
        assert np.max(abs(np.bincount(sizes,weights=q)-uk))<1e-10
        probs[name]=[np.log(q/u),np.sum(q*np.log(q/u)),v]
    # Marginal event masses come from the complete source law, prior to reveal.
    priority={name:[]for name in models}
    for item in options:
        matched=(keys&item)==item
        for name in models:priority[name].append(probs[name][2][matched].sum())
    for name in models:probs[name][2]=half(priority[name])
    return probs

def freeze(past,f,pr,counts,expected,logs):
    key,P,_,A,out,_=partners(past,f,pr)
    H,G=edges(past,out)
    pairs=H&set(G)
    mass,tx,parts=all_sets(past[-1],out,A,pairs,f,key,P)
    freq,recent,hard,tilt,up,down=mass
    c=f['incumbent'].weights
    base=c[0]/N+c[1]*freq+c[2]*recent
    e39=.5*(base+hard)
    w=f['recency_update'].weights
    adaptive=w[0]*recent+w[1]*tilt
    ref=.35*adaptive+.35*e39+.30*recent
    q=np.exp(logs-max(logs));q/=sum(q)
    p=ref*(q[0]*up+q[1]*down)
    trans,mus=movement(past,counts,expected,tx)
    models=dict(mix=.5*(ref+trans),blend=ref,movement=trans,adaptive=adaptive,
                hard=e39,recent5=recent,incumbent=base,frequency=freq,partner=p)
    options=[sorted(mask([x])for x in A),sorted(mask(e) for e in pairs)]
    frozen=[];seal=hashlib.sha256()
    for part,opts in zip(parts,options):
        proj=project(part,opts,models)
        seal.update(part[1].tobytes())
        seal.update(str(opts).encode())
        for lr,kl,seats in proj.values():
            seal.update(lr.tobytes());seal.update(seats.tobytes())
        frozen.append((opts,part[0],part[1],proj))
    return frozen,models,seal.hexdigest(),tx,mus,key,P

def run():
    dates,h=load()
    counts=[np.zeros(n)for n in (243,226,46)]
    expected=[c.copy()for c in counts]
    warmup(h,counts,expected)
    rows=[];source=[];logs=np.zeros(2)
    for t,(f,pr,_) in enumerate(prefix_fields([{'main_numbers':r}for r in h],with_recency_update=True),5):
        if t<8:continue
        if t==len(h):break
        frozen,models,seal,tx,mus,key,P=freeze(h[:t],f,pr,counts,expected,logs)
        # Target is read only after the subset laws and ranks are fixed.
        y=h[t];ix=rank(y);win=mask(y)
        source.append(dict(date=dates[t],**{k:log(p[ix]*N) for k,p in models.items()},sha256=seal))
        for typ,(opts,idx,keys,proj) in zip(('single','pair'),frozen):
            hit=np.array([int((o&win)==o)for o in opts],dtype=float)
            code=int(keys[idx[ix]])
            assert all(((o&code)==o)==bool(z) for o,z in zip(opts,hit))
            n=len(opts);k=(n+1)//2
            for name,(lr,kl,seats)in proj.items():
                assert abs(k-seats.sum())<1e-9
                keep=float(hit@seats)
                rand=float(k*hit.sum()/n)if n else 0.
                rows.append(dict(date=dates[t],pool=typ,source=name,proposed=n,hits=int(hit.sum()),
                     seats=k,kept=keep,lost=hit.sum()-keep,random=rand,net=keep-rand,
                     log_gain=float(lr[idx[ix]]),KL=float(kl)))
        logs+=np.log(conditional_lr(key,P,set(y)))
        for c,e,a,mu in zip(counts,expected,tx[:3],mus):
            c[a[ix]]+=1;e+=mu
        del frozen,models,tx
        if t%10==8:print(t,flush=True)
    save('daily.csv',rows)
    save('source.csv',source)
    summarize(rows)

def summarize(rows):
    summary=[]
    for typ in ('single','pair'):
        for name in dict.fromkeys(r['source'] for r in rows):
            a=[r for r in rows if r['pool']==typ and r['source']==name]
            assert len(a)==51
            for period,b in [('all',a),('earlier',a[:36]),('recent',a[36:])]:
                total={k:sum(x[k]for x in b)for k in ('proposed','hits','seats','kept','lost','random','net','log_gain','KL')}
                gains=[x['log_gain'] for x in b]
                summary.append(dict(pool=typ,source=name,period=period,dates=len(b),**total,
                    wins=sum(x>1e-10 for x in gains),losses=sum(x< -1e-10 for x in gains),
                    worst_leave_one=sum(gains)-max(gains),best_leave_one=sum(gains)-min(gains)))
    save('summary.csv',summary)
if __name__=='__main__':run()
