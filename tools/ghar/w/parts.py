# pieces that several people share: skin colours, eyes, brows, moustache, turban, jewellery, garments
import numpy as np,mh
from rig import *
from dress import *
V0=mh.V0
def tmask(*names,p=1.):
    m=np.zeros(len(V0))
    for n in names:m=np.maximum(m,np.linalg.norm(mh.T[mh.TN[n]],axis=1))
    m=m/m.max();return m**p
LIPU=tmask('mouth/mouth-upperlip-volume-inflate',p=.55);LIPL=tmask('mouth/mouth-lowerlip-volume-inflate',p=.55)
CHEEK=np.maximum(tmask('cheek/l-cheek-volume-inflate'),tmask('cheek/r-cheek-volume-inflate'));NOSE=tmask('nose/nose-volume-point')
_l=np.concatenate([V0[mh.verts(g)] for g in('helper-l-eyelashes-1','helper-l-eyelashes-2','helper-r-eyelashes-1','helper-r-eyelashes-2')])
from scipy.spatial import cKDTree as KD
LID=KD(_l).query(V0)[0];LIDU=KD(np.concatenate([V0[mh.verts('helper-l-eyelashes-2')],V0[mh.verts('helper-r-eyelashes-2')]])).query(V0)[0]
def lin(h):
    h=h.lstrip('#') if isinstance(h,str) else h;c=np.array([int(h[i:i+2],16)/255 for i in(0,2,4)] if isinstance(h,str) else h);return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def mix(a,b,t): t=np.clip(t,0,1)[:,None];return a*(1-t)+b*t
def skincol(base,lip=None,lipa=.8,blush='#d9603f',blusha=.25,kajal=0.,beard=0.,shade='#6b3524',age=0.,beardc='#4a3a36'):
    v=V0;c=np.tile(lin(base),(len(v),1)).astype(float)
    c=mix(c,lin(blush),CHEEK*blusha+NOSE*blusha*.8)
    ear=(np.abs(v[:,0])>.78)&(v[:,1]>6.7)&(v[:,1]<7.7)&(v[:,2]<.75);c=mix(c,lin(blush),ear*blusha*.7)
    # soft shade round the eyes and under the cheek bones
    for sx in(1,-1):
        e=np.array([.31*sx,7.28,1.3]);d=np.linalg.norm((v-e)*[1,1.3,.8],axis=1);c=mix(c,lin(shade),fall(d,.30)*(.11*smooth(.02,.10,v[:,1]-7.3))*(1+age))
    if beard:
        low=smooth(7.02,6.75,v[:,1])*smooth(.35,.8,v[:,2])*(1-np.maximum(LIPU,LIPL)*.8);ph=smooth(.5,.2,np.abs(v[:,0]))*smooth(6.75,6.85,v[:,1])*smooth(7.05,6.95,v[:,1])*smooth(1.,1.3,v[:,2]);c=mix(c,lin(beardc),np.maximum(low*smooth(6.0,6.3,v[:,1]),ph)*beard)
    if lip:c=mix(c,lin(lip),smooth(.28,.62,np.maximum(LIPU,LIPL))*lipa)
    if kajal:c=mix(c,lin('#1a0f0d'),smooth(.036,.010,LID)*(v[:,2]>1.)*kajal)
    return c
def eyeball(d,side,iris=('#8a5226','#2a1408'),gaze=(0,0),size=33.,white='#f7f1ea',nu=120,nv=76):
    g='helper-l-eye' if side>0 else 'helper-r-eye';q=d.V[mh.verts(g)];lo,hi=q.min(0),q.max(0);c=(lo+hi)/2;rr=(hi-lo)/2*1.005
    a=np.linspace(0,2*np.pi,nu,endpoint=False);b=np.linspace(0,np.pi,nv);D=np.array([[np.sin(q)*np.cos(p),np.sin(q)*np.sin(p),np.cos(q)] for q in b for p in a]);f=grid(nu,nv)
    return c,rr,D,f
def eyecol(D,gaze,iris=('#8a5226','#2a1408'),size=33.,white='#f7f1ea',asp=1.):
    D=nrm(D*[asp,1,1])
    gx,gy=np.radians(gaze[0]),np.radians(gaze[1]);g=np.array([np.sin(gx)*np.cos(gy),np.sin(gy),np.cos(gx)*np.cos(gy)]);an=np.degrees(np.arccos(np.clip(D@g,-1,1)))
    c=np.tile(lin(white),(len(D),1)).astype(float);c=mix(c,lin('#e2b7a5'),smooth(48,85,an)*.6)
    i0,i1=lin(iris[0]),lin(iris[1]);t=an/size;ic=mix(np.tile(i0,(len(D),1)),i1,smooth(.45,1.,t));low=np.clip(-(D@np.array([0,1,0])-g[1])*2.2,0,1);ic=mix(ic,i0*1.7,low*smooth(.95,.6,t)*.7)
    c=mix(c,ic,smooth(size+1.2,size-1.2,an));c=mix(c,lin('#1b0c06'),smooth(size+1.5,size-.5,an)*smooth(size-7,size-2,an)*.85);c=mix(c,lin('#080404'),smooth(size*.46+1.2,size*.46-1.2,an))
    for (ax,ay),r in(((-12,14),7.2),((11,-11),3.6)):
        x,y=np.radians(gaze[0]*.85+ax*size/33),np.radians(gaze[1]*.85+ay*size/33);h=np.array([np.sin(x)*np.cos(y),np.sin(y),np.cos(x)*np.cos(y)]);c=mix(c,np.array([1.25,1.22,1.18]),smooth(r+1.4,r-1.4,np.degrees(np.arccos(np.clip(D@h,-1,1))))*(1 if r>5 else .75))
    return c
def on_skin(d,x,y,z0=4.):
    """front-most skin point above (x,y): rays along -z against the head triangles"""
    if not hasattr(d,'_tri'):
        f=mh.faces('body');f=f[wH[f].min(1)>.5];t=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]);d._tri=d.V[t]
    T=d._tri;x=np.atleast_1d(x);y=np.atleast_1d(y);o=np.full(len(x),np.nan)
    a,b,c=T[:,0],T[:,1],T[:,2];de=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]);de=np.where(np.abs(de)<1e-9,1e-9,de)
    for k,(p,q) in enumerate(zip(x,y)):
        l1=((b[:,1]-c[:,1])*(p-c[:,0])+(c[:,0]-b[:,0])*(q-c[:,1]))/de;l2=((c[:,1]-a[:,1])*(p-c[:,0])+(a[:,0]-c[:,0])*(q-c[:,1]))/de;l3=1-l1-l2;m=(l1>=-1e-6)&(l2>=-1e-6)&(l3>=-1e-6)
        if m.any():o[k]=(l1*a[:,2]+l2*b[:,2]+l3*c[:,2])[m].max()
    return o
def bez(p,n):
    p=np.asarray(p,float);t=np.linspace(0,1,n)[:,None];q=[p]
    from math import comb
    m=len(p)-1;return sum(comb(m,k)*(1-t)**(m-k)*t**k*p[k] for k in range(m+1))
def brows(d,mat,n=150,h=(.30,.40,.24),w=(.30,.95),x0=None,thick=.075,r=.012,L=.20,seed=1,taper=.75,lift=0.):
    """hair strokes along each brow. h: height over the eye centre at the inner end, the arch and the outer end (dm); w: from/to beside the nose, in eye distances"""
    R=np.random.default_rng(seed);out=[]
    for sd,(c,er) in zip((1,-1),d.r.eyes):
        e=abs(c[0]);xa,xb=e*w[0],e*(1+w[1]*.72);pts=bez([[sd*xa,c[1]+h[0]],[sd*(xa*.55+xb*.45),c[1]+2*h[1]-(h[0]+h[2])/2],[sd*xb,c[1]+h[2]]],60);tan=nrm(np.gradient(pts,axis=0))
        for i in range(n):
            t=R.random()**.95;j=int(t*59);th=thick*(.75+.45*np.sin(np.pi*min(1,t*1.15)))*(1-taper*smooth(.55,1,t));off=(R.random()-.5)*2*th;q0=pts[j]+np.array([-tan[j][1],tan[j][0]])*off*sd
            an=np.arctan2(tan[j][1],tan[j][0]*sd)+(.62*(1-t)**2+.10)-(off/max(th,1e-3))*.42;l=L*(.7+.5*R.random())*(1.05-.4*t);q=np.linspace(0,1,6)[:,None];xy=q0+np.array([sd*np.cos(an),np.sin(an)])*l*q+np.array([sd*.10,-.16])*l*q*q*2;out.append(xy)
    out=np.array(out);z=on_skin(d,out[...,0].ravel(),out[...,1].ravel()).reshape(out.shape[:2]);ok=~np.isnan(z).any(1)&(np.abs(np.diff(z,axis=1)).max(1)<.06);out,z=out[ok],z[ok];s=np.concatenate([out,z[...,None]+.016+lift],-1)
    return d.hair('brow',s,np.linspace(1,.15,6)[None]*r*1.7,mat,bind='skin',only='head')
def moustache(d,mats,n=700,w=.44,drop=.16,th=.10,r=.0115,seed=2,share=(.72,.28),up=.0):
    """a short brush moustache: hairs lie down and outward over the lip"""
    R=np.random.default_rng(seed);U=d.V[LIPU>.5];ly=U[:,1].max();N=d.V[NOSE>.5];y0=ly+.085+up;out=[]
    for i in range(n):
        sd=1 if i%2 else -1;t=R.random()**.92;x=sd*(.012+w*t);yc=y0+.02-drop*t**2.1;tk=th*(1-.62*t**2.2)*(.80+.2*min(1,t*6));y=yc+(R.random()-.35)*tk*1.25;a=np.radians(-86+44*t+R.normal()*5);l=(.155+.05*R.random())*(1-.25*t);q=np.linspace(0,1,6)[:,None];out.append(np.array([x,y])+np.array([sd*np.cos(a),np.sin(a)])*l*q+np.array([sd*.05,0])*l*q*q)
    out=np.array(out);z=on_skin(d,out[...,0].ravel(),out[...,1].ravel()).reshape(out.shape[:2]);z=np.where(np.isnan(z),np.nanmedian(z),z);z=np.maximum(z,z[:,:1]-.03);q=np.linspace(0,1,6)
    s=np.concatenate([out,(z+.012+.075*np.sin(np.pi*np.clip(q*.85,0,1))+R.random((len(z),1))*.055)[...,None]],-1);k=R.random(len(s));a=0;P=[]
    for m,(mt,sh) in enumerate(zip(mats,share)):
        g=(k>=a)&(k<a+sh);a+=sh;P.append(d.hair(f'moustache{m}',s[g],np.linspace(1,.2,6)[None]*r*1.7,mt,bind='skin',only='head'))
    return P
def lashes(d,mat,up=True,low=False):
    for g in(['helper-l-eyelashes-2','helper-r-eyelashes-2'] if up else [])+(['helper-l-eyelashes-1','helper-r-eyelashes-1'] if low else []):
        f=mh.faces(g);i=np.unique(f);mp=-np.ones(len(V0),int);mp[i]=np.arange(len(i));p=d.add(g,d.V[i],mp[f],mat,only='head',solid=.012,sub=1);p['src']=i
def turban(d,mat,n=7,out=.20,high=1.62,y0=None,up=.98,tilt=.26,seed=0,us=5.,vs=.8,dip=.16,pw=2.3,back=.0):
    """a wound safa: soft bands that cross at the brow and follow a round dome"""
    ec=d.r.eyes[0][0];y0=ec[1]+up if y0 is None else y0;H=d.hull(y0-.1,d.hd,.3);H=H*1.;H[H>H[18]*1.45]=H[18]*1.45
    rx=(H[18]+H[54])/2+out;zf,zb=H[0],H[36];cz=(zf-zb)/2-.02;rz=(zf+zb)/2+out-.02;R=np.random.default_rng(seed);V=[];F=[];U=[];o=0;m=96;th=np.linspace(0,2*np.pi,m,endpoint=False)
    dome=lambda f:(np.cos(f)**(2/pw),np.sin(f)**(2/pw)*high)   # share of the radius, height
    for i in range(n):
        q=i/(n-1);f=.07+q*1.02;kr,ky=dome(f);k1,y1=dome(min(f+.06,1.5));k2,y2=dome(max(f-.06,.005));sl=(k1-k2)*rx/(y1-y2);bul=.05+.06*np.sin(np.pi*min(1,q+.25))
        ti=tilt*(1 if i%2 else -1)*(1-.55*q)*(.85+.3*R.random());ph=.3*(R.random()-.5)
        cen=np.stack([(rx*kr+bul)*np.sin(th),y0+.10+ky*.93+ti*np.sin(th+ph)*.55-dip*(1-np.cos(th))*(1-q*.7),cz+(rz*kr+bul)*np.cos(th)],1);rad=np.stack([np.sin(th),0*th,np.cos(th)],1)
        upv=nrm(np.array([0,1.,0])+rad*sl);nn=nrm(rad-np.array([0,1.,0])*sl);wv=.285*(1.05-.12*q);tk=.135;nc=20;an=np.linspace(0,2*np.pi,nc,endpoint=False);v=[]
        for a in an:
            fo=1+.05*np.cos(6*a+i*1.7)*np.cos(2*th+i)[:,None];v.append(cen+upv*(np.sin(a)*wv)*fo+nn*(np.cos(a)*tk)*fo)
        v=np.stack(v,1).reshape(-1,3);f_=grid(nc,m+1);f_=np.where(f_>=nc*m,f_-nc*m,f_);V.append(v);F.append(f_+o);o+=len(v);U.append(griduv(nc,m+1,True,vs,us*(.35+.65*kr),v0=i*.37,flip=False)[:,::-1])
    nu,nv=96,26;v=[]
    for j in range(nv):
        f=.12+j/(nv-1)*(np.pi/2-.12);kr,ky=dome(f)
        for i in range(nu):
            a=i/nu*2*np.pi;pl=1+.022*np.cos(9*a+2.4*f)*np.cos(f);v.append([(rx*kr+.03)*pl*np.sin(a),y0+.10+ky*.985+.02*np.cos(5*a)*np.cos(f)-dip*(1-np.cos(a))*(1-min(1,ky/high)),cz+(rz*kr+.03)*pl*np.cos(a)])
    V.append(np.array(v));f=grid(nu,nv);F.append(f+o);U.append(griduv(nu,nv,True,us,1.3,flip=False))
    d.tb=dict(y0=y0,rx=rx,rz=rz,cz=cz,high=high,out=.24);return d.add('safa',np.concatenate(V),np.concatenate(F),mat,uv=np.concatenate(U),only='head',sub=1)
def haircap(d,mat,keep,off=.045,it=3,name='haircap',rough=0.):
    """short hair that lies on the skull: keep(v) picks the region in the basic model"""
    f=mh.faces('body');f=f[wH[f].min(1)>.5];m=keep(mh.V0[f].mean(1));f=f[m];i=np.unique(f);mp=-np.ones(len(mh.V0),int);mp[i]=np.arange(len(i));g=mp[f];v=d.V[i];n=normals(v,g);e=np.concatenate([g[:,[k,(k+1)%4]] for k in range(4)]);es=np.sort(e,1);u,c=np.unique(es,axis=0,return_counts=True);bd=np.unique(u[c==1]);w=np.ones(len(v));w[bd]=0;be=u[c==1]
    for _ in range(9):
        a=np.zeros_like(v);q=np.zeros(len(v));np.add.at(a,be[:,0],v[be[:,1]]);np.add.at(a,be[:,1],v[be[:,0]]);np.add.at(q,be[:,0],1);np.add.at(q,be[:,1],1);v[bd]+=(a[bd]/q[bd][:,None]-v[bd])*.5
    v=relax(v,g,it,.4,fix=bd)+n*(off*(.12+.88*w))[:,None]
    return d.add(name,v,g,mat,only='head',sub=2)
def kalgi(d,gold,pearl,gem,side=-1,s=1.62,ang=.56,h=.30,strands=5,fine=True):
    t=d.tb;a=side*ang;R0=t['out']+.05;c=np.array([(t['rx']+R0)*np.sin(a),t['y0']+t['high']*h,t['cz']+(t['rz']+R0)*np.cos(a)]);out=nrm(np.array([np.sin(a),.10,np.cos(a)]));rt=nrm(np.cross([0,1,0],out));up=np.cross(out,rt);up=nrm(up-rt*.16);P=lambda x,y,z=0:c+(rt*x+up*y+out*(z-.55*(x*x+.5*y*y)))*s
    m=48;q=np.linspace(0,2*np.pi,m,endpoint=False);sh=np.array([(.27*np.sin(w)*(1-.0*np.cos(w)),-.27*np.cos(w)+(.40*max(0,-np.cos(w))**3.2)) for w in q])
    bv=[P(x,y,0) for x,y in sh]+[P(x*.97,y*.97,.055) for x,y in sh]+[P(x*.5,y*.5,.075) for x,y in sh]+[P(0,0,.08)];f=[(i,(i+1)%m,k*m+m+(i+1)%m,k*m+m+i) for k in(0,) for i in range(m)]+[(m+i,m+(i+1)%m,2*m+(i+1)%m,2*m+i) for i in range(m)]+[(2*m+i,2*m+(i+1)%m,3*m,-1) for i in range(m)];d.add('kplate',np.array(bv),np.array(f),gold,only='head')
    B=[];G=[]
    e=np.concatenate([sh,sh[:1]]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(e,axis=0),axis=1))]
    for sc,n,r in((1.0,34,.021),(.80,24,.017)):
        for u in np.linspace(0,L[-1],n,endpoint=False):x,y=np.interp(u,L,e[:,0]),np.interp(u,L,e[:,1]);B.append(ball(P(x*sc,y*sc,.062),r*s,8,6))
    if fine:
        Gd=[];from_=np.array(sh)*.74
        def inside(x,y,P=from_):
            X,Y=P[:,0],P[:,1];X2,Y2=np.roll(X,-1),np.roll(Y,-1);c=((Y>y)!=(Y2>y))&(x<(X2-X)*(y-Y)/np.where(Y2==Y,1e-9,Y2-Y)+X);return c.sum()%2==1
        for a_ in np.arange(-.3,.3,.030):
            for k_,b_ in enumerate(np.arange(-.3,.7,.026)):
                x=a_+(k_%2)*.015
                if inside(x,b_):Gd.append(ball(P(x,b_,.076),.0125*s,7,5))
        d.add('kbeads',*join(Gd),gold,only='head')
    # a pearl flower above, a square of long pearls below, as on the real one
    for i in range(8):
        w=i*np.pi/4;x,y=.062*np.cos(w),.20+.062*np.sin(w);v,g=ball((0,0,0),1.,10,7,(1,1,1));ax=np.cos(w)*rt+np.sin(w)*up;bx=np.cross(out,ax);v=P(x,y,.095)+(v[:,:1]*ax*.036+v[:,1:2]*bx*.019+v[:,2:]*out*.015)*s;B.append((v,g))
    G.append(ball(P(0,.20,.10),.024*s,12,8))
    for i in range(9):
        x,y=(i%3-1)*.095,-.06+(i//3-1)*.095;w=.785 if i%2 else -.785;ax=np.cos(w)*rt+np.sin(w)*up;bx=np.cross(out,ax);v,g=ball((0,0,0),1.,10,7);v=P(x,y,.092)+(v[:,:1]*ax*.044+v[:,1:2]*bx*.021+v[:,2:]*out*.016)*s;B.append((v,g))
    for i in range(4):G.append(ball(P((i%2-.5)*.095,-.06+(i//2-.5)*.095,.088),.014*s,8,6))
    for k in range(strands):
        x=(k-(strands-1)/2)*.092;y=-.27+.9*x*x;n=9+(k%2)*2;p0=P(x,y,.05)
        for j in range(n):B.append(ball(p0+np.array([0,-1,0])*(j+1)*.040*s+out*.012*s,.0165*s,8,6))
        v,g=ball(p0+np.array([0,-1,0])*(n+1.6)*.040*s+out*.012*s,.030*s,10,7,(.8,1.35,.8));B.append((v,g))
    tip=P(0,.40,.03);B.append(ball(tip+up*.03*s,.030*s,10,7));d.add('kpearl',*join(B),pearl,only='head');d.add('kgem',*join(G),gem,only='head')
