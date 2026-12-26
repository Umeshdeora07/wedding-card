# the reception: a stage with a flower ring, cloth, lamps, a golden sofa and the dinner table
from home import *
import home
from court import plant
def bouquet(D,c,R,cols,n=60,seed=1,size=.12,leafs=True,sq=(1,1,1),lf=.5):
    r=np.random.default_rng(seed);c=A(*c)
    for i in range(n):
        t=(i+.5)/n;e=np.arccos(1-2*t);a=i*2.39996;D.one(c+1.06*R*A(np.sin(e)*np.cos(a)*sq[0],np.sin(e)*np.sin(a)*sq[1],np.cos(e)*sq[2])*r.uniform(.86,1.05),size*r.uniform(.8,1.25),cols[r.integers(len(cols))])
    if leafs:
        P=[];N=[]
        for i in range(int(n*lf)):d=nrm(r.normal(size=3));P.append(c+d*R*1.02*A(*sq));N.append(d+r.normal(0,.4,3))
        me=home.LEAF();scatter('bq%d%d'%(seed,int(c[0]*100)),me,P,size*2.2,N,seed=seed)
def leaf():
    if 'leafp' in PROTO:return PROTO['leafp']
    t=np.linspace(0,1,6);w=np.sin(np.pi*t**.8)*.20;v=np.concatenate([np.stack([t-.0,-w,-.18*t*t],1),np.stack([t,0*w,.05-.18*t*t],1),np.stack([t,w,-.18*t*t],1)]);f=[(i+6*k,i+1+6*k,i+1+6*(k+1),i+6*(k+1)) for k in range(2) for i in range(5)];return proto('leafp',v,f,S('plantg','#3c8a3a',rough=.4,coat=.2,sss=.1,var=.2,nscale=6))
home.LEAF=leaf
def chandelier(x,y,z,s=1.):
    K.tube([(x,y,z+2.5),(x,y,z+.45*s)],.008,M('gold'),6);K.lathe([(0,.5),(.03,.48),(.05,.40),(.03,.34),(.09,.28),(.05,.2),(.02,.1),(.06,.02),(0,-.06)],(x,y,z),M('gold'),18,scale=s)
    for i in range(8):
        a=i*np.pi/4;t=np.linspace(0,1,12);P=np.stack([x+s*(.05+.40*t)*np.cos(a),y+s*(.05+.40*t)*np.sin(a),z+s*(.22-.16*np.sin(np.pi*t)+.06*t)],1);K.tube(P,.010*s,M('gold'),6);q=P[-1];K.lathe([(0,0),(.05,.01),(.055,.03),(0,.02)],q,M('gold'),12,scale=s);K.lathe([(.018,.02),(.018,.10),(0,.10)],q,M('silkw'),10,scale=s);K.lathe([(0,.10),(.022,.13),(.012,.17),(0,.19)],q,bl.mat('fl_c','#ffd890',emit='#ffcf7a',estr=6.),10,scale=s)
        for j in range(3):K.ball(P[4+3*j]-A(0,0,.05*s),.014*s,S('cryst','#fff4dc',rough=.05,coat=1.,emit='#ffe9c0',estr=.6),8,6)
def sofa(y=3.55,w=1.02):
    g,f=M('gold'),S('velvet','#a3122d',rough=.65,sss=.05,var=.04)
    z=.55;K.box(-w,w,y-.62,y,z+.22,z+.44,f,.06);K.box(-w-.04,w+.04,y-.66,y+.02,z+.14,z+.24,g,.025);n=40;x=np.linspace(-1,1,n);top=1.10+.26*np.cos(x*np.pi/2)**.8+.10*np.exp(-(x/.16)**2);P=[(-w,z+.4)]+[(w,z+.4)]+[(q*w,z+h-.0) for q,h in zip(x[::-1],top[::-1])];K.prism(P,y-.03,y+.08,f,'y',.03);K.tube([(q*w,y+.02,z+h) for q,h in zip(x,top)],.035,g,10);K.tube([(-w,y+.02,z+.3),(-w,y+.02,z+top[0])],.035,g,10);K.tube([(w,y+.02,z+.3),(w,y+.02,z+top[-1])],.035,g,10);K.ball((0,y-.01,z+top[n//2]+.06),.06,g)
    for i in range(7):
        for j in range(3):K.ball((-.75+.25*i+(.125 if j%2 else 0),y-.035,z+.58+.17*j),.014,g,8,6)
    for s in(-1,1):
        t=np.linspace(0,1.55*np.pi,24);K.tube([(s*(w+.02),y-.62-.0+.07*np.cos(q)*(1-q/9),z+.62+.08*np.sin(q)*(1-q/9)) for q in t][::-1]+[(s*(w+.02),y-.3,z+.70),(s*(w+.02),y,z+.78)],.032,g,10);K.tube([(s*(w+.02),y-.58,z+.22),(s*(w+.02),y-.60,z+.58)],.03,g,10);K.lathe([(.05,0),(.03,.04),(.045,.10),(.03,.15)],(s*w*.94,y-.58,z),g,12)
def food(D,x0,y0,z=.86):
    """dinner table: copper pots, sweets, plates"""
    cl=silk('silkw');K.box(x0-1.05,x0+1.05,y0-.40,y0+.40,z-.05,z,cl,.02);P=np.zeros((14,120,3));t=np.linspace(0,1,120)
    for j in range(14):P[j]=np.stack([x0-1.06+2.12*t,y0-.41-.03*np.sin(t*60)*(j/13),np.full(120,z-.01-.80*j/13)],1)
    K.grid(P,cl,name='tablecloth');scallop((x0-1.06,y0-.45,z),(x0+1.06,y0-.45,z),4,.22,silk('silkr'),h=.4);D.swags((x0-1.06,y0-.50,z),(x0+1.06,y0-.50,z),6,.10,.06,'yyoo',drop=.18)
    for i,(x,c) in enumerate(((-.70,'#d9841f'),(-.18,'#c2451c'),(.34,'#5e8d2c'))):
        K.lathe([(.10,0),(.12,.02),(.16,.05),(.185,.12),(.17,.19),(.19,.215),(.20,.215),(.19,.20),(.0,.17)],(x0+x,y0+.08,z),M('copper'),32);K.lathe([(0,.185),(.165,.185)],(x0+x,y0+.08,z),S('curry'+str(i),c,rough=.25,coat=.5,noise=1.,nscale=40,var=.3),28);K.lathe([(.196,.10),(.199,.12),(.196,.14)],(x0+x,y0+.08,z),M('brass'),32)
        for s in(-1,1):K.tube([(x0+x+s*.18,y0+.08,z+.14),(x0+x+s*.235,y0+.08,z+.16),(x0+x+s*.18,y0+.08,z+.19)],.012,M('brass'),8)
    k=0;lad=S('laddu','#f2a21e',rough=.75,noise=1.,nscale=70,var=.18);K.lathe([(0,.0),(.20,.0),(.22,.02),(0,.015)],(x0+.82,y0+.05,z),M('brass'),32)
    for lv,n in enumerate((7,4,1)):
        for i in range(n):
            a=i*2*np.pi/max(n-(lv==0),1);R=(0 if (lv==0 and i==6) or lv==2 else (.115,.068)[lv]);K.ball((x0+.82+R*np.cos(a),y0+.05+R*np.sin(a),z+.065+.082*lv),.054,lad,14,10)
    for i in range(6):K.lathe([(0,0),(.11,0),(.13,.012),(.12,.012),(0,.006)],(x0-.35,y0-.24,z+.012*i),S('plate','#f7f4ec',rough=.15,coat=.6),30)
    for x in(.05,.17,.29):K.lathe([(.03,0),(.035,.10),(.032,.10),(.028,.01),(0,.01)],(x0+x,y0-.24,z),M('copper'),18)
def build(mode='night'):
    D=Decor(hi=True,seed=3);use('recep');w=M('silkw');gold=M('gold')
    K.box(-9,9,-6,9,-.12,0,S('carpet','#8d1630',rough=.95,noise=.6,nscale=60,var=.10),.0);K.box(-2.9,2.9,2.0,6.2,0,.55,S('stagew','#f4e6cf',rough=.35,coat=.2),.03);[K.box(-1.35,1.35,2.0-.32*(3-i),2.02,0,.55*i/3,S('stagew','#f4e6cf',rough=.35,coat=.2),.02) for i in(1,2)]
    for z in(.50,):K.box(-2.93,2.93,1.96,2.02,z-.03,z+.06,gold,.01)
    D.swags((-2.85,1.93,.50),(-1.4,1.93,.50),3,.16,.085,'wwpp',drop=.0);D.swags((1.4,1.93,.50),(2.85,1.93,.50),3,.16,.085,'wwpp',drop=.0)
    # cloth behind
    yb=5.1;drape((-3.6,yb,5.4),(3.6,yb,5.4),4.9,S('ivoryc','#fff0d6',rough=.6,sss=.1),30,gather=0,amp=.07,n=360,m=12)
    for s in(-1,1):
        drape((s*3.5,yb-.35,5.3),(s*1.25,yb-.35,5.3),4.75,silk('silkr'),11,gather=.66,amp=.06,n=200);drape((s*3.5,yb-.50,5.3),(s*1.9,yb-.50,5.3),4.75,S('goldc','#e9a92f',rough=.45,sss=.1),9,gather=.60,amp=.05,n=170)
    scallop((-3.6,yb-.62,5.35),(3.6,yb-.62,5.35),5,.75,silk('silkr'),h=.8);D.swags((-3.6,yb-.72,5.3),(3.6,yb-.72,5.3),10,.35,.13,'wwppkk',drop=.75)
    # the flower ring and small lamps behind it
    D.curtain((-1.9,yb-.12,4.6),(1.9,yb-.12,4.6),.19,3.9,.17,.013);R=1.42;C=A(0,yb-.62,2.28);K.tube([C+R*A(np.cos(a),0,np.sin(a)) for a in np.linspace(0,2*np.pi,80)],.045,gold,10);r=np.random.default_rng(4)
    for i,a in enumerate(np.linspace(-.5*np.pi,1.5*np.pi,46,endpoint=False)):
        th=.17+.07*math.sin(3*a+.6)+.05*math.cos(5*a);bouquet(D,C+R*A(np.cos(a),0,np.sin(a))+A(0,-.03,0),th,'wwkkp' if i%3 else 'pprk',30,i,.15,lf=.26)
    for s in(-1,1):
        for z,rr in((.75,.34),(1.25,.27),(3.85,.30)):bouquet(D,(s*(2.35 if z<3 else 1.95),yb-.95,z),rr,'wkpr',56,int(40+s+z*10),.13)
        K.lathe([(.20,0),(.20,.04),(.10,.10),(.07,.2),(.09,.9),(.07,1.5),(.12,1.62),(.20,1.68),(.20,1.72),(0,1.72)],(s*2.42,2.75,.55),gold,28);bouquet(D,(s*2.42,2.75,2.62),.42,'wwkkppr',110,60+s,.135);D.drop((s*2.42-.25,2.6,2.4),.8,.075,'wwkk');D.drop((s*2.42+.25,2.6,2.4),.65,.075,'wwkk')
        for i,(x,y,h) in enumerate(((1.62,1.55,.34),(1.95,1.35,.24),(2.30,1.60,.30),(1.55,1.05,.18))):K.lathe([(.055,0),(.055,h),(0,h)],(s*x,y,0),S('candle','#fff3d9',rough=.5,sss=.4),18);K.lathe([(.075,0),(.09,.02),(.08,.03),(0,.03)],(s*x,y,0),gold,20);FL.append((s*x,y,h+.045,1.35))
    sofa(4.15,1.0);chandelier(-1.75,2.7,4.05,1.0);chandelier(1.75,2.7,4.05,1.0);chandelier(0,3.0,4.75,1.25)
    for x,yy,h in((-3.6,.6,1.),(3.6,.6,1.)):plant(x,yy,0,1.6,int(x*3),flowers='wk',D=D,h=.8)
    food(D,-1.42,-.55);r=np.random.default_rng(9)
    for i in range(140):D.one((r.uniform(-1.2,1.2),r.uniform(-1.6,1.2),.012),.045,'rpwk'[i%4],False)
    use('recep');K.flush();D.flush(lamp=4.)
    bl.world('#3a2350',.30);bl.area('key',(-2.2,-2.6,4.6),(0,3.2,1.4),1.6,330,'#ffe6c6');bl.area('fill',(3.2,-1.8,2.6),(0,3.5,1.6),2.0,110,'#ffd2c4');bl.area('up1',(-2.9,4.2,.7),(-1.8,5.2,4.5),.5,70,'#ff6aa8');bl.area('up2',(2.9,4.2,.7),(1.8,5.2,4.5),.5,70,'#ff6aa8');bl.area('back',(0,4.6,5.6),(0,3.4,1.2),1.4,120,'#ffdca0')
