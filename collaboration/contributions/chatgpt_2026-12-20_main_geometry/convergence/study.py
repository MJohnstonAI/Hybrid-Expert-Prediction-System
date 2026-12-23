import math, numpy as np, csv, itertools as it, collections as C, random, json
from math import comb
from scipy.special import softmax
from pathlib import Path
data=list(csv.reader(open('Main.csv')))[1:]
dates=[r[0] for r in data];rows=[tuple(map(int,r[1:])) for r in data]
U=set(range(1,51)); N=comb(50,5)
names=['Chevron','Diagonal','Square','Bridge','Cross/star']
around=[x for x in it.product(range(-1,2),repeat=2) if any(x)]
def neighbours(p):
    return {(p[0]+x,p[1]+y) for x,y in around}
def make(h):
    for i in range(h):
        for j in range(5):
            for a,b in [(1,0),(0,1),(-1,0),(0,-1)]:
                yield 0, [(i,j),(i+a-b,j+b+a),(i+a+b,j+b-a)]
            for s in [-1,1]:
                yield 1,[(i,j),(i+1,j+s),(i+2,j+2*s)]
            yield 2,[(i,j),(i+1,j),(i,j+1),(i+1,j+1)]
            for corner in [True,False]:
                yield 4,[(i,j)]+[(i+a,j+b)for a,b in around if bool(a*b)==corner]
def geometry(hist,w):
    grid=hist[:-w];L=set().union(*hist[-w:])
    G={(i,j):x for i,r in enumerate(grid)for j,x in enumerate(r)}
    V={p for p,x in G.items()if x in L}
    D=C.defaultdict(lambda:C.defaultdict(list))
    for k,shape in make(len(grid)):
        if not set(shape)<=G.keys():continue
        miss=set(shape)-V
        if len(miss)!=1 or (k==1 and shape[1] in miss):continue
        p=miss.pop()
        D[p][k].append(tuple(sorted(set(shape)-{p})))
    comp={};left=V.copy();cnt=0
    while left:
        todo=[left.pop()];part=set(todo)
        while todo:
            near=neighbours(todo.pop())&left;left-=near;part|=near;todo.extend(near)
        if len({G[p] for p in part})>=2:
            cnt+=1
            for p in part:comp[p]=cnt
    for p in G.keys()-V:
        for a,b in it.combinations(sorted(neighbours(p)&comp.keys()),2):
            if comp[a]!=comp[b]:D[p][3].append((a,b))
    A={n:[] for n in U}
    for p,ev in sorted(D.items()):
        sep=[]
        for a,b in it.combinations(sorted(ev),2):
            if any(set(map(G.get,v)).isdisjoint(map(G.get,z)) for v in ev[a] for z in ev[b]):sep.append((a,b))
        A[G[p]].append((p,dict(ev),sep))
    return L,A,comp
def law(w):
    e=np.zeros(6);e[0]=1
    for v in w:e[1:]+=v*e[:-1]
    d=np.ones(50)
    for i in range(1,5):d=e[i]-w*d
    return w*d/e[5],e[5]
def field(hist,logw):
    cum=np.bincount(np.ravel(hist),minlength=51)[1:]
    rec=np.bincount(np.ravel(hist[-5:]),minlength=51)[1:]
    W=1+np.stack([cum*0,cum,rec])/10
    p,z=zip(*(law(x) for x in W))
    v=.5*softmax(logw);v[0]+=.5
    m=v@np.array(p)
    rank=random.Random(20260905+len(hist)).sample(range(50),50)
    top=set(i+1 for i in sorted(rank,key=lambda i:-round(float(m[i]),14))[:13])
    return {i:(int(cum[i-1]),int(rec[i-1]),i in top)for i in U},W,np.array(z),v
def group(key,people=U):
    b=C.defaultdict(set)
    for i in people:b[key[i]].add(i)
    return list(b.values())
def loggain(weights,blocks,Y):
    total=0.
    for g in blocks:
        h=len(g&Y)
        if h==0 or h==len(g):continue
        e=[1]+[0]*h
        for i in g:
            for j in range(h,0,-1):e[j]+=weights[i]*e[j-1]
        total+=sum(math.log(weights[i]) for i in g&Y)-math.log(e[h]/comb(len(g),h))
    return total
def compare(F,B,Y):
    m=c=x=y=hh=mix=0;est=exp=var=0.
    for g in B:
        n=len(g);a=len(g&F);h=len(g&Y);b=len(g&F&Y)
        if not 0<a<n:continue
        mix+=1;m+=a;c+=n-a;x+=b;y+=h-b
        hh+=int(0<h<n)
        est+=a*(h-b)/(n-a);exp+=h*a/n
        var+=h*(a/n)*(1-a/n)*(n-h)/(n-1)
    gain=loggain({i:1+int(i in F) for i in U},B,Y)
    return dict(flags=len(F),hits=len(F&Y),paired=m,controls=c,flagwins=x,controlwins=y,weighted_control=est,null_expected=exp,variance=var,mixed=mix,informative=hh,loggain=gain)
def hyper(n,h,k):
    return np.array([comb(h,i)*comb(n-h,k-i)/comb(n,k) if i<=k else 0 for i in range(6)])
def acquisition(s,B,Y):
    q=sorted(s.values(),reverse=True)[12]
    lead={i for i in U if s[i]>q};ties={i for i in U if s[i]==q}
    k=13-len(lead)
    p=np.roll(hyper(len(ties),len(ties&Y),k),len(lead&Y))
    # Joint distribution of tie seats used and winner seats. Within each block,
    # randomize the labels allocated to the selected slots given the tie seats.
    dp={(0,0):1.}
    for g in B:
        a=len(g&lead);b=len(g&ties);h=len(g&Y)
        new=C.defaultdict(float)
        for j in range(min(k,b)+1):
            coef=comb(b,j)
            for r,prob in enumerate(hyper(len(g),h,a+j)):
                if prob:
                    for (u,v),w in dp.items():
                        if u+j<=k:new[u+j,v+r]+=coef*prob*w
        dp=new
    ctrl=np.array([dp[k,r]/comb(len(ties),k)for r in range(6)])
    assert abs(ctrl.sum()-1)<1e-9 and abs(p.sum()-1)<1e-9
    return [dict(method=method,mean=float(d@np.arange(6)),fourplus=sum(d[4:]),five=d[5])for method,d in [('cell',p),('matched',ctrl),('uniform',hyper(50,5,13))]]
def write(name,R):
    with open(name+'.csv','w')as f:
        out=csv.DictWriter(f,fieldnames=list(R[0]));out.writeheader();out.writerows(R)
def run():
    assert len(rows)==58 and dates==sorted(set(dates)) and all(sorted(set(r))==list(r) and len(r)==5 and set(r)<=U for r in rows)
    records=[];cells=[];trials=[];acq=[];base=[];js=[];counts=C.Counter();logw=np.log([.8,.1,.1])
    for t in range(5,len(rows)):
        key,W,z,v=field(rows[:t],logw)
        if t>=8:
            for w in (2,3):
                L,A,comp=geometry(rows[:t],w)
                s={n:max([0]+[len(d)for p,d,r in A[n]]) for n in U}
                u={n:len(set().union(*(d for p,d,r in A[n]))) for n in U}
                dis={n for n in U if any(r for p,d,r in A[n])}
                B=group({i:(key[i][0],i in L) for i in U})
                strict=group({i:(key[i],i in L)for i in U})
                F={i for i in U if s[i]>=2}
                assert F.isdisjoint(L)
                if w==2:
                    def loc(p):return f'{dates[p[0]]} S{p[1]+1}={rows[p[0]][p[1]]:02d}'
                    detail=[]
                    for n in sorted(U):
                        for p,d,r in A[n]:
                            for a in d:counts[a]+=1
                            for a,b in it.combinations(sorted(d),2):
                                counts[a,b]+=1;counts[a,b,'disjoint']+=int((a,b)in r)
                            if len(d)<2:continue
                            detail.append([n,p,d,r])
                            cells.append(dict(target=dates[t],number=n,cell=loc(p),families=len(d),rules=' / '.join(names[j] for j in sorted(d)),disjoint_pairs=' | '.join(names[a]+' & '+names[b] for a,b in r),**{names[k]:' | '.join(' + '.join(loc(q) for q in a) for a in d.get(k,[])) for k in range(5)}))
                    counts['eligible']+=sum(x not in L for row in rows[:t-w]for x in row)
                    js.append(dict(t=t,cells=detail,components=[[i,j,c]for (i,j),c in sorted(comp.items())]))
                # Reveal only here for scoring.
                Y=set(rows[t])
                tests=[('primary',F,B)] if w==2 else [('three_prior',F,B)]
                if w==2:
                    tests.extend([('strict',F,strict),('vs_one',F,[{i for i in g if s[i]>0}for g in B]),('anywhere',{i for i in U if u[i]>=2},B),('disjoint',dis,B)])
                    for typ,sc in [('cell',s),('anywhere',u)]:
                        for j in range(3,6):tests.append((typ+str(j),{i for i in U if sc[i]>=j},B))
                    for i in sorted(U):
                        records.append(dict(target=dates[t],number=i,count=key[i][0],recent5=key[i][1],e0030=int(key[i][2]),anchor=int(i in L),max_cell=s[i],union=u[i],distinct_support=int(i in dis),winning=int(i in Y)))
                    for c in acquisition(s,B,Y):acq.append(dict(date=dates[t],**c))
                    add={i:1.1**u[i] for i in U};bonus={i:add[i]*(1+(i in F)) for i in U}
                    main=loggain(add,B,Y)
                    base.append(dict(date=dates[t],outside=len(Y-L),pool=len(F),kept=len(Y&F),additive=main,interaction_gain=loggain(bonus,B,Y)-main))
                for tag,flag,blocks in tests:
                    trials.append(dict(date=dates[t],rule=tag,**compare(flag,blocks,Y)))
        lr=np.log(W[:,np.array(rows[t])-1]).sum(1)-np.log(z)+math.log(N)
        if t>=8:base[-1]['E0030']=float(np.log(v@np.exp(lr)))
        logw+=lr
    write('candidates',records);write('cells',cells);write('scores',trials);write('retention',acq);write('dates',base)
    write('overlap',[dict(rule_a=names[a],rule_b=names[b],eligible=counts['eligible'],a=counts[a],b=counts[b],both=counts[a,b],if_independent=counts[a]*counts[b]/counts['eligible'],disjoint=counts[a,b,'disjoint'])for a,b in it.combinations(range(5),2)])
    Path('details.json').write_text(json.dumps(js,separators=(',',':')))
    summarize(trials,base,acq,records,cells)
def summarize(T,D,A,R,H):
    rng=np.random.default_rng(20261220)
    indices=((rng.integers(0,50,(10000,13,1))+np.arange(4))%50).reshape(10000,-1)[:,:50]
    report=[]
    for name in dict.fromkeys(r['rule']for r in T):
        a=[r for r in T if r['rule']==name]
        total={k:sum(x[k]for x in a)for k in list(a[0])[2:]}
        b=np.array([[x['paired'],x['flagwins']-x['weighted_control']]for x in a])[indices].sum(axis=1);b=b[b[:,0]>0]
        ci=np.percentile(b[:,1]/b[:,0],[2.5,97.5]) if len(b) else ['','']
        gain=lambda sub:sum(x['loggain']for x in sub)
        row=dict(rule=name,**total,active=sum(x['flags']>0 for x in a),informative_dates=sum(x['informative']>0 for x in a),low=ci[0],high=ci[1],valid_boot=len(b),first=gain(a[:25]),last=gain(a[25:]),canon=gain(a[:-1]),omit=gain([x for x in a if x['date'] not in ['2026-11-20','2026-12-15']]))
        report.append(row)
    write('summary',report)
    for r in report:print(r['rule'],*[round(float(v),4)if v!='' else '-' for v in list(r.values())[1:]])
    for k in ['outside','kept','pool','additive','interaction_gain']:
        x=[r[k]for r in D];print(k,sum(x),min(x),max(x),sum(z>=4 for z in x),sum(z==5 for z in x),sum(x[:25]),sum(x[25:]))
    for m in ['cell','matched','uniform']:
        print(m,[sum(r[k]for r in A if r['method']==m)for k in ['mean','fourplus','five']])
    print('cells',C.Counter(r['families'] for r in H))
    print('spectrum',[(i,sum(x['winning'] for x in R if x['max_cell']==i and not x['anchor']),sum(1 for x in R if x['max_cell']==i and not x['anchor'])) for i in range(6)])
if __name__=='__main__':run()
