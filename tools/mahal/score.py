"""Composes the music of the Sheesh Mahal film: every sound is made here by maths (no samples, no copyright).
100 bpm, raga Yaman on D (Sa = D). It follows the rooms of story.js; in the seven circles every round sounds one note
of the scale, Sa Re Ga Ma Pa Dha Ni, and the high Sa comes when the two flames become one.
Run: python3 score.py out.wav"""
import numpy as np, sys
from scipy.signal import lfilter, butter, fftconvolve, sosfilt
from scipy.io import wavfile
SR=44100; rng=np.random.default_rng(27); BPM=100; B=60/BPM; END=90.0; N=int(END*SR); TAIL=SR*4
mix={k:np.zeros((N+TAIL,2)) for k in('dry','wet')}
f=lambda m:440*2**((np.asarray(m,float)-69)/12)
T=lambda d:np.arange(int(d*SR))/SR
nz=lambda n:rng.normal(size=n)
def band(x,lo,hi,o=2): return sosfilt(butter(o,[lo/(SR/2),min(.99,hi/(SR/2))],'band',output='sos'),x)
def low(x,c,o=2): return sosfilt(butter(o,c/(SR/2),output='sos'),x)
def high(x,c,o=2): return sosfilt(butter(o,c/(SR/2),'high',output='sos'),x)
def put(s,t,g=1,pan=0,wet=.3):
    i=int(max(0,t)*SR); s=s[:max(0,N+TAIL-i)]
    if not len(s): return
    p=np.broadcast_to(np.asarray(pan,float)[:len(s)] if np.ndim(pan) else pan,(len(s),))
    st=np.stack([s*np.cos((p+1)*np.pi/4),s*np.sin((p+1)*np.pi/4)],1)*g
    mix['dry'][i:i+len(s)]+=st; mix['wet'][i:i+len(s)]+=st*wet
# ---- instruments
def pluck(m,d,bright=.5,damp=.996):
    fr=f(m); P=SR/fr-.5; p=int(P); fr_=P-p; n=int(d*SR)
    e=np.zeros(n); b=rng.uniform(-1,1,p); b=lfilter([bright],[1,bright-1],b); e[:p]=b-b.mean()
    a=np.zeros(p+3); a[0]=1; c=damp*.5; a[p]-=c*(1-fr_); a[p+1]-=c; a[p+2]-=c*fr_
    y=lfilter([1],a,e); y*=np.minimum(1,np.linspace(d*12,0,n)); return y/np.abs(y).max()
def santoor(m,d=2.0,v=1):
    t=T(d); fr=f(m); y=0
    for k,a,dc in((1,1,2.4),(2.003,.5,3.4),(3.01,.28,4.8),(4.03,.18,6.4),(5.06,.1,8.5),(6.8,.06,14)):
        for dt in(-.0009,.0009): y=y+a*np.exp(-dc*t)*np.sin(2*np.pi*fr*k*(1+dt)*t+rng.uniform(0,6))
    return (y+np.exp(-t*170)*nz(len(t))*.45)*v*.3*np.minimum(1,(d-t)*20)
def line(notes,glide=16,rise=45):
    """pitch and loudness curves of one breath: (midi, beats, loudness)"""
    tot=sum(b for _,b,_ in notes)*B; n=int((tot+.45)*SR); p=np.zeros(n); e=np.zeros(n); i=0
    for m,b,v in notes:
        k=int(b*B*SR); p[i:i+k]=m or p[i-1]; e[i:i+k]=v if m else 0; e[i:i+int(.022*SR)]*=.72; i+=k
    p[i:]=p[i-1]; sm=lambda x,ms:lfilter([1-np.exp(-1/(ms*SR/1000))],[1,-np.exp(-1/(ms*SR/1000))],x-x[0])+x[0]
    return sm(sm(p,glide),glide),sm(sm(np.r_[0,e[1:]],rise),28),sm,np.arange(n)/SR
def flute(notes):
    p,e,sm,t=line(notes); p=p+.16*np.sin(2*np.pi*5.1*t)*np.clip(sm(e,300)*1.3,0,1); ph=2*np.pi*np.cumsum(f(p))/SR
    y=np.sin(ph)+.28*np.sin(2*ph)+.1*np.sin(3*ph)+.03*np.sin(4*ph)+band(nz(len(t)),1500,5200)*.12
    return y*e*(1+.06*np.sin(2*np.pi*5.1*t+1))
def shehnai(notes):
    p,e,sm,t=line(notes,24,30); p=p+.2*np.sin(2*np.pi*5.6*t)*np.clip(sm(e,260)*1.3,0,1)**2; fr=f(p); ph=2*np.pi*np.cumsum(fr)/SR; y=0
    for k in range(1,15):
        h=fr*k; w=np.exp(-((h-1150)/520)**2)+.55*np.exp(-((h-2900)/850)**2)+.3*np.exp(-h/1500)
        y=y+w*np.sin(k*ph+k*.7)*(.35+.65*e if k>4 else 1)
    return y*e*.42*(1+.05*np.sin(2*np.pi*5.6*t))
def brass(notes,det=0):
    p,e,sm,t=line(notes,9,22); y=0
    for dt in(-.07,.0,.08):
        ph=2*np.pi*np.cumsum(f(p+dt+det+.1*np.sin(2*np.pi*(5+dt*4)*t)*np.clip(sm(e,250),0,1)))/SR
        for k in range(1,15): y=y+np.sin(k*ph+dt*40)/k*np.exp(-k*np.clip(1.15-e,0,2)*.42)
    return y*e*.24
def harm(m,d,a=.12,r=.25):
    t=T(d+r); env=np.minimum(1,t/a)*np.minimum(1,(d+r-t)/r)*(1+.05*np.sin(2*np.pi*4.3*t)); y=0
    for o,g in((0,1),(-12,.55),(12,.22)):
        for dt in(-.0013,.0012):
            for k in range(1,9): y=y+g*np.sin(2*np.pi*f(m+o)*k*(1+dt)*t+k*dt*900)/k**1.15
    return y*env*.12
def pad(ch,t0,d,g=.017):
    t=T(d+1.2); env=np.clip(t/.7,0,1)*np.clip((d+1.2-t)/1.2,0,1)
    for q,m in enumerate(ch):
        y=sum(np.sin(2*np.pi*f(m)*k*(1+dt)*t+q+k+dt*900)/k**1.8 for k in range(1,6) for dt in(-.0018,.0016)); put(y*env,t0,g,(-.6,.6,-.3,.3)[q%4],.5)
def dha(v=1): t=T(.7); return v*np.sin(2*np.pi*np.cumsum(73+55*np.exp(-t*26)+10*np.exp(-t*5))/SR)*np.exp(-t*6.5)*1.1
def na(v=1,fr=587,dc=16):
    t=T(.45); return v*(sum(a*np.sin(2*np.pi*fr*k*t)*np.exp(-dc*(.6+.4*k)*t) for k,a in((1,.8),(2.01,.6),(3.02,.3)))+nz(len(t))*np.exp(-t*260)*.5)
def te(v=1): t=T(.09); return v*band(nz(len(t)),700,3200)*np.exp(-t*60)*2.4
def bell(v=1,fr=3400): t=T(.5); return v*sum(np.sin(2*np.pi*fr*k*t+k)*np.exp(-t*(14+4*k)) for k in(1,1.34,1.72,2.3))/4
def temple(m=74,v=1,d=3.6):
    t=T(d); fr=f(m); return v*sum(a*np.sin(2*np.pi*fr*k*t+k)*np.exp(-t*dc) for k,a,dc in((.5,.35,.9),(1,1,1.3),(1.19,.5,1.9),(1.56,.4,2.4),(2,.55,2.8),(2.66,.3,4),(3.01,.25,5),(4.17,.16,8),(5.4,.1,12)))*.4*np.minimum(1,(d-t)*3)
def dag(v=1): t=T(.6); y=np.sin(2*np.pi*np.cumsum(55+85*np.exp(-t*24))/SR)*np.exp(-t*6.4)+low(nz(len(t)),900)*np.exp(-t*70)*1.1; return v*np.tanh(y*1.7)*.85
def tili(v=1): t=T(.2); return v*(band(nz(len(t)),1500,6500)*np.exp(-t*52)*1.5+.5*np.sin(2*np.pi*395*t)*np.exp(-t*34)+.32*np.sin(2*np.pi*640*t)*np.exp(-t*44))
def kick(v=1): t=T(.42); return v*np.tanh((np.sin(2*np.pi*np.cumsum(46+125*np.exp(-t*34))/SR)*np.exp(-t*7.5)+nz(len(t))*np.exp(-t*420)*.25)*1.6)*.8
def clap(v=1): t=T(.3); e=sum(np.where(t>=d,np.exp(-(t-d)*160),0) for d in(0,.011,.021))+np.where(t>=.03,np.exp(-(t-.03)*19),0); return v*band(nz(len(t)),850,4200)*e*.9
def hat(v=1,dc=70): t=T(.14); return v*high(nz(len(t)),7200)*np.exp(-t*dc)*.55
# ---- effects
def boom(v=1):
    t=T(2.2); c=np.where(rng.random(len(t))<.0016,rng.normal(size=len(t))*3,0); return v*(low(nz(len(t)),150,2)*np.exp(-t*3.4)*5+low(nz(len(t)),900)*np.exp(-t*16)*.9+high(c,2500)*np.exp(-((t-.55)/.42)**2)*.8)
def whistle(v=1): t=T(.5); return v*np.sin(2*np.pi*np.cumsum(900+1700*(t/.5)**.7+30*np.sin(2*np.pi*22*t))/SR)*np.minimum(1,t*9)*np.minimum(1,(.5-t)*14)*.3
def swell(d,lo=300,hi=7000,v=1):
    t=T(d); n=nz(len(t)); u=t/d; y=0
    for i,c in enumerate(np.geomspace(lo,hi,7)): y=y+band(n,c*.75,c*1.33)*np.exp(-((u*6.4-i)/1.5)**2)
    return v*y*u**1.6*np.minimum(1,(d-t)*26)
def chimes(t0,n=12,up=False,g=.05,pan=0,top=98):
    sc=[m for m in range(60,112) if (m-62)%12 in(0,2,4,7,9)]; k=[m for m in sc if m<=top][-n:]
    for i,m in enumerate(k if up else k[::-1]): t=T(1.3); put(np.sin(2*np.pi*f(m)*t)*np.exp(-t*5)+.35*np.sin(2*np.pi*f(m)*2.76*t)*np.exp(-t*11),t0+i*.045+rng.uniform(0,.012),g*(.6+.4*rng.random()),pan+rng.uniform(-.4,.4),.8)
# ---- helpers for the music
bar=lambda b:b*4*B
def sant(ph,b0,g=.3,octs=True):
    b=b0
    for m,d,v in ph:
        if m:
            put(santoor(m,2.3,v),b*B+rng.uniform(0,.006),g,-.15,.5)
            if octs: put(santoor(m-12,1.9,v*.5),b*B+.008,g*.7,.2,.5)
            if d>=1.5:
                for r in range(int(d*4)-2): put(santoor(m,1.0,v*.3*(1-r/(d*5))),(b+.5+r/4)*B,g,-.1,.5)
        b+=d
def arp(ch,b,g=.13,steps=8,up=12):
    for h in range(steps): put(santoor(ch[(0,2,1,3,2,3,1,2)[h%8]]+up,1.6,.5+.28*(h%4==0)),(b+h*.5)*B+rng.uniform(0,.008),g,.35 if h%2 else -.35,.45)
def tabla(b0,n,g=1,pat='D.NtN.dNg.NtN.dN'):
    for b in range(n):
        for s,k in enumerate(pat):
            t=(b0+b*4+s*.25+(.045 if s%2 else 0))*B+rng.uniform(0,.005)
            if k in'Dd': put(dha(),t,.27*g*(1 if k=='D' else .7),-.1,.12)
            if k in'DNd': put(na(1 if s%8==0 else .72),t,.16*g,.15,.25)
            if k in'gt': put(te(rng.uniform(.6,1)),t,.15*g,.1,.2)
        put(bell(.6),(b0+b*4)*B,.045*g,.5,.5); put(bell(.35,3900),(b0+b*4+2)*B,.045*g,-.5,.5)
def dhol(b0,n,g=1,bass=(0,3,6,8,11,14),tr=(0,2,3,4,6,7,8,10,11,12,14,15)):
    for b in range(n):
        at=lambda s:(b0+b*4+s*.25+(.055 if s%2 else 0))*B+rng.uniform(0,.004)
        for s in bass: put(dag(1 if s%8==0 else .74),at(s),.35*g,-.08,.14)
        for s in tr: put(tili(1 if s%8==4 else .66 if s%2==0 else .42),at(s),.46*g,.14,.22)
        for s in(4,12): put(clap(.8),at(s),.3*g,.3,.35)
def drone(a,b,g=.1):
    i=a
    while i<b:
        for j,m in enumerate((45,50,50,38)): put(pluck(m,min(5,(b-i)*B+2.4),.55,.9985),(i+j*.5)*B,g,(-.5,.3,-.2,.5)[j],.3)
        i+=2

# ---- new sounds
def om(m,d,g,t0,pan=0):
    """a low hummed voice"""
    t=T(d); fr=f(m)*(1+.004*np.sin(2*np.pi*4.6*t+m)); ph=2*np.pi*np.cumsum(fr)/SR; env=np.minimum(1,t/.7)*np.minimum(1,(d-t)/.9); y=0
    for k in range(1,16): h=f(m)*k; y=y+(np.exp(-((h-420)/160)**2)+.6*np.exp(-((h-820)/220)**2)+.10*np.exp(-((h-2500)/500)**2)+.12/k)*np.sin(k*ph+k)
    put(y*env*.3,t0,g,pan,.7)
def fwoom(t0,g=1):
    """a flame catching"""
    t=T(1.3); n=nz(len(t)); y=band(n,90,700)*np.exp(-((t-.10)/.16)**2)*2.6+band(n,500,2600)*np.exp(-t*5)*np.minimum(1,t*30)*.55*(1+.6*np.sin(2*np.pi*11*t+np.sin(9*t))); put(y,t0,g,0,.35)
def crackle(a,b,g):
    n=int((b-a)*SR); x=np.zeros(n); k=rng.integers(0,n,int((b-a)*15)); x[k]=rng.exponential(1,len(k))*rng.choice([-1,1],len(k)); e=np.minimum(1,np.arange(n)/SR/1.2)*np.minimum(1,(n-np.arange(n))/SR/.8)
    put(band(lfilter([1],[1,-.93],x),900,7000)*e,a,g*1.6,.1,.25); put(low(nz(n),240)*e*(1+.5*np.sin(2*np.pi*.9*np.arange(n)/SR)),a,g*.9,0,.2)
YAM=[m for m in range(90,117) if (m-62)%12 in(0,2,4,6,7,9,11)]
def shimmer(t0,n=44,g=.035,d=1.5):
    """a cloud of small mirrors in flight"""
    for q in np.sort(rng.triangular(0,d*.45,d,n)):
        m=YAM[rng.integers(len(YAM))]; t=T(.5); fr=f(m); y=(np.sin(2*np.pi*fr*t)+.5*np.sin(2*np.pi*fr*2.41*t+1)*(fr*2.41<18000))*np.exp(-t*rng.uniform(9,24)); put(y,t0+q,g*rng.uniform(.35,1),rng.uniform(-.8,.8),.75)
    put(swell(d*.62,500,8500),t0-.12,g*2.4,0,.4)
def cricket(a,b,g):
    x=a
    while x<b: t=T(.32); put(np.sin(2*np.pi*4350*t)*np.clip(np.sin(2*np.pi*27*t),0,1)**2*np.sin(np.pi*t/.32),x,g,rng.uniform(-.8,.8),.5); x+=rng.uniform(.42,.75)
def run_up(t0,ms,step,g,v0=.45): [put(santoor(m,1.8,v0+.03*i),t0+i*step,g,-.4+.8*i/len(ms),.7) for i,m in enumerate(ms)]
bt=lambda b:b*B
# ---- the tune: Ni Re Ga ... in Yaman
D,E,BM,A,FM=(50,57,62,66),(52,59,64,68),(47,54,59,62),(57,61,64,69),(54,57,61,66)
t1=[(73,.5,.8),(76,.5,.82),(78,1.5,.95),(76,.5,.8),(78,.5,.85),(80,.5,.9)]
t2=[(81,1.5,1),(80,.25,.8),(78,.25,.8),(80,.5,.88),(78,.5,.85),(76,1,.85)]
t3=[(78,.5,.88),(80,.5,.9),(83,1,1),(85,.5,.95),(83,.5,.9),(81,1,.92)]
t4=[(80,.5,.9),(78,.5,.86),(76,.5,.84),(73,.5,.8),(74,2,.95)]
t5=[(81,.5,.9),(83,.5,.92),(85,1,.98),(86,1.5,1),(85,.5,.9)]
t6=[(83,.5,.92),(85,.5,.95),(83,.5,.9),(81,.5,.88),(80,.5,.86),(81,.5,.9),(78,1,.92)]
t7=[(76,.5,.85),(78,.5,.88),(80,.5,.9),(83,.5,.95),(81,1,.95),(78,1,.9)]
t8=[(76,.5,.88),(78,.25,.82),(76,.25,.8),(73,.5,.8),(76,.5,.85),(74,2,.95)]
SCALE=[74,76,78,80,81,83,85]
def under(ph):
    """the second voice: two steps lower in the scale"""
    s=sorted(m for o in(-24,-12,0,12) for m in [x+o for x in SCALE]); return [(s[s.index(m)-2] if m else None,d,v*.85) for m,d,v in ph]
def chords(ch,b0,gp=.018,ga=.1):
    b=b0
    for c,d in ch: pad(c,b*B,d*B,gp); arp(c,b,ga,int(d*2)) if ga else None; b+=d
def lead(ph,b0,who,g=1):
    if 'f' in who: put(flute(ph),b0*B,.2*g,.06,.6)
    if 's' in who: sant(ph,b0,.3*g)
    if 'h' in who:
        b=b0
        for m,d,v in ph: put(harm(m,d*B*.96,.05,.12),b*B,.3*g*v,-.1,.45); b+=d
    if 'n' in who: put(shehnai(ph),b0*B,.27*g,.05,.55)
    if 'b' in who: put(brass(ph),b0*B,.4*g,.12,.35)
def strings(ch,b0,g=.05):
    b=b0
    for c,d in ch:
        t=T(d*B+.7); env=np.clip(t/.35,0,1)*np.clip((d*B+.7-t)/.7,0,1)
        for q,m in enumerate(c[1:]+(c[1]+12,)):
            y=0
            for x in(-.09,.03,.10): ph=2*np.pi*np.cumsum(f(m+x+.12*np.sin(2*np.pi*(5+x*3)*t+q)))/SR; y=y+sum(np.sin(k*ph+k*q)/k*np.exp(-k*.16) for k in range(1,12))
            put(y*env*.3,b*B,g,(-.7,.7,-.35,.35)[q%4],.6)
        b+=d
rooms=dict(front=0,ganesh=16,peacocks=28,lotus=44,ball=56,umbrella=68,horse=80,circles=92,chandelier=108,last=120)
for k,b in rooms.items():
    if b and k!='chandelier': shimmer(b*B-.62,46 if k not in('lotus','circles') else 30,.034 if k not in('lotus','circles') else .024)
drone(0,56,.085); drone(68,92,.05); drone(92,108,.12); drone(108,146,.075)
# ==== the dark palace, one spark, the lamp (0-9.6 s)
cricket(0,3.3,.010); t=T(5.2); put(low(nz(len(t)),420)*np.sin(np.pi*np.clip(t/5.2,0,1))*(1+.4*np.sin(2*np.pi*.35*t)),0,.10,0,.5)
put(flute([(69,1,.55),(73,.5,.6),(76,1.5,.75),(74,2,.7)]),bt(.4),.15,-.1,.9)
for i in range(15): m=YAM[::-1][min(len(YAM)-1,i)]; t=T(1.1); put(np.sin(2*np.pi*f(m-3 if m-3 in YAM else m)*t)*np.exp(-t*7),1.72+i*.128,.030+.0016*i,.5*np.sin(i*.9),.9)
LIT=6*B+.05
fwoom(LIT,.42); put(dha(.8),LIT,.28,0,.3); put(temple(74,.8),LIT,.22,0,.9); run_up(LIT+.28,[62,66,69,73,76,78,80,81,83,85,88,90,92,93],.075,.19); shimmer(LIT+.25,60,.040,2.2)
pad(D,LIT+.2,2.6,.024); chords([(A,2),(E,2)],12,.022,.10); arp(D,8,.10,8)
lead(t1+t2,8,'f'); sant(t1+t2,8,.16,False); tabla(12,1,.45)
# ==== Ganesh (9.6-16.8)
for b,v in((16,1),(20,.6),(24,.8)): put(temple(69 if b!=20 else 74,v),bt(b),.24,(-.2,.3,-.3)[b//4-4],.9)
om(38,bt(12)-.2,.10,bt(16)); om(50,bt(12)-.2,.085,bt(16),-.3); om(57,bt(12)-.2,.06,bt(16),.3)
chords([(BM,4),(A,2),(D,2),(A,2),(D,2)],16,.020,.085); lead(t3+t4+t8,16,'s',1.0); lead(t3+t4+t8,16,'h',.55); tabla(16,3,.85)
for q in range(12): put(bell(.8,2900 if q%2 else 3500),bt(16+q),.05,.4 if q%2 else -.4,.6)
# ==== two flames, two voices (16.8-26.4)
chords([(BM,4),(E,2),(FM,2),(E,2),(D,2),(A,2),(D,2)],28,.022,.115); lead(t5+t6+t7+t8,28,'f',1.05); fwoom(bt(28)+1.36,.20); put(temple(81,.5),bt(28)+1.4,.14,.3,.9)
v2=under(t5+t6+t7+t8); y=low(shehnai([(None,3,0)]+v2[3:]),2300); put(y,bt(28),.21,-.35,.65); tabla(28,4,1.0); put(dag(.7),bt(28),.3,0,.3)
strings([(BM,4),(E,2),(FM,2),(E,2),(D,2),(A,2),(D,2)],28,.022)
# ==== Paath (26.4-33.6)
t=T(2.9); ph=2*np.pi*np.cumsum(f(62)*(1-.06*np.exp(-t*5)))/SR; put(sum(np.sin(k*ph)*a for k,a in((1,1),(2,.5),(3,.32),(4,.12)))*np.minimum(1,t/.5)*np.minimum(1,(2.9-t)/.7)*(1+.04*np.sin(2*np.pi*5*t)),bt(44)+.1,.13,-.1,.9)
for m in(50,57,62): put(harm(m,7.0,.4,.6),bt(44),.13,0,.4)
lead([(73,1,.75),(76,1,.8),(78,2,.95)]+[(78,.5,.85),(80,.5,.85),(83,1,.95),(81,2,.9)]+t4,44,'h',1.15)
for b,v in((44,.9),(48,.6),(52,.8)): put(temple(69,v),bt(b),.22,-.2,.9)
for q in range(24): put(bell(.8 if q%2==0 else .4,3500 if q%4==0 else 2900),bt(44+q*.5),.055,.4 if q%2 else -.4,.6)
for b in(46,48,50,52,54): put(dha(.55),bt(b),.22,0,.2)
# ==== DJ night (33.6-40.8)
put(swell(1.3,400,9500),bt(56)-1.3,.26,0,.3); L_=int(bt(12)*SR); td=np.arange(L_)/SR; duck=np.minimum(1,.16+1.55*np.clip((td%B)/B,0,1)); bus=np.zeros(L_+SR)
def tob(s,t0,g): i=int(t0*SR); s=s[:len(bus)-i]; bus[i:i+len(s)]+=s*g
def saw(m,d,cut,dets=(-.08,.07)):
    t=T(d); y=sum(((f(m+x)*t+i*.37)%1)*2-1 for i,x in enumerate(dets)); return low(y,cut)*np.minimum(1,t*200)*np.minimum(1,(d-t)*30)/len(dets)
for h,(c,r) in enumerate(((D,38),(D,38),(E,40),(E,40),(BM,35),(A,33))):
    for m in c: tob(saw(m+12,2*B,2700,(-.11,.0,.1)),h*2*B,.085)
    for s in range(8): tob(np.tanh(saw(r+(12 if s%4==3 else 0),B*.23,720)*2),(h*2+s*.25)*B,.44 if s%4 else .3)
bus[:L_]*=duck; bus[L_:]=0; put(bus,bt(56),.95,0,.12)
for q in range(12):
    put(kick(),bt(56+q),.54,0,.04); put(hat(.9,45),bt(56.5+q),.5,.2,.1)
    if q%2: put(clap(),bt(56+q),.62,.05,.3)
    for s in range(4): put(hat(.35),bt(56+q+s*.25),.4,-.3,.1)
hook=[(78,.5),(78,.25),(80,.25),(81,.5),(80,.5),(78,.5),(76,.5),(78,.5),(76,.5), (80,.5),(80,.25),(81,.25),(83,.5),(81,.5),(80,.5),(78,.5),(80,.5),(78,.5), (81,.5),(83,.25),(81,.25),(80,.5),(78,.5),(76,.25),(78,.25),(76,.25),(73,.25),(74,1)]
b=56
for m,d in hook:
    y=saw(m,min(d*B*1.1,.42),5200,(-.09,.0,.1)); t=np.arange(len(y))/SR; put(y*np.exp(-t*3.6),b*B,.6,-.12,.4); put(santoor(m,1.2,.8),b*B,.22,.2,.4); put(y*np.exp(-t*5),(b+.75)*B,.16,.5,.5); b+=d
for s in range(8): put(clap(.4+.06*s),bt(66+s*.25),.24,-.2+.05*s,.3)
# ==== Bandoli (40.8-48): shehnai and dhol
dhol(68,3,1.0); chords([(BM,4),(E,2),(FM,2),(A,2),(D,2)],68,.017,0)
lead([(80,.06,.7),(81,.44,.9),(83,.5,.92),(85,1,.98),(86,1.5,1),(85,.5,.9)]+t6+t8,68,'n',1.25); lead(under(t5+t6+t8),68,'h',.5)
for q in range(24): put(bell(.7,4200 if q%2 else 3700),bt(68+q*.5),.045,.5 if q%2 else -.5,.4)
for q in range(1,12,2): put(clap(.8),bt(68+q),.22,.35,.4)
# ==== Barat (48-55.2): the brass band
for i in range(12): put(tili(.4+.05*i),bt(79)+i*B/12,.3,.1,.25)
dhol(80,3,1.12,(0,3,6,8,10,11,14)); m3=t1+t2+t4; put(brass([(m,d,v*.97) for m,d,v in m3]),bt(80),.42,.12,.35); put(brass([(m,d,v*.8) for m,d,v in under(m3)]),bt(80),.29,-.3,.35)
put(brass([(50,2,.7),(57,2,.7),(57,2,.7),(52,2,.7),(57,2,.7),(50,1.5,.75),(None,.5,0)]),bt(80),.28,-.05,.3); chords([(D,4),(A,2),(E,2),(A,2),(D,2)],80,.014,0)
for q in range(12): put(hat(1.2,16),bt(80+q),.12,.35,.3)
for i,t0 in enumerate((48.4,50.1,51.8,53.3)): put(whistle(),t0,.05,(-.5,.5)[i%2],.5); put(boom(),t0+.5,.15,(-.5,.5)[i%2],.5)
# ==== seven circles, seven notes (55.2-64.8)
crackle(bt(92)-.2,bt(107.6),.30); om(38,bt(15),.10,bt(92)+.3); om(50,bt(14),.07,bt(93),-.2)
for i,m in enumerate(SCALE):
    b=93+2*i; put(temple(m,.95),bt(b),.24 if i in(0,4) else .13,(-.35,.35)[i%2],.9); put(santoor(m,2.4,1),bt(b),.36,(.3,-.3)[i%2],.7); put(santoor(m+12,1.8,.5),bt(b)+.03,.2,(-.4,.4)[i%2],.8)
    d=bt(107.2)-bt(b); h=harm((50,64,54,68,57,71,73)[i],d,.25,.35); put(low(h,1700)*np.linspace(.75,1.3,len(h)),bt(b),(.13,.10,.12,.09,.12,.085,.08)[i],(-.5,.5,-.25,.25,0,.6,-.6)[i],.6); put(dha(.7+.05*i),bt(b),.27,0,.25); put(dha(.4+.05*i),bt(b+1),.18,0,.25)
    if i>=3: put(dha(.35),bt(b+.5),.16,0,.2); put(dha(.4),bt(b+1.5),.18,0,.2)
    if i>=5: [put(na(.5),bt(b+q*.25),.12,.2,.3) for q in range(8)]
put(swell(1.9,250,9500),bt(107)-1.75,.30,0,.5)
put(temple(86,1),bt(107),.26,0,.95); put(santoor(86,2.6,1),bt(107),.42,0,.8); put(santoor(98,2,.6),bt(107)+.02,.2,.2,.9)
# ==== Reception (64.8-72): every light on
b0=108; put(boom(1.1),bt(b0),.24,0,.5); put(kick(),bt(b0),.4,0,.1); shimmer(bt(b0),90,.048,2.4); put(temple(74,1),bt(b0),.26,0,.9); ch=[(D,4),(E,2),(FM,2),(A,2),(D,2)]
m5=[(81,.5,.9),(83,.5,.92),(85,.5,.95),(86,2,1),(85,.5,.9)]+t6+t8; strings(ch,b0,.062); chords(ch,b0,.024,.13); lead(m5,b0,'f',1.0); lead(m5,b0,'s',.85); put(brass([(m,d,v*.75) for m,d,v in m5]),bt(b0),.20,-.25,.5); tabla(b0,3,.9); dhol(b0,3,.5)
b=b0
for c,d in ch: [put(pluck(c[0]-12 if c[0]>49 else c[0],.8,.4,.992),bt(b+q),.34,-.05,.1) for q in np.arange(0,d,1)]; b+=d
# ==== names again, all five days (72-90)
b0=120; put(temple(74,.7),bt(b0),.18,0,.9); ch=[(D,4),(A,2),(E,2),(BM,4),(A,2),(D,2)]; strings(ch,b0,.036); chords(ch,b0,.022,.125); lead(t1+t2+t3+t4,b0,'f',1.05); sant(t1+t2+t3+t4,b0,.22); tabla(b0,4,.8)
ch=[(E,2),(D,2),(A,2),(D,2)]; strings(ch,136,.034); chords(ch,136,.022,.12); lead(t7+t8,136,'f',1.0); put(low(shehnai(under(t7+t8)),2300),bt(136),.19,-.3,.65); tabla(136,2,.7)
for m,b in((86,122),(90,126),(93,130),(86,134),(88,138),(90,141)): put(santoor(m,2.4,.65),bt(b),.17,-.3,.6)
put(temple(74,.9),bt(144),.26,0,.95); put(temple(62,.8),bt(144),.2,0,.9); pad(D,bt(144),3.0,.026); strings([(D,4.2)],144,.034); run_up(bt(144)+.05,[62,66,69,74,78,81,86,90,93,98],.16,.2,.42); shimmer(bt(144)+.2,46,.026,2.6)
# ==== room, balance, file
L=int(2.4*SR); t=np.arange(L)/SR; out=mix['dry'].copy()
for c in(0,1):
    ir=band(nz(L)*np.exp(-t*2.6),250,5600,1); ir/=np.sqrt((ir**2).sum()); out[:,c]+=.62*fftconvolve(mix['wet'][:,c],ir)[:N+TAIL]
out=out[:N]; tt=np.arange(N)/SR
g=np.interp(tt,[0,3.5,3.8,9.4,9.8,16.6,17,26.2,26.8,33.3,33.6,40.7,40.8,47.9,48,55.1,55.4,62,64.6,64.8,72,72.4,86,90],[1.2,1.2,1.05,1.05,1.10,1.10,.86,.86,1.22,1.22,1.18,1.18,1.08,1.08,1.18,1.18,1.25,1.15,1.05,.90,.90,.90,.93,.95]); out*=g[:,None]
out=high(out.T,28).T; out[:300]*=np.linspace(0,1,300)[:,None]; k=int(1.6*SR); out[-k:]*=(np.cos(np.linspace(0,np.pi,k))*.5+.5)[:,None]
out=out/np.percentile(np.abs(out),99.9); out=np.tanh(out*.9); out*=.80/np.abs(out).max()
wavfile.write(sys.argv[1],SR,(out*32767).astype(np.int16))
for a,b in((0,3.6),(3.6,9.6),(9.6,16.8),(16.8,26.4),(26.4,33.6),(33.6,40.8),(40.8,48),(48,55.2),(55.2,64),(64,64.8),(64.8,72),(72,79.5),(79.5,86.4),(86.4,90)):
    x=out[int(a*SR):int(b*SR)]; print(f'{a:5}-{b:<5} loudness {20*np.log10(np.sqrt((x**2).mean())+1e-9):6.1f} dB  peak {np.abs(x).max():.2f}')
