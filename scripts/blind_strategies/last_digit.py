"""Last-digit patterns: favour numbers whose terminal digit was most common in the last 10 draws
(ties -> lower number). Each digit 0-9 owns exactly 5 of the numbers 1-50, so the fair rate is 0.1."""
import math
from collections import Counter

NAME = "hot_last_digit"


def predict(history, K):
    window = history[-10:]
    c = Counter(v % 10 for r in window for v in r)
    basket = sorted(range(1, 51), key=lambda v: (-c[v % 10], v))[:K]
    n = 5 * len(window)
    theta = [math.log(((c[v % 10] + 5.0) / (n + 50.0)) / 0.1) for v in range(1, 51)]
    return {"basket": basket, "theta": theta}
