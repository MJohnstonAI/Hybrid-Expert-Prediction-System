from test import root,match,data,math,np,csv,json
from collections import defaultdict
C=math.comb
def conditional(n,u,k):
    weights=[C(u,j)*C(50-u,5-j) for j in range(6)]
    A=sum(k);b=sum(C(j,2) for j in k)
    # Track coefficient in (sum_j w_j x^j y^choose(j,2))^n. Cap y exponent at b.
    z={(0,0):1}
    for i in range(n):
        nxt=defaultdict(int)
        for (hits,pairs),v in z.items():
            for j,w in enumerate(weights):
                if hits+j<=A<=hits+j+5*(n-i-1):
                    nxt[hits+j,min(pairs+j*(j-1)//2,b)]+=w*v
        z=nxt
    return z[A,b]/sum(z.values()),[n*w/C(50,5) for w in weights]
def summary(x,rows):
    recent=x[-3:];a=recent.any(0)
    hits=x[:-3]@a.astype(np.int8)
    counts=x[:-3]@recent.T
    k=hits.tolist();n=len(k);u=int(a.sum())
    tail,expected=conditional(n,u,k)
    z=np.convolve(hits,[1,1,1],'valid');peak=int(z.max())
    rng=np.random.default_rng(20261220)
    copies=rng.permuted(np.broadcast_to(hits,(99999,n)),axis=1)
    peaks=(copies[:,:-2]+copies[:,1:-1]+copies[:,2:]).max(1)
    out=dict(union=u,hitcells=sum(k),exp_cells=n*u/10,obs=[k.count(j) for j in range(6)],expected=expected,pairs=sum(C(v,2) for v in k),exp_pairs=n*10*C(u,2)/C(50,2),tail=tail,peak=peak,peakstarts=[rows[i][1] for i in np.where(z==peak)[0]],peak_ge=int((peaks>=peak).sum()),peak_p=float((1+(peaks>=peak).sum())/100000),recent_counts=counts.sum(0).tolist(),threeplus=[(rows[i][1],k[i]) for i in range(n) if k[i]>=3])
    print(out)
    with (root/'latest.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['date','row hits','matched labels','11 Dec','15 Dec','18 Dec','three-row total ending here'])
        for i,v in enumerate(k):
            w.writerow([rows[i][1],v,' '.join(str(q+1) for q in np.flatnonzero(x[i]&a)),*counts[i],z[i-2] if i>=2 else ''])
    (root/'stats.json').write_text(json.dumps(out,indent=2))
def availability(x,rows):
    with (root/'opportunities.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['date','pairs','splits'])
        num=0;obs=0;dates=0
        for t in range(8,58):
            r,a,b=match(x[None,:t],t)
            assert len(set(a)|set(b))==len(a)*2
            n=int(np.count_nonzero(x[t,a]!=x[t,b]))
            w.writerow([rows[t][1],len(a),n])
            num+=len(a);obs+=n;dates+=int(n>0)
        print('pairs splits dates',num,obs,dates)
if __name__=='__main__':
    x,rows=data();summary(x,rows);availability(x,rows)
