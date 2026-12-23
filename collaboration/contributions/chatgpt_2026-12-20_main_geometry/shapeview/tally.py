import sys,collections,itertools,csv
sys.path.insert(0,'../shapes')
from scan import dates,rows,flags,windows
defs={'Vertical 3':[(0,0),(1,0),(2,0)],'Horizontal 3':[(0,0),(0,1),(0,2)],'Diagonal 3':[(0,0),(1,1),(2,2)],'Corner':[(0,0),(0,1),(1,0)],'Chevron':[(0,0),(1,1),(0,2)],'Block':[(0,0),(0,1),(1,0),(1,1)],'T':[(0,0),(0,1),(0,2),(1,1)],'Vertical 4':[(0,0),(1,0),(2,0),(3,0)],'Diagonal 4':[(0,0),(1,1),(2,2),(3,3)],'Plus':[(1,1),(0,1),(1,0),(1,2),(2,1)],'X':[(1,1),(0,0),(0,2),(2,0),(2,2)]}
def forms(s,p):
 forms=set()
 for k in range(4):
  m=min(x for x,y in p);n=min(y for x,y in p)
  if 'Vertical' not in s and 'Horizontal' not in s or k==0:forms.add(tuple(sorted((x-m,y-n) for x,y in p)))
  p=[(-y,x)for x,y in p]
 return sorted(forms)
def tally(t,w):
 hits=set().union(*rows[t-w+1:t+1])
 matches={(i,j)for i in range(t-w+1)for j in range(5) if rows[i][j] in hits}
 res={}
 for s,form in defs.items():
  res[s]=[]
  for p in forms(s,form):
   for i in range(t-w+1):
    for j in range(5):
     cells=[(i+x,j+y) for x,y in p]
     if set(cells)<=matches:res[s].append(cells)
 return res
if __name__=='__main__':
 for w in [1,3]:
  print('window',w)
  counts=[tally(t,w) for t in range(48,58)]
  for s in defs:
   print(s, sum(bool(v[s]) for v in counts),[len(v[s]) for v in counts],sum(len(v[s]) for v in counts))
   for cells in counts[-1][s]:
    print('  ',[(dates[i][5:],j+1,rows[i][j]) for i,j in cells])
  if w==1:
   for t,z in enumerate(counts,48):
    for s in defs:
     if z[s]:print(dates[t],s, [[(dates[i][5:],j+1,rows[i][j])for i,j in cells]for cells in z[s]])
