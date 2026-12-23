"""Exact sorted cells, no image synthesis. Requires Pillow, Lato or DejaVu Sans."""
from audit import BASE,read,history
from PIL import Image, ImageDraw, ImageFont
from datetime import date
from functools import lru_cache
dates,H=history();sw=read('swap_witnesses.csv')
cases=[r for r in sw if r['rule']=='tight' and (r['exact']=='1'or r['target']=='2026-12-22')]
assert len(cases)==3
im=Image.new('RGB',(2640,1250),'#eef3f5');d=ImageDraw.Draw(im)
navy='#132f45';sea='#007769';yellow='#ffcd75';soft='#486579';grey='#eff3f6';red='#a44326'
@lru_cache(None)
def font(n,b):
    for f in ['/usr/share/fonts/truetype/artifacts/lato/Lato_'+('700Bold' if b else '400Regular')+'.ttf','DejaVuSans'+('-Bold' if b else '')+'.ttf']:
        try:return ImageFont.truetype(f,2*n)
        except OSError:pass
    raise OSError
def tx(x,y,s,n=17,c=navy,b=False,a='lm'):d.text((2*x,2*y),s,font=font(n,b),fill=c,anchor=a)
def rect(x,y,w,h,col,r=8):
    d.rounded_rectangle((x*2,y*2,(x+w)*2,(y+h)*2),radius=2*r,fill=col)
tx(35,34,'HEPS    /    SOUTH AFRICAN POWERBALL MAIN    /    E0050',16,sea,True)
tx(35,87,'How two numbers exchanged positions',39,navy,True)
tx(35,136,'Read down each panel. The last row tests whether the remaining number moves into the other column.',21,soft)
for m,z in enumerate(cases):
    x=35+421*m;i=dates.index(z['target'])
    rect(x,177,406,345,'white',14)
    a,b,j,k,slot,proposed=map(lambda key:int(z[key]),('A','B','rank_A','rank_B','slot','proposed'))
    ok=z['exact']=='1'
    tx(x+16,210,f'{a:02} and {b:02}',23,navy,True)
    tx(x+388,210,'Completed' if ok else 'Missed',17,sea if ok else red,True,'rm')
    for c in range(5):tx(x+115+c*61,250,'S'+str(c+1),14,soft,True,'mm')
    for row,t in enumerate(range(i-3,i+1)):
        y=289+51*row
        tx(x+14,y,date.fromisoformat(dates[t]).strftime('%d %b'),15,navy,row==3)
        for c,val in enumerate(H[t],1):
            xx=x+115+(c-1)*61
            mark=c==[j,k,j if z['returning']=='B'else k,slot][row]
            col=grey if not mark else '#fae5df'if not ok and row==3 else sea if val==a else yellow
            cl=soft if not mark else red if not ok and row==3 else 'white'if val==a else navy
            rect(xx-27,y-21,54,42,col)
            tx(xx,y,f'{val:02}',20,cl,mark,'mm')
    tx(x+16,490,f'S{slot} needed {proposed:02}  /  Actual {int(z["actual"]):02}',17,sea if ok else red,True)
tx(35,558,'Earlier 50 targets    •    22 proposed cells    •    2 exact hits    •    1.97 expected number hits anywhere after matching',19,navy,True)
tx(35,596,'Every row is sorted from low to high. The 22 December example is shown separately from the earlier 50 targets.',17,soft)
im.save(BASE/'HEPS-E0050-Swaps.png')
