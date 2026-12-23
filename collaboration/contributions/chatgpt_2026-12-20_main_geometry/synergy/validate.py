from study import *
from scipy.special import softmax
from scipy.optimize import brentq
def dp(prev,hlr):
    # Independent exact count for order-statistic transitions.
    m=243 if hlr else 226
    tab=np.zeros((51,m),np.int64);tab[0,0]=1
    for j,p in enumerate(prev):
        cumul=tab.cumsum(0);tab*=0
        for x in range(j+1,47+j):
            if hlr:
                s=1+(x>p)-(x<p)
                tab[x,s:s+3**(j+1):3]=cumul[x-1,:3**j]
            else:
                u=abs(x-p)
                tab[x,u:]=cumul[x-1,:m-u]
    v=tab.sum(0)
    assert v.sum()==N
    return v
def digitdp():
    tab=np.zeros((6,46),np.int64);tab[0,0]=1
    for x in range(1,51):
        r=x%10
        for k in range(5,0,-1):tab[k,r:]+=tab[k-1,:46-r]
    assert tab[5].sum()==N
    return tab[5]
def judge(q,z):
    sign=0
    for x,y in zip(q,z):sign=3*sign+1+(x>y)-(x<y)
    return sign,sum(abs(x-y) for x,y in zip(q,z)),abs(sum(x%10-y%10 for x,y in zip(q,z)))
def run():
    data=read('Main.csv'); rows=[tuple(int(q['s'+str(i)]) for i in range(1,6)) for q in data]
    vals=read('increments.csv');details=read('exposure.csv')
    obs=[np.zeros(n) for n in (243,226,46)];exp=[np.zeros_like(z) for z in obs]
    digits=digitdp()
    for t in range(1,len(rows)):
        prev=rows[t-1]
        d0=sum(v%10 for v in prev)
        dm=np.bincount(abs(np.arange(46)-d0),weights=digits,minlength=46)
        dd=dp(prev,True),dp(prev,False),dm
        (h,v,d,r,k),anchor,edges1=census(rows[:t])
        for f,ref in zip([h,v,d],dd):assert np.array_equal(np.bincount(f,minlength=len(ref)),ref)
        y=rows[t];ix=rank(y)
        code=judge(y,prev)
        assert code==(h[ix],v[ix],d[ix])
        if t>=8:
            line=details[t-8]
            assert int(r[ix])==len(anchor.intersection(y))==int(line['R'])
            assert int(k[ix])==len(set(a for pair in combinations(y,2) if pair in edges1 for a in pair))==int(line['linked'])
            for j,nm in enumerate(['HLR','VVD','LDSAD']):
                x=code[j];score=(obs[j][x]-exp[j][x])/(obs[j][x]+exp[j][x]+2)
                assert abs(float(line[nm+'_resid'])-score)<1e-12
        for a,b,z,n in zip(obs,exp,code,dd):a[z]+=1;b+=n/N
    print('PASS 171 feature distributions vs integer dynamic programming and all target indices, linked labels, and residuals')
    cells=read('cells.csv')
    for t,line in enumerate(details):
        for i,key in enumerate(('G5','G2')):
            cc=cells[48*t+24*i:48*t+24*(i+1)]
            a=np.array([float(q['Bmass']) for q in cc]).reshape(6,2,2)
            b=np.array([float(q['Imass']) for q in cc]).reshape(6,2,2)
            for axis in (1,2):assert np.max(abs(a.sum(axis)-b.sum(axis)))<1e-12
            assert abs(b.sum()-1)<1e-10
            for x,y in zip(a,b):
                if x.min()==0:
                    assert np.array_equal(x,y)
                else:
                    logOR=lambda z:np.log(z[0,0])+np.log(z[1,1])-np.log(z[0,1])-np.log(z[1,0])
                    assert abs(logOR(y)-logOR(x)-math.log(2))<1e-9
            pos=int(line['R']),int(int(line['linked'])>=(5 if i==0 else 2)),int(line['F'])
            assert abs(math.log(b[pos]/a[pos])-(float(vals[t][key+'_I'])-float(vals[t][key+'_B'])))<1e-11
    print('PASS all 100 transitions from main effects to interaction: margins, odds shift and likelihood increments')
    # Check exact upper bounds by a second, sparse one-swap counting method.
    bounds=read('bounds.csv')
    for t in (49,56):
        (_,_,_,_,k),_,_=census(rows[:t])
        matrix=np.fromiter((x for row in combinations(range(1,51),5) for x in row),dtype=np.int16,count=N*5).reshape(N,5)
        support=matrix[k==5];count=Counter()
        for q in support.tolist():
            count[tuple(q)]+=1
            for omit in range(5):
                v=q[:omit]+q[omit+1:]
                for u in range(1,51):
                    if u not in q:count[tuple(sorted(v+[u]))]+=1
        assert sum(count.values())==226*len(support)
        b=next(z for z in bounds if z['date']==data[t]['date'] and z['law'].startswith('Flat'))
        assert abs(float(b['upper20_4plus'])-sum(n for _,n in count.most_common(20))/len(support))<1e-12
        print('PASS independent direct count',data[t]['date'],len(support),sum(n for _,n in count.most_common(20)))
        del count
if __name__=='__main__':run()
