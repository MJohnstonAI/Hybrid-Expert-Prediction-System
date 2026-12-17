"""Recency: most frequent in the last 5 draws (ties -> overall count, then lower number). Field: shrunk tilt."""
import math
from collections import Counter

NAME = "recent5"


def predict(history, K):
    recent = Counter(v for r in history[-5:] for v in r)
    total = Counter(v for r in history for v in r)
    basket = sorted(range(1, 51), key=lambda v: (-recent[v], -total[v], v))[:K]
    n = min(5, len(history))
    theta = [math.log(((recent[v] + 2.5) / (n + 25.0)) / 0.1) for v in range(1, 51)]
    return {"basket": basket, "theta": theta}
