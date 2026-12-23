"""Descriptive follow-up to the director's position-swap clarification."""
from audit import *
from catalogue import orbit
sets={'L3':[(0,0),(1,0),(1,1)],'L4':[(0,0),(1,0),(2,0),(2,1)],
      'T4':[(0,0),(0,1),(0,2),(1,1)],'D3':[(0,0),(1,1),(2,2)],'D4':[(0,0),(1,1),(2,2),(3,3)]}
orbits={name:orbit([(i,j,0)for i,j in pat])for name,pat in sets.items()}
def ids(form):
    return [tag(i) for i,g in enumerate(S)if any({(x,y)for x,y,_ in a}==set(form)for a in g)]
def masks(hist):
    G=hist[:-2];L=set(hist[-1]+hist[-2])
    out={(k,m):set()for k in sets for m in (1,2)}
    for name,variants in orbits.items():
        for s in variants:
            for r in range(len(G)-max(x for x,y,k in s)):
                for z in range(5-max(y for x,y,k in s)):
                    V={G[r+x][z+y]for x,y,_ in s}
                    if len(V)!=len(s):continue
                    missing=tuple(sorted(V-L))
                    if len(missing)in (1,2):out[name,len(missing)].add(missing)
    return out
def rankmass(x,j):
    return comb(x-1,j-1)*comb(50-x,5-j)
def swaps(hist,short):
    out=collections.defaultdict(list);t=len(hist)
    for i in range(t-3 if short else 0,t-2):
        for j,a in enumerate(hist[i],1):
            for k,b in enumerate(hist[i+1],1):
                if a==b or j==k:continue
                if hist[-1][k-1]==a and rankmass(b,j):
                    out[b,j].append((i,a,j,b,k,'A'))
                if hist[-1][j-1]==b and rankmass(a,k):
                    out[a,k].append((i,a,j,b,k,'B'))
    return out
def rankprob(cells):
    ways=[1]+[0]*5
    for x in range(1,51):
        for j in range(5,0,-1):
            if (x,j) not in cells:ways[j]+=ways[j-1]
    return (N-ways[5])/N
def within(hist,F,Y):
    groups=collections.defaultdict(set)
    for x in U:groups[sum(x in r for r in hist),sum(x in r for r in hist[-5:])].add(x)
    ex=lp=0
    for block in groups.values():
        n=len(block);m=len(block&F);k=len(block&Y)
        ex+=k*m/n
        lp+=log(sum(2**j*comb(m,j)*comb(n-m,k-j) for j in range(k+1))/comb(n,k))
    return ex,len(F&Y)*log(2)-lp
def run():
    days,H=history()
    shapes=[];sw=[];witness=[];evidence=[]
    for t in range(8,59):
        hist=H[:t];lit=set(hist[-1]+hist[-2]);n=50-len(lit)
        flags=masks(hist)
        tasks=[(name,swaps(hist,name=='tight'))for name in ('tight','historical')]
        y=H[t];Y=set(y);k=len(Y-lit)
        for (name,m),g in flags.items():
            h=sum(set(p)<=Y for p in g)
            ex=len(g)*comb(k,m)/comb(n,m)
            r=.9+.1*h/ex if ex>0 else 1
            shapes.append(dict(date=days[t],form=name,missing=m,flags=len(g),hits=h,expected=ex,log_gain=log(r)))
            for p in sorted(g):
                evidence.append((days[t],name,m,*p,*(('',)if m==1 else ()),int(set(p)<=Y)))
        for name,G in tasks:
            S=set(G);F={v for v,j in S}
            ex=sum(rankmass(*a)for a in S)/N
            exact=sum(y[j-1]==v for v,j in S)
            q=rankprob(S)
            e,l=within(hist,F,Y)
            sw.append(dict(date=days[t],rule=name,cells=len(S),exact=exact,expected=ex,any_hit=int(exact>0),probability=q,event_log_gain=log((1+(exact>0))/(1+q)),labels=len(F),anywhere=len(F&Y),matched_expectation=e,matched_log_gain=l))
            for (v,col),V in sorted(G.items()):
                for i,a,j,b,r,order in V:
                    witness.append(dict(target=days[t],rule=name,first_date=days[i],A=a,rank_A=j,second_date=days[i+1],B=b,rank_B=r,third_date=days[t-1],returning=order,proposed=v,slot=col,actual=y[col-1],exact=int(y[col-1]==v),anywhere=int(v in Y)))
    write('placement_dates.csv',shapes);write('swap_dates.csv',sw);write('swap_witnesses.csv',witness)
    with (BASE/'placement_flags.csv').open('w',newline='') as f:
        wr=csv.writer(f,lineterminator='\n');wr.writerow(['date','form','missing','a','b','hit']);wr.writerows(evidence)
    for table,keys,file in [(shapes,['form','missing'],'placement_summary.csv'),(sw,['rule'],'swap_summary.csv')]:
        out=[]
        for group in dict.fromkeys(tuple(r[k]for k in keys) for r in table):
            rs=[r for r in table if tuple(r[k]for k in keys)==group];a=rs[:-1];assert len(a)==50
            fields=list(rs[0])[1+len(keys):]
            rec=dict(zip(keys,group));rec['active']=sum(r[fields[0]]>0 for r in a)
            rec.update({k:sum(r[k]for r in a)for k in fields})
            rec.update({'dec22_'+k:rs[-1][k]for k in fields})
            out.append(rec)
        write(file,out)
if __name__=='__main__':run()
