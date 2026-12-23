from temporal import *
def build():
 memory=collections.defaultdict(list)
 summary=list(csv.DictReader((base/'allfive.csv').open()))
 data=[]
 for t in range(8,58):
    hist=rows[:t]
    opts,d,m,e=features(hist,memory)
    F=flags(hist)
    groups=[]
    for k in [1,2,3]:
        for p,locs in sorted(F[k].items()):
            for loc in locs:
                name='Vertical' if k==1 else 'Diagonal' if k==2 else 'Plus' if loc[1][0]==loc[0][0] else 'X'
                if k==1 and loc in F[0].get(p,[]):name='Frame'
                groups.append([name,*p,[i*5+j for i,j in loc]])
    Y=set(rows[t])
    r=summary[t-8]
    assert int(r['unique_pairs'])==len(set(tuple(q[1:3]) for q in groups))
    data.append(dict(roles=[sorted(s) for s in opts.values()],shapes=groups,n=int(r['unique_pairs']),five=int(r['passing_states']),h=int(r['covered_winners'])))
    for c,mask in m.items():memory[mask].append((t,c,int(c in Y)))
 payload=dict(dates=dates,rows=rows,pb=pb,stats=data)
 text=(base/'template.html').read_text().replace('PAYLOAD',json.dumps(payload,separators=(',',':')))
 (base/'HEPS-Main-Shape-Explorer.html').write_text(text)
if __name__=='__main__':build()
