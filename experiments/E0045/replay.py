"""Prefix-only discovery replay. Writes one JSONL scorecard per game."""
import json
import math
from functools import lru_cache

import numpy as np

from model import HERE, NUM, forecast, inc, ledger, masses, order
from packing import template
from scripts.johnson_portfolio_optimizer import greedy_johnson_cover

CODE = np.array(template())
DEGREE = np.argsort(-np.bincount(CODE.ravel()),kind="stable")


@lru_cache(None)
def johnson():
    return greedy_johnson_cover(tuple(range(13)),20,"four_plus_first").selected_lines


def portfolio(rank,k):
    pool = sorted(rank[:k])
    if k == 13:
        return [[pool[i] for i in line] for line in johnson()]
    labels = np.empty(14,int)
    labels[DEGREE] = rank[:14]
    return np.sort(labels[CODE],axis=1).tolist()


def freeze(fields,priority):
    plans = {}
    for key,m in fields.items():
        rank = order(m,priority)
        plans[key] = {}
        for k in (13,14):
            lines = portfolio(rank,k)
            union = np.array(sorted(inc.coverage(lines)))
            assert len(union) == (4488 if k == 13 else 4520)
            assert len(set(map(tuple,lines))) == len(lines) == 20
            assert set().union(*lines) == set(rank[:k])
            plans[key][str(k)] = dict(pool=sorted(rank[:k]),lines=lines,
                p4=float(masses(m,union).sum()),p5=float(masses(m,np.array(lines)).sum()))
    return plans


def randomize(group,r,rng):
    parts = []
    for ids,size in ((sorted(group),r),(sorted(set(NUM)-group),5-r)):
        if size:
            idx = np.argsort(rng.random((10000,len(ids))),axis=1)[:,:size]
            parts.append(np.array(ids)[idx])
    return np.concatenate(parts,axis=1)


def run(game):
    rows = [r for r in ledger(game) if r["draw_date"] <= "2026-12-11"]
    assert len(rows)==56 and rows[-1]["draw_date"]=="2026-12-11"
    prior = np.full(3,1/3)
    logs = list(map(math.log,(.8,.1,.1)))
    rng = np.random.default_rng(45001 if game=="Main" else 45002)
    perm = {key:np.zeros(10000) for key in ("E0039","E0045")}
    records = []
    for t in range(5,len(rows)):
        if t < 8:
            simple, _, _ = inc.forecast(rows[:t],logs)
        else:
            fields,priority,group,q,z = forecast(game,rows[:t],logs,prior)
            simple = [fields[k] for k in ("uniform","frequency","RECENT5")]
            plans = freeze(fields,priority)
            record = dict(game=game,t=t+1,prefix=inc.digest(rows[:t]),group=sorted(group),
                          q=q.tolist(),z=z.tolist(),prior=prior.tolist(),logs=logs,plans=plans)
            record["freeze"] = inc.digest(record)
        target = rows[t]
        win = target["main_numbers"]
        logs = [a+math.log(m.probability(win)) for a,m in zip(logs,simple)]
        if t < 8:
            continue
        r = len(group.intersection(win))
        n = math.comb(len(group),r)*math.comb(50-len(group),5-r)
        x = q[r]/n
        prob = {k:float(m.probability(win)) for k,m in fields.items()}
        assert abs(prob["exchangeable"]/x-1)<1e-11
        composition = math.log2(inc.TOTAL*x)
        shuffled = randomize(group,r,rng)
        identity = {}
        for k in perm:
            identity[k] = math.log2(prob[k]/x)
            assert abs(composition+identity[k]-math.log2(inc.TOTAL*prob[k]))<1e-11
            perm[k] += np.log2(masses(fields[k],shuffled)/x)
        outcomes = {}
        for key,pair in plans.items():
            outcomes[key] = {}
            for k,p in pair.items():
                hits = [len(set(line).intersection(win)) for line in p["lines"]]
                outcomes[key][k] = dict(h=len(set(p["pool"]).intersection(win)),
                    best=max(hits),n4=sum(h>=4 for h in hits),n5=hits.count(5))
        prior = prior*np.array([m.probability(win) for m in fields["E0045"].models])
        prior /= prior.sum()
        record.update(date=target["draw_date"],win=win,r=r,composition=composition,
                      identity=identity,loss={k:-math.log(p) for k,p in prob.items()},
                      outcomes=outcomes,posterior=prior.tolist())
        records.append(record)
    with (HERE/(game+".jsonl")).open("w",encoding="utf-8",newline="\n") as out:
        for rec in records:
            print(json.dumps(rec,separators=(",",":"),allow_nan=False),file=out)
    return {k:np.quantile(a,[.025,.5,.975]).tolist() for k,a in perm.items()}


if __name__=="__main__":
    nulls = {game:run(game) for game in ("Main","XTRA")}
    (HERE/"permutations.json").write_text(json.dumps(nulls,indent=2)+"\n",encoding="utf-8")
