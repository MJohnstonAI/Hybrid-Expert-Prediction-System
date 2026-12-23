"""Generate a self-contained retrospective Main explorer from the audit CSVs."""
import json
from summary import read,ROOT
from geometry import geometry
from replay import NAMES
from engine import states,partners
def build():
    main=read('main')
    h=[tuple(int(a[f'n{i}'])for i in range(1,6))for a in main]
    dates=[a['date']for a in main]
    cases=[]
    prefixes=list(states(h))
    pairs=read('pair_witnesses')
    singles=read('single_witnesses')
    for t,(a,b,s)in enumerate(zip(read('direct'),read('pairs'),read('scores'),strict=True),8):
        d=dates[t]
        assert d==a['date']==b['date']==s['date']
        _,cells,_=geometry(h[:t],2)
        def site(r,name):return (int(r[name+'_row'])-1,int(r[name+'_rank'])-1)
        f,pr,_=prefixes[t-5]
        _,_,key,flag,_,_=partners(h[:t],f,pr)
        items=[]
        for r in singles:
            if r['date']!=d:continue
            x=int(r['candidate'])
            pos,latest,prior=[site(r,c)for c in ('candidate','latest_anchor','penultimate_anchor')]
            kind=NAMES.index(r['shape'])
            found=next(q for p,ev,_ in cells[x] if p==pos for q in ev[kind] if latest in q and prior in q
                       and (kind<5 or len({x}|{h[i][j]for i,j in q})==4))
            alternatives=[v for v in key if key[v]==key[x] and v not in flag]
            assert bool(alternatives)==bool(int(r['matched']))
            items.append([[x],r['shape'],[pos,*found],int(r['hit']),int(r['matched']),h[latest[0]][latest[1]],alternatives])
        pairitems=[]
        for r in pairs:
            if r['date']!=d:continue
            x,y=int(r['x']),int(r['y'])
            locs=[tuple(map(int,v.split('.'))) for v in r['row_rank_lit'].split()]
            cells2=[(i-1,j-1)for i,j,l in locs]
            assert {h[i-1][j-1]for i,j,l in locs if not l}=={x,y}
            assert int(r['hit'])==int({x,y}<=set(h[t]))
            pairitems.append([[x,y],r['type_code'],cells2,int(r['hit'])])
        cases.append([items,pairitems,round(float(a['conditional_expected']),4),round(float(b['given_counts_expected']),4)])
    pack=json.dumps([dates,h,cases],separators=(',',':'))
    (ROOT/'HEPS-E0052-Pair-Explorer.html').write_text((ROOT/'template.html').read_text().replace('@@DATA@@',pack))
if __name__=='__main__':build()
