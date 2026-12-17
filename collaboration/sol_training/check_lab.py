"""Read-only HEPS exercises. Python 3.10+, standard library, no network."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from math import comb, isclose, log
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE = "63241b9d5dabfd70da24c1e19e7ccdfe09079331"
FREEZE = "8c5560b8812f3b380129a07243bdd699545af43b"
SOL = "22f20cb8d0f03c18db5afb17edf98cd8ade94990"
ASTRA = "2dd22c8eb449c17089aca0d8d7f0dc84d8656564"
TOTAL = comb(50, 5)


def read(rev, path):
    """Use the provenance manifest in the packet, or immutable local Git objects."""
    index = ROOT / "SOURCES.json"
    if index.exists():
        name = ("dec18/" if rev == FREEZE else "") + path
        entry = json.loads(index.read_bytes())[name]
        data = (ROOT / name).read_bytes()
        if entry["commit"] != rev or sha256(data).hexdigest() != entry["sha256"]:
            raise ValueError(f"Source mismatch for {name}")
        return data
    return subprocess.check_output(["git", "show", f"{rev}:{path}"], cwd=ROOT)


def digest(data):
    return sha256(json.dumps(data, sort_keys=True, allow_nan=False).encode()).hexdigest()


def covered(lines):
    # The original line occurs five times. Set union counts it once.
    return {tuple(sorted((*four, n))) for line in lines
            for four in combinations(line, 4) for n in range(1, 51) if n not in four}


def score_december_8():
    cycle = "cycles/2026-12-08/"
    baskets = json.loads(read(BASE, cycle+"pre_draw/main_k13.json"))
    tickets = json.loads(read(BASE, cycle+"pre_draw/main_paper_lines.json"))
    result = json.loads(read(BASE, "data/draw_history.jsonl").splitlines()[54])
    assert result["draw_date"] == "2026-12-08"
    winning = set(result["main_numbers"])
    hits = {k: sorted(winning.intersection(v["basket"])) for k,v in baskets["fields"].items()}
    lines = [(sorted(winning.intersection(x["main"])), x["powerball"] == result["powerball"])
             for x in tickets["slates"]]
    cards = json.loads(read(BASE, cycle+"post_draw/main_k13_scorecard.json"))
    assert hits == {k: v["matched"] for k,v in cards["metrics"].items()}
    scored = json.loads(read(BASE, cycle+"post_draw/main_paper_lines_scorecard.json"))
    assert lines == [(x["matched_main_numbers"], x["powerball_hit"]) for x in scored["per_line"]]
    print("December 8 basket matches", hits, "and board (matches, PB) pairs", lines)


def compare_coverage():
    frozen = json.loads(read(FREEZE, "cycles/2026-12-18/pre_draw/main_paper_lines.json"))
    rows = [json.loads(s) for s in read(FREEZE, "data/draw_history.jsonl").splitlines()]
    assert len(rows) == 57 and rows[-1] == frozen["verified_supplement"]
    assert digest(rows) == frozen["source_sha256"]
    assert frozen.pop("forecast_sha256") == digest(frozen)
    lines = [s["main"] for s in frozen["slates"]]
    assert len(lines) == 20
    assert all(set(s["main"]) <= set(frozen["fields"][s["lane"]]["basket"]) for s in frozen["slates"])
    assert max(len(set(x).intersection(y)) for x,y in combinations(lines, 2)) == 2
    sol = json.loads(read(SOL, "collaboration/contributions/chatgpt_2026-12-17_weighted_assembly/results.json"))
    assert sol["friday"]["greedy"]["lines"] == lines
    a = covered(lines)
    b = covered(sol["friday"]["local"]["lines"])
    assert len(a) == len(b) == 20*(1+5*45)
    print("Main 4+ states per portfolio", len(a), "shared", len(a & b),
          "exclusive per side", len(a-b), "uniform 4+ rate", len(a)/TOTAL)
    print("Main model allocation", dict(Counter(s["lane"] for s in frozen["slates"])))
    return rows


def audit_acquisition(rows):
    folder = "collaboration/contributions/astra_2026-12-17_acquisition/"
    dates = [json.loads(s) for s in read(ASTRA, folder+"dates.jsonl").splitlines()]
    summary = json.loads(read(ASTRA, folder+"results.json"))["0"]["summary"]
    assert len(dates) == 52
    counts = Counter()
    losses = Counter()
    for day, row in zip(dates, rows[5:], strict=True):
        assert day["date"] == row["draw_date"] and day["winners"] == row["main_numbers"]
        for arm, values in day["scores"].items():
            chosen = set(values["basket"])
            assert len(chosen) == len(values["basket"]) == 13
            counts[arm] += len(chosen.intersection(day["winners"]))
            losses[arm] += -log(values["probability"]*TOTAL)
    for arm, data in summary.items():
        assert counts[arm] == data["hits"]
        assert isclose(losses[arm]/len(dates), data["loss"], abs_tol=1e-12)
        print(f"{arm:14} {counts[arm]:2}/260   loss delta {losses[arm]/len(dates):+.6f} nats/draw")
    print("Checks passed. These are archive checks. Refit the models separately.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable Python assertions for this exercise.")
    print("Uniform K13 expected hits", 13*5/50, "P(4+)", (comb(13,4)*37+comb(13,5))/TOTAL)
    score_december_8()
    audit_acquisition(compare_coverage())
