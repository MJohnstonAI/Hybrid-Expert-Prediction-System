"""Independent, outcome-excluded within-basket assembly diagnostic."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
import random
from coverage import counts
from bench import ARMS, assemble, load, ranked, basket, save, prefix_fields, Mixture
from fields import cutoff

def quality(h,types):
    n,d=counts(h,types)
    return min(Fraction(x,y) for x,y in zip(n,d) if y)

def complete(options,needs):
    if not sum(needs):return []
    k=min((i for i,a in enumerate(needs) if a),key=lambda i:(Fraction(len(options[i]),needs[i]),i))
    left=list(needs)
    left[k]-=1
    for pos,v in enumerate(options[k]):
        reduced=[]
        for i,b in enumerate(options):
            tail=b[pos+1:] if i==k else b
            valid=[x for x in tail if (v&x).bit_count()<=2] if left[i] else []
            if len(valid)<left[i]:break
            reduced.append(valid)
        if len(reduced)==6:
            rest=complete(reduced,left)
            if rest is not None:return [v]+rest
    return None

def replace(ranks,core,baseline):
    h=core.bit_count()
    other=[b for i,b in enumerate(baseline) if i%3!=2]
    current=tuple(sorted((b&core).bit_count()for b in baseline[2::3]))
    old=quality(h,current)
    options=[[]for _ in range(6)]
    order={}
    masks,scores=ranks[2]
    for idx in scores.argsort(kind='stable'):
        b=int(masks[idx])
        if all((b&r).bit_count()<=2 for r in other):
            options[(b&core).bit_count()].append(b)
            order[b]=len(order)
    hist=Counter(current)
    choices=[]
    for seq in combinations_with_replacement(range(6),6):
        nums,den=counts(h,seq)
        if any(x>y for x,y in zip(nums,den)):continue
        q=quality(h,seq)
        if q<=old:continue
        needs=[seq.count(i)for i in range(6)]
        if any(n>len(o) for n,o in zip(needs,options)):continue
        choices.append((-q,-sum((hist&Counter(seq)).values()),-sum(seq),seq,needs))
    for neg,_,_,seq,needs in sorted(choices):
        sol=complete(options,needs)
        if sol is not None:
            new=list(baseline)
            new[2::3]=sorted(sol,key=order.get)
            assert all((a&b).bit_count()<=2 for a,b in combinations(new,2))
            assert sorted((v&core).bit_count()for v in sol)==list(seq)
            return tuple(new),old,-neg,current,seq
    return baseline,old,old,current,current

def p4(m,board):
    if isinstance(m,Mixture):
        return sum(w*p4(c,board) for w,c in zip(m.weights,m.models))
    line=[i+1 for i in range(50)if board&(1<<i)]
    vals=[m.weights[i-1]for i in line]
    return m.probability(line)*(1+(sum(m.weights)-sum(vals))*sum(1/w for w in vals))

def trial(f,pr,dt):
    ranks=[ranked(f[k],basket(f[k].marginals,pr))for k in ARMS]
    orig,repair=assemble(ranks)
    assert repair==0
    a,_,_=cutoff(f['recent5'].marginals)
    new,old,q,b,c=replace(ranks,sum(1<<(i-1)for i in a),orig)
    rng=random.Random(int(dt.replace('-','')))
    pb=rng.sample(range(1,17),16)+rng.sample(range(1,17),4)
    out=dict(date=dt,core_size=len(a),old_counts=' '.join(map(str,b)),new_counts=' '.join(map(str,c)),
             old_min=float(old),new_min=float(q),changed=len(set(new)-set(orig)))
    for name,model in [('R',f['recent5']),('B',Mixture([f[k]for k in ARMS],[.35,.35,.30]))]:
        for k,sl in [('old',orig),('new',new)]:
            out[name+'_'+k]=sum(p4(model,v) for v in sl)
    return out,orig,new,pb

def run():
    h=load()
    rows=[]
    for t,(f,pr,_)in enumerate(prefix_fields(h,with_recency_update=True),5):
        if t<8 or t==len(h):continue
        row,orig,new,pb=trial(f,pr,h[t]['draw_date'])
        y=sum(1<<(i-1) for i in h[t]['main_numbers'])
        for key,sl in [('old',orig),('new',new)]:
            row[key+'_best']=max((x&y).bit_count()for x in sl)
            row[key+'_pb']=max((x&y).bit_count()for x,p in zip(sl,pb)if p==h[t]['powerball'])
        rows.append(row)
    save('assembly.csv',rows)

if __name__=='__main__':
    run()
