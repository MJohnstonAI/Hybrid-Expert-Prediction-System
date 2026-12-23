from tally import *
from math import comb
out=[]
for w in [1,3]:
 for t in range(48,58):
  u=len(set().union(*rows[t-w+1:t+1]));g=tally(t,w)
  for s,form in defs.items():
   h=t-w+1
   c=collections.Counter()
   for p in forms(s,form):
    for i in range(h-max(x for x,y in p)):
     for j in range(5-max(y for x,y in p)):
      c[len(set(rows[i+x][j+y]for x,y in p))]+=1
   expected=sum(z*comb(u,d)/comb(50,d) for d,z in c.items())
   out.append([dates[t],w,u,s,len(g[s]),expected,sum(c.values())])
 for name in defs:
  a=[z for z in out if z[3]==name and z[1]==w]
  print(w,name,sum(z[4]>0 for z in a),sum(z[4]for z in a),round(sum(z[5]for z in a),2),round(a[-1][5],2))
with open('HEPS-Shape-Counts.csv','w') as f:
 wr=csv.writer(f);wr.writerow(['window_end','draws_highlighted','unique_labels','shape','placements','expected_placements_uniform_labels','available_positions']);wr.writerows(out)
