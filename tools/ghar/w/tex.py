# paints the cloth patterns (all tile left-right unless said otherwise)
import numpy as np,os,math
from PIL import Image,ImageDraw,ImageFilter
D=os.path.dirname(os.path.abspath(__file__))+'/tx/'
def hx(h): h=h.lstrip('#');return tuple(int(h[i:i+2],16) for i in(0,2,4))
def mixc(a,b,t): a,b=hx(a) if isinstance(a,str) else a,hx(b) if isinstance(b,str) else b;return tuple(int(round(x+(y-x)*t)) for x,y in zip(a,b))
def noise(w,h,s,seed=0,oct=3):
    r=np.random.default_rng(seed);o=np.zeros((h,w));a=1
    for k in range(oct):
        n=max(2,int(w/(s/2**k)));m=max(2,int(h/(s/2**k)));g=r.random((m,n));g=np.concatenate([g,g[:, :1]],1);g=np.concatenate([g,g[:1]],0)
        y=np.linspace(0,m,h,endpoint=False);x=np.linspace(0,n,w,endpoint=False);yi=y.astype(int);xi=x.astype(int);fy=(y-yi)[:,None];fx=(x-xi)[None];fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx)
        o+=a*((g[yi][:,xi]*(1-fx)+g[yi][:,xi+1]*fx)*(1-fy)+(g[yi+1][:,xi]*(1-fx)+g[yi+1][:,xi+1]*fx)*fy-.5);a*=.5
    return o
class P:
    """a picture that wraps around left-right (and up-down if wrapy), drawn at 2x"""
    def __init__(s,w,h,base,wrapy=False,k=2): s.w,s.h,s.k,s.wy=w,h,k,wrapy;s.im=Image.new('RGB',(w*k,h*k),hx(base));s.d=ImageDraw.Draw(s.im)
    def _off(s): return [(a*s.w,b*s.h) for a in(-1,0,1) for b in((-1,0,1) if s.wy else (0,))]
    def poly(s,pts,c):
        for ox,oy in s._off():
            q=[((x+ox)*s.k,(y+oy)*s.k) for x,y in pts]
            if max(p[0] for p in q)<0 or min(p[0] for p in q)>s.w*s.k:continue
            s.d.polygon(q,fill=hx(c) if isinstance(c,str) else c)
    def dot(s,x,y,r,c,ry=None): s.poly([(x+r*math.cos(t),y+(ry or r)*math.sin(t)) for t in np.linspace(0,2*np.pi,max(10,int(8+r*2)),endpoint=False)],c)
    def line(s,pts,w,c):
        pts=np.array(pts,float);t=np.gradient(pts,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9);n=np.stack([-t[:,1],t[:,0]],1);w=np.broadcast_to(np.asarray(w,float),(len(pts),))[:,None]
        s.poly(np.concatenate([pts+n*w/2,(pts-n*w/2)[::-1]]).tolist(),c)
    def leaf(s,x,y,a,l,w,c,bend=0):
        t=np.linspace(0,1,14);r=np.sin(np.pi*t**.8)*w/2;ca,sa=math.cos(a),math.sin(a);b=bend*t*t*l
        up=[(x+ca*q*l-sa*(b_+k),y+sa*q*l+ca*(b_+k)) for q,k,b_ in zip(t,r,b)];dn=[(x+ca*q*l-sa*(b_-k),y+sa*q*l+ca*(b_-k)) for q,k,b_ in zip(t,r,b)][::-1]
        s.poly(up+dn,c)
    def flower(s,x,y,r,n,c,mid,a0=0,w=.62):
        for i in range(n): s.leaf(x+r*.12*math.cos(a0+i*2*np.pi/n),y+r*.12*math.sin(a0+i*2*np.pi/n),a0+i*2*np.pi/n,r*.9,r*w*5/n,c)
        s.dot(x,y,r*.24,mid)
    def paisley(s,x,y,r,c,a=0,flip=1):
        t=np.linspace(0,1,30);pts=[]
        for q in t:
            an=q*2*np.pi;rr=r*(.62+.0*q);px=rr*math.sin(an);py=-rr*math.cos(an)*1.0
            k=max(0,-py/rr);px+=flip*k**2*r*.55;py-=k**1.6*r*.75;pts.append((px,py))
        ca,sa=math.cos(a),math.sin(a);s.poly([(x+ca*u-sa*v,y+sa*u+ca*v) for u,v in pts],c)
    def done(s,name,weave=.03,seed=1,extra=None):
        a=np.asarray(s.im.resize((s.w,s.h),Image.LANCZOS)).astype(float)/255
        n=noise(s.w,s.h,s.w/10,seed)[...,None]*weave*1.4+np.random.default_rng(seed).normal(0,weave*.35,(s.h,s.w,1));a=a*(1+n)
        if extra is not None:a=extra(a)
        Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(D+name+'.png');return D+name+'.png'
def bandhani(name,base='#c4122e',d1='#fff0dc',d2='#ffc53d',n=16,seed=1):
    p=P(1024,1024,base,True);s=1024/n
    for i in range(n):
        for j in range(n):
            x,y=(i+.5+(j%2)*.5)*s,(j+.5)*s;k=(i*2+(j%2)-j)%8;m=(i*2+(j%2)+j)%8
            c=d2 if (k in(3,4) and m in(3,4)) else d1
            r=s*.2 if (k in(0,) or m in(0,)) else s*.15
            if (k in(2,5) and m in(2,5)):continue
            p.dot(x,y,r,c);p.dot(x,y,r*.4,mixc(base,'#000000',.1))
    return p.done(name,.04,seed)
def safa(name,base='#d3143a',d1='#fff1e2',d2='#ffc94a',seed=1,z=4,rows=10):
    p=P(1024,1024,base,True);r=np.random.default_rng(seed);H=1024/rows;w=1024/z;amp=H*.95
    for j in range(rows):
        for ln in((0,1) if j%2==0 else (0,)):
            n=z*22
            for i in range(n):
                x=(i+.5)*1024/n;q=(x%w)/w;tri=abs(2*q-1);y=(j+.5)*H+ln*H*.30+(tri-.5)*amp*2*.8;a=math.atan2(amp*.8*4/w*(1 if q>.5 else -1),1)
                p.leaf(x-7*math.cos(a+1.57),y%1024-7*math.sin(a+1.57),a+1.57,15,9.5,d1 if (i//2+j)%11 else d2);p.dot(x,y%1024,1.8,mixc(base,'#000000',.12))
        if j%2:
            for i in range(z*2):
                cx=(i+.5)*w/2;q=(cx%w)/w;cy=(j+.5)*H+(abs(2*q-1)-.5)*amp*1.6+H*.62
                for a,b in((-1,0),(1,0),(0,-1),(0,1),(0,0)):p.dot(cx+a*11,(cy+b*11)%1024,4.2,d2 if (i+j)%3==0 else d1)
    return p.done(name,.045,seed)
def gota(p,y,h,c,n,flip=1,c2=None):
    s=p.w/n
    for i in range(n):
        p.poly([(i*s,y),((i+1)*s,y),((i+.5)*s,y+flip*h)],c)
        if c2:p.dot((i+.5)*s,y+flip*h*1.28,h*.16,c2)
def lehenga(name,base,border,gold='#f3c65b',accent='#ffffff',seed=1,motif='#f3c65b',n=16):
    """u goes round, v goes down from waist (0) to hem (1)"""
    p=P(2048,1024,base);H=1024;b=H*.80
    for j in range(8):
        y=60+j*94
        for i in range(n+j//2*2):
            m=n+j//2*2;x=(i+.5*(j%2))*2048/m
            if y<b-30:
                r=10+j*1.7;p.flower(x,y,r,5,motif,accent,a0=-np.pi/2);p.leaf(x,y+r*.7,np.pi/2,r*1.3,r*.45,motif)
    p.poly([(-5,b),(2053,b),(2053,H),(-5,H)],border)
    for y,h,c in((b,7,gold),(b+16,4,gold),(H-24,9,gold),(H-42,4,gold)): p.poly([(-5,y),(2053,y),(2053,y+h),(-5,y+h)],c)
    gota(p,b,26,gold,64,-1,accent)
    m=22
    for i in range(m):
        x=(i+.5)*2048/m;y=(b+H)/2-6
        p.paisley(x,y+14,34,gold,0,1 if i%2 else -1);p.paisley(x,y+16,20,mixc(border,'#000000',.15),0,1 if i%2 else -1);p.dot(x,y+18,7,accent);p.flower(x+2048/m/2,y,17,6,accent,gold)
    return p.done(name,.035,seed)
def odhni(name,base,border,gold='#e8bf5a',flower='#f27fb6',leaf='#5fa974',seed=1,dots=True,lace='#fff3d6'):
    """v 0 = face edge, v 1 = the other edge; u runs along"""
    p=P(2048,1024,base)
    if dots:
        for j in range(12):
            for i in range(40):
                x,y=(i+.5*(j%2))*2048/40,190+j*62
                if y<860:p.dot(x,y,3.2,gold);p.dot(x+8,y,2,gold);p.dot(x-8,y,2,gold);p.dot(x,y-8,2,gold);p.dot(x,y+8,2,gold)
    for y0,s in((0,1),(1024,-1)):
        Y=lambda q:y0+s*q
        p.poly([(-5,Y(0)),(2053,Y(0)),(2053,Y(120)),(-5,Y(120))],border)
        for a,h in((0,12),(112,9),(20,3),(104,3)):p.poly([(-5,Y(a)),(2053,Y(a)),(2053,Y(a+h)),(-5,Y(a+h))],gold)
        n=26
        for i in range(n):
            x=(i+.5)*2048/n
            p.line([(x-39+q*78,Y(64+18*math.sin(q*2*np.pi))) for q in np.linspace(0,1,16)],3,leaf)
            p.flower(x-19,Y(74),18,6,flower,gold,a0=i);p.flower(x+20,Y(54),12,5,lace,flower,a0=i*.7)
            p.leaf(x,Y(64),.9*s,20,9,leaf);p.leaf(x,Y(64),(np.pi-.6)*s,18,8,leaf)
        gota(p,Y(121),16*1.,gold,80,s)
    return p.done(name,.03,seed)
def odhni2(name,base='#c4f1d3',seed=9):
    """her real veil: pale mint chiffon, a thin pink and gold edge, embroidered roses set apart along it, tiny gold dots"""
    p=P(2048,1024,base);gold='#d9b25f';pink='#ef86b2';rose='#e2638f';leaf='#6bb383';lace='#f6e4c2';R=np.random.default_rng(seed)
    for j in range(13):
        for i in range(30):
            x,y=(i+.5*(j%2))*2048/30,215+j*52
            if y<830:p.dot(x,y,2.6,gold);p.dot(x,y-9,1.7,lace);p.dot(x,y+9,1.7,lace)
    for y0,s in((0,1),(1024,-1)):
        Y=lambda q:y0+s*q
        for a,h,c in((0,9,pink),(9,5,gold),(20,2.5,gold)):p.poly([(-5,Y(a)),(2053,Y(a)),(2053,Y(a+h)),(-5,Y(a+h))],c)
        for i in range(86):x=(i+.5)*2048/86;p.dot(x,Y(31),4.2,lace);p.dot(x,Y(31),2.0,gold)
        n=22
        for i in range(n):
            x=(i+.5)*2048/n;big=i%2==0;yy=78 if big else 70
            p.line([(x-34+q*68,Y(yy+22+9*math.sin(q*np.pi*2+i))) for q in np.linspace(0,1,14)],2.4,leaf)
            for a in(-.5,.6,2.5,3.6):p.leaf(x,Y(yy),a*s,30 if big else 22,10 if big else 7,leaf)
            if big:p.flower(x,Y(yy),23,7,pink,rose,a0=i);p.flower(x,Y(yy),14,6,'#f7b4cf',rose,a0=i+.4);p.dot(x,Y(yy),4,gold)
            else:p.flower(x,Y(yy),13,6,'#f9c9dc',gold,a0=i)
            for q in range(3):p.dot(x+(q-1)*15,Y(yy+50+6*(q==1)),2.6,gold)
    return p.done(name,.03,seed)
def chikan(name,base='#efe27a',white='#fffdf2',seed=4):
    """yellow organza with white leaf sprays"""
    p=P(2048,2048,base,True);r=np.random.default_rng(seed)
    def spray(x,y,s,a):
        for t in(-1,-.62,-.3,0,.3,.62,1):
            L=s*(1-.28*abs(t));an=a+t*1.15;pts=[(x+math.cos(an+.12*t*q)*L*q,y+math.sin(an+.12*t*q)*L*q) for q in np.linspace(0,1,10)];p.line(pts,s*.035,white)
            for q in np.linspace(.28,1,6):
                px,py=x+math.cos(an+.12*t*q)*L*q,y+math.sin(an+.12*t*q)*L*q
                for sd in(-1,1):p.leaf(px,py,an+sd*.75,s*.2,s*.09,white)
            p.leaf(x+math.cos(an+.12*t)*L,y+math.sin(an+.12*t)*L,an,s*.2,s*.09,white)
    n=5
    for j in range(n):
        for i in range(n): spray((i+.5*(j%2)+.25)*2048/n,(j+.62)*2048/n,150+r.random()*20,-np.pi/2+(r.random()-.5)*.5)
    for i in range(90): x,y=r.random(2)*2048;p.flower(x,y,11,5,white,mixc(base,'#ffffff',.4),a0=r.random()*3)
    return p.done(name,.02,seed)
def fern(name,base='#e3da8e',white='#fffef8',seed=6):
    """pale yellow organza with fine white embroidered fern sprays, as on the real saree"""
    p=P(2048,2048,base,True,k=1.5) if False else P(2048,2048,base,True);R=np.random.default_rng(seed)
    def spray(x,y,s,a):
        n=13;ln=330*s;ex,ey=math.cos(a),math.sin(a);cv=.20*(1 if R.random()<.5 else -1);Q=[(x+ex*ln*t-ey*cv*ln*t*t,y+ey*ln*t+ex*cv*ln*t*t) for t in np.linspace(0,1,24)];p.line(Q,4.6*s,white)
        for i in range(n):
            t=.10+.86*i/(n-1);k=min(23,int(t*23));bx,by=Q[k];d=math.atan2(Q[min(k+1,23)][1]-Q[max(k-1,0)][1],Q[min(k+1,23)][0]-Q[max(k-1,0)][0]);l=(118*(1-.66*t)+14)*s
            for g in(1,-1):
                aa=d+g*(.80-.22*t);p.line([(bx,by),(bx+math.cos(aa)*l,by+math.sin(aa)*l)],2.6*s,white)
                m=max(2,int(l/(19*s)))
                for j in range(m):
                    q=(j+.7)/m;px,py=bx+math.cos(aa)*l*q,by+math.sin(aa)*l*q;r=(24-11*q)*s
                    for h in(1,-1):p.leaf(px,py,aa+h*.75,r,7.5*s,white)
                p.leaf(bx+math.cos(aa)*l,by+math.sin(aa)*l,aa,22*s,8*s,white)
        p.leaf(Q[-1][0],Q[-1][1],d,40*s,12*s,white)
    k=0
    for j in range(4):
        for i in range(3):
            x=(i+.5+.5*(j%2))*2048/3;y=(j+.70)*2048/4;spray(x,y,.92,-math.pi/2+R.uniform(-.30,.30));spray(x+26,y+10,.52,-math.pi/2+(.85 if k%2 else -.85));k+=1
            for _ in range(7):p.dot(x+R.uniform(-300,300),y+R.uniform(-240,240),4.2,white)
    return p.done(name,.030,seed)
def brocade(name,base,gold,n=8,seed=2,small=True,mid='#b3262e'):
    p=P(1024,1024,base,True);s=1024/n
    for j in range(n):
        for i in range(n):
            x,y=(i+.5+.5*(j%2))*s,(j+.5)*s
            p.paisley(x,y+s*.08,s*.22,gold,0,1 if j%2 else -1);p.paisley(x,y+s*.1,s*.12,base,0,1 if j%2 else -1);p.dot(x,y+s*.12,s*.05,mid)
            if small:p.flower(x+s*.5,y,s*.09,5,gold,mid)
    return p.done(name,.03,seed)
def crinkle(name,base,dark=.18,n=60,seed=3,border=None,gold='#f3c65b'):
    """long fine crinkles along v"""
    p=P(1024,1024,base)
    if border:
        for y in(0,940):p.poly([(-5,y),(1029,y),(1029,y+84),(-5,y+84)],border)
        for y in(80,936,10,1006):p.poly([(-5,y),(1029,y),(1029,y+8),(-5,y+8)],gold)
        for y in(44,982):
            for i in range(16):p.flower((i+.5)*64,y,20,6,gold,base)
    r=np.random.default_rng(seed);x=np.arange(1024);l=sum(r.random()*np.cos(2*np.pi*(k*x/1024+r.random())) for k in r.integers(12,n,14));l=l/np.abs(l).max()
    return p.done(name,.02,seed,lambda a:a*(1+dark*l[None,:,None]))
def plain(name,base,weave=.05,seed=5): return P(512,512,base,True).done(name,weave,seed)
if __name__=='__main__':
    safa('safa_red','#bf0f33');bandhani('bandhani_red');crinkle('stole_pink','#f36fb4',.09,34);plain('navy','#1c2a63',.07);odhni('odhni_mint','#bdf0cf','#fbd3e4');lehenga('leh_mint','#a9e6c0','#f59cc8',motif='#f7d98a',accent='#fff6e0')
    chikan('saree_yellow');fern('saree_fern');brocade('sherwani','#f7ecd2','#d9a94a');lehenga('leh_red','#b5112f','#8c0d25')
    p=P(512,512,'#fbf4e4',True)
    for j in range(8):
        for i in range(8):p.flower((i+.5*(j%2)+.25)*64,(j+.5)*64,13,5,'#e6d3b0','#c98a5a')
    p.done('choli_cream',.03,7)
    p=P(1024,256,'#fff6df')
    for y,h,c in((0,16,'#e7b84c'),(240,16,'#e7b84c'),(26,5,'#e7b84c'),(225,5,'#e7b84c')):p.poly([(-5,y),(1029,y),(1029,y+h),(-5,y+h)],c)
    for i in range(8):p.flower((i+.5)*128,128,56,6,'#f0c04a','#fff6df');p.flower((i+1)*128,128,30,5,'#f6dc92','#e7b84c')
    p.done('lace_ivory',.03,9)
    import glob
    fs=sorted(glob.glob(D+'*.png'));W=430;s=Image.new('RGB',(W*4+24,W*2+8),'white')
    for i,f in enumerate(fs[:8]):s.paste(Image.open(f).resize((W,W)),((i%4)*(W+8),(i//4)*(W+8)))
    s.save(D+'../tx.jpg',quality=88);print([f.split('/')[-1] for f in fs])
