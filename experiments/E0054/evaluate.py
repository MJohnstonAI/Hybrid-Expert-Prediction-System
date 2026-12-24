"""Rebuild the predeclared decisions from the compact tables."""
import csv
import json
from math import log, comb
from statistics import mean,median
from reference import ROOT,TOTAL,ARMS


def read(path):
    with (ROOT/path).open() as stream:
        return list(csv.DictReader(stream))


def evaluate():
    daily = read('daily.csv')
    acq = read('acquisition.csv')
    mass = read('mass.csv')
    scores = read('scores.csv')
    ties = read('conditional.csv')
    dates = [r['date'] for r in daily]
    assert len(set(dates))==len(dates)==15 and dates==sorted(dates)
    assert dates==[r['date'] for r in scores]==[r['date'] for r in ties]
    assert len(acq)==45 and len(mass)==210
    assert all(not int(r['fallback']) for r in daily)
    protected = [r for r in mass if r['field'] in ARMS]
    for dt in dates:
        assert {(r['field'],r['event']) for r in protected if r['date']==dt}=={
            (k,e) for k in ARMS for e in ('4','5')}
    b = [r for r in mass if r['field']=='B' and r['event']=='4']
    all_rise = sum(min(float(r['relative_gain']) for r in protected if r['date']==dt
                       and r['event']=='4')>1e-12 for dt in dates)
    no_loss = all(float(r['relative_gain'])>=-1e-12 for r in protected)
    rel = mean(float(r['relative_gain']) for r in b)
    logs = {k:sum(float(r[k]) for r in scores) for k in scores[0] if k!='date'}
    gain = sum(float(r['log_gain']) for r in ties)
    new = logs['recent5']+gain
    kl = sum(float(r['expected_nats']) for r in ties)
    var = sum(float(r['variance']) for r in ties)
    ceiling = sum(float(r['max_given_count']) for r in ties)
    hurdle = log(20)
    return dict(targets=len(dates),fully_prior_draws=[int(daily[0]['prior']),int(daily[-1]['prior'])],
        single_k13_possible=sum(int(r['single'])>=4 for r in daily),
        oracle_tie_ceiling_dates=sum(int(r['tie_ceiling'])>=4 for r in daily),
        deployed_possible=sum(int(r['deployed_hits'])>=4 for r in daily),
        expected_deployed_possible=sum((comb(d,5)+comb(d,4)*(50-d))/TOTAL
                                       for d in (int(r['deployed']) for r in daily)),
        k13_hits={arm:sum(int(r['hits']) for r in acq if r['arm']==arm) for arm in ARMS},
        realized={k:sum(int(r[k]) for r in daily) for k in daily[0]
                  if k.startswith(('base_','new_')) and not k.endswith(('best','same_pb'))},
        no_mass_loss=no_loss,strict_all_three_dates=all_rise,
        B_four_plus_mean_relative_gain=rel,
        B_median_changed_margin=median(float(r['relative_margin']) for r in b if r['relative_margin']),
        grouping_pass=no_loss and all_rise>=8 and rel>=.01,
        log_ratios_to_uniform=logs,tie_gain_nats=gain,tie_vs_uniform_nats=new,
        max_given_observed_counts=ceiling,expected_tie_gain_if_true_nats=kl,
        independent_fixed_design_cantelli=var/(var+(hurdle-kl)**2) if kl<hurdle else 1.,
        tie_pass=min(gain,new)>=hurdle and new>max(logs.values()))


if __name__=='__main__':
    (ROOT/'assessment.json').write_text(json.dumps(evaluate(),indent=2)+'\n')
