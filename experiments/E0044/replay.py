"""Historical E0044 replay, never a prediction writer. Run from repo root."""
import csv
import json
import math
import random
import subprocess
import sys
from functools import lru_cache
from heapq import heappop, heappush
from itertools import combinations
from pathlib import Path

import numpy as np

from packing import template

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments.E0039.prospective import incumbent as inc, ledger
from scripts.johnson_portfolio_optimizer import greedy_johnson_cover

N = inc.TOTAL
NUM = range(1, 51)
CODE = np.array(template())
ORDER = np.argsort(-np.bincount(CODE.ravel()), kind="stable")
MOVES = [(i, j) for i in range(14) for j in range(i+1, 50)]
PERM = np.tile(np.arange(50), (len(MOVES), 1))
for row, (i, j) in zip(PERM, MOVES):
    row[i], row[j] = j, i


def rank(field, priority):
    return sorted(priority, key=lambda n: -round(float(field.marginals[n-1]), 14))


def fields_for(game, history, logs):
    """E0039 fixed protocol. No target argument, no writes or simulated timestamps."""
    simple, base, _ = inc.forecast(history, logs)
    priority = random.Random(inc.SEED + len(history) + 100000*(game == "XTRA")).sample(NUM, 50)
    if game == "Main":
        group = set(rank(base, priority)[:13])
        odds = .8
    else:
        group = set(NUM) - {n for r in history[-8:] for n in r["main_numbers"]}
        odds = 1.25
    residual = inc.SubsetModel([odds if n in group else 1 for n in NUM])
    fields = dict(zip(("uniform", "frequency", "RECENT5"), simple))
    fields["E0030"] = base
    fields["E0039"] = inc.Mixture([base, residual], [.5, .5])
    return fields, priority


def components(m, scale=1.):
    if isinstance(m, inc.Mixture):
        for child, weight in zip(m.models, m.weights):
            yield from components(child, scale*weight)
    else:
        yield scale, m


def best_sum(model, exact=False, budget=20):
    """Top distinct center sum for one product measure via monotone rank tuples."""
    w = sorted(model.weights, reverse=True)
    total = sum(w)
    heap, seen = [], set()

    def offer(key):
        if key in seen:
            return
        seen.add(key)
        v = [w[i] for i in key]
        p = math.prod(v)/model.z
        if not exact:
            p *= 1 + (total-sum(v))*sum(1/x for x in v)
        heappush(heap, (-p, key))

    offer(tuple(range(5)))
    bound = 0.
    for _ in range(budget):
        neg, key = heappop(heap)
        bound -= neg
        for j in range(5):
            if key[j]+1 < (key[j+1] if j < 4 else len(w)):
                offer(key[:j] + (key[j]+1,) + key[j+1:])
    return bound


def upper(field, exact=False):
    return min(1., sum(scale*best_sum(m, exact) for scale, m in components(field)))


def packed_mass(field, lines):
    """Sum distinct balls. Only valid on permutations of the code."""
    out = 0.
    for scale, m in components(field):
        w = np.asarray(m.weights)
        a = w[lines-1]
        factor = 1 + (w.sum()-a.sum(axis=-1))*(1/a).sum(axis=-1)
        out += scale*(a.prod(axis=-1)*factor).sum(axis=-1)/m.z
    return out


def labels(ranking):
    x = np.array(ranking)
    x[ORDER] = ranking[:14]
    return x


def slate(x):
    return [tuple(sorted(line)) for line in x[CODE].tolist()]


def optimize(field, ranking):
    x = labels(ranking)
    start = current = float(packed_mass(field, x[CODE]))
    trace = []
    for _ in range(20):
        values = packed_mass(field, x[PERM[:, :14]][:, CODE])
        # Treat machine-roundoff differences as ties, in label order.
        idx = int(np.argmax(values >= values.max()-1e-17))
        if values[idx] <= current + 1e-14:
            break
        x = x[PERM[idx]]
        current = float(values[idx])
        trace.append(MOVES[idx])
    return slate(x), dict(start=start, final=current, moves=trace)


@lru_cache(None)
def johnson(k):
    return greedy_johnson_cover(tuple(range(k)), 20, "four_plus_first").selected_lines


def greedy(pool):
    ordered = sorted(pool)
    return [tuple(ordered[i] for i in line) for line in johnson(len(pool))]


def union_mass(field, lines):
    states = np.array(sorted(inc.coverage(lines)))
    exact = np.array(lines)
    def mass(a):
        return float(sum(s*np.asarray(m.weights)[a-1].prod(axis=1).sum()/m.z
                         for s, m in components(field)))
    return len(states), mass(states), mass(exact)


def freeze(game, history, fields, priority, node):
    model = fields["E0039"]
    ranking = rank(model, priority)
    top = sorted(ranking[:13])
    request = dict(hist=[r["main_numbers"] for r in history], pool=top, g=int(game=="XTRA"))
    node.stdin.write(json.dumps(request)+"\n")
    node.stdin.flush()
    mjdo = list(map(tuple, json.loads(node.stdout.readline())))
    assert set().union(*mjdo) <= set(top)
    chosen, audit = optimize(model, ranking)
    support = sorted(set().union(*chosen))
    audit.update(bound4=upper(model), bound5=upper(model, True),
                 group_max_count=sum(w == max(model.models[1].weights)
                                     for w in model.models[1].weights))
    arms = {"code": chosen, "J_same": greedy(support), "J14": greedy(ranking[:14]),
            "J13": greedy(top), "MJDO13": mjdo}
    for key in ("uniform", "RECENT5", "E0030"):
        arms[key] = slate(labels(rank(fields[key], priority)))
    plans = {}
    for name, lines in arms.items():
        assert len(set(lines)) == len(lines) == 20
        assert all(tuple(sorted(set(line))) == line and len(line) == 5
                   and set(line) <= set(NUM) for line in lines)
        count, p4, p5 = union_mass(model, lines)
        assert count <= 4520 and p4 <= audit["bound4"]+1e-14 and p5 <= audit["bound5"]+1e-14
        if name == "code":
            assert count == 4520 and abs(p4-audit["final"]) < 1e-14
        plans[name] = dict(lines=lines, states=count, p4=p4, p5=p5)
    token = inc.digest([game, request["hist"], plans, audit])
    return plans, audit, token


def run(game):
    rows = [r for r in ledger(game) if r["draw_date"] <= "2026-12-11"]
    assert len(rows) == 56 and rows[-1]["draw_date"] == "2026-12-11"
    logs = list(map(math.log, [.8, .1, .1]))
    records = []
    with subprocess.Popen(["node", str(HERE/"mjdo.mjs")], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, text=True) as node:
        try:
            for t in range(5, len(rows)):
                history = rows[:t]
                fields, priority = fields_for(game, history, logs)
                if t >= 8:
                    plans, audit, token = freeze(game, history, fields, priority, node)
                target = rows[t]
                winner = target["main_numbers"]
                losses = {name: -math.log(m.probability(winner)) for name, m in fields.items()}
                if t >= 8:
                    for name, plan in plans.items():
                        lines = plan["lines"]
                        hits = [len(set(line).intersection(winner)) for line in lines]
                        pool = set().union(*lines)
                        records.append(dict(game=game, date=target["draw_date"], arm=name,
                                            freeze=token, winner=winner, k=len(pool),
                                            h=len(pool.intersection(winner)), best=max(hits),
                                            n4=sum(x >= 4 for x in hits), n5=hits.count(5),
                                            **plan, **audit, **{"loss_"+k:v for k,v in losses.items()}))
                logs = [a-losses[k] for a, k in zip(logs, ("uniform", "frequency", "RECENT5"))]
        finally:
            node.stdin.close()
    assert node.returncode == 0
    with (HERE/(game+".csv")).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        for row in records:
            writer.writerow({k: json.dumps(v, separators=(",", ":")) if isinstance(v, list)
                             else v for k, v in row.items()})


if __name__ == "__main__":
    for game in ("Main", "XTRA"):
        run(game)
