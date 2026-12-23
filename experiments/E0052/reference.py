"""Post-replay aggregate raw pair counts and conditional-model information limits."""
import numpy as np
import math
from summary import read,save

def check():
    t={a['date']:j+1 for j,a in enumerate(read('main'))}
    expected=sorted((t[r['date']],int(r['x']),int(r['y']))for r in read('pair_witnesses'))
    retrieved=[tuple(int(a[k])for k in ('row','x','y')) for a in read('verify_edges')]
    assert len(retrieved)==len(set(retrieved)) and retrieved==expected

def refs():
    pairs=read('pairs')
    r=read('reference_runs')
    out=[]
    for mode in ('IID','permuted'):
        vals=[a for a in r if a['law']==mode]
        assert len(vals)==9999
        for period,suffix,sl in [('all','',slice(None)),('recent','15',slice(-15,None))]:
            n=np.array([int(v['n'+suffix])for v in vals])
            hits=np.array([int(v['hits'+suffix])for v in vals])
            m=sum(int(a['joint'])for a in pairs[sl])
            h=sum(int(a['joint_hits'])for a in pairs[sl])
            for label,adj in (('count',0),('minus_uniform',10)):
                # Common integer denominator avoids rounding on exact ties.
                observed=h*1225-m*adj
                samples=hits*1225-n*adj
                above=int(np.sum(samples>=observed))
                out.append(dict(law=mode,period=period,statistic=label,observed=observed/1225,
                        average=np.mean(samples)/1225,sd=np.std(samples,ddof=1)/1225,
                        q025=np.quantile(samples,.025)/1225,q975=np.quantile(samples,.975)/1225,
                        greater_or_equal=above,paths=len(samples),tail_plus_one=(1+above)/(1+len(samples))))
    save('raw_null.csv',out)

def bounds():
    out=[]
    a=.025
    def div(p):return p*math.log(p/a)+(1-p)*math.log((1-p)/(1-a))
    for r in read('power'):
        if r['generator']!=r['scorer']:continue
        kl=float(r['expected_nats'])
        low=a;high=1.
        for _ in range(64):
            p=(low+high)/2
            if div(p)<kl:low=p
            else:high=p
        out.append(dict(test=r['test'],tilt=r['generator'],alpha=a,KL51_nats=kl,necessary_nats=div(.8),
                        upper_power=high,min_dates_if_stable=math.ceil(51*div(.8)/kl)))
    save('bounds.csv',out)
if __name__=='__main__':
    check()
    refs()
    bounds()
