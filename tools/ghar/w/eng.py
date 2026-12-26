# the film engine: moves the camera through the still pictures (every pixel knows its distance), puts people, flames, petals and lights into them
import numpy as np,math
from numba import njit,prange
def basis(p,l,fov,H):
    p,l=np.asarray(p,float),np.asarray(l,float);f=l-p;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,f);F=H/2/math.tan(math.radians(fov)/2);return np.concatenate([p,f,r,u,[F]])
@njit(fastmath=True,cache=True)
def splat(Zd,Z,s,d,W,H,near):
    """distances of a still picture seen from the film camera (nearest wins)"""
    h,w=Z.shape;F=s[12];G=d[12]
    # source ray -> film camera: linear in x,y
    a=np.empty((3,3));o=np.empty(3)
    for i in range(3):
        k=3+3*i;o[i]=(s[0]-d[0])*d[k]+(s[1]-d[1])*d[k+1]+(s[2]-d[2])*d[k+2]
        for j in range(3):q=3+3*j;a[i,j]=s[q]*d[k]+s[q+1]*d[k+1]+s[q+2]*d[k+2]
    for y in range(h):
        v=-(y+.5-h/2)/F
        for x in range(w):
            z=Z[y,x]
            if z>1e8:continue
            u=(x+.5-w/2)/F;zd=o[0]+z*(a[0,0]+u*a[0,1]+v*a[0,2])
            if zd<near:continue
            X=(o[1]+z*(a[1,0]+u*a[1,1]+v*a[1,2]))/zd*G+W/2-.5;Y=-(o[2]+z*(a[2,0]+u*a[2,1]+v*a[2,2]))/zd*G+H/2-.5
            i0=int(math.floor(X));j0=int(math.floor(Y))
            if i0<-1 or j0<-1 or i0>=W or j0>=H:continue
            for j in range(max(0,j0),min(H,j0+2)):
                for i in range(max(0,i0),min(W,i0+2)):
                    if zd<Zd[j,i]:Zd[j,i]=zd
@njit(fastmath=True,cache=True)
def clean(Z,W,H):
    """single far pixels between near ones are gaps: close them; larger gaps take the farther neighbour"""
    for y in range(1,H-1):
        for x in range(1,W-1):
            z=Z[y,x];a=Z[y,x-1];b=Z[y,x+1];c=Z[y-1,x];e=Z[y+1,x];m=max(a,b);n=max(c,e)
            if z>1.06*m and m<1e8:Z[y,x]=m
            elif z>1.06*n and n<1e8:Z[y,x]=n
@njit(fastmath=True,cache=True)
def opensky(Z,W,H,Zp,s,d,SK):
    """marks the empty places where this still picture shows open sky"""
    h,w=Zp.shape;F=s[12];D=d[12];a=np.empty((3,3))
    for i in range(3):
        k=3+3*i
        for j in range(3):q=3+3*j;a[i,j]=d[q]*s[k]+d[q+1]*s[k+1]+d[q+2]*s[k+2]
    for y in range(H):
        v=-(y+.5-H/2)/D
        for x in range(W):
            if Z[y,x]<1e8 or SK[y,x]:continue
            u=(x+.5-W/2)/D;zs=a[0,0]+u*a[0,1]+v*a[0,2]
            if zs>.01:
                X=(a[1,0]+u*a[1,1]+v*a[1,2])/zs*F+w/2;Y=-(a[2,0]+u*a[2,1]+v*a[2,2])/zs*F+h/2;i=min(w-1,max(0,int(X)));j=min(h-1,max(0,int(Y)))
                if Zp[j,i]>1e8:SK[y,x]=1
@njit(fastmath=True,cache=True)
def fillz(Z,W,H,SK,reach):
    """larger gaps: take the farther neighbour's distance, unless a still picture shows open sky there"""
    ys=[];xs=[]
    for y in range(H):
        for x in range(W):
            if Z[y,x]>1e8 and not SK[y,x]:ys.append(y);xs.append(x)
    n=len(ys);V=np.zeros(n,np.float32)
    for it in range(reach):
        c=0
        for q in range(n):
            y=ys[q];x=xs[q];V[q]=0
            if Z[y,x]<1e8:continue
            m=0.
            for dy in(-1,0,1):
                for dx in(-1,0,1):
                    yy=y+dy;xx=x+dx
                    if 0<=yy<H and 0<=xx<W and Z[yy,xx]<1e8 and Z[yy,xx]>m:m=Z[yy,xx]
            V[q]=m;c+=1
        if c==0:break
        for q in range(n):
            if V[q]>0:Z[ys[q],xs[q]]=V[q]
@njit(fastmath=True,cache=True)
def ground(Zd,M,W,H,d,z0,far,S,sz):
    """the floor beyond the edges of all still pictures: its distance follows from the height of the floor"""
    D=d[12];n=0
    for y in range(H):
        v=-(y+.5-H/2)/D
        for x in range(W):
            if Zd[y,x]<1e8:continue
            u=(x+.5-W/2)/D;q=d[5]+u*d[8]+v*d[11]
            if q>-.02:continue
            z=(z0-d[2])/q
            if z<.05 or z>far:continue
            seen=False
            for k in range(len(S)):
                s=S[k];p0=d[0]+z*(d[3]+u*d[6]+v*d[9])-s[0];p1=d[1]+z*(d[4]+u*d[7]+v*d[10])-s[1];p2=z0-s[2];zs=p0*s[3]+p1*s[4]+p2*s[5]
                if zs<.05:continue
                X=(p0*s[6]+p1*s[7]+p2*s[8])/zs*s[12]+sz[k,1]/2;Y=-(p0*s[9]+p1*s[10]+p2*s[11])/zs*s[12]+sz[k,0]/2
                if 2<X<sz[k,1]-2 and 2<Y<sz[k,0]-2:seen=True
            if seen:continue
            Zd[y,x]=z;M[y,x]=1;n+=1
    return n
@njit(fastmath=True,cache=True)
def mirror(out,wt,M,Zd,C,s,d,W,H,weight):
    """colour of that floor: the still picture goes on beyond its edge like in a mirror"""
    h,w=C.shape[:2];D=d[12]
    for y in range(H):
        v=-(y+.5-H/2)/D
        for x in range(W):
            if not M[y,x]:continue
            if M[y,x]==1:
                M[y,x]=2;wt[y,x]=0.
                for c in range(4):out[y,x,c]=0.
            z=Zd[y,x];u=(x+.5-W/2)/D;p0=d[0]+z*(d[3]+u*d[6]+v*d[9])-s[0];p1=d[1]+z*(d[4]+u*d[7]+v*d[10])-s[1];p2=d[2]+z*(d[5]+u*d[8]+v*d[11])-s[2];zs=p0*s[3]+p1*s[4]+p2*s[5]
            if zs<.05:continue
            X=(p0*s[6]+p1*s[7]+p2*s[8])/zs*s[12]+w/2-.5;Y=-(p0*s[9]+p1*s[10]+p2*s[11])/zs*s[12]+h/2-.5
            if X<0:X=-X
            if X>w-2:X=2*(w-2)-X
            if Y<0:Y=-Y
            if Y>h-2:Y=2*(h-2)-Y
            if X<0 or Y<0 or X>w-2 or Y>h-2:continue
            i=int(X);j=int(Y);fx=X-i;fy=Y-j;wt[y,x]+=weight
            for c in range(4):out[y,x,c]+=weight*((1-fy)*((1-fx)*C[j,i,c]+fx*C[j,i+1,c])+fy*((1-fx)*C[j+1,i,c]+fx*C[j+1,i+1,c]))
@njit(fastmath=True,cache=True)
def inpaint(I,wt,Z,lim,reach):
    """places that no still picture has seen: colour from the neighbours behind"""
    H,W=wt.shape;ys=[];xs=[]
    for y in range(H):
        for x in range(W):
            if wt[y,x]<lim:ys.append(y);xs.append(x)
    n=len(ys);V=np.zeros((n,4),np.float32);ok=np.zeros(n,np.uint8)
    for it in range(reach):
        c=0
        for q in range(n):
            y=ys[q];x=xs[q];ok[q]=0
            if wt[y,x]>=lim:continue
            c+=1;z=Z[y,x];s=0.;r0=r1=r2=r3=0.
            for dy in(-1,0,1):
                for dx in(-1,0,1):
                    yy=y+dy;xx=x+dx
                    if 0<=yy<H and 0<=xx<W and wt[yy,xx]>=lim and Z[yy,xx]>z*.93:
                        k=1. if dx*dy==0 else .7;s+=k;r0+=k*I[yy,xx,0];r1+=k*I[yy,xx,1];r2+=k*I[yy,xx,2];r3+=k*I[yy,xx,3]
            if s>0:V[q,0]=r0/s;V[q,1]=r1/s;V[q,2]=r2/s;V[q,3]=r3/s;ok[q]=1
        if c==0:break
        for q in range(n):
            if ok[q]:
                y=ys[q];x=xs[q]
                for c_ in range(4):I[y,x,c_]=V[q,c_]
                wt[y,x]=1.
    return n
@njit(fastmath=True,cache=True)
def cub(t):
    t2=t*t;t3=t2*t;return -.5*t3+t2-.5*t,1.5*t3-2.5*t2+1.,-1.5*t3+2*t2+.5*t,.5*t3-.5*t2
@njit(fastmath=True,cache=True)
def warp(out,wt,Zd,C,Z,s,d,W,H,weight,tol,sharp):
    """colour of one still picture on the film picture; out += weight*visible*colour"""
    h,w=Z.shape;F=s[12];D=d[12];a=np.empty((3,3));o=np.empty(3)
    for i in range(3):
        k=3+3*i;o[i]=(d[0]-s[0])*s[k]+(d[1]-s[1])*s[k+1]+(d[2]-s[2])*s[k+2]
        for j in range(3):q=3+3*j;a[i,j]=d[q]*s[k]+d[q+1]*s[k+1]+d[q+2]*s[k+2]
    for y in range(H):
        v=-(y+.5-H/2)/D
        for x in range(W):
            z=Zd[y,x];sky=z>1e8
            if sky:z=6000.
            u=(x+.5-W/2)/D;zs=o[0]+z*(a[0,0]+u*a[0,1]+v*a[0,2])
            if zs<.05:continue
            X=(o[1]+z*(a[1,0]+u*a[1,1]+v*a[1,2]))/zs*F+w/2-.5;Y=-(o[2]+z*(a[2,0]+u*a[2,1]+v*a[2,2]))/zs*F+h/2-.5
            e=1.
            if X<0:e=max(0.,1+X/14.);X=0.
            elif X>w-1.001:e=max(0.,1-(X-w+1)/14.);X=w-1.001
            if Y<0:e=min(e,max(0.,1+Y/14.));Y=0.
            elif Y>h-1.001:e=min(e,max(0.,1-(Y-h+1)/14.));Y=h-1.001
            i0=int(X);j0=int(Y);fx=X-i0;fy=Y-j0;i1=min(w-1,i0+1);j1=min(h-1,j0+1)
            zz=Z[j0 if fy<.5 else j1,i0 if fx<.5 else i1];df=abs((1e4 if zz>1e8 else zz)-(1e4 if sky else zs))/(1e4 if sky else zs)
            vis=1. if df<tol else max(0.,1-(df-tol)/tol)
            if sky:      # open sky: nothing to fetch
                if zz>1e8:wt[y,x]+=weight*e
                else:wt[y,x]+=weight*e*1e-5
                continue
            q=weight*(e*vis+1e-4*(.02+e)*(.3+vis))
            if 0<i0<w-2 and 0<j0<h-2 and sharp:
                ax,bx,cx,dx=cub(fx);ay,by,cy,dy=cub(fy);r0=r1=r2=r3=0.;lo=1e9;hi=-1e9
                for jj in range(4):
                    wy=ay if jj==0 else by if jj==1 else cy if jj==2 else dy;p=j0-1+jj;c0=c1=c2=c3=0.
                    for ii in range(4):
                        wx=ax if ii==0 else bx if ii==1 else cx if ii==2 else dx;t=C[p,i0-1+ii];c0+=wx*t[0];c1+=wx*t[1];c2+=wx*t[2];c3+=wx*t[3]
                    r0+=wy*c0;r1+=wy*c1;r2+=wy*c2;r3+=wy*c3
                # no ringing: stay between the four nearest values
                A=C[j0,i0];B=C[j0,i1];E=C[j1,i0];K=C[j1,i1]
                r0=min(max(r0,min(A[0],B[0],E[0],K[0])),max(A[0],B[0],E[0],K[0]));r1=min(max(r1,min(A[1],B[1],E[1],K[1])),max(A[1],B[1],E[1],K[1]));r2=min(max(r2,min(A[2],B[2],E[2],K[2])),max(A[2],B[2],E[2],K[2]));r3=min(max(r3,0.),1.)
            else:
                A=C[j0,i0];B=C[j0,i1];E=C[j1,i0];K=C[j1,i1];k0=(1-fx)*(1-fy);k1=fx*(1-fy);k2=(1-fx)*fy;k3=fx*fy
                r0=k0*A[0]+k1*B[0]+k2*E[0]+k3*K[0];r1=k0*A[1]+k1*B[1]+k2*E[1]+k3*K[1];r2=k0*A[2]+k1*B[2]+k2*E[2]+k3*K[2];r3=k0*A[3]+k1*B[3]+k2*E[3]+k3*K[3]
            out[y,x,0]+=q*r0;out[y,x,1]+=q*r1;out[y,x,2]+=q*r2
            out[y,x,3]+=q*r3;wt[y,x]+=q
@njit(fastmath=True,cache=True)
def norm(out,wt):
    for y in range(out.shape[0]):
        for x in range(out.shape[1]):
            k=1/max(wt[y,x],1e-9)
            for c in range(4):out[y,x,c]*=k
@njit(fastmath=True,cache=True)
def over(I,ZI,L,ZL,tol):
    """a front layer (light already times cover) over the picture where it is nearer"""
    for y in range(I.shape[0]):
        for x in range(I.shape[1]):
            a=L[y,x,3]
            if ZL[y,x]>1e8 or ZL[y,x]>ZI[y,x]+tol:
                continue
            for c in range(3):I[y,x,c]=L[y,x,c]+I[y,x,c]*(1-a)
            if a>.5 and ZL[y,x]<ZI[y,x]:ZI[y,x]=ZL[y,x]
@njit(fastmath=True,cache=True)
def card(I,ZI,S,o,ex,ey,d,W,H,bias,gain,alpha,wz):
    """a picture standing in the room (light times cover, alpha): corner o, edges ex (right), ey (down); bias: how much nearer things must be to hide it"""
    sh,sw=S.shape[:2];D=d[12]
    # corners -> box on the film picture
    x0=1e9;x1=-1e9;y0=1e9;y1=-1e9;close=False
    for k in range(4):
        p0=o[0]+(ex[0] if k&1 else 0)+(ey[0] if k&2 else 0)-d[0];p1=o[1]+(ex[1] if k&1 else 0)+(ey[1] if k&2 else 0)-d[1];p2=o[2]+(ex[2] if k&1 else 0)+(ey[2] if k&2 else 0)-d[2];z=p0*d[3]+p1*d[4]+p2*d[5]
        if z<.05:close=True;continue
        X=(p0*d[6]+p1*d[7]+p2*d[8])/z*D+W/2;Y=-(p0*d[9]+p1*d[10]+p2*d[11])/z*D+H/2;x0=min(x0,X);x1=max(x1,X);y0=min(y0,Y);y1=max(y1,Y)
    if close:
        if x0>x1:return
        x0=0;x1=W;y0=0;y1=H
    n0=ex[1]*ey[2]-ex[2]*ey[1];n1=ex[2]*ey[0]-ex[0]*ey[2];n2=ex[0]*ey[1]-ex[1]*ey[0];dn=(o[0]-d[0])*n0+(o[1]-d[1])*n1+(o[2]-d[2])*n2;lx=ex[0]**2+ex[1]**2+ex[2]**2;ly=ey[0]**2+ey[1]**2+ey[2]**2
    for y in range(max(0,int(y0)),min(H,int(y1)+2)):
        v=-(y+.5-H/2)/D
        for x in range(max(0,int(x0)),min(W,int(x1)+2)):
            u=(x+.5-W/2)/D;r0=d[3]+u*d[6]+v*d[9];r1=d[4]+u*d[7]+v*d[10];r2=d[5]+u*d[8]+v*d[11];q=r0*n0+r1*n1+r2*n2
            if abs(q)<1e-9:continue
            z=dn/q
            if z<.05 or ZI[y,x]<z-bias:continue
            p0=d[0]+z*r0-o[0];p1=d[1]+z*r1-o[1];p2=d[2]+z*r2-o[2];X=(p0*ex[0]+p1*ex[1]+p2*ex[2])/lx*sw-.5;Y=(p0*ey[0]+p1*ey[1]+p2*ey[2])/ly*sh-.5
            if X<-.5 or Y<-.5 or X>sw-.5 or Y>sh-.5:continue
            X=min(max(X,0.),sw-1.001);Y=min(max(Y,0.),sh-1.001);i=int(X);j=int(Y);fx=X-i;fy=Y-j
            if 0<i<sw-2 and 0<j<sh-2:
                ax,bx,cx,dx=cub(fx);ay,by,cy,dy=cub(fy);c0=c1=c2=c3=0.
                for jj in range(4):
                    wy=ay if jj==0 else by if jj==1 else cy if jj==2 else dy
                    for ii in range(4):
                        wx=wy*(ax if ii==0 else bx if ii==1 else cx if ii==2 else dx);t=S[j-1+jj,i-1+ii];c0+=wx*t[0];c1+=wx*t[1];c2+=wx*t[2];c3+=wx*t[3]
                c0=max(c0,0.);c1=max(c1,0.);c2=max(c2,0.);c3=min(max(c3,0.),1.)
            else:
                k0=(1-fx)*(1-fy);k1=fx*(1-fy);k2=(1-fx)*fy;k3=fx*fy;A=S[j,i];B=S[j,i+1];E=S[j+1,i];K=S[j+1,i+1];c0=k0*A[0]+k1*B[0]+k2*E[0]+k3*K[0];c1=k0*A[1]+k1*B[1]+k2*E[1]+k3*K[1];c2=k0*A[2]+k1*B[2]+k2*E[2]+k3*K[2];c3=k0*A[3]+k1*B[3]+k2*E[3]+k3*K[3]
            c3*=alpha;I[y,x,0]=c0*gain[0]*alpha+I[y,x,0]*(1-c3);I[y,x,1]=c1*gain[1]*alpha+I[y,x,1]*(1-c3);I[y,x,2]=c2*gain[2]*alpha+I[y,x,2]*(1-c3)
            if wz and c3>.6 and z<ZI[y,x]:ZI[y,x]=z
@njit(fastmath=True,cache=True)
def add_blob(I,ZI,X,Y,z,rx,ry,col,kind,ph,bias):
    """soft lights on the film picture: kind 0 round glow, 1 flame, 2 star glint, 3 hard spark"""
    H,W=I.shape[:2]
    R=3.2 if kind!=2 else 1.
    for y in range(max(0,int(Y-ry*R)),min(H,int(Y+ry*R)+1)):
        for x in range(max(0,int(X-rx*R)),min(W,int(X+rx*R)+1)):
            if ZI[y,x]<z-bias:continue
            a=(x+.5-X)/rx;b=(y+.5-Y)/ry
            if kind==0:q=math.exp(-1.3*(a*a+b*b))
            elif kind==1:
                h=.5-b*.5;a2=a-.22*math.sin(ph+2.2*h)*max(0.,h);w=.62*math.sqrt(max(0.,h*4.))*max(0.,1-h)**.8*1.15 if 0<h<1 else 0.
                q=0. if w<=0 else min(1.,max(0.,1.35*(1-(a2/w)**2)))
            elif kind==2:q=max(0.,(1-abs(a))*math.exp(-60*b*b))+max(0.,(1-abs(b))*math.exp(-60*a*a))+.8*math.exp(-26*(a*a+b*b))
            else:q=math.exp(-2.4*(a*a+b*b)**1.2)
            if kind==1:
                f=q;hot=min(1.,1.6*q*(1-.35*max(0.,.5-b*.5)));I[y,x,0]=I[y,x,0]*(1-f)+f*col[0]*2.6;I[y,x,1]=I[y,x,1]*(1-f)+f*col[1]*(1.1+.9*hot);I[y,x,2]=I[y,x,2]*(1-f)+f*col[2]*(.35+.75*hot*hot)
            else:
                for c in range(3):I[y,x,c]+=q*col[c]
@njit(fastmath=True,cache=True)
def blit(I,S,M,alpha,gain):
    """a flat picture (light times cover) turned and scaled on the film picture; M: film pixel -> picture pixel (2x3)"""
    H,W=I.shape[:2];sh,sw=S.shape[:2];de=M[0,0]*M[1,1]-M[0,1]*M[1,0];x0=1e9;x1=-1e9;y0=1e9;y1=-1e9
    for k in range(4):
        a=(sw if k&1 else 0)-M[0,2];b=(sh if k&2 else 0)-M[1,2];X=(a*M[1,1]-b*M[0,1])/de;Y=(b*M[0,0]-a*M[1,0])/de;x0=min(x0,X);x1=max(x1,X);y0=min(y0,Y);y1=max(y1,Y)
    for y in range(max(0,int(y0)),min(H,int(y1)+2)):
        for x in range(max(0,int(x0)),min(W,int(x1)+2)):
            X=M[0,0]*(x+.5)+M[0,1]*(y+.5)+M[0,2]-.5;Y=M[1,0]*(x+.5)+M[1,1]*(y+.5)+M[1,2]-.5
            if X<-.5 or Y<-.5 or X>sw-.5 or Y>sh-.5:continue
            X=min(max(X,0.),sw-1.001);Y=min(max(Y,0.),sh-1.001);i=int(X);j=int(Y);fx=X-i;fy=Y-j;k0=(1-fx)*(1-fy);k1=fx*(1-fy);k2=(1-fx)*fy;k3=fx*fy;a=(k0*S[j,i,3]+k1*S[j,i+1,3]+k2*S[j+1,i,3]+k3*S[j+1,i+1,3])*alpha
            if a<=0 and gain==0:continue
            for c in range(3):I[y,x,c]=I[y,x,c]*(1-a)+(k0*S[j,i,c]+k1*S[j,i+1,c]+k2*S[j+1,i,c]+k3*S[j+1,i+1,c])*alpha*gain
@njit(fastmath=True,cache=True)
def finish(I,out,vig,seed,fade,flash):
    """light -> picture: soft shoulder, vignette, a breath of grain against bands"""
    H,W=I.shape[:2];np.random.seed(seed)
    for y in range(H):
        b=(y+.5)/H*2-1
        for x in range(W):
            a=(x+.5)/W*2-1;k=(1-vig*max(0.,(a*a*.55+b*b*.75)-.35))*fade;g=(np.random.random()+np.random.random()-1.)*.55
            for c in range(3):
                v=max(0.,I[y,x,c])*k+flash
                if v>.78:v=.78+.22*(1-math.exp(-(v-.78)/.22*.85))
                v=12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055
                out[y,x,c]=int(min(255.,max(0.,v*255+.5+g)))
