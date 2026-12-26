# hair, odhni, skirts, saree, jewellery, puja thali
import numpy as np,mh
from rig import *
from dress import *
from parts import *
from cast import *
EARM=np.linalg.norm(mh.T[mh.TN['ears/l-ear-size-big']].astype(float),axis=1)+np.linalg.norm(mh.T[mh.TN['ears/r-ear-size-big']].astype(float),axis=1)>0
def raymax(T,o,D,ch=400):
    """distance along each direction D from o to the outermost hit on the triangles T"""
    a=T[:,0]-o;e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0];out=np.full(len(D),np.nan)
    for k in range(0,len(D),ch):
        d=D[k:k+ch][:,None];p=np.cross(d,e2[None]);det=(p*e1[None]).sum(-1);det=np.where(np.abs(det)<1e-12,1e-12,det);s=-a[None];u=(s*p).sum(-1)/det;q=np.cross(s,e1[None]);v=(d*q).sum(-1)/det;t=(e2[None]*q).sum(-1)/det;t=np.where((u>=-1e-5)&(v>=-1e-5)&(u+v<=1+1e-5)&(t>0),t,-1);m=t.max(1);out[k:k+ch]=np.where(m>0,m,np.nan)
    return out
def skull(d):
    if hasattr(d,'sk'):return d.sk
    f=mh.faces('body');f=f[(wH[f].min(1)>.5)&~EARM[f].any(1)];t=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);T=d.V[t];y=d.r.eyes[0][0][1];c=np.array([0,y+.42,.30]);nu,nv=72,37;az=np.linspace(-np.pi,np.pi,nu,endpoint=False);el=np.linspace(-np.pi/2,np.pi/2,nv);D=np.array([[np.cos(e)*np.sin(a),np.sin(e),np.cos(e)*np.cos(a)] for e in el for a in az]);R=raymax(T,c,D).reshape(nv,nu)
    # fill the holes (ears, neck) from the neighbours
    for _ in range(60):
        n=np.isnan(R)
        if not n.any():break
        P=np.pad(R,((1,1),(0,0)),'edge');s=np.stack([P[:-2],P[2:],np.roll(R,1,1),np.roll(R,-1,1)]);m=np.nanmean(s,0) if True else 0;R=np.where(n,m,R)
    from scipy.ndimage import median_filter,gaussian_filter
    Rm=median_filter(np.pad(R,((3,3),(0,0)),'edge'),(7,9),mode='wrap')[3:-3];R=np.clip(R,Rm*.94,Rm*1.05);R=gaussian_filter(R,(.8,.9),mode=('nearest','wrap'));d.sk=(c,R,nu,nv);return d.sk
def onskull(d,D,off=0.):
    """points on the skull (without ears) in the directions D"""
    c,R,nu,nv=skull(d);D=nrm(np.asarray(D,float));az=np.arctan2(D[...,0],D[...,2]);el=np.arcsin(np.clip(D[...,1],-1,1));x=((az+np.pi)/(2*np.pi)*nu)%nu;y=np.clip((el+np.pi/2)/np.pi*(nv-1),0,nv-1.0001);i=x.astype(int)%nu;j=y.astype(int);fx=x-np.floor(x);fy=y-j;r=(R[j,i]*(1-fx)+R[j,(i+1)%nu]*fx)*(1-fy)+(R[j+1,i]*(1-fx)+R[j+1,(i+1)%nu]*fx)*fy
    return c+D*(r+off)[...,None]
def slerp(a,b,t):
    a,b=nrm(a),nrm(b);o=np.arccos(np.clip((a*b).sum(-1),-1,1))[...,None,None];t=t[...,:,None];return (np.sin((1-t)*o)*a[...,None,:]+np.sin(t*o)*b[...,None,:])/np.maximum(np.sin(o),1e-6)
def spline(P,t):
    """smooth curve through the points P (k x 3) at t in 0..1"""
    from scipy.interpolate import CubicSpline as C
    P=np.asarray(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return C(s/s[-1],P)(t)
def combed(d,mat,n=1500,part=0.,front=50,back=158,ends=((.86,.10,-.22),(.55,-.42,-.80)),lift=(.03,.13),r=.020,seed=3,np_=14,name='hair',side=(1,-1),wave=.02,full=False):
    """hair parted in the middle and combed back over the ears. returns the strands' ends too"""
    R=np.random.default_rng(seed);S=[]
    for sd in side:
        m=n//len(side);a=R.random(m)**.85;e=np.radians(front+(back-front)*a);px=sd*.022+part;s0=np.stack([np.full(m,px)+sd*R.random(m)*.02,np.sin(e),np.cos(e)],1);g=np.array(ends[0])*(1-a[:,None])+np.array(ends[1])*a[:,None];g=g*[sd,1,1]+R.normal(size=(m,3))*.035
        t=np.linspace(0,1,np_)[None]*np.ones((m,1));Dv=slerp(s0,g,t);h=lift[0]+(lift[1]-lift[0])*np.sin(np.pi*np.clip(t*.8+.05,0,1))+R.random((m,1))*.045+wave*np.sin(t*9+a[:,None]*25);S.append(onskull(d,Dv,h))
    S=np.concatenate(S)
    if full:return S
    return d.hair(name,S,np.linspace(1,.75,np_)[None]*r,mat,only='head')
def scalp(d,mat,front=47,off=.03,name='scalp',low=-.35):
    """dark cap under the hair so that no skin shows through"""
    nu,nv=72,26;az=np.linspace(-np.pi,np.pi,nu,endpoint=False);D=[]
    for j in range(nv):
        for a in az:
            f=max(0,np.cos(a));lo=np.radians(-28+(front+28)*f**1.1 if abs(np.degrees(a))<92 else -28);e=lo+(np.pi/2-lo)*j/(nv-1);D.append([np.cos(e)*np.sin(a),np.sin(e),np.cos(e)*np.cos(a)])
    v=onskull(d,np.array(D),off*np.repeat(np.minimum(1,np.arange(nv)/2.5),nu)-.012);return d.add(name,v,grid(nu,nv),mat,only='head')
def lock(d,mat,path,rad,n=1400,r=.020,seed=5,m=30,flat=.72,waves=(.07,2.2),name='lock',bind=None,start=None,core=None,tail=.35,face=None):
    """a long lock of hair along a path; rad: radius at the path's points; start: strands to continue from (their ends)"""
    from scipy.interpolate import CubicSpline as C
    R=np.random.default_rng(seed);P=np.asarray(path,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s/=s[-1];t=np.linspace(0,1,m);c=C(s,P)(t);rr=np.interp(t,s,rad);tg=nrm(np.gradient(c,axis=0));b=nrm(np.cross(tg,[0,0,1.] if face is None else face));nn=np.cross(b,tg)
    a=R.random(n)*2*np.pi;q=np.sqrt(R.random(n))*.96+.04;u,v=np.cos(a)*q,np.sin(a)*q*flat;ph=np.floor(R.random(n)*7)*.9;ln=1-tail*R.random(n)**2;tt=t[None]*ln[:,None];ci=np.stack([np.interp(tt,t,c[:,k]) for k in range(3)],-1);bi=nrm(np.stack([np.interp(tt,t,b[:,k]) for k in range(3)],-1));ni=nrm(np.stack([np.interp(tt,t,nn[:,k]) for k in range(3)],-1));ri=np.interp(tt,t,rr)[...,None]
    w=waves[0]*np.sin(tt*2*np.pi*waves[1]+ph[:,None])*smooth(.1,.5,tt);S=ci+bi*(u[:,None,None]*ri+w[...,None])+ni*(v[:,None,None]*ri+.5*w[...,None]*np.cos(ph)[:,None,None])
    p=d.hair(name,S,(np.linspace(1,.45,m)[None]*r*(.8+.5*R.random((n,1)))),mat)
    if core is not None:
        cv,cf,_=tube(c[:-4],rr[:-4]*.80,14,flat=flat);k=d.add(name+'core',cv,cf,core);return p,k
    return p
def flow(d,mat,sd,path,rad,n=1600,front=51,back=150,part=.03,ends=((.93,-.02,-.10),(.62,-.40,-.78)),lift=(.05,.26),r=.020,seed=5,flat=.62,waves=(.07,2.2),name='flow',core=None,tail=.35,share=.30,low=8,m1=13,m2=26,skip=.10,tuck=0.,sig=1.6,far=0.):
    from scipy.interpolate import CubicSpline as C
    from scipy.ndimage import gaussian_filter1d as g
    R=np.random.default_rng(seed);a=R.random(n)**.85;e=np.radians(front+(back-front)*a);s0=np.stack([sd*(R.random(n)*.02+.004)+part,np.sin(e),np.cos(e)],1);h=R.random(n)<share;b=R.random(n)**.8;az=np.radians(4+72*b);el=np.radians(front+(low-front)*b**1.7);s1=np.stack([sd*np.cos(el)*np.sin(az)+part*(1-b),np.sin(el),np.cos(el)*np.cos(az)],1);s0=np.where(h[:,None],s1,s0);a=np.where(h,.0+.12*(1-b),a)
    gd=np.array(ends[0])*(1-a[:,None])+np.array(ends[1])*a[:,None];gd=gd*[sd,1,1]+R.normal(size=(n,3))*.03;t=np.linspace(0,.92,m1)[None]*np.ones((n,1));Dv=slerp(s0,gd,t);hh=lift[0]+(lift[1]-lift[0])*np.sin(np.pi*.5*np.clip(t*1.15,0,1))*(1-.35*h[:,None])+R.random((n,1))*.05;S1=onskull(d,Dv,hh)
    P=np.asarray(path,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s/=s[-1];u_=np.linspace(0,1,60);c=C(s,P)(u_);rr=np.interp(u_,s,rad);tg=nrm(np.gradient(c,axis=0));bi=nrm(np.cross(tg,[0,0,1.]));nn=np.cross(bi,tg)
    # hair from the front lies on the front/outer side of the lock, hair from the back inside
    an=(-.9+2.6*a)*1.+R.normal(size=n)*.75;q=np.sqrt(R.random(n))*.95+.05;U,V=np.sin(an)*q,np.cos(an)*q*flat;ln=1-tail*R.random(n)**2;tt=(skip+(1-skip)*np.linspace(0,1,m2)[None])*ln[:,None];I=lambda A:np.stack([np.interp(tt,u_,A[:,k]) for k in range(3)],-1);ri=np.interp(tt,u_,rr)[...,None];ph=np.floor(R.random(n)*7)*.9;wv=(waves[0]*np.sin(tt*2*np.pi*waves[1]+ph[:,None])*smooth(.15,.55,tt))[...,None]
    S2=I(c)+I(bi)*(U[:,None,None]*ri*(-1)+wv)+I(nn)*(V[:,None,None]*ri+.5*wv*np.cos(ph)[:,None,None]);S=np.concatenate([S1,S2],1);keep=S[:,:1].copy();S=g(S,sig,axis=1,mode='nearest');S[:,0]=keep[:,0]
    m=m1+m2;out=[d.hair(name,S,np.linspace(1,.42,m)[None]*r*(.8+.5*R.random((n,1))),mat)]
    if core is not None:
        cv,cf,_=tube(c[4:-7],rr[4:-7]*.78,14,flat=flat);out.append(d.add(name+'core',cv,cf,core))
    return out
def teeth(d,M):
    w=bl.mat('teeth','#fffaf2',rough=.18,coat=.4,sss=.1,sssc=.02);t=bl.mat('tongue','#c0505a',rough=.4,sss=.2)
    for g,m in(('helper-upper-teeth',w),('helper-lower-teeth',w),('helper-tongue',t)):
        f=mh.faces(g);i=np.unique(f);mp=-np.ones(len(mh.V0),int);mp[i]=np.arange(len(i));v=d.V[i].copy()
        if 'upper' in g:y1=v[:,1].max();v[:,1]=y1-(y1-v[:,1])*1.50;v[:,2]+=.035;v[:,0]*=.97
        elif 'lower' in g:v[:,1]-=.07;v[:,2]+=.03
        else:v[:,1]-=.03
        p=d.add(g,v,mp[f],m,only='head',sub=1);p['src']=i
def hold(p,d,fn):
    """own bone weights for a piece: fn(v) -> {bone: share}"""
    v=p['v'];W=np.zeros((len(v),len(ORDER)))
    for b,a in fn(v).items():W[:,IDX[b]]=a
    j=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,j,1);p['wi'],p['ww']=j,w/np.maximum(w.sum(1,keepdims=True),1e-9);return p
def hairhold(d,yh=None):
    """hair follows the head near it and the chest lower down"""
    y1=d.r.J['head'][1]+.4;y0=d.r.J['neck01'][1]-.3
    def f(v):k=smooth(y0,y1,v[:,1]);return {'head':k,'neck02':(1-k)*k*1.2,'spine01':(1-k)}
    return f
# --- odhni: a closed running-max field of head and shoulders, cut open by an edge curve
def field(d,top=None,off=.09,ylo=-1.,hair=.12,nth=96,arms=False,hoff=.0):
    ye=d.r.eyes[0][0][1];ymax=d.V[d.hd][:,1].max();top=ymax+.10+hoff if top is None else top;ys=np.concatenate([np.linspace(top,top-.9,16),np.linspace(top-1.,ylo,46)]);H=[];th=np.linspace(-np.pi,np.pi,nth,endpoint=False);v=d.V[d.hd];ears=d.hd[EARM[d.hd]];keep=d.hd[~EARM[d.hd]]
    nn=np.stack([np.sin(th),np.cos(th)],1);y1=top-1.;h1=None;last=None
    def hl(y,vs,dd):
        q=vs[np.abs(vs[:,1]-y)<dd];return None if len(q)<4 else g1((q[:,[0,2]]@nn.T).max(0),2.2,mode='wrap')
    hv=d.V[keep]*1.;h1=hl(y1,hv,.2)+hair
    for y in ys:
        if y>y1:h=h1*np.sqrt(np.clip(1-((y-y1)/(top-y1))**2.2,0,1))
        else:
            a=hl(y,hv,.2);b=hl(y,d.V[d.tor],.22) if y<d.r.J['clavicle.L'][1]+.35 else None;h=np.zeros(nth)
            if a is not None:h=np.maximum(h,a+hair)
            if b is not None:h=np.maximum(h,b)
            if last is not None:h=np.maximum(h,last*(1.0)-.0)
        last=h;H.append(h+off*(1 if y<y1 else min(1,.4+(top-y))))
    H=np.array(H);k=np.array([.06,.24,.4,.24,.06]);H[16:]=np.apply_along_axis(lambda q:np.convolve(np.pad(q,2,'edge'),k,'valid'),0,H)[16:]
    return dict(ys=ys,H=H,th=th,top=top)
def sample(F,th,y):
    """points on the field; th in degrees (0 = front, + = own left)"""
    n=len(F['th']);x=((np.radians(th)+np.pi)/(2*np.pi)*n)%n;i=np.floor(x).astype(int)%n;fx=x-np.floor(x);ys=F['ys'][::-1];H=F['H'][::-1];j=np.clip(np.searchsorted(ys,y)-1,0,len(ys)-2);fy=np.clip((y-ys[j])/(ys[j+1]-ys[j]),0,1);dh=np.roll(H,-1,1)-np.roll(H,1,1);q=2*2*np.pi/n
    g=lambda A:(A[j,i]*(1-fx)+A[j,(i+1)%n]*fx)*(1-fy)+(A[j+1,i]*(1-fx)+A[j+1,(i+1)%n]*fx)*fy
    h,dh=g(H),g(dh)/q;a=np.radians(th);return np.stack([h*np.sin(a)+dh*np.cos(a),y,h*np.cos(a)-dh*np.sin(a)],-1),np.stack([np.sin(a),0*a,np.cos(a)],-1)
def drape(d,name,F,E,B,mat,na=170,ns=34,fold=(.02,.085),nf=17,seed=2,uvs=(2.2,1.),sub=1,solid=.03,width=6.5,weights=None,bias=1.35,zpush=None,edge=.02):
    """cloth between the edge curve E and the far curve B, both lists of (angle, height)"""
    from scipy.interpolate import PchipInterpolator as C
    E=np.array(E,float);B=np.array(B,float);k=np.linspace(0,1,len(E));t=np.linspace(0,1,na);
    q,_=sample(F,C(k,E[:,0])(np.linspace(0,1,900)),C(k,E[:,1])(np.linspace(0,1,900)));L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];t=np.interp(np.linspace(0,L[-1],na),L,np.linspace(0,1,900))
    e=np.stack([C(k,E[:,0])(t),np.minimum(C(k,E[:,1])(t),F['top']-.02)],1);b=np.stack([C(k,B[:,0])(t),np.minimum(C(k,B[:,1])(t),F['top']-.004)],1);R=np.random.default_rng(seed);ph=R.random(5)*6.28;V=[]
    for j in range(ns):
        s=(j/(ns-1))**bias;p=e*(1-s)+b*s;x,n=sample(F,p[:,0],p[:,1]);dep=smooth(F['top']-1.0,F['top']-5.,p[:,1]);am=fold[0]+(fold[1]-fold[0])*dep;a=np.radians(p[:,0])
        rp=np.cos(nf*a+ph[0]+1.4*np.sin(2*a+ph[1])+.25*p[:,1])*.62+.38*np.cos((nf*1.7//1)*a+ph[2]+.5*p[:,1]);rp=np.abs(rp)**.8*np.sign(rp);roll=edge*np.exp(-(j/1.2)**2);v=x+n*(am*(rp+.6)*(1-.55*np.exp(-j/2.)) +roll)[:,None]
        if zpush is not None:v=v+zpush(p,s)
        V.append(v)
    V=np.array(V);dist=np.r_['0,2',np.zeros((1,na)),np.cumsum(np.linalg.norm(np.diff(V,axis=0),axis=2),0)];v=V.reshape(-1,3);f=grid(na,ns,False)[:,::-1];u=np.linspace(0,uvs[0]*L[-1]/8,na);uv=[]
    for a,b_,c,e_ in grid(na,ns,False)[:,::-1]:
        for z in(a,b_,c,e_):uv.append((u[z%na],1-min(.985,dist[z//na,z%na]/width*uvs[1])))
    p=d.add(name,v,f,mat,uv=np.array(uv),sub=sub,solid=solid)
    if weights:hold(p,d,weights)
    return p
def odhnihold(d,F):
    yn=d.r.J['neck01'][1];yh=d.r.eyes[0][0][1]-.7
    def f(v):k=smooth(yn-.5,yh,v[:,1]);w=smooth(2.6,3.6,v[:,1]);return {'head':k,'neck02':1.0*k*(1-k),'spine01':(1-k)*w,'spine04':(1-k)*(1-w)}
    return f
def skirt(d,name,y0,y1,mat,flare=2.9,pleats=26,amp=.17,uvs=(1,1),n=208,m=30,off=.10,pw=.80,sub=1,shape=None,bone='spine05',belt=None,solid=.03):
    """a full pleated ghagra; the texture runs once round and once down"""
    ys=np.linspace(y0,y1,m);an=np.linspace(0,2*np.pi,n,endpoint=False);h0=np.interp(an,np.linspace(0,2*np.pi,72,endpoint=False),d.hull(y0,d.tor,.2,72,3.))+off;V=[]
    for j,y in enumerate(ys):
        q=j/(m-1);k=q**pw if shape is None else shape(q);hip=np.maximum(h0,0)+flare*k;pl=np.cos(pleats*an+.5*np.sin(3*an)+.3*q);r=hip+amp*(.12+.88*q**.8)*(np.abs(pl)**.75*np.sign(pl))+.05*q*np.cos(5*an+1.);V.append(np.stack([r*np.sin(an),np.full(n,y)+.05*q*np.cos(pleats*an)*q,r*np.cos(an)*.94],1))
    v=np.concatenate(V);f=grid(n,m)[:,::-1];uv=griduv(n,m,True,*uvs).reshape(-1,4,2)[:,::-1].reshape(-1,2);p=d.add(name,v,f,mat,uv=uv,sub=sub,only=bone,solid=solid);p['skirt']=(y0,y1);return p
def armring(d,mats,sd,a,b,ts,r=.045,off=.06,seg='low',name='bangles',nv=8,nu=30,swell=0.,tilt=.0,seed=1):
    """bangles round an arm: ts = positions along the bone a->b; mats = list, used in turn"""
    q='.L' if sd>0 else '.R';A,Bp=d.r.J[a+q],d.r.J[b+q];x=nrm(Bp-A);fr=frame(x,[0,1,0]);bd=mh.verts('body');wv=d.V[bd];m=(wA[bd]>.6)&(wv[:,0]*sd>0);rel=(wv[m]-A)@fr;ln=np.linalg.norm(Bp-A);R=np.random.default_rng(seed);G={}
    for i,t in enumerate(ts):
        s=rel[np.abs(rel[:,0]-t*ln)<.12];rad=np.percentile(np.linalg.norm(s[:,1:]-s[:,1:].mean(0),axis=1),88)+off+swell*i/max(1,len(ts)-1) if len(s)>5 else .3;cc=np.r_[t*ln,s[:,1:].mean(0)] if len(s)>5 else np.array([t*ln,0,0]);nm=nrm(np.array([1,R.normal()*tilt,R.normal()*tilt]));v,f=ring(A+fr@cc,rad,r[i%len(r)] if isinstance(r,(list,tuple)) else r,fr@nm,nu,nv);G.setdefault(i%len(mats),[]).append((v,f))
    for i,g in G.items():
        p=d.add(name+str(i)+q,*join(g),mats[i],smooth=True);hold(p,d,lambda v:{(a if seg=='low' else a)+q:1})
        if seg=='low':hold(p,d,lambda v:{'lowerarm02'+q:1})
def lobe(d,sd):
    i=np.where(EARM&(mh.V0[:,0]*sd>.70))[0];v=d.V[i];y=v[:,1].min();q=v[v[:,1]<y+.12];return np.array([sd*np.abs(q[:,0]).max(),y+.05,q[:,2].mean()])
def jhumka(d,metal,pearl,s=1.,sides=(1,-1),gem=None,name='jhumka',drop=.0,out=.05):
    for sd in sides:
        c=lobe(d,sd)+[sd*out,-.02,.06];q='L' if sd>0 else 'R';B=[];M=[];nu=28
        # stud flower
        M.append(ball(c+[0,.02,.02],.075*s,14,9,(.55,1,1)))
        for i in range(9):
            w=i*2*np.pi/9;B.append(ball(c+[sd*.02,.02+.105*s*np.cos(w),.02+.105*s*np.sin(w)],.026*s,8,6))
        pr=[(.0,.02),(.03,.02),(.05,-.02),(.045,-.05),(.10,-.09),(.150,-.16),(.172,-.24),(.180,-.28),(.150,-.285),(.0,-.25)];o=c+[0,-.13*s-drop,.02];v=[];
        for y,(rr,yy) in enumerate(pr):
            for i in range(nu):w=i*2*np.pi/nu;v.append(o+np.array([rr*np.sin(w),yy,rr*np.cos(w)])*s*(1+.02*np.cos(8*w)))
        M.append((np.array(v),grid(nu,len(pr))[:,::-1]));M.append(ring(o+[0,.03*s,0],.022*s,.010*s,(1,0,0),14,6))
        for i in range(14):w=i*2*np.pi/14;B.append(ball(o+np.array([.170*np.sin(w),-.315,.170*np.cos(w)])*s,.026*s,8,6))
        for t in(.35,.7):B.append(ball(o+[0,(.13*(1-t))*s,0],.020*s,8,6))
        d.add(name+'m'+q,*join(M),metal,only='head');d.add(name+'p'+q,*join(B),pearl,only='head')
        if gem:d.add(name+'g'+q,*ball(c+[sd*.045*s,.02,.02],.045*s,12,8,(.6,1,1)),gem,only='head')
def bindi(d,mat,y=.40,r=.052,name='bindi'):
    e=d.r.eyes[0][0][1]+y;z=on_skin(d,[0],[e])[0];return d.add(name,*ball(np.array([0,e,z+.006]),r,18,10,(1,1,.32)),mat,bind='skin',only='head')
def tikka(d,gold,pearl,gem,y=1.02,s=1.,kind='borla',name='tikka'):
    """ornament on the parting: 'borla' (round Marwadi bell) or 'tikka' (flat drop)"""
    e=d.r.eyes[0][0][1]+y;z=on_skin(d,[0.],[e])[0];z=1.6 if np.isnan(z) else z;c=np.array([0,e,z+.13*s]);B=[];M=[]
    if kind=='borla':
        M.append(ball(c,.150*s,24,16));M.append(ring(c+[0,.0,.0],.150*s,.016*s,(0,1,.25),30,8));
        for i in range(12):w=i*2*np.pi/12;B.append(ball(c+np.array([.10*np.cos(w),.10*np.sin(w),.118])*s,.022*s,8,6))
        g=ball(c+[0,0,.138*s],.045*s,12,8,(1,1,.6));d.add(name+'g',*g,gem,only='head')
        for k in range(5):x=(k-2)*.05*s;B.append(ball(c+[x,-.155*s+abs(k-2)*.012*s,.03],.022*s,8,6))
    else:
        M.append(ball(c+[0,0,-.06*s],.125*s,24,12,(1,1,.35)))
        for i in range(14):w=i*2*np.pi/14;B.append(ball(c+np.array([.135*np.cos(w),.135*np.sin(w),-.05])*s,.024*s,8,6))
        B.append(ball(c+[0,-.20*s,-.04],.045*s,10,8,(1,1.3,1)));g=ball(c+[0,0,-.015*s],.055*s,14,8,(1,1,.5));d.add(name+'g',*g,gem,only='head')
    # the string along the parting
    a=np.linspace(np.radians(56),np.radians(110),26);P=onskull(d,np.stack([0*a,np.sin(a),np.cos(a)],1),.17);P=np.concatenate([[c+[0,.13*s,0]],P]);v,f,_=tube(P,.020*s*(1+.35*np.cos(np.arange(len(P))*np.pi)),7);M.append((v,f))
    d.add(name+'m',*join(M),gold,only='head');d.add(name+'p',*join(B),pearl,only='head')
def nath(d,gold,pearl,gem,sd=1,R=.20,chain=True,name='nath'):
    """the round nose ring with its chain to the ear"""
    i=np.where((NOSE>.02)&(d.V[:,0]*sd>.02))[0];v=d.V[i];y=v[:,1].min()+.10;q=v[np.abs(v[:,1]-y)<.10];x=np.abs(q[:,0]).max();z=on_skin(d,[sd*(x-.03)],[y])[0];c=np.array([sd*(x+.02),y-R*.72,z+.05]);M=[ring(c,R,.0135,(.15*sd,.05,1),44,8)];B=[];G=[]
    for i in range(9):w=np.radians(-90+(i-4)*22);p=c+np.array([R*np.cos(w),R*np.sin(w),.0]);B.append(ball(p,.026 if i%2 else .034,9,7))
    G.append(ball(c+[0,-R,.02],.040,12,8));B.append(ball(c+[0,-R-.075,.02],.030,9,7,(1,1.3,1)))
    if chain:
        a=c+np.array([sd*R*.9,.05,.0]);b=lobe(d,sd)+[0,.30,.12];t=np.linspace(0,1,46);P=a*(1-t)[:,None]+b*t[:,None];P[:,1]-=.42*np.sin(np.pi*t);zz=on_skin(d,P[:,0],P[:,1]);P[:,2]=np.fmax(P[:,2],np.where(np.isnan(zz),-9,zz)+.05);P[:,2]=g1(P[:,2],2);v_,f_,_=tube(P,.0125*(1+.35*np.cos(np.arange(46)*np.pi)),6);M.append((v_,f_))
        for k in range(5,42,4):B.append(ball(P[k]+[0,-.045,.01],.020,7,5))
    for n_,g,m in(('m',M,gold),('p',B,pearl),('g',G,gem)):d.add(name+n_,*join(g),m,only='head',bind='skin')
def pendants(d,Tr,mat,gem,w,y0,y1,n=9,s=1.,name='haar',off=.07,top=.8,frac=.66):
    t=np.linspace(-frac,frac,n);u=np.abs(t);y=y0+(y1-y0)*(1-u**2);x=np.sign(t)*w*np.sin(np.minimum(u*1.25,1)*np.pi/2);z=cast(Tr,x,y);z=np.where(np.isnan(z),np.nanmean(z),z);B=[];G=[]
    for i in range(n):
        k=s*(1+.55*(1-u[i]/frac));c=np.array([x[i],y[i]-.05*k,z[i]+off]);B.append(ball(c,.080*k,14,9,(1,1.15,.4)));G.append(ball(c+[0,0,.022*k],.040*k,10,7,(1,1.15,.7)));B.append(ball(c+[0,-.135*k,0],.030*k,8,6))
    d.add(name+'m',*join(B),mat,noarm=True);d.add(name+'g',*join(G),gem,noarm=True)
def nails(d,mat,name='nails'):
    """painted nails: small caps on the finger tips"""
    P=[]
    for sd,q in((1,'.L'),(-1,'.R')):
        h,p,t=d.r.handaxes(sd)
        for f in range(1,6):
            n=f'finger{f}-3'+q;a,b=d.r.J[n],d.r.Jt[n];dr=nrm(b-a);nn=nrm(-p+dr*(p@dr)) if f>1 else nrm(np.cross(dr,h)*1.);nn=nn if f>1 else nrm(t*.6-p*.5-dr*((t*.6-p*.5)@dr));bd=mh.verts('body');v=d.V[bd];m=np.linalg.norm(v-b,axis=1)<.17;top=((v[m]-b)@nn).max();c=b+dr*.005+nn*(top-.012);bx=np.cross(dr,nn);bv,bf=ball((0,0,0),1.,12,8);P.append((c+bv[:,:1]*bx*.052+bv[:,1:2]*dr*.082+bv[:,2:]*nn*.020,bf,n))
    for i,(v,f,n) in enumerate(P):pp=d.add(name+str(i),v,f,mat,only=n)
# --- puja thali with a lamp, kumkum, rice, sweets and flowers; its centre is the origin (y up)
def thali(d,M,s=1.,name='thali'):
    nu=44;parts={}
    def lathe(pr,c=(0,0,0),n=nu):v=np.array([[r*np.sin(w),y,r*np.cos(w)] for r,y in pr for w in np.linspace(0,2*np.pi,n,endpoint=False)])*s+np.array(c)*s;return v,grid(n,len(pr))[:,::-1]
    brass=M['oldgold'];pl=[lathe([(0,.0),(.95,.0),(1.02,.04),(1.10,.12),(1.12,.12),(1.05,.02),(.98,-.04),(0,-.05)])];P=lambda n,g,m,**k:parts.__setitem__(n,(join(g),m))
    lamp=[lathe([(0,.0),(.10,.0),(.13,.05),(.09,.08),(.16,.12),(.20,.20),(.18,.20),(.12,.14),(0,.13)],(0,.02,.42),26)];P('plate',pl+[ring((0,.115*s,0),1.11*s,.022*s,(0,1,0),nu,8)],brass);P('lamp',lamp,M['gold'])
    fl=bl.mat('flame','#ffb52e',emit='#ffc55a',estr=9.);v=[];f=grid(14,10)
    for j in range(10):
        q=j/9;r=.062*np.sin(np.pi*q**.62)*(1-.25*q)
        for w in np.linspace(0,2*np.pi,14,endpoint=False):v.append([r*np.sin(w),.20+.30*q,.42+r*np.cos(w)])
    P('flame',[(np.array(v)*s,f[:,::-1])],fl)
    P('kum',[ball(np.array([-.50,.05,.15])*s,.17*s,16,9,(1,.62,1))],bl.mat('kumkum','#d0102a',rough=.9));P('rice',[ball(np.array([.50,.05,.15])*s,.17*s,16,9,(1,.55,1))],bl.mat('rice','#fff7e6',rough=.8));P('hald',[ball(np.array([-.52,.05,-.32])*s,.15*s,16,9,(1,.62,1))],bl.mat('haldi','#f2a516',rough=.9))
    P('ladoo',[ball(np.array([.42+.18*i,.12+.0*i,-.30+.16*(i%2)])*s,.115*s,12,9) for i in range(3)]+[ball(np.array([.55,.28,-.24])*s,.115*s,12,9)],bl.mat('ladoo','#f0a02c',rough=.75))
    R=np.random.default_rng(4);mar=[];
    for c in((-.05,.07,-.42),(-.22,.07,-.12),(.17,.07,-.12)):mar.append(marigold(np.array(c)*s,.15*s,R))
    P('flow',mar,bl.mat('marigold','#ff8a10',rough=.8,sheen=.3))
    out=[]
    for n,((v,f),m) in parts.items():p=d.add(name+'_'+n,v,f,m,only='root');p['prop']=name;out.append(p)
    return out
def marigold(c,r,R,up=(0,1,0),rings=3):
    """a ruffled round flower head"""
    n=nrm(np.array(up,float));a=nrm(np.cross(n,[.3,.1,1.]));b=np.cross(n,a);v=[];nu=36;pr=[(1.,-.10),(1.02,.10),(.80,.22),(.86,.34),(.56,.42),(.60,.52),(.26,.56),(.0,.60)]
    for j,(q,h) in enumerate(pr):
        for w in np.linspace(0,2*np.pi,nu,endpoint=False):
            k=1+.13*np.cos(9*w+j*1.6)+.05*np.cos(17*w+j);v.append(c+(a*np.cos(w)+b*np.sin(w))*r*q*k+n*r*(h+.05*np.cos(9*w+j*1.6)))
    return np.array(v),grid(nu,len(pr))

def sareeskirt(d,mat,border,y0=2.55,y1=-8.15,off=.09,hem=.52,n=240,m=34,uvs=(2.0,2.1),pleats=6,name='saree'):
    """a slim saree: hips, then almost straight down, with a fan of pleats in front and soft diagonal folds"""
    an=np.linspace(0,2*np.pi,n,endpoint=False);wr=np.angle(np.exp(1j*an));base=np.linspace(0,2*np.pi,72,endpoint=False);ys=np.linspace(y0,y1,m);H=[];hip=None
    for y in ys:
        if y>.35:
            h=d.hull(y,d.tor,.2,72,3.);hip=h if hip is None else np.maximum(h,hip*(1 if y<1.6 else 0))
        q=np.clip((.35-y)/(.35-y1),0,1);H.append(np.interp(an,base,hip)*(1-.06*np.sin(np.pi*min(1,q*1.5)))+off+.16*smooth(1.9,.2,y)+hem*q**1.25)
    H=np.array(H);k=np.array([.1,.2,.4,.2,.1]);H=np.apply_along_axis(lambda z:np.convolve(np.pad(z,2,'edge'),k,'valid'),0,H);V=[]
    for j,y in enumerate(ys):
        q=j/(m-1);c0=.10-.02*q;wd=.30+.16*q;u=(wr-c0)/wd;env=smooth(1.25,.75,np.abs(u))*smooth(0,.10,q);saw=((u*pleats/2)%1.0);fr=env*(.05+.13*q)*(np.minimum(saw/.72,(1-saw)/.28)-.35)+env*.10*smooth(.0,.35,q)
        dg=(1-env)*(.030*np.cos(6*an+5.5*q+.6)+.022*np.cos(9*an-4*q))*smooth(.02,.3,q)*(1+.8*q);r=H[j]+fr+dg;V.append(np.stack([r*np.sin(an),np.full(n,y),r*np.cos(an)*.97],1))
    v=np.concatenate(V);f=grid(n,m)[:,::-1];uv=griduv(n,m,True,*uvs).reshape(-1,4,2)[:,::-1].reshape(-1,2);p=d.add(name,v,f,mat,uv=uv,sub=1,only='spine05',solid=.03)
    # a woven border at the hem
    vb=np.concatenate([V[-2]*[1.008,1,1.008]*[1,1,1]+[0,.0,0],V[-1]*[1.008,1,1.008]]);vb=np.concatenate([(V[-1]+(V[-2]-V[-1])*1.25)*[1.010,1,1.010],(V[-1]+(V[-2]-V[-1])*.6)*[1.010,1,1.010],V[-1]*[1.010,1,1.010]]);b=grid(n,3)[:,::-1];d.add(name+'border',vb,b,border,uv=griduv(n,3,True,10,1).reshape(-1,4,2)[:,::-1].reshape(-1,2),sub=1,only='spine05',solid=.03);return p
def flowers(d,M,n,r=.20,name='garl',cols=('marigold','marigoldy'),seed=3):
    """a string of marigolds whose path is given anew for every picture"""
    R=np.random.default_rng(seed);C={'marigold':'#ff8410','marigoldy':'#ffc21a','rose':'#e8255f','jasmine':'#fffdf0'};out=[]
    for k,c in enumerate(cols):
        ix=[i for i in range(n) if i%len(cols)==k];P=[]
        for i in ix:
            a=nrm(R.normal(size=3)+[0,.2,1.2]);P.append(marigold(np.zeros(3),r*(.88+.24*R.random()),R,up=a))
        v,f=join(P);p=d.add(name+c,v,f,bl.mat(c,C[c],rough=.8,sheen=.35),only='root');p['prop']=name;p['ix']=np.repeat(ix,len(P[0][0]));out.append(p)
    return out
def along(P,n):
    """n evenly spaced points on the path P"""
    P=np.asarray(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];q=np.linspace(0,L[-1],n);return np.stack([np.interp(q,L,P[:,k]) for k in range(3)],1)
def sag(a,b,s,n=24):
    a,b=np.asarray(a,float),np.asarray(b,float);t=np.linspace(0,1,n)[:,None];return a*(1-t)+b*t-np.array([0,1.,0])*s*4*t*(1-t)

def guidehair(d,mat,G,n,m=46,r=.017,seed=1,depth=.16,side=.05,wave=(.05,1.7),tail=.22,name='gh',core=None,clumps=26,cl=.35,only=None,c0=None,bias=1.,stray=.05,flick=0.,calm=False):
    """hair that follows guide curves from the front one to the back one; the guides are the outer surface"""
    from scipy.interpolate import CubicSpline as C,PchipInterpolator as PC
    if calm:C=lambda k,g,axis=0:PC(k,g,axis=axis)
    R=np.random.default_rng(seed);t=np.linspace(0,1,m);g=np.stack([spline(q,t) for q in G]);k=np.arange(len(G));cs=C(k,g,axis=0) if len(G)>2 else None
    f=lambda s:cs(s) if cs is not None else g[0][None]*(1-s)[:,None,None]+g[1][None]*s[:,None,None]
    df=(lambda s:cs.derivative()(s)+1e-6*np.array([1,0,0])) if calm else lambda s:cs(s,1) if cs is not None else np.broadcast_to(g[1]-g[0],(len(s),m,3))
    s=R.random(n)**bias*(len(G)-1);S=f(s);A=nrm(df(s));T=nrm(np.gradient(S,axis=1));N=nrm(np.cross(A,T));c=np.array([0,d.r.eyes[0][0][1]+.2,.2]) if c0 is None else c0;sg=np.sign(((S[:,:m//2]-c)*N[:,:m//2]).sum(-1).mean(1));N=N*sg[:,None,None]
    q=t[None];u=R.random((n,1));dp=depth*(.25+.75*smooth(0,.35,q));S=S-N*(dp*u**1.4)[...,None]+A*(side*R.normal(size=(n,1))*smooth(0,.4,q))[...,None]
    j=np.floor(s/(len(G)-1)*clumps).astype(int);cc=f((j+.5)/clumps*(len(G)-1));w=(cl*smooth(.35,1,q))[...,None];S=S*(1-w)+(cc-N*(dp*.5)[...,None])*w
    ph=j*2.4;wv=wave[0]*np.sin(2*np.pi*wave[1]*q+ph[:,None])*smooth(.25,.75,q);S=S+A*wv[...,None]+N*(.5*wave[0]*np.cos(2*np.pi*wave[1]*q+ph[:,None])*smooth(.25,.75,q))[...,None]
    if stray:
        k=R.random(n)<stray;S[k]+=(A[k]*(R.normal(size=(k.sum(),1))*.16+.05*np.sin(5*t[None]+R.random((k.sum(),1))*6))[...,None]+N[k]*(R.random((k.sum(),1))*.13*smooth(.15,.6,q))[...,None])*smooth(.1,.7,q)[...,None]
    ln=1-tail*R.random(n)**2;tt=t[None]*ln[:,None]*(m-1);i=np.minimum(tt.astype(int),m-2);fr=(tt-i)[...,None];ii=np.arange(n)[:,None];S=S[ii,i]*(1-fr)+S[ii,i+1]*fr
    out=[d.hair(name,S,np.interp(t,[0,.1,.7,1],[.7,1,.9,.25])[None]*r*(.8+.45*R.random((n,1))),mat,**({'only':only} if only else {}))]
    if core is not None:
        x=np.linspace(0,len(G)-1,18);V=f(x)[:,:int(m*.88)];A=nrm(df(x))[:,:int(m*.88)];T=nrm(np.gradient(V,axis=1));N=nrm(np.cross(A,T));sg=np.sign(((V[:,:m//2]-c)*N[:,:m//2]).sum(-1).mean(1));V=V-N*sg[:,None,None]*(depth*(.25+.75*smooth(0,.35,t[:V.shape[1]]))[None,:,None]*.62);out.append(d.add(name+'core',V.reshape(-1,3),grid(V.shape[1],18,False),core,sub=1,solid=.02,**({'only':only} if only else {})))
    return out
