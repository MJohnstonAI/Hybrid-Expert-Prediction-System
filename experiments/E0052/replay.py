"""Target-excluded replay, proper-score comparisons and fixed-design calibration."""
from collections import Counter
import hashlib, sys, time
import numpy as np
from engine import (load,states,freeze,dist,AB,K,H,G,ROOT,N,LINES,cellmass,position,
                    conditional_lr,groups,marginal,save,log)
from itertools import combinations
from math import comb

RUNS=4000
SEED=20261223
THRESHOLD=log(40)
NAMES=['chevron','diagonal','square','bridge','plus_or_x','L','T']

def simulation(laws,rng,paths,info):
    ctrl,plus,minus=laws
    a,b=np.log(plus/ctrl),np.log(minus/ctrl)
    for j,law in enumerate(laws):
        F=np.cumsum(law)
        ids=np.searchsorted(F,rng.random(RUNS)*F[-1])
        paths[j,0]+=a[ids]
        paths[j,1]+=b[ids]
        info[j,0]+=np.sum(law*a)
        info[j,1]+=np.sum(law*b)

def power(paths,info):
    table=[]
    for k,arm in enumerate(('A','B')):
        for i,gen in enumerate(('control','reward','penalty')):
            v=paths[k,i]
            for name,x in (('reward',v[0]),('penalty',v[1]),('mixture',np.logaddexp(v[0],v[1])-log(2))):
                n=int(np.sum(x>=THRESHOLD))
                p=n/RUNS
                d=1+1.96**2/RUNS
                center=(p+1.96**2/(2*RUNS))/d
                rad=1.96*np.sqrt((p*(1-p)+1.96**2/(4*RUNS))/RUNS)/d
                table.append(dict(test=arm,generator=gen,scorer=name,paths=RUNS,
                        expected_nats=info[k,i,['reward','penalty'].index(name)] if name!='mixture' else '',
                        mean_nats=x.mean(),mc_se=x.std(ddof=1)/np.sqrt(RUNS),
                        passes=n,rate=p,wilson_low=max(0.,center-rad),wilson_high=min(1.,center+rad)))
    return table

def describe(dt,s,y,idx,wits,pairwits):
    A,P,out,Gmap,Hset=(s[k]for k in ('A','P','out','graph','historical'))
    C=s['laws'][1][0]
    others=out&P
    matched=set()
    expA=varA=0.
    split=discordant=0
    for block in groups(s['keyA']):
        n=len(block)
        m=len(block&A)
        if 0<m<n:
            split+=1
            matched|=block
            q=len(block&y)
            discordant+=int(0<q<n)
            expA+=q*m/n
            varA+=q*(m/n)*(1-m/n)*(n-q)/(n-1)
    for v,(k,p,a,b)in sorted(s['witness'].items()):
        wits.append(dict(date=dt,candidate=v,shape=NAMES[k],candidate_row=p[0]+1,candidate_rank=p[1]+1,
                latest_anchor_row=a[0]+1,latest_anchor_rank=a[1]+1,penultimate_anchor_row=b[0]+1,
                penultimate_anchor_rank=b[1]+1,matched=int(v in matched),hit=int(v in y)))
    eligible=set(combinations(sorted(out),2))
    hy=set(combinations(sorted(out&y),2))
    Gset=set(Gmap)
    I=Gset&Hset
    for e in sorted(I):
        k,cells=Gmap[e]
        pairwits.append(dict(date=dt,x=e[0],y=e[1],type_code='M%02d'%k,
           row_rank_lit=' '.join('%02d.%d.%d'%(i+1,j+1,l) for i,j,l in cells),hit=int(e in hy)))
    cell=s['cell']
    z=cell[idx]
    assert (K[z],H[z],G[z],int(s['inter'][idx]))==(len(y&out),len(Hset&hy),len(Gset&hy),len(I&hy))
    assert int(s['flaghits'][idx])==len(A&y)
    # Expectation of intersection count under C, unconditioned and given the observed count cell.
    pc=cellmass(cell,C)
    denom=pc[z]
    m1=cellmass(cell,C*s['inter'])
    m2=cellmass(cell,C*s['inter']**2)
    ex=m1[z]/denom
    row=dict(date=dt,link_eligible=len(others),link_hits=len(y&others),flagged=len(A),hits=len(A&y),
        expected_P=np.sum(s['laws'][0][0]*s['flaghits']),competing_classes=split,informative_classes=discordant,
        matched=len(A&matched),matched_hits=len(A&matched&y),unflagged_matched=len(matched-A),
        unflagged_hits=len(y&(matched-A)),conditional_expected=expA,conditional_variance=varA)
    b=dict(date=dt,unlit=len(out),unlit_hits=len(out&y),possible=len(eligible),H=len(Hset),H_hits=len(Hset&hy),
        G=len(Gset),G_hits=len(Gset&hy),joint=len(I),joint_hits=len(I&hy),
        old_only=len(Hset-Gset),old_only_hits=len(hy&(Hset-Gset)),geo_only=len(Gset-Hset),
        geo_only_hits=len(hy&(Gset-Hset)),neither=len(eligible-(Gset|Hset)),neither_hits=len(hy-(Gset|Hset)),
        expected_uniform=len(I)*10/1225,expected_C=m1.sum(),given_counts_expected=ex,
        given_counts_var=max(0,m2[z]/denom-ex**2),**s['diagnostics'])
    return row,b

def run():
    dates,hist=load()
    rng=np.random.default_rng(SEED)
    paths=np.zeros((2,3,2,RUNS))
    info=np.zeros((2,3,2))
    lp=np.zeros(2)
    lc=np.zeros(9)
    li=np.zeros((2,2))
    rows=[];direct=[];paired=[];wits=[];pairwits=[];seal=[]
    start=time.monotonic()
    for t,(f,priority,_)in enumerate(states(hist),5):
        if t<8:continue
        if t>=len(hist):break
        dt=dates[t]
        s=freeze(hist[:t],f,priority,lp,lc)
        laws=s['laws']
        # Seal six full distributions and two past-only signed priors before reveal.
        q=np.stack([dist(v)for v in li])
        digest=hashlib.sha256()
        for a in (q,*laws[0],*laws[1]):digest.update(a.tobytes())
        seal.append(dict(date=dt,prefix_rows=t,sha256=digest.hexdigest(),prior_A_up=q[0,0],prior_B_up=q[1,0]))
        for j,law in enumerate(laws):
            simulation(law,rng,paths[j],info[j])
        # Only now is the target used for scoring.
        r=hist[t];y=set(r);idx=position(r)
        a,b=describe(dt,s,y,idx,wits,pairwits)
        direct.append(a);paired.append(b)
        z=s['cell'][idx]
        ratios=s['rat'][:,z]
        p=conditional_lr(s['key'],s['P'],y)
        assert abs(dist(lp)@p-laws[0][0][idx]/s['base'][idx])<1e-10
        logratios=np.array([[log(up[idx]/c[idx]),log(down[idx]/c[idx])]for c,up,down in laws])
        np.testing.assert_allclose(np.exp(logratios[0]),conditional_lr(s['keyA'],s['A'],y),atol=1e-10)
        record=dict(date=dt)
        for k in ('uniform','frequency','recent5','incumbent','hard','recency_update'):
            record[k]=log(f[k].probability(r)*N)
        record['reference']=log(s['base'][idx]*N)
        record['P']=log(laws[0][0][idx]*N)
        for k,j in (('history_only',1),('geometry_only',0)):
            mask=AB[:,j]==0
            record[k]=record['P']+log(dist(lc[mask])@ratios[mask])
        record['C']=log(laws[1][0][idx]*N)
        for j,key in enumerate(('A','B')):
            record[key+'_up_delta'],record[key+'_down_delta']=logratios[j]
            record[key+'_delta']=log(q[j]@np.exp(logratios[j]))
            record[key]=record['P' if j==0 else 'C']+record[key+'_delta']
        rows.append(record)
        li+=logratios
        lp+=np.log(p)
        lc+=np.log(ratios)
        if t%10==8:print('prefix',t,round(time.monotonic()-start,2),flush=True)
    for k,arm in enumerate(('A','B')):
        assert abs(sum(x[arm+'_delta'] for x in rows)-np.logaddexp(*li[k])+log(2))<1e-9
    for name,data in [('scores',rows),('direct',direct),('pairs',paired),('single_witnesses',wits),
                      ('pair_witnesses',pairwits),('seals',seal),('power',power(paths,info))]:
        save(name+'.csv',data)

if __name__=='__main__':
    run()
