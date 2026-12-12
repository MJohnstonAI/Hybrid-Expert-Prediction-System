"""E0034 target-excluded replay and future-only, append-only ten-board freeze."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "experiments" / "E0030"))
from prototype import SubsetModel, forecast, neighborhood, basket_mass
sys.path.insert(0, str(ROOT / "scripts"))
from e0025_pb_shrinkage_championship import dirichlet_field
from validate_draws import load_jsonl, validate_rows

TOTAL = math.comb(50, 5)
SEED = 20260911
TARGET = "2026-09-11"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pb_forecast(history, logs):
    fields = [[1 / 16] * 16, dirichlet_field(history, 2)[1:]]
    raw = [math.exp(x - max(logs)) for x in logs]
    posterior = [x / sum(raw) for x in raw]
    weights = [0.5 + 0.5 * posterior[0], 0.5 * posterior[1]]
    mixed = [sum(w * f[i] for w, f in zip(weights, fields)) for i in range(16)]
    return fields, mixed, weights


def candidate_pool(model, seed):
    rng = random.Random(seed)
    order = rng.sample(range(1, 51), 50)
    tie = {n: i for i, n in enumerate(order)}
    ranking = sorted(range(1, 51), key=lambda n: (-model.marginals[n - 1], tie[n]))
    basket = sorted(ranking[:13])
    k13_lines = list(itertools.combinations(basket, 5))
    sampled = set()
    while len(sampled) < 256:
        sampled.add(model.sample(rng))
    candidates = sorted(set(k13_lines) | sampled)
    rng.shuffle(candidates)
    return basket, k13_lines, candidates


def build_events(candidates, model):
    events = [neighborhood(line) for line in candidates]
    incidence = defaultdict(list)
    for i, states in enumerate(events):
        assert len(states) == 226
        for s in sorted(states):
            incidence[s].append(i)
    masses = {s: model.probability(s) for s in sorted(incidence)}
    return events, incidence, masses


def select(candidates, events, incidence, masses, pb, exact, allowed=None, budget=10):
    remaining = set(range(len(candidates))) if allowed is None else set(allowed)
    initial = [math.fsum(masses[s] for s in sorted(e)) for e in events]
    gains = [initial.copy() for _ in range(16)]
    main_new = [len(e) for e in events]
    covered_pb = [set() for _ in range(16)]
    covered_main = set()
    chosen = []
    for step in range(budget):
        best = max(((i, b) for i in sorted(remaining) for b in range(16)), key=lambda ib: (
            round(pb[ib[1]] * gains[ib[1]][ib[0]], 14), main_new[ib[0]],
            round(exact[ib[0]] * pb[ib[1]], 14), -ib[0], -ib[1]))
        i, b = best
        new_pb = events[i] - covered_pb[b]
        new_main = events[i] - covered_main
        gain = pb[b] * math.fsum(masses[s] for s in sorted(new_pb))
        chosen.append({"id": step + 1, "main": list(candidates[i]), "powerball": b + 1,
                       "incremental_model_four_plus_pb_mass": gain})
        for state in sorted(new_pb):
            for j in incidence[state]:
                gains[b][j] -= masses[state]
        for state in sorted(new_main):
            for j in incidence[state]:
                main_new[j] -= 1
        covered_pb[b].update(events[i])
        covered_main.update(events[i])
        remaining.remove(i)
    # Independent recomputation of the union audits the incremental optimizer.
    recomputed = math.fsum(pb[b] * math.fsum(masses[s] for s in sorted(states))
                          for b, states in enumerate(covered_pb))
    assert math.isclose(recomputed, sum(x["incremental_model_four_plus_pb_mass"] for x in chosen), abs_tol=1e-13)
    return chosen


def assess(slate, model, pb, target=None):
    by_pb = defaultdict(set)
    all_main = set()
    coordinates = set()
    for row in slate:
        event = neighborhood(row["main"])
        by_pb[row["powerball"]].update(event)
        all_main.update(event)
        coordinates.update(row["main"])
    joint_states = sum(len(v) for v in by_pb.values())
    out = {"board_count": len(slate), "unique_main_coordinates": len(coordinates),
           "coordinates": sorted(coordinates), "powerball_exposure": dict(Counter(x["powerball"] for x in slate)),
           "uniform_four_plus_main_states": len(all_main), "uniform_four_plus_main_probability": len(all_main) / TOTAL,
           "uniform_four_plus_pb_states": joint_states, "uniform_four_plus_pb_probability": joint_states / (TOTAL * 16),
           "uniform_five_plus_pb_probability": len(slate) / (TOTAL * 16),
           "model_four_plus_pb_probability": sum(pb[b - 1] * math.fsum(model.probability(s) for s in sorted(v)) for b, v in by_pb.items()),
           "model_probability_is_unvalidated": True}
    assert len(slate) == len({tuple(x["main"]) for x in slate}) == 10
    assert joint_states <= 10 * 226
    if target:
        winner = set(target["main_numbers"])
        hits = [len(winner & set(row["main"])) for row in slate]
        joint_hits = [h for h, row in zip(hits, slate) if row["powerball"] == target["powerball"]]
        out.update(best_main_hits=max(hits), best_main_hits_with_pb=max(joint_hits, default=0),
                   three_plus_lines=sum(h >= 3 for h in hits), four_plus_lines=sum(h >= 4 for h in hits),
                   three_plus_pb_lines=sum(h >= 3 for h in joint_hits), four_plus_pb_lines=sum(h >= 4 for h in joint_hits))
    return out


def construct(model, pb, seed):
    basket, k13_lines, candidates = candidate_pool(model, seed)
    events, incidence, masses = build_events(candidates, model)
    exact = [model.probability(s) for s in candidates]
    kset = set(k13_lines)
    slates = {
        "primary_full_field": select(candidates, events, incidence, masses, pb, exact),
        "k13_matched_budget": select(candidates, events, incidence, masses, pb, exact,
                                     {i for i, s in enumerate(candidates) if s in kset}),
        "uniform_same_pool": select(candidates, events, incidence, dict.fromkeys(masses, 1 / TOTAL),
                                     [1 / 16] * 16, [1 / TOTAL] * len(candidates)),
    }
    rng = random.Random(seed + 100000)
    random_lines = set()
    while len(random_lines) < 10:
        random_lines.add(tuple(sorted(rng.sample(range(1, 51), 5))))
    slates["random_full_field"] = [{"id": i + 1, "main": list(s), "powerball": rng.randint(1, 16)}
                                   for i, s in enumerate(sorted(random_lines))]
    return basket, k13_lines, candidates, slates


def scores(model, main, pb, ball):
    return {"main_log_loss": -math.log(model.probability(main)),
            "main_coordinate_brier": sum((p - int(i in main)) ** 2 for i, p in enumerate(model.marginals, 1)) / 50,
            "pb_log_loss": -math.log(pb[ball - 1]),
            "pb_brier": sum((p - int(i == ball)) ** 2 for i, p in enumerate(pb, 1))}


def scenario_distribution(models, weights, previous):
    # Exact dynamic programming over increasing coordinates; keep the joint HLR prefix.
    result = defaultdict(float)
    for model, mix_weight in zip(models, weights):
        states = {(0, ""): 1.0}
        for slot in range(5):
            nxt = defaultdict(float)
            for (last, pattern), mass in states.items():
                for n in range(last + 1, 51 - (4 - slot)):
                    sign = "L" if n < previous[slot] else "H" if n > previous[slot] else "R"
                    nxt[n, pattern + sign] += mass * model.weights[n - 1]
            states = nxt
        for (_, pattern), mass in states.items():
            result[pattern] += mix_weight * mass / model.z
    assert math.isclose(sum(result.values()), 1, abs_tol=1e-12)
    return [{"HLR": s, "probability": p} for s, p in sorted(result.items(), key=lambda x: (-x[1], x[0]))]


def write_new(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    loaded = load_jsonl(ROOT / "data" / "draw_history.jsonl")
    assert not validate_rows(loaded, enforce_active_boundary=True)
    rows = [r for _, r in loaded]
    assert len(rows) == 29 and rows[-1]["draw_date"] == "2026-09-08"
    assert all(r["draw_date"] < TARGET for r in rows)
    cycle = ROOT / "cycles" / TARGET / "pre_draw"
    frozen_path = cycle / "gpt6_e0034_main_top10_v1.json"
    if args.freeze:
        assert datetime.now(timezone.utc).date().isoformat() < TARGET
        assert not frozen_path.exists()
    logs = [math.log(x) for x in (0.8, 0.1, 0.1)]
    pb_logs = [math.log(x) for x in (0.8, 0.2)]
    replay = []
    for t in range(5, len(rows)):
        training = rows[:t]
        models, mixed, _ = forecast(training, logs)
        pb_fields, pb, _ = pb_forecast(training, pb_logs)
        basket, _, _, slates = construct(mixed, pb, SEED + t)
        logical_freeze = digest({"history": training, "slates": slates, "weights": mixed.weights, "pb": pb})
        target = rows[t]
        probabilities = {name: scores(model, target["main_numbers"], field, target["powerball"])
                         for name, model, field in zip(("uniform", "frequency", "recency", "mixture"),
                                                     models + [mixed], [pb_fields[0], pb_fields[1], pb_fields[0], pb])}
        replay.append({"date": target["draw_date"], "training_last_date": training[-1]["draw_date"],
                       "logical_prefix_freeze_sha256": logical_freeze, "historical_timestamp_claim": False,
                       "probability": probabilities, "k13": basket,
                       "k13_hits": len(set(basket) & set(target["main_numbers"])),
                       "slates": slates, "portfolio": {name: assess(s, mixed, pb, target) for name, s in slates.items()}})
        logs = [w + math.log(m.probability(target["main_numbers"])) for w, m in zip(logs, models)]
        pb_logs = [w + math.log(f[target["powerball"] - 1]) for w, f in zip(pb_logs, pb_fields)]
        print(f"Replay {len(replay)}/24: {target['draw_date']}", flush=True)
    summary = {"targets": len(replay), "boards_per_arm": 10 * len(replay), "mode": "post_hoc_replay", "probability": {}, "portfolio": {}}
    for name in replay[0]["probability"]:
        summary["probability"][name] = {metric: statistics.mean(r["probability"][name][metric] for r in replay)
                                                for metric in replay[0]["probability"][name]}
    for name in replay[0]["portfolio"]:
        summary["portfolio"][name] = {"three_plus_draws": sum(r["portfolio"][name]["best_main_hits"] >= 3 for r in replay),
            "four_plus_draws": sum(r["portfolio"][name]["best_main_hits"] >= 4 for r in replay),
            "three_plus_pb_draws": sum(r["portfolio"][name]["best_main_hits_with_pb"] >= 3 for r in replay),
            "four_plus_pb_draws": sum(r["portfolio"][name]["best_main_hits_with_pb"] >= 4 for r in replay),
            "expected_uniform_four_plus_pb_draws": sum(r["portfolio"][name]["uniform_four_plus_pb_probability"] for r in replay)}
    summary["k13"] = {"winner_coordinates": sum(r["k13_hits"] for r in replay), "denominator": 5 * len(replay),
                      "four_plus_draws": sum(r["k13_hits"] >= 4 for r in replay), "catastrophic_at_most_one": sum(r["k13_hits"] <= 1 for r in replay)}
    print(json.dumps(summary, indent=2), flush=True)
    if not args.freeze:
        return
    models, mixed, posterior = forecast(rows, logs)
    pb_fields, pb, pb_weights = pb_forecast(rows, pb_logs)
    basket, k13_lines, candidates, slates = construct(mixed, pb, SEED + len(rows))
    slots_by_model = [m.slots() for m in models]
    slots = [[sum(a * s[j][n] for a, s in zip(mixed.weights, slots_by_model)) for n in range(50)] for j in range(5)]
    for s in slots:
        assert math.isclose(sum(s), 1, abs_tol=1e-12)
    ranking = sorted(k13_lines, key=lambda s: (-mixed.probability(s), s))
    assessment = {name: assess(s, mixed, pb) for name, s in slates.items()}
    artifact = {"experiment_id": "E0034", "model_author": "Codex GPT-6", "target_draw_date": TARGET,
        "frozen_at_utc": datetime.now(timezone.utc).isoformat(), "paper_trading_only": True,
        "evidence_classification": "INSUFFICIENT_EVIDENCE", "architecture_status": "experimental",
        "official_production_promotion": False, "canonical_cutoff": rows[-1]["draw_date"], "training_row_count": len(rows),
        "previous_state": rows[-1], "source_url_verified": "https://www.powerball.net/southafrica/results/2026-09-08",
        "ledger_sha256": file_hash(ROOT / "data" / "draw_history.jsonl"), "protocol_sha256": file_hash(HERE / "protocol.json"),
        "code_sha256": file_hash(Path(__file__)),
        "dependency_sha256": {p: file_hash(ROOT / p) for p in ["experiments/E0030/prototype.py", "scripts/e0025_pb_shrinkage_championship.py"]},
        "main_probability": {"component_weights": mixed.weights, "posterior_before_uniform_floor": posterior,
            "coordinate_weights_by_component": [m.weights for m in models], "normalizers": [m.z for m in models],
            "inclusions_1_to_50": mixed.marginals, "sorted_slot_probabilities": slots,
            "joint_hlr_distribution": scenario_distribution(models, mixed.weights, rows[-1]["main_numbers"]),
            "interpretation": "HLR is an exact diagnostic marginal of the coherent unconditional subset model, not a separate fitted transition expert."},
        "powerball": {"ranking": sorted(range(1, 17), key=lambda b: (-pb[b - 1], b)), "probabilities_1_to_16": pb,
            "component_weights": pb_weights, "alpha2_probabilities": pb_fields[1], "main_independence_is_assumption": True},
        "candidate_pool": {"count": len(candidates), "full_field_samples": 256, "diagnostic_K13": basket,
            "K13_line_count": len(k13_lines), "K13_model_four_plus_mass": basket_mass(mixed, set(basket)),
            "K13_model_five_mass": basket_mass(mixed, set(basket), 5),
            "K13_role": "Diagnostic matched-budget comparator only; not E0026 slot-routed acquisition.",
            "pattern_triage": "Not used; no line-shape hard exclusions.",
            "all_K13_lines_artifact": "gpt6_e0034_k13_lines_v1.json"},
        "top20_K13_exact_line_probability_rank": [list(s) for s in ranking[:20]],
        "portfolio": {"declared_line_budget": 10, "order": "Greedy marginal contribution, not a claim of true winning-probability rank.",
                      "lines": slates["primary_full_field"], "coverage": assessment["primary_full_field"]},
        "comparator_slates": {name: s for name, s in slates.items() if name != "primary_full_field"},
        "comparator_coverage": {name: s for name, s in assessment.items() if name != "primary_full_field"},
        "replay_summary": summary, "superiority_to_Sol_established": False,
        "supersedes": None, "comparison_note": "No prior 2026-09-11 slate found. Earlier cycle forecasts remain historical; performance is not comparable across different outcomes or board budgets.",
        "post_draw_score": "Score >=4 Main AND same-line PowerBall across exactly ten primary boards; score controls separately. Main/PB proper scores required. Never regenerate this slate after result reveal."}
    artifact["payload_sha256_excluding_this_field"] = digest(artifact)
    write_new(HERE / "replay_results.json", {"summary": summary, "records": replay})
    write_new(cycle / "gpt6_e0034_k13_lines_v1.json", {"K13": basket, "lines": [list(s) for s in ranking], "count": 1287})
    write_new(cycle / "gpt6_e0034_candidate_pool_v1.json", {"seed": SEED + len(rows), "lines": candidates})
    write_new(frozen_path, artifact)
    print(json.dumps({"frozen": str(frozen_path), "slate": artifact["portfolio"], "main_weights": mixed.weights,
                      "pb_ranking": artifact["powerball"]["ranking"]}, indent=2), flush=True)


if __name__ == "__main__":
    main()
