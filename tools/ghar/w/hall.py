# the hall inside, the puja corner and the reception stage
from home import *
import home
def hall(D,mode='day'):
    use('hall');w,wt,m,dk,do=M('white'),S('wallw','#faf7f0',rough=.85,noise=.05,var=.01),M('marble'),M('brownd'),M('door');X0,X1,YB,H=-2.75,2.75,4.7,4.3
    K.box(X0-.2,X1+.2,-1.5,YB+.2,-.12,0,m,.0);K.box(X0-.2,X0,-1.5,YB,0,H,wt,.0);K.box(X1,X1+.2,-1.5,YB,0,H,wt,.0)
    bl_=S('lineb','#8a6a4c',rough=.3)
    for a,b,c,d in((X0+.34,X1-.34,YB-.37,YB-.34),(X0+.34,X0+.37,-1.4,YB-.34),(X1-.37,X1-.34,-1.4,YB-.34)):K.box(a,b,c,d,.0,.0012,bl_,.0)
    # back wall with a doorway on the right (x .98..1.80)
    dx0,dx1,dz=1.00,1.84,2.16;K.box(X0,dx0,YB,YB+.2,0,H,wt,.0);K.box(dx1,X1,YB,YB+.2,0,H,wt,.0);K.box(dx0,dx1,YB,YB+.2,dz,H,wt,.0)
    for a,b,c,d in((dx0-.09,dx0+.01,0,dz+.09),(dx1-.01,dx1+.09,0,dz+.09),(dx0-.09,dx1+.09,dz,dz+.09)):K.box(a,b,YB-.05,YB+.12,c,d,dk,.012)
    # the puja room behind the doorway, white tiles
    K.box(dx0-.3,dx1+.9,YB+.2,YB+2.2,-.1,-.001,m,.0);K.box(dx0-.3,dx1+.9,YB+2.0,YB+2.1,0,3,M('tilew'),.0);K.box(dx0-.35,dx0-.25,YB+.2,YB+2.1,0,3,M('tilew'),.0);K.box(dx1+.8,dx1+.9,YB+.2,YB+2.1,0,3,M('tilew'),.0);K.box(dx0-.3,dx1+.9,YB+.2,YB+2.1,2.9,3,w,.0);K.box(1.25,dx1+.8,YB+1.45,YB+2.0,0,.86,w,.01);K.box(1.22,dx1+.8,YB+1.42,YB+2.0,.86,.90,M('marblep'),.008)
    K.box(1.34,1.62,YB+1.90,YB+1.94,.90,1.32,M('gold'),.01);K.quad([(1.365,YB+1.895,.925),(1.595,YB+1.895,.925),(1.595,YB+1.895,1.295),(1.365,YB+1.895,1.295)],bl.mat('pic','#ffffff',rough=.4,tex=HX+'ganesh.png'));diya(1.42,YB+1.55,.90,1.2);diya(1.62,YB+1.56,.90,1.2)
    for x in(X0,X1):K.box(x-.012,x+.012,-1.5,YB,0,.10,S('skirt','#cbbda3',rough=.3),.004)
    K.box(X0,dx0-.09,YB-.012,YB+.01,0,.10,S('skirt','#cbbda3',rough=.3),.004);K.box(dx1+.09,X1,YB-.012,YB+.01,0,.10,S('skirt','#cbbda3',rough=.3),.004)
    # brown double door on the left
    door2(-2.55,-1.42,.0,2.30,YB-.02)
    # the long shelf in its brown frame
    z0,z1=2.78,3.28;K.box(X0+.06,X1-.7,YB-.03,YB+.02,z0-.07,z1+.07,M('door'),.012);K.box(X0+.13,X1-.77,YB-.035,YB-.028,z0,z1,S('shelfin','#2a1a14',rough=.8),.0)
    for x in(-1.55,-.45,.65):K.box(x-.025,x+.025,YB-.05,YB+.0,z0,z1,M('door'),.006)
    r=np.random.default_rng(3);jar=[M('brass'),M('copper'),S('jarg','#3d9a5b',rough=.12,coat=.6),S('jarb','#3b78b8',rough=.12,coat=.6),M('silkw'),M('brass')]
    for i,x in enumerate(np.linspace(-2.45,1.8,17)):
        if min(abs(x-q) for q in(-1.55,-.45,.65))<.08:continue
        k=r.integers(3);p=[[(.0,0),(.06,0),(.075,.10),(.06,.2),(.03,.24),(.03,.29),(.04,.30),(0,.30)],[(0,0),(.05,0),(.03,.03),(.03,.05),(.07,.10),(.085,.17),(.06,.24),(.045,.26),(.055,.28),(0,.28)],[(0,0),(.055,0),(.055,.18),(.04,.21),(.04,.25),(0,.25)]][k];K.lathe(p,(x,YB-.10,z0+.005),jar[r.integers(6)],16,scale=1.1)
    K.box(X0+.06,X1-.7,YB-.22,YB,z0-.05,z0,M('door'),.01)
    # niche mandir: tiles around, carved arch, marble shelf, small shelves below
    cx=-.42;K.box(cx-.50,cx+.50,YB-.018,YB+.01,1.12,2.32,M('tilew'),.006);t=np.linspace(0,np.pi,40);sc=[(cx-.335*np.cos(q)*(1),1.86+.30*np.sin(q)+.022*abs(np.sin(q*4.5))) for q in t];K.prism([(cx-.335,1.14)]+[(cx+.335,1.14)]+sc[::-1],YB-.024,YB-.010,S('nichein','#ffe2b4',rough=.7,emit='#ffcf90',estr=.32),'y')
    K.prism([(cx-.40,1.13),(cx-.315,1.13)]+[(cx-(.315)*np.cos(q),1.83+.29*np.sin(q)+.03*abs(np.sin(q*4.5))) for q in t]+[(cx+.315,1.13),(cx+.40,1.13),(cx+.40,2.26),(cx-.40,2.26)],YB-.06,YB-.018,S('carve','#e0b57c',rough=.5,noise=.2,nscale=24),'y',.008)
    K.box(cx-.52,cx+.52,YB-.26,YB,1.06,1.12,M('marblep'),.015);K.box(cx-.185,cx+.185,YB-.075,YB-.05,1.15,1.59,M('gold'),.012);K.quad([(cx-.162,YB-.080,1.172),(cx+.162,YB-.080,1.172),(cx+.162,YB-.080,1.568),(cx-.162,YB-.080,1.568)],bl.mat('pic','#ffffff',rough=.4,tex=HX+'ganesh.png'),uv=((.11,.02),(.89,.02),(.89,.98),(.11,.98)))
    for s in(-1,1):diya(cx+s*.24,YB-.17,1.12,1.15);K.tube([(cx+s*.40,YB-.05,2.2),(cx+s*.40,YB-.08,1.95)],.004,M('brass'),5);K.lathe([(.0,.0),(.055,-.0),(.045,.03),(.03,.08),(.012,.10),(0,.11)],(cx+s*.40,YB-.09,1.84),M('brass'),16)
    for z in(.46,.76):K.box(cx-.30,cx+.30,YB-.014,YB+.0,z,z+.26,S('shelfin2','#cfc2ab',rough=.8),.0);K.box(cx-.32,cx+.32,YB-.10,YB,z-.03,z,M('marblep'),.006);K.lathe([(0,0),(.05,0),(.07,.05),(.055,.12),(.03,.14),(.04,.16),(0,.16)],(cx-.12,YB-.06,z),M('brass'),16);K.lathe([(0,0),(.05,0),(.055,.13),(.04,.15),(0,.15)],(cx+.12,YB-.06,z),M('copper'),16)
    # ceiling with the skylight and its green louvres
    sk=(-1.5,1.3,1.6,3.9);K.box(X0,X1,-1.5,sk[2],H,H+.15,w,.0);K.box(X0,X1,sk[3],YB+.2,H,H+.15,w,.0);K.box(X0,sk[0],sk[2],sk[3],H,H+.15,w,.0);K.box(sk[1],X1,sk[2],sk[3],H,H+.15,w,.0)
    for a,b,c,d in((sk[0]-.05,sk[0],sk[2],sk[3]),(sk[1],sk[1]+.05,sk[2],sk[3]),(sk[0],sk[1],sk[2]-.05,sk[2]),(sk[0],sk[1],sk[3],sk[3]+.05)):K.box(a,b,c,d,H,H+.75,w,.0)
    for i in range(9):x=sk[0]+(sk[1]-sk[0])*(i+.5)/9;K.box(x-.10,x+.10,sk[2],sk[3],H+.70,H+.715,S('louv','#8fd07a',rough=.4,emit='#a6e88c',estr=.9),.0,rot=0)
    # white cabinet on the right wall with flowers on top
    K.box(X1-.62,X1,2.6,4.1,0,2.0,w,.012);K.box(X1-.64,X1-.61,2.63,3.34,.12,1.35,S('cabd','#f1eee6',rough=.35,coat=.2),.01);K.box(X1-.64,X1-.61,3.36,4.07,.12,1.35,S('cabd','#f1eee6',rough=.35,coat=.2),.01);K.box(X1-.65,X1,2.58,4.12,1.38,1.43,M('door'),.008);K.box(X1-.65,X1,2.58,4.12,2.0,2.06,M('door'),.008)
def dresshall(D):
    use('hdeco');YB=4.7;y=YB-.14
    # cloth from the middle of the ceiling to the walls
    for i,(x0,x1,c) in enumerate(((-2.7,-1.35,'silky'),(-1.35,0,'silkp'),(0,1.35,'silky'),(1.35,2.7,'silkp'))):
        P=np.zeros((26,24,3));u=np.linspace(0,1,24);v=np.linspace(0,1,26)
        for j,s in enumerate(v):P[j]=np.stack([x0+(x1-x0)*u+(-.1-(x0+(x1-x0)*u))*(.0+.0*s),np.full(24,YB-.05-4.6*s),4.22-.42*np.sin(np.pi*s)-.05*np.sin(u*7*np.pi)*np.sin(np.pi*s)-.04*np.cos(u*2*np.pi)],1)
        K.grid(P,silk(c),name='canopy')
    # flowers: door, long shelf, niche, hanging balls
    P=np.array([(x,y,2.42) for x in np.linspace(-2.66,-1.31,34)]);D.string(P,.115,'oooyyy',fat=2);D.leaves(P-[0,.02,.03],.085,.24);D.swags((-2.6,y-.05,2.40),(-1.37,y-.05,2.40),3,.22,.09,'yyoo',drop=.36)
    for x,l in((-2.66,1.9),(-2.55,1.3),(-1.31,1.9),(-1.42,1.3)):D.drop((x,y,2.36),l,.09,'ooyy')
    D.swags((-2.65,YB-.27,3.38),(2.0,YB-.27,3.38),6,.30,.11,'oooyyy',drop=.6)
    cx=-.42;D.string([(cx+.56*np.cos(a),y+.04,1.86+.52*np.sin(a)) for a in np.linspace(0,np.pi,50)],.10,'yyoo')
    for s in(-1,1):D.drop((cx+s*.56,y+.04,1.86),.92,.10,'yyoo')
    # finished strings around the doorway (she is hanging the last one)
    for x in(1.88,):D.drop((x,y+.02,2.24),1.75,.095,'ooyy')
    D.string([(x,y,2.27) for x in np.linspace(.90,1.94,30)],.11,'oooyyy',fat=2);D.leaves([(x,y-.02,2.24) for x in np.linspace(.92,1.92,30)],.085,.22);D.swags((.94,y-.04,2.24),(1.9,y-.04,2.24),3,.17,.085,'wwyy',drop=.22)
    for x,yy,z,c in((-1.9,2.9,3.25,'oy'),(-.75,2.2,3.45,'pw'),(1.95,2.5,3.3,'yo'),(.9,1.9,3.5,'wy')):
        K.tube([(x,yy,4.1),(x,yy,z)],.006,M('gold'),5);D.ball((x,yy,z),.17,.105,c);D.drop((x,yy,z-.18),.42,.07,c)
    # on the floor: water bowl with flowers and lamps, baskets full of marigolds, loose flowers
    bx,by=-1.35,2.35;K.lathe([(.0,.02),(.30,.02),(.40,.06),(.47,.15),(.50,.17),(.50,.19),(.45,.17),(.38,.13),(.0,.13)],(bx,by,0),M('brass'),40);K.lathe([(0,.155),(.445,.155)],(bx,by,0),S('water','#6fb9c4',rough=.03,coat=1.),40)
    r=np.random.default_rng(2)
    for i in range(46):
        a=i*2.39996;q=.42*((i+.5)/46)**.5
        if q<.12 or .22<q<.27:continue
        D.one((bx+q*np.cos(a),by+q*np.sin(a),.18),.085,'oywp'[i%4])
    for i in range(5):a=i*2*np.pi/5;diya(bx+.24*np.cos(a),by+.24*np.sin(a),.155,1.0)
    diya(bx,by,.155,1.3)
    for cx,cy,R,c in((1.45,3.35,.27,'oyo'),(1.98,2.75,.23,'yyw')):
        K.lathe([(0,0),(R*.72,0),(R*.86,.10),(R*1.0,.22),(R*1.05,.235),(R*.98,.24),(R*.9,.20),(0,.18)],(cx,cy,0),S('cane','#c98f4f',rough=.7,noise=1.,nscale=38,var=.15),30)
        for i in range(90):a=i*2.39996;q=R*.95*((i+.5)/90)**.5;D.one((cx+q*np.cos(a),cy+q*np.sin(a),.24+.12*(1-(q/R)**2)+r.uniform(-.01,.02)),.095,c[i%3])
    for i in range(34):D.one((r.uniform(-.3,2.2),r.uniform(1.6,3.9),.03),.07,'oyo'[i%3])
    K.quad([(-.75,.95,.004),(.75,.95,.004),(.75,2.45,.004),(-.75,2.45,.004)],decal('rangoli1',HX+'rangoli1.png',rough=.9),name='rangoli3')
def lighthall():
    bl.world('#fff6e8',.60);bl.area('sky',(-.1,2.75,5.0),(-.1,2.9,0),2.0,300,'#fffaf0',spread=2.2);bl.area('door',(-.4,-2.2,2.6),(.2,4,1.4),2.4,190,'#fff1dc');bl.area('puja',(1.6,6.0,2.7),(1.6,6.2,0),.5,28,'#ffe0b0')
    bl.area('warm',(-2.2,1.5,3.2),(-.6,4.7,1.8),.8,34,'#ffd096')
def frame(cx,y,z,w,h,pic,veil=True,uv=None,tilt=0.):
    """a framed picture under a red cloth with gold edge"""
    g=M('gold');K.box(cx-w/2,cx+w/2,y-.03,y,z,z+h,g,.014);K.quad([(cx-w/2+.035,y-.034,z+.035),(cx+w/2-.035,y-.034,z+.035),(cx+w/2-.035,y-.034,z+h-.035),(cx-w/2+.035,y-.034,z+h-.035)],pic,uv=uv or((0,0),(1,0),(1,1),(0,1)))
    if veil:
        n=64;t=np.linspace(0,1,n);out=[]
        per=[(cx-w/2-.05,z+.10)]+[(cx-w/2-.045,z+h*.6),(cx-w/2-.02,z+h+.015),(cx,z+h+.035),(cx+w/2+.02,z+h+.015),(cx+w/2+.045,z+h*.6),(cx+w/2+.05,z+.10)];per=A(*per);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(per,axis=0),axis=1))];q=np.stack([np.interp(t*d[-1],d,per[:,k]) for k in(0,1)],1);c=A(cx,z+h*.45)
        P=np.zeros((9,n,3))
        for j in range(9):
            s=j/8;wd=.085;ins=nrm(c-q)*wd*s;P[j]=np.stack([q[:,0]+ins[:,0],np.full(n,y-.045-.018*np.sin(np.pi*s)-.010*np.sin(t*60+s*2)),q[:,1]+ins[:,1]+.006*np.sin(t*48)],1)
        K.grid(P,S('chunri','#b80f24',rough=.45,sss=.05),name='chunri');K.tube(np.stack([P[8][:,0],P[8][:,1]-.004,P[8][:,2]],1),.008,g,6)
        D_=home.DD
        for a in range(3,n-3,4):K.ball((*(P[4][a]-[0,.010,0]),),.0085,g,8,6)
def samai(x,y,z=0,s=1.,h=1.15):
    """tall brass lamp with five flames"""
    K.lathe([(.17,0),(.17,.02),(.12,.05),(.05,.09),(.03,.16),(.045,.20),(.028,.25),(.024,h*.45),(.045,h*.48),(.024,h*.52),(.022,h*.80),(.05,h*.84),(.03,h*.87),(.03,h*.90),(.14,h*.93),(.155,h*.965),(.14,h*.955),(0,h*.935)],(x,y,z),M('brass'),32,scale=s);K.lathe([(.03,h*.93),(.025,h*1.0),(.04,h*1.03),(.02,h*1.07),(0,h*1.13)],(x,y,z),M('brass'),20,scale=s)
    for i in range(5):a=-np.pi/2+i*2*np.pi/5;FL.append((x+.125*s*np.cos(a),y+.125*s*np.sin(a),z+h*.985*s,1.1*s))
def puja(D,mode='day'):
    use('puja');home.DD=D;w,t,mp,m=M('white'),M('tilew'),M('marblep'),M('marble');YW=1.25
    K.box(-3,3,YW,YW+.2,0,5.2,t,.0);K.box(-3,3,-5,YW,-.12,0,m,.0);K.box(-3,3,YW-.02,YW,2.92,3.02,S('band','#4c5a63',rough=.3),.004);K.box(-3.1,-2.2,-5,YW,0,5.2,S('wallw','#faf7f0',rough=.85,noise=.05,var=.01),.0);K.box(2.2,3.1,-5,YW,0,5.2,S('wallw','#faf7f0',rough=.85,noise=.05,var=.01),.0)
    K.box(-1.30,1.30,.52,YW,0,.80,w,.012);K.box(-1.36,1.36,.47,YW,.80,.86,mp,.015);K.box(-1.0,1.0,.86,YW,1.86,1.92,mp,.012)
    # cloth in front of the shelf
    scallop((-1.34,.462,.80),(1.34,.462,.80),4,.26,silk('silkr'),h=.5);D.swags((-1.34,.40,.80),(1.34,.40,.80),8,.13,.075,'yyoo',drop=.30)
    pic=bl.mat('pic','#ffffff',rough=.4,tex=HX+'ganesh.png');devi=bl.mat('devi','#ffffff',rough=.4,tex=HX+'devi.png') if os.path.exists(HX+'devi.png') else pic
    frame(-.44,1.12,.86,.62,.80,devi);frame(.44,1.12,.86,.62,.80,bl.mat('lotusp','#ffffff',rough=.4,tex=HX+'om.png') if os.path.exists(HX+'om.png') else pic)
    frame(0,1.17,1.92,.98,.86,pic,uv=((.0,.03),(1,.03),(1,.97),(.0,.97)))
    # small wooden throne with red cloth
    wd=S('woodt','#8a5a34',rough=.6,var=.12,nscale=12);K.box(-.27,.27,.66,1.0,.90,.94,wd,.008);[K.box(x-.02,x+.02,yy-.02,yy+.02,.86,.92,wd,.004) for x in(-.24,.24) for yy in(.69,.97)];K.box(-.29,.29,.64,.67,.93,.985,wd,.008);K.box(-.24,.24,.67,.98,.94,.952,M('red'),.004)
    for x,s in((-.13,.9),(.0,1.1),(.13,.9)):K.lathe([(0,0),(.055,0),(.062,.03),(.045,.10),(.032,.135),(.034,.155),(.022,.185),(0,.20)],(x,.86,.95),M('chunri') if False else S('chunri','#b80f24',rough=.45,sss=.05),18,scale=s);K.lathe([(.030,.13),(.040,.14),(.030,.15)],(x,.86,.95),M('gold'),18,scale=s);K.lathe([(.022,.18),(.028,.19),(.012,.215),(0,.23)],(x,.86,.95),M('gold'),14,scale=s)
    K.ball((.215,.80,1.0),.052,M('bark'),16,12,(1,1,1.2))
    # brass things on the shelf
    for x,yy,s in((-.62,.60,1.35),(-.36,.55,1.2),(.36,.55,1.2),(.62,.60,1.35)):K.lathe([(.05,0),(.05,.008),(.018,.02),(.014,.05),(.02,.06),(.048,.075),(.055,.092),(.046,.088),(0,.08)],(x,yy,.86),M('brass'),20,scale=s);FL.append((x,yy,.86+.118*s,s))
    K.lathe([(.0,.0),(.052,.0),(.046,.03),(.034,.06),(.018,.075),(.010,.085),(.010,.13),(.016,.14),(.0,.155)],(.88,.62,.86),M('brass'),20,scale=1.25);pot(-1.02,.80,.86,.62);pot(1.10,.86,.86,.62)
    K.lathe([(0,0),(.03,0),(.02,.02),(.012,.05),(.02,.06),(0,.065)],(-.86,.60,.86),M('brass'),14,scale=1.1);[K.tube([(-.86+.006*i,.60,.92),(-.86+.03*i,.60,1.16)],.0025,S('agar','#5b3a2a',rough=.9),5) for i in(-1,0,1)]
    # the holy book on its wooden stand, on a low table with a cloth
    K.box(-.36,.36,-.42,.06,0,.34,silk('silkr'),.03);K.box(-.40,.40,-.46,.10,.33,.37,M('gold'),.012);bw=S('rehal','#6b3a1e',rough=.45,coat=.2,var=.1,nscale=14)
    for s in(-1,1):
        K.prism([(-.02*s,.37),(.02*s,.37),(.17*s+.012,.50),(.17*s-.012,.515)],-.32,-.02,bw,'y',.004);P=np.zeros((2,12,3));q=np.linspace(0,1,12)
        for j in(0,1):P[j]=np.stack([s*(.004+.185*q),np.full(12,-.33+.30*j),.452+.075*q+.028*np.sin(np.pi*q)**.8*1.0],1)
        K.grid(P,S('paper','#fff6dd',rough=.8),name='page',solid=.018)
        for i in range(9):K.box(min(s*.03,s*.165),max(s*.03,s*.165),-.300+.030*i,-.2935+.030*i,.4995+.0,.5005,S('ink','#8a3a2a',rough=.9),.0) if False else None
    # flowers: strings behind the pictures like a curtain, bows above, loose flowers
    for i,x in enumerate(np.linspace(-1.72,1.72,19)):
        if abs(x)<.56:continue
        D.drop((x,YW-.06,2.86),(1.05 if abs(x)<1.36 else 2.15)+.18*math.sin(i*1.7),.085,('ooyy','yyoo','wwyy')[i%3])
    D.swags((-1.8,YW-.10,2.95),(1.8,YW-.10,2.95),6,.26,.10,'oooyyy',drop=.42);D.string([(.62*np.cos(a),1.06,2.33+.56*np.sin(a)) for a in np.linspace(-.12,np.pi+.12,60)],.09,'ooyy');r=np.random.default_rng(5)
    for s in(-1,1):D.string(sag((s*.13,1.02,1.60),(s*.75,1.02,1.60),.16,24),.06,'wwoo');samai(s*1.50,.35,0,1.,1.12);plant(s*1.95,.65,0,1.0,int(3+s),flowers='yo',D=D,h=.5) if 'plant' in globals() else None
    for i in range(40):a=r.uniform(-1.2,1.2);D.one((a,r.uniform(.50,.62),.875),.045,'oyrw'[i%4])
    K.quad([(-.95,-1.75,.003),(.95,-1.75,.003),(.95,-.50+.65,.003),(-.95,-.50+.65,.003)],decal('rangoli1',HX+'rangoli1.png',rough=.9),name='rangoli4')
    for s in(-1,1):K.box(s*.72-.36,s*.72+.36,-.42,.30,0,.035,silk('silky' if s<0 else 'silkp'),.02)
    for i in range(9):a=np.pi+np.pi*(i+.5)/9*1.0;diya(1.12*np.cos(a),-.80+1.12*np.sin(a)*.95,.003,1.25)
def lightpuja():
    bl.world('#ffe9cc',.36);bl.area('key',(-1.7,-3.0,3.2),(0,.8,1.2),1.5,100,'#fff0d8');bl.area('fill',(2.2,-2.6,2.4),(0,.8,1.2),1.6,60,'#ffdcae');bl.area('top',(0,.0,3.7),(0,.6,1.0),1.2,30,'#ffd59a');bl.area('lamps',(0,.15,1.25),(0,1.2,1.35),.8,16,'#ffb35c')
def build(mode='hall'):
    D=Decor(hi=True)
    if mode=='hall':hall(D);dresshall(D);lighthall()
    if mode=='puja':puja(D);lightpuja()
    use('hall' if mode=='hall' else 'puja');K.flush();D.flush(lamp=2.)
from court import plant
