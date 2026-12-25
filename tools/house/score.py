"""Composes the soundtrack of the house story: every sound is made here by maths (no samples, no copyright).
96 bpm in D. 0-80 s follows the picture scene by scene, 80-120 s is a calm verse that repeats on the last page.
Run: python3 score.py out.wav   (also writes ../../house/assets/story.mp3)"""
import numpy as np, subprocess, sys, os
from scipy.signal import lfilter, butter, fftconvolve, sosfilt
from scipy.io import wavfile
SR=44100; rng=np.random.default_rng(11); BPM=96; B=60/BPM; END=120.0; N=int(END*SR); TAIL=SR*4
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
def dag(v=1): t=T(.6); y=np.sin(2*np.pi*np.cumsum(58+88*np.exp(-t*24))/SR)*np.exp(-t*6.4)+low(nz(len(t)),900)*np.exp(-t*70)*1.1; return v*np.tanh(y*1.7)*.85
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
def bird(t0,kind,g,pan):
    for i in range(rng.integers(2,5)):
        d=(.07,.11,.05)[kind]; t=T(d); a,b=((3300,4500),(4700,3500),(2700,3200))[kind]; s=np.sin(2*np.pi*np.cumsum(a+(b-a)*(t/d)+240*np.sin(2*np.pi*38*t))/SR)*np.sin(np.pi*t/d)**1.4; put(s,t0+i*(.13,.17,.085)[kind],g,pan,.7)
def horn(t0,d,m,g,pan):
    t=T(d); fr=f(m)*(1-.035*(t/d)**3); ph=2*np.pi*np.cumsum(fr)/SR; y=sum(np.sin(k*ph)*a for k,a in((1,.7),(2,1),(3,.8),(4,.45),(5,.4),(6,.2),(7,.14))); put(y*np.minimum(1,t*70)*np.minimum(1,(d-t)*45)*.3,t0,g,pan,.25)
def auto(t0,d,g):
    n=int(d*SR); t=np.arange(n)/SR; rate=17+15*np.clip(t/d*1.4,0,1); ph=np.cumsum(rate)/SR; im=np.diff(np.floor(ph),prepend=0)>0; e=np.zeros(n); e[im]=rng.uniform(.7,1.2,im.sum()); e=lfilter([1],[1,-np.exp(-1/(.011*SR))],e)
    y=band(nz(n),90,900)*e*1.5+low(e-e.mean(),260)*1.3; put(y*np.minimum(1,t*5)*(1-t/d)**1.5,t0,g,-.45+1.35*t/d,.15)
def creak(t0,d,g,pan,base):
    n=int(d*SR); t=np.arange(n)/SR; r=base*(1+.5*np.sin(np.pi*t/d)+.12*np.sin(2*np.pi*2.7*t)+.06*np.sin(2*np.pi*7.1*t)); ph=np.cumsum(r)/SR; x=np.zeros(n); im=np.diff(np.floor(ph),prepend=0)>0; x[im]=rng.uniform(.6,1.3,im.sum()); y=0
    for fr,q,a in((540,14,1),(910,18,.9),(1480,22,.7),(2350,26,.45)): w=2*np.pi*fr/SR; R=np.exp(-w/(2*q)); y=y+a*lfilter([1-R],[1,-2*R*np.cos(w),R*R],x)
    put(y/np.abs(y).max()*np.sin(np.pi*np.clip(t/d,0,1))**.7*(.75+.25*np.sin(2*np.pi*1.7*t)),t0,g,pan,.45)
def clunk(t0,g,pan=0): t=T(.4); put((np.sin(2*np.pi*142*t)*np.exp(-t*22)+.5*np.sin(2*np.pi*1210*t)*np.exp(-t*40)+.35*np.sin(2*np.pi*1930*t)*np.exp(-t*55)+low(nz(len(t)),1600)*np.exp(-t*90)),t0,g,pan,.4)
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
D_,G_,A_,Bm=(50,57,62,66),(55,59,62,67),(57,61,64,69),(47,54,59,62)
def drone(a,b,g=.1):
    i=a
    while i<b:
        for j,m in enumerate((45,50,50,38)): put(pluck(m,min(5,(b-i)*B+2.4),.55,.9985),(i+j*.5)*B,g,(-.5,.3,-.2,.5)[j],.3)
        i+=2
# the tune everybody hums: 4 + 4 bars
T1=[(78,.75,.95),(76,.25,.75),(74,.5,.85),(71,.5,.8),(74,1,.95),(69,1,.8), (71,.5,.8),(74,.5,.85),(76,.5,.9),(78,.5,.95),(76,2,.9),
    (79,.75,1),(78,.25,.8),(76,.5,.85),(74,.5,.85),(78,1,.95),(71,1,.8), (69,.5,.8),(71,.5,.8),(74,.5,.88),(76,.5,.88),(74,2,.95)]
T2=[(81,1,1),(78,.5,.85),(79,.5,.88),(81,1,1),(83,1,1), (81,.5,.95),(79,.5,.88),(78,.5,.88),(76,.5,.82),(78,2,.95),
    (79,.5,.95),(78,.5,.9),(76,.5,.85),(74,.5,.85),(76,1,.92),(73,1,.8), (74,1.5,.95),(76,.5,.8),(74,2,.95)]
C1=[(D_,4),(A_,4),(G_,2),(Bm,2),(A_,2),(D_,2)]; C2=[(D_,2),(G_,2),(D_,4),(G_,2),(A_,2),(D_,4)]
def beats(ph,a,b):
    o=[];i=0
    for n in ph:
        if a<=i<b: o.append(n)
        i+=n[1]
    return o
def comp(ch,b0,gp=.017,ga=.13):
    b=b0
    for c,d in ch: pad(c,b*B,d*B,gp); arp(c,b,ga,int(d*2)) if ga else None; b+=d
for ph in(T1,T2): assert sum(b for _,b,_ in ph)==16
# ==== 1. street, morning (0-5 s)
drone(0,64); horn(.30,.17,66,.5,-.5); horn(.56,.24,66,.55,-.45); auto(.75,3.6,.5)
for t0,k,p in((.2,0,.5),(1.1,2,-.6),(1.9,1,.3),(2.8,0,-.3),(3.7,2,.6),(4.3,1,-.5),(5.6,0,.4),(7.2,1,-.6),(9.3,2,.5),(11.2,0,-.2)): bird(t0,k,.05,p)
pad(D_,0,5,.02); put(temple(74,.55),0,.16,0,.8)
sant([(None,1,0),(69,.5,.6),(71,.5,.65),(74,1,.8),(76,.5,.7),(78,.5,.75),(76,1,.8),(74,.5,.7),(71,.5,.7),(74,2,.85)],0,.28)
for i,m in enumerate((69,71,74,76)): put(santoor(m,1.2,.6+.1*i),(7+i*.25)*B,.24,0,.5)
# ==== 2. flowers go up (5-12.5 s)
comp([(D_,4),(A_,4),(G_,2),(Bm,2)],8,.015,.085); sant(beats(T1,0,12),8,.33); tabla(8,3,.95)
for t0,p in((5.6,-.5),(7.4,-.2),(8.9,.4),(10.1,.6)): chimes(t0,9,True,.035,p)
clunk(6.62,.34,-.1); put(dag(.9),6.62,.4,0,.3); chimes(6.7,14,False,.05)
# ==== 3. the gate (12.5-17.5 s)
pad(A_,12.5,2.5,.02); pad((55,62,64,69),15,2.5,.024); put(dha(),12.5,.3,0,.3); put(temple(69,.8),12.5,.22,0,.8)
clunk(13.55,.5,.05); creak(13.72,1.05,.2,-.25,46); creak(14.55,1.2,.17,.25,58); clunk(15.75,.28,.3)
for i,(t0,m) in enumerate(((13.75,76),(14.375,78),(15,81),(15.625,86),(16.25,90))): put(temple(m,.5),t0,.12,(-.3,.3)[i%2],.9)
arp((57,61,64,69),22,.09,4); arp((55,62,64,69),24,.1,8); put(swell(1.9,300,6500),15.55,.16,0,.4); chimes(16.7,16,True,.05); put(flute([(69,.5,.7),(71,.5,.8),(74,.5,.85),(76,.5,.9)]),26*B,.17,.08,.6)
# ==== 4. inside, the invitation (17.5-27.5 s)
comp(C1,28,.02,.135); put(flute(T1),28*B,.2,.06,.6); tabla(28,4,1); put(dag(.8),17.5,.3,0,.3)
for m,b in((86,30),(81,33),(83,34.5),(86,38),(88,39)): put(santoor(m,2.3,.7),b*B,.2,-.3,.6)
# ==== 5. into the light (27.5-30 s)
pad(G_,27.5,1.25,.022); pad(A_,28.75,1.3,.026)
run=[62,66,69,71,74,76,78,81,83,86,88,90,93,95,98]
for i,m in enumerate(run): put(santoor(m,1.8,.5+.03*i),27.7+i*.14,.22,-.4+.8*i/14,.7)
put(swell(2.4,250,8000),27.55,.24,0,.5); chimes(29.9,20,False,.06,0,105); put(temple(74,.7),30,.18,0,.9)
# ==== 6. the couple (30-35 s)
comp([(G_,4),(Bm,2),(A_,2)],48,.024,.085); put(flute([(74,1.5,.8),(76,.5,.75),(78,2,.95),(76,.75,.85),(74,.25,.7),(73,.5,.75),(71,.5,.75),(69,1,.8),(None,1,0)]),48*B,.19,.05,.7)
for t0 in(30.6,31): chimes(t0,7,True,.03,-.3 if t0<30.8 else .3)
for b in(50,54): put(dha(.6),b*B,.22,0,.3)
# ==== 7. paath (35-40 s)
drone(56,64,.13)
for t0,v,p in((35,.9,-.2),(36.25,.55,.35),(37.5,.8,-.3),(38.75,.5,.3)): put(temple(69 if v>.7 else 74,v),t0,.24,p,.9)
for m in(50,57,62): put(harm(m,4.7,.4,.6),35,.16,0,.4)
b=56
for m,d in((74,2),(73,.5),(71,.5),(69,1),(71,.5),(69,.5),(67,.5),(66,.5),(69,2)): put(harm(m,d*B*.96,.05,.12),b*B,.34,.05,.5); b+=d
t=T(2.7); ph=2*np.pi*np.cumsum(f(62)*(1-.06*np.exp(-t*5)))/SR; put(sum(np.sin(k*ph)*a for k,a in((1,1),(2,.5),(3,.32),(4,.12)))*np.minimum(1,t/.5)*np.minimum(1,(2.7-t)/.7)*(1+.04*np.sin(2*np.pi*5*t)),35.05,.1,-.1,.8)
for q in range(8): put(bell(.8,2900 if q%2 else 3500),(56+q)*B,.06,.4 if q%2 else -.4,.6)
# ==== 8. dj night (40-45 s)
put(swell(.9,500,9000),39.1,.2,0,.3); duck=np.ones(int(5*SR)); td=np.arange(len(duck))/SR; duck=np.minimum(1,.18+1.5*np.clip((td%B)/B,0,1))
bus=np.zeros(len(duck)+SR)
def tob(s,t0,g): i=int(t0*SR); s=s[:len(bus)-i]; bus[i:i+len(s)]+=s*g
def saw(m,d,cut,dets=(-.08,.07)):
    t=T(d); y=sum(((f(m+x)*t+i*.37)%1)*2-1 for i,x in enumerate(dets)); return low(y,cut)*np.minimum(1,t*200)*np.minimum(1,(d-t)*30)/len(dets)
for h,(c,r) in enumerate(((Bm,35),(G_,31),(D_,38),(A_,33))):
    for m in c: tob(saw(m+12,2*B,2600,(-.11,.0,.1)),h*2*B,.085)
    for s in range(8): tob(np.tanh(saw(r+(12 if s%4==3 else 0),B*.23,700)*2),(h*2+s*.25)*B,.42 if s%4 else .3)
bus[:len(duck)]*=duck; bus[len(duck):]=0; put(bus,40,.95,0,.12)
for q in range(8):
    put(kick(),(64+q)*B,.52,0,.04); put(hat(.9,45),(64.5+q)*B,.5,.2,.1)
    if q%2: put(clap(),(64+q)*B,.62,.05,.3)
    for s in range(4): put(hat(.35),(64+q+s*.25)*B,.4,-.3,.1)
hook=[(78,.5),(78,.25),(76,.25),(74,.5),(71,.5),(74,.5),(76,.5),(74,.5),(71,.5), (69,.5),(74,.25),(76,.25),(78,.5),(76,.5),(76,.5),(73,.5),(76,.5),(78,.5)]
b=64
for m,d in hook:
    y=saw(m,min(d*B*1.1,.42),5200,(-.09,.0,.1)); t=np.arange(len(y))/SR; put(y*np.exp(-t*3.6),b*B,.6,-.12,.4); put(y*np.exp(-t*5),(b+.75)*B,.16,.5,.5); b+=d
for s in(28,30,31): put(clap(.7),(64+s*.25)*B,.25,-.2,.3)
# ==== 9. bandoli (45-50 s)
dhol(72,2,.95); comp([(D_,4),(G_,2),(A_,2)],72,.016,0); sant([(78,.5,1),(79,.25,.8),(78,.25,.8),(76,.5,.85),(74,.5,.85),(76,.5,.9),(74,.25,.8),(73,.25,.75),(71,.5,.85),(69,.5,.8),(71,.5,.85),(74,.5,.9),(76,.5,.9),(79,.5,.95),(78,.5,.9),(76,.5,.88),(73,.5,.82),(76,.5,.9)],72,.42)
b=72
for m,d in((62,1),(66,1),(69,2),(67,1),(71,1),(69,1),(64,1)): put(harm(m,d*B*.9,.03,.1),b*B,.22,-.25,.35); b+=d
# ==== 10. barat (50-55 s)
dhol(80,2,1.12,(0,3,6,8,10,11,14)); mel=beats(T1,8,16)
put(brass([(m,d,v*.95) for m,d,v in mel]),80*B,.42,.12,.35); put(brass([(m-5 if m in(79,74,76) else m-3 if m!=69 else 66,d,v*.7) for m,d,v in mel]),80*B,.27,-.3,.35); put(brass([(55,2,.7),(59,2,.7),(57,2,.7),(50,1.5,.75),(None,.5,0)]),80*B,.28,-.05,.3)
comp([(G_,2),(Bm,2),(A_,2),(D_,2)],80,.014,0)
for q in range(8): put(hat(1.2,16),(80+q)*B,.12,.35,.3)
for i in range(1,10,2): put(whistle(),49.1+i*.55,.05,(-.5,.5)[i%4>1],.5); put(boom(),49.6+i*.55,.15,(-.5,.5)[i%4>1],.5)
# ==== 11. the wedding (55-62.5 s)
comp([(D_,4),(G_,2),(D_,2),(A_,2),(D_,2)],88,.024,.075); drone(88,100,.09); tabla(88,3,.62)
put(shehnai([(74,.92,.8),(76,.08,.7),(78,.92,.9),(79,.08,.8),(79,1,.95),(81,1,1),(83,.5,1),(81,.5,.95),(79,.5,.9),(78,.5,.88),(81,2,1),(79,.5,.95),(78,.5,.9),(76,.5,.85),(74,.5,.85),(78,.42,.92),(79,.08,.8),(76,.5,.85),(74,1,.9)]),88*B,.28,.05,.65)
for i,t0 in enumerate((55,57.5,60)): put(temple((74,69,74)[i],.7),t0,.17,(-.3,.3,0)[i],.9); chimes(t0+.5,12,False,.028,(.4,-.4,0)[i])
# ==== 12. reception (62.5-67.5 s)
comp([(G_,4),(D_,2),(A_,2)],100,.02,.1); m2=[(81,1,.95),(78,.5,.82),(79,.5,.86),(81,1,.95),(83,1,.95),(81,.5,.9),(79,.5,.85),(78,.5,.85),(74,.5,.8),(76,2,.9)]
put(flute(m2),100*B,.17,.08,.55); sant(m2,100,.2)
for q in range(8):
    put(kick(.7),(100+q)*B,.34,0,.08) if q%2==0 else put(clap(.8),(100+q)*B,.24,.05,.35)
    put(hat(.7,50),(100.5+q)*B,.14,.25,.15); r=(43,43,43,43,38,38,45,45)[q]
    for s in(0,.75): put(pluck(r,.7,.4,.992),(100+q+s)*B,.3,-.05,.1)
tabla(100,2,.5)
# ==== 13. up into the sky (67.5-70 s)
pad(A_,67.5,2.5,.028); put(swell(2.45,220,9000),67.55,.3,0,.5)
for i,m in enumerate(run): put(santoor(m,1.6,.45+.03*i),67.7+i*.15,.17,.4-.8*i/14,.7)
for i in range(20): put(dag(.35+.03*i) if i%2==0 else tili(.3+.035*i),67.5+2.5*(1-(1-i/20)**1.25),.24,0,.3)
# ==== 14. finale under the fireworks (70-80 s)
comp(C1,112,.024,.09); put(brass([(m,d,v*.85) for m,d,v in T1]),112*B,.29,-.2,.4); put(flute([(m,d,v) for m,d,v in T1]),112*B,.17,.15,.55); sant(T1,112,.26); dhol(112,4,.92); put(temple(74,1),70,.26,0,.9); chimes(70,22,False,.06,0,105)
b=112
for c,d in C1: put(brass([(c[0],d,.62)]),b*B,.13,0,.3); b+=d
for i in range(0,19,2): put(whistle(),67.7+i*.62,.045,(-.6,.6)[i%4>1],.5); put(boom(1 if i%4==0 else .75),68.2+i*.62,.15,(-.6,.6)[i%4>1],.55)
# ==== 15. last page: a calm verse that repeats (80-120 s)
drone(128,190); put(temple(74,.6),80,.16,0,.9)
for k,(ph,ch,who) in enumerate(((T1,C1,'f'),(T2,C2,'f'),(T1,C1,'s'),(T2,C2,'fs'))):
    b=128+k*16; comp(ch,b,.021,.135); tabla(b,4,.8 if k else .6)
    if 'f' in who: put(flute(ph),b*B,.19,.06,.6)
    if 's' in who: sant(ph,b,.32 if who=='s' else .18)
for m,b in((86,130),(81,134),(83,138),(86,142),(90,146),(88,150),(86,158),(90,178),(93,182),(86,190)): put(santoor(m,2.4,.65),b*B,.18,-.3,.6)
for i,m in enumerate((69,71,74,76)): put(santoor(m,1.2,.55),(191+i*.25)*B,.2,0,.5)
# ==== room, balance, file
L=int(2.4*SR); t=np.arange(L)/SR; out=mix['dry'].copy()
for c in(0,1):
    ir=band(nz(L)*np.exp(-t*2.8),250,5600,1); ir/=np.sqrt((ir**2).sum()); out[:,c]+=.62*fftconvolve(mix['wet'][:,c],ir)[:N+TAIL]
out=out[:N]
g=np.ones(N); tt=np.arange(N)/SR; g*=np.interp(tt,[0,4.5,5,12.4,12.6,17.4,17.6,27.5,30,34.9,35.1,39.9,40,45,55,55.1,62.4,62.6,67.5,70,80,80.1,120],[1.15,1.15,1.1,1.1,1.2,1.2,1.05,1.05,1.2,1.2,1.25,1.25,.86,.84,.8,1.1,1.1,.95,.95,.84,.86,1.05,1.05]); out*=g[:,None]
out=high(out.T,28).T; out[:300]*=np.linspace(0,1,300)[:,None]; out[-3500:]*=np.linspace(1,0,3500)[:,None]
out=out/np.percentile(np.abs(out),99.9); out=np.tanh(out*.85); out*=.74/np.abs(out).max()   # headroom, so small speakers do not crackle
w=sys.argv[1]; wavfile.write(w,SR,(out*32767).astype(np.int16)); here=os.path.dirname(os.path.abspath(__file__))
subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-b:a','128k',here+'/../../house/assets/story.mp3'],check=True)
for a,b in((0,5),(5,12.5),(12.5,17.5),(17.5,27.5),(27.5,30),(30,35),(35,40),(40,45),(45,50),(50,55),(55,62.5),(62.5,67.5),(67.5,70),(70,80),(80,120)):
    x=out[int(a*SR):int(b*SR)]; print(f'{a:5}-{b:<5} loudness {20*np.log10(np.sqrt((x**2).mean())+1e-9):6.1f} dB  peak {np.abs(x).max():.2f}')
