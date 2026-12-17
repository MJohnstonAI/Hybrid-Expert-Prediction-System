"""Score the frozen Main portfolio after the verified draw enters the ledger."""
import argparse
import json
import math
from pathlib import Path
import sys
from urllib.parse import urlparse

CYCLE = Path(__file__).resolve().parent
ROOT = CYCLE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E0042"))
from prospective import (UNIFORM, digest, line_probability, load_jsonl,
                         score_k13_fields, score_prediction, validate_rows, write_once)

HASH = "496ebfdd9e93c90bfccfb5c4295dbf6091ad41ea704aa63b7b9ceb608730e91c"


def score(ledger):
    forecast = json.loads((CYCLE / "pre_draw/main_paper_lines.json").read_bytes())
    if forecast.pop("forecast_sha256") != HASH or digest(forecast) != HASH:
        raise ValueError("December 18 freeze hash mismatch")
    numbered = load_jsonl(ledger)
    errors = validate_rows(numbered, enforce_active_boundary=True)
    if errors:
        raise ValueError(errors)
    rows = [row for _, row in numbered]
    if digest(rows[:57]) != forecast["source_sha256"]:
        raise ValueError("Training prefix differs from the December 18 freeze")
    if len(rows) == 57:
        return None
    target = rows[57]
    host = (urlparse(target.get("source_url") or "").hostname or "").removeprefix("www.")
    if (target["draw_id"] != 58 or target["draw_date"] != "2026-12-18"
            or target.get("game_variant", "main") != "main"
            or host not in {"powerball.net", "lottery.co.za", "nationallottery.co.za"}
            or any("pending" in flag for flag in target["data_quality_flags"])):
        raise ValueError("Require verified December 18 Main draw 58")
    report = score_prediction(forecast, target)
    fields = forecast["fields"]
    line = target["main_numbers"]
    metrics = score_k13_fields(fields, line)
    recent = line_probability(fields["recent5"], line)
    for name, field in fields.items():
        p = line_probability(field, line)
        hits = metrics[name]["actual_hits"]
        metrics[name].update(matched=sorted(set(field["basket"]).intersection(line)),
                             exactly_four=hits == 4, four_plus=hits >= 4, all_five=hits == 5,
                             p_four_plus=field["p_four_plus"], p_five=field["p_five"],
                             full_line_probability=p, line_log_loss=-math.log(p),
                             line_log_loss_minus_uniform=math.log(UNIFORM/p),
                             line_log_loss_minus_recent5=math.log(recent/p))
    common = dict(status="scored", game="Main", forecast_sha256=HASH,
                  target=report["target"], source_url=target["source_url"])
    return {
        "main_k13_scorecard.json": dict(**common, metrics=metrics, uniform_line_probability=UNIFORM),
        "main_paper_lines_scorecard.json": dict(**common, per_line=report["per_slate"],
            portfolio=report["portfolio_metrics"], by_model=report["lane_metrics"]),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=ROOT / "data/draw_history.jsonl")
    args = parser.parse_args()
    cards = score(args.ledger)
    if cards is None:
        print("Awaiting verified Main draw 58")
    else:
        for filename, card in cards.items():
            path = CYCLE / "post_draw" / filename
            try:
                write_once(path, card)
            except FileExistsError:
                if json.loads(path.read_bytes()) != card:
                    raise ValueError(f"Different scorecard already exists at {path}")
            print(path)
