"""Validate and summarize the two archived E0045 scorecards."""
import json
import math

import numpy as np

from model import HERE, inc, ledger


def report(game, bands):
    rolls = [json.loads(s) for s in (HERE/(game+".jsonl")).read_text().splitlines()]
    rows = ledger(game)
    assert len(rolls)==48
    running = {"E0039":0., "E0045":0.}
    trace = ["| Date | Realized count | Composition bits | E0039 identity LR | E0045 identity LR |",
             "|---|---:|---:|---:|---:|"]
    for t,d in enumerate(rolls,8):
        assert d["prefix"]==inc.digest(rows[:t]) and d["win"]==rows[t]["main_numbers"]
        assert d["freeze"]==inc.digest({k:d[k] for k in
            ("game","t","prefix","group","q","z","prior","logs","plans")})
        assert abs(sum(d["q"])-1)<1e-10
        if t>8:
            assert d["prior"]==rolls[t-9]["posterior"]
        for key in running:
            running[key] += d["identity"][key]
        trace.append(f"| {d['date']} | {d['r']} | {d['composition']:.5f} | "
                     f"{2**running['E0039']:.5f} | {2**running['E0045']:.5f} |")
        for arm,plans in d["plans"].items():
            for k,p in plans.items():
                y = d["outcomes"][arm][k]
                assert len(p["pool"])==int(k)
                assert y["h"]==len(set(p["pool"]).intersection(d["win"]))
                assert y["best"]==max(len(set(line).intersection(d["win"])) for line in p["lines"])
    rng = np.random.default_rng(20261212)
    idx = (rng.integers(48,size=(10000,12,1))+np.arange(4)).reshape(10000,48)%48
    def ci(x):
        a,b = np.quantile(x[idx].mean(axis=1),[.025,.975])
        return f"{x.mean():+.6f} [{a:+.6f}, {b:+.6f}]"
    def loss(arm):
        return np.array([r["loss"][arm] for r in rolls])
    out = [f"## {game}","", "Mean composition bits "+ci(np.array([r["composition"] for r in rolls])),""]
    for key in running:
        x = np.array([r["identity"][key] for r in rolls])
        out.append(f"* {key} identity bits {ci(x)}. Total {x.sum():+.4f}. "
                   f"Permutation 2.5%, median, 97.5% totals {', '.join(f'{v:.4f}' for v in bands[key])}.")
    out += ["","| Arm | Nats | E0045 minus arm |","|---|---:|---:|"]
    for arm in rolls[0]["loss"]:
        out.append(f"| {arm} | {loss(arm).mean():.7f} | {ci(loss('E0045')-loss(arm))} |")
    out += ["","| K | Arm | H counts 0 to 5 | Mean H | ≤1 | ≥4 | All 5 | 4+ draws | 5 draws | U4 | U5 |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k in ("13","14"):
        for arm in rolls[0]["loss"]:
            y = [r["outcomes"][arm][k] for r in rolls]
            h = [a["h"] for a in y]
            best = [a["best"] for a in y]
            hist = "/".join(str(h.count(i)) for i in range(6))
            u = [np.mean([r["plans"][arm][k][s] for r in rolls]) for s in ("p4","p5")]
            out.append(f"| {k} | {arm} | {hist} | {np.mean(h):.4f} | {sum(i<=1 for i in h)} | "
                       f"{sum(i>=4 for i in h)} | {h.count(5)} | {sum(i>=4 for i in best)} | "
                       f"{best.count(5)} | {u[0]:.9f} | {u[1]:.9f} |")
    return out+["","### Cumulative identity likelihood ratios vs exchangeability",""]+trace+[""]


if __name__=="__main__":
    out = ["# E0045 · Matched discovery results","",
           "48 targets per lane. Each arm at each K uses 960 lines. H counts acquired "
           "coordinates. U4 and U5 are mean full-space union probabilities under each "
           "arm's own law, including outside winners. Uniform uses a seeded basket. "
           "Intervals are paired descriptive 95% block intervals. LR is cumulative "
           "conditional likelihood ratio. See protocol for selection limitations.",""]
    for k in (13,14):
        p = [math.comb(k,i)*math.comb(50-k,5-i)/inc.TOTAL for i in range(6)]
        out.append(f"* IID K{k} mean {k/10}, ≤1 {sum(p[:2]):.8f}, ≥4 {sum(p[4:]):.8f}, five {p[5]:.8f}.")
    bands = json.loads((HERE/"permutations.json").read_text())
    for game in ("Main","XTRA"):
        out += [""]+report(game,bands[game])
    (HERE/"results.md").write_text("\n".join(out),encoding="utf-8",newline="\n")
