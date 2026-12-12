"""Run from repository root. Only writes the two E0043 discovery scorecards."""
import csv
import json
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

from model import NUMBERS, PairField, SIZES

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.E0030.prototype import (Mixture, SEED, SubsetModel, basket_mass,
                                        coverage, digest, forecast)
from scripts.johnson_portfolio_optimizer import greedy_johnson_cover

FILES = {"Main": "draw_history.jsonl", "XTRA": "powerball_xtra_history.jsonl"}


def ranking(field, priority):
    return sorted(priority, key=lambda n: -round(field.marginals[n-1], 14))


def hyper(m, b, s):
    for j in range(max(0, s-m+b), min(s, b)+1):
        yield j, math.comb(b, j)*math.comb(m-b, s-j)/math.comb(m, s)


class AveragedDiscount:
    """E0042 Main. Integrate the incumbent cutoff tie, including in tail masses."""
    def __init__(self, base, core, hard):
        scores = [round(p, 14) for p in base.marginals]
        cut = sorted(scores, reverse=True)[12]
        self.above = {n for n in NUMBERS if scores[n-1] > cut}
        self.tied = {n for n in NUMBERS if scores[n-1] == cut}
        self.m, self.s = len(self.tied), 13 - len(self.above)
        self.z = hard.z
        inside = hard.marginals[core[0]-1]
        outside = hard.marginals[next(n for n in NUMBERS if n not in core)-1]
        mid = outside + (inside-outside)*self.s/self.m
        self.marginals = [inside if n in self.above else mid if n in self.tied else outside
                          for n in NUMBERS]
        self.flags = np.array([[n in g for n in NUMBERS] for g in (self.above, self.tied)])
        self.factor = np.array([sum(w*.8**j for j, w in hyper(self.m, b, self.s))
                                for b in range(6)])

    def masses(self, lines):
        known, tied = self.flags[:, lines-1].sum(axis=2)
        return .8**known * self.factor[tied] / self.z

    def probability(self, line):
        return float(self.masses(np.array([line]))[0])

    def tail(self, basket, j):
        known = len(self.above.intersection(basket))
        b = len(self.tied.intersection(basket))
        return sum(w * discount_tail(len(basket), known+x, j)
                   for x, w in hyper(self.m, b, self.s))


@lru_cache(None)
def discount_tail(k, inside, j):
    # Symmetry reduces any hard group to its intersection count with B.
    group = set(range(1, inside+1)) | set(range(k+1, k+14-inside))
    field = SubsetModel([.8 if n in group else 1 for n in NUMBERS])
    return basket_mass(field, range(1, k+1), j)


def prefixes(rows, game):
    logs = list(map(math.log, (.8, .1, .1)))
    tilt = 0.
    for t in range(5, len(rows)):
        history = rows[:t]
        simple, base, _ = forecast(history, logs)
        seed = SEED + t + (100000 if game == "XTRA" else 0)
        priority = random.Random(seed).sample(NUMBERS, 50)
        core = ranking(base, priority)[:13]
        fields = dict(zip(("random", "frequency", "RECENT5"), simple))
        fields["E0030"] = base
        if game == "Main":
            hard = SubsetModel([.8 if n in core else 1 for n in NUMBERS])
            avg = AveragedDiscount(base, core, hard)
            fields["E0042_avg"] = Mixture([base, avg], [.5, .5])
            recent = simple[2]
            tilted = SubsetModel([a*b for a, b in zip(recent.weights, hard.weights)])
            share = 1/(1+math.exp(-tilt))
            fields["E0042_adapt"] = Mixture([recent, tilted], [1-share, share])
        else:
            seen = {n for row in history[-8:] for n in row["main_numbers"]}
            hard = SubsetModel([1 if n in seen else 1.25 for n in NUMBERS])
        fields["E0039"] = Mixture([base, hard], [.5, .5])
        if t >= 8:
            yield t, priority, fields
        line = rows[t]["main_numbers"]
        logs = [a + math.log(m.probability(line)) for a, m in zip(logs, simple)]
        if game == "Main":
            tilt += math.log(tilted.probability(line)/recent.probability(line))


def tail(field, basket, j):
    if isinstance(field, Mixture):
        return sum(w*tail(m, basket, j) for w, m in zip(field.weights, field.models))
    if isinstance(field, PairField):
        return sum(field.distribution(basket)[j:])
    if isinstance(field, AveragedDiscount):
        return field.tail(basket, j)
    return basket_mass(field, basket, j)


def masses(field, lines):
    if isinstance(field, Mixture):
        return sum(w*masses(m, lines) for w, m in zip(field.weights, field.models))
    if isinstance(field, SubsetModel):
        return np.asarray(field.weights)[lines-1].prod(axis=1) / field.z
    return field.masses(lines)


@lru_cache(None)
def template(k):
    # Ascending relabelling preserves intersections and the Johnson tie rule.
    report = greedy_johnson_cover(tuple(range(k)), min(20, math.comb(k, 5)),
                                  "four_plus_first")
    return report.selected_lines


def portfolio(basket):
    return [tuple(basket[i] for i in indices) for indices in template(len(basket))]


def freeze(history, priority, fields):
    pair = PairField(history)
    path, adaptive = pair.path(priority)
    ranks = {name: ranking(m, priority) for name, m in fields.items()}
    fields["pair"] = pair
    decisions = []
    for k in SIZES:
        b = path[k]
        for name, field in fields.items():
            basket = b["basket"] if name == "pair" else sorted(ranks[name][:k])
            lines = portfolio(basket)
            union = np.array(sorted(coverage(lines)))
            entry = dict(arm=name, k=k, adaptive=int(k == adaptive),
                         basket=" ".join(map(str, basket)), combinations=math.comb(k, 5),
                         exposure=len(lines), p4=tail(field, basket, 4), p5=tail(field, basket, 5),
                         union_states=len(union), line_p4=float(masses(field, union).sum()),
                         line_p5=float(masses(field, np.array(lines)).sum()))
            if name == "pair":
                for key in ("max4", "max5"):
                    entry[key] = b[key]
                for key in ("overlaps", "unrestricted"):
                    entry[key] = " ".join(map(str, b[key]))
                for key in ("p4", "p5"):
                    entry["retained_"+key] = b[key]/path[13][key]
                entry["random_p4_same_field"] = tail(pair, sorted(priority[:k]), 4)
                entry["random_p5_same_field"] = tail(pair, sorted(priority[:k]), 5)
            decisions.append((entry, basket, lines))
    return decisions


def load(game):
    path = ROOT / "data" / FILES[game]
    rows = [json.loads(s) for s in path.read_text(encoding="utf-8").splitlines()]
    rows = [r for r in rows if "2026-06-02" <= r["draw_date"] <= "2026-12-11"]
    dates = [r["draw_date"] for r in rows]
    assert len(rows) == 56 and dates == sorted(set(dates))
    assert dates[0] == "2026-06-02" and dates[-1] == "2026-12-11"
    assert all(len(set(r["main_numbers"]) & set(NUMBERS)) == 5
               and len(r["main_numbers"]) == 5 for r in rows)
    return rows


def replay(game):
    rows = load(game)
    records = []
    for t, priority, fields in prefixes(rows, game):
        decisions = freeze(rows[:t], priority, fields)
        # Logical replay boundary. The prefix plus frozen code reconstructs all fields.
        inputs = digest([(r["draw_date"], r["main_numbers"]) for r in rows[:t]])
        frozen = digest([game, inputs, priority, [(e, lines) for e, _, lines in decisions]])
        target = rows[t]
        winner = set(target["main_numbers"])
        for entry, basket, lines in decisions:
            hits = [len(winner.intersection(line)) for line in lines]
            loss = -math.log(fields[entry["arm"]].probability(target["main_numbers"]))
            records.append(dict(game=game, row=t+1, date=target["draw_date"],
                                winner=" ".join(map(str, sorted(winner))), freeze_sha256=frozen,
                                **entry, loss=loss, h=len(winner.intersection(basket)),
                                best=max(hits), lines4=sum(x >= 4 for x in hits),
                                lines5=hits.count(5)))
    with (HERE / (game+".csv")).open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(dict.fromkeys(k for r in records for k in r)),
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


if __name__ == "__main__":
    for lane in FILES:
        replay(lane)
