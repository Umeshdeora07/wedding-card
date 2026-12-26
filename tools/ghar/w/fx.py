# moving things of the film: gate leaves, flames, petals, DJ wall and lamps, fireworks, kites, curtain, boards
import sys,os,json,math;sys.path.insert(0,'/tmp/ghar/w')
import numpy as np,cv2
from numba import njit
from eng import add_blob,blit,card
R='/tmp/ghar/film/'
def ss(a,b,x):
    t=min(1.,max(0.,(x-a)/(b-a)));return t*t*(3-2*t)
def load(p):
    import see;return np.ascontiguousarray(see.lay(R+p).astype(np.float32))
def mips(a,n=5):
    L=[a]
    for i in range(n-1):a=np.ascontiguousarray(cv2.resize(a,(max(1,a.shape[1]//2),max(1,a.shape[0]//2)),interpolation=cv2.INTER_AREA));L.append(a)
    return L
@njit(fastmath=True,cache=True)
def cell(I,ZI,S,cx,cy,n,X,Y,z,r,ca,sa,squash,alpha,g0,g1,g2,bias):
    """one petal: cell (cx,cy) of a sheet with n-pixel cells, half size r on the film picture, turned by ca,sa"""
    H,W=I.shape[:2];R_=r*1.42
    for y in range(max(0,int(Y-R_)),min(H,int(Y+R_)+2)):
        for x in range(max(0,int(X-R_)),min(W,int(X+R_)+2)):
            if ZI[y,x]<z-bias:continue
            a=x+.5-X;b=(y+.5-Y)/squash;u=(a*ca+b*sa)/r;v=(-a*sa+b*ca)/r
            if u<-1 or u>1 or v<-1 or v>1:continue
            px=min(max((u*.5+.5)*n-.5,0.),n-1.001);py=min(max((v*.5+.5)*n-.5,0.),n-1.001);i=int(px);j=int(py);fx=px-i;fy=py-j;i+=cx*n;j+=cy*n
            k0=(1-fx)*(1-fy);k1=fx*(1-fy);k2=(1-fx)*fy;k3=fx*fy;c=(k0*S[j,i,3]+k1*S[j,i+1,3]+k2*S[j+1,i,3]+k3*S[j+1,i+1,3])*alpha
            if c<=.002:continue
            I[y,x,0]=I[y,x,0]*(1-c)+(k0*S[j,i,0]+k1*S[j,i+1,0]+k2*S[j+1,i,0]+k3*S[j+1,i+1,0])*alpha*g0
            I[y,x,1]=I[y,x,1]*(1-c)+(k0*S[j,i,1]+k1*S[j,i+1,1]+k2*S[j+1,i,1]+k3*S[j+1,i+1,1])*alpha*g1
            I[y,x,2]=I[y,x,2]*(1-c)+(k0*S[j,i,2]+k1*S[j,i+1,2]+k2*S[j+1,i,2]+k3*S[j+1,i+1,2])*alpha*g2
@njit(fastmath=True,cache=True)
def stamp(I,ZI,S,X,Y,r,ca,sa,z,bias,alpha):
    """a small flat picture with its middle at X,Y (half width r)"""
    H,W=I.shape[:2];sh,sw=S.shape[:2];R_=r*1.45*max(1.,sh/sw)
    for y in range(max(0,int(Y-R_)),min(H,int(Y+R_)+2)):
        for x in range(max(0,int(X-R_)),min(W,int(X+R_)+2)):
            if ZI[y,x]<z-bias:continue
            a=x+.5-X;b=y+.5-Y;px=(a*ca+b*sa)/r*sw/2+sw/2-.5;py=(-a*sa+b*ca)/r*sw/2+sh/2-.5
            if px<0 or py<0 or px>=sw-1.001 or py>=sh-1.001:continue
            i=int(px);j=int(py);fx=px-i;fy=py-j;k0=(1-fx)*(1-fy);k1=fx*(1-fy);k2=(1-fx)*fy;k3=fx*fy;c=(k0*S[j,i,3]+k1*S[j,i+1,3]+k2*S[j+1,i,3]+k3*S[j+1,i+1,3])*alpha
            for q in range(3):I[y,x,q]=I[y,x,q]*(1-c)+(k0*S[j,i,q]+k1*S[j,i+1,q]+k2*S[j+1,i,q]+k3*S[j+1,i+1,q])*alpha
@njit(fastmath=True,cache=True)
def lamps(I,ZI,d,L,amb):
    """moving lamps: every place in the picture gets the light of the cones that hit it. L rows: place 3, direction 3, cos inner, cos outer, colour 3, distance of full light"""
    H,W=I.shape[:2];D=d[12]
    for y in range(H):
        v=-(y+.5-H/2)/D
        for x in range(W):
            z=ZI[y,x]
            if z>1e6:continue
            u=(x+.5-W/2)/D;p0=d[0]+z*(d[3]+u*d[6]+v*d[9]);p1=d[1]+z*(d[4]+u*d[7]+v*d[10]);p2=d[2]+z*(d[5]+u*d[8]+v*d[11]);a0=a1=a2=amb
            for k in range(L.shape[0]):
                q=L[k];e0=p0-q[0];e1=p1-q[1];e2=p2-q[2];l=math.sqrt(e0*e0+e1*e1+e2*e2)+1e-6;c=(e0*q[3]+e1*q[4]+e2*q[5])/l
                if c<=q[7]:continue
                s=min(1.,(c-q[7])/(q[6]-q[7]));s=s*s*(3-2*s)*min(1.6,(q[11]/l)**2);a0+=s*q[8];a1+=s*q[9];a2+=s*q[10]
            m=max(I[y,x,0]*a0,I[y,x,1]*a1,I[y,x,2]*a2)
            if m>.42:      # light clothes take the colour but never burn out
                b=max(I[y,x,0],I[y,x,1],I[y,x,2])*amb;q_=max(b,.42+(m-.42)/(1+(m-.42)/.34))/m;a0*=q_;a1*=q_;a2*=q_
            I[y,x,0]*=a0;I[y,x,1]*=a1;I[y,x,2]*=a2
@njit(fastmath=True,cache=True)
def beam(I,ZI,X0,Y0,z0,w0,X1,Y1,z1,w1,r,g,b):
    """a soft shaft of light from lamp to target"""
    H,W=I.shape[:2];dx=X1-X0;dy=Y1-Y0;l=math.sqrt(dx*dx+dy*dy)+1e-6;ux=dx/l;uy=dy/l;m=max(w0,w1)*1.6
    for y in range(max(0,int(min(Y0,Y1)-m)),min(H,int(max(Y0,Y1)+m)+1)):
        for x in range(max(0,int(min(X0,X1)-m)),min(W,int(max(X0,X1)+m)+1)):
            a=((x-X0)*ux+(y-Y0)*uy)/l
            if a<0 or a>1:continue
            z=1/((1-a)/z0+a/z1)
            if ZI[y,x]<z-.25:continue
            c=abs((x-X0)*uy-(y-Y0)*ux)/(w0+(w1-w0)*a)
            if c>1.6:continue
            q=math.exp(-2.2*c*c)*(1-a)**1.15*(w0/(w0+(w1-w0)*a))**.45*min(1.,a*30);I[y,x,0]+=q*r;I[y,x,1]+=q*g;I[y,x,2]+=q*b
@njit(fastmath=True,cache=True)
def twinkle(I,ZI,d,t,amt,lo,hi,kx,ky,kz,w):
    """strings of lamps: a wave of light runs through them; only very bright spots change"""
    H,W=I.shape[:2];D=d[12]
    for y in range(H):
        v=-(y+.5-H/2)/D
        for x in range(W):
            m=max(I[y,x,0],I[y,x,1],I[y,x,2]);z=ZI[y,x]
            if m<lo or z>1e6:continue
            u=(x+.5-W/2)/D;p0=d[0]+z*(d[3]+u*d[6]+v*d[9]);p1=d[1]+z*(d[4]+u*d[7]+v*d[10]);p2=d[2]+z*(d[5]+u*d[8]+v*d[11]);k=min(1.,(m-lo)/(hi-lo));f=1+k*amt*(math.sin(kx*p0+ky*p1+kz*p2-w*t)-.25)
            for c in range(3):I[y,x,c]*=f
@njit(fastmath=True,cache=True)
def streak(I,ZI,X0,Y0,X1,Y1,w,r,g,b,z,bias):
    """a glowing line, bright at its head (X1,Y1)"""
    H,W=I.shape[:2];dx=X1-X0;dy=Y1-Y0;l2=dx*dx+dy*dy+1e-6;m=3*w
    for y in range(max(0,int(min(Y0,Y1)-m)),min(H,int(max(Y0,Y1)+m)+2)):
        for x in range(max(0,int(min(X0,X1)-m)),min(W,int(max(X0,X1)+m)+2)):
            if ZI[y,x]<z-bias:continue
            a=min(1.,max(0.,((x+.5-X0)*dx+(y+.5-Y0)*dy)/l2));ex=x+.5-X0-a*dx;ey=y+.5-Y0-a*dy;q=math.exp(-1.2*(ex*ex+ey*ey)/(w*w))*(.12+.88*a*a);I[y,x,0]+=q*r;I[y,x,1]+=q*g;I[y,x,2]+=q*b
def proj(d,P,W,H):
    v=np.asarray(P,float)-d[:3];z=v@d[3:6];z=np.where(np.abs(z)<1e-6,1e-6,z);return v@d[6:9]/z*d[12]+W/2,-(v@d[9:12])/z*d[12]+H/2,z
# ---- the gate
GL={}
def gate(I,Z,d,W,H,a,b,gain):
    """two leaves turning on their hinges; a,b: angles of the left and the right leaf in degrees"""
    if not GL:GL['L']=mips(load('bits/gateL_day.exr'),4);GL['R']=mips(load('bits/gateR_day.exr'),4)
    dist=max(1.,.1-d[1]);need=4.27*d[12]/dist;k=0
    while k<3 and GL['L'][k+1].shape[0]>need*1.05:k+=1
    for s,S,q in((-1,GL['L'][k],a),(1,GL['R'][k],b)):
        q=math.radians(q);c,n=math.cos(q),math.sin(q);h=np.array([s*1.726,.10,4.27]);al=np.array([-s*c,n,0.])       # from the hinge towards the middle
        e=al*1.74;o=h if s<0 else h+e;ex=e if s<0 else -e;sh=.52+.48*abs(c)**1.3;g=np.array(gain)*sh
        card(I,Z,S,o,ex,np.array([0,0,-4.27]),d,W,H,.02,g.astype(float),1.,True)
def gateangle(t,t0,t1):
    """heavy leaves: slow at first, then they swing and come to rest"""
    x=(t-t0)/(t1-t0)
    if x<=0:return 0.
    x=min(x,1.6);e=ss(0,1,x)**1.15;return 88.*e+(1.6*math.sin((x-1)*9)*math.exp(-(x-1)*5) if x>1 else 0.)
# ---- flames
FLC={}
def flames(I,Z,d,W,H,k,t,gain=1.):
    if k not in FLC:FLC[k]=np.array(json.load(open(R+f'plates/{k}_fl.json'))).reshape(-1,4)
    P=FLC[k];g=W/1080
    if not len(P):return
    h=.026*P[:,3];Q=P[:,:3].copy();Q[:,2]+=h*.9;X,Y,z=proj(d,Q,W,H)
    for i in np.nonzero((z>.25)&(X>-60)&(X<W+60)&(Y>-60)&(Y<H+60))[0]:
        fl=1+.10*math.sin(t*11.3+i*2.1)+.07*math.sin(t*17.9+i*4.7);ry=max(.9*g,h[i]*fl*d[12]/z[i]);rx=max(.8*g,ry*.46)
        add_blob(I,Z,X[i],Y[i],z[i],ry*2.4,ry*2.4,np.array([.42,.20,.05])*gain*fl,0,0.,.10);add_blob(I,Z,X[i],Y[i],z[i],rx,ry,np.array([1.,.72,.30])*gain,1,t*9+i*1.7,.10)
# ---- petals
PM=[]
def petals(I,Z,d,W,H,t,box,n,t0=-9.,t1=1e9,seed=1,v=.78,size=.072,cols=(0,1),gain=(1,1,1),floor=0.):
    """petals falling in the box x0,x1,y0,y1,ztop; each falls, sways, lies on the ground for a moment and begins again"""
    if not PM:PM.extend(mips(load('bits/petals.exr'),6))
    r=np.random.default_rng(seed);x0,x1,y0,y1,zt=box;L=[]
    for i in range(n):
        a=r.random(12);T=(zt-floor)/(v*(.8+.4*a[0]));C=T+1.3;p=t0+a[1]*C if t0>-9 else -a[1]*C;j=math.floor((t-p)/C)
        if j<0 or p+j*C>t1:continue
        b=np.random.default_rng([seed,i,j+7]).random(4);e=t-p-j*C;f=min(e,T);land=e>T;w=2*math.pi*(.35+.45*a[2]);x=x0+(x1-x0)*b[0]+.20*math.sin(w*f+6.3*a[3])*(1-.0*land);y=y0+(y1-y0)*b[1]+.16*math.sin(w*.83*f+6.3*a[4]);z=zt-(zt-floor)*f/T+.05*math.sin(2*w*f)*(not land)
        L.append((x,y,max(z,floor+.012),(a[5]*16+f*(9+16*a[6]))%16,6.28*a[7]+f*(a[8]-.5)*3.5,cols[int(a[9]*len(cols))],size*(.75+.5*a[10]),min(1.,e/.25)*min(1.,(C-e)/.4),.42 if land else 1.))
    draw(I,Z,d,W,H,L,gain)
def draw(I,Z,d,W,H,L,gain,bias=.03):
    if not L:return
    A=np.array(L);X,Y,z=proj(d,A[:,:3],W,H);o=np.argsort(-z)
    for i in o:
        if z[i]<.18 or X[i]<-300 or X[i]>W+300 or Y[i]<-300 or Y[i]>H+300:continue
        rr=A[i,6]*.5*1.35*d[12]/z[i];k=0
        while k<5 and 128>>(k+1)>=rr*2:k+=1
        q=1. if rr>.8 else (rr/.8)**2;rr=max(rr,.8);cell(I,Z,PM[k],int(A[i,3])%16,int(A[i,5]),128>>k,X[i],Y[i],z[i],rr,math.cos(A[i,4]),math.sin(A[i,4]),A[i,8],A[i,7]*q,gain[0],gain[1],gain[2],bias)
def burst(I,Z,d,W,H,t,t0,n=260,seed=5,cols=(0,1,2)):
    """a cloud of petals thrown at the guests: it flies past the camera"""
    if not PM:PM.extend(mips(load('bits/petals.exr'),6))
    e=t-t0
    if e<0 or e>1.5:return
    r=np.random.default_rng(seed);a=r.random((n,9));z=3.4*(1-e*(1.0+.9*a[:,0]))-.6*a[:,1]+1.0*a[:,2];s=.22+e*1.05;X=(a[:,3]-.5)*s*1.9;Y=(a[:,4]-.5)*s*2.4+.25*e-.35*e*e;P=d[:3]+z[:,None]*d[3:6]+X[:,None]*d[6:9]+Y[:,None]*d[9:12]
    L=[(*P[i],(a[i,5]*16+e*22*(.6+a[i,6]))%16,6.28*a[i,7]+e*3*(a[i,8]-.5),cols[i%len(cols)],.085,min(1.,e/.12)*min(1.,max(0.,z[i]-.2)/.25),1.) for i in range(n) if z[i]>.2];draw(I,np.full_like(Z,1e9),d,W,H,L,(1.05,1.05,1.05),1e9)
# ---- the DJ's wall of light, his lamps
COL=np.array([[1.,.045,.29],[1.,.19,.03],[1.,.62,.03],[.05,.74,.25],[.03,.45,1.],[.25,.10,1.]])
LED={}
def ledwall(I,Z,d,W,H,t):
    if 'h' not in LED:LED['h']=np.load(R+'led.npy')
    h=LED['h'];f=t*30-LED.get('f0',1080);i=int(min(max(f,0),len(h)-1));C=16;S=np.zeros((12*C,19*C,4),np.float32);n=(int(t/2.4)%3)
    for x in range(19):
        c=COL[(int(x*6/19)+n)%6]
        for j in range(12):
            if j<h[i,x]*12:
                q=1.7*(1. if j<h[i,x]*12-1 else .55)*(.8+.2*(j%2));S[(11-j)*C+3:(11-j)*C+14,x*C+2:x*C+14,:3]=c*q+.05;S[(11-j)*C+3:(11-j)*C+14,x*C+2:x*C+14,3]=1
    x0,x1=-3.55,.95;card(I,Z,S,np.array([x0,20.93,.45+12*.205-.03]),np.array([x1-x0,0,0.]),np.array([0,0,-12*.205]),d,W,H,.05,np.ones(3),1.,False)
def djlamps(t,x0=-3.2,x1=1.0):
    """six lamps over the stage; they turn with the beat and change colour"""
    b=(t-36.)/.6;L=[];B=[];pu=math.exp(-(b%1)*2.2)
    for i in range(6):
        x=x0+(x1-x0)*i/5;p=np.array([x,18.86,2.62]);a=2*math.pi*(b/8+i/6.);tx=x+1.9*math.sin(a+i*.9);ty=13.2+2.4*math.cos(a*.75+i);T=np.array([tx,ty,0.05]);v=T-p;l=np.linalg.norm(v);c=COL[(i+int(b//4))%6]*(.55+.45*pu)
        L.append([*p,*(v/l),math.cos(.070),math.cos(.16),*(c*2.6+.15),7.0]);B.append((p,T,c))
    return np.array(L,float),B
def beams(I,Z,d,W,H,B,k=.32):
    for p,T,c in B:
        X,Y,z=proj(d,np.stack([p,T]),W,H)
        if z.min()<.6:continue
        q=c/c.max()*k*(.35+.65*c.max());beam(I,Z,X[0],Y[0],z[0],.06*d[12]/z[0],X[1],Y[1],z[1],.62*d[12]/z[1],q[0],q[1],q[2])
# ---- fireworks
FIRE=((1.,.62,.16),(1.,.14,.30),(.35,.85,1.),(1.,.80,.40),(.55,1.,.35),(1.,.35,.85))
def firework(I,Z,d,W,H,t,t0,az,el,seed,size=1.,dist=60.):
    """rocket, then a ball of sparks with tails that sink and go out; stands in the open sky"""
    e=t-t0;c0=d[:3]+dist*np.array([math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)]);g=W/1080
    if -.55<e<0:
        x=(e+.55)/.55;a=c0-np.array([0,0,(1-x)**1.6*26.]);b=c0-np.array([0,0,(1-max(0,x-.10))**1.6*26.]);X,Y,z=proj(d,np.stack([b,a]),W,H)
        if z.min()>1:streak(I,Z,X[0],Y[0],X[1],Y[1],2.0*g,2.2,1.5,.7,1e9,1e8)
        return
    if e<0 or e>2.3:return
    r=np.random.default_rng(seed);n=110;q=r.normal(size=(n,3));q/=np.linalg.norm(q,axis=1)[:,None];v=q*(9.5*size)*(.86+.14*r.random(n))[:,None];k=2.1
    def pos(e_):return c0+v*((1-math.exp(-k*e_))/k)-np.array([0,0,1.6])*e_*e_*.9
    A,B=pos(max(0.,e-.16-.10*e)),pos(e);X0,Y0,z0=proj(d,A,W,H);X1,Y1,z1=proj(d,B,W,H);f=math.exp(-e*1.35)*min(1.,max(0.,(2.3-e)/.6));C=np.array(FIRE[seed%6]);C2=np.array(FIRE[(seed+3)%6]);w0=1.7*g
    if e<.12:X,Y,z=proj(d,c0[None],W,H);add_blob(I,Z,X[0],Y[0],1e9,90*g,90*g,np.array([1.4,1.2,.9])*(1-e/.12),0,0.,1e8)
    tw=r.random(n)
    for i in range(n):
        s=f*(1. if e<.9 else (.45+.55*(math.sin(40*e+60*tw[i])>-.2)));c=(C if i%4 else C2)*2.6*s+.35*s*max(0,1-e*2)
        streak(I,Z,X0[i],Y0[i],X1[i],Y1[i],w0,c[0],c[1],c[2],1e9,1e8)
def flashlight(t,F):
    """how the bursts light up house and people"""
    g=np.ones(3)
    for i,(t0,*_) in enumerate(F):
        e=t-t0
        if 0<=e<1.6:g=g+np.array(FIRE[(i*2+1)%6])*.20*math.exp(-e*2.6)*min(1,e/.05)
    return g
# ---- kites and birds in the sky of the day
SPR={}
def sprites():
    def poly(S,P,c):
        m=np.zeros(S.shape[:2],np.uint8);cv2.fillPoly(m,[np.round(np.array(P)*16).astype(np.int32)],255,cv2.LINE_AA,4);a=m.astype(np.float32)/255
        for i in range(3):S[...,i]=S[...,i]*(1-a)+a*c[i]
        S[...,3]=S[...,3]*(1-a)+a
    for n,(c1,c2) in dict(k0=((.95,.10,.12),(1.,.72,.05)),k1=((.02,.36,.75),(1.,.86,.30)),k2=((.85,.05,.38),(.98,.95,.90))).items():
        S=np.zeros((512,384,4),np.float32);poly(S,[(192,20),(364,170),(192,340),(20,170)],c1);poly(S,[(192,20),(364,170),(192,170)],c2);poly(S,[(192,340),(20,170),(192,170)],c2);poly(S,[(192,318),(236,392),(148,392)],c1);poly(S,[(189,20),(195,20),(195,340),(189,340)],(.30,.16,.05));poly(S,[(20,167),(364,167),(364,173),(20,173)],(.30,.16,.05))
        for i in range(5):poly(S,[(192+10*math.sin(i*1.2)-3,392+22*i),(192+10*math.sin(i*1.2)+5,392+22*i),(192+10*math.sin(i*1.2+1.2)+5,416+22*i),(192+10*math.sin(i*1.2+1.2)-3,416+22*i)],c2)
        SPR[n]=mips(cv2.GaussianBlur(S,(0,0),1.),5)
    for f in range(8):
        S=np.zeros((160,320,4),np.float32);w=math.sin(2*math.pi*f/8);c=(.10,.12,.17)
        for s in(-1,1):x=lambda q:160+s*q;poly(S,[(x(0),78),(x(45),78-34*w-10),(x(95),80-52*w+4),(x(140),84-46*w+26*(w<0)+10),(x(92),92-46*w+6),(x(45),90-28*w),(x(0),92)],c)
        poly(S,[(160+18*math.cos(a),84+9*math.sin(a)) for a in np.linspace(0,6.28,24)],c);SPR['b%d'%f]=mips(cv2.GaussianBlur(S,(0,0),1.),4)
def spr(I,Z,d,W,H,n,P,size,rot=0.,alpha=1.):
    if not SPR:sprites()
    X,Y,z=proj(d,np.asarray(P,float)[None],W,H)
    if z[0]<1:return
    r=size/2*d[12]/z[0];M=SPR[n];k=0
    while k<len(M)-1 and M[k+1].shape[1]>=2*r:k+=1
    if r>.6:stamp(I,Z,M[k],X[0],Y[0],r,math.cos(rot),math.sin(rot),1e9,1e8,alpha)
def daysky(I,Z,d,W,H,t):
    for i,(n,x,y,z,s) in enumerate((('k0',-16.,30.,26.,1.5),('k1',3.,40.,33.,1.6),('k2',-7.,55.,45.,1.9))):
        a=t*(.55+.12*i)+i*2;P=(x+1.8*math.sin(a),y,z+1.1*math.sin(1.7*a+1));spr(I,Z,d,W,H,n,P,s*1.5,.25*math.cos(a)+.12*math.sin(2.3*a))
    for i in range(7):
        s=t*2.6+i*.9;P=(-34+3.1*s+(i%3)*1.3-abs(i-3)*1.6,46+2*i,24+1.1*math.sin(s*.35+i)+.9*abs(i-3)+.10*s);spr(I,Z,d,W,H,'b%d'%(int(t*20+i*3)%8),P,1.15,-.10)
# ---- curtain of marigold strings between two scenes
CU=[]
def curtain(I,W,H,t,tc,mode,close=.46,open_=.50):
    """mode 0: closes and opens from both sides; 1: falls from above, opens to both sides; 2: runs through from the left; 3: from the right"""
    e=t-tc
    if e<-close or e>open_ or not os.path.exists(R+'bits/curtain.exr'):return
    if not CU:CU.extend(mips(load('bits/curtain.exr'),3))
    k=1 if W<700 else 0;S=CU[k];sh,sw=S.shape[:2];g=W/1080;s=1080/1380.*1.0;cw=2650.*sw/sh;m=sw/(cw*s*g)  # picture pixels for one film pixel
    a=ss(-close,-.05,e) if e<0 else 1.;b=ss(.05,open_,e) if e>0 else 0.;sway=.05*math.sin(e*7)
    def half(x0,x1,dx,dy,lag):
        """columns x0..x1 of the picture, moved by dx,dy film pixels; lag: the lower end comes later"""
        P=S[:,int(x0*sw):int(x1*sw)].copy() if (x0,x1)!=(0,1) else S;cx=(W-cw*s*g)/2;M=np.array([[m,lag*m,-(cx+dx)*m-int(x0*sw)-lag*m*H*.5*0],[0,m,-dy*m]],float);blit(I,P,M,1.,1.)
    w=cw*s*g
    if mode in(0,1) and e>0:half(0,.5,-b*w*.56,0,.34*math.sin(math.pi*b)+sway);half(.5,1,b*w*.56,0,-.34*math.sin(math.pi*b)+sway)
    elif mode==0:half(0,.5,-(1-a)*w*.56,0,-.30*math.sin(math.pi*a)+sway);half(.5,1,(1-a)*w*.56,0,.30*math.sin(math.pi*a)+sway)
    elif mode==1:half(0,1,0,-(1-a)*H*1.16,sway)
    else:
        q=1 if mode==2 else -1;x=(-(1-a)+b)*q;half(0,1,x*(w*.5+W*.62),0,(.26*math.sin(math.pi*(a if e<0 else b)))*q+sway)
# ---- boards
BD={}
def board(I,W,H,t,n,t0,t1,y=250.,first=False,stay=False,gain=1.,scale=1.):
    """a painted board on two strings of flowers: it comes down, swings a little and goes up again; y: its upper edge (film pixels of 1920)"""
    if t<t0 or t>t1+.55:return
    if n not in BD:
        while len(BD)>3:BD.pop(next(iter(BD)))
        e=load('boards/'+n+'.exr');a=e[...,3];h,w=a.shape;q=cv2.resize(a,(w//4,h//4),interpolation=cv2.INTER_AREA);q=cv2.GaussianBlur(np.pad(q,30),(0,0),7.);S=np.zeros((*q.shape,4),np.float32);S[...,3]=q;BD[n]=(mips(e,3),np.ascontiguousarray(S))
    M,Sh=BD[n];g=W/1080;w=M[0].shape[1];p=w/1040./scale;k=0;f=p/g
    while k<2 and f>=1.8:k+=1;f/=2
    x=t-t0;drop=0. if first else -(y+M[0].shape[0]/p)*math.exp(-6.2*x)*math.cos(6.4*x);th=math.radians(.40*math.sin(1.75*t+.6)+(0. if first else 2.0*math.exp(-1.5*x)*math.sin(4.3*x)))
    if t>t1:u=(t-t1)/.55;drop-=(y+M[0].shape[0]/p)*u*u*(1.25-.25*u);th+=math.radians(1.2*u)
    c,s=math.cos(th),math.sin(th);X0,Y0=540*g,-520*g      # pivot far above the picture
    def put(S,f,ox,oy,pad,alpha,gn):
        """film pixel -> picture pixel: turn round the pivot, then scale"""
        tx,ty=S.shape[1]/2.,430*p*(f/(p/g))+pad;Y=(y+drop)*g+oy-Y0
        A=np.array([[c,s],[-s,c]])*f;b=np.array([tx,ty])-A@np.array([X0+ox,Y0])-np.array([0,Y*f]);blit(I,S,np.array([[A[0,0],A[0,1],b[0]],[A[1,0],A[1,1],b[1]]],float),alpha,gn)
    put(Sh,p/g/4,14*g,26*g,30.,.42,0.);put(M[k],f,0,0,0.,1.,gain)
