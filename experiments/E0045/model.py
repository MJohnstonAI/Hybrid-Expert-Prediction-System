"""E0045 legal-line fields. Group membership and weights use numbers 1..50."""
import math
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from experiments.E0039.prospective import incumbent as inc, ledger

NUM = range(1, 51)
BASES = (1.25, 1., .8)


def order(field, priority):
    return sorted(priority, key=lambda n: -round(float(field.marginals[n-1]), 14))


def components(m):
    if isinstance(m, inc.Mixture):
        for weight, child in zip(m.weights, m.models):
            for scale, leaf in components(child):
                yield scale*weight, leaf
    else:
        yield 1., m


def partition(w, group):
    a, b = ([w[i-1] for i in range(1, len(w)+1) if (i in group) == side]
            for side in (True, False))
    return np.array(inc.elementary(a,5))*np.array(inc.elementary(b,5)[::-1])


def counts(field, group):
    return sum(scale*partition(m.weights, group)/m.z for scale,m in components(field))


class Conditional:
    """Multiply each product weight by q[r]/Z[r]. Zero only for impossible r."""
    def __init__(self, weights, group, q):
        self.weights = np.array(weights, float)
        self.inside = np.array([i in group for i in range(1,len(weights)+1)])
        z = partition(weights, group)
        assert np.all(q[z == 0] == 0)
        self.factor = np.divide(q, z, out=np.zeros(6), where=z>0)
        # Suppress one coordinate. The lost normalization is its inclusion probability.
        self.marginals = []
        for i in range(len(weights)):
            omitted = self.weights.copy()
            omitted[i] = 0.
            self.marginals.append(1.-float(partition(omitted, group) @ self.factor))
        assert abs(sum(self.marginals)-5) < 1e-10

    def probability(self, line):
        return float(masses(self, np.array([line]))[0])


def masses(field, lines):
    if isinstance(field, inc.Mixture):
        return sum(a*masses(m, lines) for a,m in components(field))
    idx = lines-1
    product = np.asarray(field.weights)[idx].prod(axis=1)
    if isinstance(field, Conditional):
        return product*field.factor[field.inside[idx].sum(axis=1)]
    return product/field.z


def age_ranks(history, group):
    last = {n:t for t,row in enumerate(history,1) for n in row["main_numbers"]}
    ages = [len(history)-last.get(n,0) for n in NUM]
    z = np.zeros(50)
    for side in (True, False):
        ids = [n-1 for n in NUM if (n in group)==side]
        if len(ids) <= 1:
            continue
        values = [ages[i] for i in ids]
        for i in ids:
            rank0 = sum(v<ages[i] for v in values)+(values.count(ages[i])-1)/2
            z[i] = rank0/(len(ids)-1)-.5
    return z


def forecast(game, history, logs, prior):
    simple, base, _ = inc.forecast(history, logs)
    priority = random.Random(inc.SEED+100000*(game=="XTRA")+len(history)).sample(NUM,50)
    if game == "Main":
        group = set(NUM)-set(order(base,priority)[:13])
        weights = [1. if i in group else .8 for i in NUM]
    else:
        group = set(NUM)-{i for r in history[-8:] for i in r["main_numbers"]}
        weights = [1.25 if i in group else 1. for i in NUM]
    original = inc.Mixture([base,inc.SubsetModel(weights)],[.5,.5])
    q = counts(original,group)
    z = age_ranks(history,group)
    arms = [Conditional(b**z,group,q) for b in BASES]
    fields = dict(zip(("uniform","frequency","RECENT5"),simple))
    fields.update(E0030=base,E0039=original,exchangeable=arms[1],
                  E0045=inc.Mixture(arms,prior.tolist()))
    return fields, priority, group, q, z
