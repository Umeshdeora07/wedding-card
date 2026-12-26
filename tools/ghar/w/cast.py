# the family and the guests
import numpy as np,mh,bl,parts as pt,tex
from rig import *
from dress import *
from parts import *
HANDI=[IDX[b] for q in('.L','.R') for b in below('wrist'+q)];wHand=(np.isin(WI,HANDI)*WW).sum(1)
FOREI=[IDX[b] for q in('.L','.R') for b in below('lowerarm01'+q)];wFore=(np.isin(WI,FOREI)*WW).sum(1)
T=lambda n:tex.D+n+'.png'
def tris(p):
    f=p['f'];v=p['v'];q=f[f[:,3]>=0] if f.shape[1]==4 else f[:0];t=[v[q[:,[0,1,2]]],v[q[:,[0,2,3]]]] if len(q) else []
    r=f[f[:,3]<0][:,:3] if f.shape[1]==4 else f
    if len(r):t.append(v[r])
    return np.concatenate(t)
def cast(Tr,x,y,back=False,dflt=np.nan):
    x=np.atleast_1d(np.asarray(x,float));y=np.atleast_1d(np.asarray(y,float));o=np.full(len(x),dflt);a,b,c=Tr[:,0],Tr[:,1],Tr[:,2];de=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]);de=np.where(np.abs(de)<1e-9,1e-9,de)
    for k,(p,q) in enumerate(zip(x,y)):
        l1=((b[:,1]-c[:,1])*(p-c[:,0])+(c[:,0]-b[:,0])*(q-c[:,1]))/de;l2=((c[:,1]-a[:,1])*(p-c[:,0])+(a[:,0]-c[:,0])*(q-c[:,1]))/de;l3=1-l1-l2;m=(l1>=-1e-6)&(l2>=-1e-6)&(l3>=-1e-6)
        if m.any():
            z=(l1*a[:,2]+l2*b[:,2]+l3*c[:,2])[m];o[k]=z.min() if back else z.max()
    return o
def loft(d,name,ys,off,mat,verts=None,n=72,drop=False,uvs=(1,1),front=None,sub=1,sm=2.,pleat=None,**k):
    """a clean garment tube round the trunk; off(y): how loose; pleat(an,t): extra ripple"""
    verts=d.tor if verts is None else verts;H=d.sections(ys,verts,.22,n,sm,drop);H=np.apply_along_axis(lambda q:np.convolve(np.pad(q,2,'edge'),[.1,.2,.4,.2,.1],'valid'),0,H) if len(ys)>5 else H
    o=np.array([off(y) for y in ys]);H=H+o[:,None];an=np.linspace(0,2*np.pi,n,endpoint=False)
    if pleat is not None:H=H+np.array([pleat(an,j/(len(ys)-1)) for j in range(len(ys))])
    X=d.outline(H);v=np.stack([X[...,0],np.repeat(np.array(ys)[:,None],n,1),X[...,1]],-1).reshape(-1,3);f=grid(n,len(ys))[:,::-1];uv=griduv(n,len(ys),True,*uvs).reshape(-1,4,2)[:,::-1].reshape(-1,2)
    p=d.add(name,v,f,mat,uv=uv,sub=sub,**k);p['H']=H;p['ys']=ys;return p
def strap(d,name,x0,width,ends,mat,src,off=.07,n=64,m=19,folds=4.5,amp=.05,uvs=(1,3),flare=.25,pinch=.28,pinchw=.03,sub=1,c=(0,3.),roll=0.,sm=5,at=.5,v0=0.,solid=.035,tuck=0.,**k):
    """a cloth band over one shoulder; ends: heights of the front and the back end; roll: turns the band (degrees) so that it runs diagonally over the chest"""
    Rz=rot([0,0,1],roll) if roll else np.eye(3);V=np.concatenate([p['v'] if isinstance(p,dict) else p for p in src])@Rz.T;an=np.linspace(-np.pi,np.pi,240,endpoint=False);w=np.linspace(-1,1,n);tp=np.exp(-((np.linspace(0,1,n)-at)**2)/pinchw);Wd=width*(1+flare*np.abs(w)**1.5-pinch*tp);X=np.linspace(x0-Wd.max()*.52,x0+Wd.max()*.52,26);Q=[];N=[];last=None
    for xs in X:
        s=V[np.abs(V[:,0]-xs)<.30]
        if len(s)<12:Q.append(None);N.append(None);continue
        h=((s[:,[2,1]]-c)@np.stack([np.sin(an),np.cos(an)],0)).max(0);h=g1(h,sm,mode='wrap')+off;dh=(np.roll(h,-1)-np.roll(h,1))/(2*2*np.pi/240);z=c[0]+h*np.sin(an)+dh*np.cos(an);y=c[1]+h*np.cos(an)-dh*np.sin(an);top=int(np.argmax(y));pf=np.array([(z[a%240],y[a%240]) for a in range(top,top+120)]);pb=np.array([(z[a%240],y[a%240]) for a in range(top,top-120,-1)])
        cut=lambda P,e:P[:max(3,np.argmax(P[:,1]<e) if (P[:,1]<e).any() else len(P))]
        pf,pb=cut(pf,ends[0]),cut(pb,ends[1])
        if pf[-1,1]>ends[0]:pf=np.concatenate([pf,[[pf[-1,0],ends[0]]]])
        if pb[-1,1]>ends[1]:pb=np.concatenate([pb,[[pb[-1,0],ends[1]]]])
        # half of the samples in front, half behind, so that the shoulder line keeps its place
        def res(P,k):L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,L[-1],k);return np.stack([np.interp(t,L,P[:,0]),np.interp(t,L,P[:,1])],1)
        k1=int(round(n*at));P=np.concatenate([res(pf,k1+1)[::-1],res(pb,n-k1)[1:]]);nn=np.gradient(P,axis=0);nn=nrm(np.stack([nn[:,1],-nn[:,0]],1));nn*=np.sign((nn*(P-c)).sum(1)).mean();Q.append(P);N.append(nn)
    ok=[i for i,q in enumerate(Q) if q is not None]
    for i in range(len(Q)):
        if Q[i] is None:b=min(ok,key=lambda o:abs(o-i));Q[i],N[i]=Q[b],N[b]
    Q,N=np.array(Q),np.array(N);rows=[]
    for j in range(m):
        q=j/(m-1)-.5;xx=x0+q*Wd;t=np.clip((xx-X[0])/(X[1]-X[0]),0,len(X)-1.001);a=t.astype(int);f=(t-a)[:,None];i=np.arange(n);P=Q[a,i]*(1-f)+Q[a+1,i]*f;nn=N[a,i]*(1-f)+N[a+1,i]*f;fo=amp*np.cos(2*np.pi*folds*q+1.5*np.sin(3*w)+j*.0)*(1-.2*tp)*(1+.8*pinch*tp);P=P+nn*(fo-tuck*smooth(.20,.02,np.linspace(0,1,n)))[:,None];rows.append(np.stack([xx,P[:,1],P[:,0]],1))
    v=(np.stack(rows,1).reshape(-1,3))@Rz;f=grid(m,n,False);uv=griduv(m,n,False,*uvs);uv[:,1]+=v0;return d.add(name,v,f,mat,uv=uv,sub=sub,solid=solid,**k)
def choker(d,y,mats,r=.05,n=44,name='choker',off=.05,dip=.18,rows=1,gap=.10,open_=0.):
    for k in range(rows):
        H=d.hull(y-k*gap,d.neck,.2,72,3.);an=np.linspace(0,2*np.pi,n,endpoint=False);h=np.interp(an,np.linspace(0,2*np.pi,72,endpoint=False),H)+off+.03*k;P=np.stack([h*np.sin(an),y-k*gap-dip*(1+np.cos(an))/2,h*np.cos(an)],1);G={}
        for i,c in enumerate(P):G.setdefault((i+k)%len(mats),[]).append(ball(c,r*(1 if isinstance(r,float) else 1),9,7))
        for i,g in G.items():d.add(f'{name}{k}{i}',*join(g),mats[i],only=lambda v,W:_mixw(v,W,{'neck01':.5,'spine01':.5}))
def buttons(d,x,ys,Tr,mat,r=.075,name='btn',z=.02):
    B=[]
    for y in ys:
        zz=cast(Tr,[x],[y])[0]
        if not np.isnan(zz):B.append(ball([x,y,zz+z],r,14,8,(1,1,.55)))
    return d.add(name,*join(B),mat,noarm=True)
def collar(d,mat,h=.5,off=.10,y=None,gap=.16,tilt=.30,verts=None,th=.05,lean=.02):
    """stand collar, open a little at the front"""
    y=d.y('neck01')-.42 if y is None else y;H=d.hull(y+.25,d.neck,.2,72,3.);H=np.minimum(H,1.12)+off;n=60;an=np.linspace(gap,2*np.pi-gap,n);hh=np.interp(an,np.linspace(0,2*np.pi,72,endpoint=False),H);v=[]
    for k,(q,o) in enumerate(((0,0.05),(.35,0),(.75,lean),(1,lean*1.5))):
        for a,r in zip(an,hh):v.append([(r+o)*np.sin(a),y+tilt*(1-np.cos(a))*.5+h*q*(.8+.2*(1-np.cos(a))*.5),(r+o)*np.cos(a)])
    return d.add('collar',np.array(v),grid(n,4,False),mat,sub=2,solid=th,only=lambda v,W:_mixw(v,W,{'neck01':.55,'spine01':.45}))
def _mixw(v,W,m):
    W=np.zeros_like(W)
    for k,a in m.items():W[:,IDX[k]]=a
    return W
def chain(d,Tr,mat,w,y0,y1,r=.045,name='chain',n=110,off=.05,beads=0,sharp=1.,top=.8,links=46):
    """a chain round the neck: from the collar (y0) to its lowest point (y1); w: half width"""
    t=np.linspace(-1,1,n);u=np.abs(t);y=y0+(y1-y0)*(1-u**(2.0*sharp));x=np.sign(t)*w*np.sin(np.minimum(u*1.25,1)*np.pi/2)*(1-(1-top)*smooth(.62,1,u))
    z=cast(Tr,x,y);ok=~np.isnan(z);z=np.interp(t,t[ok],z[ok]) if ok.any() else np.full(n,1.);z=g1(z,2)+off;P=np.stack([x,y,z],1)
    if beads:
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];q=np.linspace(0,L[-1],beads);Q=np.stack([np.interp(q,L,P[:,i]) for i in range(3)],1);return d.add(name,*join([ball(c,r,10,7) for c in Q]),mat,noarm=True)
    s=np.linspace(0,1,n);v,f,uv=tube(P,r*(1+.22*np.cos(s*2*np.pi*links)),8);return d.add(name,v,f,mat,noarm=True)
def shoes(d,mat,trim,curl=.30,ln=.55,off=.10,name='shoe'):
    f=mh.faces('body');y=mh.V0[f].mean(1)[:,1];f=f[y<-7.62];i=np.unique(f);mp=-np.ones(len(mh.V0),int);mp[i]=np.arange(len(i));g=mp[f];v=relax(d.V[i],g,14,.6);n=normals(v,g);v=v+n*off
    for sd in(1,-1):
        m=v[:,0]*sd>0;z=v[m,2];k=smooth(z.max()-.9,z.max(),z);a=v[m];cx=a[k>.5,0].mean();a[:,0]=cx+(a[:,0]-cx)*(1-.72*k);a[:,2]+=k**2*ln;a[:,1]+=k**3*curl;v[m]=a
    lo=v[:,1].min();v[:,1]=np.maximum(v[:,1],lo+.02);p=d.add(name,v,g,mat,sub=1,smooth=True);p['wi'],p['ww']=WI[i],WW[i];return p
def eyeglow(nt,b):
    n=[x for x in nt.nodes if x.type=='VERTEX_COLOR'][0];nt.links.new(n.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.22
def cuff(d,mat,name='cuff',off=.10,at=(.80,.97),n=40,th=.05,sub=1,flare=0.,shut=0):
    """a clean band round each wrist"""
    V=[];F=[];o=0;W=[]
    for sd in(1,-1):
        q='.L' if sd>0 else '.R';a=d.r.J['lowerarm01'+q];b=d.r.J['wrist'+q];x=nrm(b-a);fr=frame(x,[0,1,0]);bd=mh.verts('body');v=d.V[bd];v=v[(wFore[bd]>.5)&(v[:,0]*sd>0)];rel=(v-a)@fr;ln=np.linalg.norm(b-a);an=np.linspace(0,2*np.pi,n,endpoint=False);dirs=np.stack([np.cos(an),np.sin(an)],0);rows=[]
        for j,t in enumerate(np.linspace(at[0],at[1],4)):
            s_=rel[np.abs(rel[:,0]-t*ln)<.22*ln*.6];h=g1((s_[:,1:]@dirs).max(0),2,mode='wrap')+off+flare*j/3;dh=(np.roll(h,-1)-np.roll(h,1))/(4*np.pi/n);y=h*np.cos(an)-dh*np.sin(an);z=h*np.sin(an)+dh*np.cos(an);rows.append(a+np.stack([np.full(n,t*ln),y,z],1)@fr.T)
            if shut and j==0:      # the end towards the elbow sinks into the sleeve, so that nobody looks into the gap
                g=[np.stack([np.full(n,(t-.012-.05*q)*ln),y*(1-q),z*(1-q)],1) for q in(.55,.25,.06)];rows=[a+x@fr.T for x in g]+rows
        v=np.concatenate(rows);V.append(v);F.append(grid(n,len(rows))+o);o+=len(v);W+=[IDX['lowerarm02'+q]]*len(v)
    p=d.add(name,np.concatenate(V),np.concatenate(F),mat,sub=sub,solid=th);p['wi']=np.array(W)[:,None];p['ww']=np.ones((len(W),1));return p
def mats():
    M={}
    M['skin']=lambda n='skin',s=.16:bl.mat(n,rough=.5,sss=s,sssc=.03,vcol='Col',spec=.35)
    M['eye']=bl.mat('eye',rough=.10,vcol='Col',coat=.6,spec=.4,extra=eyeglow)
    M['gold']=bl.mat('gold','#f2b53c',rough=.24,metal=1);M['gold2']=bl.mat('gold2','#dcb469',rough=.30,metal=1);M['oldgold']=bl.mat('oldgold','#d99a35',rough=.35,metal=1)
    M['silver']=bl.mat('silver','#cfd2d8',rough=.28,metal=1);M['pearl']=bl.mat('pearl','#fff6ea',rough=.18,coat=.6,sheen=.3)
    M['ruby']=bl.mat('ruby','#c3092f',rough=.08,coat=1);M['green']=bl.mat('green','#118a4e',rough=.08,coat=1)
    M['black']=bl.mat('blackbead','#15100f',rough=.2,coat=.6);M['ivory']=bl.mat('ivory','#fff8ec',rough=.25,coat=.5)
    M['cream']=bl.mat('cream','#f6ecd6',rough=.85,sheen=.3);M['white']=bl.mat('whitecloth','#fbf8f2',rough=.85,sheen=.3)
    return M
def cloth(name,tx=None,color='#888888',rough=.8,sheen=.35,**k): return bl.mat('c_'+name,color,rough=rough,sheen=sheen,tex=T(tx) if tx else None,**k)
def hairmat(name,color,rough=.38): return bl.mat('h_'+name,color,rough=rough,spec=.6)
def keep_head_hands(extra=None,neck=5.35):
    def k(c,f):
        m=((c[:,1]>neck)&(np.abs(c[:,0])<1.25)&(wA[f].max(1)<.05))|(wHand[f].mean(1)>.02)
        return m if extra is None else m|extra(c,f)
    return k
FACE={'eyes/*-eye-height2-max':.25,'eyes/*-eye-height1-max':.75,'eyes/*-eye-height3-max':.55}
HAND={'armslegs/*-hand-fingers-distance-decr':.5,'armslegs/*-hand-fingers-diameter-incr':.35}
def father(M):
    w=mh.macro('male',.52,dict(caucasian=.76,african=.06,asian=.18),.36,.30,0);w.update({**FACE,**HAND,'cheek/*-cheek-volume-deflate':.18,'cheek/*-cheek-bones-out':.35,'nose/nose-scale-vert-incr':.2,'nose/nose-width2-max':.2,'chin/chin-width-min':.25,'head/head-invertedtriangular':.30,'armslegs/*-upperarm-shoulder-muscle-decr':.9,'armslegs/*-upperarm-scale-horiz-decr':.7,'armslegs/*-upperarm-scale-depth-decr':.6,'armslegs/*-lowerarm-scale-horiz-decr':.3,'armslegs/*-lowerarm-scale-depth-decr':.3,'measure/measure-shoulder-decrease':.6,'eyes/*-eye-corner1-up':.9,'expression/units/caucasian/mouth-corner-puller':1.3,'mouth/mouth-scale-horiz-incr':.45,'mouth/mouth-trans-down':.30,'mouth/mouth-lowerlip-volume-inflate':.3,'cheek/*-cheek-trans-vert-up':.4,'expression/units/caucasian/eye-*-slit':.12})
    r=Rig(w,eye=(1.74,1.70),head=1.62,headx=1.0,eyey=.0,eyein=-.048);d=Dress(r)
    navy=cloth('navy','navy',rough=.6,sheen=.5);pink=cloth('stole','stole_pink',rough=.8);red=cloth('safa','safa_red',rough=.75)
    j=d.tight('jacket',lambda c:(c[:,1]>2.6)&(np.abs(c[:,0])<4.62),lambda v:np.where(np.abs(v[:,0])>1.75,.10,.02+.08*smooth(3.2,5.0,v[:,1])),navy,it=6);ys=np.linspace(4.7,-2.6,26)
    l=loft(d,'coat',ys,lambda y:-.05+.20*smooth(4.75,3.7,y)+.26*smooth(1.2,-2.6,y),navy,noarm=True,uvs=(3,3))
    Tr=np.concatenate([tris(j),tris(l)]);d.Tr=Tr
    cuff(d,navy,off=.115,at=(.66,.90),th=.05);cuff(d,M['white'],'shirtcuff',off=.07,at=(.84,.97),th=.03)
    collar(d,navy,h=.46,off=.07,lean=-.01,gap=.10);collar(d,M['white'],h=.50,off=.03,lean=-.01,gap=.05,th=.02)
    fy=np.linspace(5.55,-2.5,60);fz=cast(Tr,np.full(60,.0),fy);fz=np.interp(fy,fy[~np.isnan(fz)][::-1],fz[~np.isnan(fz)][::-1]);v=[]
    for x in(-.17,-.15,.15,.17):
        zz=cast(Tr,np.full(60,x),fy);zz=np.where(np.isnan(zz),fz,zz);v.append(np.stack([np.full(60,x),fy,g1(zz,1.5)+(.035 if abs(x)<.16 else -.01)],1))
    d.add('placket',np.stack(v,1).reshape(-1,3),grid(4,60,False),navy,noarm=True,sub=1)
    buttons(d,0,[4.9,4.1,3.3,2.5,1.7,.9],Tr,M['oldgold'],.085,z=.055)
    d.tight('trouser',lambda c:(c[:,1]<-.6)&(c[:,1]>-7.75),lambda v:.08+.10*smooth(-6,-2.5,v[:,1])*smooth(-.4,-2.,v[:,1]),M['cream'],it=5)
    shoes(d,cloth('mojari',color='#7a2331',rough=.5),M['gold'])
    strap(d,'stole',-1.24,1.10,(-.3,-1.2),pink,[j,l],off=.06,folds=3.5,amp=.065,uvs=(1,1),noarm=True)
    chain(d,Tr,M['gold'],.86,6.25,3.72,.058,'chain1');chain(d,Tr,M['gold'],.76,6.25,4.42,.050,'chain2')
    q=[[.78,4.38],[1.14,4.38],[1.12,4.52],[1.04,4.56],[.98,4.66],[.88,4.58],[.80,4.50]];z=cast(Tr,[p[0] for p in q],[p[1] for p in q]);d.add('square',np.array([[a,b,c+.045] for (a,b),c in zip(q,z)]),np.array([[0,1,2,3],[0,3,4,5],[0,5,6,-1]]),M['white'],noarm=True,solid=.03,smooth=False)
    zz=cast(Tr,np.linspace(.70,1.22,8),np.full(8,4.37));v,f,uv=tube(np.stack([np.linspace(.70,1.22,8),np.full(8,4.37),zz+.03],1),.055,8,flat=.5);d.add('welt',v,f,navy,noarm=True)
    turban(d,red,pw=2.05,high=1.80);kalgi(d,M['gold'],M['pearl'],M['ruby'])
    hb=hairmat('beard','#2b2523');gr=hairmat('grey','#a39a92',.5);brows(d,hb,n=620,h=(.43,.58,.50),w=(.30,.84),thick=.074,r=.0080,L=.19);moustache(d,[hb,gr],w=.375,drop=.10,th=.078,up=.05)
    ear=np.linalg.norm(mh.T[mh.TN['ears/l-ear-size-big']].astype(float),axis=1)+np.linalg.norm(mh.T[mh.TN['ears/r-ear-size-big']].astype(float),axis=1)>0;fe=mh.faces('body');fe=fe[wH[fe].min(1)>.5];ee=ear[fe].sum(1)>3
    haircap(d,bl.mat('shorthair','#3b3430',rough=.9,sheen=.4),lambda c:~ee&(((c[:,1]>7.0)&(c[:,2]<.10))|((c[:,1]>7.60)&(c[:,2]<.62))|((c[:,1]>7.20)&(c[:,2]>.40)&(c[:,2]<.60)&(np.abs(c[:,0])>.55))))
    sk=skincol('#c0825a',lip='#a65d4c',lipa=.65,blush='#d2543a',blusha=.20,beard=.10,age=.0)
    return dict(d=d,skin=sk,iris=('#7a4a24','#26120a'),keep=keep_head_hands(),isz=28.5)
