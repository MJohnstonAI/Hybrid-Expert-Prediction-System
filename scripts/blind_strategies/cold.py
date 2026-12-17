"""Cold / 'overdue' numbers: the K longest absent (ties -> lower count, then lower number). Field: inverse tilt."""
import math
from collections import Counter

NAME = "cold_overdue"


def predict(history, K):
    last = {}
    for i, r in enumerate(history):
        for v in r:
            last[v] = i
    c = Counter(v for r in history for v in r)
    basket = sorted(range(1, 51), key=lambda v: (last.get(v, -1), c[v], v))[:K]
    n = len(history)
    theta = [-math.log(((c[v] + 5.0) / (n + 50.0)) / 0.1) for v in range(1, 51)]
    return {"basket": basket, "theta": theta}
