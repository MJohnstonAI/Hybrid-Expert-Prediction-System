"""Verify fixed E0044 outcomes, refine bounds and summarize. No selection."""
import csv
import json
import math
from collections import defaultdict
from itertools import combinations

import numpy as np

from replay import HERE, N, inc, components, fields_for, ledger


def stratum_bound(field, favored, exact=False, budget=20):
    ceilings = np.zeros(6)
    feasible = []
    for scale, model in components(field):
        w = model.weights
        inside = sorted((v for i,v in enumerate(w, 1) if i in favored), reverse=True)
        outside = sorted((v for i,v in enumerate(w, 1) if i not in favored), reverse=True)
        feasible = range(max(0, 5-len(outside)), min(5, len(inside))+1)
        for r in feasible:
            v = inside[:r]+outside[:5-r]
            p = math.prod(v)/model.z
            if not exact:
                p *= 1 + (sum(w)-sum(v))*sum(1/x for x in v)
            ceilings[r] += scale*p
    return min(1., budget*max(ceilings[r] for r in feasible))


def check_small():
    class SmallMixture(inc.Mixture):
        # The E0030 initializer always builds 50 marginals. Only probability is needed here.
        def __init__(self, models, weights):
            self.models, self.weights = models, weights

    f = SmallMixture([inc.SubsetModel(w) for w in
                     ([1,2,1,3,2,1,4,5,2], [5,3,4,1,1,1,2,2,1])], [.6,.4])
    lines = list(combinations(range(1,10),5))
    exact = [f.probability(x) for x in lines]
    balls = [sum(p for x,p in zip(lines, exact) if len(set(x)&set(l)) >= 4) for l in lines]
    for g in (set(), {1,2}, {1,2,3,4}, set(range(1,10))):
        assert max(exact) <= stratum_bound(f,g,True,1)+1e-14
        assert max(balls) <= stratum_bound(f,g,False,1)+1e-14


def audit(game):
    with (HERE/(game+".csv")).open(encoding="utf-8") as f:
        groups = defaultdict(list)
        for r in csv.DictReader(f):
            groups[r["arm"]].append(r)
    assert len(groups) == 8 and all(len(a)==48 for a in groups.values())
    rows = ledger(game)[:56]
    logs = list(map(math.log, [.8,.1,.1]))
    cert = []
    for t in range(5,56):
        fields, _ = fields_for(game, rows[:t], logs)
        line = rows[t]["main_numbers"]
        if t >= 8:
            base = groups["code"][t-8]
            key = fields["E0039"]
            weights = key.models[1].weights
            favored = {i for i,w in enumerate(weights,1) if w == max(weights)}
            assert len(favored) == int(base["group_max_count"])
            for arm, data in groups.items():
                d = data[t-8]
                assert d["date"] == rows[t]["draw_date"] and d["freeze"] == base["freeze"]
                assert json.loads(d["winner"]) == line
                lines = json.loads(d["lines"])
                assert len({tuple(sorted(l)) for l in lines}) == len(lines) == 20
                pool = set().union(*lines)
                assert len(pool) == int(d["k"]) and len(pool & set(line)) == int(d["h"])
                hits = [len(set(l) & set(line)) for l in lines]
                assert max(hits) == int(d["best"]) and hits.count(5) == int(d["n5"])
                assert sum(h>=4 for h in hits) == int(d["n4"])
                for name, field in fields.items():
                    assert abs(math.log(field.probability(line))+float(d["loss_"+name])) < 1e-12
            c = dict(game=game, date=base["date"], favored=len(favored))
            for j in ("4","5"):
                old = float(base["bound"+j])
                mass = float(base["p"+j])
                new = min(old,stratum_bound(key,favored,j=="5"))
                assert max(float(a[t-8]["p"+j]) for a in groups.values()) <= new+1e-14
                c.update({f"original{j}": old, f"upper{j}": new, f"mass{j}": mass,
                          f"ratio{j}": mass/new, f"headroom{j}": new-mass})
            cert.append(c)
        logs = [v+math.log(fields[k].probability(line))
                for v,k in zip(logs, ("uniform","frequency","RECENT5"))]
    return groups,cert


def summary(game, groups, cert):
    rng = np.random.default_rng(20261212)
    blocks = (rng.integers(48, size=(10000,12,1))+np.arange(4)).reshape(10000,48)%48
    def ci(x):
        lo,hi = np.quantile(x[blocks].mean(axis=1), [.025,.975])
        return f"{x.mean():+.6f} [{lo:+.6f}, {hi:+.6f}]"
    def v(key, data=groups["code"]):
        return np.array([float(r[key]) for r in data])
    def c(key):
        return v(key,cert)

    out = [f"## {game}", "", "| Field | Mean nats | E0039 minus field |",
           "|---|---:|---:|"]
    for name in ("uniform","frequency","RECENT5","E0030","E0039"):
        loss = v("loss_"+name)
        out.append(f"| {name} | {loss.mean():.7f} | {ci(v('loss_E0039')-loss)} |")
    out += ["","| Arm | K | H counts 0–5 | Mean H | ≤1 | ≥4 | All 5 | Mean states | Mean U4 | Mean U5 | Draws 4+ | Draws 5 |",
            "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm,d in groups.items():
        h,b = v("h",d), v("best",d)
        hist = "/".join(str(sum(h==i)) for i in range(6))
        out.append(f"| {arm} | {v('k',d).mean():g} | {hist} | {h.mean():.4f} | {sum(h<=1)} | "
                   f"{sum(h>=4)} | {sum(h==5)} | {v('states',d).mean():.2f} | "
                   f"{v('p4',d).mean():.9f} | {v('p5',d).mean():.9f} | {sum(b>=4)} | {sum(b==5)} |")
    out += ["","| Comparator | Δ modeled U4 | Δ realized 4+ | Δ H |",
            "|---|---:|---:|---:|"]
    for arm,d in groups.items():
        if arm == "code":
            continue
        change = (v("best")>=4)*1. - (v("best",d)>=4)
        out.append(f"| {arm} | {ci(v('p4')-v('p4',d))} | {ci(change)} | {ci(v('h')-v('h',d))} |")
    out += ["","| Event | Original minimum | Refined minimum | Mean ratio | Mean headroom | Tightened draws |",
            "|---|---:|---:|---:|---:|---:|"]
    for j in ("4","5"):
        raw = c("mass"+j)/c("original"+j)
        r = c("ratio"+j)
        out.append(f"| {j} | {raw.min():.5%} | {r.min():.5%} | {r.mean():.5%} | "
                   f"{c('headroom'+j).mean():.10f} | {sum(r>raw+1e-12)} |")
    moves = [json.loads(d["moves"]) for d in groups["code"]]
    out += ["", f"Mean gain from label swaps {(v('final')-v('start')).mean():.10f}. "
            f"Targets with swaps {sum(bool(m) for m in moves)}/48. "
            f"Targets using an outside swap {sum(any(j>=14 for i,j in m) for m in moves)}/48. "
            f"Minimum favored class {min(c('favored')):g}.", ""]
    return "\n".join(out)


if __name__ == "__main__":
    check_small()
    results = ["# E0044 · Historical results", "",
               "48 draws per game, 960 actual lines per arm per game. U4 and U5 are unconditional "
               "union probabilities under the common E0039 law. Differences are code minus comparator "
               "unless labeled otherwise. Descriptive 95% paired block intervals. A zero-width "
               "interval can mean no discordant events. Never treat it as equivalence.", "",
               "Exact random support controls under IID are given by C(k,j)C(50−k,5−j)/N. "
               "The random twenty distinct full-space lines comparator averages "
               f"{1-math.comb(N-226,20)/math.comb(N,20):.10f} for 4+ and {20/N:.10f} for five. "
               "Divide states by N = 2,118,760 for each portfolio's uniform four-plus probability.", ""]
    for k in (13,14):
        h = [math.comb(k,j)*math.comb(50-k,5-j)/N for j in range(6)]
        results += [f"* K{k} mean H {k/10:.1f}, H≤1 {sum(h[:2]):.8f}, H≥4 {sum(h[4:]):.8f}, H=5 {h[5]:.8f}."]
    all_cert = []
    for lane in ("Main","XTRA"):
        groups, cert = audit(lane)
        results += ["", summary(lane,groups,cert)]
        all_cert.extend(cert)
    (HERE/"results.md").write_text("\n".join(results), encoding="utf-8", newline="\n")
    with (HERE/"certificates.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_cert[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(all_cert)
