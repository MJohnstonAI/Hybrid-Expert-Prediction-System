from tally import *
from PIL import Image,ImageDraw,ImageFont
from datetime import date
scale=2
I=Image.new('RGB',(1180*scale,1290*scale),'#eff4f6')
D=ImageDraw.Draw(I)
ink='#132f43';muted='#436477';teal='#00766a';orange='#a74819'
def font(n,b=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/artifacts/lato/Lato_'+('700Bold' if b else '400Regular')+'.ttf',n*scale)
def text(x,y,s,n=18,c=ink,b=False,a='lm'):
 D.text((x*scale,y*scale),s,font=font(n,b),anchor=a,fill=c)
def box(x,y,w,h,c,rad=10):
 D.rounded_rectangle((x*scale,y*scale,(x+w)*scale,(y+h)*scale),rad*scale,c)
def dt(i):return date.fromisoformat(dates[i]).strftime('%d %b')
text(38,34,'HEPS     /     SOUTH AFRICAN POWERBALL MAIN     /     2026',16,teal,True)
text(38,81,'How winning numbers line up in earlier draws',39,ink,True)
text(38,126,'Rows follow draw dates. Columns show the five Main numbers in ascending order.',21,muted)
box(38,157,23,23,teal,4);text(72,168,'Selected shape',18,ink,True)
box(263,157,23,23,'#bde9df',4);text(297,168,'Other matching cells',18,ink)
box(531,157,23,23,'#dce5eb',4);text(565,168,'No match',18,ink)
text(930,168,'17 Nov – 18 Dec sample',17,muted)
def card(col,row,name,shape,day,w,start,idx):
 x=38+col*562;y=205+row*351;box(x,y,542,335,'white',17)
 t=dates.index('2026-'+day);i=dates.index('2026-'+start)
 tag='ONE DRAW' if w==1 else 'THREE DRAWS'
 text(x+22,y+32,name,26,ink,True);text(x+520,y+31,tag,14,teal if w==1 else orange,True,'rm')
 text(x+22,y+67,'Highlighted results   '+('  ·  '.join(dt(j)for j in range(t-w+1,t+1))),18,muted)
 cells=[(i+a,b-1) for a,b in idx]
 assert any(set(cells)==set(p) for p in tally(t,w)[shape]),(name,cells)
 U=set().union(*rows[t-w+1:t+1])
 for k in range(5):text(x+150+82*k,y+103,'S'+str(1+k),15,muted,True,'mm')
 for a in range(4):
  cy=y+143+51*a; text(x+22,cy,dt(i+a),18,muted,True)
  for k,num in enumerate(rows[i+a]):
   cx=x+150+82*k;sel=(i+a,k) in cells;other=num in U
   box(cx-38,cy-22,76,44,teal if sel else '#bde9df' if other else '#f0f4f7',7)
   text(cx,cy,f'{num:02d}',23,'white' if sel else '#155549' if other else '#6b8090',sel or other,'mm')
card(0,0,'Chevron','Chevron','12-04',1,'10-27',[(0,2),(1,3),(2,2)])
card(1,0,'Diagonal','Diagonal 3','12-08',1,'10-27',[(0,4),(1,3),(2,2)])
card(0,1,'Square block','Block','11-24',1,'11-03',[(1,2),(1,3),(2,2),(2,3)])
card(1,1,'Vertical frame','Vertical 4','12-18',3,'11-10',[(0,5),(1,5),(2,5),(3,5)])
card(0,2,'Plus sign','Plus','12-18',3,'06-23',[(0,2),(1,1),(1,2),(1,3),(2,2)])
card(1,2,'X-shaped star','X','12-15',3,'10-06',[(1,1),(1,3),(2,2),(3,1),(3,3)])
text(38,1270,'Only rows preceding the highlighted results are searched. Repeated numbers can fill multiple cells.',17,muted)
I.save('HEPS-Shape-Examples.png')
I.resize((920,1006),Image.Resampling.LANCZOS).save('preview.png')
