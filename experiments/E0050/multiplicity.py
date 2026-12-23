"""Post-score exposure audit only. No additional predictive arm."""
from audit import *
def run():
    by=collections.defaultdict(lambda:collections.defaultdict(set))
    for r in read('edges.csv'):by[r['date']][r['type']].add((int(r['a']),int(r['b'])))
    dates,H=history();rec=[]
    for t in range(8,59):
        day=dates[t];E=by[day]
        y=set(H[t]);lit=set(H[t-1]+H[t-2]);k=len(y-lit)
        union=set().union(*E.values());labels=set().union(*union)
        Q=set();one=set();hits=[];total=0
        for tagname,edges in E.items():
            q={tuple(sorted(a+b))for a,b in itertools.combinations(edges,2)if set(a).isdisjoint(b)}
            Q|=q
            if any(set(a)<=y for a in q):hits.append(tagname)
            if tagname=='M51':one=q
            total+=len(edges)
        def count(Q):
            lines={tuple(sorted(q+(x,)))for q in Q for x in U.difference(q)}
            return len(lines),sum(len(set(s)-lit)==k for s in lines)
        allcount,givencount=count(Q);diam,_=count(one)
        rec.append(dict(date=day,n_labels=len(labels),edges=total,distinct_pairs=len(union),eligible_pairs=comb(50-len(lit),2),hit_types=' '.join(sorted(hits)),quartets=len(Q),lines=allcount,prob=allcount/N,conditional=givencount/(comb(len(lit),5-k)*comb(50-len(lit),k)),diamond_lines=diam))
    write('exposure.csv',rec)
    print(rec[-1]);print('earlier dates with four in two pairs',[(r['date'],r['hit_types'])for r in rec[:-1]if r['hit_types']])
    print('expected dates',sum(r['prob']for r in rec[:-1]))
if __name__=='__main__':run()
