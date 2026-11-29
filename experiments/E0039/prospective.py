"""Generate immutable E0039 forecasts or score them against the canonical ledgers."""
import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from math import log
from pathlib import Path
import random
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREDECESSOR = HERE.parent / "E0038"
sys.path.insert(0, str(PREDECESSOR))
from championship import incumbent

SAST = timezone(timedelta(hours=2))
CUTOFF = {1: 3, 4: 4}  # Tuesday -> Friday. Friday -> Tuesday.
GAMES = {"Main": ("draw_history.jsonl",52,0),
         "XTRA": ("powerball_xtra_history.jsonl",1776,100000)}
RUN_LENGTH = 52
FIRST = "2026-12-01"


def digest(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def ledger(game):
    filename, last_id, _ = GAMES[game]
    rows = [json.loads(s) for s in (ROOT/"data"/filename).read_text(encoding="utf-8").splitlines() if s.strip()]
    rows = [r for r in rows if r["draw_date"] >= "2026-06-02"]
    dates = [r["draw_date"] for r in rows]
    if (len(rows)<52 or dates!=sorted(set(dates)) or dates[:1]!=["2026-06-02"]
            or dates[51]!="2026-11-27"):
        raise ValueError(f"{game} canonical date/anchor mismatch")
    for i,r in enumerate(rows):
        numbers = r["main_numbers"]
        if (r["draw_id"]!=last_id-51+i or len(numbers)!=5
                or numbers!=sorted(set(numbers)) or not (1<=numbers[0]<numbers[-1]<=50)
                or (r.get("game_variant")=="powerball_xtra")!=(game=="XTRA")):
            raise ValueError(f"{game} canonical row {i+1} is invalid")
    return rows


def make_forecast(game, rows, target, now):
    index = len(rows)-51
    previous = date.fromisoformat(rows[-1]["draw_date"])
    if not 1<=index<=RUN_LENGTH:
        raise ValueError("target outside the 52-draw window")
    expected = previous + timedelta(days=CUTOFF[previous.weekday()])
    if expected != target or now.astimezone(SAST).date() >= target:
        raise ValueError("freeze before the target date using the immediately preceding draw")
    log_weights = [log(x) for x in (.8,.1,.1)]
    for t in range(5,len(rows)):
        components, _, _ = incumbent.forecast(rows[:t],log_weights)
        log_weights = [a+log(m.probability(rows[t]["main_numbers"])) for a,m in zip(log_weights,components)]
    components, base, _ = incumbent.forecast(rows,log_weights)
    _, anchor, lane_seed = GAMES[game]
    priority = random.Random(incumbent.SEED+lane_seed+len(rows)).sample(range(1,51),50)

    def basket(field):
        return sorted(sorted(priority,key=lambda n:-round(float(field.marginals[n-1]),14))[:13])

    core = basket(base)
    if game=="Main":
        group = set(core)
        odds = .8
    else:
        group = set(range(1,51)) - {n for r in rows[-8:] for n in r["main_numbers"]}
        odds = 1.25
    residual = incumbent.SubsetModel([odds if n in group else 1 for n in range(1,51)])
    challenger = incumbent.Mixture([base,residual],[.5,.5])

    def export(field, models, weights):
        return dict(basket=basket(field), marginal_inclusion=field.marginals, mixture_weights=weights,
                    coordinate_weights=[m.weights for m in models], normalizers=[m.z for m in models])

    payload = dict(experiment="E0039",game=game,role="paper_only_shadow",target_number=index,
                   target_draw_id=anchor+index,target_date=target.isoformat(),frozen_at=now.isoformat(),
                   source_through=previous.isoformat(),source_rows=len(rows),source_sha256=digest(rows),
                   code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   group=sorted(group),odds=odds,tie_priority=priority,
                   fields={
                       "uniform":export(components[0],components[:1],[1]),
                       "frequency":export(components[1],components[1:2],[1]),
                       "recent5":export(components[2],components[2:],[1]),
                       "incumbent":export(base,components,base.weights),
                       "challenger":export(challenger,[*components,residual],[*(.5*w for w in base.weights),.5]),
                   })
    return dict(**payload,forecast_sha256=digest(payload))


def score(game, rows):
    results = []
    for index,row in enumerate(rows[52:52+RUN_LENGTH],1):
        path = HERE/"freezes"/f"{row['draw_date']}.json"
        if not path.exists():
            results.append(dict(date=row["draw_date"],target_number=index,status="missing_forecast"))
            continue
        freeze = json.loads(path.read_text(encoding="utf-8"))[game]
        forecast_hash = freeze.pop("forecast_sha256")
        if (digest(freeze)!=forecast_hash or freeze["target_number"]!=index
                or freeze["target_draw_id"]!=row["draw_id"] or freeze["target_date"]!=row["draw_date"]
                or freeze["source_sha256"]!=digest(rows[:51+index])
                or datetime.fromisoformat(freeze["frozen_at"]).astimezone(SAST).date()>=date.fromisoformat(row["draw_date"])):
            raise ValueError(f"freeze failed audit for {game} {row['draw_date']}")
        actual = set(row["main_numbers"])
        metrics = {}
        for name,field in freeze["fields"].items():
            density = 0
            for scale,weights,z in zip(field["mixture_weights"],field["coordinate_weights"],field["normalizers"]):
                density += scale*np.prod([weights[n-1] for n in sorted(actual)])/z
            metrics[name] = dict(h=len(actual.intersection(field["basket"])),log_loss=-log(density))
        rival,base = (set(freeze["fields"][n]["basket"]) for n in ("challenger","incumbent"))
        results.append(dict(date=row["draw_date"],target_number=index,status="scored",
                            forecast_sha256=forecast_hash,metrics=metrics,
                            rescued=len((rival-base)&actual),displaced=len((base-rival)&actual)))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["freeze","score"])
    parser.add_argument("--target",type=date.fromisoformat)
    args = parser.parse_args()
    rows = {game:ledger(game) for game in GAMES}
    if args.action=="score":
        print(json.dumps({game:score(game,r) for game,r in rows.items()},indent=2))
        return
    if args.target is None:
        parser.error("freeze requires --target")
    now = datetime.now(SAST)
    payload = {g:make_forecast(g,r,args.target,now) for g,r in rows.items()}
    path = HERE/"freezes"/f"{args.target.isoformat()}.json"
    path.parent.mkdir(exist_ok=True)
    with path.open("x",encoding="utf-8") as stream:
        stream.write(json.dumps(payload,indent=2)+"\n")
    print(path)


if __name__=="__main__":
    main()
