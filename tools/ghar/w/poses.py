# body poses and little movements; t runs in seconds, every movement closes after T seconds
import numpy as np
from rig import *
S=lambda t,T,k=1,p=0:np.sin(2*np.pi*(k*t/T+p))
FL=dict(curl=(14,20,12),fan=(1,0,-1,-2),thumb=((.72,.55,.45),(.9,.3,.3),(.96,.1,.25)))      # loose hand
PL=dict(curl=(7,12,9),fan=(3,0,-3,-6),thumb=((.35,.85,.22),(.55,.78,.25),(.68,.68,.25)))     # flat hand that carries
GR=dict(curl=(52,68,40),fan=(0,0,0,0),thumb=((.62,.45,.62),(.70,-.02,.70),(.62,-.36,.68)))   # closed round a stick or string
def PIN(a=1.):return dict(curl=(20,25,15),fan=(0,0,-2,-6),each={2:(48,42,22),3:(40,38,22),4:(24,26,16),5:(14,20,12)},thumb=((.60,.42,.66),(.80,.08,.58),(.88,-.10,.44)))   # thumb and finger hold a flower or string
def stand(r,lean=1.5,turn=0.,side=0.,breath=0.,spread=5.5):
    return {'spine05':rot([0,1,0],turn*.25),'spine04':rot([0,1,0],turn*.35)@rot([0,0,1],side*.5),'spine01':rot([1,0,0],lean+breath)@rot([0,1,0],turn*.4)@rot([0,0,1],side*.5),'upperleg01.L':rot([0,0,1],-spread),'upperleg01.R':rot([0,0,1],spread)}
def headpose(L,turn=0.,nod=0.,tilt=0.):
    q=rot([0,1,0],turn*.35)@rot([1,0,0],nod*.35)@rot([0,0,1],tilt*.35);L['neck02']=q;L['head']=rot([0,1,0],turn*.65)@rot([1,0,0],nod*.65)@rot([0,0,1],tilt*.65);return L
def shift(r,dx=0.,dz=0.,dy=0.):return (dx,dy,dz)
def hips(r,L,G,dx,dz=0.,dy=0.,foot=None):
    """moves the body over the standing feet: both legs are solved again so that the feet stay where they are"""
    P0=r.solve({k:v for k,v in L.items() if 'leg' in k})[1];RP=r.solve(L,G,(dx,dy,dz))
    for q in('.L','.R'):
        A=P0[IDX['foot'+q]].copy()
        if foot and q in foot:A=A+np.asarray(foot[q],float)
        J=r.J;H=RP[1][IDX['upperleg01'+q]];a0=J['lowerleg01'+q]-J['upperleg01'+q];b0=J['foot'+q]-J['lowerleg01'+q];l1,l2=np.linalg.norm(a0),np.linalg.norm(b0);d=A-H;Ln=min(np.linalg.norm(d),(l1+l2)*.9995);u=nrm(d);c=np.clip((l1*l1+Ln*Ln-l2*l2)/(2*l1*Ln),-1,1);po=np.array([.12*(1 if q=='.L' else -1),0,1.]);po=nrm(po-u*(po@u));K=H+u*l1*c+po*l1*np.sqrt(1-c*c);a=K-H;b=H+u*Ln-K;side=np.array([1.,0,0]);G['upperleg01'+q]=G['upperleg02'+q]=frame(a,np.cross(side,a))@frame(a0,np.cross(side,a0)).T;G['lowerleg01'+q]=G['lowerleg02'+q]=frame(b,np.cross(side,b))@frame(b0,np.cross(side,b0)).T;G['foot'+q]=rot([0,1,0],(12 if q=='.L' else -12))
    return r.solve(L,G,(dx,dy,dz))
def welcome(r,t=0,T=4.,at=(0,3.75,2.45)):
    """folded hands, a small bow of the head"""
    b=S(t,T);L=stand(r,1.5+2.0*max(0,S(t,T,1,-.25))**2,breath=.5*S(t,T,2));headpose(L,turn=3*S(t,T),nod=3+7*max(0,S(t,T,1,-.25))**2,tilt=2*S(t,T,1,.2));G=r.namaste(L,at=at);G['_palm']=at[0];return L,G
def thali(r,t=0,T=4.,c=(.0,3.05,3.15),R=.16):
    """carries the puja plate and lets it circle a little (aarti)"""
    w=2*np.pi*t/T;p=np.array(c)+[R*np.sin(w),R*np.cos(w)*.75,.04*np.sin(w)];L=stand(r,1.,turn=2*np.sin(w),breath=.4*S(t,T,2));headpose(L,turn=5*np.sin(w),nod=3+2*np.cos(w),tilt=-3+2*np.sin(w));RP=r.solve(L);G={}
    for sd in(1,-1):G.update(r.armhand(sd,RP,p+[sd*1.13,-.33,-.62],[sd*1.,-1.1,-.35],[-sd*.42,.10,1.],[-sd*.05,1,-.12],**PL))
    G['_prop']={'thali':p};return L,G

def garland(r,t=0,T=4.,hook=(3.5,9.7,1.6),look=0.):
    """hangs a string of marigolds: one hand up at the hook, the other brings the string"""
    w=2*np.pi*t/T;u=np.array([2.25,8.05,1.85])+[.06*np.sin(w),.10*np.sin(w),.04*np.cos(w)];lo=np.array([.35,4.30,3.05])+[.12*np.cos(w),.14*np.sin(w+.6),0];L=stand(r,.5,turn=8+2*np.sin(w),side=-2.5+1.*np.sin(w),breath=.4*S(t,T,2));L['clavicle.L']=rot([0,0,1],14);headpose(L,turn=-24+4*np.sin(w)+look,nod=-2+2*np.cos(w),tilt=6+2*np.sin(w));RP=r.solve(L);G={}
    G.update(r.armhand(1,RP,u,[1,.05,.35],[.10,1,.12],[-.35,.1,1.],**PIN()));G.update(r.armhand(-1,RP,lo,[-1,-1,-.2],[.62,.40,.62],[.40,-.35,.74],**PIN()))
    RP=r.solve(L,G);tip=lambda q:(RP[1][IDX['finger2-3'+q]]+RP[1][IDX['finger1-3'+q]])/2;a,b=tip('.L'),tip('.R')
    import women as W
    def path(p):
        P=np.concatenate([W.sag(hook,a+[.0,.12,.1],.10,10),W.sag(a+[0,.0,.1],b+[0,.05,.12],1.25+.06*np.sin(w),26)[1:],b+np.array([[0,-.05-.2*k,.12+.02*np.sin(w+k*.5)] for k in range(1,9)])]);return p['v']+W.along(P,p['ix'].max()+2)[p['ix']]
    G['_prop']={'garl':path};return L,G
# ---- dancing, drumming, riding ----
def mix(a,b,k):return np.asarray(a,float)*(1-k)+np.asarray(b,float)*k
def ease(x,p=1.7):return .5+.5*np.sign(x)*np.abs(x)**(1/p)
OP=dict(curl=(10,14,10),fan=(7,1,-4,-9),thumb=((.45,.80,.20),(.60,.72,.10),(.72,.62,.05)))      # open hand, fingers a little apart
MU=dict(curl=(16,20,12),fan=(4,0,-4,-8),each={2:(42,46,20),3:(12,16,10),4:(8,10,8),5:(2,6,6)},thumb=((.62,.44,.62),(.80,.10,.58),(.90,-.06,.42)))  # the dancer's hand: thumb and first finger meet
def swing(T,t,lag=.10,amp=.34,k=1,twist=0.,lift=0.,flare=0.,y0=2.45,y1=-8.12):
    """the skirt follows the hips a little late; twist, lift and flare for a turn"""
    def f(v,p,RP):
        c=RP[1][IDX['root']] if 'root' in IDX else np.zeros(3);q=np.clip((y0-v[:,1])/(y0-y1),0,1);w=2*np.pi*(k*t/T);o=v.copy();x=o[:,0]-c[0];z=o[:,2]-c[2];s=1+flare*q**1.5;a=np.radians(twist)*q**1.3;co,si=np.cos(a),np.sin(a);o[:,0]=c[0]+s*(x*co+z*si)+amp*q**1.6*np.sin(w-lag*2*np.pi*(1+q));o[:,2]=c[2]+s*(z*co-x*si)+amp*.4*q**1.6*np.cos(w-lag*2*np.pi*(1+q));o[:,1]+=lift*q**2;lo=y1-.02;o[:,1]=np.maximum(o[:,1],lo);return o
    return f
def thumka(r,t=0,T=2.4,k=1,ph=0.,amp=.42,hold=None):
    """a woman's dance: the hips swing on every beat, one arm rises while the other opens"""
    t=t+ph*T;w=2*np.pi*k*t/T;b=np.sin(2*w);s=np.sin(w);u=float(ease(np.clip(1.35*s,-1,1)))
    L=stand(r,1.,turn=9*s,side=5.5*b,breath=.4*S(t,T,2));L['spine05']=rot([0,0,1],-6.5*b)@rot([0,1,0],5*s);headpose(L,turn=-15*s,nod=2+2*np.cos(2*w),tilt=8*b)
    for q,sg,a in(('.L',1,u),('.R',-1,1-u)):L['clavicle'+q]=rot([0,0,1],sg*13*a)
    RP=r.solve(L,{},(amp*b,-.05+.10*abs(b),0));G={};up=np.array([2.02,8.35,1.05]);sd=np.array([4.05,4.55,1.45]);lo=np.array([3.05,2.7,2.0])
    for sg,a in((1,u),(-1,1-u)):
        fl=.22*np.sin(2*w+(.6 if sg>0 else 2.1));p=mix(sd+[0,.35*np.sin(2*w),0],up+[0,.16*np.cos(2*w),0],a)+[0,0,.55*np.sin(np.pi*a)];p=p*[sg,1,1];fi=nrm(mix([sg*.95,.30+fl,.25],[-sg*.42,.92,.22+fl],a));pa=nrm(mix([sg*.10,-.35,.94],[-sg*.10,-.25,1.],a));G.update(r.armhand(sg,RP,p+[amp*b*.7,0,0],[sg*1.,-.55+.5*a,-.30],fi,pa,**MU))
    G['_cloth']={'ghagra':swing(T,t,k=2*k)};G['_RP']=r.solve(L,G,(amp*b,-.05+.10*abs(b),0));return L,G
def ghoomar(r,t=0,T=2.4,ph=0.):
    """the turning dance: one arm high, one low, the skirt opens like a bell (the whole body is turned by the caller)"""
    w=2*np.pi*t/T+ph;L=stand(r,1.,turn=6,side=4);headpose(L,turn=8,nod=5,tilt=-9);L['clavicle.R']=rot([0,0,1],-13);RP=r.solve(L);G={};b=np.sin(2*w)
    G.update(r.armhand(-1,RP,np.array([-2.2,8.25+.12*b,.95]),[-1,-.1,-.3],nrm([.50,.88,.20]),nrm([.1,-.25,1.]),**MU));G.update(r.armhand(1,RP,np.array([3.55,3.55+.14*b,1.75]),[1,-.6,-.4],nrm([.92,-.10,.38]),nrm([.05,-.25,1.]),**MU))
    G['_cloth']={'ghagra':swing(T,t,amp=.10,k=2,twist=-26,lift=.55,flare=.34)};return L,G
def step(r,t,T,k=2,lift=.85,dx=.32,dy=.30):
    """knees and feet for a man's dance: he bounces twice a beat and lifts one foot after the other"""
    w=2*np.pi*k*t/T;s=np.sin(w);return (dx*s,-.18-dy*np.cos(2*w)*.5-dy*.5,0),{'.L':(.0,lift*max(0,-s)**1.2,.35*max(0,-s)),'.R':(0,lift*max(0,s)**1.2,.35*max(0,s))}
def bhangra(r,t=0,T=2.4,ph=0.,mode=0):
    """a man's dance: both arms up, hands turning, shoulders going with the drum"""
    t=t+ph*T;w=2*np.pi*2*t/T;s=np.sin(w);c=np.cos(2*w);L=stand(r,2.,turn=10*s,side=-3*s,spread=7);headpose(L,turn=-8*s,nod=-4+4*c,tilt=6*s)
    for q,sg in(('.L',1),('.R',-1)):L['clavicle'+q]=rot([0,0,1],sg*(15+7*sg*s))
    mv,ft=step(r,t,T);RP=r.solve(L,{},mv);G={}
    for sg in(1,-1):
        a=np.sin(w+(0 if sg>0 else np.pi));hi=np.array([sg*(2.80+.18*a),7.75+.42*a,1.20]);p=hi+np.array(mv)
        if mode==1 and sg<0:p=np.array([-3.35,2.35+.2*a,1.35])+np.array(mv);G.update(r.armhand(sg,RP,p,[-1,-.2,-.6],nrm([.30,-.55,.72]) if False else nrm([-.75,-.25,.62]),nrm([.05,-.5,.86]),**OP));continue
        G.update(r.armhand(sg,RP,p,[sg*1.,-.35,-.15],nrm([sg*(.10+.24*a),1,.10]),nrm([-sg*(.25+.45*a),-.05,.95]),**OP))
    G['_RP']=hips(r,L,G,mv[0],0,mv[1],ft);return L,G
def dhol(r,t=0,T=2.4,ph=0.):
    """plays the dhol: the right stick gives the deep beat, the left one the quick strokes between"""
    b=(t/T*4+ph*4);w=2*np.pi*b;hr=max(0,np.cos(w))**3;q=2*np.pi*2*b;hl=max(0,np.cos(q+np.pi*0.0))**2*(1-.55*max(0,np.cos(w))**4);bo=np.cos(w);L=stand(r,-1.5,turn=5*np.sin(w/2),side=2.0*np.sin(w/2),spread=8);headpose(L,turn=9*np.sin(w/2),nod=4+5*bo,tilt=6*np.sin(w/2));mv=(.12*np.sin(w/2),-.10-.10*bo,0);RP=r.solve(L,{},mv);G={};pr={};c=np.array([0,.95,2.95])
    for sg,h in((-1,hr),(1,hl)):
        wr=np.array([sg*(3.62+.45*(1-h)),2.05+1.15*(1-h) if sg<0 else 1.95+.70*(1-h),2.35+.1*h]);aim=np.array([sg*2.62,.75 if sg<0 else 1.05,3.25])
        d=nrm(aim-wr+[sg*.55*(1-h),1.3*(1-h),0]);fi=nrm(np.array([sg*-.35,-.35+.4*(1-h),1.]));fi=nrm(np.cross(np.cross(d,[0,0,1.])+[0,0,0],d)) if False else fi
        A=r.armhand(sg,RP,wr,[sg*1.,-.6,-.7],fi,nrm(np.array([-sg*1.,-.25,-.15])),**GR);G.update(A);R2=r.solve(L,{**G},mv);qn='.L' if sg>0 else '.R';P2=R2[1];m=(P2[IDX['finger2-2'+qn]]+P2[IDX['finger3-2'+qn]]+P2[IDX['finger2-1'+qn]]+P2[IDX['finger4-2'+qn]])/4;hf,hp,_=r.handaxes(sg);Rh=R2[0][IDX['wrist'+qn]];g=m+Rh@hp*.16
        z=nrm(aim-g);y=nrm(np.cross(z,[1,0,0.]));x=np.cross(y,z);lift_=rot([0,0,1],-sg*58*(1-h)*(.75 if sg<0 else .5));M=lift_@np.stack([x,y,z],1);pr['stick'+qn[1]]=(g,M)
    G['_prop']=pr;G['_RP']=hips(r,L,G,mv[0],0,mv[1],{'.L':(.25,.0,.1),'.R':(-.25,0,-.1)});return L,G
def ride(r,t=0,T=2.4,ph=0.,wave=False,look=0.):
    """sits on the mare, the reins in both hands"""
    w=2*np.pi*2*t/T+ph;L=stand(r,-2.+1.2*np.sin(w),side=1.2*np.sin(w/2));headpose(L,turn=look+6*np.sin(w/2),nod=3+1.5*np.sin(w+.8),tilt=2*np.sin(w/2))
    for q,sg in(('.L',1),('.R',-1)):
        a=rot([0,0,1],sg*24)@rot([1,0,0],-58);L['upperleg01'+q]=rot([0,1,0],sg*26)@a
    G={}
    for q,sg in(('.L',1),('.R',-1)):
        J=r.J;a0=J['foot'+q]-J['lowerleg01'+q];d=nrm(np.array([sg*.13,-1.,-.10]));side=np.array([1.,0,0]);Q=frame(d,np.cross(side,d))@frame(a0,np.cross(side,a0)).T;G['lowerleg01'+q]=G['lowerleg02'+q]=Q;G['foot'+q]=rot([0,1,0],sg*12)@rot([1,0,0],-8)
    RP=r.solve(L,G)
    for sg in(1,-1):G.update(r.armhand(sg,RP,np.array([sg*.62,1.95+.10*np.sin(w),3.35]),[sg*1.,-.9,-.3],nrm([-sg*.42,.10,1.]),nrm([-sg*.85,-.45,-.1]),**GR))
    return L,G

def hang(r,t=0,T=7.2):
    """the sister hangs the garland, straightens it, then turns to us with a smile and goes on"""
    from rig import smooth
    q=(t/T)%1.;k=smooth(.24,.38,q)*(1-smooth(.80,.94,q));L,G=garland(r,t%T,T/3.,look=0.);w=2*np.pi*3*t/T;headpose(L,turn=(1-k)*(27+4*np.sin(w))+k*(-3+2*np.sin(w)),nod=(1-k)*(-11+2*np.cos(w))+k*(3+4*max(0,np.sin(2*np.pi*(q-.40)/.30))**2*(0.40<q<.70)),tilt=(1-k)*5+k*(-6))
    RP=r.solve(L);return L,G
