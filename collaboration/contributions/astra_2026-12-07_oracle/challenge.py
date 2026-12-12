"""Walk-forward Johnson-scheme interaction test at fixed oracle acquisition."""
from itertools import combinations, islice
from math import comb
import numpy as np

from reproduce import IDX, LANES, N, TOTAL, build, ledger, nulls, pools, ranking
from verify import archived_spectra, dump


def basis():
    j = np.arange(6)
    mu = np.array([comb(5,int(x))*comb(45,5-int(x))/TOTAL for x in j])
    weighted = np.sqrt(mu[:,None]) * np.vander(j,4,increasing=True)
    orthogonal, _ = np.linalg.qr(weighted)
    e = orthogonal[:,1:] / np.sqrt(mu[:,None])
    return e * np.sign(e[-1])


def membership(anchors):
    member = np.zeros((51,5),dtype=np.int8)
    member[anchors,np.arange(5)[:,None]] = 1
    return member


def coordinates(lines, member, e):
    overlap = member[lines].sum(axis=1)
    return e[overlap].mean(axis=1)


def coefficients(signal, variance, e):
    c = signal/(20+variance)
    worst = (c*e).min(axis=0)
    return c * (.25/np.maximum(.25,-worst))


def legal_space_check(anchors,e):
    member = membership(anchors)
    source = combinations(range(1,51),5)
    first = np.zeros(3)
    second = np.zeros((3,3))
    single = np.zeros((51,2))
    pair = np.zeros(51*51)
    for_batch = 30000
    while batch := list(islice(source,for_batch)):
        lines = np.array(batch)
        f = coordinates(lines,member,e)
        first += f.sum(axis=0)
        second += f.T@f
        for i in range(5):
            for d in (1,2):
                single[:,d-1] += np.bincount(lines[:,i],weights=f[:,d],minlength=51)
            for j in range(i):
                pair += np.bincount(51*lines[:,j]+lines[:,i],weights=f[:,2],minlength=51*51)
    prediction = coordinates(anchors,member,e).mean(axis=0)/e[-1]
    errors = dict(means=np.max(abs(first/TOTAL)), covariance=np.max(abs(second/TOTAL-np.diag(prediction))),
                  conditional_singleton=np.max(abs(single))/comb(49,4),
                  conditional_pair=np.max(abs(pair))/comb(48,3))
    assert max(errors.values()) < 1e-10, errors
    return errors


def field_scores(weights, ties):
    q = weights/weights.sum()
    return q, ranking(q,ties)


def lane(game,e,laws,spectra):
    rows = ledger(game)
    H = np.array([r["main_numbers"] for r in rows])
    signal, variance = np.zeros(3), np.zeros(3)
    output = []
    for t in range(5,len(rows)):
        anchors = H[t-5:t]
        member = membership(anchors)
        c = coefficients(signal,variance,e)
        realized = coordinates(H[t:t+1],member,e)[0]
        if t>=8:
            model = build(H[:t],game,laws,spectra[t-8])
            arms = {}
            gates = {k:0 for k in ("top200","top100","direct_only","cascade_only")}
            fifth = {"D12":0., "D123":0.}
            global_loss = {n:-np.log(1+sum((c*realized)[i] for i in ds)) for n,ds in
                           {"D1":[0],"D12":[0,1],"D23":[1,2],"D123":[0,1,2]}.items()}
            for rep,(pool,ties) in enumerate(pools(game,t,H[t])):
                lines = pool[IDX]
                q,prev,recent = model(lines)
                terms = coordinates(lines,member,e)*c
                ratios = {"D1":1+terms[:,0],"D12":1+terms[:,:2].sum(axis=1),
                          "D23":1+terms[:,1:].sum(axis=1),"D123":1+terms.sum(axis=1)}
                assert min(x.min() for x in ratios.values()) >= .25-1e-12
                forecasts = {n:field_scores(w,ties) for n,w in ratios.items()}
                forecasts.update(MEPF=(q,ranking(q,ties)), previous=(None,ranking(prev,ties)),
                                 recent5=(None,ranking(recent,ties)), uniform=field_scores(np.ones(N),ties))
                top200 = forecasts["D1"][1][:200]
                order2 = forecasts["D12"][1]
                top100 = order2[np.isin(order2,top200)][:100]
                order3 = forecasts["D123"][1]
                cascade = order3[np.isin(order3,top100)][:20]
                forecasts["cascade"] = None,cascade

                matches = np.isin(lines,H[t])
                overlap = matches.sum(axis=1)
                wi = np.flatnonzero(overlap==5).item()
                direct_hit = wi in order3[:20]
                gate_hit = wi in cascade
                for n,event in zip(gates,(wi in top200,wi in top100,direct_hit and not gate_hit,gate_hit and not direct_hit)):
                    gates[n] += int(event)
                for n,(prob,order) in forecasts.items():
                    top = order[:20]
                    assert len(set(top))==20
                    a = arms.setdefault(n,dict(hits=0,four=0,streams=[0,0]))
                    hit = int(wi in top)
                    a["hits"] += hit
                    a["streams"][rep//15] += hit
                    a["four"] += int(overlap[top].max()>=4)
                    if prob is not None:
                        a["loss"] = a.get("loss",0.)-np.log(N*prob[wi])/30
                        a["mass"] = a.get("mass",0.)+prob[top].sum()/30
                for nucleus in combinations(H[t],4):
                    mask = np.isin(lines,nucleus).sum(axis=1)==4
                    assert mask.sum()==9
                    for n in fifth:
                        w = ratios[n]
                        fifth[n] -= np.log(9*w[wi]/w[mask].sum())/150
            output.append(dict(date=rows[t]["draw_date"],arms=arms,gates=gates,fifth=fifth,global_loss=global_loss))
        signal += realized
        variance += coordinates(anchors,member,e).mean(axis=0)/e[-1]
    return output


def summarize(rows):
    count = len(rows)
    rng = np.random.default_rng(20261207)
    starts = rng.integers(count,size=(10000,(count+3)//4))
    indices = ((starts[:,:,None]+np.arange(4))%count).reshape(10000,-1)[:,:count]
    def interval(values):
        x = np.array(values)
        return [float(x.mean()),*np.quantile(x[indices].mean(axis=1),[.025,.975]).tolist()]
    arms = {}
    for name in rows[0]["arms"]:
        data = [r["arms"][name] for r in rows]
        out = {k:sum(a[k] for a in data) for k in ("hits","four")}
        out["stream_hits"] = np.sum([a["streams"] for a in data],axis=0).tolist()
        for k in ("mass","loss"):
            if k in data[0]:
                out[k] = np.mean([a[k] for a in data])
        arms[name] = out
    pairs = {}
    for a,b in (("D123","MEPF"),("D123","previous"),("D12","D1"),("D123","D12"),
                ("D23","uniform"),("cascade","D123"),("MEPF","previous")):
        for metric in ("hits","loss"):
            if metric in arms[a] and metric in arms[b]:
                scale = 30 if metric=="hits" else 1
                pairs[f"{a}-{b}/{metric}"] = interval([(r["arms"][a][metric]-r["arms"][b][metric])/scale for r in rows])
    gates = {k:sum(r["gates"][k] for r in rows) for k in rows[0]["gates"]}
    fifth = {k:interval([r["fifth"][k] for r in rows]) for k in rows[0]["fifth"]}
    fifth["increment"] = interval([r["fifth"]["D123"]-r["fifth"]["D12"] for r in rows])
    global_loss = {k:interval([r["global_loss"][k] for r in rows]) for k in rows[0]["global_loss"]}
    return dict(arms=arms,paired=pairs,gates=gates,fifth=fifth,global_loss=global_loss)


if __name__=="__main__":
    e = basis()
    anchors = np.array([r["main_numbers"] for r in ledger(0)[3:8]])
    checks = legal_space_check(anchors,e)
    laws = nulls()
    spectra = archived_spectra()
    targets = {name:lane(game,e,laws,spectra[game]) for game,name in enumerate(LANES)}
    dump("challenge_targets.json",targets)
    summary = {n:summarize(rows) for n,rows in targets.items()}
    dump("summary.json",dict(checks=checks,lanes=summary))
    for n,s in summary.items():
        print(n,{a:v["hits"] for a,v in s["arms"].items()})
