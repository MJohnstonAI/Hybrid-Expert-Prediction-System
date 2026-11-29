"""Exploratory K13 acquisition check against E0038's two archived scorecards.

Run with python replay.py PATH_TO_E0038_CHECKOUT. Outputs stay beside this file.
Frozen design: both games, targets 9..52, same two challengers, no tuning.
Shadow screening rule: mean H > 1.30, mean gain >= 0.10 vs incumbent,
and lower mean loss than uniform/frequency/recent5 overall and on last 16.
No production authority. Scores after observing historical benchmarks.
"""
import csv
from collections import defaultdict
import json
from math import comb, log
from pathlib import Path
import random
import sys

import numpy as np

OUT = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "experiments/E0038"))
from championship import incumbent
from controls import blocks
from reproduce import load_game

NAMES = ("incumbent_group", "unseen8_group")
ODDS = (0.8, 1, 1.25)
TOTAL = comb(50, 5)


def top13(marginals, priority):
    idx = np.argsort(-np.round(np.asarray(marginals)[priority], 14), kind="stable")
    return {int(i)+1 for i in priority[idx[:13]]}


def replay(game):
    rows, _ = load_game(game)
    archive = ROOT / f"experiments/E0038/{game}_championship.jsonl"
    check = {r["date"]: r for r in map(json.loads, archive.read_text().splitlines())
             if r["arm"] == "incumbent"}
    logs = np.log([.8,.1,.1])
    priors = {name: np.array([.25,.5,.25]) for name in NAMES}
    records = []
    for t in range(5, len(rows)):
        simple, base, _ = incumbent.forecast(rows[:t], logs)
        if t >= 8:
            lane_seed = 100000 if game == "XTRA" else 0
            priority = np.array(random.Random(incumbent.SEED+lane_seed+t).sample(range(50),50))
            core = top13(base.marginals, priority)
            recent = {x for row in rows[t-8:t] for x in row["main_numbers"]}
            forecasts = {}
            for name, group in zip(NAMES, (core,set(range(1,51))-recent)):
                laws = [incumbent.SubsetModel([r if i in group else 1 for i in range(1,51)])
                        for r in ODDS]
                group_model = incumbent.Mixture(laws, priors[name])
                field = incumbent.Mixture([base, group_model],[.5,.5])
                forecasts[name] = (top13(field.marginals,priority), field, laws)
                # Post-replay falsification: does the learned sign beat the simple fixed direction?
                fixed = incumbent.Mixture([base, laws[0 if name=="incumbent_group" else 2]],[.5,.5])
                forecasts["fixed_"+name] = (top13(fixed.marginals,priority), fixed, [])
            forecasts["incumbent"] = (core,base,[])
            line = rows[t]["main_numbers"]
            date = rows[t]["draw_date"]
            assert core == set(check[date]["basket"])
            win = set(line)
            for name, (basket, field, laws) in forecasts.items():
                assert len(basket)==13 and abs(sum(field.marginals)-5)<1e-10
                record = dict(game=game,date=date,arm=name,basket=sorted(basket),h=len(basket&win),
                              rescued=len((basket-core)&win),displaced=len((core-basket)&win),
                              brier=np.mean([(p-(i in win))**2 for i,p in enumerate(field.marginals,1)]))
                for cmp, other in zip(("uniform","frequency","recent5","incumbent"),[*simple,base]):
                    record["loss_vs_"+cmp] = log(other.probability(line)/field.probability(line))
                records.append(record)
                if laws:
                    posterior = priors[name]*[m.probability(line) for m in laws]
                    priors[name] = posterior/posterior.sum()
        logs += np.log([m.probability(rows[t]["main_numbers"]) for m in simple])
    return records


def metrics(records):
    h = np.array([r["h"] for r in records])
    return np.column_stack((h,h<=1,h>=3,h>=4,h==5))


all_rows = []
summary = {}
for game in ("Main","XTRA"):
    rows = replay(game)
    all_rows.extend(rows)
    by_arm = defaultdict(list)
    for row in rows:
        by_arm[row["arm"]].append(row)
    for arm, group in by_arm.items():
        item = {}
        for period, start in (("all",0),("later",28)):
            subset = group[start:]
            hits = metrics(subset)
            n = len(subset)
            idx = blocks(n,20261129)
            diff = hits-metrics(by_arm["incumbent"][start:])
            def summarize(arr):
                return dict(mean=arr.mean(axis=0).tolist(),
                            ci=np.quantile(arr[idx].mean(axis=1),[.025,.975],axis=0).tolist())
            item[period] = dict(n=n, totals=hits.sum(axis=0).tolist(), change=summarize(diff),
                                rescued=sum(r["rescued"] for r in subset),displaced=sum(r["displaced"] for r in subset),
                                scores={key:summarize(np.array([r[key] for r in subset]))
                                        for key in subset[0] if key.startswith("loss_vs_")})
        summary[game+" "+arm] = item
with (OUT/"scorecard.csv").open("w",newline="") as f:
    writer = csv.DictWriter(f,fieldnames=all_rows[0])
    writer.writeheader()
    writer.writerows(all_rows)
(OUT/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
