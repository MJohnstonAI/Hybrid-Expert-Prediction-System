"""Run from the HEPS checkout with Python and NumPy. See protocol.md."""
from collections import defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "experiments/E0042"))
from replay import NUMBERS, ODDS, basket, cutoff, prefix_fields
from prototype import elementary
from validate_draws import validate_rows

U = 1 / math.comb(50, 5)
BASE = {"uniform": "uniform", "frequency": "frequency", "recent5": "recent5",
        "e0039": "hard", "adaptive": "recency_update", "e0042": "averaged"}
REGISTERED = ("adaptive", "e0039", "recent5")
CONTRASTS = {"integrated": "adaptive", "identity": "integrated", "failure": "integrated"}


def ledger():
    rows = [json.loads(s) for s in (ROOT/"data/draw_history.jsonl").read_bytes().splitlines()][:57]
    if len(rows) == 56:
        rows.append(json.loads((HERE/"supplement.json").read_bytes()))
    digest = sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    assert digest == "a1a5870ce33444f1a65c52fa6bf5e032c57766583e9668654a171d396c0cd1d4"
    assert not validate_rows(list(enumerate(rows, 1)), enforce_active_boundary=True)
    return rows


def second_moment(model):
    """Pair probabilities via degree-three elementary symmetric sums."""
    w = np.array(model.weights)
    e = elementary(w, 3)
    a, b = w[:, None], w[None, :]
    excluded = e[3] - (a+b)*e[2] + (a*a+a*b+b*b)*e[1] - (a+b)*(a*a+b*b)
    joint = a*b*excluded/model.z
    np.fill_diagonal(joint, model.marginals)
    return joint


def symmetrize(joint, tied):
    # Uniformly permute the tied identities. Average diagonal, pairs and
    # cross-group entries separately to preserve sampling without replacement.
    out = joint.copy()
    idx = np.array(sorted(tied))-1
    other = np.array(sorted(set(NUMBERS)-tied), dtype=int)-1
    block = joint[np.ix_(idx,idx)]
    out[np.ix_(idx,idx)] = (block.sum()-block.trace())/(len(idx)*(len(idx)-1))
    out[idx,idx] = block.trace()/len(idx)
    cross = joint[np.ix_(idx,other)].mean(axis=0)
    out[np.ix_(idx,other)] = cross
    out[np.ix_(other,idx)] = cross[:,None]
    return out


def integrated_terms(fields):
    recent, tilted = fields["recency_update"].models
    above, tied, seats = cutoff(fields["incumbent"].marginals)
    split = seats < len(tied)
    pair = second_moment(tilted)
    if split:
        assert len({recent.weights[n-1] for n in tied}) == 1
        pair = symmetrize(pair, tied)

    def likelihood(line):
        if not split:
            return tilted.probability(line)
        inside = len(above.intersection(line))
        drawn = len(tied.intersection(line))
        avg = math.fsum(math.comb(drawn,j)*math.comb(len(tied)-drawn,seats-j)*ODDS**(inside+j)
                        for j in range(max(0,seats-len(tied)+drawn), min(seats,drawn)+1))
        return math.prod(recent.weights[n-1] for n in line)*avg/math.comb(len(tied),seats)/tilted.z

    return second_moment(recent), pair, likelihood


def identity_signal(history, marginal, covariance):
    _, tied, seats = cutoff(marginal)
    z = np.zeros(50)
    if seats == len(tied):
        return z
    draws = np.zeros((len(history),50))
    for i,row in enumerate(history):
        draws[i,np.array(row["main_numbers"])-1] = 1
    overlap = draws[:-1] @ draws[-1]
    residual = (overlap-overlap.mean()) @ draws[1:] / (5+overlap.sum())
    idx = np.array(sorted(tied))-1
    z[idx] = residual[idx]-residual[idx].mean()
    outside = np.array(sorted(set(NUMBERS)-tied),dtype=int)-1
    assert np.max(abs((covariance@z)[outside]), initial=0) < 1e-11
    return z


def describe(marginal, priority, line, prob):
    selected = basket(marginal,priority)
    above,tied,seats = cutoff(marginal)
    hits = len(set(selected).intersection(line))
    return dict(basket=selected, hits=hits, expected=sum(marginal[n-1] for n in selected),
                neutral=len(above.intersection(line))+seats*len(tied.intersection(line))/len(tied),
                split=seats<len(tied), loss=math.log(U/prob), probability=prob)


def failures(date, line, profiles, priority, scores):
    for arm, marginal in profiles.items():
        values = [float(round(p,14)) for p in marginal]
        order = sorted(priority,key=lambda n:-values[n-1])
        assert sorted(order[:13]) == scores[arm]["basket"]
        for n in sorted(set(line)-set(order[:13])):
            v = values[n-1]
            others = [k for k in REGISTERED if k != arm and n in scores[k]["basket"]]
            yield dict(date=date,arm=arm,number=n,rank=order.index(n)+1,
                       rank_min=1+sum(p>v for p in values),rank_max=sum(p>=v for p in values),
                       probability=marginal[n-1],gap=values[order[12]-1]-v,
                       lost_tie=v==values[order[12]-1],retained_by=others)


def run(rows, offset):
    records, misses = [], []
    excess, opportunities = defaultdict(float), defaultdict(int)
    odds = 1.
    states = prefix_fields(rows,seed_offset=offset,with_recency_update=True)
    for t,(fields,priority,_) in zip(range(5,len(rows)),states):
        raw, tilted, likelihood = integrated_terms(fields)
        share = odds/(1+odds)
        joint = (1-share)*raw+share*tilted
        m = joint.diagonal()
        cov = joint-np.outer(m,m)
        assert abs(sum(m)-5)<1e-10 and np.max(abs(cov.sum(axis=1)))<1e-10
        local_share = fields["recency_update"].weights[1]
        profiles = {k:fields[v].marginals for k,v in BASE.items()}
        profiles["current_only"] = ((1-local_share)*raw+local_share*tilted).diagonal()
        profiles["integrated"] = m
        selected = set(basket(m,priority))
        supported = set().union(*(basket(profiles[k],priority) for k in REGISTERED))
        _,tied,_ = cutoff(m)
        categories = [("selected" if n in selected else "tie" if n in tied else "below",
                       n in supported) for n in NUMBERS]
        signals = dict(identity=identity_signal(rows[:t],m,cov),
                       failure=np.array([excess[k]/(20+opportunities[k]) for k in categories]))
        for k,z in signals.items():
            center = m@z
            assert 1+(sum(sorted(z)[:5])-center)/10 > 0
            profiles[k] = m+cov@z/10
            assert abs(sum(profiles[k])-5)<1e-10 and min(profiles[k])>0

        # All profiles and scoring functions are fixed before revealing this row.
        line = rows[t]["main_numbers"]
        date = rows[t]["draw_date"]
        p = {k:fields[v].probability(line) for k,v in BASE.items()}
        alt = likelihood(line)
        p["integrated"] = (1-share)*p["recent5"]+share*alt
        p["current_only"] = (1-local_share)*p["recent5"]+local_share*alt
        for k,z in signals.items():
            p[k] = p["integrated"]*(1+(sum(z[n-1] for n in line)-m@z)/10)
        scores = {k:describe(v,priority,line,p[k]) for k,v in profiles.items()}
        records.append(dict(date=date,winners=line,tilt_share=share,scores=scores))
        if offset==0:
            misses.extend(failures(date,line,profiles,priority,scores))
        odds *= alt/p["recent5"]
        for i,k in enumerate(categories):
            opportunities[k] += 1
            excess[k] += int(i+1 in line)-m[i]
    return records,misses


def summarize(records):
    summary = {}
    for k in records[0]["scores"]:
        data = [r["scores"][k] for r in records]
        counts = [sum(x["hits"]==i for x in data) for i in range(6)]
        summary[k] = dict(hits=sum(x["hits"] for x in data), expected=sum(x["expected"] for x in data),
                          neutral=sum(x["neutral"] for x in data),split=sum(x["split"] for x in data),
                          loss=sum(x["loss"] for x in data)/len(data),histogram=counts,
                          at_most_one=sum(counts[:2]),four_plus=sum(counts[4:]),five=counts[5])
    return summary


def contrasts(records):
    size = len(records)
    starts = np.random.default_rng(20261217).integers(size,size=(10000,13))
    idx = ((starts[:,:,None]+np.arange(4))%size).reshape(10000,size)
    results = {}
    for arm,base in CONTRASTS.items():
        item = dict(base=base,changed_dates=0,swaps=0,rescued=0,displaced=0)
        for r in records:
            scores = r["scores"]
            old,new = [set(scores[k]["basket"]) for k in (base,arm)]
            item["changed_dates"] += int(old!=new)
            item["swaps"] += len(new-old)
            item["rescued"] += len((new-old).intersection(r["winners"]))
            item["displaced"] += len((old-new).intersection(r["winners"]))
        for metric in ("hits","loss"):
            x = np.array([r["scores"][arm][metric]-r["scores"][base][metric] for r in records])
            means = x[idx].mean(axis=1)
            item[metric] = dict(delta=x.mean(),ci95=np.quantile(means,[.025,.975]).tolist(),
                                adjusted=np.quantile(means,[.025/6,1-.025/6]).tolist())
        results[arm] = item
    return results


def save(name,data):
    if name.endswith(".jsonl"):
        content = "".join(json.dumps(row,allow_nan=False)+"\n" for row in data)
    else:
        content = json.dumps(data,indent=2,allow_nan=False)+"\n"
    (HERE/name).write_text(content,encoding="utf8")


if __name__=="__main__":
    rows = ledger()
    results = {}
    for offset in range(0,8001,1000):
        records,misses = run(rows,offset)
        summary = summarize(records)
        results[offset] = dict(summary=summary,comparisons=contrasts(records))
        if offset==0:
            assert [summary[k]["hits"] for k in REGISTERED]==[78,80,65]
            save("dates.jsonl",records)
            save("misses.jsonl",misses)
        print(offset, {k:v["hits"] for k,v in summary.items()},flush=True)
    save("results.json",results)
