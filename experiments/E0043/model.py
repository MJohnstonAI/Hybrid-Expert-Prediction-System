"""E0043. Exact selection for a mixture of row-centred pair kernels."""
from itertools import product
from math import comb

import numpy as np

NUMBERS = range(1, 51)
TOTAL = comb(50, 5)
SIZES = (13, 10, 7)
SLOPES = np.array(list(product(range(5), repeat=5)), dtype=np.int32)
PENALTY = 6 * (SLOPES * (SLOPES + 1)).sum(axis=1)


def null(k, j):
    return comb(k, j) * comb(50 - k, 5 - j) / TOTAL


def coefficient(k, j):
    return (comb(j, 2) / comb(k, 2) - 2*j*(5-j)/(k*(50-k))
            + comb(5-j, 2) / comb(50-k, 2))


def energy(k, overlaps):
    return (sum(12*comb(r, 2) - (k-1)*r for r in overlaps) / 60
            + comb(k, 2)*20/(49*48))


class PairField:
    marginals = [0.1] * 50

    def __init__(self, history):
        self.scenarios = [set(row["main_numbers"]) for row in history[-5:]]
        self.indicator = np.array([[i in a for i in NUMBERS] for a in self.scenarios],
                                  dtype=np.int32)

    def overlaps(self, basket):
        return [len(a.intersection(basket)) for a in self.scenarios]

    def probability(self, line):
        return (1 + energy(5, self.overlaps(line))) / TOTAL

    def masses(self, lines):
        r = self.indicator[:, lines - 1].sum(axis=2)
        return (1 + (r*(r-1)/2 - r/3).mean(axis=0) + 100/1176) / TOTAL

    def distribution(self, basket):
        k = len(basket)
        s = energy(k, self.overlaps(basket))
        return [null(k, j) * (1 + coefficient(k, j)*s) for j in range(6)]

    def optimum(self, k, priority):
        """Exact secant enumeration. Input is the eligible set in tie order."""
        scores = (12*SLOPES - (k-1)) @ self.indicator[:, np.array(priority)-1]
        values = np.partition(scores, -k, axis=1)[:, -k:].sum(axis=1) - PENALTY
        # Only tied maximizing slopes need their individual top-k sets resolved.
        best = scores[values == values.max()]
        choices = np.argsort(-best, axis=1, kind="stable")[:, :k]
        indices = min(map(tuple, np.sort(choices, axis=1)))
        return sorted(priority[i] for i in indices)

    def path(self, priority):
        pool, path = priority, {}
        for k in SIZES:
            basket = self.optimum(k, pool)
            best = basket if k == 13 else self.optimum(k, priority)
            p, bound = self.distribution(basket), self.distribution(best)
            path[k] = dict(basket=basket, overlaps=self.overlaps(basket),
                           p4=sum(p[4:]), p5=p[5], unrestricted=best,
                           max4=sum(bound[4:]), max5=bound[5])
            pool = [n for n in pool if n in basket]
        chosen = 13
        for k in SIZES[1:]:
            if any(path[k][key] < .9*path[13][key] for key in ("p4", "p5")):
                break
            chosen = k
        return path, chosen
