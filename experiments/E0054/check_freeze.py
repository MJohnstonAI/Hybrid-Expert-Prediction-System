"""Read-only preflight and optional verification of an externally pinned paper file.
Never writes forecasts. Main only, E0042 rotating benchmark, two explicit cutoffs.
"""
import argparse
from pathlib import Path
import hashlib
import json
import random
import numpy as np
from fields import elementary, SEED
from portfolio import validate, exposure
from replay import preflight, state, load, verify_input, ARMS, TOTAL, ranked, assemble
from tie_audit import leaves

LANES = ('adaptive_discount','e0039','recent5')
ARCHIVE = '496ebfdd9e93c90bfccfb5c4295dbf6091ad41ea704aa63b7b9ceb608730e91c'
LIMITS = {'2026-12-18':57, '2026-12-25':59}


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def source_report(rows,target):
    h = load()
    verify_input(h)
    n = LIMITS[target]
    require(len(rows)==n,'Wrong cutoff or extra results')
    for i,r in enumerate(rows,1):
        require(r['draw_id']==i and r.get('game_variant','main')=='main' and
                r['game_format']=='powerball_50_16' and r['macro_sum']==sum(r['main_numbers']),
                'Wrong ledger, order or Main sum')
        require(not any('pending' in x for x in r['data_quality_flags']),'Unverified source flag')
    projected = [{k:r[k] for k in ('draw_date','main_numbers','powerball')} for r in rows]
    require(digest(projected)==digest(h[:n]),'Draw values differ from working snapshot')
    return dict(source_rows=n,through=h[n-1]['draw_date'],draw_values_sha256=digest(projected),
                source_sha256=digest(rows))


def close(actual,expected):
    a,b = np.asarray(actual),np.asarray(expected)
    require(a.shape==b.shape and np.isfinite(a).all() and
            np.allclose(a,b,rtol=1e-12,atol=1e-15),'Probability or model parameters differ')


def check_field(info,model,basket):
    require(info['basket']==sorted(basket),'Wrong K13')
    close(info['marginal_inclusion'],model.marginals)
    close(info['expected_hits'],sum(model.marginals[n-1] for n in basket))
    p4 = p5 = 0.
    for record,(c,m) in zip(info['components'],leaves(model),strict=True):
        close(record['weights'],m.weights)
        close([record['share'],record['normalizer']],[c,m.z])
        w = elementary([m.weights[n-1] for n in sorted(basket)],5)
        other = sum(v for n,v in enumerate(m.weights,1) if n not in basket)
        p4 += c*(w[5]+w[4]*other)/m.z
        p5 += c*w[5]/m.z
    close([info['p_four_plus'],info['p_five']],[p4,p5])


def check(rows,target,artifact,pin):
    summary = source_report(rows,target)
    n = summary['source_rows']
    paper = dict(artifact)
    require(paper.pop('forecast_sha256')==pin==digest(paper),'Artifact hash or external pin mismatch')
    if target=='2026-12-18':
        require(pin==ARCHIVE,'Wrong historical freeze')
    require(paper['status']=='paper_trading_only' and paper['game']=='Main','Wrong authority or game')
    require(paper['target_draw_date']==target and paper['target_draw_id']==n+1 and
            paper['source_rows']==n and paper['source_through']==summary['through'],'Wrong date')
    require(paper['source_sha256']==summary['source_sha256'],
            'Draw values match but full source digest differs. Inspect provenance. Do not bypass.')
    require(paper['tie_seed']==SEED+n and set(paper['fields'])==set(LANES),'Wrong seed or fields')
    require(len(paper['slates'])==20,'Reference requires exactly 20')
    close(paper['uniform_line_probability'],1/TOTAL)
    f,bs,_ = state(rows)
    for lane,k,b in zip(LANES,ARMS,bs):
        check_field(paper['fields'][lane],f[k],b)
    # Only check a supplied, pinned artifact. No action here on preflight alone.
    boards = []
    rng = random.Random(int(target.replace('-','')))
    schedule = rng.sample(range(1,17),16)+rng.sample(range(1,17),4)
    for i,line in enumerate(paper['slates']):
        a = line['main']
        require(all(type(j) is int for j in a) and a==sorted(set(a)) and
                len(a)==5 and set(a)<=bs[i%3] and line['lane']==LANES[i%3],'Wrong lane or board')
        require(type(line['powerball']) is int and line['powerball']==schedule[i],'PB schedule mismatch')
        boards.append(sum(1<<(j-1) for j in a))
    validate(boards)
    require(paper['coverage_four_plus']==20*226,'Wrong four-plus coverage count')
    expected,repair = assemble([ranked(f[k],sorted(b)) for k,b in zip(ARMS,bs)])
    require(tuple(boards)==expected and not repair,'Different order or unsupported greedy repair')
    return dict(**summary,target=target,validated_sha256=pin,distinct_labels=len(exposure(boards)),
                covered_four_plus=4520,covered_five=20,independent_timestamp_verified=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ledger',type=Path)
    p.add_argument('--artifact',type=Path)
    p.add_argument('--pin')
    p.add_argument('--target',choices=LIMITS,default='2026-12-25')
    a = p.parse_args()
    if bool(a.pin)!=bool(a.artifact) or (a.artifact and not a.ledger):
        p.error('Supply ledger, artifact and independently recorded pin together for verification')
    if a.ledger:
        rows = [json.loads(line) for line in a.ledger.read_text().splitlines()]
        report = check(rows,a.target,json.loads(a.artifact.read_bytes()),a.pin) if a.artifact else source_report(rows,a.target)
    else:
        if a.target!='2026-12-25':
            p.error('Historical mode needs its source ledger')
        report = preflight(load())
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
