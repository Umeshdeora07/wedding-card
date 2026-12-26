# the film: home pictures + people + gate + sky + lights, one picture for every 1/30 s
import sys,os,json,math,time;sys.path.insert(0,'/tmp/ghar/w')
import numpy as np
from numba import njit
import eng,fx,path as PT
from eng import basis,splat,clean,warp,norm,over,card,add_blob,blit,finish
from plates import SH,WIDE
R='/tmp/ghar/film/'
class Store:
    """keeps the last still pictures in memory"""
    def __init__(s,small=False,keep=6):s.q={};s.small,s.keep=small,keep
    def __call__(s,n):
        if n in s.q:v=s.q.pop(n);s.q[n]=v;return v
        p=R+('pks/' if s.small else 'pk/')+n
        if not os.path.exists(p+'_z.npy'):
            p=R+('pk/' if s.small else 'pks/')+n
            if not os.path.exists(p+'_z.npy'):s.q[n]=None;return None
        v=(np.load(p+'_c.npy').astype(np.float32),np.load(p+'_z.npy'));s.q[n]=v
        while len(s.q)>s.keep:s.q.pop(next(iter(s.q)))
        return v
def platecam(k,n,h):
    p,l=SH[k]['cams'][n];b=basis(p,l,SH[k]['fov'],h);b[12]/=WIDE;return b
def noise(n=512,seed=3):
    r=np.random.default_rng(seed);out=np.zeros((n,n));a=1.
    for o in(4,8,16,32,64,128):
        g=r.random((o,o));x=np.arange(n)*o/n;i=x.astype(int);f=x-i;f=f*f*(3-2*f);j=(i+1)%o;A=g[np.ix_(i,i)];B=g[np.ix_(i,j)];C=g[np.ix_(j,i)];D=g[np.ix_(j,j)];out+=a*((A*(1-f)+B*f)*(1-f[:,None])+(C*(1-f)+D*f)*f[:,None]);a*=.5
    out-=out.min();return (out/out.max()).astype(np.float32)
NOI=noise()
_r=np.random.default_rng(11);STARS=np.stack([_r.uniform(-1.7,1.7,900),np.arcsin(_r.uniform(.02,.98,900)),_r.pareto(2.2,900)*.05+.02,_r.uniform(0,6.28,900)],1).astype(np.float64)
SKYS={ # top colour, colour at the horizon, height of the change, clouds (amount, colour lit, colour shade), stars
 'a':((.055,.235,.62),(.60,.77,.90),38.,.95,(1.0,.985,.95),(.70,.77,.88),0.),
 'b':((.055,.235,.62),(.55,.76,.92),38.,.8,(1.,.985,.95),(.72,.79,.88),0.),
 'c':((.6,.6,.6),(.6,.6,.6),40.,0,(1,1,1),(1,1,1),0.),'d':((.9,.8,.6),(.9,.8,.6),40.,0,(1,1,1),(1,1,1),0.),
 'e':((.004,.006,.030),(.030,.018,.085),40.,0.,(1,1,1),(1,1,1),1.),
 'f':((.040,.045,.20),(.98,.40,.17),40.,.75,(1.,.50,.28),(.34,.15,.26),.35),
 'g':((.003,.007,.036),(.026,.032,.120),45.,.0,(1,1,1),(1,1,1),1.),
 'h':((.012,.004,.022),(.03,.010,.040),45.,.0,(1,1,1),(1,1,1),0.),
 'i':((.003,.007,.036),(.026,.032,.120),45.,.0,(1,1,1),(1,1,1),1.)}
@njit(fastmath=True,cache=True)
def sky(I,d,top,hor,el,ca,cl,cs,noi,t):
    H,W=I.shape[:2];D=d[12];n=noi.shape[0]
    for y in range(H):
        v=-(y+.5-H/2)/D
        for x in range(W):
            a=1-I[y,x,3]
            if a<=.002:continue
            u=(x+.5-W/2)/D;q0=d[3]+u*d[6]+v*d[9];q1=d[4]+u*d[7]+v*d[10];q2=d[5]+u*d[8]+v*d[11];l=math.sqrt(q0*q0+q1*q1+q2*q2);e=math.asin(min(1.,max(-1.,q2/l)));az=math.atan2(q0,q1);h=min(1.,max(0.,e*57.2958/el));h=1-(1-h)**1.7
            r=hor[0]*(1-h)+top[0]*h;g=hor[1]*(1-h)+top[1]*h;b=hor[2]*(1-h)+top[2]*h
            if ca>0:
                # clouds: a slowly drifting noise, lit from the upper left
                s0=0.;s1=0.
                for k in range(2):
                    U=(az*.95+.0032*t+3.+(-.018 if k else 0.))*n*.62;V=(e*1.9+.7+(.030 if k else 0.))*n*.62;i=int(U);j=int(V);fx=U-i;fy=V-j;i%=n;j%=n;i1=(i+1)%n;j1=(j+1)%n
                    s=(noi[j,i]*(1-fx)+noi[j,i1]*fx)*(1-fy)+(noi[j1,i]*(1-fx)+noi[j1,i1]*fx)*fy
                    if k:s1=s
                    else:s0=s
                m=min(1.,max(0.,(s0-.56)/.17));m=m*m*(3-2*m)*ca*min(1.,max(0.,(1.15-h)*1.6));k=min(1.,max(0.,.62+5.5*(s0-s1)))
                r=r*(1-m)+m*(cl[0]*k+cs[0]*(1-k));g=g*(1-m)+m*(cl[1]*k+cs[1]*(1-k));b=b*(1-m)+m*(cl[2]*k+cs[2]*(1-k))
            I[y,x,0]+=a*r;I[y,x,1]+=a*g;I[y,x,2]+=a*b
def spill(I,k=1.,th=1.,cap=6.):
    """light that spills round lamps and flames, three widths"""
    import cv2;H,W=I.shape[:2];h=cv2.resize(np.clip(I[...,:3]-th,0,cap),(W//4,H//4),interpolation=cv2.INTER_AREA);s=W/4320
    g=sum(w*cv2.GaussianBlur(h,(0,0),max(.5,r*s)) for r,w in((3.5,.50),(11,.30),(34,.20)));I[...,:3]+=k*cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
def proj(d,P,W,H):
    v=np.asarray(P,float)-d[:3];z=v@d[3:6];z=np.where(np.abs(z)<1e-6,1e-6,z);return v@d[6:9]/z*d[12]+W/2,-(v@d[9:12])/z*d[12]+H/2,z
def dirpoint(d,az,el,dist=3000.):return d[:3]+dist*np.array([math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)])
SPOTS={'pm':(342,100,384,228)}      # jewellery that pokes through the scarf: painted over with the cloth around it
def nospots(e,b):
    import cv2;from look import tone
    x0,y0,x1,y1=b;c=e[y0:y1,x0:x1].copy();g=(np.clip(tone(c[...,:3]),0,1)*255).astype(np.uint8);m=np.abs(g.astype(np.int16)-cv2.medianBlur(g,41)).max(-1)>13;m=(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)))
    n,L,S,_=cv2.connectedComponentsWithStats(m);k=np.zeros_like(m)
    for i in range(1,n):
        if S[i,4]>=6 and c[...,3][cv2.dilate((L==i).astype(np.uint8),np.ones((9,9),np.uint8))>0].min()>.985 and S[i,0]>0 and S[i,1]>0 and S[i,0]+S[i,2]<m.shape[1] and S[i,1]+S[i,3]<m.shape[0]:k[L==i]=1
    k=cv2.dilate(k,np.ones((7,7),np.uint8)).astype(np.float32)[...,None];q=0;w=0
    for sg in(4.,9.,18.):f=cv2.GaussianBlur(c[...,:3]*(1-k),(0,0),sg);v=cv2.GaussianBlur((1-k)[...,0],(0,0),sg)[...,None];u=v**2*(1/sg);q=q+f/np.maximum(v,1e-5)*u;w=w+u
    k=cv2.GaussianBlur(k[...,0],(0,0),.8)[...,None];c[...,:3]=c[...,:3]*(1-k)+q/np.maximum(w,1e-7)*k
    e[y0:y1,x0:x1]=c;return e
class Act:
    """people: a loop of pictures standing in the room"""
    def __init__(s,n):
        s.d=R+'acts/'+n+'/';s.m=m=json.load(open(s.d+'meta.json'));p,l=[np.array(v,float) for v in m['cam']];s.p=p;B=basis(p,l,m['fov'],m['h']);f,r,u,F=B[3:6],B[6:9],B[9:12],B[12];b=m['box'];at=np.array([*m['at'],m.get('z',.9)]);n_=f.copy();n_[2]=0;n_/=np.linalg.norm(n_)
        def ray(x,y):q=f+((x-.5)*m['w']/F)*r+((y-.5)*m['h']/F)*u;return p+q*((at-p)@n_)/(q@n_)
        s.o=ray(b[0],b[3]);s.ex=ray(b[1],b[3])-s.o;s.ey=ray(b[0],b[2])-s.o;s.n=m['n'];s.T=m['T'];s.z=float((at-p)@n_);s.c={};s.fl={}
    def have(s):
        if not hasattr(s,'L'):s.L=sorted(int(q[:3]) for q in os.listdir(s.d) if q.endswith('.exr') and os.path.getsize(s.d+q))
        return s.L
    def raw(s,i):
        if i not in s.c:
            import see;e=see.lay(s.d+'%03d.exr'%i);a=np.clip(e[...,3],0,1);l=e[...,:3].max(-1)/np.maximum(a,1e-4);sh=np.clip((.03-e[...,:3].max(-1))/.02,0,1);h_,w_=a.shape;wx=np.clip(np.minimum(np.arange(w_)+.5,w_-np.arange(w_)-.5)/(.10*w_),0,1);wy=np.clip(np.minimum((np.arange(h_)+.5)/(.10*h_),1),0,1);wn=(wx*wx*(3-2*wx))[None]*(wy*wy*(3-2*wy))[:,None];a=np.where(a>.93,a,a*(1-sh*(1-wn)));e[...,3]=a;e=nospots(np.ascontiguousarray(e.astype(np.float32)),SPOTS[s.d.split('/')[-2]]) if s.d.split('/')[-2] in SPOTS else e;s.c[i]=np.ascontiguousarray(e.astype(np.float32))
        return s.c[i]
    def flow(s,i,j):
        if (i,j) not in s.fl:
            import cv2;from look import tone
            def g(e):q=tone(e[...,:3]+(1-e[...,3:])*.18);return (np.clip(q@np.array([.35,.5,.15],np.float32),0,1)*255).astype(np.uint8)
            D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);s.fl[i,j]=D.calc(g(s.raw(i)),g(s.raw(j)),None)
        return s.fl[i,j]
    def at(s,t,loop=True):
        """the picture at time t: between two drawn pictures the movement is filled in"""
        L=s.have()
        if not L:return None
        x=t/s.T*s.n;x=x%s.n if loop else min(max(x,0),s.n-1)
        i=max((q for q in L if q<=x),default=None);j=min((q for q in L if q>x),default=None);x0,x1=i,j
        if i is None:i=L[-1] if loop else L[0];x0=i-s.n if loop else i
        if j is None:j=L[0] if loop else L[-1];x1=j+s.n if loop else j
        f=0. if x1<=x0 else (x-x0)/(x1-x0);A=s.raw(i)
        if f<.02 or i==j:return A
        B=s.raw(j)
        if f>.98:return B
        import cv2;h,w=A.shape[:2]
        if not hasattr(s,'XY'):s.XY=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
        X,Y=s.XY;p,q=s.flow(i,j),s.flow(j,i);a=cv2.remap(A,X-f*p[...,0],Y-f*p[...,1],cv2.INTER_LINEAR);b=cv2.remap(B,X-(1-f)*q[...,0],Y-(1-f)*q[...,1],cv2.INTER_LINEAR);return a*(1-f)+b*f
# who stands where: act, place (x,y) at time t, walking speed (m/s), mirrored, phase in the loop, light gain
def W(a,x=None,y=None,**k):return dict(a=a,x=x,y=y,**k)
DAY=(1.02,1.02,1.06);NI=(.98,.80,.62);DU=(1.02,.80,.68);DJ=(.92,.62,.86)
ACTS={'a':[W('par')],'b':[W('drummer',-1.62,15.9,g=DAY),W('boya',1.30,16.3,flip=1,ph=.3,g=DAY)],'c':[W('sis',loop=False,t0=21.6,g=(.94,.92,.90))],'d':[W('pf'),W('pm')],
 'e':[W('djman',-1.35,20.40,g=DJ,bias=.10),W('boya',-1.95,14.4,g=DJ),W('boyb',.62,14.6,flip=1,ph=.25,g=DJ),W('djs',-1.02,13.0,g=DJ),W('girla',.10,12.8,ph=.5,g=DJ)],
 'f':[W('mare',-4.0,-5.9,go=(.28,-.19),t=46.8,g=DU),W('girlb',-4.72,-7.35,go=(.28,-.10),t=46.8,g=DU),W('girlc',-2.62,-8.2,go=(.28,-.10),t=46.8,g=DU),W('drummer',-5.46,-8.75,go=(.32,-.10),t=46.8,g=DU)],
 'g':[W('girla',2.35,-6.9,go=(-.18,-.20),t=55.2,g=NI),W('boya',-.72,-7.4,go=(-.18,-.20),t=55.2,ph=.5,g=NI),W('mare',.95,-7.2,go=(-.21,-.27),t=55.2,flip=1,g=NI),W('drummer',1.92,-9.0,go=(-.18,-.15),t=55.2,flip=1,ph=.5,g=NI),W('boyb',-.10,-9.3,go=(-.18,-.15),t=55.2,g=NI)],
 'h':[W('cpl')],'i':[W('fam',g=NI)]}
EXPO={'c':(.74,.73,.74),'d':(.84,.84,.85)}
MID={'b':19.6,'e':39.6,'f':46.8,'g':55.2}
# fireworks: time, direction, height over the horizon, size (times as in the music)
FW={'g':[(51.2,-.34,.52,1.),(52.6,.02,.56,1.1),(54.0,-.20,.60,1.),(55.4,.10,.54,1.1),(56.8,-.36,.58,1.1),(58.2,-.06,.60,1.2)],'i':[(76.8,-.30,.50,1.1),(79.2,.16,.56,1.2),(80.3,-.26,.62,1.2),(81.5,.10,.48,1.1)]}
TW={'e':(.34,2.2,3.6,2.2,.3,2.4,5.2),'f':(.30,2.2,3.6,1.1,.0,2.6,5.2),'g':(.36,2.2,3.6,1.1,.0,2.6,5.2),'h':(.16,2.2,3.6,1.5,.0,2.0,3.1),'i':(.36,2.2,3.6,1.1,.0,2.6,5.2)}
PETALS={'a':[dict(box=(-1.7,1.7,-3.2,1.2,3.9),n=120,t0=10.6)],'b':[dict(box=(-3.2,2.9,5.,17.,7.),n=110)],'c':[dict(box=(-.1,1.3,3.7,4.4,2.2),n=16)],'d':[dict(box=(-.9,.9,.4,1.5,2.3),n=14)],
 'e':[dict(box=(-3.6,2.9,10.,17.,5.5),n=150,cols=(0,1,2),gain=(.9,.6,.8))],'f':[dict(box=(-7.5,-.5,-10.,-4.,5.5),n=110,gain=(1.,.78,.66))],'g':[dict(box=(-3.4,4.,-11.,-4.,5.5),n=170,cols=(0,1,2),gain=(1.,.78,.6))],
 'h':[dict(box=(-2.3,2.3,.6,3.6,4.2),n=130,cols=(2,2,0),floor=.55)],'i':[dict(box=(-3.6,3.6,-7.,-1.2,6.),n=150,cols=(0,1,2),gain=(1.,.78,.6))]}
BOARDS=[dict(n='n',t=(-1.,6.5),k=dict(first=True,y=205.)),dict(n='p',t=(11.9,16.2)),dict(n='s',t=(22.1,28.9)),dict(n='f1',t=(29.2,36.1),k=dict(y=214.)),dict(n='f2',t=(36.4,43.3)),dict(n='f3',t=(43.6,50.5)),dict(n='f4',t=(50.8,60.1)),dict(n='f5',t=(60.4,65.4)),dict(n='z',t=(77.0,99.),k=dict(y=170.))]
CUTS=((21.6,0),(28.8,1),(36.0,2),(43.2,3),(50.4,0),(60.0,1),(69.6,2))
class Film:
    def __init__(s,W=1080,H=1920,small=False):s.W,s.H,s.S=W,H,Store(small);s.A={};s.fl={}
    def act(s,n):
        if n not in s.A:
            try:s.A[n]=Act(n)
            except FileNotFoundError:s.A[n]=None
        return s.A[n]
    def layer(s,k,ly,u,d):
        W,H=s.W,s.H;n=len(SH[k]['cams']);a=min(int(u),n-2);f=u-a;w=f*f*(3-2*f);L=[(i,q) for i,q in((a,1-w),(a+1,w)) if q>.004];Zd=np.full((H,W),1e9,np.float32);P=[(s.S(f'{k}{i}_{ly}'),i,q) for i,q in L];P=[p for p in P if p[0]]
        if not P:return None,Zd
        for p,i,q in P:splat(Zd,p[1],platecam(k,i,p[1].shape[0]),d,W,H,.12)
        clean(Zd,W,H);G=0
        if ly=='0':
            M=np.zeros((H,W),np.uint8);S_=np.array([platecam(k,i,p[1].shape[0]) for p,i,q in P]);z0=s.floor(k,P);G=eng.ground(Zd,M,W,H,d,z0,16.,S_,np.array([p[1].shape for p,i,q in P],np.float64)) if z0 is not None else 0
        if ly=='0':
            SK=np.zeros((H,W),np.uint8)
            for p,i,q in P:eng.opensky(Zd,W,H,p[1],platecam(k,i,p[1].shape[0]),d,SK)
            eng.fillz(Zd,W,H,SK,round(26*W/1080)+2)
        out=np.zeros((H,W,4),np.float32);wt=np.zeros((H,W),np.float32)
        for p,i,q in P:warp(out,wt,Zd,p[0],p[1],platecam(k,i,p[1].shape[0]),d,W,H,q,.02,True)
        if G:
            for p,i,q in P:eng.mirror(out,wt,M,Zd,p[0],platecam(k,i,p[1].shape[0]),d,W,H,q)
        norm(out,wt)
        if ly=='0':eng.inpaint(out,wt,Zd,.02,round(22*W/1080)+2)
        return out,Zd
    def floor(s,k,P):
        """height of the floor at the lower edge of the still pictures (None: no flat floor there)"""
        if not hasattr(s,'fz'):s.fz={}
        for p,i,q in P:
            if (k,i) not in s.fz:
                Z=p[1];h,w=Z.shape;c=platecam(k,i,h);y=np.arange(h-6,h);v=-(y+.5-h/2)/c[12];u=(np.arange(w)+.5-w/2)/c[12];z=c[2]+Z[h-6:]*(c[5]+v[:,None]*c[11]+u[None]*c[8]);m=float(np.median(z));s.fz[k,i]=m if (np.abs(z-m)<.04).mean()>.6 else None
        L=[s.fz[k,i] for p,i,q in P];return L[0] if L[0] is not None and all(v is not None and abs(v-L[0])<.05 for v in L) else None
    def light(s,t,shot=None,people=True):
        """the picture as light values, with distances"""
        W,H=s.W,s.H;p,l,fov,k,u=PT.camera(t,shot);d=basis(p,l,fov,H);I,Z=s.layer(k,'0',u,d);q=SKYS[k];sky(I,d,np.array(q[0]),np.array(q[1]),q[2],q[3],np.array(q[4]),np.array(q[5]),NOI,t)
        if q[6]>0:s.stars(I,Z,d,q[6],t)
        return s.more(I,Z,d,k,u,t,people)
    def stars(s,I,Z,d,a,t):
        W,H=s.W,s.H;P=np.array([dirpoint(d,*q[:2]) for q in STARS]);X,Y,z=proj(d,P,W,H);g=W/1080
        for i in np.nonzero((z>0)&(X>-9)&(X<W+9)&(Y>-9)&(Y<H+9))[0]:
            b=STARS[i,2]*a*(.72+.28*math.sin(STARS[i,3]+t*(1.2+STARS[i,3]*.35)));r=g*(1.15+3.2*min(.5,STARS[i,2]));add_blob(I,Z,X[i],Y[i],1e9,r,r,np.array([.85,.92,1.])*min(1.6,9*b),0,0.,1e8)
    def more(s,I,Z,d,k,u,t,people):
        """everything that moves: gate, people, front things, lamps, petals"""
        W,H=s.W,s.H
        if k=='a':fx.daysky(I,Z,d,W,H,t);fx.gate(I,Z,d,W,H,fx.gateangle(t,*PT.GATE),fx.gateangle(t-.07,*PT.GATE),(1,1,1))
        if k=='b':fx.daysky(I,Z,d,W,H,t)
        if k=='i':      # warm light from the house, seen through the open gate
            v=(H/2-np.arange(H,dtype=np.float32)-.5)/d[12];u_=(np.arange(W,dtype=np.float32)+.5-W/2)/d[12];y=d[1]+Z*(d[4]+u_[None]*d[7]+v[:,None]*d[10]);x=d[0]+Z*(d[3]+u_[None]*d[6]+v[:,None]*d[9]);m=(Z<1e6)&(y>.35)&(np.abs(x)<4.2);z_=d[2]+Z*(d[5]+u_[None]*d[8]+v[:,None]*d[11]);m=m&(z_<3.6);g_=np.clip((y-.35)/2.5,0,1)*m;I[...,:3]*=1+g_[...,None]*np.array([1.25,.95,.55],np.float32)
        if k=='i':fx.gate(I,Z,d,W,H,88.,88.,(.60,.42,.28))
        if k in 'gi':
            for i,(t0,az,el,sz) in enumerate(FW[k]):fx.firework(I,Z,d,W,H,t,t0,az,el,i*2+1,sz)
            I[...,:3]*=np.where((Z<1e6)[...,None],fx.flashlight(t,FW[k]).astype(np.float32),1.)
        if k=='e':fx.ledwall(I,Z,d,W,H,t);L,B=fx.djlamps(t);fx.beams(I,Z,d,W,H,B)
        if people:
            for q in ACTS[k]:s.put(I,Z,d,k,q,t)
        L1,ZL=s.layer(k,'1',u,d)
        if L1 is not None:over(I,Z,L1,ZL,.03)
        if k=='e':fx.lamps(I,Z,d,L,.92)
        if k in TW:fx.twinkle(I,Z,d,t,*TW[k])
        fx.flames(I,Z,d,W,H,k,t)
        for q in PETALS.get(k,()):fx.petals(I,Z,d,W,H,t,**q)
        if k in EXPO:I[...,:3]*=np.array(EXPO[k],np.float32)
        return I,Z,d
    def put(s,I,Z,d,k,q,t):
        a=s.act(q['a'])
        if not a:return
        S=a.at((t-q['t0']) if 't0' in q else t+q.get('ph',0.)*a.T,q.get('loop',True))
        if S is None:return
        o,ex,ey=a.o,a.ex,a.ey
        if q['x'] is not None:      # a person used in more than one place: turn the card so that the film camera sees the same side
            pc=PT.camera(MID[k])[0];v=np.array([q['x']-pc[0],q['y']-pc[1]]);D=math.atan2(v[1],v[0])-math.pi/2;c,n=math.cos(D),math.sin(D);Rz=np.array([[c,-n,0],[n,c,0],[0,0,1.]]);at=np.array([*a.m['at'],0.]);P=np.array([q['x'],q['y'],0.]);o_=o-at
            if q.get('flip'):e=ex/np.linalg.norm(ex);x0=-(o_@e);o_=o_+e*(2*x0);ex=-ex
            o,ex,ey=P+Rz@o_,Rz@ex,Rz@ey
        if 'go' in q:o=o+np.array([*q['go'],0.])*(t-q['t'])
        card(I,Z,S,o,ex,ey,d,s.W,s.H,q.get('bias',1.2),np.array(s.gain(k,q,t),float),1.,True)
    def gain(s,k,q,t):return q.get('g',(1.,1.,1.))
    def picture(s,t):
        """light values of the whole picture without boards and curtain"""
        I,Z,d=s.light(t);spill(I);h=.28
        for w in(16.8,):       # petals fly past the camera while one place melts into the next
            if abs(t-w)<h:
                o=next(q for q in PT.SHOTS if (q[1] if t<w else q[2])==w);J,_,_=s.light(t,o);spill(J);k=fx.ss(-h,h,t-w);k=k if t<w else 1-k;I=I*(1-k)+J*k
            fx.burst(I,Z,d,s.W,s.H,t,w-.42)
        return I
    def dress(s,I,t,lang):
        """boards with the words, then the curtain between the scenes"""
        for q in BOARDS:
            if not any(q['t'][0]<w<=t for w,_ in CUTS):fx.board(I,s.W,s.H,t,q['n']+'_'+lang,q['t'][0],q['t'][1],**q.get('k',{}))      # the board stays behind in its own scene
        for w,m in CUTS:fx.curtain(I,s.W,s.H,t,w,m)
        return I
    def words(s,t):return any(q['t'][0]<=t<=q['t'][1]+.56 and not any(q['t'][0]<w<=t for w,_ in CUTS) for q in BOARDS)      # is a board in the picture?
    def frame(s,t,lang='en'):
        I=s.picture(t);s.dress(I,t,lang);return s.tone(I,t)
    def tone(s,I,t):out=np.empty((s.H,s.W,3),np.uint8);finish(I,out,.14,int(t*1000)+1,1.,0.);return out
if __name__=='__main__':
    # python film.py out.jpg width small(0/1) cols t t t ...
    from PIL import Image
    out,w,sm,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);T=[float(q) for q in sys.argv[5:]];F=Film(w,round(w*16/9),bool(sm));I=[]
    for t in T:t0=time.time();I.append(Image.fromarray(F.frame(t,os.environ.get('L','en'))));print(t,round(time.time()-t0,2),'s')
    a,b=I[0].size;S=Image.new('RGB',(cols*a,-(-len(I)//cols)*b))
    for i,m in enumerate(I):S.paste(m,(i%cols*a,i//cols*b))
    S.save(out,quality=93)
