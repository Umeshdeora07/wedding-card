# a person: rest shape, cartoon proportions, expression, pose (all in the model's own axes: y up, face to +z, decimetres)
import numpy as np,mh
def nrm(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rot(axis,deg):
    a=nrm(np.asarray(axis,float));t=np.radians(deg);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def frame(x,y):
    x=nrm(np.asarray(x,float));z=nrm(np.cross(x,y));return np.stack([x,np.cross(z,x),z],1)
BONE={}
for b in mh.BONES:
    n=b['name']
    if n.endswith('____head'):
        p=b['parent'];pn=mh.BONES[p]['name'].split('____')[0] if p>=0 else None
        BONE[n[:-8]]=pn if pn!=n[:-8] else None
ORDER=[]
def _add(n):
    if n in ORDER or n is None:return
    _add(BONE[n]);ORDER.append(n)
for n in BONE:_add(n)
IDX={n:i for i,n in enumerate(ORDER)}
# skin weights on the plain bone list
WI=np.array([IDX[mh.BONES[k]['name'].split('____')[0]] for k in range(len(mh.BONES))])[mh.SI];WW=mh.SW/np.maximum(mh.SW.sum(1,keepdims=True),1e-9)
def below(n):
    s={n};ch=True
    while ch:
        ch=False
        for a,p in BONE.items():
            if p in s and a not in s:s.add(a);ch=True
    return s
HEADB=below('head');wH=(np.isin(WI,[IDX[b] for b in HEADB])*WW).sum(1)
def fall(d,r): t=np.clip(1-d/r,0,1);return t*t*(3-2*t)
# how much of the head's size every point takes: all of the face down to the jaw line, then fading along the neck
_ds=(mh.V0[:,1]-6.05)*.874+(mh.V0[:,2]-1.15)*.486;wS=np.maximum(wH,smooth(-.52,-.03,_ds)*(np.abs(mh.V0[:,0])<1.4)*(mh.V0[:,1]>5.2))
class Rig:
    def __init__(s,w,eye=1.55,eyer=.72,head=1.32,headx=1.,arm=1.,hand=1.08,eyein=0.,eyey=0.,warp=None,neck=0.):
        w={q:a for n,a in w.items() for q in([n.replace('*','left'),n.replace('*','right')] if ('*' in n and 'expression' in n) else [n])};s.w=w;s.k=dict(eye=eye,eyer=eyer,head=head,headx=headx,hand=hand,eyein=eyein,eyey=eyey,neck=neck)
        b=mh.shape(w)
        if warp is not None:b=b+warp
        s.base=b
        s.ec=[b[mh.verts('helper-l-eye')].mean(0),b[mh.verts('helper-r-eye')].mean(0)]
        s._outer={}
        for g,c0 in(('helper-l-eye',s.ec[0]),('helper-r-eye',s.ec[1])):
            r0=np.linalg.norm(b[mh.verts(g)]-c0,axis=1).max();bv=mh.verts('body');d=np.linalg.norm(b[bv]-c0,axis=1);near=(d<r0*2.6)&(b[bv][:,2]>c0[2]-.02);lv=np.concatenate([mh.verts(g[:-3]+'eyelashes-1'),mh.verts(g[:-3]+'eyelashes-2')]);s._outer[g]=np.concatenate([bv[near&(d>=r0*.985)],lv])
        s.piv=b[mh.JOINT['head____head']].mean(0)+[0,-.35,.2]
        s.rest=s.toon(b);s.J={n:s.rest[mh.JOINT[n+'____head']].mean(0) for n in ORDER if n+'____head' in mh.JOINT}
        s.Jt={n:s.rest[mh.JOINT[n+'____tail']].mean(0) for n in ORDER if n+'____tail' in mh.JOINT}
        s.J.setdefault('root',np.zeros(3))
        s.eyes=[(s.rest[mh.verts(g)].mean(0),np.linalg.norm(s.rest[mh.verts(g)]-s.rest[mh.verts(g)].mean(0),axis=1).mean()) for g in('helper-l-eye','helper-r-eye')]
    def toon(s,b):
        v=b.copy();k=s.k;ex,ey=k['eye'] if isinstance(k['eye'],(tuple,list)) else (k['eye'],)*2
        o=b;dv=np.zeros_like(v)
        for sd,c in zip((1,-1),s.ec):
            q=o-c;dx=q[:,0]*sd;d=np.sqrt((dx/np.where(dx>0,.60,.34))**2+(q[:,1]/np.where(q[:,1]>0,.52,.36))**2+(q[:,2]/1.)**2);w=smooth(1.,.18,d)*smooth(.0,.16,o[:,0]*sd)
            # beyond the lids the shift no longer grows, it only fades: no bulge round the eye
            E=np.array([.135,.072,.14]);qs=np.clip(q,-E,E);eb=mh.verts('helper-l-eye' if sd>0 else 'helper-r-eye');dv+=(qs*[ex-1,ey-1,(ey-1)*.55]+[-sd*k['eyein'],k['eyey'],0])*w[:,None];dv[eb]=q[eb]*[ex-1,ey-1,(ey-1)*.55]+[-sd*k['eyein'],k['eyey'],0]
        v=o+dv
        # the lids lie on the eyeball, never inside it
        for g,c0 in(('helper-l-eye',s.ec[0]),('helper-r-eye',s.ec[1])):
            q=v[mh.verts(g)];lo,hi=q.min(0),q.max(0);c=(lo+hi)/2;rr=(hi-lo)/2;out=s._outer[g];d=(v[out]-c)/rr;n=np.linalg.norm(d,axis=1);m=n<1.035;v[out[m]]=c+d[m]/n[m][:,None]*1.035*rr
        v+=wS[:,None]*(v-s.piv)*[k['head']*k['headx']-1,k['head']-1,k['head']-1]+wS[:,None]*[0,k['neck'],0]
        return v
    def face(s,ex=None):
        """rest shape with an expression; ex: {target:weight}"""
        if not ex:return s.rest
        b=s.base.copy()
        for n,a in ex.items():
            if a:
                for q in([n] if '*' not in n else [n.replace('*',x) for x in(('left','right') if 'expression' in n else ('l','r'))]):b+=mh.T[mh.TN[q]].astype(float)*1e-3*a
        return s.toon(b)
    def solve(s,local=None,glob=None,move=(0,0,0)):
        """bone matrices. local: {bone: 3x3 turn about its own head, in rest axes}; glob: {bone: 3x3 whole turn}"""
        local=local or{};glob=glob or{};R=np.zeros((len(ORDER),3,3));P=np.zeros((len(ORDER),3))
        for i,n in enumerate(ORDER):
            p=BONE[n];j=s.J[n]
            if p is None:R[i]=np.eye(3);P[i]=j+np.asarray(move)
            else:
                q=IDX[p];R[i]=R[q];P[i]=P[q]+R[q]@(j-s.J[p])
            if n in glob:R[i]=glob[n]
            elif n in local:R[i]=R[i]@local[n]
        return R,P
    def skin(s,v,RP,wi=None,ww=None):
        R,P=RP;wi=WI if wi is None else wi;ww=WW if ww is None else ww;Jr=np.stack([s.J[n] for n in ORDER]);o=np.zeros_like(v)
        for k in range(wi.shape[1]):
            b=wi[:,k];o+=ww[:,k:k+1]*(np.einsum('nij,nj->ni',R[b],v-Jr[b])+P[b])
        return o
    def arm(s,side,RP,wrist,pole,fingers,palm,twist=.5):
        """whole turns for one arm so that the wrist is at `wrist`; pole: where the elbow points; fingers, palm: directions of the hand"""
        R,P=RP;q='.L' if side>0 else '.R';J=s.J;S=P[IDX['upperarm01'+q]];a0=J['lowerarm01'+q]-J['upperarm01'+q];b0=J['wrist'+q]-J['lowerarm01'+q];l1,l2=np.linalg.norm(a0),np.linalg.norm(b0)
        d=np.asarray(wrist,float)-S;L=min(np.linalg.norm(d),(l1+l2)*.995);u=nrm(d);c=(l1*l1+L*L-l2*l2)/(2*l1*L);c=np.clip(c,-1,1)
        po=np.asarray(pole,float);po=nrm(po-u*(po@u));E=S+u*l1*c+po*l1*np.sqrt(1-c*c);W=S+u*L
        a=E-S;b=W-E;n0=np.cross(a0,b0);n=np.cross(a,b)
        if np.linalg.norm(n)<1e-4:n=np.cross(a,-po)
        Ru=frame(a,np.cross(n,a))@frame(a0,np.cross(n0,a0)).T;Rf=frame(b,np.cross(n,b))@frame(b0,np.cross(n0,b0)).T
        f0,p0,_=s.handaxes(side);Rh=frame(fingers,palm)@frame(f0,p0).T
        # twist of the hand against the fore-arm, shared with the lower fore-arm bone
        D=Rf.T@Rh;ax=nrm(b0);qx=np.array([D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]]);w=1+np.trace(D);tw=2*np.degrees(np.arctan2(qx@ax,w));tw=(tw+180)%360-180
        G={'upperarm01'+q:Ru,'upperarm02'+q:Ru,'lowerarm01'+q:Rf@rot(ax,tw*.2),'lowerarm02'+q:Rf@rot(ax,tw*(.2+twist)),'wrist'+q:Rh}
        return G
    def handaxes(s,side):
        """rest axes of a hand: forward (to the fingers), out of the palm, to the thumb side"""
        q='.L' if side>0 else '.R';J=s.J;w=J['wrist'+q];h=nrm(J['finger3-1'+q]-w);p=-np.cross(J['finger2-1'+q]-w,J['finger5-1'+q]-w)*side;p=nrm(p-h*(p@h));return h,p,np.cross(p,h)*side*-1 if np.cross(p,h)@(J['finger2-1'+q]-J['finger5-1'+q])*(side*-1)>0 else np.cross(p,h)*side
    def hand(s,side,Rh,curl=(3,4,3),fan=(-2,0,2,5),thumb=((.62,.62,.35),(.86,.42,.25),(.95,.25,.18)),each=None):
        """whole turns for every finger bone. curl: bend of the 3 joints (each: {finger:(a,b,c)} overrides), fan: sideways degrees for fingers 2..5 (+ = to the thumb side), thumb: directions (forward, thumb side, out of the palm) of its 3 bones"""
        q='.L' if side>0 else '.R';J,Jt=s.J,s.Jt;h,p,t=s.handaxes(side);G={}
        for f in(2,3,4,5):
            c=0;an=np.radians(fan[f-2]);dr=h*np.cos(an)+t*np.sin(an);cu=(each or{}).get(f,curl)
            for k in(1,2,3):
                n=f'finger{f}-{k}'+q;d=Jt[n]-J[n];c+=np.radians(cu[k-1]);G[n]=Rh@frame(dr*np.cos(c)+p*np.sin(c),p*np.cos(c)-dr*np.sin(c))@frame(d,p).T
        for k in(1,2,3):
            n=f'finger1-{k}'+q;d=nrm(Jt[n]-J[n]);a=nrm(h*thumb[k-1][0]+t*thumb[k-1][1]+p*thumb[k-1][2]);x=np.cross(d,a);sn=np.linalg.norm(x);G[n]=Rh@(rot(x,np.degrees(np.arctan2(sn,d@a))) if sn>1e-6 else np.eye(3))
        return G
    def armhand(s,side,RP,wrist,pole,fingers,palm,twist=.5,**k):
        G=s.arm(side,RP,wrist,pole,fingers,palm,twist);G.update(s.hand(side,G['wrist'+('.L' if side>0 else '.R')],**k));return G
    def namaste(s,L,at=(0,3.75,2.45),lean=.10,**k):
        """folded hands: palms and finger tips really touch. L: other turns of the body"""
        b=mh.verts('body');hl=b[wHandL[b]>.5];tips=[IDX[f'finger{f}-3.L'] for f in(2,3,4)];wt=(np.isin(WI,tips)*WW).sum(1);palm=[IDX[n+'.L'] for n in('wrist','metacarpal2','metacarpal3','metacarpal4')];wp=(np.isin(WI,palm)*WW).sum(1);t=hl[wt[hl]>.6];p=hl[wp[hl]>.75];x,ti=.30,0.
        for it in range(7):
            RP=s.solve(L);G={}
            for sd in(1,-1):G.update(s.armhand(sd,RP,[sd*x+at[0],at[1],at[2]],[sd,-1.25,-.35],[-sd*ti,1,lean],[-sd,-ti,0],curl=(1.,1.,1.),fan=(-2.5,0,2.5,6),thumb=((.84,.54,.02),(.94,.34,-.02),(.98,.20,-.02)),**k))
            v=s.skin(s.rest,s.solve(L,G));a=np.percentile(v[t,0]-at[0],3);c=np.percentile(v[p,0]-at[0],3)
            if abs(a)<.006 and abs(c+.02)<.006:break
            ti+=(a-c-.02)/1.75;x-=c+.02
        G['_palm']=at[0];return G
_hl=[IDX[b] for b in below('wrist.L')];wHandL=(np.isin(WI,_hl)*WW).sum(1)
