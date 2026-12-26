# the passage behind the gate and the open yard with the balconies and the two stairs; day or night
from home import *
import home
from street import mixh
PX0,PX1=-2.55,3.3        # passage walls
CX0,CX1=-4.3,4.7         # yard walls
Y0,Y1=7.4,18.0           # yard from, to
def passage(D,mode='day'):
    use('passage');w=M('white');K.box(PX0-.2,PX0,.45,Y0,0,4.35,w,.0);K.box(PX1,PX1+.2,.45,Y0,0,4.35,w,.0);K.box(PX0-.2,PX1+.2,.45,Y0,4.30,4.42,w,.0);K.box(PX0-.1,PX1+.1,.2,Y0-.02,-.12,.0,M('granite'),.0);K.box(PX0,PX1,.44,.47,GH,4.35,w,.0)
    for y in(2.6,4.9,7.25):K.box(PX0,PX1,y-.10,y+.10,4.05,4.32,M('iron'),.012)
    for x in(PX0+.32,PX1-.32):K.box(x-.30,x+.30,6.95,7.42,0,4.35,w,.015)
    for y,x0,x1 in((3.75,PX1-.03,PX1+.02),):K.box(x0,x1,y-.45,y+.45,0,2.1,M('door'),.01)
    # bulbs and flowers under the ceiling
    for y in(1.6,3.75,6.1):lampglass(.35,y,4.30,.17)
    use('deco')
    for y in(2.6,4.9):D.swags((PX0+.1,y-.12,4.02),(PX1-.1,y-.12,4.02),4,.34,.11,'oooyyy',drop=.35)
    for x in(PX0+.04,PX1-.04):D.swags((x,.8,3.6),(x,6.8,3.6),5,.42,.11,'yyyooo',drop=.7)
    P=np.array([(x,7.10,4.0) for x in np.linspace(PX0+.62,PX1-.62,50)]);D.string(P,.13,'oooyyy',fat=2);D.leaves(P-[0,.04,.05],.09,.26);D.swags((PX0+.62,7.06,3.96),(PX1-.62,7.06,3.96),5,.26,.10,'yyoo',drop=.4)
    for s,x in((1,PX0+.62),(-1,PX1-.62)):
        for i,l in enumerate((2.6,2.0,1.35)):D.drop((x+s*.13*i,7.05,3.95),l,.10,'ooyy' if i%2 else 'yyoo')
    for y in np.linspace(.9,6.6,6):
        for x in(PX0+.28,PX1-.28):diya(x,y,.0,1.4)
def balcony(x0,x1,y,z,n,frame,rail_,axis='y',nb=None,d=1):
    """balcony front: arches below, white turned balusters above"""
    archrow(x0,x1,z,z+1.0,y,n,frame,M('cream2'),axis);L=x1-x0;nb=nb or int(L/.21)
    if axis=='y':K.box(x0,x1,y-.05,y+.16,z+.98,z+1.06,rail_,.012);balusters((x0+.05,y+.05,z+1.06),(x1-.05,y+.05,z+1.06),nb,M('white'),.66);K.box(x0,x1,y-.06,y+.17,z+1.72,z+1.82,rail_,.015);K.box(x0,x1,y-.06,y+.12,z-.05,z+.05,frame,.012)
    else:K.box(y-.05,y+.16,x0,x1,z+.98,z+1.06,rail_,.012);balusters((y+.05,x0+.05,z+1.06),(y+.05,x1-.05,z+1.06),nb,M('white'),.66);K.box(y-.06,y+.17,x0,x1,z+1.72,z+1.82,rail_,.015);K.box(y-.02,y+.16,x0,x1,z-.05,z+.05,frame,.012)
WINS=[(-2.75,.15,3.57,6.95),(1.05,2.35,4.45,6.95)];WINY=19.05        # the two windows upstairs, for small repairs in pack.py
def winpath(x0,x1,z0,z1,r=.42):return [(x0,z0),(x0,z1-r),(x0+.55*r,z1-.12*r),(x0+.95*r,z1),(x1-.95*r,z1),(x1-.55*r,z1-.12*r),(x1,z1-r),(x1,z0)]
def archwin(x0,x1,z0,z1,y,parts,frame,axis='y',rise=.42,pane=None):
    """window with cut corners at the top, yellow frame and dark mesh"""
    P=[(x0,z0),(x1,z0),(x1,z1-rise),(x1-rise*.55,z1-rise*.12),(x1-rise*.95,z1),(x0+rise*.95,z1),(x0+rise*.55,z1-rise*.12),(x0,z1-rise)];K.prism(P,y-.02,y+.03,pane or M('mesh'),axis);c=A((x0+x1)/2,(z0+z1)/2)
    for i in range(len(P)):
        a,b=A(*P[i]),A(*P[(i+1)%len(P)]);t=nrm(b-a);n=A(-t[1],t[0])*.05;K.prism([a+n-t*.03,a-n-t*.03,b-n+t*.03,b+n+t*.03],y-.08,y+.03,frame,axis,.01)
    zt=z1-rise-.05;K.box(x0,x1,y-.07,y+.02,zt-.035,zt+.035,frame,.008)
    for q in parts:K.box(x0+(x1-x0)*q-.04,x0+(x1-x0)*q+.04,y-.07,y+.02,z0,z1-.04,frame,.008)
def yard(D,mode='day'):
    use('yard');night=mode!='day';c,c2,w,pk,pl=M('cream'),M('cream2'),M('white'),M('pink'),M('plum')
    K.box(CX0-.2,CX1+.2,Y0-.05,13.2,-.12,.0,M('cement'),.0);K.box(CX0-.2,CX1+.2,13.2,Y1+3.5,-.12,.002,M('stones'),.0)
    # ----------------------------- the back house: porch, balcony, boards, tiles, upper balustrade
    bx1=3.12;zb=3.55
    K.box(CX0,CX0+.42,Y1,Y1+.5,0,zb,w,.02);K.box(1.35,bx1,Y1,Y1+.4,0,zb,w,.02);K.box(CX0,bx1,Y1,Y1+.5,2.95,zb,w,.02);K.box(CX0,1.4,Y1+.05,Y1+.35,2.72,2.97,c2,.02);K.box(CX0,1.4,Y1+3.2,Y1+3.4,0,3.3,S('porch','#f3d9a8',rough=.8,var=.03),.0);K.box(CX0-.2,CX0+.0,Y1,Y1+3.4,0,zb,w,.0);K.box(1.35,1.5,Y1,Y1+3.4,0,zb,w,.0);K.box(CX0,1.5,Y1,Y1+3.4,3.2,3.3,w,.0)
    K.box(1.95,2.72,Y1-.03,Y1+.02,.0,2.05,S('greyd','#7d9aa3',rough=.5),.012);K.box(1.88,1.95,Y1-.05,Y1+.02,0,2.12,w,.01);K.box(2.72,2.79,Y1-.05,Y1+.02,0,2.12,w,.01);K.box(1.88,2.79,Y1-.05,Y1+.02,2.05,2.12,w,.01)
    yb=Y1-.55;K.box(CX0,bx1,yb,Y1+1.6,zb-.10,zb,w,.012);balcony(CX0,bx1,yb,zb,14,pk,pk)
    for x in(-3.4,-1.7,0,1.7):K.lathe([(.10,0),(.10,-.02),(.06,-.035),(0,-.04)],(x,yb+.3,zb-.10),M('glow'),16)
    yw=Y1+1.15;K.box(CX0,CX1+.4,yw,yw+.3,zb,7.55,M('board'),.0);yl=S('yel','#f3d687',rough=.55)
    archwin(-2.75,.15,zb+.02,6.95,yw-.02,(.22,.5,.78),yl);K.box(-2.05,-.55,yw-.05,yw,zb+.05,6.2,c2,.02);archwin(1.05,2.35,zb+.9,6.95,yw-.02,(.5,),yl);K.box(1.15,2.25,yw-.045,yw,zb+.95,6.3,S('curt','#f6e3bd',rough=.8),.02)
    yt=Y1-.75;K.box(CX0,CX1+.4,yt,yw+.3,7.50,7.60,w,.012)
    for x in(-3.2,-1.2,.8,2.8):K.lathe([(.13,0),(.13,-.03),(.08,-.05),(0,-.055)],(x,yt+.8,7.5),M('glow'),18)
    K.add([(CX0,yt-.38,7.42),(CX1+.4,yt-.38,7.42),(CX1+.4,yt+.05,8.0),(CX0,yt+.05,8.0),(CX0,yt-.38,7.36),(CX1+.4,yt-.38,7.36),(CX1+.4,yt+.05,7.5),(CX0,yt+.05,7.5)],[(0,1,2,3),(4,5,1,0),(7,6,5,4)],M('redtile'));K.box(CX0,CX1+.4,yt-.02,yt+.12,7.98,8.65,c2,.01);K.box(CX0,CX1+.4,yt-.06,yt+.16,8.62,8.72,pk,.012);balusters((CX0+.05,yt+.05,8.72),(CX1+.3,yt+.05,8.72),42,w,.62);K.box(CX0,CX1+.4,yt-.07,yt+.17,9.34,9.45,pk,.015)
    # ----------------------------- right: whitewashed wall and the marble stairs to the balcony
    K.box(CX1,CX1+.3,8.0,Y1+1.4,0,9.3,M('brick'),.0);K.box(CX1-.05,CX1+.3,Y0-.05,10.4,0,8.4,c2,.0);sx=3.25;n=18;ys=12.35;dy=(Y1-.58-ys)/n;dz=(zb)/n
    for i in range(n):
        y=ys+i*dy;z=(i+1)*dz;K.box(sx,CX1,y,Y1+.3,z-dz,z-.035,M('marblep') if i<0 else S('riser','#d9c3a1',rough=.4,var=.05),.0);K.box(sx-.04,CX1,y-.035,y+dy+.02,z-.038,z,M('marblep'),.008)
    K.prism([(ys-.0,0),(Y1-.55,0),(Y1-.55,zb-.12)]+[(ys+dy*.8,.0)],sx-.012,sx+.05,M('brick'),'x')
    for i in range(n):
        y=ys+(i+.5)*dy;z=(i+1)*dz;K.lathe(np.asarray(BAL)*[.92,.80/.68],(sx+.06,y,z),M('brownd'),12)
    a,b=A(sx+.06,ys+.02,dz+.84),A(sx+.06,Y1-.62,zb+.84);K.tube([a-(b-a)*.02,a,b],.05,M('brown'),12);K.box(sx-.02,sx+.14,ys-.10,ys+.06,0,1.18,M('brown'),.02);K.lathe([(.0,0),(.07,.02),(.075,.09),(.0,.15)],(sx+.06,ys-.02,1.18),M('brown'),16)
    K.box(sx-1.0,CX1,ys-1.3,ys+.02,0,.17,M('gstep'),.012)
    for a,b,z0,z1 in((10.65,11.55,.55,2.35),):   # shelf in the wall
        K.box(CX1-.012,CX1+.002,a-.06,b+.06,z0-.06,z1+.06,c2,.0);K.box(CX1-.016,CX1-.008,a,b,z0,z1,S('nich','#d8bf8a',rough=.9),.0)
        for z in(z0,z0+.6,z0+1.2):K.box(CX1-.20,CX1,a-.02,b+.02,z-.03,z,M('marblep'),.006)
    # ----------------------------- left: the stone house with the brown door, band and balcony above
    st=M('stone');K.box(CX0-.3,CX0,Y0-.05,10.35,0,3.6,st,.0);K.box(CX0-.3,CX0,11.85,Y1,0,3.6,st,.0);K.box(CX0-.3,CX0,10.35,11.85,2.92,3.6,c,.0)
    for a,b in((10.17,10.37),(11.83,12.03),(Y0-.05,Y0+.18),(14.6,14.8),(17.0,17.2)):K.box(CX0-.1,CX0+.035,a,b,0,3.5,c2,.012)
    door2(10.46,11.74,.32,2.84,CX0-.02,'x');K.box(CX0-.05,CX0+.42,10.2,12.0,0,.30,M('marblep'),.015);K.box(CX0-.05,CX0+.80,10.2,12.0,0,.15,M('marblep'),.015)
    K.box(CX0-.1,CX0+1.0,Y0+.0,Y1-.6,3.22,3.30,w,.01);K.box(CX0-.1,CX0+1.02,Y0+.0,Y1-.6,3.30,3.62,pl,.015);K.box(CX0-.3,CX0+.02,Y0-.05,Y1,3.6,9.2,c,.0)
    for y in(8.8,11.1,13.6,16):K.lathe([(.12,0),(.12,-.03),(.09,-.06),(.0,-.11)],(CX0+.55,y,3.22),M('glow'),18)
    yq=CX0+1.02;archrow(Y0,Y1-.6,3.62,4.62,yq-.10,15,pl,c2,'x',d=.035);K.box(yq-.13,yq+.05,Y0,Y1-.6,4.60,4.68,pl,.012);balusters((yq-.04,Y0+.05,4.68),(yq-.04,Y1-.65,4.68),48,w,.62);K.box(yq-.14,yq+.06,Y0,Y1-.6,5.30,5.40,pl,.015)
    K.box(CX0-.1,CX0+1.1,Y0,Y1-.6,7.0,7.1,w,.01);K.box(CX0-.1,CX0+1.15,Y0,Y1-.6,7.1,7.45,pl,.015)
    for a,b in((8.6,9.7),(12.4,13.5),(15.3,16.4)):K.box(CX0-.0,CX0+.05,a,b,4.7,6.7,M('door'),.02);K.box(CX0,CX0+.07,a-.08,b+.08,6.7,6.8,c2,.01)
    # front side above the passage (behind the camera; it shades the yard)
    K.box(CX0-.3,CX1+.3,Y0-.3,Y0-.02,4.35,9.2,c,.0);K.box(CX0-.3,PX0-.18,Y0-.3,Y0+.0,0,4.5,c,.0);K.box(PX1+.18,CX1+.3,Y0-.3,Y0+.0,0,4.5,c,.0)
    # plants on the white block
    K.box(CX0+.15,CX0+1.0,16.1,17.2,0,.85,w,.02)
    for i,(x,y,s) in enumerate(((-3.95,16.35,1.),(-3.5,16.4,.8),(-3.85,16.9,.9))):plant(x,y,.85,s,i)
def plant(x,y,z,s=1.,seed=0,h=.75,flowers=None,D=None,potm=None,R=.17):
    r=np.random.default_rng(abs(int(seed))+50);K.lathe([(.10,0),(.13,.18),(.155,.24),(.165,.24),(.165,.28),(.14,.28),(.13,.24),(0,.24)],(x,y,z),potm or M('terra'),20,scale=s);P=[];N=[]
    for i in range(int(70*s)):
        a=r.uniform(0,2*np.pi);q=r.random()**.6;e=.30+q*h;R_=R*(1+1.1*np.sin(np.pi*min(1,q*1.05)));P.append((x+s*R_*np.cos(a)*r.uniform(.3,1),y+s*R_*np.sin(a)*r.uniform(.3,1),z+s*e));N.append((np.cos(a)*.7,np.sin(a)*.7,.6))
    L=[];t=np.linspace(0,1,6);w=np.sin(np.pi*t**.8)*.20;v=np.concatenate([np.stack([t-.0,-w,-.18*t*t],1),np.stack([t,0*w,.05-.18*t*t],1),np.stack([t,w,-.18*t*t],1)]);f=[(i+6*k,i+1+6*k,i+1+6*(k+1),i+6*(k+1)) for k in range(2) for i in range(5)];me=proto('leafp',v,f,S('plantg','#3c8a3a',rough=.4,coat=.2,sss=.1,var=.2,nscale=6));scatter('pl'+str(seed)+str(int(x*10)),me,P,.24*s,N,seed=seed)
    if flowers and D:
        for i in range(int(16*s)):
            a=r.uniform(0,2*np.pi);D.one((x+s*R*1.5*np.cos(a)*r.random()**.5,y+s*R*1.5*np.sin(a)*r.random()**.5,z+s*r.uniform(.5,1.05)),.085*s,flowers[i%len(flowers)])
def dressyard(D,mode='day'):
    use('ydeco');night=mode!='day';yb=Y1-.55-.10;zb=3.55
    D.swags((CX0+1.1,yb,zb+1.76),(3.1,yb,zb+1.76),6,.42,.12,'oooyyy',drop=1.05);D.swags((CX0+1.1,yb-.02,zb+.02),(3.1,yb-.02,zb+.02),6,.34,.115,'yyyooo',drop=.55);D.swags((CX0+1.1,Y1-1.2,7.95),(CX1-.1,Y1-1.2,7.95),7,.36,.12,'oooyyy',drop=.6)
    x=CX0+1.12;D.swags((x,Y0+.3,5.36),(x,Y1-.9,5.36),7,.44,.12,'oooyyy',drop=1.0);D.swags((x,Y0+.3,3.64),(x,Y1-.9,3.64),7,.32,.115,'yyyooo',drop=.5)
    # stairs: a garland wound round the handrail
    a,b=A(3.31,12.37,1.04),A(3.31,17.38,4.39);t=np.linspace(0,1,420);P=a+(b-a)*t[:,None]+np.stack([.085*np.cos(t*150),0*t,.085*np.sin(t*150)],1);D.string(P,.095,'ooyy');D.swags(a-A(.10,0,.02),b-A(.10,0,.02),6,.34,.10,'yyyooo',drop=.45)
    # the brown door: toran, side strings
    xd=CX0+.13;P=np.array([(xd,y,2.98) for y in np.linspace(10.30,11.90,40)]);D.string(P,.115,'ooyy',fat=2);D.leaves(P-[-.03,0,.04],.085,.24,(1,0,0));D.swags((xd+.04,10.36,2.94),(xd+.04,11.84,2.94),4,.20,.085,'yyoo',drop=.30)
    for y,l in((10.30,2.0),(10.42,1.4),(11.90,2.0),(11.78,1.4)):D.drop((xd,y,2.92),l,.085,'yyoo')
    for y in(10.25,11.95):pot(CX0+.62,y,.30,.9)
    # porch: cloth, flower strings and warm light
    for s,x0,x1,c in((1,CX0+.45,CX0+1.75,'silky'),(-1,1.33,.03,'silky')):drape((x0,Y1-.03,2.96),(x1,Y1-.03,2.96),2.9,silk(c),9,gather=.62,amp=.045)
    for s,x0,x1,c in((1,CX0+.45,CX0+1.35,'silkp'),(-1,1.33,.43,'silkp')):drape((x0,Y1-.12,2.96),(x1,Y1-.12,2.96),2.9,silk(c),8,gather=.55,amp=.045)
    scallop((CX0+.4,Y1-.14,3.02),(1.38,Y1-.14,3.02),4,.42,silk('silkr'),h=.4);D.swags((CX0+.4,Y1-.22,3.0),(1.38,Y1-.22,3.0),8,.22,.10,'wwyyoo',drop=.55)
    # inside the porch: by day a flower wall and a low seat with cushions, by night the DJ
    if night:dj(D)
    else:
        for i,x in enumerate(np.linspace(CX0+.75,1.05,17)):D.drop((x,Y1+3.0,3.15),2.1+.35*math.sin(i*1.05)**2,.115,('ooyy','yyoo','wwyy')[i%3])
        D.ball((-1.42,Y1+2.9,2.35),.40,.12,'ooy');K.box(-2.75,-.10,Y1+1.9,Y1+2.85,0,.36,silk('silkr'),.06);K.box(-2.78,-.07,Y1+1.86,Y1+2.88,.34,.44,silk('silkw'),.05)
        for x,c in((-2.45,'silky'),(-.42,'silky'),(-1.75,'silkp'),(-1.1,'silkp')):K.lathe([(0,-.30),(.13,-.29),(.155,-.2),(.155,.2),(.13,.29),(0,.30)],(x,Y1+2.65,.60),silk(c),20,axis='x')
    # rangoli with lamps
    K.quad([(-1.65,11.55,.012),(1.95,11.55,.012),(1.95,15.15,.012),(-1.65,15.15,.012)],decal('rangoli1',HX+'rangoli1.png',rough=.9),name='rangoli2')
    for i in range(16):
        q=2*np.pi*(i+.5)/16;diya(.15+1.98*np.cos(q),13.35+1.98*np.sin(q),.003,1.35)
    for i,(x,y,s,f) in enumerate(((-2.9,8.6,1.25,'yo'),(-2.85,9.4,1.05,'pw'),(2.55,10.2,1.2,'yo'),(3.0,16.9,1.05,'py'),(2.4,17.3,1.1,'oy'),(-2.75,13.2,1.1,'wp'),(-2.8,14.4,1.15,'oy'))):plant(x,y,0,s,i+7,flowers=f,D=D,h=.62)
    # flags and strings of lamps over the yard
    use('flags')
    for i,(y0,y1,z) in enumerate(((8.4,10.6,6.9),(11.2,9.6,7.1),(12.6,14.6,7.0),(16.2,14.0,7.2))):pennants((CX0+1.1,y0,z),(CX1-.02,y1,z+.1),.8,24,(['silkp','silky','silkt','silkr','silkw']*2)[i:i+5],.32)
    if night:
        for i,y in enumerate(np.linspace(8.6,16.6,6)):D.lights(sag((CX0+1.1,y,6.4),(CX1-.05,y+.7*(-1)**i,6.6),.55,40),.24,.018,('warm','pink','gold','violet','warm','blue')[i]);use('ydeco')
        D.curtain((CX0+1.1,yb-.05,zb+.95),(3.1,yb-.05,zb+.95),.296,.85,.14,.011);D.curtain((x+.04,Y0+.3,4.55),(x+.04,Y1-.9,4.55),.33,.85,.14,.011);D.curtain((CX0+1.1,Y1-1.22,7.38),(CX1-.1,Y1-1.22,7.38),.30,1.25,.17,.012)
    use('ydeco');D.lights([(CX0+1.1,yb-.04,zb+1.86),(3.1,yb-.04,zb+1.86)],.15,.018);D.lights([(x+.03,Y0+.2,5.44),(x+.03,Y1-.9,5.44)],.15,.018)
def dj(D):
    """the music stand with its loudspeakers, lamps and a wall of light"""
    k=S('djk','#15131a',rough=.35,coat=.3);yb=Y1+2.95;x0,x1=-3.55,.95;cols=['#ff2f92','#ff7a2f','#ffd02f','#3fe08a','#2fb4ff','#8a5bff'];r=np.random.default_rng(7)
    K.box(x0-.1,x1+.1,yb,yb+.08,.25,3.05,S('ledw','#0d0a1c',rough=.5),.0);n=19
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n;h=int(3+8*abs(math.sin(i*.62+.7))*(.7+.3*math.cos(i*1.9)));c=cols[int(i*6/n)]
        for j in range(12):
            on=False;K.box(x-.085,x+.085,yb-.012,yb,.45+j*.205,.45+j*.205+.15,bl.mat('led'+c+str(int(on)),c if on else '#241a3a',emit=c if on else None,estr=1.35 if on else 0),.0)
    cx=-1.35;K.box(cx-1.05,cx+1.05,Y1+1.35,Y1+2.0,.0,.98,k,.03);K.box(cx-1.10,cx+1.10,Y1+1.28,Y1+2.05,.98,1.03,S('djt','#2a2733',rough=.25,coat=.5),.012);K.quad([(cx-.92,Y1+1.335,.22),(cx+.92,Y1+1.335,.22),(cx+.92,Y1+1.335,.662),(cx-.92,Y1+1.335,.662)],decal('djs',HX+'s_dj.png',emit=1.6),name='djs')
    for z,c in((.12,'#ff2f92'),(.80,'#2fb4ff')):K.box(cx-1.0,cx+1.0,Y1+1.325,Y1+1.36,z,z+.03,bl.mat('neon'+c,c,emit=c,estr=3.),.0)
    for s_ in(-1,1):K.lathe([(0,0),(.20,0),(.20,.025),(0,.03)],(cx+s_*.62,Y1+1.62,1.03),M('steel'),32);K.lathe([(0,.026),(.15,.026)],(cx+s_*.62,Y1+1.62,1.03),bl.mat('disc','#ff7ac0',emit='#ff4fb0',estr=.8),32)
    K.box(cx-.26,cx+.26,Y1+1.45,Y1+1.85,1.03,1.09,S('mix','#3a3646',rough=.3),.01);[K.lathe([(0,0),(.018,0),(.015,.03),(0,.03)],(cx-.20+.08*i,Y1+1.52+.1*j,1.09),M('steel'),10) for i in range(6) for j in range(3)]
    for s_ in(-1,1):      # loudspeakers
        x=cx+s_*1.62;z=0
        for h in(.92,.92,.62):
            K.box(x-.33,x+.33,Y1+1.25,Y1+1.85,z+.01,z+h-.01,k,.025)
            for zz,R in(((z+h*.38,.235),(z+h*.78,.10)) if h>.7 else((z+h*.5,.21),)):K.lathe([(R*1.1,0),(R*1.1,.02),(R,.03),(R*.85,.0),(R*.35,-.05),(R*.30,-.02),(0,-.005)],(x,Y1+1.245,zz),S('cone','#34313c',rough=.45),28,axis='y');K.lathe([(R*1.10,.015),(R*1.16,.02),(R*1.10,.03)],(x,Y1+1.243,zz),bl.mat('spring'+str(s_),'#ff4fb0' if s_<0 else '#2fb4ff',emit='#ff2f92' if s_<0 else '#2fb4ff',estr=2.2),28,axis='y',cap=False)
            z+=h
    for z in(2.86,):K.tube([(CX0+.45,Y1+.9,z),(1.33,Y1+.9,z)],.03,M('steel'),10)
    for i,x in enumerate(np.linspace(CX0+.8,1.0,6)):
        c=cols[i];K.lathe([(.0,0),(.085,0),(.095,.17),(.07,.17),(0,.12)],(x,Y1+.86,2.62),k,18);K.lathe([(0,0),(.082,0)],(x,Y1+.86,2.615),bl.mat('spot'+c,c,emit=c,estr=6.),18)
def light(mode):
    if mode=='day':
        bl.world('#d3e4ff',.70);bl.sun('sun',(-.42,.78,-1.05),3.1,.035,'#ffe6be');bl.area('porch',(-1.4,Y1+1.0,2.9),(-1.4,Y1+2.2,0),1.6,85,'#ffd6a0');bl.area('bal',(-.6,Y1+.2,7.2),(-.6,Y1+1.2,4.8),2.2,70,'#ffe9c8');bl.area('sky',(.2,12.5,9.0),(.2,12.5,0),6,330,'#eef3ff')
        for y in(1.6,3.75,6.1):bl.area('pl%d'%y,(.35,y,4.05),(.35,y,0),.5,46,'#ffcf94')
    else:
        bl.world('#2b2f7a',.16);bl.area('porch',(-1.4,Y1+1.0,2.9),(-1.4,Y1+2.2,0),1.4,26,'#ff9ad0');bl.area('str',(.2,12.5,6.2),(.2,12.5,0),6,62,'#ffbf86');bl.area('mag',(-2.9,9.0,5.0),(1.5,15,1.5),.8,240,'#ff2f9c');bl.area('blu',(4.2,9.2,5.2),(-1.8,15.5,1.5),.8,240,'#4766ff');bl.area('or',(-1.35,Y1+.6,2.6),(.0,11.5,0),.6,70,'#ff8a3a');bl.area('fr',(.2,8.1,4.0),(.2,16,2.5),2.5,22,'#ffd0a0')
def build(mode='day',front=False):
    D=Decor();passage(D,mode);yard(D,mode);dressyard(D,mode);use('yard');K.flush();use('ydeco');D.flush(lamp=4.5 if mode!='day' else 2.0);light(mode)
