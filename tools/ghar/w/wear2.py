# the real safa, kundan necklace, nose ring and hair of the family
from women import *
def safa2(d,mat,edge,c=(0,0),rx=1.,rz=1.,high=1.15,n=9,seed=3,us=6.,pw=2.25,nu=288,nv=110,lean=(.16,.0),name='safa',wrap=.40,puff=.17,cross=1.,vs=1.05,fineh=.62):
    """a wound safa. edge(th): height of its lower rim for every angle (0 = front, + = own left, radians); the wraps cross each other at the brow and climb round a low dome"""
    R=np.random.default_rng(seed);th=np.linspace(0,2*np.pi,nu,endpoint=False);f=np.linspace(0,np.pi/2,nv);yb=edge(np.where(th>np.pi,th-2*np.pi,th));ym=yb.max();T,FF=np.meshgrid(th,f)
    cen=np.linspace(.075,1.40,n);wd=wrap*np.interp(cen,[0,.6,1.4],[.62,.60,.66]);best=np.full(T.shape,-9.);who=np.zeros(T.shape,int);lv=np.zeros(T.shape)
    for i in range(n):
        ph=(.35 if i%2 else np.pi-.35)+R.normal()*.25;am=cross*np.interp(i/(n-1),[0,.12,.5,1],[.02,.10,.20,.06]);g=cen[i]+am*np.sin(T-ph+np.pi/2-np.pi/2)*1.0+.030*np.sin(2*T+i*1.9)*(i>0);u=(FF-g)/wd[i];p=np.sqrt(np.clip(1-u*u,0,1))*(1+.10*((i*7)%3-1))+.12*u*0;p=np.where(np.abs(u)<1,p,-9);m=p>best;best[m]=p[m];who[m]=i;lv[m]=u[m]
    best=np.maximum(best,0);fine=.030*np.cos(lv*15+who*1.7+.8*np.sin(3*T+who))*np.clip(best*1.6,0,1);h=puff*best+fine*fineh
    kr=np.cos(FF)**(2/pw)*(1+.115*np.sin(np.pi*np.clip(FF/1.05,0,1)));ky=np.sin(FF)**(2/pw);top=ym+high;y=yb[None]*(1-ky)+top*ky
    # the outward direction follows the dome, so the wraps swell away from it
    nr=np.cos(FF*.95);ny=np.sin(FF*.95);r=1.*kr;x=(rx*r+h*nr)*np.sin(T)+c[0]+lean[0]*ky;z=(rz*r+h*nr)*np.cos(T)+c[1]+lean[1]*ky;y=y+h*ny
    V=np.stack([x,y,z],-1);rim=V[0]*1.;inn=rim.copy();inn[:,0]=c[0]+(inn[:,0]-c[0])*.90;inn[:,2]=c[1]+(inn[:,2]-c[1])*.90;inn[:,1]+=.16;mid=rim.copy();mid[:,0]=c[0]+(mid[:,0]-c[0])*.965;mid[:,2]=c[1]+(mid[:,2]-c[1])*.965;mid[:,1]-=.045
    V=np.concatenate([inn[None],mid[None],V]).reshape(-1,3);q=grid(nu,nv+2);who=np.concatenate([who[:1],who[:1],who]);lv=np.concatenate([lv[:1]-.6,lv[:1]-.3,lv]);j=q//nu;i=q%nu;ii=i.copy();ii[(i==0)&(i.max(1)==nu-1)[:,None]]=nu;fb=who[j.min(1),i[:,0]];cc=np.append(cen,0)[fb];g=lambda jj,kk,b:(np.r_[f[0],f[0],f][jj]-0)
    U=ii/nu*us*np.cos(cc*.8)[:,None]+fb[:,None]*.371;F_=np.r_[-.10,-.04,f][j];W_=(F_-cc[:,None])*vs+fb[:,None]*.29;uv=np.stack([U,W_],-1).reshape(-1,2)
    d.tb2=dict(V=V.reshape(nv+2,nu,3)[2:],th=th,f=f,top=top);return d.add(name,V,q,mat,uv=uv,only='head',sub=1)
def onsafa(d,a,k,off=0.):
    """point and outward direction on the safa: angle a (radians, + own left), k = share of the height 0..1"""
    t=d.tb2;V=t['V'];nu=V.shape[1];i=int(round((a%(2*np.pi))/(2*np.pi)*nu))%nu;j=int(round(k*(V.shape[0]-1)));p=V[j,i];return p
def brooch(d,gold,pearl,gem,a=-.62,y=0.,s=1.9,roll_=.30,strands=5,push=.10,long=1.):
    """the big kalgi of pearls: its drop shape leans outwards, strands hang from it"""
    import parts as pt
    t=d.tb2;V=t['V'];i=int(round((a%(2*np.pi))/(2*np.pi)*V.shape[1]))%V.shape[1];col=V[:,i];j=np.argmin(np.abs(col[:,1]-y)+9*(np.arange(len(col))>70));p=V[max(j,0),i]+0.;r=np.array([p[0],0,p[2]]);n=nrm(r)*1.;c=np.array([p[0],y,p[2]])+n*push
    out=nrm(n+[0,.10,0]);rt=nrm(np.cross([0,1,0],out));up=np.cross(out,rt);ca,sa=np.cos(roll_),np.sin(roll_);up2=nrm(up*ca-rt*sa);rt=nrm(np.cross(up2,out));up=up2;P=lambda x,yy,z=0:c+(rt*x+up*yy+out*(z-.42*(x*x+.35*yy*yy)))*s
    m=56;q=np.linspace(0,2*np.pi,m,endpoint=False);sh=np.array([(.27*np.sin(w)*(1-.06*np.cos(w)),-.27*np.cos(w)+(.42*max(0,-np.cos(w))**3.0)) for w in q])
    bv=[P(x,z,0) for x,z in sh]+[P(x*.97,z*.97,.055) for x,z in sh]+[P(x*.5,z*.5,.075) for x,z in sh]+[P(0,0,.08)];f=[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]+[(m+i,m+(i+1)%m,2*m+(i+1)%m,2*m+i) for i in range(m)]+[(2*m+i,2*m+(i+1)%m,3*m,-1) for i in range(m)];d.add('kplate',np.array(bv),np.array(f),gold,only='head')
    B=[];G=[];Gd=[];e=np.concatenate([sh,sh[:1]]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(e,axis=0),axis=1))]
    for sc,k,r_ in((1.0,44,.0165),(.84,34,.0125)):
        for u in np.linspace(0,L[-1],k,endpoint=False):x,z=np.interp(u,L,e[:,0]),np.interp(u,L,e[:,1]);B.append(ball(P(x*sc,z*sc,.060),r_*s,8,6))
    fr=sh*.74;X,Y=fr.T;X2,Y2=np.roll(X,-1),np.roll(Y,-1);inside=lambda x,z:(((Y>z)!=(Y2>z))&(x<(X2-X)*(z-Y)/np.where(Y2==Y,1e-9,Y2-Y)+X)).sum()%2==1
    for x0 in np.arange(-.3,.3,.030):
        for k,z in enumerate(np.arange(-.3,.7,.026)):
            x=x0+(k%2)*.015
            if inside(x,z):Gd.append(ball(P(x,z,.074),.0115*s,6,4))
    d.add('kbeads',*join(Gd),gold,only='head')
    def petal(x,z,w,l,b,h=.092):
        ax=np.cos(w)*rt+np.sin(w)*up;bx=np.cross(out,ax);v,g=ball((0,0,0),1.,10,7);B.append((P(x,z,h)+(v[:,:1]*ax*l+v[:,1:2]*bx*b+v[:,2:]*out*.017)*s,g))
    for i in range(8):w=i*np.pi/4;petal(.066*np.cos(w),.215+.066*np.sin(w),w,.036,.019,.095)
    G.append(ball(P(0,.215,.100),.024*s,12,8))
    for i in range(3):petal(0,.345+.055*i,np.pi/2,.030-.006*i,.017-.004*i)
    for i in range(12):w=i*np.pi/6;petal(.150*np.cos(w),-.045+.145*np.sin(w),w,.038,.0185)
    for i in range(6):w=i*np.pi/3+.2;petal(.060*np.cos(w),-.045+.060*np.sin(w),w,.034,.020)
    G.append(ball(P(0,-.045,.100),.026*s,12,8))
    for i in range(6):w=i*np.pi/3+.72;G.append(ball(P(.105*np.cos(w),-.045+.105*np.sin(w),.088),.0105*s,7,5))
    down=np.array([0,-1,0.])
    for k in range(strands):
        x=(k-(strands-1)/2)*.098;z=-.265+.95*x*x;n_=max(3,int((9,12,10,13,9)[k%5]*long));p0=P(x,z,.05)
        for j in range(n_):B.append(ball(p0+down*(j+1)*.033*s+out*.010*s,.0125*s,7,5))
        v,g=ball(p0+down*(n_+1.7)*.033*s+out*.010*s,.025*s,10,7,(.8,1.45,.8));B.append((v,g))
    B.append(ball(P(0,.44,.03),.026*s,10,7));d.add('kpearl',*join(B),pearl,only='head');d.add('kgem',*join(G),gem,only='head')
def neckband(d,M,y,h=.42,n=15,dip=.42,off=.05,name='kchoker'):
    """a broad kundan choker: gold plates with a stone, a row of black beads above and pearl drops below"""
    H=d.hull(y-.1,d.neck,.2,72,3.);rad=lambda a:np.interp(a%(2*np.pi),np.linspace(0,2*np.pi,72,endpoint=False),H)+off;on=lambda v,W:_nk(v,W);G=[];S=[];B=[];K=[];R=[]
    def pt_(a,dy,o=0.):r=rad(a)+o;return np.array([r*np.sin(a),y-dip*(1+np.cos(a))/2+dy,r*np.cos(a)])
    for i in range(n):
        a=(i-(n-1)/2)*.225;c=pt_(a,0,.03);o=nrm(np.array([np.sin(a),0,np.cos(a)]));t=np.array([o[2],0,-o[0]]);sg=(1-.25*abs(i-(n-1)/2)/(n/2));k=h*.5*sg
        for (px,py,r_) in((0,.0,.115),(0,k*.62,.060),(0,-k*.62,.060)):
            v,f=ball((0,0,0),1.,12,8);G.append((c+t*px+[0,py,0]+(v[:,:1]*t*r_+v[:,1:2]*np.array([0,1,0])*r_+v[:,2:]*o*.045),f))
        v,f=ball((0,0,0),1.,10,7);(R if i%2 else S).append((c+o*.030+(v[:,:1]*t*.066+v[:,1:2]*np.array([0,1,0])*.066+v[:,2:]*o*.036),f))
        for j in range(8):w=j*np.pi/4;B.append(ball(c+o*.030+(t*np.cos(w)+np.array([0,1,0])*np.sin(w))*.092,.016,6,4))
        for j in range(2):B.append(ball(c+[0,-k-.045-.055*j,0]+o*.02,.026-.004*j,7,5))
    for a in np.linspace(-np.pi,np.pi,62)[:-1]:K.append(ball(pt_(a,h*.40,.0),.034,7,5));K.append(ball(pt_(a,-h*.05,-.02),.036,7,5)) if abs(a)>1.65 else None
    for nm,g,m in(('g',G,M['gold']),('r',R,M['ruby']),('s',S,M['ivory']),('p',B,M['pearl']),('k',K,M['black'])):d.add(name+nm,*join(g),m,only=on)
def _nk(v,W):
    W=np.zeros_like(W);W[:,IDX['neck01']]=.5;W[:,IDX['spine01']]=.5;return W
def nath2(F,d,gold,pearl,gem,at=(.165,6.235),R=.115,ear=(.66,6.10),low=(.46,5.985),name='nath'):
    """her nose ring: on the left nostril, flower of pearls in front, chain in a loop to the ear"""
    p=F.pos([at],.02)[0];z=p[2]+.045;c=np.array([p[0]+.02,p[1]-R*.80,z]);M=[ring(c,R,.0105,(.22,.05,1),40,8)];B=[];G=[]
    fl=c+R*np.array([np.cos(2.35),np.sin(2.35),0])*.0+[ -.0,-R*.15,.03]
    for i in range(7):w=np.radians(-90+(i-3)*30);B.append(ball(c+np.array([R*np.cos(w),R*np.sin(w),.012]),.021 if i%2 else .027,8,6))
    q=p+[.0,-.005,.035];G.append(ball(q,.026,10,7))
    for i in range(7):w=i*2*np.pi/7;B.append(ball(q+np.array([.040*np.cos(w),.040*np.sin(w),-.004]),.0155,7,5))
    G.append(ball(c+[0,-R-.012,.018],.028,10,7));B.append(ball(c+[0,-R-.065,.018],.020,8,6,(1,1.35,1)))
    a=c+np.array([R*.95,.02,.0]);P=F.pos(curve3([(a[0],0),(0,0)],2),0) if False else None
    t=np.linspace(0,1,52);k0=np.array([at[0]+.10,at[1]-.10]);b0=np.array(ear);ct=np.array([low[0],2*low[1]-(k0[1]+b0[1])/2]);xy=((1-t)**2)[:,None]*k0+(2*t*(1-t))[:,None]*ct+(t**2)[:,None]*b0;P=F.pos(xy,.045);w=smooth(0,.12,t)[:,None];P=P*w+(a+(P[6]-a)*np.minimum(1,t/.12)[:,None])*(1-w);P[:,2]=g1(P[:,2],1.5);v_,f_,_=tube(P,.0095*(1+.35*np.cos(np.arange(52)*np.pi)),6);M.append((v_,f_))
    for i in range(4,50,3):B.append(ball(P[i]+[0,-.034,.010],.0145,7,5))
    for n_,g,m in(('m',M,gold),('p',B,pearl),('g',G,gem)):d.add(name+n_,*join(g),m,only='head',bind='skin')
def shorthair(F,d,mats,n=900,seed=8,name='temple'):
    """cropped hair at the temples and behind the ears, lying flat, grey mixed in"""
    R=np.random.default_rng(seed);S=[]
    for sd in(1,-1):
        el=R.uniform(-22,34,n*4);az=R.uniform(56,170,n*4);fr=np.interp(el,[-22,-14,-6,4,14,26,34],[95,88,80,74,69,65,62]);lo=np.interp(az,[70,92,110,130,172],[-10,-7,-20,-27,-30]);k=np.where((az>fr+R.normal(size=n*4)*1.2)&(el>lo))[0][:n];a,e=np.radians(az[k]),np.radians(el[k]);t=np.linspace(0,1,5)[None];da=np.radians(R.normal(3.5,2.5,len(k)))[:,None];de=np.radians(R.normal(-7.5,1.6,len(k)))[:,None];A=a[:,None]+da*t;E_=e[:,None]+de*t;D=np.stack([sd*np.cos(E_)*np.sin(A),np.sin(E_),np.cos(E_)*np.cos(A)],-1);S.append(onskull(d,D,.012+.026*np.sin(np.pi*np.clip(t*.75+.05,0,1))*(.6+.6*R.random((len(k),1)))))
    S=np.concatenate(S);k=R.random(len(S))
    for i,(m,a,b) in enumerate(((mats[0],0,.60),(mats[1],.60,.93),(mats[2],.93,2))):
        g=(k>=a)&(k<b);d.hair(f'{name}{i}',S[g],np.linspace(1,.25,5)[None]*.0115*(.8+.4*R.random((g.sum(),1))),m,bind='skin',only='head')
