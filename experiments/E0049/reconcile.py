"""Score the original artifact only. Optional argument: root of pinned E0048 checkout."""
import csv,sys,json,hashlib,math,itertools
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
N=math.comb(50,5)
SHA='1bcc4fae09f11f6681c0c7676e31c53b54cbdaba87016e778cb4bab1dfba9a71'
def digest(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def rows():
    with (P/'Main.csv').open() as f:
        return [[r[1],list(map(int,r[2:]))] for r in list(csv.reader(f))[1:]]
def save(name,data):
    with (P/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader();w.writerows(data)
def extract(root):
    raw=json.loads((root/'cycles/2026-12-18/pre_draw/e0048_eprocess_freeze.json').read_text())
    assert raw.pop('content_sha256')==SHA==digest(raw)
    assert raw['target_date']=='2026-12-18' and raw['threshold_e']==20 and raw['primary_formulation']=='F3'
    for key,h in raw['code_sha256'].items():
        assert hashlib.sha256((root/'experiments/E0048'/key).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h
    lane=raw['lanes']['main']
    (P/'main_extract.json').write_text(json.dumps(dict(source_hash=SHA,code=raw['code_sha256'],main=lane),separators=(',',':'))+'\n')
def coeff(w,k):
    a=[1.]+[0.]*k
    for x in w:
        for j in range(k,0,-1): a[j]+=x*a[j-1]
    return a
def reconcile():
    data=rows()
    raw=json.loads((P/'main_extract.json').read_text())
    a=raw['main']
    assert raw['source_hash']==SHA and a['rows_used']==57 and a['last_row_date']==data[56][0]
    assert digest(data[:57])==a['prefix_digest'] and data[57]==['2026-12-18',[6,10,12,26,49]]
    target=set(data[57][1]); comps=[]; marginal=[]; fields=[]; rates=[]
    for i,((kind,s,b),th) in enumerate(zip(a['components'],a['theta'])):
        w=list(map(math.exp,th));z=coeff(w,5)[5]
        p=math.prod(w[k-1] for k in target)/z
        marginal.append([v*coeff(w[:j]+w[j+1:],4)[4]/z for j,v in enumerate(w)])
        fields.append((w,z));rates.append(p)
        comps.append(dict(id=i,kind=kind,static=s,memory=b,Z=z,probability=p,loss=-math.log(p),ratio=N*p,
                          **{f:ws[i] for f,ws in a['weights'].items()}))
    assert len(comps)==20
    scores=[]
    for f,weight in a['weights'].items():
        assert min(weight)>=0 and abs(sum(weight)-1)<1e-12
        p=math.fsum(x*y for x,y in zip(weight,rates))
        d=a['descriptive_K13'][f];g=set(d['basket'])
        pi=np.array(weight)@np.array(marginal)
        assert abs(pi.sum()-5)<1e-10 and np.max(abs(pi-d['marginals']))<=5.001e-9
        cut=sorted(pi)[-13];sure=np.where(pi>cut+1e-12)[0];block=np.where(abs(pi-cut)<=1e-12)[0]
        seats=13-len(sure);pick=np.random.default_rng(48058).choice(block,seats,replace=False)
        assert g==set(np.r_[sure,pick]+1) and len(block)==d['tie_block_size'] and seats==d['tie_seats']
        for fam,wt in d['family_weights'].items():
            assert abs(wt-sum(v for v,c in zip(weight,comps) if c['kind']==fam))<1e-12
        law=np.zeros(6)
        for wt,(w,z) in zip(weight,fields):
            aa,bb=[coeff([x for j,x in enumerate(w,1) if (j in g)==inside],5) for inside in (True,False)]
            law+=wt*np.array(aa)*bb[::-1]/z
        assert abs(sum(law)-1)<1e-11 and abs(law@np.arange(6)-d['implied_E_H'])<1e-11 and abs(sum(law[4:])-d['implied_P4plus'])<1e-11
        scores.append(dict(target=data[-1][0],form=f,primary=f=='F3',p=p,loss=-math.log(p),LR=p*N,log_e=math.log(p*N),start=1,end=N*p,threshold=20,
                      matches=' '.join(map(str,sorted(g&target))),hits=len(g&target),neutral=len(set(sure+1)&target)+seats*len(set(block+1)&target)/len(block),
                      basket=' '.join(map(str,sorted(g))),E_H=law@np.arange(6),P4plus=sum(law[4:]),P5=law[5]))
    save('components.csv',comps);save('reconciled.csv',scores)
if __name__=='__main__':
    if len(sys.argv)>1: extract(Path(sys.argv[1]))
    reconcile()
