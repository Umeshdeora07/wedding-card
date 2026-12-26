# a face shaped after measured proportions and painted by hand: colours, lips, lids, folds, brows, moustache (own drawing, no photo pixels)
import numpy as np,json,mh,bl,bpy
from rig import *
from dress import *
from parts import lin,mix,LID
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter
W='/tmp/ghar/w/'
_mr=np.load(W+'mouthring.npy');MR=np.full(len(mh.V0),99);MR[_mr[0]]=_mr[1]
hx=lambda h:np.array([int(h.lstrip('#')[i:i+2],16)/255 for i in(0,2,4)])
def curve(P,n=60,closed=False):
    P=np.asarray(P,float)
    if len(P)==2 and not closed:t=np.linspace(0,1,n)[:,None];return P[0]*(1-t)+P[1]*t
    if closed:P=np.concatenate([P,P[:1]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s=np.maximum.accumulate(s+np.arange(len(s))*1e-9);return CubicSpline(s/s[-1],P,bc_type='periodic' if closed else 'natural')(np.linspace(0,1,n))
def mir(P):P=np.array(P,float);P[...,0]*=-1;return P
class Fit:
    """the measured head of one person"""
    def __init__(s,who,eye=1.25,head=1.5,headx=1.,eyein=0.,eyey=0.,ex=None,idk=None,w=None,neck=0.,soft=None):
        q=json.load(open(W+f'fit_{who}.json'));z=np.load(W+f'fit_{who}.npz');s.w=dict(q['base']);s.w.update(w or {});s.w.update(q['idw']);e=dict(q['ex']);e.update(ex or {});s.w.update({k:v for k,v in e.items() if v})
        for k,v in (idk or {}).items():s.w[k]=s.w.get(k,0)+v
        wp=z['warp']*1.
        # the lash vertices (and other helpers) follow the skin next to them
        bv=mh.verts('body');ot=np.concatenate([mh.verts(g) for g in('helper-l-eyelashes-1','helper-l-eyelashes-2','helper-r-eyelashes-1','helper-r-eyelashes-2')]);dd,ii=cKDTree(mh.V0[bv]).query(mh.V0[ot],k=4);ww=1/(dd+.004)**2;ww/=ww.sum(1,keepdims=True);s.lashfix=float(np.abs(wp[ot]).max());wp[ot]=(wp[bv[ii]]*ww[...,None]).sum(1)
        if soft:
            b=mh.shape({q:a for n,a in s.w.items() for q in([n.replace('*','left'),n.replace('*','right')] if ('*' in n and 'expression' in n) else [n])})+wp;f=mh.faces('body');v=b*1.;c=np.zeros(len(v))
            for k in range(4):np.add.at(c,f[:,k],1)
            m=np.zeros(len(b))
            for x,y,rx,ry,a in soft:
                for sg in(1,-1):m=np.maximum(m,a*np.exp(-(((b[:,0]*sg-x)/rx)**2+((b[:,1]-y)/ry)**2)**1.4)*(b[:,2]>.55))
            for _ in range(14):
                q=v[f].mean(1);u=np.zeros_like(v)
                for k in range(4):np.add.at(u,f[:,k],q)
                g=c>0;v[g]+=(u[g]/c[g][:,None]-v[g])*.6
            wp=wp+(v-b)*(m*(MR>18))[:,None]
        s.nat=Rig(s.w,eye=1.,head=1.,eyein=0.,warp=wp);s.r=Rig(s.w,eye=eye,head=head,headx=headx,eyein=eyein,eyey=eyey,warp=wp,neck=neck);s.X=s.nat.rest
        L=(s.X[z['I'][:468]]*z['B'][:468][...,None]).sum(1);M=L*[-1,1,1];j=cKDTree(L).query(M)[1];s.L=(L+L[j]*[-1,1,1])/2
        f=mh.faces('body');f=f[wH[f].min(1)>.25];t=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);T=s.X[t];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);k=n[:,2]>-.0;s.t=t[k];s.T=T[k];s.vn=normals(s.r.rest,mh.faces('body'));s.vnn=normals(s.X,mh.faces('body'))
    def _raster(s,px=420):
        T=s.T;x0,x1=-1.15,1.15;y0,y1=T[...,1].min(),T[...,1].max();w,h=int((x1-x0)*px)+1,int((y1-y0)*px)+1;Z=np.full((h,w),-99.);K=np.full((h,w),-1);q=np.stack([(T[...,0]-x0)*px,(T[...,1]-y0)*px],-1)
        for k,(t,z) in enumerate(zip(q,T[...,2])):
            a0,b0=np.maximum(np.floor(t.min(0)).astype(int),0);a1,b1=np.ceil(t.max(0)).astype(int);a1,b1=min(a1,w-1),min(b1,h-1)
            if a1<a0 or b1<b0:continue
            yy,xx=np.mgrid[b0:b1+1,a0:a1+1];a,b,c=t;de=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(de)<1e-9:continue
            l1=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/de;l2=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/de;m=(l1>=-.01)&(l2>=-.01)&(l1+l2<=1.01);zz=l1*z[0]+l2*z[1]+(1-l1-l2)*z[2];S=Z[b0:b1+1,a0:a1+1];m&=zz>S;S[m]=zz[m];K[b0:b1+1,a0:a1+1][m]=k
        from scipy.ndimage import distance_transform_edt as E
        i=E(K<0,return_distances=False,return_indices=True);s.ras=(K[tuple(i)],x0,y0,px,w,h)
    def at(s,xy):
        """triangle and weights of the skin point straight behind (x,y) in the natural head"""
        if not hasattr(s,'ras'):s._raster()
        K,x0,y0,px,w,h=s.ras;xy=np.asarray(xy,float).reshape(-1,2);k=K[np.clip(np.round((xy[:,1]-y0)*px).astype(int),0,h-1),np.clip(np.round((xy[:,0]-x0)*px).astype(int),0,w-1)];a,b,c=(s.T[k,j] for j in range(3));de=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]);de=np.where(np.abs(de)<1e-9,1e-9,de);p,q=xy.T;l1=((b[:,1]-c[:,1])*(p-c[:,0])+(c[:,0]-b[:,0])*(q-c[:,1]))/de;l2=((c[:,1]-a[:,1])*(p-c[:,0])+(a[:,0]-c[:,0])*(q-c[:,1]))/de;B=np.clip(np.stack([l1,l2,1-l1-l2],1),-.02,1.02);return s.t[k],B/B.sum(1,keepdims=True)
    def pos(s,xy,off=0.,rest=None):
        """where these points are on the cartoon head, lifted by off"""
        sh=np.shape(xy)[:-1];I,B=s.at(xy);V=s.r.rest if rest is None else rest;p=(V[I]*B[...,None]).sum(1);n=nrm((s.vn[I]*B[...,None]).sum(1));o=np.asarray(off,float).reshape(-1,1) if np.ndim(off) else off;return (p+n*o).reshape(*sh,3)
def _head(s,P):
    """points of the natural head carried to the cartoon head (only the size of the head, not the eyes)"""
    r=s.r;return P+(P-r.piv)*(np.array([r.k['head']*r.k['headx'],r.k['head'],r.k['head']])-1)+[0,r.k['neck'],0]
Fit.head=_head
class Canvas:
    """the painted skin: x across, y up, in the natural head's own measure"""
    def __init__(s,base,yc,box=(-1.12,1.12,-1.75,1.35),px=520):
        s.b=(box[0],box[1],yc+box[2],yc+box[3]);s.px=px;s.w=int((box[1]-box[0])*px);s.h=int((box[3]-box[2])*px);s.C=np.ones((s.h,s.w,3),np.float32)*hx(base).astype(np.float32);s.H=np.zeros((s.h,s.w),np.float32)
    def p(s,P):P=np.asarray(P,float).reshape(-1,2);return np.stack([(P[:,0]-s.b[0])*s.px,(s.b[3]-P[:,1])*s.px],1)
    def win(s,q,pad):
        x0,y0=np.floor(q.min(0)-pad).astype(int);x1,y1=np.ceil(q.max(0)+pad).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,s.w),min(y1,s.h);return slice(y0,y1),slice(x0,x1),np.mgrid[y0:y1,x0:x1]
    def mixin(s,sl,col,a):a=a[...,None].astype(np.float32);s.C[sl]=s.C[sl]*(1-a)+hx(col).astype(np.float32)*a if isinstance(col,str) else s.C[sl]*(1-a)+np.asarray(col,np.float32)*a
    def blob(s,c,r,col,a,rot_=0,p=1.,both=False,dent=0.):
        for P in([c,mir(c)] if both else [c]):
            q=s.p([P]);R=np.asarray(r if np.ndim(r) else (r,r),float)*s.px;ys,xs,(yy,xx)=s.win(q,R.max()*2.6);dx,dy=xx-q[0,0],yy-q[0,1];an=np.radians(rot_)*(1 if P is c else -1);u,v=(dx*np.cos(an)-dy*np.sin(an))/R[0],(dx*np.sin(an)+dy*np.cos(an))/R[1];g=np.exp(-((u*u+v*v)**p))
            if col is not None:s.mixin((ys,xs),col,g*a)
            if dent:s.H[ys,xs]+=dent*g
    def line(s,P,w,col=None,a=1.,taper=(0,0),dent=0.,both=False,p=1.,wt=None,n=90):
        """a brush line; taper: share of the length that fades at both ends; dent: how deep it is carved (dm)"""
        for Q in([P,mir(P)] if both else [P]):
            c=curve(Q,n);q=s.p(c);wp=w*s.px;ys,xs,(yy,xx)=s.win(q,wp*2.6);t=np.linspace(0,1,n);d,i=cKDTree(q).query(np.stack([xx.ravel(),yy.ravel()],1),distance_upper_bound=wp*2.6);ok=i<n;e=np.zeros(len(i));T=t[np.minimum(i,n-1)];tw=np.ones(n) if wt is None else np.interp(t,np.linspace(0,1,len(wt)),wt);f=(smooth(0,taper[0],t) if taper[0] else 1)*(smooth(0,taper[1],1-t) if taper[1] else 1)*np.ones(n);k=np.minimum(i,n-1);e[ok]=(np.exp(-((d[ok]/(wp*tw[k][ok]))**2)**p)*f[k][ok]);e=e.reshape(xx.shape)
            if col is not None:s.mixin((ys,xs),col,e*a)
            if dent:s.H[ys,xs]+=dent*e
    def poly(s,P,col,a=1.,soft=.006,both=False,shade=None):
        from skimage.draw import polygon
        for Q in([P,mir(P)] if both else [P]):
            q=s.p(Q);ys,xs,(yy,xx)=s.win(q,soft*s.px*3+3);k=3;m=np.zeros((yy.shape[0]*k,yy.shape[1]*k),np.float32);rr,cc=polygon((q[:,1]-ys.start+.5)*k,(q[:,0]-xs.start+.5)*k,m.shape);m[rr,cc]=1;m=m.reshape(yy.shape[0],k,yy.shape[1],k).mean((1,3));m=gaussian_filter(m,soft*s.px)
            if shade is not None:m=m*shade(s.b[0]+xx/s.px,s.b[3]-yy/s.px)
            s.mixin((ys,xs),col,np.clip(m*a,0,1))
    def grain(s,amp=.012,seed=1):
        R=np.random.default_rng(seed);n=sum(gaussian_filter(R.normal(size=(s.h,s.w)),q)*q*k for q,k in((2.2,.5),(9,.9),(40,1.4)));s.C*=(1+amp*n/n.std())[...,None].astype(np.float32)
    def dots(s,region,n,cols,r=.0045,a=.5,seed=2):
        """stubble: region(x,y) gives the density 0..1"""
        R=np.random.default_rng(seed);x=R.uniform(s.b[0],s.b[1],n*6);y=R.uniform(s.b[2],s.b[3],n*6);k=np.where(R.random(n*6)<region(x,y))[0][:n]
        for i in k:
            c=[x[i],y[i]];an=R.normal(-1.57,.5);l=.010+.010*R.random();s.line([c,[c[0]+np.cos(an)*l,c[1]+np.sin(an)*l]],r,cols[R.integers(len(cols))],a*(.5+.5*R.random()),n=4)
    def image(s,name):
        im=bpy.data.images.new(name,s.w,s.h,alpha=False);o=np.ones((s.h,s.w,4),np.float32);o[...,:3]=np.clip(s.C,0,1)[::-1];im.pixels.foreach_set(o.ravel());im.update()
        hi=bpy.data.images.new(name+'h',s.w,s.h,alpha=False,float_buffer=True);hi.colorspace_settings.name='Non-Color';h=np.ones((s.h,s.w,4),np.float32);h[...,:3]=(np.clip(gaussian_filter(s.H,1.2)/.10+.5,0,1)[::-1])[...,None];hi.pixels.foreach_set(h.ravel());hi.update();return im,hi
    def uv(s,X):return np.stack([(X[:,0]-s.b[0])/(s.b[1]-s.b[0]),(X[:,1]-s.b[2])/(s.b[3]-s.b[2])],1)
def skinmat(name,im,hi,scale=1.5,rough=.46,sss=.12,bump=1.):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF') or nt.nodes.new('ShaderNodeBsdfPrincipled');I=b.inputs;L=nt.links.new
    t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.extension='EXTEND';v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='Col';mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';L(v.outputs['Alpha'],mx.inputs[0]);L(v.outputs['Color'],mx.inputs[6]);L(t.outputs['Color'],mx.inputs[7]);L(mx.outputs[2],I['Base Color'])
    h=nt.nodes.new('ShaderNodeTexImage');h.image=hi;h.extension='EXTEND';bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.010*scale;L(h.outputs['Color'],bp.inputs['Height']);L(bp.outputs['Normal'],I['Normal'])
    I['Roughness'].default_value=rough;I['Specular IOR Level'].default_value=.38;I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(1,.38,.22);I['Subsurface Scale'].default_value=.03;I['Coat Weight'].default_value=.05;I['Coat Roughness'].default_value=.35;return m
LIPO=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
UL=[263,466,388,387,386,385,384,398,362];LL=[263,249,390,373,374,380,381,382,362]   # upper and lower lid of the left eye, outer to inner corner
CREASE=[467,260,259,257,258,286,414];UNDER=[255,339,254,253,252,256,341];BAG=[261,448,449,450,451,452,453]
def liploop(F):
    """the border of the lips on the mesh, as a closed outline (natural x,y)"""
    f=mh.faces('body');f=f[MR[f].min(1)<=15];e=np.concatenate([f[:,[k,(k+1)%4]] for k in range(4)]);u,c=np.unique(np.sort(e,1),axis=0,return_counts=True);b=u[c==1];nb={}
    for p,q in b:nb.setdefault(int(p),[]).append(int(q));nb.setdefault(int(q),[]).append(int(p))
    best=[]
    left=set(nb)
    while left:
        o=[left.pop()]
        while True:
            n=[q for q in nb[o[-1]] if q in left]
            if not n:break
            left.discard(n[0]);o.append(n[0])
        if len(o)>len(best):best=o
    return F.X[best][:,:2]
def strokes(F,R,n,up,lo,ang,length,seed_t=None,lift=(.012,.03),bend=.0,m=7,jit=.12,tight=1.,both=False,dens=None):
    """short hairs between an upper and a lower edge (natural coordinates). ang(t): direction in degrees at place t along the band"""
    out=[]
    U,Lw=curve(up,80),curve(lo,80);t=R.random(n) if dens is None else np.interp(R.random(n),np.r_[0,np.cumsum(dens)/np.sum(dens)],np.linspace(0,1,len(dens)+1));q=R.random(n)*tight+(1-tight)/2;j=t*79;g=lambda A:np.stack([np.interp(j,np.arange(80),A[:,k]) for k in(0,1)],1);p=g(U)*(1-q[:,None])+g(Lw)*q[:,None];a=np.radians(ang(t,q)+R.normal(size=n)*jit*57);l=length(t)*(.72+.5*R.random(n));s=np.linspace(0,1,m)[None,:,None];d=np.stack([np.cos(a),np.sin(a)],1)[:,None];nn=np.stack([-np.sin(a),np.cos(a)],1)[:,None];xy=p[:,None]+(d*(s-.35)+nn*bend*(s-.35)**2)*l[:,None,None];return xy
