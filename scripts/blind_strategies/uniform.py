"""Control: a pseudo-random basket seeded only by the history (deterministic), uniform law."""
import random

NAME = "uniform_random"


def predict(history, K):
    seed = len(history) * 1_000_003 + sum(sum(r) * (i + 1) for i, r in enumerate(history))
    return {"basket": random.Random(seed).sample(range(1, 51), K), "theta": [0.0] * 50}
