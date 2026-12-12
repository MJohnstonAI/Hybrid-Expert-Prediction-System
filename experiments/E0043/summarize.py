"""Summarize archived scorecards without rerunning selection."""
import csv
from collections import Counter
from math import comb, log

import numpy as np

from model import SIZES, TOTAL, null
from replay import HERE, FILES, portfolio


def table(rows):
    keys = list(rows[0])
    def row(items):
        return "| " + " | ".join(map(str, items)) + " |"
    return "\n".join([row(keys), row(["---"]*len(keys))] + [row(r.values()) for r in rows])


def summarize(game):
    with (HERE / (game+".csv")).open(encoding="utf-8") as f:
        data = list(csv.DictReader(f))
    arms = list(dict.fromkeys(r["arm"] for r in data))
    assert len(data) == 48*len(arms)*3
    rng = np.random.default_rng(20261212)
    idx = (rng.integers(48, size=(10000, 12, 1)) + np.arange(4)).reshape(10000, 48) % 48
    def interval(x):
        lo, hi = np.quantile(x[idx].mean(axis=1), [.025, .975])
        return f"{x.mean():+.5f} [{lo:+.5f}, {hi:+.5f}]"

    scores, results, pairs, costs = [], [], [], []
    for size in (*SIZES, "A"):
        block = [r for r in data if (r["adaptive"] == "1" if size == "A" else r["k"] == str(size))]
        groups = {arm: [r for r in block if r["arm"] == arm] for arm in arms}
        def v(arm, key):
            return np.array([float(r[key]) for r in groups[arm]])
        h, loss = v("pair", "h"), v("pair", "loss")
        ks = v("pair", "k").astype(int).tolist()
        for arm, rows in groups.items():
            assert [int(r["row"]) for r in rows] == list(range(9, 57))
            assert [int(r["k"]) for r in rows] == ks
            for r in rows:
                basket = list(map(int, r["basket"].split()))
                win = set(map(int, r["winner"].split()))
                assert len(set(basket)) == int(r["k"])
                assert len(win.intersection(basket)) == int(r["h"])
                hits = [len(win.intersection(line)) for line in portfolio(basket)]
                assert max(hits) == int(r["best"]) <= int(r["h"])
                assert int(r["lines4"]) == sum(j >= 4 for j in hits)
                assert int(r["lines5"]) == hits.count(5)
                for j in (4, 5):
                    assert 0 < float(r[f"line_p{j}"]) <= float(r[f"p{j}"]) + 1e-12
            x, ll = v(arm, "h"), v(arm, "loss")
            if size == 13:
                scores.append(dict(arm=arm, nats=f"{ll.mean():.7f}",
                                   minus_IID=f"{ll.mean()-log(TOTAL):+.7f}",
                                   pair_minus_arm=interval(loss-ll)))
            def mass(key):
                return f"{v(arm, key).mean():.8f}"
            results.append(dict(K=size, arm=arm, H="/".join(str(sum(x == j)) for j in range(6)),
                                mean=f"{x.mean():.3f}", cat=sum(x <= 1), ge3=sum(x >= 3),
                                ge4=sum(x >= 4), all5=sum(x == 5), F4=mass("p4"), F5=mass("p5"),
                                boards=int(v(arm, "exposure").sum()), win4=sum(v(arm, "best") >= 4),
                                win5=sum(v(arm, "best") == 5), U4=mass("line_p4"), U5=mass("line_p5")))
            if arm != "pair":
                pairs.append(dict(K=size, control=arm, delta_H=interval(h-x),
                                  delta_4=interval((h >= 4)*1. - (x >= 4)),
                                  delta_5=interval((h == 5)*1. - (x == 5))))
        assert np.allclose(v("random", "loss"), log(TOTAL))
        assert np.allclose(v("random", "line_p4"), v("random", "union_states")/TOTAL)
        assert np.allclose(v("random", "line_p5"), v("random", "exposure")/TOTAL)
        for j in (4, 5):
            p, bound = v("pair", f"p{j}"), v("pair", f"max{j}")
            assert np.all(p <= bound + 1e-12)
            retained = v("pair", f"retained_p{j}")
            costs.append(dict(K=size, event=f"F{j}", mean_combinations=f"{v('pair','combinations').mean():.1f}",
                              mean_retained=f"{retained.mean():.3%}",
                              max_possible_retained=f"{(bound*retained/p).max():.3%}",
                              nesting_loss=f"{(bound-p).mean():.9f}",
                              vs_seeded=f"{(p-v('pair',f'random_p{j}_same_field')).mean():+.9f}"))
    counts = dict(Counter(ks))
    return f"""
## {game}

48 targets. Adaptive K counts {counts}. A denotes paired comparisons
at those same realized sizes. Each loss is counted once per draw.

{table(scores)}

{table(results)}

### Compression

{table(costs)}

### Paired differences from controls

{table(pairs)}
"""


if __name__ == "__main__":
    nulls = []
    for k in SIZES:
        p = [null(k, j) for j in range(6)]
        nulls.append(dict(K=k, combinations=comb(k, 5), mean=k/10,
                          cat=f"{sum(p[:2]):.8f}", F4=f"{sum(p[4:]):.8f}",
                          F5=f"{p[5]:.8f}", expected4=f"{48*sum(p[4:]):.4f}",
                          expected5=f"{48*p[5]:.4f}"))
    report = """# E0043 · Matched discovery scorecards

Exact uniform basket probabilities and expected counts over 48 draws per lane.

""" + table(nulls) + """

H gives draw counts for 0/1/2/3/4/5 coordinates. Cat means H≤1.
ge3, ge4 and all5 count draws. F4/F5 are mean modeled basket probabilities.
Boards are actual distinct lines summed over draws. win4/win5 count draws
with at least one 4+/5 line. U4/U5 give mean modeled full-space portfolio
union probabilities. The random row uses the uniform law for those masses
and one seeded basket for outcomes. All probabilities are fractions.

Compression retention uses each target's own pair K13 denominator.
Max possible retained is the largest unrestricted ratio across targets.
Nesting loss is mean unrestricted minus nested probability. vs_seeded
compares selected minus seeded baskets scored under the same pair law.

Paired differences are pair minus comparator with descriptive 95% circular
block intervals (four draws, 10,000 resamples). delta_4 and delta_5 are
acquisition rate differences. An all-zero empirical interval can simply
mean no discordant cases were available to resample. No multiplicity
adjustment or inference of equivalence.
"""
    report += "".join(summarize(game) for game in FILES)
    (HERE / "results.md").write_text(report, encoding="utf-8", newline="\n")
