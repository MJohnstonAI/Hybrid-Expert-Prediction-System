from scan import *
from scipy.special import softmax
import random
def law(w):
    # normalized product on legal sets via derivatives of an elementary symmetric polynomial
    E=np.zeros(6);E[0]=1
    for v in w:E[1:]+=v*E[:-1]
    e=np.ones(50)
    for j in range(1,5):e=E[j]-e*w
    return w*e/E[5],E[5]
def fields(hist,logw):
    cum=np.bincount(np.ravel(hist),minlength=51)[1:]
    rec=np.bincount(np.ravel(hist[-5:]),minlength=51)[1:]
    w=1+np.stack([cum*0,cum,rec])/10
    p,z=zip(*(law(a) for a in w))
    v=.5*softmax(logw);v[0]+=.5
    m=v@np.array(p)
    rank=random.Random(20260905+len(hist)).sample(range(50),50)
    top=set(i+1 for i in sorted(rank,key=lambda i:-round(float(m[i]),14))[:13])
    lit=set(hist[-1]+hist[-2])
    groups=collections.defaultdict(list)
    for i in range(1,51):
        groups[cum[i-1],rec[i-1],i in top,i in lit].append(i)
    return list(groups.values()),w,np.array(z),v
around=[(a,b) for a in range(-1,2) for b in range(-1,2) if a or b]
def features(hist,memory):
    grid=hist[:-2];n=len(grid)
    old,new=map(set,hist[-2:]);lit=old|new
    directions={}
    V={(i,j) for i,r in enumerate(grid) for j,x in enumerate(r) if x in lit}
    for di in (1,-1):
        for dj in (-1,0,1):
            u=set()
            for i,j in V:
                if not(0<=i+2*di<n and 0<=j+2*dj<5):continue
                a,b,c=(grid[i+q*di][j+q*dj] for q in range(3))
                if a in old and b in new and a!=b and c not in lit:u.add(c)
            directions[di,dj]=u
    projected=lambda di:set().union(*(directions[di,dj] for dj in [-1,0,1]))
    forward=projected(1)-projected(-1)
    def adjacent(i,j):return [(i+a,j+b) for a,b in around]
    comp={};left=V.copy();k=0
    while left:
        queue=[left.pop()];part=set(queue)
        while queue:
            todo=set(adjacent(*queue.pop()))&left
            left-=todo;part|=todo;queue+=list(todo)
        if len({grid[i][j] for i,j in part})>=2:
            comp.update({c:k for c in part});k+=1
    touch=collections.defaultdict(set)
    centres=set();masks={}
    for i,row in enumerate(grid):
        for j,c in enumerate(row):
            if c in lit:continue
            near=adjacent(i,j)
            touch[c].update(comp[key] for key in near if key in comp)
            if not(0<i<n-1 and 0<j<4):continue
            mask=tuple(int(key in V) for key in near)
            if max(sum(bit for bit,(a,b) in zip(mask,around) if bool(a*b)==corner) for corner in [True,False])>=3:centres.add(c)
            if sum(mask)>=2 and (c not in masks or sum(mask)>sum(masks[c])):masks[c]=mask
    bridge={x for x,L in touch.items() if len(L)>=2}
    repeat=set();eligible=set()
    for x,m in masks.items():
        past=[(i,y) for i,j,y in memory.get(m,[]) if x!=j]
        if len(set(i for i,y in past))>=3:
            eligible.add(x)
            if 10*sum(y for i,y in past)>len(past):repeat.add(x)
    return dict(Migration=forward,Incomplete=centres,Bridge=bridge,Recurring=repeat),directions,masks,eligible
def score(S,groups,Y):
    expected=0;logz=0;variable=0;var=0
    for g in groups:
        n=len(g);m=len(S.intersection(g));h=len(Y.intersection(g))
        expected+=m*h/n
        if not (0<m<n and 0<h<n):logz+=(m if h==n else h*int(m==n))*math.log(2);continue
        variable+=1
        var+=h*m/n*(1-m/n)*(n-h)/(n-1)
        z=sum(math.comb(m,a)*math.comb(n-m,h-a)*(2**a) for a in range(h+1))/math.comb(n,h)
        logz+=math.log(z)
    hits=len(Y&S)
    return dict(flagged=len(S),hits=hits,fair=len(S)/10,matched_expected=expected,variable=variable,information=var,gain=hits*math.log(2)-logz)
def run():
    memory=collections.defaultdict(list);logw=np.log([.8,.1,.1]);record=[];dirs=[];which=[];mhistory=collections.defaultdict(set);geo=[]
    for t in range(5,58):
        hist=rows[:t]
        groups,w,z,v=fields(hist,logw)
        if t>=8:
            tests,d,masks,eligible=features(hist,memory)
            P=flags(hist)
        Y=set(rows[t])
        logr=np.log(w[:,np.array(rows[t])-1]).sum(1)-np.log(z)+math.log(N)
        if t>=8:
            which.append(dict(date=dates[t],E0030=float(np.log(v@np.exp(logr))),masks=len(masks),transferable=len(eligible)))
            for name,S in tests.items():
                record.append(dict(date=dates[t],type=name,**score(S,groups,Y)))
            for (a,b),S in d.items():
                dirs.append(dict(date=dates[t],type=('forward' if a>0 else 'backward')+str(b),**score(S,groups,Y)))
            for c,m in masks.items():memory[m].append((t,c,int(c in Y)))
            updating=[]
            for f in [1,2,3]:
                for pair,patterns in P[f].items():
                    for loc in patterns:
                        r,j=loc[0]
                        key=(f,tuple((i-r,l-j) for i,l in loc),tuple(hist[i][l] in set(hist[-2]+hist[-1]) for i,l in loc))
                        recur=any(q.isdisjoint(pair)for q in mhistory[key])
                        geo.append((f,t,pair,recur,set(pair)<=Y));updating.append((key,frozenset(pair)))
            for key,pair in updating:mhistory[key].add(pair)
        logw+=logr
    write('roles.csv',record);write('directions.csv',dirs);write('masks.csv',which)
    print('mask eligible',sum(x['masks'] for x in which),sum(x['transferable'] for x in which))
    for f in [1,2,3]:
        g=[r for r in geo if r[0]==f];print('recurring',families[f],len(g),sum(r[3] for r in g),len(set(r[1] for r in g if r[3] and r[4])))
    for table in (record,dirs):
        for name in dict.fromkeys(q['type']for q in table):
            G=[r for r in table if r['type']==name]
            sums={k:round(sum(s[k] for s in G),4) for k in ['flagged','hits','fair','matched_expected','variable','information','gain']}
            print(name,sums,'active',sum(r['flagged']>0 for r in G),'halves/no two dates',[round(sum(y['gain'] for y in x),4)for x in (G[:25],G[25:],[a for a in G if a['date'] not in ('2026-11-20','2026-12-15')])])
if __name__=='__main__':run()
