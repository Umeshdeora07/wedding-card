# the white mare of the groom: one smooth body (grown round simple round shapes), a skeleton, a walk, and her wedding dress. metres; she looks to +x, z up
import numpy as np,bpy,bl
from rig import nrm,smooth,rot
from dress import grid,griduv,tube,ball,ring,join
from scipy.interpolate import CubicSpline
J=dict(body=(0,0,1.10),neck1=(.46,0,1.20),neck2=(.74,0,1.52),head=(.94,0,1.74),tail=(-.72,0,1.22))
for s,q in((1,'L'),(-1,'R')):
    J['f1'+q]=(.40,s*.135,.98);J['f2'+q]=(.44,s*.140,.56);J['f3'+q]=(.44,s*.140,.20);J['h1'+q]=(-.50,s*.140,1.00);J['h2'+q]=(-.42,s*.150,.74);J['h3'+q]=(-.60,s*.145,.50);J['h4'+q]=(-.57,s*.145,.19)
J={k:np.array(v,float) for k,v in J.items()}
PAR=dict(body=None,neck1='body',neck2='neck1',head='neck2',tail='body')
for q in'LR':PAR.update({'f1'+q:'body','f2'+q:'f1'+q,'f3'+q:'f2'+q,'h1'+q:'body','h2'+q:'h1'+q,'h3'+q:'h2'+q,'h4'+q:'h3'+q})
ORD=['body','neck1','neck2','head','tail']+[a+q for q in'LR' for a in('f1','f2','f3','h1','h2','h3','h4')]
# round shapes: bone, start, radius, end, radius, squeeze sideways
C=[('body',(-.46,0,1.10),.275,(.34,0,1.09),.275,.90),('body',(-.55,0,1.15),.265,(-.30,0,1.14),.25,.92),('body',(.42,0,1.10),.245,(.46,0,1.16),.23,.88),('neck1',(.44,0,1.22),.215,(.68,0,1.46),.155,.72),('neck2',(.68,0,1.46),.155,(.88,0,1.70),.118,.78),('head',(.90,0,1.755),.118,(1.02,0,1.66),.112,.80),('head',(1.00,0,1.67),.105,(1.22,0,1.43),.068,.84),('head',(1.21,0,1.44),.070,(1.27,0,1.39),.066,.95),('head',(.97,0,1.63),.105,(1.03,0,1.56),.082,.72)]
for s,q in((1,'L'),(-1,'R')):
    C+=[('f1'+q,(.38,s*.12,1.06),.135,(.43,s*.138,.78),.088,.85),('f1'+q,(.43,s*.138,.78),.080,(.44,s*.14,.56),.057,1.),('f2'+q,(.44,s*.14,.56),.060,(.44,s*.14,.36),.042,1.),('f2'+q,(.44,s*.14,.36),.042,(.44,s*.14,.20),.048,1.),('f3'+q,(.44,s*.14,.20),.048,(.47,s*.14,.09),.052,1.)]
    C+=[('h1'+q,(-.50,s*.12,1.06),.185,(-.43,s*.145,.80),.125,.82),('h2'+q,(-.43,s*.15,.78),.110,(-.58,s*.147,.53),.058,.90),('h3'+q,(-.60,s*.145,.51),.060,(-.59,s*.145,.34),.043,1.),('h3'+q,(-.59,s*.145,.34),.043,(-.57,s*.145,.19),.050,1.),('h4'+q,(-.57,s*.145,.19),.049,(-.54,s*.145,.09),.053,1.)]
def dcap(P,a,ra,b,rb,sq):
    a,b=np.array(a,float),np.array(b,float);Q=P.copy();c=a[1];Q[:,1]=c+(P[:,1]-c)/sq;v=b-a;t=np.clip(((Q-a)@v)/max(v@v,1e-9),0,1);return np.linalg.norm(Q-a-t[:,None]*v,axis=1)-(ra+(rb-ra)*t)
_B=None
def body():
    """the skin and how much every bone moves it"""
    global _B
    if _B is not None:return _B
    from skimage.measure import marching_cubes
    h=.0135;lo=np.array([-.95,-.36,.03]);hi=np.array([1.42,.36,1.98]);n=((hi-lo)/h).astype(int);ax=[lo[i]+h*np.arange(n[i]) for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3);D=np.stack([dcap(G,*c[1:]) for c in C]).astype(np.float32);k=.055;m=D.min(0);S=-k*np.log(np.exp(-np.clip((D-m)/k,0,30)).sum(0))+m;S=S.reshape(*n)
    v,f,_,_=marching_cubes(S,0.);v=v*h+lo;Dv=np.stack([dcap(v,*c[1:]) for c in C]);W=np.exp(-np.clip((Dv-Dv.min(0))/.028,0,40));bn=[c[0] for c in C];X=np.zeros((len(v),len(ORD)))
    for i,b in enumerate(bn):X[:,ORD.index(b)]+=W[i]
    # a leg never pulls the other one, the belly stays with the body
    X/=X.sum(1,keepdims=True);_B=(v,f,X);return _B
def wts(v,only=None):
    if only:X=np.zeros((len(v),len(ORD)));X[:,ORD.index(only)]=1;return X
    Dv=np.stack([dcap(v,*c[1:]) for c in C]);W=np.exp(-np.clip((Dv-Dv.min(0))/.028,0,40));X=np.zeros((len(v),len(ORD)))
    for i,c in enumerate(C):X[:,ORD.index(c[0])]+=W[i]
    return X/X.sum(1,keepdims=True)
def side_(x,z,h=.014):
    '''how far the skin stands out sideways at this place'''
    v=body()[0];d=np.hypot(v[:,0]-x,v[:,2]-z);k=np.argsort(d)[:60];k=k[d[k]<h*1.6] if (d[k]<h*1.6).any() else k[:6];return float(np.abs(v[k,1]).max())
def girth(c,nv,off=.008,m=48,th=.013,bone=None):
    '''a closed line round a part of the body: the cut of a plane through c, kept a little above the skin'''
    v=body()[0];nv=nrm(np.array(nv,float));c=np.array(c,float);d=(v-c)@nv;k=np.abs(d)<th;q=v[k]-c;q=q[np.linalg.norm(q,axis=1)<.34];u=np.array([0,1.,0]);w=np.cross(nv,u);a=np.arctan2(q@w,q@u);r=np.linalg.norm(q,axis=1);A=np.linspace(-np.pi,np.pi,m,endpoint=False);R=np.array([np.percentile(r[np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<.16],90) if (np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<.16).any() else np.nan for t in A]);ok=~np.isnan(R);R=np.interp(A,A[ok],R[ok],period=2*np.pi);R=np.real(np.fft.ifft(np.fft.fft(R)*(np.abs(np.fft.fftfreq(m)*m)<7)));return c+(R+off)[:,None]*(np.cos(A)[:,None]*u+np.sin(A)[:,None]*w)
def ringtube(P,r,n=8):
    '''a tube along a closed line'''
    m=len(P);T=nrm(np.roll(P,-1,0)-np.roll(P,1,0));c=P.mean(0);N=nrm(P-c);N=nrm(N-T*(N*T).sum(1)[:,None]);B=np.cross(T,N);a=np.linspace(0,2*np.pi,n,endpoint=False);V=(P[:,None]+r*(np.cos(a)[None,:,None]*N[:,None]+np.sin(a)[None,:,None]*B[:,None])).reshape(-1,3);f=np.array([(i*n+j,i*n+(j+1)%n,((i+1)%m)*n+(j+1)%n,((i+1)%m)*n+j) for i in range(m) for j in range(n)]);return V,f
ry=lambda a:rot([0,1,0],a)       # + turns the front end down (x to -z)
AMP=[1.,1.]      # length of the steps, lift of the feet
def pose(t,T=2.4,k=2):
    """a proud walk: four beats, the neck nods, the tail swings"""
    w=2*np.pi*k*t/T;L={};mv=np.array([0,0,.012*np.sin(2*w)]);L['body']=ry(1.0*np.sin(2*w+.6))@rot([1,0,0],1.2*np.sin(w));L['neck1']=ry(-4+3.0*np.sin(2*w));L['neck2']=ry(-2+2.5*np.sin(2*w+.4))@rot([0,0,1],3*np.sin(w/2));L['head']=ry(7-3.5*np.sin(2*w+.2))@rot([0,0,1],4*np.sin(w/2));L['tail']=rot([0,0,1],9*np.sin(w))
    for q,p in(('L',0.),('R',np.pi)):
        a=w+p;sw=np.sin(a);up=max(0,np.cos(a));sw*=AMP[0];up*=AMP[1];L['f1'+q]=ry(-23*sw-10*up);L['f2'+q]=ry(62*up**1.3+4);L['f3'+q]=ry(46*up**1.4-16*max(0,-sw)*(1-up)+3)
        a=w+p+np.pi*.5;sw=np.sin(a);up=max(0,np.cos(a));sw*=AMP[0];up*=AMP[1];L['h1'+q]=ry(-19*sw-15*up+2);L['h2'+q]=ry(30*up**1.2);L['h3'+q]=ry(-40*up**1.2);L['h4'+q]=ry(44*up**1.3-12*max(0,-sw)*(1-up))
    R,P={},{}
    for n in ORD:
        p=PAR[n]
        if p is None:R[n]=L.get(n,np.eye(3));P[n]=J[n]+mv
        else:R[n]=R[p]@L.get(n,np.eye(3));P[n]=P[p]+R[p]@(J[n]-J[p])
    # the lowest hoof stands on the ground
    lo=min((P[a+q]+R[a+q]@(J[a+q]*[1,1,0]+[.03,0,.035]-J[a+q]))[2] for a in('f3','h4') for q in'LR')
    for n in ORD:P[n]=P[n]-[0,0,lo-.0]
    return R,P
def skin(v,X,RP):
    R,P=RP;o=np.zeros_like(v)
    for i,n in enumerate(ORD):
        w=X[:,i:i+1]
        if w.max()>1e-4:o+=w*((v-J[n])@R[n].T+P[n])
    return o
class Mare:
    def __init__(s,M,cl):
        """M: materials of the people, cl: function(name,texture) for cloth"""
        s.P=[];v,f,X=body();s.add('mskin',v,f,bl.mat('mare','#f4efe8',rough=.55,sss=.10,sssc=.03,sheen=.35),X,sub=0)
        dark=bl.mat('mdark','#2a211f',rough=.25,coat=.6);hoof=bl.mat('mhoof','#6b5648',rough=.5);nose=bl.mat('mnose','#d8b3a6',rough=.6);red=M['rosered'];gold=M['gold']
        for sd,q in((1,'L'),(-1,'R')):
            ye=side_(1.048,1.700);s.add('meye'+q,*ball((1.048,sd*(ye-.012),1.700),.037,20,14,(1,.62,1.0)),bl.mat('meyem','#2b1710',rough=.06,coat=1.),only='head');s.add('mshine'+q,*ball((1.060,sd*(ye+.0125),1.714),.0075,10,8,(1,.4,1)),bl.mat('mshine','#ffffff',emit='#ffffff',es=.6) if False else M['jasmine'],only='head')
            t=np.linspace(.12,np.pi-.12,16);s.add('mlid'+q,*tube(np.stack([1.048+.041*np.cos(t),sd*(ye+.004+.010*np.sin(t)),1.700+.036*np.sin(t)],1),.0085,7)[:2],dark,only='head')
            LA=[]
            for u in np.linspace(.35,1.9,9):p=np.array([1.048+.043*np.cos(u),sd*(ye+.014),1.700+.040*np.sin(u)]);LA.append(tube(np.array([p,p+[.018*np.cos(u)+.004,sd*.014,.020*np.sin(u)+.004]]),.0035,5)[:2])
            s.add('mlash'+q,*join(LA),dark,only='head');yn=side_(1.268,1.445);s.add('mnos'+q,*ball((1.272,sd*(yn-.004),1.440),.0165,12,9,(.85,.55,1.15)),bl.mat('mnos','#8d625a',rough=.6),only='head')
            s.add('mmouth'+q,*tube(np.array([[1.302-.030*k_,sd*(side_(1.30-.030*k_,1.372+.004*k_)*(.55+.45*min(1,k_/1.5))+.002),1.372+.0045*k_*(1+.25*k_)] for k_ in range(4)]),.0045,6)[:2],bl.mat('mnos','#8d625a',rough=.6),only='head')
            a=np.linspace(0,1,9);E=[]
            for u in a:
                c=np.array([.905-.02*u,sd*(.062+.018*u),1.835+.155*u]);r=.036*np.sin(np.pi*(.18+.80*u))**.8;E.append(c+np.stack([.62*r*np.cos(b)*np.ones(1)[0]*np.array([1,0,0])+r*np.sin(b)*np.array([0,1,0]) for b in np.linspace(0,2*np.pi,14,endpoint=False)]))
            s.add('mear'+q,np.concatenate(E),grid(14,9),bl.mat('mare','#f4efe8',rough=.55,sss=.10,sssc=.03,sheen=.35),only='head',sub=1)
            for a,b,x in(('f3','f',.478),('h4','h',-.532)):
                n=22;t=np.linspace(0,2*np.pi,n,endpoint=False);V=np.concatenate([np.stack([x+r*np.cos(t)*1.10+dx,sd*(.14 if b=='f' else .145)+r*np.sin(t),np.full(n,z)],1) for r,z,dx in((.030,.0,.012),(.066,.0,.012),(.064,.03,.008),(.053,.088,-.004),(.030,.095,-.004))]);s.add('mhoof'+b+q,V,grid(n,5),hoof,only=a+q,sub=1)
                s.add('mank'+b+q,*join([ball([x-.02+.058*np.cos(u),sd*(.14 if b=='f' else .145)+.058*np.sin(u),.205],.0135,8,6) for u in np.linspace(0,2*np.pi,15)[:-1]]),gold,only=a+q)
        # mane, forelock and tail
        R=np.random.default_rng(3);crest=lambda u:np.stack([np.interp(u,[0,.35,.7,1],[.40,.58,.76,.90]),0*u,np.interp(u,[0,.35,.7,1],[1.395,1.545,1.725,1.855])],-1);S=[]
        for i in range(2600):
            u=R.random();p=crest(np.array([u]))[0];sd=1 if R.random()<.72 else -1;l=R.uniform(.20,.34);t=np.linspace(0,1,12);w=.10+.05*u;S.append(np.stack([p[0]+.02*np.sin(5*t+i)-.05*t,sd*(.012+(w+.02*R.normal())*np.minimum(1,t*2.4)**.7),p[2]+.02*np.sin(np.pi*np.minimum(1,t*2))-l*t**1.5],1))
        for i in range(260):
            t=np.linspace(0,1,12);a=R.uniform(-.7,.7);l=R.uniform(.12,.21);S.append(np.stack([.93+.115*np.minimum(1,t*1.6)+.015*t,.055*a*np.minimum(1,t*2),1.885+.012*np.sin(np.pi*np.minimum(1,t*2))-l*t**1.4],1))
        hr=bl.mat('mmane','#ead9b6',rough=.45,sheen=.3);n=2600;s.hair('mmane',np.array(S[:n]),.0052,hr);s.hair('mfore',np.array(S[n:]),.0046,hr,only='head');S=[]
        for i in range(1900):
            t=np.linspace(0,1,18);a=R.uniform(0,2*np.pi);q=R.random()**.5;l=R.uniform(.62,.90);k=q*.095*(np.sin(np.pi*np.minimum(1,.12+t*.9))**.8);S.append(np.stack([-.72-.17*np.sin(np.minimum(1,t*1.7)*np.pi/2)+.05*t+k*np.cos(a),k*np.sin(a)+.012*np.sin(6*t+i%7),1.24+.05*np.sin(np.pi*np.minimum(1,t*2.2))-l*np.maximum(0,t-.10)**1.15],1))
        s.hair('mtail',np.array(S),.0060,hr,only='tail')
        # the wedding dress: a red and gold cover with fringe, bridle, plume, garlands
        n,m=44,37;x=np.linspace(-.44,.33,n);th=np.linspace(-1.,1.,m);V=[];bv=body()[0]
        for xx in x:
            q=bv[(np.abs(bv[:,0]-xx)<.022)&(bv[:,2]>.98)];a_=np.arctan2(q[:,1],q[:,2]-1.08);r_=np.hypot(q[:,1],q[:,2]-1.08);A_=np.linspace(-1.62,1.62,25);R_=np.array([np.percentile(r_[np.abs(np.abs(a_)-abs(t_))<.10],92) for t_ in A_]);R_=np.convolve(np.pad(R_,2,mode='edge'),np.ones(5)/5,'valid')+.017
            for t_ in th:
                a=t_*2.35;r=np.interp(np.clip(a,-1.57,1.57),A_,R_);V.append([xx,r*np.sin(np.clip(a,-1.57,1.57))+np.sign(a)*.030*max(0,abs(a)-1.57),1.08+r*np.cos(np.clip(a,-1.57,1.57))-.36*max(0,abs(a)-1.57)])
        V=np.array(V);s.add('mcloth',V,grid(m,n,False),cl('odhni_red','leh_red'),only='body',uv=np.stack([np.repeat(np.linspace(0,.55,n),m),np.tile(np.abs(np.linspace(-1,1,m)),n)*.98],1),pv=True,sub=1,solid=.008)
        F=[];G=[]
        for sd in(0,m-1):
            for i in range(0,n):
                p=V[i*m+sd];F.append(ball(p+[0,0,-.012],.0135,7,5));G.append(tube(np.array([p+[0,0,-.02],p+[0,0,-.085]]),.0062,5)[:2])
        for xx in(-.44,.33):
            for a in np.linspace(-1,1,42):
                i=0 if xx<0 else n-1;j=int(round((a+1)/2*(m-1)));p=V[i*m+j];F.append(ball(p+[(-.008 if xx<0 else .008),0,0],.0125,7,5))
        s.add('mfr1',*join(F),gold,only='body');s.add('mfr2',*join(G),bl.mat('mfringe','#f3c04a',rough=.5,sheen=.4),only='body')
        s.add('mpad',*ball((-.03,0,1.385),.20,22,14,(1.18,.98,.34)),cl('mpad','safa_pink'),only='body',sub=1)
        for nm,p,nv in(('nb',(1.150,0,1.535),(.70,0,-.71)),('cb',(.985,0,1.690),(.60,0,-.80))):g=girth(p,nv,.007);s.add('mb'+nm,*ringtube(g,.0115),red,only='head');s.add('mbd'+nm,*join([ball(q_,.0125,8,6) for q_ in girth(p,nv,.016)[::3]]),gold,only='head')
        for sd in(1,-1):
            Q=np.array([[x_,sd*(side_(x_,z_)+.006),z_] for x_,z_ in((1.000,1.640),(1.04,1.605),(1.08,1.572),(1.115,1.545))]);s.add('mbs%d'%sd,*tube(Q,.0105,6)[:2],red,only='head');s.add('mbo%d'%sd,*ball(Q[-1]+[0,sd*.004,0],.021,10,8),gold,only='head');s.add('mbp%d'%sd,*join([ball((.962+.012*j,sd*(side_(.962+.012*j,1.735-.05*j)+.014),1.735-.052*j),.030-.003*j,9,7) for j in range(3)]),M['marigold'],only='head')
        PL=[]
        for i in range(90):
            a=R.uniform(-.55,.55);b=R.uniform(-.5,.5);t=np.linspace(0,1,9);l=R.uniform(.14,.24);PL.append(np.stack([.945+l*.35*t+b*.06*t,a*l*.55*t,1.87+l*t-.05*t*t],1))
        s.hair('mplume',np.array(PL),.0062,bl.mat('mplm','#e0184f',rough=.6),only='head');s.add('mplb',*ball((.945,0,1.872),.030,12,9),gold,only='head');s.add('mtik',*join([ball((1.03+.028*j,0,1.775-.036*j+.012),.020-.003*j,9,7,(1,1,.8)) for j in range(4)]),gold,only='head')
        for k,(z0,dp,mt,rr) in enumerate(((1.36,.20,M['marigold'],.026),(1.30,.32,M['jasmine'],.020),(1.25,.40,red,.024))):
            B=[]
            for u in np.linspace(-1,1,40):
                a=u*np.pi*.92;y=.205*np.sin(a)*(1.02+.04*k);cx=.50-.03*k+.20*np.cos(a)*(1. if np.cos(a)>0 else .8)+.045*np.cos(a);zz=z0-dp*(np.cos(a)*.5+.5)**1.4+.05*(1-np.cos(a))*.5;B.append(ball((cx+.03*k,y,zz),rr,8,6))
            s.add('mgar%d'%k,*join(B),mt,only='body')
        for sd in(1,-1):s.add('mrein%d'%sd,*tube(CubicSpline([0,.35,.7,1],np.array([[1.117,sd*(side_(1.115,1.545)+.012),1.543],[.86,sd*.17,1.42],[.58,sd*.155,1.50],[.335,sd*.062,1.635]]))(np.linspace(0,1,20)),.0085,6)[:2],red,rein=sd)
    def add(s,name,v,f,mat,X=None,only=None,uv=None,pv=False,sub=0,solid=0.,rein=0):
        v=np.asarray(v,float);X=wts(v,only) if X is None else X;f=np.asarray(f);fu=None
        if uv is not None:g=np.where(f<0,0,f);fu=uv[g].reshape(-1,2) if pv else uv
        o=bl.mesh(name,v,f,mat,uv=fu,subsurf=sub,solid=solid,smooth=True);s.P.append(dict(o=o,v=v,X=X,rein=rein))
    def hair(s,name,S,r,mat,only=None):
        m,n=S.shape[:2];c=bpy.data.hair_curves.new(name);c.add_curves([n]*m);a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');t=np.linspace(0,1,n);a.data.foreach_set('value',np.tile(r*np.interp(t,[0,.15,.7,1],[.8,1,.8,.25]),m).astype(np.float32));o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);c.materials.append(mat);v=S.reshape(-1,3);s.P.append(dict(o=o,v=v,X=wts(v,only),curve=True,rein=0))
    def move(s,t,T=2.4,place=(0,0,0,0,1),k=None,hands=None):
        k=k or getattr(s,'k',2)
        RP=pose(t,T,k);x,y,z,a,sc=place;c,n=np.cos(np.radians(a)),np.sin(np.radians(a))
        def W(p):p=p*sc;return np.stack([p[:,0]*c-p[:,1]*n+x,p[:,0]*n+p[:,1]*c+y,p[:,2]+z],1)
        for p in s.P:
            v=skin(p['v'],p['X'],RP)
            if p['rein']:
                sd=p['rein'];q=skin(np.array([[1.117,sd*(side_(1.115,1.545)+.014),1.543]]),wts(np.zeros((1,3)),'head'),RP)[0];q=W(q[None])[0];h=np.asarray(hands[0 if sd>0 else 1]) if hands is not None else W(skin(np.array([[.30,sd*.06,1.66]]),wts(np.zeros((1,3)),'body'),RP))[0]
                n1=W(skin(np.array([[.74,sd*.165,1.40]]),wts(np.zeros((1,3)),'neck1'),RP))[0];t_=np.linspace(0,1,20)[:,None];c_=(1-t_)**3*q+3*(1-t_)**2*t_*(q*.45+n1*.55+[0,0,-.05])+3*(1-t_)*t_*t_*(h*.45+n1*.55+[0,0,-.06])+t_**3*h;v=tube(c_,.0085*sc,6)[0].astype(np.float32);p['o'].data.vertices.foreach_set('co',v.ravel());p['o'].data.update();continue
            v=W(v).astype(np.float32)
            if p.get('curve'):p['o'].data.attributes['position'].data.foreach_set('vector',v.ravel());p['o'].data.update_tag()
            else:p['o'].data.vertices.foreach_set('co',v.ravel());p['o'].data.update()
        s.RP=RP;R,P=RP;seat=(np.array([-.03,0,1.445])-J['body'])@R['body'].T+P['body'];return W(seat[None])[0],R['body']
if __name__=='__main__':
    import sys,stage as ST,folk as FK
    from cast import cloth
    out,w,h,spp,ang=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]);t=float(sys.argv[6]);cam=[float(q) for q in sys.argv[7].split(',')]
    s,M=ST.studio();M=FK.extra(M);H=Mare(M,lambda n,tx:cloth(n,tx,rough=.6,sheen=.5));H.move(t,place=(0,0,0,ang,1.));ST.light()
    if len(sys.argv)>8:import rider;rider.up(M,H,t,(0,0,0,ang,1.))
    bl.mesh('floor',[(-9,-9,0),(9,-9,0),(9,2.5,0),(-9,2.5,0)],[(0,1,2,3)],bl.mat('floor','#e9d3b4',rough=.8));bl.mesh('wall',[(-9,2.5,0),(9,2.5,0),(9,2.5,8),(-9,2.5,8)],[(0,1,2,3)],bl.mat('wall','#f0dcc0',rough=.9));D=9.;bl.camera((cam[0],-D,cam[1]+.25),(cam[0],0,cam[1]),2*np.degrees(np.arctan(cam[2]/2/D)),w,h);bl.render(out,spp)
