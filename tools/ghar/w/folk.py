# friends and guests, the groom and the bride: friendly made-up faces, clothes of Rajasthan
from women import *
from wear2 import *
from cast import keep_head_hands,FACE,HAND
import cast as CC
ETH=dict(caucasian=.76,african=.05,asian=.19);HEAD=1.46;X='expression/units/caucasian/'
def upper(lo=1.0):return lambda c,f:c[:,1]>lo
_fw=sum((WW*(WI==IDX['lowerarm02'+q])).sum(1) for q in('.L','.R'))
def forearm(c,f):return _fw[f].mean(1)>.45      # skin inside the sleeve, so that no dark hole shows
def mojari(d,mat,trim,curl=.42,long=.62,name='shoe'):
    """the pointed shoe of Rajasthan: one smooth shell round the foot, the tip turned up, a gold edge"""
    b=mh.verts('body');v=d.V[b];b=b[v[:,1]<-7.45];v=d.V[b];lo=v[:,1].min()-.05;out=[];tr=[];n=22;nf=30
    for sd in(1,-1):
        p=v[v[:,0]*sd>0];z0,z1=p[:,2].min()-.10,p[:,2].max()+.04;U=np.linspace(0,1,nf);S=[]
        for u in U:
            z=z0+(z1+long-z0)*u;q=p[np.abs(p[:,2]-min(max(z,z0+.22),z1-.30))<.22];cx=(q[:,0].min()+q[:,0].max())/2;hw=(q[:,0].max()-q[:,0].min())/2+.09;h=min(q[:,1].max(),-7.42)-lo+.10
            tip=(z1+long-z)/(long+.55);k=np.clip(tip,0,1)**.62;hl=np.clip((z-z0)/.35,0,1)**.5;c=.62*np.clip((z-(z1-.35))/(long+.35),0,1)**2;w=hw*k*(.55+.45*hl);hh=h*(.10+.90*k**1.25)*(.70+.30*hl);S.append((cx,z,max(w,.035),max(hh,.07),c*curl/.42))
        g=np.array(S);g[:,0]=g1(g[:,0],1.5);g[:,2]=g1(g[:,2],1.);g[:,3]=g1(g[:,3],1.);a=np.linspace(0,2*np.pi,n,endpoint=False);V=[]
        for cx,z,w,hh,c in g:
            y=np.where(np.sin(a)>0,np.abs(np.sin(a))**.80*hh,-.03*np.abs(np.sin(a))**.4);V.append(np.stack([cx+w*np.sign(np.cos(a))*np.abs(np.cos(a))**.80,lo+.05+c+y,np.full(n,z)],1))
        V=np.concatenate(V);F=grid(n,nf);i=len(V);V=np.concatenate([V,[V[:n].mean(0)-[0,0,.03],V[-n:].mean(0)+[0,.03,.05]]]);cap=[(i,(k+1)%n,k,-1) for k in range(n)]+[(i+1,(nf-1)*n+k,(nf-1)*n+(k+1)%n,-1) for k in range(n)];F=np.concatenate([F,np.array(cap)]);bone='foot.L' if sd>0 else 'foot.R';d.add(name+bone[-1],V,F,mat,only=bone,sub=1)
        L=np.stack([g[:,0]+0,lo+.075+g[:,4],g[:,1]],1);e=[]
        for s2 in(1,-1):q=L.copy();q[:,0]+=s2*(g[:,2]+.012);e.append(q)
        path=np.concatenate([e[0],e[1][::-1]]);t,f,_=tube(path,.026,6);d.add(name+'t'+bone[-1],t,f,trim,only=bone)
def wrap(d,mat,high=1.12,up=.60,face=0.,**k):
    ye=d.r.eyes[0][0][1];e0=ye+up;rim=lambda t:e0+HEAD*(np.interp(np.abs(np.degrees(t-.10)),[0,25,50,75,95,130,180],[.0,-.035,-.15,-.31,-.38,-.50,-.58]));c0=skull(d)[0];hw=np.abs(onskull(d,np.array([[1,.35,0],[-1,.35,0]]))[:,0]).mean()
    D=np.array([[0,s,1.] for s in np.linspace(-.2,1.2,40)]);q=onskull(d,D);zf=q[np.argmin(np.abs(q[:,1]-e0)),2];zb=onskull(d,np.array([[0,.05,-1.]]))[0,2];kw=dict(high=high,n=7,puff=.27,cross=1.65,fineh=.5,wrap=.46);kw.update(k);safa2(d,mat,rim,c=(0,(zf+zb)/2),rx=hw+.17,rz=(zf-zb)/2+.13,**kw);return e0,zf,hw
def tailcloth(d,mat,side=-1,w=1.05,y1=1.4):
    """the long end of the safa, down the back"""
    y0=d.r.eyes[0][0][1]+.75;n,m=30,15;t=np.linspace(0,1,n);y=y0+(y1-y0)*t;x=side*(.55+.45*smooth(0,.5,t));zb=np.interp(y,[1.,3.,4.6,5.6,6.4,7.4,8.4],[-1.15,-1.25,-1.30,-1.10,-1.42,-1.50,-1.25])-.10;V=[]
    for i in range(n):
        s=np.linspace(-.5,.5,m)*w*(.55+.45*smooth(0,.35,t[i]));V.append(np.stack([x[i]+s,np.full(m,y[i]),zb[i]-.07*np.cos(s*11+2*t[i])*smooth(0,.2,t[i])],1))
    d.add('safat',np.concatenate(V),grid(m,n,False),mat,uv=griduv(m,n,False,.5,2.6),sub=1,solid=.03,only=lambda v,W:CC._mixw(v,W,{}) if False else _hang(v,W))
def _hang(v,W):
    k=smooth(5.0,7.2,v[:,1]);W=np.zeros_like(W);W[:,IDX['head']]=k;W[:,IDX['spine01']]=1-k;return W
def sehrastrings(d,M,e0,zf,hw,seed=2,front=1.10,side=2.9,face=True):
    """the groom's sehra: strings of jasmine and roses hanging from the safa, short before the face, long at the sides"""
    R=np.random.default_rng(seed);W=[];G=[];C=[]
    for a in np.radians(np.concatenate([np.linspace(-84,-30,8),np.linspace(-24,24,7),np.linspace(30,84,8)])):
        L=np.interp(abs(np.degrees(a)),[0,30,50,60,84],[front*.34,front*.36,front*.52,side*.80,side]);x=(hw+.36)*np.sin(a);z=(zf+.36)*np.cos(a)*1.0;y=e0+.18-.16*(abs(a)/1.5)**2;n=int(L/.115)
        for i in range(n):
            p=np.array([x*(1+.03*i/n),y-.115*(i+.5),z+.02*np.sin(i*.7)]);last=i>=n-2;(C if last else (W if i%6 else G)).append(ball(p+R.normal(size=3)*.008,.098 if last else (.062 if i%6 else .058),8,6,(1,.86,1)))
    band=[ball([(hw+.33)*np.sin(a),e0+.24-.16*(abs(a)/1.5)**2+dy,(zf+.33)*np.cos(a)],.085,8,6) for a in np.linspace(-1.55,1.55,44) for dy in(0,.13)]
    d.add('sehraw',*join(W),M['jasmine'],only='head');d.add('sehrag',*join(G),M['gold'],only='head');d.add('sehrac',*join(C),M['rosered'],only='head');d.add('sehrab',*join(band),M['marigold'],only='head')
def varmala(d,Tr,M,y1=1.7,seed=4,cols=('rosered','jasmine')):
    """a thick flower garland round the neck"""
    n=66;t=np.linspace(-1,1,n);u=np.abs(t);y0=5.75;y=y0+(y1-y0)*(1-u**2.4);x=np.sign(t)*1.12*np.sin(np.minimum(u*1.35,1)*np.pi/2)*(1-.16*smooth(.70,1,u));z=CC.cast(Tr,x,y);ok=~np.isnan(z);z=np.interp(t,t[ok],z[ok]);z=g1(z,2)+.17;R=np.random.default_rng(seed);A=[];B=[]
    for i in range(n):(B if i%7 in(5,6) else A).append(marigold(np.array([x[i],y[i],z[i]]),.165,R,(0,0,1))[:2] if False else ball([x[i],y[i],z[i]],.175,9,7,(1,1,.8)))
    d.add('malaa',*join(A),M[cols[0]],noarm=True);d.add('malab',*join(B),M[cols[1]],noarm=True)
def extra(M):
    if 'jasmine' in M:return M
    M['jasmine']=bl.mat('jasmine','#fffaf0',rough=.6,sss=.2,sssc=.03);M['rosered']=bl.mat('rosered','#c2132f',rough=.6,sheen=.5);M['marigold']=M.get('marigold') or bl.mat('marig','#f28a0c',rough=.7);M['wood']=bl.mat('drumwood','#8c2f14',rough=.35,coat=.5);M['hide']=bl.mat('hide','#f3e6cc',rough=.7);M['rope']=bl.mat('rope','#fff1d2',rough=.8);return M
def fitvest(k,l):
    """the waistcoat lies on the long shirt everywhere (never under it) and has straight edges"""
    v=k['v'];f=k['f'];E={}
    for q in f:
        q=[i for i in q if i>=0]
        for i,j in zip(q,q[1:]+q[:1]):e=(min(i,j),max(i,j));E[e]=E.get(e,0)+1
    b=np.unique([i for e,c in E.items() if c==1 for i in e]);b=np.array(b)
    fr=b[(v[b,2]>0)&(np.abs(v[b,0])<1.47)&(v[b,1]>.55)&(v[b,1]<5.35)];lowr=b[v[b,1]<1.0]
    v[fr,0]=np.sign(v[fr,0])*(.60+.035*v[fr,1]);v[lowr,1]=.42
    n=len(l['ys']);w=l['v'].reshape(n,-1,3);ys=np.array(l['ys']);A=np.linspace(-np.pi,np.pi,181);R=np.array([np.interp(A,*(lambda a,r:(np.r_[a-2*np.pi,a,a+2*np.pi],np.r_[r,r,r]))(*(lambda a,r:(a[np.argsort(a)],r[np.argsort(a)]))(np.arctan2(q[:,0],q[:,2]),np.hypot(q[:,0],q[:,2])))) for q in w])
    if ys[0]>ys[-1]:ys,R=ys[::-1],R[::-1]
    a=np.arctan2(v[:,0],v[:,2]);r=np.hypot(v[:,0],v[:,2]);i=np.clip((np.interp(v[:,1],ys,np.arange(n))),0,n-1.001);i0=i.astype(int);t=i-i0;c=np.array([np.interp(a[j],A,R[i0[j]]*(1-t[j])+R[i0[j]+1]*t[j]) for j in range(len(v))])
    g=smooth(4.55,4.05,v[:,1]);want=np.maximum(r,c+.085);z=1+(want/np.maximum(r,1e-6)-1)*g;v[:,0]*=z;v[:,2]*=z
def man(M,nm,old=.12,skin='#cf9b76',safa='safa_red',coat=('#fbf6ea',None),low=-2.6,vest=None,stole=None,legs=('#fbf6ea',.12),shoe='#7a2331',beard=.06,mous=.30,face={},smile=1.,kal=False,sehra=0,mala=None,ride=False,tail=True,high=1.12,chains=0,sash=None,dhol=False,uvs=(3,3),wt=.34,F=None,brow=0.,cute=None):
    M=extra(M);w=mh.macro('male',old,ETH,.40,wt,0);w.update({**FACE,**HAND,'armslegs/*-upperarm-shoulder-muscle-decr':.9,'armslegs/*-upperarm-scale-horiz-decr':.7,'armslegs/*-upperarm-scale-depth-decr':.6,'armslegs/*-lowerarm-scale-horiz-decr':.3,'armslegs/*-lowerarm-scale-depth-decr':.3,'measure/measure-shoulder-decrease':.7,'eyes/*-eye-corner1-up':.7,X+'mouth-corner-puller':1.0*smile,'mouth/mouth-scale-horiz-incr':.35,'mouth/mouth-lowerlip-volume-inflate':.25,'cheek/*-cheek-volume-inflate':.12,**face})
    r=F.r if F else Rig(w,**cute) if cute else Rig(w,eye=(1.42,1.40),head=HEAD,headx=1.0,eyein=-.026,neck=.22);d=Dress(r);d.F=F;cl=lambda c,n:cloth(nm+n,c[1],color=c[0],rough=.62,sheen=.4) if c[1] is None else cloth(c[1],c[1],rough=.55,sheen=.45)
    cm=cl(coat,'coat');lg=cloth(nm+'legs',color=legs[0],rough=.8);j=d.tight('jacket',lambda c:(c[:,1]>(.6 if ride else 2.6))&(np.abs(c[:,0])<4.80),lambda v:np.where(np.abs(v[:,0])>1.75,.10,.02+.08*smooth(3.2,5.0,v[:,1])),cm,it=6,uvs=.33 if coat[1] else None);src=[j]
    if ride:l=d.tight('flap',lambda c:(c[:,1]<1.4)&(c[:,1]>-3.1)&(np.abs(c[:,0])<2.6),lambda v:.17+.10*smooth(.4,-2.8,v[:,1]),cm,it=8,uvs=.33 if coat[1] else None)
    else:ys=np.linspace(4.7,low,28);l=CC.loft(d,'coat',ys,lambda y:-.05+.20*smooth(4.75,3.7,y)+.30*smooth(1.2,low,y),cm,noarm=True,uvs=uvs)
    src.append(l);Tr=np.concatenate([tris(j),tris(l)]);d.Tr=Tr
    CC.cuff(d,cm,off=.115,at=(.555,.93),th=.05,flare=.030,shut=1);CC.collar(d,cm,h=.44,off=.06,lean=-.01,gap=.10)
    if vest:
        vm=cloth(nm+'vest',vest[1],color=vest[0],rough=.6,sheen=.5) if vest[1] is None else cloth(vest[1],vest[1],rough=.6,sheen=.5);k=d.tight('vest',lambda c:(c[:,1]>.4)&(np.abs(c[:,0])<1.72)&~((np.abs(c[:,0])<.55+.02*c[:,1])&(c[:,2]>0)),lambda v:.17+.06*smooth(3.2,1.,v[:,1])+.10*smooth(1.35,1.75,np.abs(v[:,0])),vm,it=6);fitvest(k,l);src.append(k);d.Tr=Tr=np.concatenate([Tr,tris(k)])
    d.tight('trouser',lambda c:(c[:,1]<(-.6 if ride else low+.45))&(c[:,1]>-7.75),lambda v:.08+legs[1]*smooth(-6.6,-3.,v[:,1])*smooth(-.4,-2.,v[:,1]),lg,it=5);mojari(d,cloth(nm+'shoe',color=shoe,rough=.45),M['gold'])
    if sash:ring_=[];y=1.15;H=d.hull(y,d.tor,.3,72,3.)+.32;a=np.linspace(0,2*np.pi,72,endpoint=False);V=np.concatenate([np.stack([(H+o)*np.sin(a),np.full(72,y+q)+.03*np.cos(9*a),(H+o)*np.cos(a)],1) for q,o in((-.34,0),(-.17,.07),(0,.03),(.17,.07),(.34,0))]);d.add('sash',V,grid(72,5),cloth(sash,sash,rough=.7) if sash.startswith('safa') else cloth(nm+'sash',color=sash,rough=.7),uv=griduv(72,5,True,5,.4),noarm=True,sub=1)
    if not vest:CC.buttons(d,0,[4.9,4.1,3.3,2.5,1.7,.9],Tr,M['oldgold'],.080,z=.03)
    if stole:st=cloth(stole,stole,rough=.7,sheen=.5) if not stole.startswith('#') else cloth(nm+'stole',color=stole,rough=.7,sheen=.5);CC.strap(d,'stole',-1.24,1.10,(-.3,-1.2),st,src,off=.07,folds=3.5,amp=.065,uvs=(1,1),noarm=True)
    for i in range(chains):CC.chain(d,Tr,M['pearl'],.80+.07*i,6.1,4.3-.55*i,.052,'pearls%d'%i,beads=44+10*i,off=.07)
    if mala:varmala(d,Tr,M,mala)
    e0,zf,hw=wrap(d,cloth(safa,safa,rough=.75),high=high,us=3.3,vs=.58,**(dict(up=F.pos([(0,brow+.34)],0)[0,1]-r.eyes[0][0][1]) if F else dict(up=.90) if cute else {}))
    if tail:tailcloth(d,cloth(safa,safa,rough=.75))
    if kal:brooch(d,M['gold2'],M['pearl'],M['ruby'],a=-.66,y=e0+.46,s=1.50,roll_=.34,long=.5)
    if sehra:sehrastrings(d,M,e0,zf,hw,front=sehra)
    if F:return d
    hb=hairmat('beard2','#231c19')
    if cute:softbrows(d,bl.mat('browm','#2a1b14',rough=.75),h=(.44,.52,.42),w=(.22,.76),r=.070);simplehair(d,bl.mat('hairs','#241710',rough=.55))
    else:brows(d,hb,n=560,h=(.33,.46,.40),w=(.24,.70),thick=.060,r=.0075,L=.16)
    if mous:moustache(d,[hb,hb],w=mous,drop=.08,th=.062,up=.07,share=(.9,.1))
    lashes(d,bl.mat('lash_m','#2a1d18',rough=.7));cap=(lambda c:((c[:,1]>6.95)&(c[:,2]<.12))|((c[:,1]>7.12)&(c[:,2]>.30)&(c[:,2]<.56)&(np.abs(c[:,0])>.50))|((c[:,1]>7.40)&(c[:,2]<.60))|((c[:,1]>7.75)&(c[:,2]<.86))) if cute else (lambda c:((c[:,1]>7.0)&(c[:,2]<.10))|((c[:,1]>7.55)&(c[:,2]<.62)));ear=np.linalg.norm(mh.T[mh.TN['ears/l-ear-size-big']].astype(float),axis=1)+np.linalg.norm(mh.T[mh.TN['ears/r-ear-size-big']].astype(float),axis=1)>0;fe=mh.faces('body');fe=fe[wH[fe].min(1)>.5];ee=ear[fe].sum(1)>3;haircap(d,bl.mat('shorthair2','#2a221f',rough=.9,sheen=.3),lambda c:~ee&cap(c))
    if dhol:drum(d,M)
    if smile>1.2:teeth(d,M)
    return dict(d=d,skin=skincol(skin,lip='#b5665a' if cute else '#a5564a',lipa=.6,blush='#e0604a' if cute else '#d2543a',blusha=.30 if cute else .18,beard=beard,age=0.),iris=('#5e3519','#1c0d06'),keep=keep_head_hands(forearm),isz=30. if cute else 27.5,ex={X+'mouth-open':.18} if smile>1.2 else None)
def drum(d,M):
    """a dhol: barrel drum with red and gold bands, laced with rope; it hangs from the neck on a bright band"""
    n=40;xs=np.linspace(-2.45,2.45,17);R=lambda x:1.42+.42*(1-(x/2.45)**2);a=np.linspace(0,2*np.pi,n,endpoint=False);c=np.array([0,.95,2.95]);body=np.concatenate([np.stack([np.full(n,x),R(x)*np.sin(a),R(x)*np.cos(a)],1) for x in xs]);g=grid(n,len(xs));d.add('dholb',body+c,g,M['wood'],only='spine03',sub=1,smooth=True)
    for s in(1,-1):
        x=s*2.45;v=np.concatenate([[[x+s*.05,0,0]],np.stack([np.full(n,x+s*.05),1.34*np.sin(a),1.34*np.cos(a)],1),np.stack([np.full(n,x),1.44*np.sin(a),1.44*np.cos(a)],1)]);f=np.array([(0,1+(i+1)%n,1+i,-1) if s<0 else (0,1+i,1+(i+1)%n,-1) for i in range(n)]+[(1+i,1+(i+1)%n,1+n+(i+1)%n,1+n+i) for i in range(n)]);d.add('dholh%d'%s,v+c,f,M['hide'],only='spine03');d.add('dholr%d'%s,*ring(c+[x,0,0],1.47,.085,(1,0,0),44,8),M['gold'],only='spine03');d.add('dholq%d'%s,*ring(c+[s*1.55,0,0],R(1.55)+.02,.075,(1,0,0),44,8),M['gold'],only='spine03')
    k=22;P=[]
    for i in range(k):
        t0,t1=2*np.pi*i/k,2*np.pi*(i+.5)/k;q=[np.array([x,(R(x)+.035)*np.sin(t0+(t1-t0)*u),(R(x)+.035)*np.cos(t0+(t1-t0)*u)])+c for x,u in zip(np.linspace(-2.4,2.4,12),np.linspace(0,1,12))];P.append(tube(np.array(q),.028,5)[:2]);q=[np.array([x,(R(x)+.035)*np.sin(t1+(2*np.pi/k/2)*u),(R(x)+.035)*np.cos(t1+(2*np.pi/k/2)*u)])+c for x,u in zip(np.linspace(2.4,-2.4,12),np.linspace(0,1,12))];P.append(tube(np.array(q),.028,5)[:2])
    d.add('dhollace',*join(P),M['rope'],only='spine03')
    # the band over the shoulders
    for s in(1,-1):
        fz=lambda x,y,o:float(np.nan_to_num(CC.cast(d.Tr,np.array([x]),np.array([y]))[0],nan=1.0))+o;pts=spline([[s*1.95,2.25,2.85],[s*1.66,3.5,fz(s*1.55,3.5,.42)],[s*1.40,4.5,fz(s*1.40,4.5,.24)],[s*1.18,5.2,fz(s*1.18,5.2,.20)],[s*1.0,5.72,.30],[s*.72,5.80,-.55],[0,5.62,-1.05]],np.linspace(0,1,30));v,f,uv=tube(pts,.16,8,flat=.35);d.add('dholband%d'%s,v,f,cloth('safa_yel','safa_yel',rough=.7),uv=uv,only='spine03',sub=1)
    # tassels
    T=[]
    for s in(1,-1):
        for i in range(3):T.append(ball(c+[s*2.45,-1.45-.22*i,.15],.13-.02*i,9,7))
    d.add('dholt',*join(T),M['rosered'],only='spine03')
    for s,q in((1,'L'),(-1,'R')):
        L=2.35 if s<0 else 2.15;pt=[[0,0,-.35],[0,0,.6],[0,0,L*.72],[0,.10 if s<0 else 0,L*.92],[0,.34 if s<0 else 0,L]] if s<0 else [[0,0,-.35],[0,0,L]];v,f,uv=tube(spline(pt,np.linspace(0,1,16)) if s<0 else np.linspace(pt[0],pt[1],10),.075 if s<0 else .048,8);p=d.add('stick'+q,v,f,bl.mat('stick','#e8c48a',rough=.5));p['prop']='stick'+q
def lady(M,nm,old=.10,skin='#d9a985',blouse='#d81e5b',skirtx='leh_orange',veil='odhni_teal',veilstyle='sash',hair='bun',flare=3.0,face={},smile=1.35,jewel=1.,bangles=1,red=False,nose=False,bindicol='#a00f2a',lip='#b8344a',btx=None,mal=None,F=None,cute=None):
    M=extra(M);LADY={'armslegs/*-hand-fingers-distance-decr':.5,'armslegs/*-upperarm-scale-horiz-decr':.25,'armslegs/*-upperarm-scale-depth-decr':.25,'measure/measure-shoulder-decrease':.3,'eyes/*-eye-height2-max':.15,'eyes/*-eye-height1-max':.75,'eyes/*-eye-height3-max':.40,'eyes/*-eye-corner1-up':1.0}
    w=mh.macro('female',old,ETH,.33,.38);w.update({**LADY,'nose/nose-scale-vert-incr':.10,'nose/nose-width2-min':.2,'chin/chin-width-min':.25,'head/head-oval':.45,'mouth/mouth-scale-horiz-incr':.25,'mouth/mouth-lowerlip-volume-inflate':.35,'mouth/mouth-upperlip-volume-inflate':.25,X+'mouth-corner-puller':.9 if smile<1.2 else 0.,'cheek/*-cheek-volume-inflate':.12,**face})
    r=F.r if F else Rig(w,**cute) if cute else Rig(w,eye=(1.50,1.50),head=HEAD,headx=1.0,eyein=-.032,neck=.16);d=Dress(r);d.F=F;n1=r.J['neck01'][1];bm=cloth(nm+'blouse',btx,color=blouse,rough=.45,sheen=.5) if btx is None else cloth(btx,btx,rough=.5,sheen=.5);sk=cloth(skirtx,skirtx,rough=.6);od=cloth(veil,veil,rough=.6,sheen=.5)
    b=d.tight('blouse',lambda c:(c[:,1]>2.35)&(np.abs(c[:,0])<2.70)&~((c[:,1]>5.0)&(np.abs(c[:,0])<.92-.15*(5.8-c[:,1]))&(c[:,2]>.12))&~((c[:,1]>5.62)&(np.abs(c[:,0])<1.02)),.075,bm,it=4,uvs=.42 if btx else None);Tr=np.concatenate([tris(b),d.V[np.concatenate([mh.faces('body')[:,[0,1,2]],mh.faces('body')[:,[0,2,3]]])]]);Tr=Tr[Tr[:,:,1].max(1)<n1+.5]
    skirt(d,'ghagra',2.45,-8.12,sk,flare=flare,pleats=28);H=d.hull(2.30,d.tor,.3,72,3.)+.16;a=np.linspace(0,2*np.pi,72,endpoint=False);d.add('belt',np.concatenate([np.stack([(H+o)*np.sin(a),np.full(72,2.34+q),(H+o)*np.cos(a)],1) for q,o in((-.12,0),(0,.05),(.12,0))]),grid(72,3),M['gold'],noarm=True,sub=1)
    for sd in(1,-1):
        if red:armring(d,[M['ruby'],M['ivory'],M['gold'],M['ruby']],sd,'lowerarm01','wrist',np.linspace(.34,.95,20),r=.046,off=.055,name='chura',tilt=.02)
        else:armring(d,[M['ruby'],M['gold'],M['green'],M['gold']],sd,'lowerarm01','wrist',np.linspace(.62,.93,8),r=.038,off=.055,name='bangle',tilt=.05)
        armring(d,[M['gold']],sd,'upperarm01','lowerarm01',[.55,.60],r=.040,off=.03,seg='upperarm01',name='bajuband',tilt=.02)
    choker(d,n1+.10,[M['gold'],M['ruby'],M['gold']] if jewel>1 else [M['gold']],r=.052,n=40,rows=3 if jewel>1 else 1,gap=.10,dip=.42,off=.04);pendants(d,Tr,M['gold'],M['ruby'],.74,n1-.35,n1-1.45,n=9,s=.95*jewel,name='hars',frac=.72)
    if jewel>1:pendants(d,Tr,M['gold'],M['green'],.95,n1-.45,n1-2.5,n=11,s=1.15,name='harl',frac=.72);chain(d,Tr,M['gold'],.95,n1-.42,n1-2.42,.045,'har2',off=.05)
    if F:return d,Tr,n1,od
    hm=bl.hairbsdf('hair_f',.93,.5,.36,.5);scalp(d,bl.mat('scalpf','#120c0a',rough=.7),front=40 if cute else 45);tips=combed(d,hm,n=1900,front=42 if cute else 47,seed=3,r=.018,lift=(.02,.10))
    ye=r.eyes[0][0][1];cp=np.asarray(next(q for q in d.parts if q['name']=='scalp')['v'])
    for sd in(1,-1):          # the tip of the ear must not come through the hair: a little hair over it
        q=np.array([ye+.32,.17]);S=cp[cp[:,0]*sd>.3];k=np.argsort(((S[:,1:]-q)**2).sum(1))[:4];d.add('earhair%d'%sd,*ball([S[k,0].mean(),*q],1.,16,12,(.07,.17,.20)),bl.mat('scalpf','#120c0a',rough=.7),only='head',sub=1)
    if hair=='bun':
        R=np.random.default_rng(5);c=np.array([0,ye-.02,-1.17]);an=np.linspace(0,2*np.pi,26,endpoint=False);d.add('bun',*ball(c,.62,20,14,(1.05,1.,.72)),hm if False else bl.mat('bunhair','#17100d',rough=.45),only='head',sub=1);F=[];G=[]
        for i,q in enumerate(an):(F if i%2 else G).append(ball(c+[.72*np.cos(q),.70*np.sin(q),.02],.135,8,6))
        d.add('gajra',*join(F),M['jasmine'],only='head');d.add('gajra2',*join(G),M['marigold'],only='head')
    if hair=='braid':
        k=22;t=np.linspace(0,1,k);y=ye-.35-5.6*t;z=np.interp(y,[0.,2.4,4.6,5.7,6.6],[-1.55,-1.45,-1.45,-1.25,-1.38])-.10;B=[]
        for i in range(k):
            for s in(1,-1):B.append(ball([s*.11*(1-.4*t[i]),y[i]-(.12 if s>0 else 0),z[i]-.10],.25*(1-.55*t[i]),10,8,(1.0,.80,.82)))
        d.add('braid',*join(B),bl.mat('bunhair','#17100d',rough=.45),only=_braidhang,sub=0);d.add('gajra',*join([ball([.30*np.cos(q),y[0]+.05,z[0]-.08+.22*np.sin(q)],.12,8,6) for q in np.linspace(0,2*np.pi,14)[:-1]]+[ball([.22*np.cos(q),y[9]+.05,z[9]-.10+.20*np.sin(q)],.10,8,6) for q in np.linspace(0,2*np.pi,11)[:-1]]),M['jasmine'],only=_braidhang);d.add('paranda',*join([ball([.02*np.sin(j),y[-1]-.16*j-.1,z[-1]-.10],.16-.012*j,9,7) for j in range(6)]),M['rosered'],only=_braidhang)
    tikka(d,M['gold'],M['pearl'],M['ruby'],y=1.02 if cute else .86,s=1.0);jhumka(d,M['gold'],M['pearl'],s=1.0,gem=M['ruby'])
    if nose:nath(d,M['gold'],M['pearl'],M['ruby'],sd=1,R=.125 if cute else .16)
    bindi(d,bl.mat('bindi_'+nm,bindicol,rough=.3,coat=.4),y=.56 if cute else .44,r=.050 if cute else .044);bh=hairmat('brow_f','#1b1210');softbrows(d,bl.mat('browf','#24160f',rough=.75),h=(.50,.60,.46),w=(.24,.74),r=.044) if cute else brows(d,bh,n=520,h=(.34,.50,.38),w=(.27,.72),thick=.040,r=.0062,L=.15);lashes(d,bl.mat('lash','#0d0806',rough=.6));nails(d,bl.mat('nail_m','#a3122f',rough=.2,coat=.6))
    if smile>1.2:teeth(d,M)
    if veilstyle=='sash':
        nk=lambda q:np.stack([q[:,0],np.where(np.abs(q[:,0])<1.15,np.minimum(q[:,1],5.12),q[:,1]),q[:,2]],1);CC.strap(d,'veil',-1.62,1.35,(-.2,4.7),od,[nk(d.V[d.tor]),nk(b['v'])],off=.085,folds=4.2,amp=.055,uvs=(.42,1.0),flare=.30,pinch=.50,pinchw=.030,roll=35.5,n=70,m=25,c=(0,2.7),at=.80,tuck=.10,noarm=True);CC.strap(d,'veilb',1.24,1.02,(5.05,-1.6),od,[nk(d.V[d.tor]),nk(b['v'])],off=.095,folds=4.2,amp=.055,uvs=(.42,1.0),flare=.55,pinch=.15,n=64,m=25,at=.12,noarm=True)
    if veilstyle=='head':
        F=field(d,off=.12,hair=.16,hoff=.18);T=F['top'];y=lambda q:ye+q;E=[(122,1.2),(116,3.0),(104,4.6),(86,5.6),(74,y(-.55)),(70,y(.15)),(62,y(.75)),(38,y(1.28)),(0,y(1.46)),(-38,y(1.28)),(-62,y(.75)),(-70,y(.15)),(-74,y(-.55)),(-86,5.6),(-104,4.6),(-116,3.0),(-122,1.2)];B=[(178,.2),(178,2.4),(178,4.2),(178,5.4),(178,6.3),(178,7.3),(172,T-1.0),(150,T-.32),(0,T),(-150,T-.32),(-172,T-1.0),(-178,7.3),(-178,6.3),(-178,5.4),(-178,4.2),(-178,2.4),(-178,.2)];drape(d,'odhni',F,E,B,od,weights=odhnihold(d,F),width=5.6)
    if mal:varmala(d,Tr,M,mal)
    return dict(d=d,skin=skincol(skin,lip=lip,lipa=.85,blush='#ee6a6a' if cute else '#de5a5a',blusha=.40 if cute else .26,kajal=.25 if cute else .9,**(dict(shade='#c98a68') if cute else {})),iris=('#5a3218','#1a0c06'),keep=upper(.9),isz=31. if cute else 28.,ex={X+'mouth-corner-puller':1.0,X+'mouth-upward-retraction':.55,X+'mouth-open':.15} if smile>1.2 else None)
def _braidhang(v,W):
    k=smooth(4.9,6.4,v[:,1]);W=np.zeros_like(W);W[:,IDX['head']]=k;W[:,IDX['spine01']]=(1-k)*smooth(1.8,3.6,v[:,1]);W[:,IDX['spine04']]=(1-k)*(1-smooth(1.8,3.6,v[:,1]));return W
def simplehair(d,mat):
    """short dark hair as clean shapes: a pointed sideburn before each ear, the back of the head below the safa"""
    V=[];n,m=16,9
    P=lambda az,el,o:onskull(d,[np.cos(np.radians(el))*np.sin(np.radians(az)),np.sin(np.radians(el)),np.cos(np.radians(el))*np.cos(np.radians(az))],o)
    for sd in(1,-1):
        g=[]
        for i,t in enumerate(np.linspace(0,1,n)):
            el=36-46*t;mid=70+5*t;hw=17*(1-.80*t**1.3)
            for q in np.linspace(-1,1,m):g.append(P(sd*(mid+hw*q),el,.035*(1-q**4*.8)*(1-.7*t**6)+.004))
        f=grid(m,n,False);V.append((np.array(g),f if sd<0 else f[:,::-1]))
    k=40;g=[]
    for i,t in enumerate(np.linspace(0,1,12)):
        for az in np.linspace(98,262,k):g.append(P(az,34-(50+8*np.cos(np.radians(az-180)))*t,.05*(1-.8*t**8)+.004))
    V.append((np.array(g),grid(k,12,False)[:,::-1]));d.add('simplehair',*join(V),mat,only='head',sub=1,solid=.02)
def softbrows(d,mat,h=(.42,.58,.46),w=(.22,.74),r=.05,name='sbrow'):
    """a brow as one clean, soft stroke"""
    V=[];
    for sd,(c,er) in zip((1,-1),d.r.eyes):
        e=abs(c[0]);xa,xb=e*w[0]+.10,e*(1+w[1]*.72);p=bez([[sd*xa,c[1]+h[0]],[sd*(xa*.55+xb*.45),c[1]+2*h[1]-(h[0]+h[2])/2],[sd*xb,c[1]+h[2]]],30);z=on_skin(d,p[:,0],p[:,1]);z=np.interp(np.arange(30),np.where(~np.isnan(z))[0],z[~np.isnan(z)]);z=g1(z,2)+.012;t=np.linspace(0,1,30);k=np.sqrt(np.clip(np.sin(np.pi*np.clip(t*.90+.07,0,1)),.02,1))*(1-.55*smooth(.45,1,t));q=np.stack([p[:,0],p[:,1],z],1);tan=nrm(np.gradient(q,axis=0));n=nrm(np.cross(tan,[0,0,1.]));a=np.linspace(0,2*np.pi,12,endpoint=False);v=(q[:,None]+(np.cos(a)[None,:,None]*n[:,None]*r+np.sin(a)[None,:,None]*np.array([0,0,1.])*r*.42)*k[:,None,None]).reshape(-1,3);V.append((v,grid(12,30)))
    return d.add(name,*join(V),mat,bind='skin',only='head',sub=1)
CUTE={'nose/nose-scale-horiz-decr':.7,'nose/nose-scale-vert-decr':.55,'nose/nose-scale-depth-decr':.45,'nose/nose-width1-min':.5,'nose/nose-width2-min':.7,'nose/nose-width3-min':.6,'nose/nose-flaring-decr':.7,'nose/nose-hump-lesshump':.6,'nose/nose-point-up':.35,'nose/nose-nostril-width-min':.6,'mouth/mouth-upperlip-volume-deflate':.55,'mouth/mouth-lowerlip-volume-deflate':.35,'mouth/mouth-lowerlip-volume-inflate':0.,'mouth/mouth-upperlip-volume-inflate':0.,'mouth/mouth-upperlip-height-min':.45,'mouth/mouth-lowerlip-height-min':.25,'mouth/mouth-scale-horiz-incr':.30,'head/head-round':.45,'cheek/*-cheek-volume-inflate':.50,'cheek/*-cheek-bones-in':.4,'chin/chin-height-min':.35,'chin/chin-cleft-in':0.,'eyes/*-eye-size-big':.4,'eyes/*-eye-height1-max':.7,'eyes/*-eye-height2-max':.6,'eyes/*-eye-height3-max':.6,'eyes/*-eye-corner1-up':.8}
# ---- the cast ----
def groom(M):return man(M,'groom',old=.06,skin='#d9a884',safa='safa_red',coat=('#fff',  'sherwani'),low=-3.4,stole='bandhani_red',legs=('#c22f3f',.03),shoe='#d9a94a',beard=.10,mous=.27,kal=True,chains=3,smile=1.,face={'head/head-oval':.3,'chin/chin-width-max':.1})
def groomr(M):return man(M,'groomr',old=.06,skin='#d9a884',safa='safa_red',coat=('#fff','sherwani'),stole=None,legs=('#c22f3f',.03),shoe='#d9a94a',beard=.10,mous=.27,kal=True,chains=2,smile=1.,ride=True,sehra=1.,mala=2.0,sash='safa_red',face={'head/head-oval':.3,'chin/chin-width-max':.1})
def bride(M):return lady(M,'bride',old=.04,skin='#e3b795',blouse='#a80f2a',btx='bandhani_red',skirtx='leh_red',veil='odhni_red',veilstyle='head',hair='none',flare=3.2,smile=1.,jewel=1.25,red=True,nose=True,bindicol='#b3001f',lip='#b0152f')
def drummer(M):return man(M,'drummer',old=.34,skin='#b9805a',safa='safa_yel',coat=('#fdf8ec',None),vest=('#8c1d5e',None),legs=('#fdf8ec',.42),mous=.40,smile=1.3,dhol=True,wt=.44)
def boya(M):return man(M,'boya',old=.10,skin='#cd9870',safa='safa_leh',coat=('#fff6e6',None),vest=('#0f7f73',None),legs=('#fff6e6',.38),sash='safa_red',mous=.30,smile=1.3)
def boyb(M):return man(M,'boyb',old=.18,skin='#c48c64',safa='safa_pink',coat=('#ffe9c9',None),vest=('#c8401c',None),legs=('#ffe9c9',.38),sash='safa_yel',mous=.36,smile=1.3,face={'head/head-square':.3})
def girla(M):return lady(M,'girla',old=.06,blouse='#c2185b',skirtx='leh_orange',veil='odhni_pink',hair='braid')
def girlb(M):return lady(M,'girlb',old=.12,skin='#cf9c78',blouse='#e8a012',skirtx='leh_teal',veil='odhni_sun',hair='bun',face={'head/head-round':.3})
def girlc(M):return lady(M,'girlc',old=.20,skin='#d3a07c',blouse='#19746f',skirtx='leh_rani',veil='odhni_teal',hair='braid',face={'head/head-oval':.7})
def djman(M):
    """the DJ: a pink safa, dark glasses and headphones"""
    c=man(M,'djman',old=.14,skin='#c89068',safa='safa_pink',coat=('#1d1a26',None),vest=('#e0a21a',None),legs=('#1d1a26',.10),mous=.34,smile=1.3,tail=False);d=c['d'];E=d.r.eyes;blk=bl.mat('glass','#0b0a10',rough=.06,coat=1.);P=[];rim=[]
    for (e,r_) in E:
        z=e[2]+r_*1.12;a=np.linspace(0,2*np.pi,28,endpoint=False);w,h=.30,.21;pts=np.stack([e[0]+w*np.sign(np.cos(a))*np.abs(np.cos(a))**.75,e[1]+.01+h*np.sign(np.sin(a))*np.abs(np.sin(a))**.75-.03*np.sin(a)**2*(np.sin(a)<0),z-.10*((np.cos(a)*w)*np.sign(e[0]))],1);P.append((np.concatenate([[pts.mean(0)+[0,0,.05]],pts]),np.array([(0,1+i,1+(i+1)%28,-1) for i in range(28)])));sd=np.sign(e[0]);rim.append(tube(np.array([[e[0]+sd*w*.95,e[1]+.05,z-.10],[e[0]+sd*(w+.22),e[1]+.07,z-.42],[e[0]+sd*(w+.34),e[1]+.06,z-1.0]]),.030,6)[:2])
    x0=abs(E[0][0][0])-.28;z=E[0][0][2]+E[0][1]*1.12;rim.append(tube(np.array([[-x0,E[0][0][1]+.04,z+.02],[0,E[0][0][1]+.09,z+.07],[x0,E[0][0][1]+.04,z+.02]]),.030,6)[:2]);d.add('glass',*join(P),blk,only='head',sub=0);d.add('grim',*join(rim),blk,only='head')
    hw=np.abs(onskull(d,np.array([[1,-.05,0],[-1,-.05,0]]))[:,0]).mean();y=E[0][0][1]-.15;C=[]
    for sd in(1,-1):C.append(ball([sd*(hw+.22),y,-.02],.40,18,12,(.42,1.,.95)))
    d.add('phones',*join(C),bl.mat('phones','#e2187d',rough=.3,coat=.6),only='head');a=np.linspace(0,np.pi,26);d.add('phband',*tube(np.stack([(hw+.30)*np.cos(a),y+.1+(1.95)*np.sin(a)**.8,np.full(26,-.10)],1),.085,8,flat=.6)[:2],blk,only='head');return c
