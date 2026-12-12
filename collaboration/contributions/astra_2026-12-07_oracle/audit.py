"""Independent consistency checks and diagnostics from saved target scorecards."""
import json
from math import comb, log2
import numpy as np

from reproduce import LANES, N
from verify import HERE, SRC, blob, dump


def information_floor(rate, baseline):
    miss = (1-rate)*log2((1-rate)/(1-baseline)) if rate<1 else 0.
    return rate*log2(rate/baseline)+miss


def audit():
    archive = json.loads(blob(f"{SRC}/results.json"))
    targets = json.loads((HERE/"challenge_targets.json").read_text())
    summary = json.loads((HERE/"summary.json").read_text())
    baseline = 20/N
    bound = 36/N
    result = dict(uniform_top20=baseline, mepf_mass_bound=bound,
                  uniform_four_plus=1-comb(N-41,20)/comb(N,20),
                  required_bits={str(s):information_floor(s,baseline) for s in (70/1380,.1,.2,.95,1)},
                  lanes={})
    for ref,game in zip(archive,LANES):
        rows = targets[game]
        a = summary["lanes"][game]["arms"]
        for r,up in zip(rows,ref["perTarget"],strict=True):
            assert r["date"]==up["date"]
            for ours,theirs in (("MEPF","equal_mix"),("previous","previous_leader"),("recent5","recent5")):
                assert r["arms"][ours]["hits"]==round(30*up["h"][theirs])
        np.testing.assert_allclose(a["MEPF"]["loss"],ref["logs"]["equal"],atol=1e-12,rtol=0)
        for ours,theirs in (("MEPF","equal_mix"),("previous","previous_leader"),("recent5","recent5")):
            assert a[ours]["four"]==round(1380*ref["result"][theirs]["all"]["four"])
        hits = np.array([r["arms"]["MEPF"]["hits"] for r in rows])
        mass = np.array([r["arms"]["MEPF"]["mass"] for r in rows])
        assert max(mass)<=bound
        rng = np.random.default_rng(20261207)
        size = len(rows)
        starts = rng.integers(size,size=(10000,(size+3)//4))
        indices = ((starts[:,:,None]+np.arange(4))%size).reshape(10000,-1)[:,:size]
        gaps = hits/30-mass
        result["lanes"][game] = dict(positive_dates=int(sum(hits>0)),
            top_three_hits=int(sum(sorted(hits)[-3:])),total_hits=int(sum(hits)),
            top20_mean_mass=float(mass.mean()),observed_minus_assigned=float(gaps.mean()),
            gap_interval=np.quantile(gaps[indices].mean(axis=1),[.025,.975]).tolist(),
            leave_one_out_rates=[float((sum(hits)-v)/(30*(size-1))) for v in (max(hits),min(hits))])
    dump("audit.json",result)
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    audit()
