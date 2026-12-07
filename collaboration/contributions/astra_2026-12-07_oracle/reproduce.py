"""Independent NumPy implementation of PR 9's equal mixture and its controls."""
from itertools import combinations, islice
from math import comb
from pathlib import Path
import json
import subprocess
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
N = comb(13, 5)
TOTAL = comb(50, 5)
IDX = np.array(list(combinations(range(13), 5)))
PAIRS = list(combinations(range(5), 2))
TRIPLES = list(combinations(range(5), 3))
LANES = ("Main", "XTRA")
LEDGER_BLOBS = ("f0b91b744b9fc51614f3596c323d92e65cd67e6d", "65202c27fd242c0a75d42fb43e721096780708d8")


def ledger(game):
    filename = "draw_history.jsonl" if game == 0 else "powerball_xtra_history.jsonl"
    rows = [json.loads(s) for s in (ROOT / "data" / filename).read_text().splitlines()]
    rows = [r for r in rows if r["draw_date"] <= "2026-12-04"]
    archived = subprocess.check_output(["git","cat-file","blob",LEDGER_BLOBS[game]],cwd=ROOT)
    if rows != [json.loads(s) for s in archived.splitlines()]:
        raise ValueError(f"Input differs from pinned {LANES[game]} ledger")
    assert len(rows) == 54 and [r["draw_date"] for r in rows] == sorted({r["draw_date"] for r in rows})
    return rows


def uniforms(seed, count):
    """Vectorized Mulberry32, one 32-bit state increment per call."""
    x = np.uint32(seed) + np.arange(1, count+1, dtype=np.uint32) * np.uint32(0x6D2B79F5)
    y = (x ^ (x >> 15)) * (x | 1)
    y ^= y + ((y ^ (y >> 7)) * (y | 61))
    return (y ^ (y >> 14)).astype(np.float64) / 2**32


def pools(game, t, winner):
    # Each decoy stream advances 15 * 8 steps for every previous target.
    for stream, seed in enumerate((20261201, 20261231)):
        draws = uniforms(seed + 100000*game, (t-7)*120)[-120:].reshape(15, 8)
        for rep, u in enumerate(draws):
            pts = sorted(set(range(1, 51)).difference(winner))
            for j, r in enumerate(u):
                k = j + int(r * (len(pts)-j))
                pts[j], pts[k] = pts[k], pts[j]
            pool = np.array(sorted([*winner, *pts[:8]]))
            ties = uniforms(202612070 + game*1000000 + t*1000 + stream*100 + rep, N)
            yield pool, ties


def pct(x):
    order = np.argsort(x, kind="stable")
    v = x[order]
    # PR's tolerance compares with the first score of a tie block.
    starts = np.r_[0, np.flatnonzero(np.diff(v) > 1e-12)+1]
    ends = np.r_[starts[1:], N]
    if np.any(v[ends-1]-v[starts] > 1e-12):
        starts = [0]
        while (end := np.searchsorted(v, v[starts[-1]]+1e-12, side="right")) < N:
            starts.append(end)
        starts = np.array(starts)
        ends = np.r_[starts[1:], N]
    out = np.empty(N)
    out[order] = np.repeat((starts+ends-1)/(2*(N-1)), ends-starts)
    return out


def ranking(scores, ties):
    return np.lexsort((ties, -np.floor(scores*1e12+0.5)))


def features(lines):
    return [(lines % 10).sum(axis=1), lines.sum(axis=1), lines[:, -1]-lines[:, 0]]


def nulls():
    hist = [np.zeros(k, dtype=int) for k in (46, 251, 50)]
    source = combinations(range(1, 51), 5)
    while batch := list(islice(source, 40000)):
        for h, f in zip(hist, features(np.array(batch))):
            h += np.bincount(f, minlength=len(h))
    return [h / TOTAL for h in hist]


def hlookup(H):
    table = []
    for j, p in enumerate(H[-1]):
        null = np.zeros(3)
        for x in range(1, 51):
            null[int(np.sign(x-p))+1] += comb(x-1, j)*comb(50-x, 4-j)/TOTAL
        seq = np.sign(np.diff(H[:, j]))
        runs = []
        length = 0
        prev = 0
        for sign in seq:
            length = 0 if sign == 0 else 1 + (length if sign == prev else 0)
            runs.append(length)
            prev = sign
        if not runs[-1]:
            table.append(np.zeros(3))
            continue
        eligible = (np.array(runs[:-1]) > 0) & (seq[1:] != 0)
        close = eligible & (np.array(runs[:-1]) == runs[-1])
        sample = seq[1:][close if sum(close) >= 3 else eligible]
        odds = (sum(sample > 0)+1)/(sum(sample < 0)+1) * (null[2]/max(null[0], 1e-15))**.6
        lower = (1-null[1])/(1+odds)
        table.append(np.log(np.maximum([lower, null[1], lower*odds], 1e-15)/np.maximum(null, 1e-15)))
    return np.array(table)


def build(H, game, laws, spectral_override=None):
    t = len(H)
    counts = np.bincount(H.ravel(), minlength=51)
    recent = np.bincount(H[-5:].ravel(), minlength=51)
    pairs = np.zeros((51,51))
    last = np.full((51,51), -999)
    for i,row in enumerate(H):
        for a,b in combinations(row,2):
            pairs[a,b] += 1
            last[a,b] = i
    c = counts[1:] + 1
    P = pairs[1:,1:]
    A = np.maximum(0, np.log((P+P.T+.5)*t/np.outer(c,c)))
    np.fill_diagonal(A,0)
    denom = np.sqrt(np.outer(A.sum(axis=1),A.sum(axis=1)))
    L = np.eye(50) - np.divide(A,denom,out=np.zeros_like(A),where=denom>0)
    vals, vec = np.linalg.eigh(L)
    embed = vec[:, np.flatnonzero(vals>1e-8)[:3]]
    S = np.zeros_like(pairs)
    S[1:,1:] = -np.linalg.norm(embed[:,None]-embed[None,:],axis=2)
    if spectral_override is not None:
        S = spectral_override
    W = np.zeros_like(pairs)
    for a,b in zip(*np.where((pairs>=2)&(t-last<=3))):
        moves = {(a+d,b+d) for d in (-3,-2,-1,1,2,3)} if game else (
            {(a+d,b) for d in (1,2,3)} | {(a,b-d) for d in (1,2,3)})
        moves = {(x,y) for x,y in moves if 1<=x<y<=50} or {(a,b)}
        for x,y in moves:
            W[x,y] += (pairs[a,b]-1)/len(moves)
    Q = W[:,:,None]*W[:,None,:] + W[:,:,None]*W[None,:,:] + W[:,None,:]*W[None,:,:]
    # Only increasing triples have meaning.
    tri = np.array(list(combinations(range(1,51),3))).T
    qt = Q[tuple(tri)].sum()
    observed, expected = np.zeros(36), np.zeros(36)
    for i in range(5,t):
        past = np.bincount(H[i-5:i].ravel(), minlength=51)
        hot,warm,cold = [int(sum(mask)) for mask in (past[1:]>=2,past[1:]==1,past[1:]==0)]
        actual = past[H[i]]
        observed[6*sum(actual>=2)+sum(actual==1)] += 1
        for h in range(6):
            for w in range(6-h):
                expected[6*h+w] += comb(hot,h)*comb(warm,w)*comb(cold,5-h-w)/TOTAL
    fcp = np.log((observed+5)/(expected+5))
    delta = []
    hf = features(H)
    for f, law in zip(hf,laws):
        obs = np.bincount(abs(np.diff(f)), minlength=len(law))
        ex = sum(np.bincount(abs(np.arange(len(law))-x),weights=law,minlength=len(law)) for x in f[:-1])
        ratio = np.divide(obs*(t-1),ex,out=np.zeros_like(ex),where=ex>0)
        delta.append(np.where(ex>0,np.log((ratio+20)/(t-1+20)),0))
    hlr = hlookup(H)

    def fields(lines):
        rc = recent[lines]
        recent_score = np.log1p(rc/10).sum(axis=1)
        shape = fcp[6*(rc>=2).sum(axis=1)+(rc==1).sum(axis=1)]
        freq = recent_score+shape
        spec = sum(S[lines[:,a],lines[:,b]] for a,b in PAIRS)
        disp = (100+122.5*sum(W[lines[:,a],lines[:,b]] for a,b in PAIRS))/(100+W.sum())
        pd = disp if not qt else .95*disp + .05*1960*sum(Q[lines[:,a],lines[:,b],lines[:,c]] for a,b,c in TRIPLES)/qt
        pattern = pct(hlr[np.arange(5),np.sign(lines-H[-1])+1].sum(axis=1))
        for f, prior, tab in zip(features(lines),hf,delta):
            pattern += pct(tab[abs(f-prior[-1])])
        pattern /= 4
        spectral = pct(spec)
        probs = np.exp(np.log(4)*np.array([pct(freq),pct(pattern),spectral,pct(pd)]))
        mixture = ((probs / probs.sum(axis=1)[:,None]).sum(axis=0) + 1/N)/5
        previous = (pattern+pct(shape)+(spectral+pct(disp))/2)/3 if game else freq
        return mixture, previous, recent_score
    return fields


def run(spectra=None):
    laws = nulls()
    results = {}
    for game,name in enumerate(LANES):
        rows = ledger(game)
        H = np.array([r["main_numbers"] for r in rows])
        target_rows = []
        for t in range(8,len(rows)):
            model = build(H[:t],game,laws,None if spectra is None else spectra[game,t-8])
            rec = dict(date=rows[t]["draw_date"], mepf=0, previous=0, top50=0, top100=0, top200=0, loss=0.)
            for pool,ties in pools(game,t,H[t]):
                lines = pool[IDX]
                wi = np.flatnonzero(np.all(lines==H[t],axis=1)).item()
                q,prev,_ = model(lines)
                rank = np.flatnonzero(ranking(q,ties)==wi).item()+1
                for key,k in (("mepf",20),("top50",50),("top100",100),("top200",200)):
                    rec[key] += int(rank<=k)
                rec["loss"] -= np.log(N*q[wi])/30
                rec["previous"] += int(wi in ranking(prev,ties)[:20])
            target_rows.append(rec)
        results[name] = target_rows
    return results


if __name__ == "__main__":
    print(json.dumps(run(),indent=2))
