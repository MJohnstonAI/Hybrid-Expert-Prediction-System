"""Prefix-only replay of the Main pair-distance combination model."""
import json
import math
import random
import statistics
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E0030"))
from prototype import forecast

SEED = 20261205
N = 50
PRIOR_PAIRS = 100


def pair_distances(line, labels):
    n = len(labels)
    gaps = (abs(labels[a - 1] - labels[b - 1]) for a, b in combinations(line, 2))
    return [min(gap, n - gap) for gap in gaps]


def density_ratio(distances, counts, n):
    """Probability of the line divided by uniform legal-line probability."""
    total = counts.total() + PRIOR_PAIRS
    ratios = []
    for d in distances:
        # Each vertex has two neighbors at d, except the antipode on an even circle.
        fair_share = (1 if 2 * d == n else 2) / (n - 1)
        ratios.append((counts[d] / fair_share + PRIOR_PAIRS) / total)
    return statistics.mean(ratios)


def paired_interval(deltas):
    rng = random.Random(SEED)
    n = len(deltas)
    means = []
    for _ in range(10000):
        sample = []
        while len(sample) < n:
            start = rng.randrange(n)
            sample.extend(deltas[(start + j) % n] for j in range(4))
        means.append(sum(sample[:n]) / n)
    means.sort()
    return [means[249], means[9749]]


def main():
    rows = [json.loads(line) for line in (ROOT / "data/draw_history.jsonl").read_text().splitlines()]
    rows = [r for r in rows if "2026-06-02" <= r["draw_date"] <= "2026-12-04"]
    assert len(rows) == 54 and [r["draw_id"] for r in rows] == list(range(1, 55))
    labels = list(range(1, N + 1))
    labelings = {"circle": labels, "shuffled": random.Random(SEED).sample(labels, N)}
    counts = {name: Counter() for name in labelings}
    logs = [math.log(w) for w in (0.8, 0.1, 0.1)]
    losses = {name: [] for name in ("uniform", "frequency", "recent5", "incumbent", *labelings)}
    for t, row in enumerate(rows):
        line = row["main_numbers"]
        distances = {name: pair_distances(line, mapping) for name, mapping in labelings.items()}
        if t >= 5:
            models, incumbent, _ = forecast(rows[:t], logs)
            component_logs = [math.log(m.probability(line)) for m in models]
            for name, logp in zip(("uniform", "frequency", "recent5"), component_logs):
                losses[name].append(-logp)
            losses["incumbent"].append(-math.log(incumbent.probability(line)))
            for name, gaps in distances.items():
                ratio = density_ratio(gaps, counts[name], N)
                losses[name].append(-component_logs[0] - math.log(ratio))
            logs = [old + logp for old, logp in zip(logs, component_logs)]
        for name, gaps in distances.items():
            counts[name].update(gaps)

    print(f"{len(losses['circle'])} Main targets. Means in nats per draw.")
    for name, series in losses.items():
        paired = [x - y for x, y in zip(losses["circle"], series)]
        print(name, "mean_loss", statistics.mean(series), "circle_minus_comparator", statistics.mean(paired))
        if name in ("uniform", "recent5"):
            print("paired 95% descriptive interval", paired_interval(paired))


if __name__ == "__main__":
    main()
