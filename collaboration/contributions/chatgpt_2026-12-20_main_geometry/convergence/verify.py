from study import *
import scipy.ndimage as nd
def read(k):return list(csv.DictReader(open(k+'.csv')))
def independent(hist):
    # Candidate-centred checks, independent of the window generator
    grid=np.asarray(hist[:-2]);lit=np.isin(grid,np.ravel(hist[-2:]))
    lab,n=nd.label(lit,np.ones((3,3)))
    keep={c for c in range(1,n+1)if len(np.unique(grid[lab==c]))>=2}
    dots=set(zip(*np.nonzero(lit)))
    def add(a,b):return a[0]+b[0],a[1]+b[1]
    def sub(a,b):return a[0]-b[0],a[1]-b[1]
    out={}
    for p in zip(*np.nonzero(~lit)):
        window={(p[0]+i,p[1]+j) for i in range(-2,3) for j in range(-2,3)}&dots
        f=set()
        diag=[(-1,-1),(-1,1),(1,-1),(1,1)]
        for a in diag:
            if add(p,a) in dots and add(add(p,a),a) in dots:f.add(1)
            if {add(p,a),add(p,(a[0],0)),add(p,(0,a[1]))}<=dots:f.add(2)
        for x,y in it.combinations(window,2):
            if sorted((a[0]-b[0])**2+(a[1]-b[1])**2 for a,b in it.combinations([p,x,y],2))==[2,2,4]:f.add(0)
        if len({lab[q] for q in window if max(map(abs,sub(p,q)))==1}&keep)>1:f.add(3)
        for arms in [diag,[(0,-1),(0,1),(-1,0),(1,0)]]:
            for offset in [(0,0)]+arms:
                c=sub(p,offset)
                if ({c}|{add(c,a) for a in arms})-{p}<=dots:
                    f.add(4)
                    if arms==diag:assert 0 in f
        if f:out[p]=f
    return out
assert len(read('cells'))==535
assert len(read('candidates'))==2500
S=read('scores')
for t in range(8,58):
    hist=rows[:t];L,A,_=geometry(hist,2);Y=set(rows[t])
    assert independent(hist)=={p:set(ev)for cells in A.values()for p,ev,r in cells}
    F={i for i in U if any(len(ev)>=2 for p,ev,r in A[i])}
    assert F.isdisjoint(L)
    B=group({i:(sum(i in r for r in hist),i in L)for i in U})
    norm=0;weighted=0
    for g in B:
        h=len(g&Y);m=len(g&F);n=len(g)
        norm+=math.log(sum(comb(m,x)*comb(n-m,h-x)*(2**x)for x in range(h+1))/comb(n,h))
        if m<n:weighted+=len((g-F)&Y)*m/(n-m)
    item=next(s for s in S if s['date']==dates[t] and s['rule']=='primary')
    assert math.isclose(float(item['loggain']),len(F&Y)*math.log(2)-norm,abs_tol=1e-10)
    assert math.isclose(float(item['weighted_control']),weighted,abs_tol=1e-10)
    # Alternative matched K13 mean from seat inclusion probabilities
    sc={i:max([0]+[len(d)for p,d,r in A[i]]) for i in U}
    threshold=sorted(sc.values())[-13]
    mid=list(sc.values()).count(threshold)
    frac=(13-sum(a>threshold for a in sc.values()))/mid
    w={i:(frac if sc[i]==threshold else float(sc[i]>threshold))for i in U}
    match=sum(len(g&Y)*sum(w[i] for i in g)/len(g)for g in B)
    assert abs(match-acquisition(sc,B,Y)[1]['mean'])<1e-9
print('PASS · 50 prefixes, independent shape census, exact log normalizers, weighted controls, K13 matched means')
a=read('dates')
print('Variable hard pool uniform 4+, 5:',np.sum([hyper(50,5,int(r['pool']))for r in a],axis=0)[4:].sum(),sum(hyper(50,5,int(r['pool']))[5]for r in a))
print('slots matched vs controls')
for r in read('summary'):
    if int(r['paired']):print(r['rule'],int(r['flagwins'])/int(r['paired']),float(r['weighted_control'])/int(r['paired']))
print('for recent date',[(x['number'],x['max_cell']) for x in read('candidates')if x['target']=='2026-12-18' and int(x['max_cell'])>=2])
