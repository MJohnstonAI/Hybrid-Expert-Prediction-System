"""Tabulate fixed diagnostic views. All historical dates were already known."""
import csv, math
from collections import Counter, defaultdict
from bench import ARMS, ROOT, load, prefix_fields, save, NSEED, TOTAL
from fields import cutoff

def read(name):
    with open(ROOT/name) as f:
        return list(csv.DictReader(f))

def retention(model,line):
    above,tied,seats=cutoff(model.marginals)
    h=len(above&set(line))
    w=len(tied&set(line))
    m=len(tied)
    # Distribution under uniform choice of tied seats.
    mass=[sum(math.comb(w,i)*math.comb(m-w,seats-i) for i in range(min(w,seats)+1)
              if i+h==j)/math.comb(m,seats) for j in range(6)]
    assert abs(sum(mass)-1)<1e-12
    return dict(above_hits=h,tied_hits=w,tied=m,seats=seats,mean_hits=h+seats*w/m,
                p4plus=sum(mass[4:]),p5=mass[5])

def main():
    h=load()
    daily=read('scores.csv')
    default=read('default.csv')
    data=read('benchmark.csv')
    labels=list(daily[0])[1:17]
    means=[]
    for period,rs in [('all',daily),('earlier',daily[:36]),('recent',daily[36:])]:
        for name in labels:
            z=[float(r[name]) for r in rs]
            a=[x-float(r['reference']) for x,r in zip(z,rs)]
            means.append(dict(period=period,n=len(rs),field=name,vs_uniform=sum(z),
                loss_nats=math.log(TOTAL)-sum(z)/len(rs),vs_reference=sum(a),
                wins_vs_reference=sum(x>0 for x in a),omit_one_min=sum(a)-max(a),
                omit_one_max=sum(a)-min(a)))
    save('comparison.csv',means)
    tied=[]
    for t,(f,pr,_) in enumerate(prefix_fields(h,with_recency_update=True),5):
        if t<8 or t==len(h):continue
        for k in ARMS:
            tied.append(dict(date=h[t]['draw_date'],arm=k,**retention(f[k],h[t]['main_numbers'])))
    save('tie_probabilities.csv',tied)
    out=[]
    for period,cut in [('all',''),('recent','2026-11')]:
        for mode in ('default','basket','board','both'):
            a=[r for r in data if r['mode']==mode and r['date']>=cut]
            ids=set(r['seed']for r in a)
            assert len(ids)==(1 if mode=='default' else NSEED)
            out.append(dict(period=period,mode=mode,trials=len(a),
                repairs=sum(int(r['repair']) for r in a),
                retained4=sum(int(r['max_k13'])>=4 for r in a),
                exposed4=sum(int(r['exposed_hits'])>=4 for r in a),
                exposed_mean=sum(int(r['exposed'])for r in a)/len(a),
                best3plus=sum(int(r['best'])>=3 for r in a),
                best4plus=sum(int(r['best'])>=4 for r in a),
                best5=sum(int(r['best'])==5 for r in a),
                pb4plus=sum(int(r['best_same_pb'])>=4 for r in a),
                pb5=sum(int(r['best_same_pb'])==5 for r in a),
                paths=len(ids),paths_with_four=len({r['seed'] for r in a if int(r['best'])>=4})))
    save('sensitivity.csv',out)
    rows=[]
    for r,s in zip(default[36:],daily[36:]):
        d=s['date']
        assert r['date']==d
        a={k:r[k] for k in ['date','adaptive','hard','recent5','union_hits','exposed_hits','best','best_same_pb']}
        a.update({k:s[k]for k in ('G_flags','G_hits','P_flags','P_hits','vs_B','vs_add')})
        for mode in ('basket','board','both'):
            b=[v for v in data if v['date']==d and v['mode']==mode]
            a[mode+'_K4_of128']=sum(int(v['max_k13'])>=4 for v in b)
            a[mode+'_board4_of128']=sum(int(v['best'])>=4 for v in b)
        rows.append(a)
    save('recent.csv',rows)

if __name__=='__main__':
    main()
