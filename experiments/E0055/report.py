"""Decision tables. Attribution after the original screens is secondary."""
from collections import Counter
from math import comb
from statistics import mean
import csv, json
import numpy as np
from study import load, ROOT, INPUTS, TOTAL, save, laws, basket
from bonus import HURDLE


def read(file):
    with (ROOT/file).open() as f:
        return list(csv.DictReader(f))


def total(rows,key):
    return sum(int(r[key]) for r in rows)


def avg(rows,key):
    return mean(float(r[key]) for r in rows)


def scorecard(game,task):
    data = [r for r in read(task+'.csv') if r['game']==game]
    result = []
    for name in sorted(set(r['model'] for r in data)):
        group = [r for r in data if r['model']==name]
        assert len(group)==15
        scores = [float(r['log_gain']) for r in group]
        item = dict(game=game,model=name,n=len(scores),log_gain=sum(scores),
                    worst_omit_one=sum(scores)-max(scores),best_omit_one=sum(scores)-min(scores))
        if task=='bonus':
            item.update(brier=avg(group,'brier'),avg_rank=avg(group,'rank'),
                        **{k:sum(float(r[k]) for r in group) for k in ('top1','top3','top4')})
        else:
            item.update(hits=total(group,'hits'),tie_mean=15*avg(group,'tie_average'),
                        zeros=sum(int(r['hits'])==0 for r in group),
                        four=sum(int(r['hits'])>=4 for r in group),five=sum(int(r['hits'])==5 for r in group),
                        count_gain=15*avg(group,'count_gain'),identity_gain=15*avg(group,'identity_gain'))
        result.append(item)
    return result


def passes(rows,key):
    score = next(r for r in rows if r['model']==key)
    return (score['log_gain']>=HURDLE and score['worst_omit_one']>0 and
            score['log_gain']>max(r['log_gain']for r in rows if r['model']!=key))


def attribute():
    x = [r for r in read('five.csv') if r['game']=='xtra' and r['model']=='E0039']
    history = load('xtra')
    for t,r in enumerate(x,44):
        fields,priority,_,group = laws('xtra',history[:t])
        assert set(basket(fields['E0039'].marginals,priority))<=group
        assert len(group)==int(r['group_size'])
    result = []
    for start in ('2026-11-03','2026-11-27','2026-12-01'):
        rows = [r for r in x if r['date']>=start]
        pmf = np.array([1.])
        for r in rows:
            m,k = int(r['group_size']),int(r['group_hit'])
            q = [comb(k,i)*comb(m-k,13-i)/comb(m,13) for i in range(k+1)]
            pmf = np.convolve(pmf,q)
        assert abs(sum(pmf)-1)<1e-12
        hits = total(rows,'hits')
        result.append(dict(start=start,n=len(rows),eligible=5*len(rows),
            absent_hits=total(rows,'group_hit'),null_absent=total(rows,'group_size')/10,
            K13=hits,conditional_expected=float(np.arange(len(pmf))@pmf),
            conditional_random_at_least=float(sum(pmf[hits:])),
            log_gain=len(rows)*avg(rows,'log_gain'),identity_gain=len(rows)*avg(rows,'identity_gain')))
    return result


def support(design,game):
    rows = [r for r in read('boards.csv') if r['design']==design and r['game']==game]
    assert len(rows)==15
    sizes = [int(r['deployed']) for r in rows]
    return dict(design=design,game=game,mean_support=mean(sizes),retained=total(rows,'deployed_hits'),
        null_retained=sum(sizes)/10,available_four=sum(int(r['deployed_hits'])>=4 for r in rows),
        null_available_four=sum((comb(m,4)*(50-m)+comb(m,5))/TOTAL for m in sizes),
        any_basket_four=sum(int(r['basket_hit'])>=4 for r in rows),best_mean=avg(rows,'best'),
        best_max=max(int(r['best']) for r in rows),
        **{k:total(rows,k) for k in ('three','four','exact','reference_pb4','reference_pb5',
                                     'matched_pb4','matched_pb5')},
        **{name+'_pb_ge'+str(k):sum(int(r[name+'_pb_best'])>=k for r in rows)
           for k in (1,2,3) for name in ('reference','matched')})


def run():
    screens = {}
    for task,key in [('five','reference'),('bonus','distance')]:
        rows = []
        for game in INPUTS:
            scores = scorecard(game,task)
            screens[game+'_'+key]=passes(scores,key)
            rows.extend(scores)
        save(task+'_summary.csv',rows)
    save('attribution.csv',attribute())
    save('comparisons.csv',[support(a,b) for a in INPUTS for b in INPUTS])
    coverage = read('coverage.csv')
    out = []
    for game in INPUTS:
        for version in ('reference','matched'):
            rows = [r for r in coverage if r['design']==game and r['schedule']==version]
            out.append(dict(design=game,schedule=version,n=len(rows),
                pairs_disjoint=total(rows,'disjoint_pairs'),
                **{'pb_ge'+str(i):avg(rows,'joint'+str(i))/(16*TOTAL) for i in range(1,6)}))
    save('coverage_summary.csv',out)
    size=50-len({x for r in load('xtra')[-8:] for x in r['main_numbers']})
    info = dict(through='2026-12-22',rows_per_game=59,targets=15,hurdle=HURDLE,
        screens=screens,xtra_w8_size=size,xtra_13_subsets=comb(size,13),
        p_zero_four_in_15_under_iid=(1-4520/TOTAL)**15,new_boards_issued=0)
    (ROOT/'assessment.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__=='__main__':
    run()
