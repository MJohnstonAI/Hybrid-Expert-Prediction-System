"""Pure Python reference scoring. All features and mixture weights use prefixes."""
import csv,math,itertools,collections,numpy as np
from math import comb,log,exp
from catalogue import BASE,tag,library,diamond
S=library()
w=np.array([.02,.10,.25])
U=set(range(1,51))
N=comb(50,5)
def read(file):
    with (BASE/file).open() as f:return list(csv.DictReader(f))
def write(file,data):
    with (BASE/file).open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        out.writeheader();out.writerows(data)
def history():
    a=read('history.csv');d=[r['date']for r in a];H=[tuple(int(r['s'+str(i)])for i in range(1,6))for r in a]
    assert d==sorted(set(d)) and len(H)==58 and d[0]=='2026-06-02' and d[-1]=='2026-12-18'
    assert all(tuple(sorted(set(r)))==r and set(r)<=U for r in H)
    return d+['2026-12-22'],H+[(9,17,21,30,48)]
def graphs(H):
    G=H[:-2];lit=set(H[-1])|set(H[-2]);out=[]
    mask=[[v in lit for v in row] for row in G]
    for orientations in S:
        edges=set()
        for shape in orientations:
            (a,b),(c,d),(u,v),(x,y)= [(i,j)for col in [1,0]for i,j,k in shape if k==col]
            for r in range(len(G)-max(a,c,u,x)):
                for z in range(5-max(b,d,v,y)):
                    if mask[r+a][z+b] and mask[r+c][z+d] and not mask[r+u][z+v] and not mask[r+x][z+y]:
                        i,j=G[r+u][z+v],G[r+x][z+y]
                        if G[r+a][z+b]!=G[r+c][z+d] and i!=j:edges.add((min(i,j),max(i,j)))
        out.append(edges)
    return lit,out
def ratios(n,k,m,h,d):
    if k<2 or m==0:return np.ones(3),np.ones(3)
    return (1+w*(h*comb(n,2)/(m*comb(k,2))-1),
            1+w*(n-1)/(n-2)*(n*d/(k*m)-2))
def marginals(lit,graphs,q):
    # Common to both laws. Project the forced-pair marginals, then average over k.
    n=50-len(lit)
    coef=sum(comb(n,k)*comb(50-n,5-k)/N*(n-k)/(n-2)for k in range(2,6))
    p=np.full(50,.1)
    for g,weight in zip(graphs,q@w):
        if not g:continue
        deg=collections.Counter(itertools.chain.from_iterable(g))
        for x in U-lit:p[x-1]+=weight*coef*(deg[x]/len(g)-2/n)
    assert abs(sum(p)-5)<1e-10
    return p
def neutral(p,Y):
    cut=sorted(p)[-13];sure={i for i in U if p[i-1]>cut+1e-12}
    tie={i for i in U if abs(p[i-1]-cut)<=1e-12}
    h=len(sure&Y);b=len(tie&Y);a=13-len(sure)
    tail=sum(comb(b,j)*comb(len(tie)-b,a-j)for j in range(max(0,4-h),min(b,a)+1))/comb(len(tie),a)
    return h+b*a/len(tie),tail
def run():
    d,H=history()
    BL=collections.defaultdict(dict)
    for r in read('benchmarks.csv'):
        assert d[int(r['row'])-1]==r['date']
        BL[r['model']][r['date']]=(float(r['logLR']),float(r['neutral']))
    assert len(BL)==7 and all(len(v)==50 for v in BL.values())
    q=np.ones((len(S),3))/156;cum=np.zeros_like(q)
    trial=[];logs=[];ex=[];events=[];state=[];endpoint=[]
    for t in range(8,len(H)):
        lit,edges=graphs(H[:t]);n=50-len(lit)
        p=marginals(lit,edges,q)
        # Everything above here is predictable from H[:t].
        Y=set(H[t]);k=len(Y-lit);P=[];A=[]
        for i,g in enumerate(edges):
            h=sum({a,b}<=Y for a,b in g)
            m=len(g);deg=sum((a in Y)+(b in Y)for a,b in g)
            r,b=ratios(n,k,m,h,deg);P.append(r);A.append(b)
            assert min(r)>0 and min(b)>0
            ex.append(dict(date=d[t],type=tag(i),outsiders=n,k=k,edges=m,distinct_labels=len(set(itertools.chain.from_iterable(g))),winner_endpoints=deg,complete_edges=h,expected_edges=m*comb(k,2)/comb(n,2),prior_mass=q[i].sum(),pair_lr_02=r[0],pair_lr_10=r[1],pair_lr_25=r[2],projection_lr_02=b[0],projection_lr_10=b[1],projection_lr_25=b[2]))
            for a,b in sorted(g):
                events.append((d[t],tag(i),a,b,int({a,b}<=Y)))
        mix=float((q*P).sum());add=float((q*A).sum());reset=float(np.mean(P))
        h13,tail=neutral(p,Y)
        record=dict(row=t+1,date=d[t],diagnostic=int(t==58),pair=log(mix),projected=log(add),reset=log(reset),increment=log(mix/add),hits13=h13,retained4_tie_mass=tail,active_types=sum(bool(e)for e in edges))
        if t<58:
            for name in BL:record[name]=BL[name][d[t]][0]
            incumbent=exp(record['adaptive'])
            record.update(blend=log((incumbent+mix)/2),blend_projected=log((incumbent+add)/2))
        trial.append(record)
        if t==58:
            assert edges[diamond()]=={(int(r['a']),int(r['b'])) for r in read('discovery_cells.csv')}
            assert len(edges[diamond()])==12
            break
        cum+=np.log(P);q*=P;q/=mix
        assert abs(log(np.exp(cum).mean())-sum(x['pair']for x in trial))<1e-9
    write('daily.csv',trial);write('opportunities.csv',ex)
    with (BASE/'edges.csv').open('w',newline='')as f:
        wr=csv.writer(f,lineterminator='\n');wr.writerow(('date','type','a','b','pair_hit'));wr.writerows(events)
    for i,forms in enumerate(S):
        a=[r for r in ex if r['type']==tag(i)]
        rr=a[:-1];s=lambda key:sum(x[key]for x in rr)
        state.append(dict(type=tag(i),rotations_and_reflections=len(forms),active_dates=sum(x['edges']>0 for x in rr),pair_dates=s('edges'),pairs_hit=s('complete_edges'),dates_hit=sum(x['complete_edges']>0 for x in rr),expected_hits=s('expected_edges'),log_lr_02=cum[i,0],log_lr_10=cum[i,1],log_lr_25=cum[i,2],final_mass=q[i].sum(),dec22_size=a[-1]['edges'],dec22_pair_hits=a[-1]['complete_edges']))
    write('types.csv',state)
    print('highest final type weight',tag(q.sum(1).argmax()),q.sum(1).max(),'best single',tag(cum.argmax()//3),w[cum.argmax()%3],cum.max())
    print('diamond',state[diamond()])
    print('row 59',trial[-1])
    test=trial[:-1]
    for key in ['pair','projected','increment','reset',*BL,'blend','blend_projected']:
        values=[r[key]for r in test]
        s=sum(values)
        if key in BL:ret=sum(r[1] for r in BL[key].values())
        elif key in ['pair','projected']:ret=sum(r['hits13']for r in test)
        else:ret=''
        logs.append(dict(model=key,log_ratio=s,first25=sum(values[:25]),last25=sum(values[25:]),through57=sum(values[:-1]),omit_examples=sum(r[key] for r in test if r['date']not in ('2026-11-20','2026-12-15')),K13=ret,mean_loss=log(N)-s/50 if key!='increment'else ''))
    write('scores.csv',logs)
    print('maximum type matches on a date',max(sum(x['complete_edges']>=2 for x in ex if x['date']==day)for day in d[8:-1]))
    print('pair-date records',len(events))
    return logs[0]['log_ratio'],cum.max()
def ci(x,n):
    p=x/n;z=1.959964;r=z*(p*(1-p)/n+z*z/(4*n*n))**.5
    return (p+z*z/(2*n)-r)/(1+z*z/n),(p+z*z/(2*n)+r)/(1+z*z/n)
def summaries(observed,maximum):
    res=[]
    for j,name in enumerate(['IID','row_order','planted_02','planted_10','planted_25']):
        a=np.genfromtxt(BASE/f'runs{j}.csv',delimiter=',',names=True)
        n=len(a);assert n==(4999 if j<2 else 1500)
        rate=lambda x:int(np.sum(x>=log(20)))
        gain=lambda x:float(x.mean()/(50*log(2)));se=lambda x:float(x.std(ddof=1)/(n**.5*50*log(2)))
        count=rate(a['pair']);lo,hi=ci(count,n)
        row=dict(scenario=name,repeats=n,passes=count,rate=count/n,low=lo,high=hi,pair_bits=gain(a['pair']),pair_se=se(a['pair']),projected_bits=gain(a['endpoint']),static_bits=gain(a['reset']),merge_passes=int(np.sum((a['pair']>=log(20))&(a['pair']-a['endpoint']>=log(20)))),
                 type_recover='',oracle_passes='',oracle_bits='',oracle_se='',active='',tail_count='',tail='',best_count='',best_tail='')
        if j<2:
            x=int(sum(a['pair']>=observed-1e-12));y=int(sum(a['best']>=maximum-1e-12))
            row.update(tail_count=x,tail=(x+1)/(n+1),best_count=y,best_tail=(y+1)/(n+1))
        else:row.update(oracle_passes=rate(a['oracle']),oracle_bits=gain(a['oracle']),oracle_se=se(a['oracle']),type_recover=int(a['recovered'].sum()),active=a['active'].mean())
        res.append(row)
    write('simulation.csv',res)
if __name__=='__main__':summaries(*run())
