"""Post hoc combinatorial audit only. No real-identity candidate selection."""
from math import comb
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from report import read
from bench import ARMS, load, prefix_fields, ranked, basket, save, assemble
from fields import cutoff

def counts(h,types):
    assert len(types)==6
    den=[comb(h,j)*comb(13-h,4-j)for j in range(5)]
    num=[sum((5-a if j==a else a if j==a-1 else 0) for a in types) for j in range(5)]
    assert sum(num)==30 and sum(den)==715
    return num,den

def witness(h,types):
    # Synthetic indices 0..12 only. Relabelling symmetries fix the first subset.
    groups={a:[frozenset(b)for b in combinations(range(13),5) if sum(x<h for x in b)==a]
            for a in set(types)}
    seq=sorted(types,key=lambda a:len(groups[a]))
    def extend(chosen):
        i=len(chosen)
        if i==len(seq):return chosen
        for b in groups[seq[i]]:
            if all(len(c&b)<=2 for c in chosen):
                ans=extend(chosen+[b])
                if ans:return ans
    return extend([groups[seq[0]][0]])

def best(h):
    possible=[]
    for seq in combinations_with_replacement(range(6),6):
        num,den=counts(h,seq)
        if all(n<=d for n,d in zip(num,den)):
            possible.append((min(Fraction(n,d)for n,d in zip(num,den)),seq))
    for score,seq in sorted(possible,key=lambda pair:(-pair[0],pair[1])):
        boards=witness(h,seq)
        if boards:
            assert len({sub for b in boards for sub in combinations(sorted(b),4)})==30
            return seq

def run():
    out=[]
    h=load()
    trigger={r['date']for r in read('recent.csv') if int(r['recent5'])>=4}
    for t,(f,pr,_) in enumerate(prefix_fields(h,with_recency_update=True),5):
        if t==len(h) or h[t]['draw_date'] not in trigger:continue
        ranks=[ranked(f[k],basket(f[k].marginals,pr))for k in ARMS]
        selection,repair=assemble(ranks)
        assert not repair
        a,_,_=cutoff(f['recent5'].marginals)
        r=len(a)
        core=sum(1<<(x-1)for x in a)
        observed=sorted((int(v)&core).bit_count()for v in selection[2::3])
        y=sum(1<<(x-1)for x in h[t]['main_numbers'])
        mask,score=ranks[2]
        success=[s for v,s in zip(mask,score) if (int(v)&y).bit_count()>=4]
        for name,types in [('default',observed),('isolated_maximin',best(r))]:
            num,den=counts(r,types)
            out.append(dict(date=h[t]['draw_date'],design=name,core=r,
                  strictly_better_ranked=int(sum(score<min(success))),
                  success_options=len(success),core_counts=' '.join(map(str,types)),
                  **{'covered_'+str(j):n for j,n in enumerate(num)},
                  **{'possible_'+str(j):n for j,n in enumerate(den)},
                  worst_fraction=min(n/d for n,d in zip(num,den))))
    save('scenario.csv',out)

if __name__=='__main__':
    run()
