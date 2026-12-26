# two devotional pictures for the frames: a mother goddess seen as crown, eyes and trident light, and a gold Om on a lotus
from PIL import Image,ImageDraw,ImageFilter
import math,os
D=os.path.dirname(os.path.abspath(__file__))+'/'
def bg(a,b,W=600,H=780):
    im=Image.new('RGB',(W,H));p=im.load()
    for y in range(H):
        for x in range(W):
            t=min(1,math.hypot((x-W/2)/W,(y-H*.42)/H)*1.5);p[x,y]=tuple(int(u+(v-u)*t) for u,v in zip(a,b))
    return im
def rays(d,cx,cy,r0,r1,n,col):
    for i in range(n):
        a=2*math.pi*i/n;w=.35*math.pi/n;d.polygon([(cx+r0*math.cos(a-w),cy+r0*math.sin(a-w)),(cx+r1*math.cos(a),cy+r1*math.sin(a)),(cx+r0*math.cos(a+w),cy+r0*math.sin(a+w))],fill=col)
def lotus(d,cx,cy,s,c1,c2,g):
    for k,(n,l,w,c) in enumerate(((7,1.,.30,c1),(5,.80,.30,c2),(3,.62,.30,c1))):
        for i in range(n):
            a=math.pi*(1+(i+.5)/n);u=(math.cos(a),math.sin(a));v=(-u[1],u[0]);P=[(cx+u[0]*l*s*t+v[0]*w*s*.5*math.sin(math.pi*t**.8)*q,cy+u[1]*l*s*t+v[1]*w*s*.5*math.sin(math.pi*t**.8)*q) for q,ts in((1,[j/14 for j in range(15)]),(-1,[j/14 for j in range(14,-1,-1)])) for t in ts];d.polygon(P,fill=c,outline=g)
import sys;sys.exit()
d.polygon([(196,262),(404,262),(392,470),(300,560),(208,470)],fill=(236,172,110));d.ellipse((196,236,404,520),fill=(236,172,110))
d.polygon([(180,280),(192,150),(236,205),(262,110),(300,190),(338,110),(364,205),(408,150),(420,280),(300,250)],fill=(246,190,60),outline=(150,80,10));[d.ellipse((x-13,y-13,x+13,y+13),fill=c) for x,y,c in((300,222,(210,20,50)),(240,238,(20,140,90)),(360,238,(20,140,90)))]
for s in(-1,1):
    x=300+s*52;d.ellipse((x-36,340,x+36,376),fill=(255,250,240),outline=(40,10,10),width=5);d.ellipse((x-15,340,x+15,374),fill=(30,10,10));d.arc((x-46,296,x+46,366),200,340,fill=(40,10,10),width=9);d.ellipse((300+s*112-20,400,300+s*112+20,440),fill=(246,190,60),outline=(150,80,10))
d.ellipse((288,300,312,330),fill=(200,16,40));d.line([(300,372),(294,420),(306,424)],fill=(170,100,60),width=5);d.ellipse((300+18,408,300+40,432),outline=(255,220,120),width=5);d.polygon([(268,456),(300,446),(332,456),(300,478)],fill=(190,20,50))
lotus(d,300,720,190,(240,80,140),(255,140,180),(160,20,70));im=im.filter(ImageFilter.GaussianBlur(.8));im.save(D+'devi.png')
