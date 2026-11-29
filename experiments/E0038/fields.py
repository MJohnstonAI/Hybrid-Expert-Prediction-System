"""Normalized subset-completion fields. Internal coordinates are zero-based."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import comb, fsum
import random

import numpy as np

N = 50
TOTAL = comb(N, 5)
DIRECTIONS = ("contraction", "expansion", "translation", "symmetric")
BASE = ("static", *DIRECTIONS)
COMP = {k: comb(N-k, 5-k) for k in (1, 2, 3)}


class Field:
    """Uniform mass plus a mixture of uniform completions of sparse edges."""
    def __init__(self, weights=None, alpha=100):
        weights = weights or {}
        assert alpha > 0 and all(w >= 0 for w in weights.values())
        self.total = alpha + fsum(weights.values())
        self.flat = alpha / self.total
        self.edges = {s: w / self.total for s, w in weights.items() if w}
        self.marg = np.zeros(N)
        base = self.flat * 0.1
        for s, w in self.edges.items():
            other = (5-len(s))/(N-len(s))
            base += w * other
            for i in s:
                self.marg[i] += w * (1-other)
        self.marg += base
        assert abs(self.marg.sum()-5) < 1e-10 and self.flat > 0

    def ratio(self, line):
        return self.flat + fsum(self.edges.get(s, 0) * TOTAL / COMP[k]
                                for k in (1, 2, 3) for s in combinations(line, k))

    @classmethod
    def mix(cls, fields):
        edges = Counter()
        for field in fields:
            edges.update(field.edges)
        return cls(edges, fsum(f.flat for f in fields))


@lru_cache(maxsize=None)
def neighbors(pair, mode, radius):
    a, b = pair
    dest = set()
    for d in range(1, radius+1):
        steps = {"contraction": ((d, 0), (0, -d)), "expansion": ((-d, 0), (0, d)),
                 "translation": ((d, d), (-d, -d)), "symmetric": ((d, -d), (-d, d)),
                 "asymmetric": ((d, 0), (-d, 0))}
        moves = (step for name in DIRECTIONS for step in steps[name]) if mode == "smooth" else steps[mode]
        dest.update((a+x, b+y) for x, y in moves if 0 <= a+x < b+y < N)
    return tuple(sorted(dest))


def index(draws, size):
    occurrences = defaultdict(list)
    for t, draw in enumerate(draws):
        for edge in combinations(draw, size):
            occurrences[edge].append(t)
    return occurrences


def active(occurrences, t, window):
    return {s: len(times)-1 for s, times in occurrences.items()
            if len(times) >= 2 and (window is None or t-times[-1] <= window)}


def spread(out, targets, weight):
    if targets:
        for q in targets:
            out[q] += weight / len(targets)


def transport(sources, mode, radius=3):
    if mode == "static":
        return sources
    out = Counter()
    for pair, weight in sources.items():
        spread(out, neighbors(pair, mode, radius), weight)
    return out


def previous_pair(pair, line):
    return min(combinations(line, 2), key=lambda q: (abs(q[0]-pair[0])+abs(q[1]-pair[1]), q))


def clip(x):
    return max(-3, min(3, x))


def legal_or_hold(pair, a, b):
    return (a, b) if 0 <= a < b < N else pair


def rewire(sources, rng):
    """Loopless multigraph; each accepted switch preserves both endpoint degrees."""
    edges = [s for s, w in sources.items() for _ in range(w)]
    if len(edges) >= 2:
        for _ in range(10 * len(edges)):
            i, j = rng.sample(range(len(edges)), 2)
            (a, b), (c, d) = edges[i], edges[j]
            if rng.randrange(2):
                c, d = d, c
            if a != d and c != b:
                edges[i], edges[j] = tuple(sorted((a, d))), tuple(sorted((c, b)))
    return Counter(edges)


def grid_name(mode, radius, window, alpha):
    return f"{mode}_r{radius}_w{window or 'all'}_a{alpha}"


def build(draws, seed):
    t = len(draws)
    obs = index(draws, 2)
    fields = {"uniform": Field()}
    for win in (1, 3, 8, None):
        src = active(obs, t, win)
        fields[grid_name("static", 3, win, 100)] = Field(src)
        for mode in DIRECTIONS:
            for r in (1, 2, 3):
                weights = transport(src, mode, r)
                for alpha in (25, 100, 400):
                    fields[grid_name(mode, r, win, alpha)] = Field(weights, alpha)
    src = active(obs, t, 3)
    get = lambda m: fields[grid_name(m, 3, 3, 100)]
    fields["dynamic"] = Field.mix([get(m) for m in DIRECTIONS])
    fields["integrated"] = Field.mix([get("static"), fields["dynamic"]])
    smoothed = transport(src, "smooth")
    fields["smooth"] = Field(smoothed)
    fields["two_step"] = Field(transport(smoothed, "smooth"))
    fields["asymmetric"] = Field(transport(src, "asymmetric"))
    counts = Counter(x for line in draws for x in line)
    recent = set(x for line in draws[-8:] for x in line)
    fields["frequency"] = Field({(i,): counts[i] for i in range(N)})
    fields["rare"] = Field({(i,): max(counts.values())-counts[i] for i in range(N)})
    fields["unseen8"] = Field({(i,): 5 for i in range(N) if i not in recent})
    extra = {name: Counter() for name in
             ("residual", "boundary", "velocity", "acceleration", "oscillation", "reversion", "time_diffusion", "graph_walk")}
    adj = defaultdict(Counter)
    for (a, b), weight in src.items():
        adj[a][b] = adj[b][a] = weight
    for pair, weight in src.items():
        a, b = pair
        last = obs[pair][-1]
        freq_a, freq_b = ((counts[i]+2)/(t+20) for i in pair)
        # Scale independent inclusion product to the distinct-pair IID co-inclusion.
        expected = t * freq_a * freq_b * (4/5)*(50/49)
        extra["residual"][pair] = max(0, weight+1-expected)
        old = previous_pair(pair, draws[last-1])
        older = previous_pair(old, draws[last-2]) if last >= 2 else old
        va, vb = a-old[0], b-old[1]
        for name, x, y in (("velocity", va, vb), ("acceleration", 2*va-old[0]+older[0], 2*vb-old[1]+older[1])):
            extra[name][legal_or_hold(pair, a+clip(x), b+clip(y))] += weight
        for name, delta in (("oscillation", va-vb), ("reversion", 17-(b-a))):
            mode = "expansion" if delta > 0 else "contraction"
            spread(extra[name], (neighbors(pair, mode, 3) or (pair,)) if delta else (pair,), weight)
        spread(extra["time_diffusion"], neighbors(pair, "smooth", min(3,t-last)), weight)
        for mode in DIRECTIONS:
            for dest in neighbors(pair, mode, 3):
                extra["boundary"][dest] += weight/24
            extra["boundary"][pair] += weight*(6-len(neighbors(pair, mode, 3)))/24
        # Two endpoints of a length-two weighted walk via either source endpoint.
        for center, other in ((a,b),(b,a)):
            choices = [(v,w) for v,w in adj[center].items() if v != other]
            denom = sum(w for _,w in choices)
            if not choices:
                extra["graph_walk"][pair] += weight/2
            for v,w in choices:
                extra["graph_walk"][tuple(sorted((v,other)))] += weight*w/(2*denom)
    fields.update({name: Field(w) for name,w in extra.items()})
    tri = active(index(draws, 3), t, 3)
    fields["triplet_static"] = Field(tri)
    for mode in ("triplet_translate", "triplet_deform"):
        out = Counter()
        for (a,b,c), w in tri.items():
            dest = [(a+d,b+d,c+d) if mode == "triplet_translate" else (a-d,b,c+d)
                    for d in (-3,-2,-1,1,2,3)]
            spread(out, [q for q in dest if 0 <= q[0] < q[1] < q[2] < N], w)
        fields[mode] = Field(out)
    rng = random.Random(seed)
    randomized = [rewire(src, rng) for _ in range(31)]
    for mode in ("static", *DIRECTIONS):
        fields["rewire_"+mode] = Field.mix([Field(transport(g,mode)) for g in randomized])
    return fields, obs, src
