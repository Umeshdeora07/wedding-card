# tailoring: every piece is made on the resting body, then follows the bones
import numpy as np,mh
from rig import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as g1
ARM=set()
for q in('.L','.R'):ARM|=below('upperarm01'+q)
ARMI=np.array([IDX[b] for b in ARM]);wA=(np.isin(WI,ARMI)*WW).sum(1)
def grid(nu,nv,wrap=True):
    f=[]
    for j in range(nv-1):
        for i in range(nu if wrap else nu-1):
            a=j*nu+i;b=j*nu+(i+1)%nu;f.append((a,b,b+nu,a+nu))
    return np.array(f)
def griduv(nu,nv,wrap,us=1,vs=1,u0=0,v0=0,flip=True):
    o=[]
    for j in range(nv-1):
        for i in range(nu if wrap else nu-1):
            a,b=i/(nu if wrap else nu-1),(i+1)/(nu if wrap else nu-1);c,d=j/(nv-1),(j+1)/(nv-1)
            for x,y in((a,c),(b,c),(b,d),(a,d)):o.append((u0+x*us,1-(v0+y*vs) if flip else v0+y*vs))
    return np.array(o)
def normals(v,f):
    n=np.zeros_like(v);a=v[f[:,0]];n4=f.shape[1]==4;c=np.cross(v[f[:,2]]-a,(v[f[:,3]]-v[f[:,1]]) if n4 else (v[f[:,1]]-a)*-1)
    for k in range(f.shape[1]):np.add.at(n,f[:,k],c)
    return nrm(n)
def relax(v,f,it=5,lam=.5,fix=None):
    n=len(v);s=[];e=np.concatenate([f[:,[k,(k+1)%f.shape[1]]] for k in range(f.shape[1])]);e=np.unique(np.sort(e,1),axis=0)
    for _ in range(it):
        a=np.zeros_like(v);c=np.zeros(n);np.add.at(a,e[:,0],v[e[:,1]]);np.add.at(a,e[:,1],v[e[:,0]]);np.add.at(c,e[:,0],1);np.add.at(c,e[:,1],1)
        d=(a/np.maximum(c,1)[:,None]-v)*lam
        if fix is not None:d[fix]=0
        v=v+d
    return v
def tube(path,r,n=8,up=None,cap=True,flat=1.,uvs=(1,1)):
    """round (or flattened) tube along a path; r may vary"""
    p=np.asarray(path,float);m=len(p);t=nrm(np.gradient(p,axis=0));r=np.broadcast_to(np.asarray(r,float),(m,)).copy();u=np.array(up if up is not None else [0,1,.01],float)
    a=nrm(np.cross(t,np.broadcast_to(u,t.shape)));b=np.cross(a,t);an=np.linspace(0,2*np.pi,n,endpoint=False)
    v=(p[:,None]+a[:,None]*(np.cos(an)[None,:,None]*r[:,None,None])+b[:,None]*(np.sin(an)[None,:,None]*r[:,None,None]*flat)).reshape(-1,3)
    f=grid(n,m);uv=griduv(n,m,True,uvs[0],uvs[1])
    if cap:
        v=np.concatenate([v,p[:1],p[-1:]]);k=len(v);c=[(i,(i+1)%n,k-2,k-2) for i in range(n)]+[((m-1)*n+(i+1)%n,(m-1)*n+i,k-1,k-1) for i in range(n)]
        f=np.concatenate([f,[(a,b_,c_,-1) for a,b_,c_,_ in c]]);uv=np.concatenate([uv,np.zeros((3*len(c),2))])
    return v,f,uv
def ball(c,r,nu=12,nv=8,sq=(1,1,1)):
    a=np.linspace(0,2*np.pi,nu,endpoint=False);b=np.linspace(0,np.pi,nv);v=np.array([[np.sin(q)*np.cos(p)*sq[0],np.cos(q)*sq[1],np.sin(q)*np.sin(p)*sq[2]] for q in b for p in a])*r+c;return v,grid(nu,nv)[:,::-1]
def ring(c,R,r,normal=(0,1,0),nu=28,nv=8,sq=(1,1)):
    n=nrm(np.array(normal,float));a=nrm(np.cross(n,[.123,.01,1.]));b=np.cross(n,a);t=np.linspace(0,2*np.pi,nu,endpoint=False);v=[]
    for q in np.linspace(0,2*np.pi,nv,endpoint=False):
        for p in t:v.append(np.asarray(c)+(a*np.cos(p)*sq[0]+b*np.sin(p)*sq[1])*(R+r*np.cos(q))+n*r*np.sin(q))
    f=grid(nu,nv+1);f=np.where(f>=nu*nv,f-nu*nv,f);return np.array(v),f
def join(parts):
    v=[];f=[];o=0
    for a,b in parts:
        b=np.asarray(b)
        if b.shape[1]==3:b=np.concatenate([b,-np.ones((len(b),1),int)],1)
        v.append(a);f.append(np.where(b>=0,b+o,-1));o+=len(a)
    return np.concatenate(v),np.concatenate(f)
class Dress:
    def __init__(s,rig):
        s.r=rig;s.V=rig.rest;s.parts=[]
        s.bi=np.unique(np.concatenate([mh.verts('body'),mh.verts('helper-tights')]));s.kd=cKDTree(s.V[s.bi]);s.kskin=None
        t=mh.verts('helper-tights');s.tor=t[(wA[t]<.45)];b=mh.verts('body');s.hd=b[wH[b]>.6];s.bodyv=b;s.neck=b[(wA[b]<.02)&(mh.V0[b][:,1]>5.2)&(wH[b]<.6)]
        s.y=lambda n:s.r.J[n][1]
    # --- weights for new pieces
    def weights(s,v,only=None,noarm=False,to='spine01',k=4):
        d,i=s.kd.query(v,k=k);a=1/(d+.02)**2;a/=a.sum(1,keepdims=True);W=np.zeros((len(v),len(ORDER)));bi=s.bi[i]
        for q in range(k):
            for z in range(WI.shape[1]):np.add.at(W,(np.arange(len(v)),WI[bi[:,q],z]),a[:,q]*WW[bi[:,q],z])
        if noarm:
            l=[IDX[b] for b in ARM|{'clavicle.L','clavicle.R','shoulder01.L','shoulder01.R'}];W[:,IDX[to]]+=W[:,l].sum(1);W[:,l]=0
        if only:
            if isinstance(only,str):W[:]=0;W[:,IDX[only]]=1
            else:W=only(v,W)
        j=np.argsort(-W,1)[:,:6];w=np.take_along_axis(W,j,1);return j,w/np.maximum(w.sum(1,keepdims=True),1e-9)
    def add(s,name,v,f,mat,uv=None,vcol=None,sub=0,solid=0,bind=None,smooth=True,layer=None,**k):
        wi,ww=s.weights(v,**k);p=dict(name=name,v=np.asarray(v,float),f=np.asarray(f),mat=mat,uv=uv,vcol=vcol,sub=sub,solid=solid,wi=wi,ww=ww,bind=None,smooth=smooth,layer=layer)
        if bind=='skin':
            if s.kskin is None:s.kskin=cKDTree(s.V[s.hd])
            d,i=s.kskin.query(v,k=3);a=1/(d+.01)**2;p['bind']=(s.hd[i],a/a.sum(1,keepdims=True))
        s.parts.append(p);return p
    def hair(s,name,strands,radius,mat,bind=None,**k):
        """strands: m x n x 3"""
        m,n,_=strands.shape;p=s.add(name,strands.reshape(-1,3),np.zeros((0,4),int),mat,bind=bind,**k);p['curve']=(m,n);p['rad']=np.broadcast_to(radius,(m,n)).copy();return p
    # --- outline of the body at a height, as the hull of a slice
    def hull(s,y,verts,d=.18,n=72,sm=2.,c=(0,0)):
        v=s.V[verts];an=np.linspace(0,2*np.pi,n,endpoint=False);nn=np.stack([np.sin(an),np.cos(an)],1);q=v[np.abs(v[:,1]-y)<d]
        if len(q)<4:return None
        h=((q[:,[0,2]]-c)@nn.T).max(0);return g1(h,sm,mode='wrap')
    def outline(s,h,c=(0,0)):
        n=h.shape[-1];an=np.linspace(0,2*np.pi,n,endpoint=False);dh=(np.roll(h,-1,-1)-np.roll(h,1,-1))/(2*2*np.pi/n)
        return np.stack([c[0]+h*np.sin(an)+dh*np.cos(an),c[1]+h*np.cos(an)-dh*np.sin(an)],-1)
    def sections(s,ys,verts,d=.2,n=72,sm=2.,drop=False,c=(0,0)):
        H=[];last=None
        for y in ys:
            h=s.hull(y,verts,d,n,sm,c)
            if h is None:h=last if last is not None else np.full(n,.05)
            if drop and last is not None:h=np.maximum(h,last)
            H.append(h);last=h
        return np.array(H)
    def tight(s,name,keep,off,mat,it=4,sub=1,uvs=None,**k):
        f=mh.faces('helper-tights');V=mh.V0;m=keep(V[f].mean(1));f=f[m];i=np.unique(f);mp=-np.ones(len(V),int);mp[i]=np.arange(len(i));g=mp[f];v=relax(s.V[i],g,it,.5);n=normals(v,g);v=v+n*(off(V[i])[:,None] if callable(off) else off)
        uv=None
        if uvs:
            c=v[g].reshape(-1,3);uv=np.stack([c[:,0]*uvs,c[:,1]*uvs],1)
        p=s.add(name,v,g,mat,uv=uv,sub=sub,**k);p['src']=i
        # the original bone weights are exact for this piece
        p['wi'],p['ww']=WI[i],WW[i];return p
