"""Reproduce the 5 December 2026 acquisition audit. Read-only; run from any directory."""
import hashlib
import json
import math
import random
import statistics
import subprocess
import sys
from pathlib import Path

from e0025_pb_shrinkage_championship import dirichlet_field, target_scores, uniform_field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments/E0030"))
from prototype import SEED, SubsetModel, forecast

REV = "0174eab0efe0a314e577ca3fbcedaf3d46ce68c1"
FREEZE = "experiments/E0039/freezes/2026-12-01.json"
DATES = ("2026-12-01", "2026-12-04")
MAIN_FIELDS = ("uniform", "frequency", "recent5", "incumbent")


def digest(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def frozen_scores(record, rows):
    payload = dict(record)
    assert payload.pop("forecast_sha256") == digest(payload)
    cut = payload["source_rows"]
    assert cut == 52 and digest(rows[:cut]) == payload["source_sha256"]
    actual = rows[cut]
    assert actual["draw_id"] == payload["target_draw_id"]
    assert actual["draw_date"] == payload["target_date"] == DATES[0]
    assert rows[cut - 1]["draw_date"] == payload["source_through"]
    fields = payload["fields"]
    scores = {}
    for name, field in fields.items():
        scale = field["mixture_weights"]
        models = [SubsetModel(w) for w in field["coordinate_weights"]]
        assert len(models) == len(scale) == len(field["normalizers"])
        assert math.isclose(sum(scale), 1)
        for m, z in zip(models, field["normalizers"]):
            assert math.isclose(m.z, z, rel_tol=1e-12)
        marginals = [sum(s * m.marginals[i] for s, m in zip(scale, models)) for i in range(50)]
        assert max(abs(p - q) for p, q in zip(marginals, field["marginal_inclusion"])) < 1e-12
        basket = field["basket"]
        assert len(set(basket)) == len(basket) == 13
        hits = sorted(set(basket).intersection(actual["main_numbers"]))
        prob = sum(s * m.probability(actual["main_numbers"]) for s, m in zip(scale, models))
        scores[name] = dict(hits=hits, log_loss=-math.log(prob))
    return scores


def main_replay(rows):
    logs = [math.log(w) for w in (0.8, 0.1, 0.1)]
    results = []
    for i in range(5, len(rows)):
        components, mixture, _ = forecast(rows[:i], logs)
        expected_hits = sum(sorted(mixture.marginals, reverse=True)[:13])
        priority = random.Random(SEED + i).sample(range(1, 51), 50)
        core = sorted(priority, key=lambda n: -round(mixture.marginals[n - 1], 14))[:13]
        row = rows[i]
        hits = len(set(core).intersection(row["main_numbers"]))
        log_prob = [math.log(model.probability(row["main_numbers"])) for model in [*components, mixture]]
        results.append(dict(date=row["draw_date"], expected_hits=expected_hits, hits=hits,
                            **{k: log_prob[0] - p for k, p in zip(MAIN_FIELDS, log_prob)}))
        logs = [weight + p for weight, p in zip(logs, log_prob)]
    return results


def bonus_replay(rows):
    results = []
    for i, row in enumerate(rows):
        if row["draw_date"] < "2026-09-04":
            continue
        field = dirichlet_field(rows[:i], 2)
        y = row["powerball"]
        ll, br = target_scores(field, y)
        flat_ll, flat_br = target_scores(uniform_field(), y)
        results.append(dict(date=row["draw_date"], pb=y, probability=field[y],
                            log_loss_delta=ll-flat_ll, brier_delta=br-flat_br))
    return results


def summarize(records, metrics):
    return dict(targets=len(records), december=records[-2:],
                means={k: statistics.mean(r[k] for r in records) for k in metrics})


def main():
    freeze = json.loads(subprocess.check_output(["git", "show", f"{REV}:{FREEZE}"], cwd=ROOT))
    for game, filename in (("Main", "draw_history.jsonl"), ("XTRA", "powerball_xtra_history.jsonl")):
        data = (ROOT / "data" / filename).read_text(encoding="utf-8").splitlines()
        rows = [r for line in data if (r := json.loads(line))["draw_date"] <= DATES[-1]]
        assert len(rows) == 54 and [r["draw_date"] for r in rows[-2:]] == list(DATES)
        print(game, "E0039", json.dumps(frozen_scores(freeze[game], rows)))
        if game == "Main":
            print("E0030", json.dumps(summarize(main_replay(rows), (*MAIN_FIELDS, "expected_hits", "hits"))))
            print("E0025", json.dumps(summarize(bonus_replay(rows), ("log_loss_delta", "brier_delta"))))


if __name__ == "__main__":
    main()
