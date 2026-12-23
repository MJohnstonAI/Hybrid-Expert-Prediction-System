"""Post-hoc geometry extension. Report counts only. No lines saved, scored against outcomes, or presented."""
from geometry import geometry,root,N
from itertools import combinations
import numpy as np
import csv
def certify():
    lines=np.fromiter((i for a in combinations(range(1,51),5) for i in a),dtype=np.int16,count=N*5).reshape(N,5)
    digits=lines%10
    sums=digits.sum(axis=1)
    triple_pos=list(combinations(range(5),3))
    def pack(groups,seed):
        rng=np.random.default_rng(seed)
        best=(0,0)
        for trial in range(30):
            used=set();k=0;score=0
            for j in (j for ix in groups for j in rng.permutation(ix)):
                row=lines[j].tolist()
                triples=[(row[a],row[b],row[c]) for a,b,c in triple_pos]
                if used.isdisjoint(triples):
                    used.update(triples);k+=1;score+=int(H[j])
                    if k==20:break
            best=max(best,(score,k))
            if score==20*75:return best
        return best
    records=[]
    # symmetry d -> 9-d pairs t with 45-t
    for t in range(23):
        m,inside,outside,n,z=geometry(t)
        assert geometry(45-t)==(m,inside,outside,n,z)
        # independent count via four-core completions and exact-line correction
        delta=np.abs(sums-t)
        ok=(delta>=11)&(delta<=13)
        allowed=np.array([sum(5 for j in range(10) if 11<=abs(core+j-t)<=13) for core in range(37)],dtype=np.int16)
        H=np.zeros(N,dtype=np.int16)
        for k in range(5):
            core=sums-digits[:,k]
            H+=allowed[core]
            for j in range(5):
                if j!=k:
                    diff=np.abs(core+digits[:,j]-t)
                    H-=(diff>=11)&(diff<=13)
        H-=4*ok
        assert (int(ok.sum()),H[ok].max(),H[~ok].max(),((~ok)&(H==outside)).sum(),(H==0).sum())==(m,inside,outside,n,z)
        value,can=pack([np.flatnonzero((~ok)&(H==h)) for h in range(outside,inside,-1)],20261220+t)
        records.append(dict(prior=t,mirror=45-t,size=m,max_in=inside,max_out=outside,pack_out=can,lower_unrestricted=value,upper_inside=20*inside))
        print(t,45-t,inside,outside,n,can,value,flush=True)
    with (root/'bounds.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
if __name__=='__main__':certify()
