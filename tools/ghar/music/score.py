"""Composes the music of the film of the real home (Devra Bhavan): an own tune in the Rajasthani Maand style, every sound made
here by maths (no samples, no copyright). 100 bpm, Sa = D, kaherva beat; sarangi, algoza (double flute), morchang, harmonium,
dholak, khartal, bhapang, dhol, shehnai, band; one electric part for the DJ night. The scenes start on full bars of 2.4 s.
Run: python3 score.py out.wav"""
import numpy as np, sys
from scipy.signal import lfilter, butter, fftconvolve, sosfilt
from scipy.io import wavfile
SR=44100; rng=np.random.default_rng(41); BPM=100; B=60/BPM; END=84.0; N=int(END*SR); TAIL=SR*4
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

def bird(t0,kind,g,pan):
    for i in range(rng.integers(2,5)):
        d=(.07,.11,.05)[kind]; t=T(d); a,b=((3300,4500),(4700,3500),(2700,3200))[kind]; s=np.sin(2*np.pi*np.cumsum(a+(b-a)*(t/d)+240*np.sin(2*np.pi*38*t))/SR)*np.sin(np.pi*t/d)**1.4; put(s,t0+i*(.13,.17,.085)[kind],g,pan,.7)
def creak(t0,d,g,pan,base):
    n=int(d*SR); t=np.arange(n)/SR; r=base*(1+.5*np.sin(np.pi*t/d)+.12*np.sin(2*np.pi*2.7*t)+.06*np.sin(2*np.pi*7.1*t)); ph=np.cumsum(r)/SR; x=np.zeros(n); im=np.diff(np.floor(ph),prepend=0)>0; x[im]=rng.uniform(.6,1.3,im.sum()); y=0
    for fr,q,a in((540,14,1),(910,18,.9),(1480,22,.7),(2350,26,.45)): w=2*np.pi*fr/SR; R=np.exp(-w/(2*q)); y=y+a*lfilter([1-R],[1,-2*R*np.cos(w),R*R],x)
    put(y/np.abs(y).max()*np.sin(np.pi*np.clip(t/d,0,1))**.7*(.75+.25*np.sin(2*np.pi*1.7*t)),t0,g,pan,.45)
def clunk(t0,g,pan=0): t=T(.4); put((np.sin(2*np.pi*142*t)*np.exp(-t*22)+.5*np.sin(2*np.pi*1210*t)*np.exp(-t*40)+.35*np.sin(2*np.pi*1930*t)*np.exp(-t*55)+low(nz(len(t)),1600)*np.exp(-t*90)),t0,g,pan,.4)

# ---- instruments of Rajasthan
DEG={'S':0,'R':2,'G':4,'m':5,'P':7,'D':9,'n':10,'N':11}
def ph(s,v=.9,o=0):
    """a tune written in sargam: S1 R.5 G.5 ... (length in beats), , = lower octave, ' = upper octave, - = rest"""
    out=[]
    for i,w in enumerate(s.split()):
        k=w[0]; r=w[1:]; u=0
        while r[:1] in("'",","): u+=12 if r[0]=="'" else -12; r=r[1:]
        d=float(r or 1); out.append((None if k=='-' else 62+DEG[k]+u+o,d,0 if k=='-' else v*(1. if d>=1 else .92-.04*(i%2))))
    return out
def orn(p,n=1):
    """grace notes as the folk singers do: a touch of the next higher note before long notes, a small turn at their end"""
    sc=sorted(62+12*o+d for o in(-2,-1,0,1,2) for d in(0,2,4,5,7,9,11)); out=[]
    for i,(m,d,v) in enumerate(p):
        if m in sc and d>=1 and n:
            up=sc[sc.index(m)+1]; dn=sc[sc.index(m)-1]; out+=[(up,.10,v*.8),(m,d-.10-(.36 if d>=1.5 else 0),v)]
            if d>=1.5: out+=[(up,.12,v*.85),(m,.12,v*.9),(dn,.12,v*.85)]
        else: out.append((m,d,v))
    return out
def bow(p,g=1,buzz=1.,vib=.20,glide=42):
    """sarangi: a bowed sound with a singing body, slides from note to note"""
    p,e,sm,t=line(p,glide,40); fl=sm(rng.normal(size=len(t))*1.2,60)*.9; p=p+vib*np.sin(2*np.pi*5.3*t)*np.clip(sm(e,330)*1.35,0,1)**2+fl*.05; fr=f(p); a=2*np.pi*np.cumsum(fr)/SR; y=0
    for k in range(1,22):
        h=fr*k; w=(1.0*np.exp(-((h-480)/230)**2)+.85*np.exp(-((h-1120)/300)**2)+.30*buzz*np.exp(-((h-2350)/520)**2)+.12*buzz*np.exp(-((h-3500)/700)**2)+.42/k)*(h<9000)
        y=y+w*np.sin(k*a+k*.9)*(1 if k<5 else .55+.45*e)
    n=band(nz(len(t)),1500,6500)*(.55+.45*np.sin(a))*.07
    return g*(y*.30+n)*e*(1+.05*np.sin(2*np.pi*5.3*t+1))
def algoza(p,g=1,dr=True):
    """double flute: one pipe plays, the other holds Sa; the breath pushes on every beat"""
    q,e,sm,t=line(p,18,30); q=q+.14*np.sin(2*np.pi*5.8*t)*np.clip(sm(e,260)*1.3,0,1); a=2*np.pi*np.cumsum(f(q))/SR; pu=1+.22*np.exp(-((t%B)/B)*5)
    y=np.sin(a)+.42*np.sin(2*a)+.20*np.sin(3*a)+.07*np.sin(4*a)+band(nz(len(t)),1800,6000)*.09
    if dr: E=np.minimum(1,t/.2)*np.minimum(1,np.maximum(0,(t[-1]-t)/.4)); y=y*e+.32*E*(np.sin(2*np.pi*f(62)*t)+.4*np.sin(2*np.pi*f(62)*2*t)+.12*np.sin(2*np.pi*f(62)*3*t)+band(nz(len(t)),1500,5000)*.045)
    else: y=y*e
    return g*y*pu*.8
def morch(v=1,kind=0,d=.5,m=38):
    """morchang (jaw harp): one deep note, the mouth changes its colour"""
    t=T(d); fr=f(m); F=((480+1500*np.minimum(1,t/.16)),(1900-1350*np.minimum(1,t/.20)),(900+500*np.sin(np.pi*np.minimum(1,t/.25))),(600+0*t))[kind%4]; y=0
    for k in range(2,46): h=fr*k; y=y+np.sin(2*np.pi*h*t+k*.5)*(np.exp(-((h-F)/260)**2)+.30*np.exp(-((h-F*2.1)/420)**2)+.05)
    return v*y*np.exp(-t*7.5)*np.minimum(1,t*600)*np.minimum(1,(d-t)*30)*.22
def ghe(v=1): t=T(.5); return v*np.sin(2*np.pi*np.cumsum(66+34*np.clip(t/.17,0,1)**.8)/SR)*np.exp(-t*7.2)*np.minimum(1,t*260)*1.05
def tak(v=1,fr=455): t=T(.32); return v*(sum(a*np.sin(2*np.pi*fr*k*t+k)*np.exp(-t*dc) for k,a,dc in((1,.75,15),(1.62,.5,20),(2.34,.32,27)))+band(nz(len(t)),900,5200)*np.exp(-t*95)*.9)
def clack(v=1): t=T(.09); return v*(sum(np.sin(2*np.pi*q*t+i)*np.exp(-t*(80+20*i)) for i,q in enumerate((2280,3150,4420)))*.4+band(nz(len(t)),2300,8500)*np.exp(-t*150)*.9)
def khartal(b0,n,g=.1,pat='X.xxX.xxX.xxX.xx'):
    for b in range(n):
        for s,k in enumerate(pat):
            if k!='.': put(clack((1 if k=='X' else .55)*rng.uniform(.85,1.1)),(b0+b*4+s*.25+(.03 if s%2 else 0))*B+rng.uniform(0,.004),g,.45 if s%4<2 else -.45,.25)
def dholak(b0,n,g=1,fill=False):
    """kaherva: dha ge na ti, na ke dhi na"""
    for b in range(n):
        at=lambda s:(b0+b*4+s*.25+(.05 if s%2 else 0))*B+rng.uniform(0,.004); last=fill and b==n-1
        for s,k in enumerate('D.gkN.tkN.kgD.Nk' if not last else 'D.gkN.tNDkNkDNDN'):
            if k=='D': put(dha(),at(s),.30*g,-.1,.12); put(tak(.9),at(s),.17*g,.15,.22)
            if k=='g': put(ghe(.85),at(s),.27*g,-.1,.12)
            if k=='N': put(tak(1,455),at(s),.20*g,.15,.22)
            if k=='t': put(tak(.6,520),at(s),.16*g,.2,.22)
            if k=='k': put(te(rng.uniform(.6,1)),at(s),.13*g,.05,.2)
def bhap(b0,seq,g=.2):
    """bhapang: a plucked string whose pitch the hand pulls up and down"""
    for b,m0,m1 in seq:
        t=T(.34); p=m0+(m1-m0)*np.minimum(1,t/.14); a=2*np.pi*np.cumsum(f(p))/SR; put(sum(np.sin(k*a)/k**.9*np.exp(-t*(5+2.2*k)) for k in range(1,9))*np.minimum(1,t*300),(b0+b)*B,g,-.3,.2)
def manj(v=1,fr=3050): t=T(1.1); return v*sum(np.sin(2*np.pi*fr*k*t+k)*np.exp(-t*(4.5+2*k)) for k in(1,1.52,2.1,2.74))/3.4
def ghung(t0,d=.6,g=.05,n=26):
    """ankle bells"""
    for q in np.sort(rng.uniform(0,d,n)): put(bell(rng.uniform(.4,1),rng.uniform(3600,6200)),t0+q,g*np.sin(np.pi*min(1,(q+.05)/d))**.5,rng.uniform(-.7,.7),.35)
def hoof(v=1): t=T(.12); return v*(np.sin(2*np.pi*640*t)*np.exp(-t*62)+.7*np.sin(2*np.pi*1010*t)*np.exp(-t*85)+band(nz(len(t)),500,2600)*np.exp(-t*130)*.6)
def shankh(t0,d,g):
    t=T(d); a=2*np.pi*np.cumsum(f(62)*(1-.06*np.exp(-t*5)))/SR; put(sum(np.sin(k*a)*q for k,q in((1,1),(2,.5),(3,.32),(4,.12)))*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.7)*(1+.04*np.sin(2*np.pi*5*t)),t0,g,-.1,.9)
def reed(p,b0,g=.16,o=0,a=.05):
    b=b0
    for m,d,v in p:
        if m: put(harm(m+o,d*B*.96,a,.12),b*B,g*v,-.15,.4)
        b+=d
def hold(ch,b0,d,g=.05):
    for m in ch: put(harm(m,d*B,.35,.5),b0*B,g,(m%5-2)*.2,.45)
bt=lambda b:b*B
def chords(ch,b0,gp=.018,ga=.1):
    b=b0
    for c,d in ch: pad(c,b*B,d*B,gp); arp(c,b,ga,int(d*2)) if ga else None; b+=d
def lead(ph,b0,who,g=1):
    if 'f' in who: put(flute(ph),b0*B,.2*g,.06,.6)
    if 's' in who: sant(ph,b0,.3*g)
    if 'n' in who: put(shehnai(ph),b0*B,.27*g,.05,.55)


# ==== the tune: four lines, an own melody that moves the way Maand does (S R m P D S', back S' N D P m G R G S)
A1="S.5 R.5 m.5 P.5 P1 D.5 P.5"; A2="S'1 N.5 D.5 P1 m.5 G.5"; A3="R.5 m.5 G.5 R.5 S2"
B1="S'.5 S'.5 R'.5 S'.5 N.5 D.5 P1"; B2="D.5 N.5 D.5 P.5 m.5 G.5 m.5 P.5"
C1="G1 m.5 P.5 D1 P1"; C2="m.5 G.5 R1 G.5 m.5 P1"; C3="D.5 P.5 m.5 G.5 R.5 G.5 S1"
W=(9.6,16.8,21.6,28.8,36.0,43.2,50.4,60.0,69.6)
for w in W[1:]: ghung(w-.42,.8,.040,22); put(swell(.75,500,7000),w-.62,.060,0,.3)
D_,G_,A_,Bm=(50,57,62,66),(55,59,62,67),(57,61,64,69),(47,54,59,62)
drone(0,48,.085); drone(48,60,.12); drone(72,84,.05); drone(100,136,.075)
# ==== morning in the street (0-9.6)
for i in range(9): bird(.25+i*.95+rng.uniform(0,.5),i%3,.020,(-.7,.6,.1)[i%3])
put(algoza(orn(ph("P1.5 D.5 m.5 G.5 m1 P.5 D.5 S'2 N.5 D.5 P1.5 m.5 G.5 R.5 S1"))),bt(.6),.125,-.05,.85)
for q in range(4,16): put(morch(.8 if q%2 else 1,q%4),bt(q),.20,.25,.25); put(morch(.55,(q+2)%4,.3),bt(q+.5),.16,.25,.25)
khartal(8,2,.060,'x...x...x...x.xx'); hold(D_[:3],2,13,.030)
for i,q in enumerate((12,12.75,13.5)): put(dha(.9),bt(q),.26,0,.2); put(tak(.9),bt(q),.18,.1,.25)
for i in range(16): put(tak(.35+.045*i,455 if i%2 else 520),bt(14)+i*B/8,.18,.15-.02*i,.25)
put(swell(1.5,300,8000),9.6-1.5,.14,0,.4)
# ==== the gate opens, the parents (9.6-16.8)
clunk(9.62,.30,.05); creak(9.75,2.0,.095,-.25,34); creak(9.80,1.95,.075,.3,41); clunk(11.72,.20,-.3); clunk(11.78,.17,.35)
put(temple(74,.9),bt(16),.20,0,.9); put(dag(.9),bt(16),.30,0,.25)
p=orn(ph(A1+' '+A2+' '+A3)); put(bow(p),bt(16),.42,.05,.45); reed(ph(A1+' '+A2+' '+A3),16,.13); put(algoza(ph(A1+' '+A2+' '+A3,.7,12),1,False),bt(16),.040,.4,.6)
dholak(16,3,1.0,True); khartal(16,3,.105); [hold(c,b,d,.030) for c,b,d in((D_,16,4),(G_,20,2),(D_,22,2),(A_,24,2),(D_,26,2))]
for q in range(12): put(morch(.8,q%4),bt(16+q),.13,.3,.2); put(manj(.6 if q%2 else .9),bt(16+q),.030,-.4,.5)
# ==== through the passage into the yard (16.8-21.6)
p=ph(B1+' '+B2); put(algoza(orn(p)),bt(28),.115,-.1,.6); put(bow(orn(ph(B1+' '+B2,.8,-12))),bt(28),.26,.2,.45); dholak(28,2,1.1,True); khartal(28,2,.115)
for q in range(8):
    if q%2: put(clap(.8),bt(28+q),.20,.3,.35); put(clap(.6),bt(28+q)+.012,.15,-.4,.4)
hold(D_,28,4,.035); hold(G_,32,2,.035); hold(D_,34,2,.035)
# ==== the sister hangs the flowers (21.6-28.8)
p=ph(C1+' '+C2+' '+C3); put(bow(orn(p),1,.7),bt(36),.33,.1,.6); put(algoza(ph(C1+' '+C2+' '+C3,.6,12),1,False),bt(36),.034,-.35,.7); [hold(c,b,d,.045) for c,b,d in((D_,36,4),(G_,40,1),(A_,41,1),(D_,42,2),(G_,44,2),(A_,46,1),(D_,47,1))]
for b in range(36,48): arp(D_ if b<40 or b in(42,43,47) else G_ if b in(40,44,45) else A_,b,.085,2)
dholak(36,3,.52); khartal(36,3,.050,'x...x.x.x...x.xx'); ghung(bt(36)+1.0,1.2,.020,20); ghung(bt(40)+.3,1.2,.020,20)
# ==== Paath (28.8-36.0)
shankh(28.95,2.7,.115)
for m in(50,57,62): put(harm(m,7.0,.4,.6),bt(48),.105,0,.4)
put(flute(orn(ph("- 2 S1 R1 G1.5 m.5 P1.5 m.5 G1 R1 G.5 R.5 S1".replace('- 2','-2')))),bt(48),.150,.05,.85); reed(ph("-2 S1 R1 G2 P2 G1 R1 G.5 R.5 S1"),48,.10)
for b,v in((48,.9),(52,.6),(56,.8)): put(temple(69,v),bt(b),.21,-.2,.9)
for q in range(24): put(manj(.8 if q%2==0 else .4,3050 if q%4==0 else 2700),bt(48+q*.5),.036,.4 if q%2 else -.4,.6)
for b in(50,52,54,56,58): put(dha(.5),bt(b),.20,0,.2)
# ==== DJ night (36.0-43.2)
put(swell(1.3,400,9500),bt(60)-1.3,.24,0,.3); L_=int(bt(12)*SR); td=np.arange(L_)/SR; duck=np.minimum(1,.16+1.55*np.clip((td%B)/B,0,1)); bus=np.zeros(L_+SR)
def tob(s,t0,g): i=int(t0*SR); s=s[:len(bus)-i]; bus[i:i+len(s)]+=s*g
def saw(m,d,cut,dets=(-.08,.07)):
    t=T(d); y=sum(((f(m+x)*t+i*.37)%1)*2-1 for i,x in enumerate(dets)); return low(y,cut)*np.minimum(1,t*200)*np.minimum(1,(d-t)*30)/len(dets)
for h,(c,r) in enumerate(((D_,38),(G_,31),(D_,38),(A_,33),(G_,31),(D_,38))):
    for m in c: tob(saw(m+12,2*B,2600,(-.11,.0,.1)),h*2*B,.078)
    for s in range(8): tob(np.tanh(saw(r+(12 if s%4==3 else 0),B*.23,720)*2),(h*2+s*.25)*B,.42 if s%4 else .28)
bus[:L_]*=duck; bus[L_:]=0; put(bus,bt(60),.92,0,.12)
for q in range(12):
    put(kick(),bt(60+q),.54,0,.04); put(hat(.9,45),bt(60.5+q),.42,.2,.1); put(morch(1,q%4),bt(60+q)+.3*B,.22,.3,.15); put(morch(.8,(q+1)%4,.3),bt(60.75+q),.18,-.3,.15)
    if q%2: put(clap(),bt(60+q),.58,.05,.3)
khartal(60,3,.13,'x.xXx.xXx.xXx.xX')
hook=ph("P.5 P.25 D.25 S'.5 S'.5 N.5 D.5 P.5 m.5 m.5 m.25 P.25 D.5 D.5 P.5 m.5 G.5 R.5 G.5 G.25 m.25 P.5 m.5 G.5 R.5 S1"); b=60
for m,d,v in hook: y=saw(m+12,min(d*B*1.1,.42),5200,(-.09,.0,.1)); t=np.arange(len(y))/SR; put(y*np.exp(-t*3.6),b*B,.50,-.12,.4); put(y*np.exp(-t*5),(b+.75)*B,.13,.5,.5); b+=d
put(shehnai(orn(hook,0)),bt(60),.20,.1,.4)
for s in range(8): put(clap(.4+.06*s),bt(70+s*.25),.24,-.2+.05*s,.3)
# ==== Bandoli (43.2-50.4): dhol, sarangi, bhapang
dhol(72,3,1.0); khartal(72,3,.11); p=ph("S.25 R.25 G.5 G.5 m.5 P.5 P.5 m.5 G.5 R.5 m.5 m.5 P.5 D.5 D.5 P.5 m.5 P.5 D.5 S'.5 N.5 D.5 P.5 m.25 G.25 S.5")
put(bow(p,1,1.25,.12,24),bt(72),.40,-.1,.4); put(algoza([(m+12 if m else m,d,v) for m,d,v in p],1,False),bt(72),.070,.35,.5); reed(p,72,.10,-12)
for b in range(3): bhap(72+b*4,[(0,45,50),(.75,50,45),(1.5,45,52),(2,45,50),(2.75,52,45),(3.5,45,50)],.17)
for q in range(1,12,2): put(clap(.8),bt(72+q),.20,.35,.4); put(clap(.7),bt(72+q)+.014,.15,-.35,.4)
for q in range(12): put(hoof(.9 if q%2 else .7),bt(72+q)+.06,.055,-.1+.04*q,.25)
# ==== Barat (50.4-60.0): shehnai, band, dhol, fireworks
for i in range(12): put(tili(.4+.05*i),bt(83)+i*B/12,.3,.1,.25)
dhol(84,4,1.10,(0,3,6,8,10,11,14)); khartal(84,4,.09); m3=ph(A1+' '+A2+" m.5 P.5 D.5 S'.5 R'1 S'1 N.5 D.5 P.5 m.5 G.5 R.5 S1")
put(shehnai(orn([(m+12 if m<70 and 0 else m,d,v) for m,d,v in m3])),bt(84),.33,.05,.45); put(brass([(m,d,v*.9) for m,d,v in m3]),bt(84),.34,.15,.35); put(brass([(m-12,d,v*.7) for m,d,v in m3]),bt(84),.22,-.3,.3)
put(brass(ph("S,2 P,2 S,1 G,1 P,2 m,2 P,2 G,1 P,1 S,1.5 -.5",.75)),bt(84),.26,-.05,.3)
for q in range(16): put(hat(1.2,16),bt(84+q),.11,.35,.3); put(hoof(.8),bt(84+q)+.06,.040,.1,.25)
FW=((51.2,-.4),(52.6,.5),(54.0,-.1),(55.4,.45),(56.8,-.5),(58.2,.2))
for t0,pn in FW: put(whistle(),t0-.55,.045,pn,.5); put(boom(),t0,.15,pn,.5)
# ==== Reception and dinner (60.0-69.6): santoor, flute, soft tabla
E1="G1.5 m.5 P2 D1 P.5 m.5 G2 R1 G.5 m.5 P1 D.5 P.5 m.5 G.5 R.5 G.5 S2"; ch=[(D_,4),(G_,2),(D_,2),(A_,2),(D_,2),(G_,1),(A_,1),(D_,2)]
put(temple(74,.8),bt(100),.18,0,.9); chords(ch,100,.022,.120); lead(ph(E1),100,'f',1.0); sant(ph(E1),100,.22); put(low(shehnai(ph(E1,.7)),2400),bt(100),.13,-.3,.7); tabla(100,4,.80)
for m,b in((86,102),(90,106),(93,109),(86,113)): put(santoor(m,2.4,.65),bt(b),.16,-.3,.6)
# ==== everybody at the gate, all five days (69.6-84.0)
F=A1+' '+A2+" R.5 m.5 G.5 R.5 S1 S'1 N.5 D.5 P1 m.5 G.5 R1"; put(bow(orn(ph(F))),bt(116),.40,.05,.5); put(algoza(ph(F,.75,12),1,False),bt(116),.050,.4,.6); reed(ph(F),116,.12); put(shehnai(ph(F,.7)),bt(124),.12,-.3,.6)
dholak(116,4,.95,True); khartal(116,4,.095); [hold(c,b,d,.032) for c,b,d in((D_,116,4),(G_,120,2),(D_,122,2),(A_,124,2),(D_,126,2),(G_,128,2),(A_,130,2))]
for q in range(16): put(morch(.8,q%4),bt(116+q),.12,.3,.2); put(manj(.6 if q%2 else .9),bt(116+q),.028,-.4,.5)
for t0,pn in((76.8,-.3),(79.2,.0),(80.3,.4),(81.5,-.45)): put(whistle(),t0-.55,.030,pn,.5); put(boom(.9),t0,.085,pn,.5)
put(temple(74,1),bt(132),.26,0,.95); put(temple(62,.8),bt(132),.20,0,.9); put(dag(1),bt(132),.34,0,.3); put(kick(.9),bt(132),.3,0,.1); hold((50,57,62,66,69),132,5.5,.050); pad(D_,bt(132),3.2,.022)
put(algoza(orn(ph("S'1.5 N.5 D.5 P.5 m.5 G.5 R.5 G.5 S2",.8))),bt(132.5),.110,-.05,.85); [put(santoor(m,2.6,.5),bt(132)+.06+i*.13,.15,-.4+.09*i,.8) for i,m in enumerate((62,66,69,74,78,81,86,90))]; ghung(bt(132),1.6,.028,46)
# ==== room, balance, file
L=int(2.2*SR); t=np.arange(L)/SR; out=mix['dry'].copy()
for c in(0,1):
    ir=band(nz(L)*np.exp(-t*2.9),250,5600,1); ir/=np.sqrt((ir**2).sum()); out[:,c]+=.52*fftconvolve(mix['wet'][:,c],ir)[:N+TAIL]
out=out[:N]; tt=np.arange(N)/SR
GAIN=[float(q) for q in open(sys.argv[2]).read().split()] if len(sys.argv)>2 else [1]*10
S_=[0]+list(W)+[84.]; x=[];y=[]
for i,g in enumerate(GAIN): x+=[S_[i]+(.15 if i else 0),S_[i+1]-.15]; y+=[g,g]
out*=np.interp(tt,x,y)[:,None]
out=high(out.T,28).T; out[:300]*=np.linspace(0,1,300)[:,None]; k=int(1.5*SR); out[-k:]*=(np.cos(np.linspace(0,np.pi,k))*.5+.5)[:,None]
out=out/np.percentile(np.abs(out),99.9); out=np.tanh(out*.9); out*=.80/np.abs(out).max()
wavfile.write(sys.argv[1],SR,(out*32767).astype(np.int16))
for a,b in zip(S_[:-1],S_[1:]): x=out[int(a*SR):int(b*SR)]; print(f'{a:5}-{b:<5} loudness {20*np.log10(np.sqrt((x**2).mean())+1e-9):6.1f} dB  peak {np.abs(x).max():.2f}')
