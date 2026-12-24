"""One game at a time. Separate design and scoring. No future boards."""
import csv, hashlib, math, random, json
from datetime import date,timedelta
from itertools import combinations
from fields import Mixture, SubsetModel, elementary, cutoff, basket, prefix_fields
from reference import ROOT,TOTAL,ranked,assemble,save
from bonus import pb_fields,measure,disjoint_slots,joint_counts

INPUTS = {'main':'7710bd644a94f77d32480d77d7054a12ee2d4a79feb5fbef483e0c7e06029cee',
          'xtra':'98ee10152b7a8606416634aaea4f7b5729f76084a6168a616a16c0688d550090'}


def load(game):
    path = ROOT/(game+'.csv')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=INPUTS[game]:
        raise ValueError('Unrecognized input')
    h = []
    with path.open() as f:
        for j,r in enumerate(csv.DictReader(f)):
            raw = [int(r['n'+str(i)]) for i in range(1,6)]
            assert raw==sorted(set(raw)) and 1<=raw[0]<=raw[-1]<=50
            assert r['date']==str(date(2026,6,2)+timedelta(days=7*(j//2)+3*(j%2)))
            assert r['game']==game and int(r['id'])==(1725 if game=='xtra' else 1)+j
            assert 1<=int(r['pb'])<=16
            h.append(dict(game=game,draw_date=r['date'],main_numbers=raw,powerball=int(r['pb'])))
    assert len(h)==59
    return h


def laws(game,prefix):
    if any(r['game']!=game for r in prefix):
        raise ValueError('Cross-game state prohibited')
    main = game=='main'
    f,pr,_ = list(prefix_fields(prefix,seed_offset=0 if main else 100000,
                                with_recency_update=main))[-1]
    pool = {k:f[k] for k in ('uniform','frequency','recent5','incumbent')}
    if main:
        group = set(basket(f['incumbent'].marginals,pr))
        pool.update(adaptive=f['recency_update'],E0039=f['hard'])
        keys = ('adaptive','E0039','recent5')
    else:
        group = set(range(1,51))-{i for r in prefix[-8:] for i in r['main_numbers']}
        tilt = SubsetModel([1.25 if i in group else 1. for i in range(1,51)])
        pool['E0039'] = Mixture([f['incumbent'],tilt],[.5,.5])
        keys = ('incumbent','E0039','recent5')
    pool['reference'] = Mixture([pool[k] for k in keys],[.35,.35,.30])
    return pool,pr,keys,group


def counts(model,group):
    if isinstance(model,Mixture):
        comps = [counts(c,group) for c in model.models]
        return [sum(a*r[j] for a,r in zip(model.weights,comps)) for j in range(6)]
    x = elementary([w for i,w in enumerate(model.weights,1) if i in group],5)
    y = elementary([w for i,w in enumerate(model.weights,1) if i not in group],5)
    return [x[k]*y[5-k]/model.z for k in range(6)]


def plans(game,h,dt):
    if (not 44<=len(h)<=58 or dt!=str(date(2026,6,2)+timedelta(days=len(h)//2*7+len(h)%2*3))
        or any(r['draw_date']>=dt for r in h)):
        raise ValueError('Only target-excluded historical work')
    pool,pr,keys,group = laws(game,h)
    sets = {k:basket(m.marginals,pr) for k,m in pool.items()}
    probs = {k:counts(m,group) for k,m in pool.items()}
    assert all(abs(sum(x)-1)<1e-12 for x in probs.values())
    boards,repair = assemble([ranked(pool[k],sets[k]) for k in keys])
    assert len(boards)==len(set(boards))==20 and all(v.bit_count()==5 for v in boards)
    assert all((a&b).bit_count()<=2 for a,b in combinations(boards,2))
    assert all({j+1 for j in range(50) if v&(1<<j)}<=set(sets[keys[i%3]]) for i,v in enumerate(boards))
    rng = random.Random(int(dt.replace('-','')))
    seeded = rng.sample(range(1,17),16)+rng.sample(range(1,17),4)
    schedules = {'reference':seeded,'matched':disjoint_slots(boards,seeded)}
    pb,theta,sd = pb_fields(game,h)
    # Serialize all normalized laws and their actual tie outcomes before scoring.
    def spec(m):
        if isinstance(m,Mixture):
            return m.weights,[spec(v) for v in m.models]
        return m.weights,m.z
    obj = [game,dt,h,pr,{k:spec(m) for k,m in pool.items()},sets,boards,
           schedules,{k:v.tolist() for k,v in pb.items()}]
    fingerprint = hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
    return dict(game=game,date=dt,prior=len(h),models=pool,pb=pb,theta=theta,sd=sd,sets=sets,
                keys=keys,group=group,probs=probs,boards=boards,schedules=schedules,repair=repair,
                fingerprint=fingerprint)


def field_scores(plan,row):
    y = set(row['main_numbers'])
    g = plan['group']
    ng = len(y&g)
    ans = []
    for key,m in plan['models'].items():
        s = set(plan['sets'][key])
        high,tied,k = cutoff(m.marginals)
        log_gain = math.log(m.probability(sorted(y))*TOTAL)
        coarse = math.log(plan['probs'][key][ng]/plan['probs']['uniform'][ng])
        ans.append(dict(game=plan['game'],date=plan['date'],model=key,log_gain=log_gain,
                        group_size=len(g),group_hit=ng,count_gain=coarse,identity_gain=log_gain-coarse,
                        hits=len(s&y),tie_average=len(high&y)+k*len(tied&y)/len(tied),
                        displaced=len((set(plan['sets']['incumbent'])-s)&y),
                        rescued=len((s-set(plan['sets']['incumbent']))&y)))
    return ans


def evaluate(plan,row):
    assert row['draw_date']==plan['date']
    y = set(row['main_numbers'])
    mask = sum(1<<(j-1) for j in y)
    hits = [(b&mask).bit_count() for b in plan['boards']]
    union = set().union(*(plan['sets'][k] for k in plan['keys']))
    support = 0
    for b in plan['boards']:
        support |= b
    m = max(hits)
    base = dict(design=plan['game'],game=row['game'],date=plan['date'],prior=plan['prior'],
                basket_hit=max(len(set(plan['sets'][k])&y) for k in plan['keys']),
                union=len(union),union_hits=len(union&y),deployed=support.bit_count(),
                deployed_hits=(support&mask).bit_count(),best=m,three=int(m>=3),
                four=int(m>=4),exact=int(m==5),repair=plan['repair'],digest=plan['fingerprint'])
    for key,schedule in plan['schedules'].items():
        pb = [v for v,x in zip(hits,schedule) if x==row['powerball']]
        base[key+'_pb_best'] = max(pb)
        base[key+'_pb_slots'] = len(pb)
        base[key+'_pb4'] = int(max(pb)>=4)
        base[key+'_pb5'] = int(max(pb)==5)
    return base


def run():
    h = {game:load(game) for game in INPUTS}
    fields,bonus,portfolios,coverage = [],[],[],[]
    for t in range(44,59):
        dt = h['main'][t]['draw_date']
        pair = {g:plans(g,h[g][:t],dt) for g in INPUTS}
        for g,p in pair.items():
            fields.extend(field_scores(p,h[g][t]))
            for k,v in p['pb'].items():
                bonus.append(dict(game=g,date=dt,model=k,theta=p['theta'],theta_sd=p['sd'],
                                  **measure(v,h[g][t]['powerball'])))
            for k,v in p['schedules'].items():
                coverage.append(dict(design=g,date=dt,schedule=k,**joint_counts(p['boards'],v)))
            for target in INPUTS:
                portfolios.append(evaluate(p,h[target][t]))
        print(dt,flush=True)
    save('five.csv',fields)
    save('bonus.csv',bonus)
    save('boards.csv',portfolios)
    save('coverage.csv',coverage)


if __name__=='__main__':
    run()
