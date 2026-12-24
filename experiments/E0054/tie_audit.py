"""Conditional subset evidence for the split RECENT5 cutoff. Never select a seat."""
from itertools import combinations
from math import comb, log
import numpy as np
from fields import Mixture, elementary
from reference import load, save, ARMS
from replay import state, verify_input


def leaves(model,c=1.):
    if isinstance(model,Mixture):
        for w,m in zip(model.weights,model.models):
            yield from leaves(m,c*w)
    else:
        yield c,model


def signatures(f,tie,keys):
    return len({tuple(m.weights[i-1] for key in keys for _,m in leaves(f[key]))
                for i in tie})


def schedule(f,spec):
    _,tie,seats = spec
    labels = sorted(tie)
    m = len(labels)
    prior = f['recent5']
    source = Mixture([f[ARMS[0]],f[ARMS[1]]],[.5,.5])
    assert signatures(f,tie,('recent5',))==1
    assert 5<=50-m
    outside = sorted(set(range(1,51))-tie)
    x = np.array(labels)-1
    y = np.array(outside)-1
    main_in = elementary(np.array(prior.weights)[x],5)
    main_out = elementary(np.array(prior.weights)[y],5)
    components = [(w/r.z,np.array(r.weights)[x],elementary(np.array(r.weights)[y],5))
                  for w,r in leaves(source)]
    tables = {}
    kl = moment2 = 0.
    for k in range(min(5,m)+1):
        count_mass = main_in[k]*main_out[5-k]/prior.z
        if k==0 or m==seats:
            # Identity for every subset in the unsplit case.
            a,probs = [()],np.ones(1)
        else:
            a = list(combinations(range(m),k))
            index = np.asarray(a)
            unnorm = sum(c*out[5-k]*v[index].prod(axis=1) for c,v,out in components)
            normalizer = sum(c*out[5-k]*elementary(v,k)[k] for c,v,out in components)
            probs = unnorm/normalizer
            np.testing.assert_allclose(probs.sum(),1.,rtol=1e-12)
        gains = np.log(probs*len(probs))
        kl += count_mass*float((probs*gains).sum())
        moment2 += count_mass*float((probs*gains*gains).sum())
        tables[k] = (count_mass,a,gains)
    assert abs(sum(t[0] for t in tables.values())-1)<1e-12
    return labels,tables,kl,moment2-kl**2


def assess(f,spec):
    labels,tables,kl,variance = schedule(f,spec)
    _,tie,seats = spec
    info = dict(m=len(tie),seats=seats,split=int(len(tie)>seats),
                signatures=signatures(f,tie,ARMS[:2]),
                expected_nats=kl,variance=variance,
                max_over_counts=max(float(v[2].max()) for v in tables.values()))
    def score(y):
        positions = tuple(i for i,v in enumerate(labels) if v in y)
        _,a,g = tables[len(positions)]
        return dict(k=len(positions),possible_subsets=comb(len(tie),len(positions)),
                    informative=int(np.ptp(g)>1e-12),log_gain=float(g[a.index(positions) if len(a)>1 else 0]),
                    max_given_count=float(g.max()),min_given_count=float(g.min()))
    return info,score


def run():
    h = load()
    verify_input(h)
    rows = []
    for t in range(44,59):
        f,_,specs = state(h[:t])
        info,score = assess(f,specs[2])
        rows.append(dict(date=h[t]['draw_date'],**info,**score(h[t]['main_numbers'])))
    save('conditional.csv',rows)
    f,_,specs = state(h)
    for key,spec in zip(ARMS,specs):
        print(key,'component signatures',signatures(f,spec[1],ARMS+('frequency','incumbent')))
    print('Next prefix, counts only',assess(f,specs[2])[0])
    s = {k:sum(r[k] for r in rows) for k in rows[0] if k!='date'}
    print(s)
    # Independent repeat at the fixed feature designs only. No chronological power inference.
    print('Fixed-design Cantelli bound',s['variance']/(s['variance']+(log(20)-s['expected_nats'])**2))


if __name__=='__main__':
    run()
