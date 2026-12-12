"""Post-replay robustness checks. Requires both lane outputs and boundary audit."""
from collections import defaultdict
import csv
import json

import numpy as np

from controls import blocks, chronology, holm
from fields import BASE, DIRECTIONS, grid_name
from reproduce import HERE, SEED, load_game, save


def read(name):
    return json.loads((HERE/name).read_text())


def cards(name):
    with (HERE/name).open(newline="") as f:
        return list(csv.DictReader(f))


def run():
    inference = read("inference.json")
    boundary = read("boundary_audit.json")
    expanded_tests = []
    games = {}
    exploratory_e = {}
    for game in ("Main","XTRA"):
        seed = SEED+(100000 if game=="XTRA" else 0)
        data = read(game+"_results.json")
        lane_cards = cards(game+"_fields.csv")
        windows = data["windows"]
        dates = sorted({r["date"] for r in lane_cards})
        influence = {}
        for mode in ("triplet_deform","velocity","acceleration","unseen8",grid_name("translation",3,3,100)):
            subset = [r for r in lane_cards if r["field"]==mode]
            losses = np.array([float(r["loss_delta"]) for r in subset])
            i = losses.argmin()
            influence[mode] = dict(best_date=subset[i]["date"],best_delta=losses[i],
                                  mean_without_best=float(np.delete(losses,i).mean()),
                                  nonuniform_draws=sum(float(r["uniform_mass"])<1-1e-12 for r in subset))
        sensitivity = {}
        for mode in DIRECTIONS:
            for window in ("all","later"):
                grid = {k:v["delta"] for k,v in windows[window]["fields"].items() if k.startswith(mode+"_r")}
                sensitivity[mode+"_"+window] = dict(cells=len(grid),improved=sum(x<0 for x in grid.values()),
                                                   low=min(grid.values()),high=max(grid.values()))
        # Resample whole target dates jointly across factor levels, including zeros.
        groups = defaultdict(lambda: np.zeros((44,2)))
        for r in cards(game+"_strata.csv"):
            k = (r["mode"],r["factor"],r["level"])
            groups[k][dates.index(r["date"])] += [float(r["sum_source_fractions"]),int(r["sources"])]
        idx = blocks(44,seed)
        contrasts = {}
        for mode in DIRECTIONS:
            for factor,left,right in (("count","3+","2"),("age","3","1"),("gap",">17","<=17"),
                                      ("previous_gap","out","in")):
                a,b = (groups[mode,factor,l] for l in (left,right))
                av,bv = a[idx].sum(axis=1),b[idx].sum(axis=1)
                keep = (av[:,1]>0)&(bv[:,1]>0)
                diffs = av[keep,0]/av[keep,1]-bv[keep,0]/bv[keep,1]
                contrasts[f"{mode}_{factor}_{left}_minus_{right}"] = dict(
                    difference=a[:,0].sum()/a[:,1].sum()-b[:,0].sum()/b[:,1].sum(),
                    ci=np.quantile(diffs,[.025,.975]).tolist(),valid_resamples=int(keep.sum()))
        rows,_ = load_game(game)
        draws = [tuple(x-1 for x in r["main_numbers"]) for r in rows]
        tests = {k:v.copy() for k,v in inference["chronology"][game].items()}
        fallback = chronology(draws,seed,hold_empty=True)["contraction"]
        tests["contraction_hold_empty"] = fallback
        assert abs(fallback["observed"] - (boundary[game]["contraction_w3_hold_empty"]["delta"]
                   - windows["all"]["fields"]["smooth"]["delta"])) < 1e-12
        expanded_tests.extend(tests.values())
        games[game] = dict(influence=influence,sensitivity=sensitivity,condition_contrasts=contrasts,chronology=tests)
        es = {k:r["uniform_e"] for k,r in windows["all"]["fields"].items()}
        for name in ("incumbent","core12"):
            es[name]=np.exp(44*(np.log(2118760)-windows["all"]["arms"][name]["log_loss"]))
        for k,r in boundary[game].items():
            es["boundary_audit_"+k] = np.exp(-44*r["delta"])
            if "unary_delta" in r:
                es["matched_unary_"+k] = np.exp(-44*r["unary_delta"])
        exploratory_e[game]=es
    holm(expanded_tests)
    count = sum(map(len,exploratory_e.values()))
    for game,es in exploratory_e.items():
        games[game]["expanded_uniform_tests"] = {k:min(1,count/e) for k,e in es.items()}
    save("robustness.json",dict(expanded_uniform_test_count=count,games=games))
    save("results.json",dict(
        experiment="E0038", evidence_classification="INSUFFICIENT_EVIDENCE",
        architecture_status="experimental", production_authority=0, prospective_targets=0,
        source_revision="7489a55e1f084f8363840d25b3d8f921545d0f3d",
        legal_five_sets=2118760, frozen_k13_lines=1287,
        lanes={game:dict(
            audit=read(game+"_results.json")["audit"], targets=44, discovery=28, later=16,
            reproduced_three_draw_deltas={mode:boundary[game][mode+"_w3_hold_empty"]["delta"] for mode in BASE},
            chronology_translation_vs_smoothing=games[game]["chronology"]["translation"],
            all_championship=read(game+"_results.json")["windows"]["all"]["arms"],
            field_scorecards=game+"_fields.csv", portfolio_scorecards=game+"_championship.jsonl",
            conditional_scorecards=game+"_strata.csv", full_results=game+"_results.json")
            for game in ("Main","XTRA")},
        corrected_external_reproduction="boundary_audit.json", primary_inference="inference.json",
        sensitivity_influence_and_expanded_tests="robustness.json",
        all_external_benchmarks_match=all(boundary[g][m+"_w3_hold_empty"]["matches_supplied_precision"]
                                          for g in games for m in BASE)))


if __name__=="__main__":
    run()
