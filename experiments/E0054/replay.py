"""Main only. No future board generation. Preflight uses basket counts only."""
import hashlib, math, random, json
from collections import Counter
from datetime import date, timedelta
from math import comb
from fields import prefix_fields, cutoff, basket
from reference import ARMS, TOTAL, ROOT, load, save, ranked, assemble
from portfolio import BLEND, improve, audit, exposure, values

SOURCE = '9f57296b4f52ee5eec7e608bdaa158f331effb7ae21289eb62c9382b290b6a9a'
SINGLE4 = comb(13,5)+comb(13,4)*37


def verify_input(h):
    if hashlib.sha256((ROOT/'observations.csv').read_bytes()).hexdigest()!=SOURCE:
        raise ValueError('Snapshot digest mismatch')
    if len(h)!=59 or h!=load():
        raise ValueError('Wrong working prefix')
    if any(date.fromisoformat(r['draw_date']) != date(2026,6,2)+timedelta(days=i//2*7+(i%2)*3)
           for i,r in enumerate(h)):
        raise ValueError('Check for a missing draw')


def coverage(bs):
    """Exact multivariate hypergeometric enumeration by membership pattern."""
    counts = Counter(tuple(int(i in b) for b in bs) for i in range(1,51))
    state = {(0,0,0,0):1}
    for pattern,size in sorted(counts.items()):
        nxt = Counter()
        for (n,*s),weight in state.items():
            for take in range(min(size,5-n)+1):
                nxt[n+take,*(a+take*b for a,b in zip(s,pattern))] += weight*comb(size,take)
        state = nxt
    finished = {s[1:]:w for s,w in state.items() if s[0]==5}
    assert sum(finished.values())==TOTAL
    for k in range(3):
        assert sum(v for x,v in finished.items() if x[k]>=4)==SINGLE4
    four = sum(w for s,w in finished.items() if max(s)>=4)
    five = sum(w for s,w in finished.items() if max(s)==5)
    return dict(union=len(set.union(*bs)),shared=len(set.intersection(*bs)),
                any4_lines=four,any5_lines=five,any4_null=four/TOTAL,
                any5_null=five/TOTAL,k13_units4=four/SINGLE4,k13_units5=five/comb(13,5))


def state(prefix):
    fields,priority,_ = list(prefix_fields(prefix,with_recency_update=True))[-1]
    bs = [set(basket(fields[k].marginals,priority)) for k in ARMS]
    return fields,bs,[cutoff(fields[k].marginals) for k in ARMS]


def tie_facts(spec):
    high,tie,seats = spec
    return dict(above=len(high),tied=len(tie),seats=seats,ways=comb(len(tie),seats),
                required=len(high) if seats<len(tie) else 13)


def tie_score(spec,y):
    high,tie,s = spec
    a,b,m = len(high&y),len(tie&y),len(tie)
    probs = {a+i:comb(b,i)*comb(m-b,s-i)/comb(m,s) for i in range(max(0,s-m+b),min(b,s)+1)}
    assert abs(sum(probs.values())-1)<1e-12
    return dict(tie_min=min(probs),tie_max=max(probs),tie_mean=a+b*s/m,
                tie_p4=sum(p for i,p in probs.items() if i>=4),tie_p5=probs.get(5,0))


def preflight(h):
    verify_input(h)
    _,bs,specs = state(h)
    return dict(target='2026-12-25',through=h[-1]['draw_date'],canonical=57,
                working_supplements=2,snapshot_sha256=SOURCE,main_boards_built=0,
                cutoff={k:tie_facts(s) for k,s in zip(ARMS,specs)},**coverage(bs),
                unique_contributions={k:len(bs[i]-bs[(i+1)%3]-bs[(i+2)%3]) for i,k in enumerate(ARMS)})


def layout(prefix,dt):
    if not '2026-11-03'<=dt<='2026-12-22' or any(r['draw_date']>=dt for r in prefix):
        raise ValueError('Historical pre-target prefixes only')
    fields,bs,specs = state(prefix)
    ranks = [ranked(fields[k],sorted(b)) for k,b in zip(ARMS,bs)]
    orig,repair = assemble(ranks)
    alt,moves,trials,fallback = improve(orig,fields)
    rng = random.Random(int(dt.replace('-','')))
    pb = rng.sample(range(1,17),16)+rng.sample(range(1,17),4)
    assert len(pb)==20 and set(pb)==set(range(1,17))
    mass = audit(fields,orig,alt)
    d = len(exposure(orig))
    fp = hashlib.sha256(repr((dt,[sorted(b) for b in bs],orig,alt,pb)).encode()).hexdigest()
    info = dict(date=dt,prior=len(prefix),repair=repair,**coverage(bs),deployed=d,
                conditional4=100/comb(d,4),conditional5=20*(1+5*(d-5))/comb(d,5),
                moves=moves,legal_moves_examined=trials,fallback=int(fallback),
                replacements=len(set(alt)-set(orig)),
                outside_single=sum(not any(set(values(v))<=b for b in bs) for v in alt),
                fingerprint=fp)
    return fields,bs,specs,orig,alt,pb,info,mass


def realized(boards,pb,row):
    y = set(row['main_numbers'])
    hits = [len(y.intersection(values(v))) for v in boards]
    best = max(hits)
    same = max(x for x,p in zip(hits,pb) if p==row['powerball'])
    return dict(best=best,same_pb=same,four=int(best>=4),five=int(best==5),
                four_pb=int(same>=4),five_pb=int(same==5))


def run():
    h = load()
    verify_input(h)
    daily,acq,masses,scores = [],[],[],[]
    for t in range(44,59):
        dt = h[t]['draw_date']
        fields,bs,specs,orig,alt,pb,info,mass = layout(h[:t],dt)
        # First use of the target numbers for this step.
        row = h[t]
        y = set(row['main_numbers'])
        hits = []
        for k,b,s in zip(ARMS,bs,specs):
            hits.append(len(b&y))
            acq.append(dict(date=dt,arm=k,hits=hits[-1],**tie_facts(s),**tie_score(s,y)))
        info.update(single=max(hits),tie_ceiling=max(a['tie_max'] for a in acq[-3:]),
                    union_hits=len(y&set.union(*bs)),deployed_hits=len(y&exposure(orig).keys()))
        for tag,boards in [('base',orig),('new',alt)]:
            info.update({tag+'_'+k:v for k,v in realized(boards,pb,row).items()})
        daily.append(info)
        masses.extend(dict(date=dt,**r) for r in mass)
        probs = {k:fields[k].probability(sorted(y)) for k in ARMS+('frequency','incumbent','uniform')}
        probs['B'] = sum(w*probs[k] for w,k in zip(BLEND,ARMS))
        scores.append(dict(date=dt,**{k:math.log(p*TOTAL) for k,p in probs.items()}))
        print(dt,info['moves'],info['replacements'],flush=True)
    save('daily.csv',daily)
    save('acquisition.csv',acq)
    save('mass.csv',masses)
    save('scores.csv',scores)
    (ROOT/'preflight.json').write_text(json.dumps(preflight(h),indent=2)+'\n')


if __name__=='__main__':
    run()
