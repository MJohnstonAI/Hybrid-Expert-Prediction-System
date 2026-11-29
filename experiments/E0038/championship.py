"""Exhaustive line rankings and frozen finite-budget decisions."""
from itertools import combinations
from math import comb
from pathlib import Path
import random
import sys

import numpy as np

from fields import N, TOTAL, grid_name

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"experiments/E0030"))
import prototype as incumbent


class Universe:
    def __init__(self):
        buf = bytearray()
        for line in combinations(range(N),5):
            buf.extend(line)
        self.lines = np.frombuffer(buf, dtype=np.uint8).reshape(-1,5)
        self.pair_ids = [self.lines[:,i].astype(np.uint16)*N + self.lines[:,j]
                         for i,j in combinations(range(5),2)]
        self.indices = np.arange(TOTAL, dtype=np.uint32)

    def full_pair(self, field):
        table = np.zeros(N*N)
        for (a,b), mass in field.edges.items():
            table[a*N+b] = mass*TOTAL/comb(48,3)
        ratios = np.full(TOTAL, field.flat)
        for ids in self.pair_ids:
            ratios += table[ids]
        return ratios

    def full_incumbent(self, mixture):
        ratios = np.zeros(TOTAL)
        for scale, model in zip(mixture.weights, mixture.models):
            weights = np.asarray(model.weights)
            part = np.full(TOTAL, scale*TOTAL/model.z)
            for col in self.lines.T:
                part *= weights[col]
            ratios += part
        return ratios

    def forecast(self, fields, mixture, seed, budget):
        priority = np.array(random.Random(seed).sample(range(N), N))
        def rank(marg):
            return priority[np.argsort(-np.round(np.array(marg)[priority],14),kind="stable")].tolist()
        static = fields[grid_name("static",3,3,100)]
        dyn = fields["dynamic"]
        core = rank(mixture.marginals)
        special = rank(dyn.marg)
        baskets = {"incumbent":core[:13], "static":rank(static.marg)[:13], "dynamic":special[:13]}
        for k in (12,11):
            baskets[f"core{k}"] = core[:k] + [n for n in special if n not in core[:k]][:13-k]
        baskets.update(full=None, random=None)
        base = self.full_incumbent(mixture)
        dynamic = self.full_pair(dyn)
        static_field = self.full_pair(static)
        hybrid = (base+dynamic)/2
        scores = {"incumbent":base, "static":static_field, "dynamic":dynamic,
                  "core12":hybrid, "core11":hybrid, "full":dynamic, "random":np.ones(TOTAL)}
        for score in (base, dynamic, static_field, hybrid):
            assert score.min() > 0 and abs(score.mean()-1) < 1e-10
        # Reproducible permutation of unique 32-bit line IDs used only in ties.
        tie = self.indices ^ np.uint32(seed)
        tie = (tie ^ (tie >> 16))*np.uint32(0x7feb352d)
        tie = (tie ^ (tie >> 15))*np.uint32(0x846ca68b)
        tie ^= tie >> 16
        arms = {}
        for name, basket in baskets.items():
            ratios = scores[name]
            if basket is None:
                pool = np.arange(TOTAL)
            else:
                eligible = np.zeros(N, bool)
                eligible[basket] = True
                mask = eligible[self.lines[:,0]]
                for col in self.lines.T[1:]:
                    mask &= eligible[col]
                pool = np.flatnonzero(mask)
                assert len(pool) == 1287
            slate, candidates = [], pool
            for j in range(budget):
                values = ratios[candidates]
                plateau = candidates[np.abs(values-values.max()) <= 1e-12]
                best = plateau[tie[plateau].argmin()]
                line = self.lines[best]
                slate.append(tuple(int(n) for n in line))
                if j+1 < budget:
                    in_line = np.zeros(N, np.uint8)
                    in_line[line] = 1
                    considered = self.lines[candidates]
                    overlap = sum(in_line[col] for col in considered.T)
                    candidates = candidates[overlap<=2]
            arms[name] = (basket, slate, ratios, None if basket is None else ratios[pool])
        return arms


def percentile(ratios, value):
    return float((np.count_nonzero(ratios < value-1e-12)
                  + 0.5*np.count_nonzero(np.abs(ratios-value)<=1e-12))/len(ratios))


def score_arms(arms, target, fields, mixture):
    # Lexicographic index of sorted five-set in the complete universe.
    idx = TOTAL-1-sum(comb(N-1-x,5-i) for i,x in enumerate(target))
    winner = set(target)
    baseline = set(arms["incumbent"][0])
    marg = np.array(mixture.marginals)
    dynamic = fields["dynamic"].marg
    predictions = {"incumbent":marg, "static":fields[grid_name("static",3,3,100)].marg,
                   "dynamic":dynamic, "core12":(marg+dynamic)/2, "core11":(marg+dynamic)/2,
                   "full":dynamic, "random":np.full(N,.1)}
    rows = []
    truth = np.zeros(N)
    truth[list(target)] = 1
    for name, (basket, slate, ratios, restricted) in arms.items():
        seats = set(basket or [])
        hits = len(seats & winner) if basket is not None else None
        value = ratios[idx]
        if name in ("dynamic","full"):
            assert abs(value-fields["dynamic"].ratio(target))<1e-10
        if name == "incumbent":
            assert abs(value-mixture.probability([x+1 for x in target])*TOTAL)<1e-10
        matches = [len(set(line) & winner) for line in slate]
        rows.append(dict(arm=name, basket=None if basket is None else [x+1 for x in basket],
                         slate=[[x+1 for x in line] for line in slate], line_matches=matches,
                         best=max(matches), hits=hits, rescued=None if basket is None else len((seats-baseline)&winner),
                         displaced=None if basket is None else len((baseline-seats)&winner),
                         log_loss=float(np.log(TOTAL/value)), brier=float(np.mean((predictions[name]-truth)**2)),
                         full_percentile=percentile(ratios,value),
                         basket_percentile=percentile(restricted,value) if hits==5 else None))
    return rows
