"""Run from any directory. Python 3.10+ and NumPy. See HANDOFF.md."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import statistics

import numpy as np

from championship import ROOT, Universe, incumbent, score_arms
from controls import blocks, chronology, holm, interval
from fields import BASE, DIRECTIONS, TOTAL, N, build, grid_name, neighbors, previous_pair

HERE = Path(__file__).resolve().parent
SEED = 20261129
BENCH = {"Main":[.01351,-.00368,.03175,.01357,.00797],
         "XTRA":[.03822,.00088,-.00979,-.02409,.01451]}


def save(name, obj):
    (HERE/name).write_text(json.dumps(obj, indent=2, allow_nan=False)+"\n",encoding="utf-8")


def table(name, rows):
    with (HERE/name).open("w",newline="",encoding="utf-8") as stream:
        out = csv.DictWriter(stream, fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)


def load_game(game):
    filename = "draw_history" if game=="Main" else "powerball_xtra_history"
    path = ROOT/"data"/(filename+".jsonl")
    raw = path.read_text(encoding="utf-8")
    rows = [json.loads(s) for s in raw.splitlines() if s.strip()]
    rows = [r for r in rows if "2026-06-02" <= r["draw_date"] <= "2026-11-27"]
    dates = [r["draw_date"] for r in rows]
    assert len(rows)==52 and dates==sorted(set(dates)) and dates[0]=="2026-06-02" and dates[-1]=="2026-11-27"
    assert all(len(r["main_numbers"])==5 and r["main_numbers"]==sorted(set(r["main_numbers"]))
               and 1<=min(r["main_numbers"])<=max(r["main_numbers"])<=50 for r in rows)
    assert all((r.get("game_variant")=="powerball_xtra")==(game=="XTRA") for r in rows)
    assert all(r["draw_id"]==rows[0]["draw_id"]+i for i,r in enumerate(rows))
    audit = dict(path="data/"+path.name, rows=len(rows),first=dates[0],last=dates[-1],
                 file_sha256_lf=hashlib.sha256(raw.encode()).hexdigest(),
                 method_counts=dict(Counter(r["draw_method"] for r in rows)),
                 official_pending=sum("pending_official_source_verification" in r["data_quality_flags"] for r in rows))
    return rows,audit


def tie_hits(marg, truth):
    values = np.round(marg,14)
    cut = np.sort(values)[-13]
    above, tied = values>cut, values==cut
    return float(truth[above].sum() + (13-above.sum())*truth[tied].mean())


def stratum_cards(draws, obs, src, target, date):
    winners = set(combinations(target,2))
    cells = defaultdict(list)
    for pair in src:
        times = obs[pair]
        a,b = pair
        old = previous_pair(pair, draws[times[-1]-1])
        step = (b-a)-(old[1]-old[0])
        strata = {"count":"2" if len(times)==2 else "3+", "age":str(len(draws)-times[-1]),
                  "gap":"<=17" if b-a<=17 else ">17",
                  "previous_gap":"in" if step<0 else ("out" if step>0 else "flat")}
        for mode in DIRECTIONS:
            dest = neighbors(pair,mode,3)
            if dest:
                win = len(winners.intersection(dest))
                for key,val in strata.items():
                    cells[mode,key,val].append((win,len(dest)))
    return [dict(date=date, mode=m, factor=k, level=v, sources=len(items),
                 destination_hits=sum(x for x,_ in items), destinations=sum(y for _,y in items),
                 sum_source_fractions=sum(x/y for x,y in items)) for (m,k,v),items in cells.items()]


def summarize(fields, arms, seed):
    out = {}
    for window,lo,hi in (("all",0,44),("discovery",0,28),("later",28,44)):
        idx = blocks(hi-lo,seed+lo)
        report = {"targets":hi-lo, "fields":{}, "arms":{}}
        for name,records in fields.items():
            records = records[lo:hi]
            delta = np.array([r["loss_delta"] for r in records])
            report["fields"][name] = dict(delta=float(delta.mean()),delta_ci=interval(delta,idx),
                        log_loss=math.log(TOTAL)+float(delta.mean()), brier=statistics.mean(r["brier"] for r in records),
                        tie_mean_hits=statistics.mean(r["tie_mean_hits"] for r in records),
                        uniform_e=float(np.exp(-delta.sum())))
        for name,records in arms.items():
            records = records[lo:hi]
            hits = [r["hits"] for r in records if r["hits"] is not None]
            bests = [r["best"] for r in records]
            item = dict(lines=sum(len(r["line_matches"]) for r in records),
                        log_loss=statistics.mean(r["log_loss"] for r in records),
                        brier=statistics.mean(r["brier"] for r in records),
                        mean_percentile=statistics.mean(r["full_percentile"] for r in records),
                        best_hist=[bests.count(i) for i in range(6)],
                        line_hist=[sum(r["line_matches"].count(i) for r in records) for i in range(6)])
            if hits:
                item.update(mean_hits=statistics.mean(hits), hit_hist=[hits.count(i) for i in range(6)],
                            catastrophes=sum(h<=1 for h in hits), retained=sum(hits),
                            rescued=sum(r["rescued"] for r in records), displaced=sum(r["displaced"] for r in records),
                            mean_hit_delta_ci=interval([r["rescued"]-r["displaced"] for r in records],idx))
            report["arms"][name] = item
        out[window] = report
    return out


def run(game):
    rows,audit = load_game(game)
    seed = SEED+(100000 if game=="XTRA" else 0)
    draws = [tuple(n-1 for n in r["main_numbers"]) for r in rows]
    logs = np.log([.8,.1,.1])
    universe = Universe()
    by_field, by_arm = defaultdict(list),defaultdict(list)
    cells,scorecard,champions = [],[],[]
    for t in range(5,len(rows)):
        models, mixture, _ = incumbent.forecast(rows[:t], logs)
        if t >= 8:
            fields,obs,src = build(draws[:t],seed+t)
            arms = universe.forecast(fields,mixture,incumbent.SEED+(seed-SEED)+t,3 if game=="Main" else 2)
            target = draws[t]
            meta = dict(date=rows[t]["draw_date"],draw_id=rows[t]["draw_id"],training_rows=t,
                        window="discovery" if t<36 else "later")
            truth = np.zeros(N)
            truth[list(target)] = 1
            for name,field in fields.items():
                ratio = field.ratio(target)
                record = dict(**meta, field=name, loss_delta=-math.log(ratio), log_loss=math.log(TOTAL/ratio),
                              brier=float(np.mean((field.marg-truth)**2)),tie_mean_hits=tie_hits(field.marg,truth),
                              uniform_mass=field.flat)
                by_field[name].append(record)
                scorecard.append(record)
            for record in score_arms(arms,target,fields,mixture):
                record.update(meta,actual=[n+1 for n in target])
                by_arm[record["arm"]].append(record)
                champions.append(record)
            cells.extend(stratum_cards(draws[:t],obs,src,target,meta["date"]))
        logs += np.log([m.probability(rows[t]["main_numbers"]) for m in models])
    results = summarize(by_field,by_arm,seed)
    bench = {}
    for mode,claim in zip(BASE,BENCH[game]):
        result = results["all"]["fields"][grid_name(mode,3,3,100)]["delta"]
        bench[mode] = dict(supplied=claim,replayed=result,within_rounding=abs(result-claim)<=.000005)
    tests = chronology(draws,seed)
    for mode,test in tests.items():
        expected = bench[mode]["replayed"]-(results["all"]["fields"]["smooth"]["delta"] if mode!="static" else 0)
        assert abs(expected-test["observed"]) < 1e-12
    paired = {}
    for window,sl in (("all",slice(None)),("later",slice(28,None))):
        differences = {}
        for mode in BASE:
            values = np.array([r["loss_delta"] for r in by_field[grid_name(mode,3,3,100)][sl]])
            idx = blocks(len(values),seed)
            for other in ("uniform",grid_name("static",3,3,100),"smooth","boundary","rewire_"+mode,"rare","residual","frequency","unseen8"):
                d = values-np.array([r["loss_delta"] for r in by_field[other][sl]])
                differences[mode+" minus "+other] = dict(delta=float(d.mean()),ci=interval(d,idx))
        paired[window] = differences
    grouped = defaultdict(list)
    for cell in cells:
        grouped[cell["mode"],cell["factor"],cell["level"]].append(cell)
    groups = [dict(mode=m, factor=k, level=v, active_draws=len(items),sources=sum(z["sources"] for z in items),
                   mean_hit_fraction=sum(z["sum_source_fractions"] for z in items)/sum(z["sources"] for z in items),
                   iid=10/1225) for (m,k,v),items in sorted(grouped.items())]
    save(game+"_results.json",dict(audit=audit,reproduction=bench, windows=results,
                                   chronology=tests,paired_controls=paired,strata=groups))
    table(game+"_fields.csv",scorecard)
    table(game+"_strata.csv",cells)
    with (HERE/(game+"_championship.jsonl")).open("w",encoding="utf-8") as f:
        for record in champions:
            f.write(json.dumps(record,separators=(",",":"))+"\n")


def combine():
    games = {game:json.loads((HERE/(game+"_results.json")).read_text()) for game in BENCH}
    tests = [test for data in games.values() for test in data["chronology"].values()]
    holm(tests)
    # Include fixed championship fields as two extra (incumbent and hybrid) per game.
    n = sum(len(g["windows"]["all"]["fields"])+2 for g in games.values())
    e_tests = {}
    for game,g in games.items():
        allwin = g["windows"]["all"]
        es = {name:rec["uniform_e"] for name,rec in allwin["fields"].items()}
        for arm in ("incumbent","core12"):
            es[arm] = math.exp(44*(math.log(TOTAL)-allwin["arms"][arm]["log_loss"]))
        e_tests[game] = {name:min(1,n/e) for name,e in es.items()}
    save("inference.json",dict(chronology={k:v["chronology"] for k,v in games.items()},
                               uniform_bonferroni_family=n,uniform_bonferroni_p_bound=e_tests,
                               random_K13_hit_prob=[math.comb(13,k)*math.comb(37,5-k)/TOTAL for k in range(6)],
                               single_line_hit_prob=[math.comb(5,k)*math.comb(45,5-k)/TOTAL for k in range(6)]))


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lane", choices=["Main","XTRA","combine","all"])
    args = parser.parse_args()
    if args.lane in BENCH:
        run(args.lane)
    else:
        if args.lane=="all":
            for game in BENCH:
                run(game)
        combine()
