# gets the still pictures ready for the film engine: light values, distances, spilled light. python pack.py [names...]
import sys,os,json,glob;sys.path.insert(0,'/tmp/ghar/w')
import numpy as np
from exr import load
from look import glow
from scipy.ndimage import minimum_filter
P='/tmp/ghar/film/plates/';Q='/tmp/ghar/film/pk/'
from numba import njit
@njit(cache=True)
def pure(a,z,lim,rel,reach):
    """pixels just behind the edge of a nearer thing carry some of its colour (thin rings beside lamps): take the colour of clean pixels behind it"""
    h,w=z.shape;bad=np.zeros((h,w),np.uint8);o=a.copy();n=0
    for y in range(h):
        for x in range(w):
            if z[y,x]>1e8:continue
            m=1e9
            for j in range(max(0,y-1),min(h,y+2)):
                for i in range(max(0,x-1),min(w,x+2)):
                    if z[j,i]<m:m=z[j,i]
            if z[y,x]>m+max(lim,rel*m):bad[y,x]=1;continue
            for j in range(max(0,y-3),min(h,y+4)):      # lamps are so bright that they colour the pixels round them
                for i in range(max(0,x-3),min(w,x+4)):
                    if max(a[j,i,0],a[j,i,1],a[j,i,2])>1.5 and z[y,x]>z[j,i]+max(lim,rel*z[j,i]):bad[y,x]=1
    for y in range(h):
        for x in range(w):
            if not bad[y,x]:continue
            for r in range(1,reach+1):
                s=0.;c0=c1=c2=c3=0.
                for j in range(max(0,y-r),min(h,y+r+1)):
                    for i in range(max(0,x-r),min(w,x+r+1)):
                        if max(abs(j-y),abs(i-x))!=r or bad[j,i] or z[j,i]>1e8 or abs(z[j,i]-z[y,x])>.04*z[y,x]:continue
                        k=1./((j-y)**2+(i-x)**2);s+=k;c0+=k*a[j,i,0];c1+=k*a[j,i,1];c2+=k*a[j,i,2];c3+=k*a[j,i,3]
                if s>0:o[y,x,0]=c0/s;o[y,x,1]=c1/s;o[y,x,2]=c2/s;o[y,x,3]=c3/s;n+=1;break
    return o,n
def windows(n,a,z):
    """the corners of the yellow window frames upstairs: small dark gaps, painted over"""
    if n[0] not in 'be' or n[2:]!='_0':return a
    import film
    h,w=z.shape;d=film.platecam(n[0],int(n[1]),h);Y,X=np.mgrid[0:h,0:w];u=(X+.5-w/2)/d[12];v=-(Y+.5-h/2)/d[12];R=d[3:6]+u[...,None]*d[6:9]+v[...,None]*d[9:12];P=d[:3]+z[...,None]*R;x,y,q=P[...,0],P[...,1],P[...,2];o=a
    import court;t=0
    for (x0,x1,z0,z1) in court.WINS:
        r=.42;pts=court.winpath(x0,x1,z0,z1);near=np.full((h,w),9.,np.float32)
        for (p0,q0),(p1,q1) in zip(pts[:-1],pts[1:]):
            l2=(p1-p0)**2+(q1-q0)**2;s=np.clip(((x-p0)*(p1-p0)+(q-q0)*(q1-q0))/l2,0,1);near=np.minimum(near,np.hypot(x-p0-s*(p1-p0),q-q0-s*(q1-q0)))
        cor=np.full((h,w),9.,np.float32)
        for p0,q0 in pts[1:-1]:cor=np.minimum(cor,np.hypot(x-p0,q-q0))
        L=a[...,:3].max(-1);m=(np.abs(y-court.WINY)<.4)&(near<.053)&(cor<.16);dark=m&(L<.13*(1 if n[0]=='b' else .35)*3)
        if not dark.any():continue
        from scipy.ndimage import binary_dilation,distance_transform_edt
        dark=binary_dilation(dark,iterations=2)&m;good=(np.abs(y-court.WINY)<.4)&(near<.047)&~dark&(L>.13*(1 if n[0]=='b' else .35)*3)
        if good.sum()<20:continue
        i=distance_transform_edt(~good,return_distances=False,return_indices=True);o=o.copy();o[dark]=a[i[0][dark],i[1][dark]];a=o;t+=int(dark.sum())
    print(n,'window corners',t);return a
def nogarland(a,z):
    """the garland that hangs before the wall at the upper left: taken away, because the camera never sees what is behind it"""
    a,z=a.copy(),z.copy();h,w=z.shape;R=np.random.default_rng(1)
    for y in range(int(.152*h)):
        x0=int(.120*w);x1=int((.246 if y<.018*h else .214)*w);l=slice(x0-14,x0-2);r=slice(x1+2,x1+14);t=np.linspace(0,1,x1-x0)[:,None]
        a[y,x0:x1]=np.median(a[y,l],0)*(1-t)+np.median(a[y,r],0)*t;z[y,x0:x1]=np.median(z[y,l])*(1-t[:,0])+np.median(z[y,r])*t[:,0]
    return a,z
GAPS={'a0':[(.10,.24,.46,.485,0)],'a1':[(.545,.585,.60,.70,1),(0,.03,.36,.39,0)],'a2':[(.61,.67,.56,.66,1)],'a3':[(.665,.735,.52,.69,1)],'a4':[(.71,.79,.46,.65,1)],'a5':[(.74,.83,.42,.64,1)],
 'b0':[(.765,.83,.42,.585,1)],'b1':[(.86,.94,.42,.64,1)],'f0':[(0,.17,.28,.32,0)],'i0':[(.68,.755,.51,.68,1)],'i1':[(.69,.75,.63,.78,1)],'i2':[(0,.06,.475,.505,0),(.70,.74,.70,.79,1)]}
def gaps(n,a,z):
    """places where the sky shines through between the stairs and the wall, and over the balcony door: closed with the wall in shade"""
    from scipy.ndimage import distance_transform_edt
    a,z=a.copy(),z.copy();h,w=z.shape
    for x0,x1,y0,y1,side in GAPS[n[:2]]:
        S=np.s_[int(y0*h):int(y1*h),int(x0*w):int(x1*w)];A,Z=a[S],z[S];sky=Z>1e8
        if not sky.any():continue
        if side:
            C=np.zeros(A.shape,np.float32);D=np.zeros(Z.shape,np.float32);c0=d0=None
            for y in range(len(Z)):
                q=np.nonzero(sky[y])[0]
                if len(q) and q[0]>4:l=np.s_[max(0,q[0]-14):q[0]-2];c0=np.median(A[y,l],0);d0=np.median(Z[y,l])
                if c0 is not None:C[y]=c0;D[y]=d0
            for y in range(len(Z)-1,-1,-1):
                if D[y,0]==0 and y+1<len(Z):C[y]=C[y+1];D[y]=D[y+1]
            C=C*np.float32(.62)
        else:i=distance_transform_edt(sky|(A[...,3]<.98),return_distances=False,return_indices=True);C=A[i[0],i[1]];D=Z[i[0],i[1]]
        k=1-np.clip(A[...,3:],0,1);near=k[...,0]>.004;A[...,:3]=np.where(near[...,None],A[...,:3]+k*C[...,:3],A[...,:3]);A[...,3]=np.where(near,1.,A[...,3]);Z[sky]=D[sky];a[S]=A;z[S]=Z;print(n,'gap closed',int(sky.sum()))
    return a,z
def one(n,src=P):
    f=f'{src}{n}.exr';o=f'{Q}{n}'
    if os.path.exists(o+'_z.npy') and os.path.getmtime(o+'_z.npy')>os.path.getmtime(f):return
    a,z=load(f);a[...,:3]=np.minimum(a[...,:3],14.)
    if n=='c0_0':a,z=nogarland(a,z)
    z=np.where((a[...,3]<.004)|(z>5e3),1e9,z).astype(np.float32);e=(a[...,3]>=.004)&(z>1e8)
    for _ in range(3):      # edges against the sky: they belong to the thing, not to the sky
        if not e.any():break
        m=minimum_filter(z,3);z=np.where(e,m,z);e=(a[...,3]>=.004)&(z>1e8)
    a[...,:]=np.where(e[...,None],0,a)
    if n.endswith('_0'):a,k=pure(a.astype(np.float32),z,.10,.012,7);print(n,'edge pixels',k);a=windows(n,a,z)
    if n[:2] in GAPS and n.endswith('_0'):a,z=gaps(n,a,z)
    np.save(o+'_c.npy',a.astype(np.float16));np.save(o+'_z.npy',z);print(n,a.shape,flush=True)
def folder(small):
    global Q
    Q='/tmp/ghar/film/'+('pks/' if small else 'pk/')
if __name__=='__main__':
    os.makedirs(Q,exist_ok=True);src=P
    if sys.argv[1:2]==['small']:src=P+'../small/';folder(1);sys.argv.pop(1);os.makedirs(Q,exist_ok=True)
    for n in sys.argv[1:] or [os.path.basename(f)[:-4] for f in sorted(glob.glob(src+'*.exr'))]:one(n,src)
