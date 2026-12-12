"""Post-replay source-convention reconciliation and marginal-preserving ablation."""
from collections import Counter, defaultdict
from itertools import combinations
import math

import numpy as np

from controls import blocks, interval
from fields import BASE, N, TOTAL, Field, active, index, neighbors, spread
from reproduce import BENCH, SEED, load_game, save, table, tie_hits


def maxent_marginals(target):
    """Product-law maximum entropy with specified inclusions, via moment matching."""
    w = np.ones(N)
    for _ in range(200):
        # Prefix/suffix elementary polynomials give all 50 leave-one-out e4's.
        def prefixes(v):
            p = np.zeros((N+1,6))
            p[:,0] = 1
            for i,x in enumerate(v):
                p[i+1,1:] = p[i,1:]+x*p[i,:5]
            return p
        fwd, rev = prefixes(w), prefixes(w[::-1])
        z = fwd[-1,5]
        marg = w*(fwd[:-1,:5]*rev[-2::-1,4::-1]).sum(axis=1)/z
        if np.max(np.abs(marg-target))<1e-12:
            return w,z
        w *= target / marg
        w /= np.exp(np.log(w).mean())
    raise RuntimeError("unary projection did not converge")


def alternate(src, mode, rule):
    weights = Counter()
    alpha = 100
    for (a,b), mass in src.items():
        dest = ((a,b),) if mode=="static" else neighbors((a,b),mode,3)
        if mode=="contraction" and rule.startswith("cross"):
            raw = [(a+d,b) for d in (1,2,3)]+[(a,b-d) for d in (1,2,3)]
            dest = [tuple(sorted((x,y))) for x,y in raw if 0<=x<N and 0<=y<N and x!=y]
            if rule=="cross_exclude_original":
                dest = [p for p in dest if p!=(a,b)]
            if rule=="cross_shorter":
                dest = [p for p in dest if p[1]-p[0]<b-a]
            if rule!="cross_multiset":
                dest = sorted(set(dest))
        if not dest:
            if rule=="hold_empty":
                dest = ((a,b),)
            elif rule=="uniform_empty":
                alpha += mass
        spread(weights,dest,mass)
    return Field(weights,alpha)


def run():
    results = {}
    cards = []
    for game in BENCH:
        rows,_ = load_game(game)
        history = []
        summaries = defaultdict(list)
        for row in rows:
            t = len(history)
            target = tuple(n-1 for n in row["main_numbers"])
            if t>=8:
                obs = index(history,2)
                truth = np.zeros(N)
                truth[list(target)] = 1
                for win in (3,None):
                    src = active(obs,t,win)
                    for mode in BASE:
                        rules = ["hold_empty"]
                        if mode=="contraction" and win==3:
                            rules += ["drop_empty","uniform_empty","cross_sorted","cross_multiset",
                                      "cross_exclude_original","cross_shorter"]
                        for rule in rules:
                            field = alternate(src,mode,rule)
                            delta = -math.log(field.ratio(target))
                            unary = None
                            if win==3 and rule=="hold_empty":
                                w,z = maxent_marginals(field.marg)
                                unary = -math.log(TOTAL*np.prod(w[list(target)])/z)
                            card = dict(game=game,date=row["draw_date"],mode=mode,window=win or "all",rule=rule,
                                        loss_delta=delta,brier=float(np.mean((field.marg-truth)**2)),
                                        tie_mean_hits=tie_hits(field.marg,truth),unary_delta=unary,
                                        empty_sources=sum(not neighbors(s,mode,3) for s in src) if mode!="static" else 0)
                            cards.append(card)
                            summaries[mode,win,rule].append(card)
            history.append(target)
        result = {}
        for (mode,win,rule),records in summaries.items():
            delta = [r["loss_delta"] for r in records]
            v = dict(delta=float(np.mean(delta)),later_delta=float(np.mean(delta[28:])),
                     empty_source_targets=sum(r["empty_sources"]>0 for r in records))
            if win==3 and rule=="hold_empty":
                v["matches_supplied_precision"] = abs(v["delta"]-BENCH[game][BASE.index(mode)]) <= .000005
                unary = np.array([r["unary_delta"] for r in records])
                diff = delta-unary
                v.update(unary_delta=float(unary.mean()),joint_minus_unary=float(diff.mean()),
                         joint_minus_unary_ci=interval(diff,blocks(44,SEED)),
                         later_joint_minus_unary=float(diff[28:].mean()))
            result[f"{mode}_w{win or 'all'}_{rule}"] = v
        results[game] = result
    table("boundary_audit.csv",cards)
    save("boundary_audit.json",results)


if __name__=="__main__":
    run()
