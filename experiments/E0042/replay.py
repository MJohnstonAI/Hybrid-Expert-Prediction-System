"""Historical Main-only replay. Does not write forecasts or modify any ledger."""
from collections import defaultdict
import argparse
import json
import math
from pathlib import Path
import random
import statistics
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E0030"))
from prototype import Mixture, SEED, SubsetModel, forecast
from k13_scoring import freeze_k13

NUMBERS = range(1, 51)
ODDS = 0.8


def cutoff(marginals):
    scores = [round(p, 14) for p in marginals]
    threshold = sorted(scores, reverse=True)[12]
    above = {n for n, p in enumerate(scores, 1) if p > threshold}
    tied = {n for n, p in enumerate(scores, 1) if p == threshold}
    return above, tied, 13 - len(above)


def basket(marginals, priority):
    above, tied, seats = cutoff(marginals)
    return sorted(above.union([n for n in priority if n in tied][:seats]))


class AveragedGroup:
    """Average the normalized 13-member discount fields over a cutoff tie."""

    def __init__(self, above, tied, seats, hard_group, hard_field):
        self.above, self.tied, self.seats = above, tied, seats
        self.z = hard_field.z
        inside = next(iter(hard_group))
        outside = next(n for n in NUMBERS if n not in hard_group)
        p_in, p_out = (hard_field.marginals[n - 1] for n in (inside, outside))
        p_tied = p_out + (p_in - p_out) * seats / len(tied)
        self.marginals = [p_in if n in above else p_tied if n in tied else p_out for n in NUMBERS]

    def probability(self, line):
        known = len(self.above.intersection(line))
        b = len(self.tied.intersection(line))
        m, s = len(self.tied), self.seats
        ways = math.comb(m, s)
        return sum(math.comb(b, j) * math.comb(m - b, s - j) / ways * ODDS ** (known + j)
                   for j in range(max(0, s - (m - b)), min(b, s) + 1)) / self.z


def prefix_fields(rows, seed_offset=0, with_recency_update=False):
    """Yield each pre-reveal state, including the next unobserved draw."""
    logs = [math.log(p) for p in (0.8, 0.1, 0.1)]
    tilt_log_odds = 0.0
    for t in range(5, len(rows) + 1):
        components, base, _ = forecast(rows[:t], logs)
        priority = random.Random(SEED + t + seed_offset).sample(NUMBERS, 50)
        core = set(basket(base.marginals, priority))
        hard = SubsetModel([ODDS if n in core else 1 for n in NUMBERS])
        above, tied, seats = cutoff(base.marginals)
        averaged = hard
        if seats < len(tied):
            averaged = AveragedGroup(above, tied, seats, core, hard)
        fields = dict(zip(("uniform", "frequency", "recent5"), components))
        fields.update(incumbent=base, hard=Mixture([base, hard], [.5, .5]),
                      averaged=Mixture([base, averaged], [.5, .5]))
        if with_recency_update:
            recent = fields["recent5"]
            tilted = SubsetModel([w * (ODDS if n in core else 1)
                                  for n, w in enumerate(recent.weights, 1)])
            tilt_share = 1 / (1 + math.exp(-tilt_log_odds))
            fields["recency_update"] = Mixture([recent, tilted], [1 - tilt_share, tilt_share])
        yield fields, priority, seats < len(tied)
        if t == len(rows):
            return
        line = rows[t]["main_numbers"]
        logs = [old + math.log(model.probability(line)) for old, model in zip(logs, components)]
        if with_recency_update:
            tilt_log_odds += math.log(tilted.probability(line) / recent.probability(line))


def replay(rows, seed_offset=0, with_recency_update=False):
    records = defaultdict(list)
    split_count = 0
    states = prefix_fields(rows, seed_offset, with_recency_update)
    for target, (fields, priority, split) in zip(rows[5:], states):
        split_count += split
        frozen = {name: freeze_k13(basket(model.marginals, priority), model.marginals)
                  for name, model in fields.items()}
        line = target["main_numbers"]
        for name, model in fields.items():
            f = frozen[name]
            above, tied, seats = cutoff(model.marginals)
            tie_hits = len(above.intersection(line)) + len(tied.intersection(line)) * seats / len(tied)
            records[name].append(dict(date=target["draw_date"], basket=f["basket"],
                                      hits=len(set(f["basket"]).intersection(line)),
                                      tie_hits=tie_hits, expected=f["expected_hits"],
                                      loss=-math.log(model.probability(line))))
    return records, split_count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed-check", action="store_true", help="Also run the post-hoc 64-priority diagnostic")
    parser.add_argument("--recency-followup", action="store_true", help="Include the separately declared second model")
    args = parser.parse_args()
    rows = [json.loads(s) for s in (ROOT / "data/draw_history.jsonl").read_text().splitlines()]
    rows = [r for r in rows if "2026-06-02" <= r["draw_date"] <= "2026-12-04"]
    assert [r["draw_id"] for r in rows] == list(range(1, 55))
    assert [r["draw_date"] for r in rows] == sorted({r["draw_date"] for r in rows})
    records, split = replay(rows, with_recency_update=args.recency_followup)
    null = math.log(math.comb(50, 5))
    print("incumbent cutoff split on", split, "of 49 targets")
    for name, series in records.items():
        hits = [r["hits"] for r in series]
        print(name, dict(hits=sum(hits), expected=sum(r["expected"] for r in series),
                         tie_averaged_hits=sum(r["tie_hits"] for r in series),
                         at_most_one=sum(h <= 1 for h in hits), four_plus=sum(h >= 4 for h in hits),
                         full=hits.count(5), mean_loss_delta=statistics.mean(r["loss"] - null for r in series),
                         dec_hits=hits[-2:], dec_loss_delta=[r["loss"] - null for r in series[-2:]]))
    n = len(records["hard"])
    starts = np.random.default_rng(20261205).integers(n, size=(10000, math.ceil(n / 4)))
    idx = ((starts[:, :, None] + np.arange(4)) % n).reshape(10000, -1)[:, :n]
    challengers = ["averaged", "recency_update"] if args.recency_followup else ["averaged"]
    for challenger in challengers:
        for control in ("hard", "recent5"):
            for metric in ("hits", "loss"):
                delta = np.array([a[metric] - b[metric] for a, b in zip(records[challenger], records[control])])
                print(challenger, "minus", control, metric, delta.mean(), np.quantile(delta[idx].mean(axis=1), [.025, .975]))
    original = records["hard"]
    print("targets 9-52 original discount hits:", sum(r["hits"] for r in original[3:47]))
    print("changed baskets:", sum(a["basket"] != b["basket"] for a,b in zip(original, records["averaged"])))
    if args.seed_check:
        totals, losses = defaultdict(list), defaultdict(list)
        for j in range(1, 65):
            alternate, _ = replay(rows, seed_offset=1000*j, with_recency_update=args.recency_followup)
            for name, series in alternate.items():
                totals[name].append(sum(r["hits"] for r in series))
                losses[name].append(statistics.mean(r["loss"] - null for r in series))
        for name, hits in totals.items():
            print("64 priorities", name, statistics.mean(hits), np.quantile(hits, [.05, .95]),
                  "mean loss delta", statistics.mean(losses[name]))


if __name__ == "__main__":
    main()
