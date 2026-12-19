"""Planning tables. Hypothetical fresh targets, one-sided 5%, 80% power."""
import numpy as np, math, itertools, collections
from scipy.stats import binom,norm,nbinom
from scipy.special import rel_entr,softmax
from scipy.optimize import brentq
from scipy.signal import fftconvolve
from reconcile import N,save,rows
C=math.comb;L=math.log(2);h=np.arange(6)
H=[58,100,250,500,1000,2500]
def kl(p,q):return float(rel_entr(p,q).sum()/L)
def binary(p,q):return kl([p,1-p],[q,1-q])
def law(k):return np.array([C(k,i)*C(50-k,5-i)/N for i in range(6)])
def event(n,q,a):
    k=int(binom.isf(a,n,q))+1
    if k>n:return (None,0,None)
    return k,binom.sf(k-1,n,q),brentq(lambda p:binom.sf(k-1,n,p)-.8,q,1)
def power_law(q,n):
    a=np.ones(1)
    while n:
        if n%2:a=fftconvolve(a,q)
        q=fftconvolve(q,q);n//=2
    a=np.maximum(a,0);return a/a.sum()
def critical(q,a):
    tails=np.cumsum(q[::-1])[::-1]
    i=np.flatnonzero(tails<=a)[0]
    return i,tails[i]
def tilt(q,b):return softmax(np.log(q)+b*h)
def need(q,p):
    if p<=q:return None
    # Earliest n for each possible rejection count k. Power increases with n
    # at fixed k, as does the size, so a failed size check discards that k.
    for k in range(1,100001):
        n=k+int(nbinom.ppf(.8,k,p))
        if binom.sf(k-1,n,q)<=.05:
            assert binom.sf(k-1,n,p)>=.8 and binom.sf(k-1,n-1,p)<.8
            return n
    raise ValueError("increase the search range")
def tables():
    events={'one_label':.1,'pair':C(5,2)/C(50,2),'triple':C(5,3)/C(50,3)}
    info=[];joint=[]
    for k in (7,10,13,14,20):
        q=law(k)
        events[f'K{k}_4plus']=q[4:].sum();events[f'K{k}_5']=q[5]
    events.update(boards20_4plus=4520/N,boards20_5=20/N)
    for name,q in list(events.items())[3:]:
        for what,p in [('x2',2*q),('x5',5*q),('plus_0.1pp',q+.001),('plus_1pp',q+.01),('reach_1pct',.01),('reach_5pct',.05)]:
            if q<p<1:
                d=binary(p,q)
                info.append(dict(event=name,q=q,goal=what,p=p,bits=d,bits58=d*58,expected_log20_draws=math.log2(20)/d))
    for k in [7,10,13,14,20]:
        g=law(k);q=np.array([sum(g[:4]),g[4],g[5]])
        for r,s in [(2,2),(2,5),(5,5)]:
            u,v=r*sum(q[1:]),s*q[2];p=[1-u,u-v,v]
            joint.append(dict(K=k,multiple4=r,multiple5=s,p4plus=u,p5=v,bits=kl(p,q)))
    save('information.csv',info);save('simultaneous.csv',joint)
    tests=[];means=[];ll=[]
    for n in H:
        for m in [1,10,50]:
            a=.05/m
            for name,q in events.items():
                k,size,p=event(n,q,a)
                tests.append(dict(n=n,tests=m,event=name,null=q,critical=k,size=size,p80=p,delta=p-q if p else None,ratio=p/q if p else None,bits=binary(p,q) if p else None))
            z=norm.isf(a)+norm.ppf(.8);d=z*z/(2*n)
            ll.append(dict(n=n,tests=m,approx_nats=d,approx_bits=d/L,standardized=z/np.sqrt(n),optimistic_edf_at_edge=2*n*d,necessary_bits=binary(.8,a)/n))
            for K in [13,14,5]:
                q=law(K);pm=power_law(q,n);k,size=critical(pm,a)
                b=brentq(lambda b:power_law(tilt(q,b),n)[k:].sum()-.8,0,3)
                v=tilt(q,b)
                means.append(dict(n=n,tests=m,K=K,baseline=K/10,critical=k,size=size,mean80=v@h,delta=v@h-K/10,log_odds=b,bits=kl(v,q)))
    save('events.csv',tests);save('retention.csv',means);save('logscore.csv',ll)
    targets=[('one_label',.12),('one_label',.15),('pair',2*events['pair']),('triple',2*events['triple'])]
    targets+=[(k,events[k]*2) for k in list(events)[3:] if k.startswith(('K13','K14','boards'))]
    targets+=[('boards20_4plus',.01),('boards20_5',.001)]
    save('horizons.csv',[dict(event=k,null=events[k],alternative=p,first_n=need(events[k],p)) for k,p in targets])
def obs():
    lines=[r[1] for r in rows()];reps=[]
    for d in [1,2,3,4,5]:
        c=collections.Counter(x for line in lines for x in itertools.combinations(line,d))
        M=C(50,d);q=C(5,d)/M
        reps.append(dict(order=d,possible=M,occurrences=58*C(5,d),distinct=len(c),never=M-len(c),once=sum(v==1 for v in c.values()),repeated=sum(v>1 for v in c.values()),max_count=max(c.values()),mean=58*q,I_one_logit=58*q*(1-q),expected_repeated=M*binom.sf(1,58,q)))
    save('sparsity.csv',reps)
    X=np.zeros((58,50))
    for i,y in enumerate(lines):X[i,np.array(y)-1]=1
    lam=.09*50/49
    res=[]
    for Lg in (0,1,10):
        lag=np.zeros((58,50,Lg))
        for j in range(1,Lg+1):lag[j:,:,j-1]=X[:-j]-.1
        for static in (False,True):
            if not Lg and not static:continue
            A=np.concatenate([np.repeat((np.eye(50)-.02)[None],58,axis=0),lag],axis=-1) if static else lag
            u=np.linalg.eigvalsh(lam*np.einsum('tij,tik->jk',A,A))
            u=u[u>1e-8]
            res.append(dict(static=static,lags=Lg,rank=len(u),min_eigen=min(u),max_eigen=max(u),trace=sum(u),**{'edf_sd_'+str(s):sum(u/(u+s**-2)) for s in [.05,.1,.2,.4]}))
    save('fisher.csv',res)
if __name__=='__main__':tables();obs()
