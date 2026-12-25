"""Composes the card's original background music (no samples, no copyright): tanpura, santoor, bansuri, tabla, bells.
Mood: raga Pahadi/Bhoop on D, keherwa beat, 84 bpm. Ends on a ringing chord, then loops."""
import numpy as np, subprocess, sys
from scipy.signal import lfilter, butter, fftconvolve
from scipy.io import wavfile
SR=44100; rng=np.random.default_rng(4); BPM=84; B=60/BPM; BARS=24; N=int(BARS*4*B*SR); TAIL=SR*5
mix={k:np.zeros((N+TAIL,2)) for k in('dry','wet')}
f=lambda m:440*2**((m-69)/12)
def put(s,t,g=1,pan=0,wet=.3):
    i=int(t*SR); s=s[:max(0,N+TAIL-i)]
    st=np.stack([s*np.cos((pan+1)*np.pi/4),s*np.sin((pan+1)*np.pi/4)],1)*g
    mix['dry'][i:i+len(s)]+=st; mix['wet'][i:i+len(s)]+=st*wet
def pluck(m,d,bright=.5,damp=.996):
    fr=f(m); P=SR/fr-.5; p=int(P); fr_=P-p; n=int(d*SR)
    e=np.zeros(n); b=rng.uniform(-1,1,p); b=lfilter([bright],[1,bright-1],b); e[:p]=b-b.mean()
    a=np.zeros(p+3); a[0]=1; c=damp*.5; a[p]-=c*(1-fr_); a[p+1]-=c; a[p+2]-=c*fr_
    y=lfilter([1],a,e); y*=np.minimum(1,np.linspace(d*12,0,n)); return y/np.abs(y).max()
def santoor(m,d=2.2,v=1):
    t=np.arange(int(d*SR))/SR; fr=f(m); y=0
    for k,a,dc in((1,1,2.2),(2.003,.55,3.2),(3.01,.3,4.6),(4.03,.2,6),(5.06,.12,8),(6.8,.07,14)):
        for dt in(-.0009,.0009): y=y+a*np.exp(-dc*t)*np.sin(2*np.pi*fr*k*(1+dt)*t+rng.uniform(0,6))
    y+=np.exp(-t*160)*rng.normal(size=len(t))*.5
    return y*v*.3*np.minimum(1,(d-t)*20)
def flute(notes):
    """notes: (midi,beats,vel); one continuous breath with glides"""
    tot=sum(b for _,b,_ in notes)*B; n=int((tot+.5)*SR); p=np.zeros(n); e=np.zeros(n); i=0
    for m,b,v in notes:
        k=int(b*B*SR); p[i:i+k]=m; e[i:i+k]=v; e[i:i+int(.02*SR)]*=.75; i+=k
    p[i:]=notes[-1][0]
    sm=lambda x,ms:lfilter([1-np.exp(-1/(ms*SR/1000))],[1,-np.exp(-1/(ms*SR/1000))],x-x[0])+x[0]
    p=sm(sm(p,16),16); e=sm(sm(np.r_[0,e[1:]],45),30); t=np.arange(n)/SR
    p=p+.16*np.sin(2*np.pi*5.1*t)*np.clip(sm(e,300)*1.3,0,1); ph=2*np.pi*np.cumsum(f(p))/SR
    y=np.sin(ph)+.28*np.sin(2*ph)+.1*np.sin(3*ph)+.03*np.sin(4*ph)
    bb,aa=butter(2,[1500/(SR/2),5200/(SR/2)],'band'); y+=lfilter(bb,aa,rng.normal(size=n))*.13
    return y*e*(1+.06*np.sin(2*np.pi*5.1*t+1))
def dha(v=1):
    t=np.arange(int(.7*SR))/SR; ph=2*np.pi*np.cumsum(73+55*np.exp(-t*26)+10*np.exp(-t*5))/SR
    return v*(np.sin(ph)*np.exp(-t*6.5)*1.1)
def na(v=1,fr=f(74),dc=16):
    t=np.arange(int(.45*SR))/SR
    return v*(sum(a*np.sin(2*np.pi*fr*k*t)*np.exp(-dc*(.6+.4*k)*t) for k,a in((1,.8),(2.01,.6),(3.02,.3)))+rng.normal(size=len(t))*np.exp(-t*260)*.5)
def te(v=1):
    t=np.arange(int(.09*SR))/SR; b,a=butter(2,[700/(SR/2),3200/(SR/2)],'band'); return v*lfilter(b,a,rng.normal(size=len(t)))*np.exp(-t*60)*2.4
def bell(v=1,fr=3400):
    t=np.arange(int(.5*SR))/SR; return v*sum(np.sin(2*np.pi*fr*k*t+k)*np.exp(-t*(14+4*k)) for k in(1,1.34,1.72,2.3))/4
# tanpura: Pa Sa Sa sa
for i in range(BARS*2):
    for j,m in enumerate((45,50,50,38)): put(pluck(m,5.5,.55,.9985),(i*2+j*.5)*B,.13,(-.5,.3,-.2,.5)[j],.3)
# warm string pad
t0=0
for bar,ch in enumerate([(50,57,62,66),(50,57,62,66),(55,59,62,67),(57,61,64,69),(47,54,59,62),(55,59,62,67),(57,61,64,69),(50,57,62,66)]*3):
    d=4*B+1.4; t=np.arange(int(d*SR))/SR; env=np.clip(t/1.2,0,1)*np.clip((d-t)/1.4,0,1)
    for q,m in enumerate(ch):
        y=sum(np.sin(2*np.pi*f(m)*k*(1+dt)*t+q+k+dt*900)/k**1.8 for k in range(1,6) for dt in(-.0018,.0016)); put(y*env,bar*4*B,.017,(-.6,.6,-.3,.3)[q],.5)
    for h,(m) in enumerate((ch[0],ch[2],ch[1]+12 if 0 else ch[1],ch[3],ch[2],ch[3],ch[1],ch[2])): # santoor arpeggio
        put(santoor(m+12,1.8,.55+.25*(h%4==0)),(bar*4+h*.5)*B+rng.uniform(0,.008),.12,.35 if h%2 else -.35,.45)
D5=74 # melody phrases, 8 bars each (32 beats): Pahadi
A=[(69,1,.7),(71,1,.75),(74,1.5,.9),(76,.5,.8),(78,2.5,1),(76,.5,.8),(74,1,.8),
   (71,1,.8),(74,.5,.8),(76,.5,.8),(74,2,.85),(73,.5,.7),(71,.5,.7),(69,3,.85)]
A2=[(71,1,.75),(74,1,.8),(78,1.5,.95),(76,.5,.85),(74,1,.8),(71,1,.75),(74,2,.9),(76,.5,.8),(78,.5,.85),(76,1,.8),(73,1,.75),(71,.5,.7),(73,.5,.7),(74,4,.9)]
S=[(74,.5,1),(76,.5,.8),(78,1,1),(81,1,1),(78,.5,.8),(76,.5,.8),(78,1,.9),(76,.5,.8),(74,.5,.8),(76,2,.9),(79,1,.95),(78,.5,.8),(76,.5,.8),(74,1,.9),(71,1,.85),(76,1,.9),(74,.5,.8),(73,.5,.8),(69,2,.9)]
S2=[(71,.5,.9),(74,.5,.9),(78,1,1),(76,.5,.8),(74,.5,.8),(71,1,.9),(74,1,.9),(79,1,1),(78,.5,.8),(76,.5,.8),(74,1,.9),(73,.5,.8),(76,.5,.8),(81,1,1),(78,1,.9),(76,1,.85),(74,4,1)]
for ph in(A,A2,S,S2): assert sum(b for _,b,_ in ph)==16
def sant(ph,b0,g=.34):
    b=b0
    for m,d,v in ph:
        put(santoor(m,2.6,v),b*B,g,-.15,.5); put(santoor(m-12,2.2,v*.5),b*B+.006,g*.7,.2,.5)
        if d>=2:
            for r in range(int(d*4)-2): put(santoor(m,1.1,v*.32*(1-r/(d*5))),(b+.5+r/4)*B,g,-.1,.5)
        b+=d
for ph,b in((A,0),(A2,16)): put(flute(ph),b*B,.17,.08,.6)
sant(S,32); sant(S2,48)
put(flute(A),64*B,.17,.08,.6); put(flute(A2),80*B,.17,.08,.6)
for m,b in((86,66),(81,70),(83,74),(81,78),(86,82),(90,86),(88,90),(86,94)): put(santoor(m,2.6,.7),b*B,.2,-.3,.6)
# keherwa: dha ge na ti na ke dhi na
for bar in range(BARS*2):
    if bar<8: 
        put(bell(.5),bar*2*B,.07,.5,.5); continue
    t=lambda s:(bar*2+s*.25)*B+rng.uniform(0,.006); L=.9
    for s,k in enumerate('DgNtNkdN'):
        if k in'Dd': put(dha(),t(s),.3*L*(1 if k=='D' else .7),-.1,.12)
        if k in'DNd': put(na(1 if s in(0,2) else .7),t(s),.12*L,.15,.25)
        if k in'gtk': put(te(rng.uniform(.6,1)),t(s),.1*L,.1,.2)
    if bar%4==3:
        for q in range(4): put(na(.6+.1*q),t(6+q*.5),.09,.2,.25)
    put(bell(.6),t(0),.05,.5,.5); put(bell(.35,3900),t(4),.05,-.5,.5)
# closing chord
for j,m in enumerate((62,69,74,78,81,86)): put(santoor(m,3.6,.8),(96+j*.07)*B,.2,(-.4,.4)[j%2],.6)
for j,m in enumerate((38,45,50)): put(pluck(m,4.8,.55,.9985),(96+j*.12)*B,.14,0,.4)
put(dha(),96*B,.3,-.1,.3); put(bell(.7),96*B,.06,.4,.6)
# reverb
L=int(2.6*SR); t=np.arange(L)/SR; out=mix['dry'].copy()
for c in(0,1):
    ir=rng.normal(size=L)*np.exp(-t*2.6); b,a=butter(1,[250/(SR/2),5200/(SR/2)],'band'); ir=lfilter(b,a,ir); ir/=np.sqrt((ir**2).sum())
    out[:,c]+=.75*fftconvolve(mix['wet'][:,c],ir)[:N+TAIL]
END=int(4.6*SR); out=out[:N+END]; F=int(2.8*SR); out[-F:]*=(np.linspace(1,0,F)**1.6)[:,None]   # ring out, then the loop starts again
out[:600]*=np.linspace(0,1,600)[:,None]
out=np.tanh(out/np.abs(out).max()*1.5); out*=.82/np.abs(out).max()
w=sys.argv[1]; wavfile.write(w,SR,(out*32767).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-b:a','112k','../assets/music.mp3'],check=True); print(len(out)/SR,'s')
