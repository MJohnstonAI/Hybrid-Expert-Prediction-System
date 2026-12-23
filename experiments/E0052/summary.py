import csv,math
from engine import save,ROOT
def read(name):
    with (ROOT/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
PERIODS={'all':slice(None),'pre-Nov':slice(0,36),'Nov onward':slice(36,None),'through Dec 18':slice(0,-1)}
models=['uniform','frequency','recent5','incumbent','hard','recency_update','reference','P','history_only','geometry_only','C','A','B']
def main():
    scores=read('scores')
    single=read('direct')
    pair=read('pairs')
    out=[]
    summary=[]
    for period,sl in PERIODS.items():
        window=scores[sl]
        totals={k:sum(float(r[k]) for r in window)for k in models}
        for k in models:
            out.append(dict(period=period,dates=len(window),model=k,log_gain_uniform=totals[k],
                mean_log_loss=math.log(2118760)-totals[k]/len(window),
                vs_P=totals[k]-totals['P'],vs_C=totals[k]-totals['C']))
        for k in ('A','B'):
            inc=[float(r[k+'_delta'])for r in window]
            observed=[abs(x)>1e-10 for x in inc]
            summary.append(dict(period=period,dates=len(window),test=k,gain=sum(inc),lr=math.exp(sum(inc)),
                      better=sum(x>1e-10 for x in inc),equal=len(inc)-sum(observed),worse=sum(x< -1e-10 for x in inc),
                      without_one_min=sum(inc)-max(inc),without_one_max=sum(inc)-min(inc),
                      reward_gain=sum(float(r[k+'_up_delta'])for r in window),
                      penalty_gain=sum(float(r[k+'_down_delta'])for r in window)))
    save('comparison.csv',out)
    save('contrasts.csv',summary)
    recent=[]
    for s,a,b in zip(scores[36:],single[36:],pair[36:],strict=True):
        assert s['date']==a['date']==b['date']
        recent.append(dict(date=s['date'],partner_hits=a['hits'],partner_flags=a['flagged'],
            matched_hits=a['matched_hits'],matched_flags=a['matched'],conditional_A=a['conditional_expected'],
            log_gain_A=s['A_delta'],pair_hits=b['joint_hits'],pair_flags=b['joint'],
            old_only_hits=b['old_only_hits'],old_only=b['old_only'],expected_pair_C=b['expected_C'],
            expected_given_counts=b['given_counts_expected'],log_gain_B=s['B_delta']))
    save('recent.csv',recent)

if __name__=='__main__':main()
