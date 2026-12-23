from scan import *
import itertools
def count(e):
    V=sorted(set(i for p in e for i in p))
    neigh={a:{b for b in V if (min(a,b),max(a,b)) in e} for a in V}
    # Directly check every quintet with endpoints in candidates. Do not keep any lines.
    n=0
    for a,b,c,d,f in combinations(V,5):
        q={a,b,c,d,f}
        if not any(neigh[j].isdisjoint(q) for j in q):n+=1
    return n
if __name__=='__main__':
    r=list(csv.DictReader((base/'exploratory.csv').open()))
    for t,s in enumerate(r,8):
        pairs=set().union(*flags(rows[:t]))
        s['passing_states']=count(pairs)
        s['q']=s['passing_states']/N
    print('expected',sum(v['q'] for v in r))
    print([v for v in r if v['covered_winners']=='5'])
    write('allfive.csv',r)
