# the family's real home, built from their videos: street front, gate, passage, yard, hall, puja corner. metres; gate in the middle at x=0, street y<0
import sys;sys.path.insert(0,'/tmp/ghar/w')
from hk import *
K=Kit();S=surf
def M(n):
    """all paints of the house"""
    T={'cream':lambda:S('cream','#f4dda0',rough=.8,noise=.12,nscale=5,var=.035),'cream2':lambda:S('cream2','#fbeec4',rough=.75,noise=.08,nscale=5,var=.02),'white':lambda:S('white','#f7f3ea',rough=.8,noise=.08,nscale=5,var=.015),'stone':lambda:S('stone',tex='stone',size=(2.4,2.0),rough=.85,bump=.9,dist=.035),'brick':lambda:S('brick',tex='brick',size=(2.4,1.6),rough=.85,bump=.75,dist=.025),
     'plum':lambda:S('plum','#6e3a48',rough=.55,var=.04,noise=.05),'plumd':lambda:S('plumd','#57303a',rough=.5),'brown':lambda:S('brown','#6a2d1d',rough=.38,coat=.25,noise=.05,nscale=9,var=.05),'brownd':lambda:S('brownd','#4a1f15',rough=.4,coat=.2),'door':lambda:S('door','#5b2016',rough=.25,coat=.55,noise=.04,nscale=14,var=.06),'dark':lambda:S('dark','#17100d',rough=.8),'iron':lambda:S('iron','#2c2322',rough=.45,metal=.4),'steel':lambda:S('steel','#d9dadb',rough=.22,metal=1.),'brass':lambda:S('brass','#e3ae45',rough=.26,metal=1.),'copper':lambda:S('copper','#c8703f',rough=.28,metal=1.),
     'cement':lambda:S('cement',tex='cement',size=(4,4),rough=.85,bump=.25,dist=.01),'stones':lambda:S('stones',tex='stones',size=(4.4,4.4),rough=.8,bump=.5,dist=.012),'plinth':lambda:S('plinth',tex='cement',size=(3,3),tint='#d8d2c8',rough=.85,bump=.3),'granite':lambda:S('granite',tex='granite',size=(3.0,2.4),flat=True,rough=.16,coat=.3,bump=.12,dist=.004),'marble':lambda:S('marble',tex='marble',size=(2.4,2.4),flat=True,rough=.18,coat=.3,bump=.10,dist=.003),'marblep':lambda:S('marblep','#efe8da',rough=.2,coat=.3,var=.05,nscale=2.2),'sand':lambda:S('sand',tex='sand',size=(3.4,3.4),flat=True,rough=.95,bump=.6,dist=.02),'gstep':lambda:S('gstep',tex='gstep',size=(1.6,.8),rough=.4,coat=.1),
     'pink':lambda:S('pink','#c8586e',rough=.6,var=.03),'board':lambda:S('board',tex='board',size=(3.2,3.2),rough=.65,bump=.7,dist=.02),'redtile':lambda:S('redtile',tex='redtile',size=(1.6,1.0),rough=.5,bump=.6,dist=.015),'tilew':lambda:S('tilew',tex='tilew',size=(1.6,1.6),rough=.12,coat=.4,bump=.25,dist=.004),
     'glass':lambda:S('glass','#fff6df',rough=.15,coat=.5),'glow':lambda:bl.mat('glow','#ffe2a8',emit='#ffd58a',estr=2.2),'yellow':lambda:S('yellow','#efd07c',rough=.55,var=.03),'yellow2':lambda:S('yellow2','#e9c25a',rough=.5),'mesh':lambda:S('mesh','#2b2a26',rough=.8),'bark':lambda:S('bark','#7a5a45',rough=.95,noise=.9,nscale=9,var=.25),'terra':lambda:S('terra','#b9592f',rough=.8,var=.08),'red':lambda:S('red','#c0182b',rough=.6,sss=.05),'gold':lambda:S('gold','#f2bb45',rough=.3,metal=.9),'soil':lambda:S('soil','#4a3527',rough=1.),
     'silkp':lambda:S('silkp','#e0357e',rough=.5,sss=.1),'silky':lambda:S('silky','#ffc02e',rough=.5,sss=.1),'silkw':lambda:S('silkw','#fff3dd',rough=.55,sss=.1),'silkr':lambda:S('silkr','#c4142f',rough=.5,sss=.1),'silkt':lambda:S('silkt','#1f9d94',rough=.5,sss=.1)}
    return T[n]()
def silk(n):
    """thin cloth that lets some light through"""
    m=M(n);return m
# ---------------------------------------------------------------- pieces
BAL=[(.055,0),(.055,.04),(.030,.06),(.034,.10),(.056,.17),(.060,.24),(.048,.33),(.030,.42),(.026,.46),(.036,.49),(.036,.51),(.024,.54),(.024,.60),(.045,.63),(.045,.68)]
def balusters(a,b,n,mat,h=.68,z=None,name='bal'):
    """a row of turned balusters from a to b"""
    a,b=A(*a),A(*b);p=np.asarray(BAL)*[1,h/.68]
    for i in range(n):K.lathe(p,a+(b-a)*(i+.5)/n,mat,12)
def archpoly(cx,z0,w,h,n=14):
    """a panel with a round top: outline on the wall (across, up)"""
    r=w/2;t=np.linspace(0,np.pi,n);return [(cx-r,z0),(cx+r,z0)]+[(cx+r*np.cos(q),z0+h-r*.92+r*.92*np.sin(q)) for q in t]
def archrow(x0,x1,z0,z1,y,n,frame,panel,axis='y',d=-.035):
    """balcony front with a row of cream arches on coloured ground"""
    w=(x1-x0)/n
    if axis=='y':K.box(x0,x1,y,y+.10,z0,z1,frame,.01)
    else:K.box(y,y+.10,x0,x1,z0,z1,frame,.01)
    for i in range(n):K.prism(archpoly(x0+w*(i+.5),z0+.07,w*.80,z1-z0-.13),y+(d if axis=='y' else .10-d),y+.01 if axis=='y' else y+.09,panel,axis,.008)
def pot(x,y,z=0,s=1.,mat=None,coco=True):
    """kalash: brass pot with mango leaves and a coconut"""
    p=[(.10,0),(.12,.015),(.11,.03),(.17,.09),(.205,.17),(.195,.26),(.13,.33),(.095,.36),(.10,.385),(.135,.405),(.135,.42),(.10,.42)];K.lathe(p,(x,y,z),mat or M('brass'),28,scale=s);K.lathe([(.196,.20),(.209,.215),(.196,.23)],(x,y,z),M('red'),28,scale=s)
    if coco:
        K.ball((x,y,z+.53*s),.088*s,M('bark'),14,10,(1,1,1.25));K.lathe([(.05,.44),(.092,.47),(.094,.50),(.075,.535)],(x,y,z),M('silkr'),20,scale=s)
        for i in range(9):
            a=i*2*np.pi/9;t=np.linspace(0,1,7);r=s*(.08+.17*t);h=z+s*(.40+.17*np.sin(t*2.4));c=np.stack([x+r*np.cos(a),y+r*np.sin(a),h],1);w=s*.042*np.sin(np.pi*np.clip(t*.93+.05,0,1))[:,None]*np.array([-np.sin(a),np.cos(a),0]);K.grid([c-w,c+[0,0,.006],c+w],S('mango','#3f8f2e',rough=.4,coat=.2,sss=.15),name='leaf')
def diya(x,y,z=0,s=1.,lit=True):
    K.lathe([(.018,0),(.035,.002),(.062,.022),(.070,.036),(.062,.036),(.048,.024),(0,.020)],(x,y,z),M('terra'),18,scale=s);K.lathe([(0,.030),(.055,.030)],(x,y,z),S('ghee','#ffd98a',rough=.2,coat=.5,emit='#ffb84a',estr=.6),14,scale=s)
    if lit:FL.append((x,y-.0,z+.060*s,s))
FL=[]      # the places of all flames; they are drawn moving in the film
def lampglass(x,y,z,r=.13,on=True):
    K.lathe([(r*.7,0),(r*.75,-.02),(r*.5,-.03)],(x,y,z),M('brass'),18);K.ball((x,y,z-.06),r*.8,M('glow') if on else M('glass'),18,10,(1,1,.7))
def shutter(x0,x1,z0,z1,y):
    """rolling shutter with its box above"""
    n=int((z1-z0-.38)/.075);h=(z1-z0-.38)/n;P=[]
    for i in range(n+1):
        for q in(0,.35,.7):P.append((y-.018*math.sin(np.pi*min(q/.7,1)) if q<.7 else y+.012,z0+h*(i+q)))
    P=[p for p in P if p[1]<=z1-.38+1e-6];m=len(P);v=[(x,p[0],p[1]) for x in(x0,x1) for p in P];K.add(v,[(i,i+m,i+1+m,i+1) for i in range(m-1)],M('brown'));K.box(x0-.02,x1+.02,y-.10,y+.05,z1-.40,z1,M('plum'),.01);K.box(x0,x1,y-.03,y+.02,z0,z0+.09,M('brownd'),.006)
    for x in(x0,x1):K.box(x-.05,x+.05,y-.05,y+.05,z0,z1,M('brownd'),.008)
def tubewave(x0,x1,z0,z1,y,mat,pitch=.085,amp=.022):
    """corrugated iron sheet"""
    n=int((x1-x0)/pitch*8);x=np.linspace(x0,x1,n);yy=y-amp*np.sin((x-x0)/pitch*2*np.pi);v=np.concatenate([np.stack([x,yy,np.full(n,z0)],1),np.stack([x,yy,np.full(n,z1)],1)]);K.add(v,[(i,i+1,i+1+n,i+n) for i in range(n-1)],mat,0.,True)
GW,GH=1.72,4.25       # half width and height of the gate
def gateleaf(side,name):
    """one leaf of the big brown iron gate, lying in the closed place; side -1 left, 1 right"""
    use(name);W=GW-.02;x0,x1=(-W,-.015) if side<0 else (.015,W);b=M('brown');d=M('brownd');y=.10;tubewave(x0+.03,x1-.03,.06,GH-.05,y,b);f=.10
    for a,c,e,g in((x0,x0+f,.04,GH-.03),(x1-f,x1,.04,GH-.03),(x0,x1,.04,.04+f),(x0,x1,GH-.03-f,GH-.03),(x0,x1,2.92,2.92+.09),(x0,x1,1.32,1.32+.08)):K.box(a,c,y-.055,y+.03,e,g,b,.008)
    s=side
    def brace(p,q,w=.075):
        p,q=A(*p),A(*q);t=nrm(q-p);n=A(-t[1],t[0])*w/2;K.prism([p+n,p-n,q-n,q+n],y-.048,y,b,'y',.006)
    ox=x0 if s<0 else x1;ix=x1 if s<0 else x0;brace((ox,1.45),(ix,2.95));brace((ox,3.02),(ix,GH-.08))
    if s<0:   # the small door in the left leaf
        a,c=x1-1.06,x1-.12;K.box(a-.07,a,y-.075,y+.02,.10,2.05,d,.008);K.box(c,c+.07,y-.075,y+.02,.10,2.05,d,.008);K.box(a-.07,c+.07,y-.075,y+.02,2.0,2.08,d,.008);tubewave(a,c,.10,2.0,y-.045,b,.085,.018);K.box(a,c,y-.068,y-.03,1.02,1.09,d,.006);K.lathe([(.0,.0),(.03,.01),(.03,.05),(0,.06)],(c-.10,y-.13,1.10),M('steel'),12)
    else:brace((ox,.14),(ix,1.33))
    for z in(1.62,1.62):K.tube([(-.0+s*.02,y-.09,z),(s*.62,y-.09,z)],.016,M('steel'),8);[K.box(s*q-.03,s*q+.03,y-.11,y-.04,z-.05,z+.05,d,.005) for q in(.10,.34,.56)]
    r=[]      # rivets
    for z in np.arange(.2,GH-.1,.21):r+=[(x0+f/2,y-.058,z),(x1-f/2,y-.058,z)]
    for x in np.arange(x0+.2,x1-.1,.21):r+=[(x,y-.058,2.965),(x,y-.058,1.36),(x,y-.058,GH-.08),(x,y-.058,.09)]
    n=8;v=np.array([(.5*np.cos(a)*c,.5*np.sin(a)*c,h) for c,h in((1,0),(.8,.3),(.35,.45)) for a in np.linspace(0,2*np.pi,n,endpoint=False)]);me=proto('rivet',v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)]+[tuple(range(16,24))],b);scatter('riv'+name,me,r,.034,(0,-1,0))
def door2(x0,x1,z0,z1,y,axis='y',handles=True,mat=None):
    """glossy brown double door with panels, steel handles and bolt; axis x: the door stands in a side wall and looks to +x"""
    m=mat or M('door');d=M('brownd');mid=(x0+x1)/2
    def bx(a,b,p,q,c,e,mt,bev=.008):
        K.box(a,b,y+p,y+q,c,e,mt,bev) if axis=='y' else K.box(y-q,y-p,a,b,c,e,mt,bev)
    f=.09;bx(x0-f,x0,-.05,.10,z0,z1+f,d);bx(x1,x1+f,-.05,.10,z0,z1+f,d);bx(x0-f,x1+f,-.05,.10,z1,z1+f,d)
    for a,b in((x0,mid-.004),(mid+.004,x1)):
        bx(a,b,.02,.07,z0,z1,m);w=b-a;H=z1-z0;g=.11
        for c,e in((z0+.10*H/2.6,z0+.36*H),(z0+.42*H,z0+.95*H)):bx(a+g,b-g,.0,.03,c,e,m,.022);bx(a+g+.05,b-g-.05,-.012,.03,c+.05,e-.05,m,.02)
    if handles:
        for sx in(-1,1):bx(mid+sx*.075-.018,mid+sx*.075+.018,-.05,.0,z0+.44*(z1-z0),z0+.56*(z1-z0),M('steel'),.01)
        bx(mid-.06,mid+.32,-.035,.0,z0+.395*(z1-z0),z0+.405*(z1-z0)+.012,M('steel'),.004);bx(mid+.14,mid+.19,-.04,.0,z0+.35*(z1-z0),z0+.41*(z1-z0),M('brass'),.006)
def rail(P,h,mat,top,n=None,r=.011,wave=True,step=.13):
    """iron railing along the line a-b"""
    a,b=A(*P[0]),A(*P[1]);L=np.linalg.norm(b-a);n=n or int(L/step);d=nrm(b-a);z=A(0,0,1)
    for i in range(n+1):
        p=a+(b-a)*i/n;t=np.linspace(0,1,16);w=.022*np.sin(t*np.pi*2)*(1 if i%2 else -1)*(t<.72) if wave else 0*t;K.tube([p+z*q*h+d*k for q,k in zip(t,w)],r,mat,6)
    K.tube([a+z*h*.72,b+z*h*.72],r*1.1,mat,6);K.tube([a+z*.06,b+z*.06],r*1.3,mat,6);g=.045;K.box(min(a[0],b[0])-.02,max(a[0],b[0])+.02,min(a[1],b[1])-g/2,max(a[1],b[1])+g/2,a[2]+h,a[2]+h+.05,top,.01)
    m=int(L/.42)
    for i in range(m):   # curls in the upper band
        c=a+(b-a)*(i+.5)/m+z*h*.86;t=np.linspace(0,2.6*np.pi,22);K.tube([c+d*(.015+.017*q/2)*np.cos(q)*1.6+z*(.012+.010*q/2)*np.sin(q) for q in t],r*.8,mat,5)
def neem(x,y,h=6.6,crown=(1.9,1.7,2.1),seed=4,n=3000,base='#4f9a35',lean=.25,cz=None):
    """the neem tree in front of the house"""
    r=np.random.default_rng(seed);b=M('bark');cz=cz or h*.72;C=A(x+lean,y,cz);t=np.linspace(0,1,14)
    K.tube([A(x+lean*q**1.5+.05*np.sin(q*7),y+.04*np.sin(q*5+1),h*.52*q) for q in t],.17-.075*t+.05*np.exp(-t*14),b,14);top=A(x+lean*.9,y,h*.50)
    for i in range(9):
        a=i*2.4;e=.45+.5*r.random();d=A(np.cos(a)*np.cos(e),np.sin(a)*np.cos(e)*.8,np.sin(e));L=r.uniform(1.0,1.9);P=[top+A(0,0,-.5*(i%3)*.5)+d*L*q+A(.08*np.sin(q*6+i),0,.35*q*q) for q in np.linspace(0,1,9)];K.tube(P,np.linspace(.07,.015,9),b,8)
    # leaf sprays: a stalk with leaflets on both sides
    V=[];F=[];CO=[];k=0
    def let(o,d,L,w,sh):
        nonlocal k
        u=nrm(np.cross(d,[0,0,1.]));s=np.linspace(0,1,5);ww=np.sin(np.pi*s**.8)*w
        for q,e in zip(s,ww):c=o+d*L*q+A(0,0,-.10*q*q);V.append(c-u*e);V.append(c+A(0,0,.02));V.append(c+u*e);CO.extend([sh,sh*1.12,sh])
        for j in range(4):
            for z in(0,1):F.append((k+j*3+z,k+j*3+z+1,k+(j+1)*3+z+1,k+(j+1)*3+z))
        k+=15
    for i in range(7):
        s=.18+.80*i/6;o=A(s,0,-.35*s*s)
        for g in(-1,1):let(o,nrm(A(.45,g*1.,-.25)),.30*(1-.35*s),.045,.80+.35*r.random())
    let(A(.98,0,-.34),nrm(A(1,0,-.5)),.28,.045,1.1);cc=np.array(bl.srgb(base));me=proto('spray'+base,np.array(V)-[.5,0,0],F,bl.mat('leafm'+base,base,rough=.5,vcol='Col',sss=.0,spec=.3),vcol=np.clip(cc*np.array(CO)[:,None]*np.array([1.05,1,.9]),0,1));P=[];N=[]
    lobes=[(C+A(*(r.normal(size=3)*[.62,.5,.55]))*0+A(np.cos(a)*crown[0]*q,np.sin(a)*crown[1]*q,crown[2]*z_),s) for a,q,z_,s in[(0,.0,.35,.62),(.4,.52,.05,.55),(1.6,.5,.15,.55),(2.7,.55,.0,.55),(3.8,.52,.1,.52),(5.1,.5,-.05,.55),(1.,.4,.62,.48),(3.4,.38,.60,.48),(2.2,.62,-.35,.42),(5.8,.62,-.32,.42),(4.4,.6,-.36,.40)]]
    for c,s in lobes:
        m=int(n*s*s/3.0);d=nrm(r.normal(size=(m,3)));rad=(.70+.34*r.random(m)**.5)[:,None];P.append(c-(0 if c is None else 0)+d*rad*np.array(crown)*s*.92);N.append(d*.6+r.normal(0,.35,(m,3))+[0,0,.55])
    P=np.concatenate(P);N=np.concatenate(N);scatter('leaf'+str(seed),me,P,r.uniform(.30,.46,len(P)),N,seed=seed)
def pennants(a,b,sagd,n,cols,s=.20):
    """little cloth flags on a line"""
    P=sag(a,b,sagd,60);K.tube(P,.006,M('silkw'),5);q=along(P,np.linalg.norm(A(*b)-A(*a))/n);cc=[silk(c) for c in cols]
    for i in range(len(q)-1):
        m=(q[i]+q[i+1])/2;d=nrm(q[i+1]-q[i]);h=s;w=s*.42;K.add([m-d*w,m+d*w,m+A(.02*np.sin(i),.03*np.cos(i*2.),-h)],[(0,1,2),(2,1,0)],cc[i%len(cc)])
def drape(a,b,drop,mat,folds=14,depth=.10,gather=.35,n=90,m=26,amp=.05,seed=0,open_=0.,name='drape',belly=0.):
    """a curtain that hangs from the line a-b, tied back at the side if gather<1"""
    a,b=A(*a),A(*b);d=b-a;out=nrm(np.cross(d,[0,0,1.]));t=np.linspace(0,1,n);v=np.linspace(0,1,m);P=np.zeros((m,n,3))
    for j,s in enumerate(v):
        w=1-gather*np.sin(np.pi*np.clip(s*1.15,0,1))**1.5 if gather else 1.;tt=t*w;f=np.sin(t*folds*2*np.pi+seed+.8*np.sin(s*3))*amp*(.35+.65*s);P[j]=a+d*tt[:,None]+out*(f+belly*np.sin(np.pi*s))[:,None]-np.array([0,0,1.])*drop*s
    return K.grid(P,mat,name=name)
def scallop(a,b,n,sagd,mat,depth=.0,h=.45,pleat=7,name='swagcloth',out=(0,-1,0)):
    """cloth hung in bows between a and b"""
    a,b=A(*a),A(*b);out=A(*out)
    for i in range(n):
        p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n;u=np.linspace(0,1,34);k=np.linspace(0,1,22);P=np.zeros((22,34,3))
        for j,s in enumerate(k):
            sg=sagd*(.12+.88*s);c=p+(q-p)*u[:,None];c=c-np.array([0,0,1.])*((4*sg*u*(1-u))+h*s*.10)[:,None]+out*(.03+.05*np.sin(s*pleat*np.pi)*np.sin(np.pi*u)**.5+.05*np.sin(np.pi*u))[:,None];P[j]=c
        K.grid(P,mat,name=name)
