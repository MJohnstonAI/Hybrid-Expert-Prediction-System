"""Ordered path test. Simulate first. Historical test requires explicit --history."""
from history import cb
from limits import *
from reconcile import P
import random,sys,csv
from scipy.special import expit
def B(x):
    a=588*x[:,:,None]*x[:,None,:]-49*(x[:,:,None]+x[:,None,:])+5
    a[:,np.arange(50),np.arange(50)]=0
    return a
def ranks(t):
    p=random.Random(20260905+t).sample(range(50),50)
    return np.argsort(p)
def matches(score,cell,rank):
    # Lexsort by cell, score, priority. Form disjoint opposite ranks.
    order=np.lexsort((np.broadcast_to(rank,score.shape),score,cell),axis=1)
    groups=np.take_along_axis(cell,order,1);i=np.arange(50)[None,:]
    start=np.maximum.accumulate(np.where(np.diff(groups,axis=1,prepend=-1)!=0,i,0),axis=1)
    end=np.minimum.accumulate(np.where(np.diff(groups,axis=1,append=-1)!=0,i,49)[:,::-1],axis=1)[:,::-1]
    j=start+end-i
    other=np.take_along_axis(order,j,axis=1)
    rr,cc=np.where((j>i)&(np.take_along_axis(score,other,1)>np.take_along_axis(score,order,1)))
    return rr,order[rr,cc],other[rr,cc]
def scan(m,p,rng,actual=None):
    S=np.zeros((m,50,50));C=S.copy();cum=np.zeros((m,50));last=[]
    logs=np.broadcast_to(np.log([.8,.1,.1]),(m,3)).copy();odds=np.zeros(m)
    n=np.zeros(m,int);wins=n.copy();first=n.copy();table=[];prior=None
    for t in range(58):
        if t>=5:
            recent=sum(last)
            base=np.log1p(np.stack([np.zeros_like(cum),cum,recent],axis=1)/10)
            pi,z=cb(base.reshape(-1,50));v=.5*softmax(logs,axis=1);v[:,0]+=.5
            marginal=np.einsum('mi,mij->mj',v,pi.reshape(m,3,50))
            rank=ranks(t)
            rounded=np.round(marginal,14) if actual is None else np.array([[round(float(y),14) for y in marginal[0]]])
            order=np.lexsort((np.broadcast_to(rank,cum.shape),-rounded),axis=1)
            core=np.zeros_like(cum);np.put_along_axis(core,order[:,:13],1,axis=1)
            if actual is not None:
                recent_tilt=base[:,2]+core*math.log(.8)
                zt=cb(recent_tilt)[1]
        if t>=8:
            score=(C@prior[:,:,None])[:,:,0]
            rr,low,high=matches(score,2*recent+core,rank)
        if actual is None:
            x=np.zeros_like(cum)
            np.put_along_axis(x,np.argpartition(rng.random(cum.shape),4,axis=1)[:,:5],1,axis=1)
        else:
            x=np.zeros_like(cum);x[0,np.array(actual[t][1])-1]=1
        if t>=8:
            split=x[rr,low]!=x[rr,high]
            ids=rr[split];hi=high[split];lo=low[split]
            if actual is None:
                x[ids,hi]=rng.random(len(ids))<p;x[ids,lo]=1-x[ids,hi]
            y=x[ids,hi].astype(int)
            s=np.bincount(ids,minlength=m)
            pos=np.arange(len(y))-(s.cumsum()-s)[ids]+n[ids]
            np.add.at(first,ids,y*(pos<162));np.add.at(wins,ids,y)
            n+=s
        if t>=5:
            ll=np.einsum('mij,mj->mi',base,x)-z.reshape(m,3)+math.log(N)
            logs+=ll
            if actual is not None:
                tilted=(recent_tilt*x).sum()-zt[0]+math.log(N)
                adaptive=np.logaddexp(ll[0,2],odds[0]+tilted)-np.logaddexp(0.,odds[0])
                odds[0]+=tilted-ll[0,2]
                if t>=8:
                    gain=sum(y)*math.log(1.2)+(len(y)-sum(y))*math.log(.8)
                    table.append(dict(target=t+1,date=actual[t][0],pairs=len(rr),split=len(y),high=sum(y),first162_so_far=first[0],
                                    base_logLR=adaptive,increment=gain,combined_logLR=adaptive+gain,
                                    signs=''.join(str(int(a)) for a in y),ordered_low_high=' '.join(f'{i+1}/{j+1}' for i,j in zip(low,high))))
        if prior is not None:
            b=B(prior);prod=b@S;C+=prod-prod.transpose(0,2,1);S+=b
        prior=x;cum+=x;last=(last+[x])[-5:]
        assert np.all(x.sum(1)==5)
    # Synthetic expected next count integrates over new uniform orbit, no actual row 59.
    if actual is not None:return n,wins,first,table
    rec=sum(last);v=.5*softmax(logs,axis=1);v[:,0]+=.5
    b=np.log1p(np.stack([np.zeros_like(cum),cum,rec],axis=1)/10)
    pi=cb(b.reshape(-1,50))[0].reshape(m,3,50)
    order=np.lexsort((np.broadcast_to(ranks(58),cum.shape),-np.round(np.einsum('mi,mij->mj',v,pi),14)),axis=1)
    g=np.zeros_like(cum);np.put_along_axis(g,order[:,:13],1,axis=1)
    r,_,_=matches((C@prior[:,:,None])[:,:,0],2*rec+g,ranks(58))
    return np.stack([n,wins,first,np.bincount(r,minlength=m)],axis=1)
def simulate():
    rng=np.random.default_rng(49019);out=[]
    for p in [.5,.55,.6]:
        n,w,f,j=np.vstack([scan(100,p,rng) for _ in range(20)]).T
        phat=(25+w)/(50+n);m=j*9/49
        gain=m*(p*np.log2(2*phat)+(1-p)*np.log2(2-2*phat))
        passed=sum((n>=162)&(f>=92))
        out.append(dict(p=p,histories=len(n),mean_signs=n.mean(),completed=sum(n>=162),passed=passed,rate=passed/len(n),
                        rate_se=np.sqrt(passed*(1-passed/len(n)))/len(n),oracle_bits=m.mean()*binary(p,.5),estimated_bits=gain.mean(),mcse=gain.std(ddof=1)/np.sqrt(len(n))))
        print(out[-1],flush=True)
    save('frontier_sim.csv',out)
def historical():
    with (P/'frontier_sim.csv').open() as fp:a,b,c=list(csv.DictReader(fp))
    assert float(a['rate'])<=.065 and float(c['rate'])>=.80 and float(c['estimated_bits'])>2*float(c['mcse'])
    n,w,f,t=scan(1,None,None,rows())
    with (P/'history.csv').open() as fp:
        ref=[float(r['logLR']) for r in csv.DictReader(fp) if r['model']=='adaptive' and int(r['row'])>=9]
    assert np.max(abs(np.array(ref)-[r['base_logLR'] for r in t]))<1e-10
    save('frontier_main.csv',t)
    print('n, wins, first162',n,w,f)
    for k in ('pairs','base_logLR','increment','combined_logLR'):print(k,sum(r[k] for r in t))
if __name__=='__main__':
    if sys.argv[1:]==['--history']:historical()
    else:simulate()
