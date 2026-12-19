"""Locked synthetic comparisons and exact integration of the shared-effect estimator."""
from limits import *
from scipy.special import logsumexp
from scipy.stats import beta
def scalar():
    rec=[]
    for k in [5,13]:
        q=law(k);n=57;cut,_=critical(power_law(q,n),.05)
        fits=np.array([brentq(lambda b:n*(tilt(q,b)@h)+b/.16-s,-60,60) for s in range(5*n+1)])
        logq=fits[:,None]*h
        logq-=logsumexp(logq+np.log(q),axis=1)[:,None]
        for b in [0,.1,.35,.5]:
            v=tilt(q,b);pr=power_law(v,n)
            rec.append(dict(K=k,log_odds=b,mean=v@h,oracle_bits=kl(v,q),test_bits=pr@logq@v/L,critical=cut,rejection=pr[cut:].sum()))
    save('scalar.csv',rec)
def simulate():
    rng=np.random.default_rng(49001);r=6000;out=[]
    for p in [.1,.12,.15,.23]:
        # Uniform random ordered sample of 5 out of the other 49, then overwrite last if label 1 occurs.
        y=rng.random((r,122))<p
        sets=np.empty((r,122,5),int)
        for i in range(0,r,100):
            z=rng.random((100,122,49))
            sets[i:i+100]=np.argpartition(z,4,axis=-1)[:,:,:5]+1
            # randomize which of these five to remove, independent of their internal order
        a,b=np.where(y)
        sets[a,b,rng.integers(5,size=len(a))]=0
        counts=np.zeros((r,50),int)
        np.add.at(counts,(np.arange(r)[:,None,None],sets[:,:58]),1)
        assert np.all(counts[:,0]==y[:,:58].sum(1)) and np.all(counts.sum(1)==290)
        # Null tests of the location mixture use .15. Alternatives give it the true strength.
        u=p if p>.1 else .15
        post=softmax(counts*math.log(9*u/(1-u)),axis=1)
        phat=(counts[:,0:1]+5)/108
        mass=post[np.arange(r)[:,None,None],sets[:,58:]].sum(2)
        def k13(prob):
            return prob+(5-prob)*12/49 if np.isscalar(prob) else np.where(prob,p+12*(5-p)/49,13*(5-p)/49)
        for name,lr,scores in [('specified',np.where(y[:,58:],phat/.1,(1-phat)/.9),np.column_stack([phat,np.repeat((5-phat)/49,49,axis=1)])),
                               ('unknown',mass*u/.1+(1-mass)*(1-u)/.9,post)]:
            top=np.argpartition(-(scores+rng.random(scores.shape)*1e-13),12,axis=1)[:,:13]
            keep=(top==0).any(axis=1)
            gain=np.log2(lr).mean(1);passed=sum(gain*64>=math.log2(20))
            se=gain.std(ddof=1)/math.sqrt(r)
            out.append(dict(p=p,learner=name,replicates=r,oracle_bits=binary(p,.1),mean_bits=gain.mean(),mcse=se,
                         recovered=bool(gain.mean()>2*se),oracle_H=k13(p),estimated_H=k13(keep).mean(),
                         terminal_passes=passed,rate=passed/r,upper95=beta.ppf(.95,passed+1,r-passed)))
    save('recovery.csv',out)
if __name__=='__main__':scalar();simulate()
