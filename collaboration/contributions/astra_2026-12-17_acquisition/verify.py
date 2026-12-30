"""Cross-check archived scores and enumerate small incumbent ties independently."""
from itertools import combinations
import json
import math
import numpy as np

from study import HERE, NUMBERS, ODDS, cutoff, ledger, prefix_fields, integrated_terms, summarize
from prototype import SubsetModel, elementary


def check_averaging(rows):
    cases = choices = 0
    for t,(fields,_,split) in enumerate(prefix_fields(rows,with_recency_update=True),5):
        if t == len(rows):
            break
        above,tied,seats = cutoff(fields["incumbent"].marginals)
        size = math.comb(len(tied),seats)
        if not split or size>40:
            continue
        _,matrix,probability = integrated_terms(fields)
        line = rows[t]["main_numbers"]
        expected = np.zeros((50,50))
        total = 0.
        for subset in combinations(tied,seats):
            core = above.union(subset)
            w = [x*(ODDS if n in core else 1.) for n,x in enumerate(fields["recent5"].weights,1)]
            model = SubsetModel(w)
            total += model.probability(line)
            expected += np.diag(model.marginals)
            # Independently remove both coordinates before computing e3.
            for i,j in combinations(range(50),2):
                rest = w[:i]+w[i+1:j]+w[j+1:]
                pair = w[i]*w[j]*elementary(rest,3)[3]/model.z
                expected[i,j] += pair
                expected[j,i] += pair
        np.testing.assert_allclose(expected/size,matrix,rtol=0,atol=1e-12)
        assert math.isclose(total/size,probability(line),rel_tol=1e-12)
        cases += 1
        choices += size
    assert cases
    print("Split dates checked:",cases,"explicit incumbent groups:",choices)


def check_scores(rows):
    dates = [json.loads(s) for s in (HERE/"dates.jsonl").read_bytes().splitlines()]
    misses = [json.loads(s) for s in (HERE/"misses.jsonl").read_bytes().splitlines()]
    results = json.loads((HERE/"results.json").read_bytes())
    for arm,data in summarize(dates).items():
        stored = results["0"]["summary"][arm].copy()
        # JSON reload changes NumPy scalars to Python floats before summation.
        assert math.isclose(data.pop("expected"),stored.pop("expected"),rel_tol=0,abs_tol=1e-12)
        assert data==stored
    excluded = set()
    for r,target in zip(dates,rows[5:],strict=True):
        assert r["date"]==target["draw_date"] and r["winners"]==target["main_numbers"]
        for arm,s in r["scores"].items():
            b = set(s["basket"])
            assert len(b)==len(s["basket"])==13 and b.issubset(NUMBERS)
            assert len(b.intersection(r["winners"]))==s["hits"]
            excluded.update((r["date"],arm,n) for n in set(r["winners"])-b)
    assert len(excluded)==len(misses)
    assert excluded=={(m["date"],m["arm"],m["number"]) for m in misses}
    for arm in ("integrated","identity"):
        losses = [path["summary"][arm]["loss"] for path in results.values()]
        assert max(losses)-min(losses)<1e-12
    print("Reconciled",len(dates),"dates and",len(misses),"exclusions.")


if __name__=="__main__":
    data = ledger()
    check_averaging(data)
    check_scores(data)
