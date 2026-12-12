"""Freeze or score the 8 December Main K13 comparison."""
import argparse
from collections import deque
from datetime import date, datetime, timedelta, timezone
import hashlib
from itertools import combinations
import json
import math
import os
from pathlib import Path
import random
import tempfile
from urllib.parse import urlparse

from replay import ROOT, Mixture, SEED, basket, freeze_k13, prefix_fields
from prototype import basket_mass
from k13_scoring import score_k13_fields
from score_prediction import score_prediction
from validate_draws import DEFAULT_LEDGER, load_jsonl, validate_rows

TARGET = "2026-12-08"
CUTOFF = "2026-12-04"
SAST = timezone(timedelta(hours=2))
CYCLE = ROOT / "cycles" / TARGET
FREEZE = CYCLE / "pre_draw/main_k13.json"
SCORE = CYCLE / "post_draw/main_k13_scorecard.json"
LINES = CYCLE / "pre_draw/main_paper_lines.json"
LINE_SCORE = CYCLE / "post_draw/main_paper_lines_scorecard.json"
BASKET_HASH = "3be2f27816ee8cc46fa5003eb4db34791c244943642e8fb52fa91eb3088f684a"
ARMS = {"adaptive_discount": "recency_update", "e0039": "hard", "recent5": "recent5"}
UNIFORM = 1 / math.comb(50, 5)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def write_once(path, value):
    """Publish a complete JSON atomically and refuse replacement."""
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    tmp = Path(stream.name)
    try:
        with stream:
            stream.write((json.dumps(value, indent=2, allow_nan=False) + "\n").encode())
            stream.flush()
            os.fsync(stream.fileno())
        if os.name == "nt":
            os.rename(tmp, path)  # Windows rename refuses an existing destination.
        else:
            os.link(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def terms(model, weight=1.0):
    if isinstance(model, Mixture):
        for part, share in zip(model.models, model.weights):
            yield from terms(part, weight * share)
    else:
        yield dict(share=weight, weights=list(model.weights), normalizer=model.z)


def make_freeze(rows, now):
    if len(rows) != 54 or rows[-1]["draw_date"] != CUTOFF or rows[-1]["draw_id"] != 54:
        raise ValueError("The freeze requires the canonical 54-row Main prefix through 4 December")
    if now.astimezone(SAST).date() >= date.fromisoformat(TARGET):
        raise ValueError("The pre-draw freeze window has closed")
    fields, priority, _ = deque(prefix_fields(rows, with_recency_update=True), maxlen=1)[0]
    arms = {}
    for name, key in ARMS.items():
        model = fields[key]
        chosen = basket(model.marginals, priority)
        arms[name] = dict(**freeze_k13(chosen, model.marginals), components=list(terms(model)),
                          p_four_plus=basket_mass(model, chosen, 4), p_five=basket_mass(model, chosen, 5))
    payload = dict(game="Main", target_date=TARGET, target_draw_id=55, frozen_at=now.isoformat(),
                   status="paper_trading_only", source_rows=54, source_through=CUTOFF,
                   source_sha256=digest(rows), tie_seed=SEED + len(rows), tie_priority=priority,
                   uniform_line_probability=UNIFORM, fields=arms)
    return dict(**payload, forecast_sha256=digest(payload))


def line_probability(field, line):
    return sum(c["share"] * math.prod(c["weights"][n-1] for n in line) / c["normalizer"]
               for c in field["components"])


def freeze_lines(artifact, rows, now):
    if now.astimezone(SAST).date() >= date.fromisoformat(TARGET) or len(rows) != 54:
        raise ValueError("The three lines must be frozen before the target date and reveal")
    if score(artifact, rows)["forecast_sha256"] != BASKET_HASH:
        raise ValueError("Expected the published December 8 K13 parent")
    bonuses = random.Random(int(BASKET_HASH, 16)).sample(range(1, 17), len(ARMS))
    slates = []
    for arm, bonus in zip(ARMS, bonuses):
        field = artifact["fields"][arm]
        ranked = sorted(combinations(sorted(field["basket"]), 5),
                        key=lambda line: (-round(line_probability(field, line) / UNIFORM, 12), line))
        chosen = next(line for line in ranked if all(len(set(line).intersection(s["main"])) <= 2 for s in slates))
        slates.append(dict(lane=arm, main=list(chosen), powerball=bonus,
                           full_line_probability=line_probability(field, chosen)))
    payload = dict(game="Main", target_draw_date=TARGET, target_draw_id=55, generated_at=now.isoformat(),
                   status="paper_trading_only", basket_forecast_sha256=BASKET_HASH, slates=slates)
    return dict(**payload, lines_sha256=digest(payload))


def score_lines(line_artifact, baskets, basket_result, rows):
    payload = line_artifact.copy()
    sha = payload.pop("lines_sha256")
    if (digest(payload) != sha or payload["basket_forecast_sha256"] != BASKET_HASH
            or basket_result["forecast_sha256"] != BASKET_HASH or payload["game"] != "Main"
            or payload["target_draw_date"] != TARGET or payload["target_draw_id"] != 55
            or datetime.fromisoformat(payload["generated_at"]).astimezone(SAST).date() >= date.fromisoformat(TARGET)
            or [s["lane"] for s in payload["slates"]] != list(ARMS)):
        raise ValueError("Paper line freeze failed identity, time or hash verification")
    for line in payload["slates"]:
        if not set(line["main"]).issubset(baskets["fields"][line["lane"]]["basket"]):
            raise ValueError("Paper line is outside its frozen basket")
    result = dict(status=basket_result["status"], target_date=TARGET, basket_forecast_sha256=BASKET_HASH,
                  lines_sha256=sha)
    if result["status"] == "scored":
        report = score_prediction(payload, rows[54])
        result.update(target=report["target"], per_line=report["per_slate"], portfolio=report["portfolio_metrics"])
    return result


def score(artifact, rows):
    payload = artifact.copy()
    sha = payload.pop("forecast_sha256")
    if (digest(payload) != sha or payload["game"] != "Main" or payload["target_date"] != TARGET
            or payload["target_draw_id"] != 55 or set(payload["fields"]) != set(ARMS)
            or datetime.fromisoformat(payload["frozen_at"]).astimezone(SAST).date() >= date.fromisoformat(TARGET)
            or payload["source_rows"] != 54 or digest(rows[:54]) != payload["source_sha256"]):
        raise ValueError("Freeze identity, hash, timestamp or canonical source prefix failed verification")
    pending = dict(status="awaiting_verified_main_result", target_date=TARGET, forecast_sha256=sha)
    if len(rows) == 54:
        return pending
    target = rows[54]
    if target["draw_id"] != 55 or target["draw_date"] != TARGET or target.get("game_variant", "main") != "main":
        raise ValueError("Expected Main draw 55 dated 8 December")
    host = (urlparse(target.get("source_url") or "").hostname or "").removeprefix("www.")
    if (host not in {"powerball.net", "lottery.co.za", "nationallottery.co.za"}
            or "user_reported_pending_external_verification" in target["data_quality_flags"]):
        return pending
    line = target["main_numbers"]
    fields = payload["fields"]
    metrics = score_k13_fields(fields, line)
    for name, field in fields.items():
        p = line_probability(field, line)
        m = metrics[name]
        hits = m["actual_hits"]
        m.update(matched=sorted(set(line).intersection(field["basket"])), exactly_four=hits == 4,
                 four_plus=hits >= 4, all_five=hits == 5, p_four_plus=field["p_four_plus"],
                 p_five=field["p_five"], full_line_probability=p, line_log_loss=-math.log(p),
                 line_log_loss_minus_uniform=math.log(UNIFORM/p))
    for m in metrics.values():
        m["line_log_loss_minus_recent5"] = m["line_log_loss"] - metrics["recent5"]["line_log_loss"]
    return dict(status="scored", game="Main", target_date=TARGET, target_draw_id=55,
                main_numbers=line, source_url=target["source_url"], forecast_sha256=sha,
                uniform_line_probability=UNIFORM, metrics=metrics)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "freeze-lines", "score"))
    parser.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    args = parser.parse_args()
    numbered = load_jsonl(args.ledger)
    errors = validate_rows(numbered, enforce_active_boundary=True)
    if errors:
        raise ValueError("\n".join(errors))
    rows = [row for _, row in numbered]
    if args.action == "freeze":
        record = make_freeze(rows, datetime.now(SAST))
        write_once(FREEZE, record)
        print(record["forecast_sha256"])
        return
    baskets = json.loads(FREEZE.read_text(encoding="utf-8"))
    if args.action == "freeze-lines":
        record = freeze_lines(baskets, rows, datetime.now(SAST))
        write_once(LINES, record)
        print(record["lines_sha256"])
        return
    record = score(baskets, rows)
    lines = score_lines(json.loads(LINES.read_text(encoding="utf-8")), baskets, record, rows)
    if record["status"] == "scored":
        for path, report in ((SCORE, record), (LINE_SCORE, lines)):
            try:
                write_once(path, report)
            except FileExistsError:
                if json.loads(path.read_text(encoding="utf-8")) != report:
                    raise ValueError(f"Existing scorecard differs from verified result: {path}")
    print(json.dumps(dict(**record, paper_lines=lines), indent=2))


if __name__ == "__main__":
    main()
