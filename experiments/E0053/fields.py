"""Standalone extracts of HEPS E0030 prototype and E0042 replay at a18598a. No training at import."""
from collections import Counter
import math, random
N, M, SEED = 50, 5, 20260905
def elementary(weights, degree):
    e = [1.0] + [0.0] * degree
    for w in weights:
        for j in range(degree, 0, -1):
            e[j] += w * e[j - 1]
    return e


class SubsetModel:
    """Exactly normalized product-weight law on fixed-cardinality subsets."""
    def __init__(self, weights, size=5):
        if len(weights) < size or size < 1 or any(w <= 0 or not math.isfinite(w) for w in weights):
            raise ValueError("positive finite weights and feasible subset size required")
        self.weights, self.size = tuple(weights), size
        self.z = elementary(weights, size)[size]
        self.marginals = [
            w * elementary(weights[:i] + weights[i + 1:], size - 1)[size - 1] / self.z
            for i, w in enumerate(weights)
        ]
        self.suffix = [elementary(weights[i:], size) for i in range(len(weights) + 1)]

    def probability(self, line):
        if len(line) != self.size or len(set(line)) != self.size or any(n < 1 or n > len(self.weights) for n in line):
            raise ValueError("illegal line")
        return math.prod(self.weights[n - 1] for n in line) / self.z

    def sample(self, rng):
        left, chosen = self.size, []
        for i, w in enumerate(self.weights):
            if not left:
                break
            p = w * self.suffix[i + 1][left - 1] / self.suffix[i][left]
            if len(self.weights) - i == left or rng.random() < p:
                chosen.append(i + 1)
                left -= 1
        assert left == 0
        return tuple(chosen)

    def slots(self):
        return [[
            elementary(self.weights[:i], j)[j] * self.weights[i]
            * elementary(self.weights[i + 1:], self.size - j - 1)[self.size - j - 1] / self.z
            for i in range(len(self.weights))
        ] for j in range(self.size)]


class Mixture:
    def __init__(self, models, weights):
        self.models, self.weights = models, weights
        self.marginals = [sum(a * m.marginals[i] for a, m in zip(weights, models)) for i in range(N)]

    def probability(self, line):
        return sum(a * m.probability(line) for a, m in zip(self.weights, self.models))

    def sample(self, rng):
        model = rng.choices(self.models, weights=self.weights, k=1)[0]
        return model.sample(rng)


def forecast(history, log_weights):
    """Consumes previous draws only; target outcomes are not an argument."""
    cumulative = Counter(n for row in history for n in row["main_numbers"])
    recent = Counter(n for row in history[-5:] for n in row["main_numbers"])
    models = [SubsetModel([1.0] * N)] + [
        SubsetModel([1 + counts[n] / 10 for n in range(1, N + 1)])
        for counts in (cumulative, recent)
    ]
    scale = max(log_weights)
    raw = [math.exp(x - scale) for x in log_weights]
    posterior = [x / sum(raw) for x in raw]
    effective = [0.5 + 0.5 * posterior[0], 0.5 * posterior[1], 0.5 * posterior[2]]
    return models, Mixture(models, effective), posterior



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



