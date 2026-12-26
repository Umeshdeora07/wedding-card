"""Voice over the music. python3 mixvo.py music.wav folder_with_lines out.wav : every line at its time (../w/path.py), the music goes softer under it"""
import sys,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,fftconvolve
from math import gcd
VO={'1a':1.0,'1b':4.5,'2a':11.9,'3a':22.3,'3b':25.4,'4a':29.3,'4b':33.0,'5a':36.6,'5b':40.6,'6a':43.8,'6b':47.0,'7a':51.0,'7b':56.0,'8a':60.7,'8b':65.1,'9a':71.0,'9b':74.9}
SR,m=wavfile.read(sys.argv[1]);m=m.astype(np.float64)/32768;N=len(m);v=np.zeros(N);act=np.zeros(N)
bp=lambda x,lo,hi,o=2:sosfiltfilt(butter(o,[lo/(SR/2),hi/(SR/2)],'band',output='sos'),x,axis=0)
for k,t in VO.items():
    r,x=wavfile.read(f'{sys.argv[2]}/{k}.wav');x=x.astype(np.float64)/(32768 if x.dtype==np.int16 else 1);x=x.mean(1) if x.ndim>1 else x
    if r!=SR:g=gcd(int(r),SR);x=resample_poly(x,SR//g,int(r)//g)
    a=np.abs(x);on=np.nonzero(a>.02*a.max())[0];x=x[max(0,on[0]-int(.02*SR)):on[-1]+int(.12*SR)]
    x=sosfilt(butter(2,95/(SR/2),'high',output='sos'),x)
    e=np.sqrt(np.convolve(x*x,np.ones(int(.03*SR))/int(.03*SR),'same'));L=np.sqrt((x[e>.25*e.max()]**2).mean());x=x/L*.185             # the same loudness for every line
    # a soft compressor, a touch more clearness round 3 kHz
    e=np.sqrt(sosfilt(butter(1,12/(SR/2),output='sos'),x*x).clip(1e-9));x=x*np.minimum(1,(.19/np.maximum(e,.19))**.55)*1.12;x=x+.35*bp(x,2300,4800)
    f=int(.012*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);i=int(t*SR);n=min(len(x),N-i);v[i:i+n]+=x[:n];act[max(0,i-int(.10*SR)):i+n]=1;print(k,t,'-',round(t+n/SR,2))
# a small room for the voice
rng=np.random.default_rng(4);q=np.arange(int(.9*SR))/SR;room=[]
for c in(0,1):h=rng.standard_normal(len(q))*np.exp(-q*8.5)*(q>.012);h=sosfilt(butter(2,[300/(SR/2),4500/(SR/2)],'band',output='sos'),h);room.append(h/np.sqrt((h*h).sum()))
wet=np.stack([fftconvolve(v,h)[:N] for h in room],1);V=v[:,None]+.17*wet
# the music under the voice: middle tones go down most, drums and high bells less
a=act.copy();up,dn=1-np.exp(-1/(.07*SR)),1-np.exp(-1/(.30*SR));from_=np.zeros(N);s=0.
import numba
@numba.njit
def follow(a,u,d):
    o=np.empty(len(a));s=0.
    for i in range(len(a)):s+=(u if a[i]>s else d)*(a[i]-s);o[i]=s
    return o
g=follow(a,up,dn)[:,None];lo=sosfiltfilt(butter(2,250/(SR/2),output='sos'),m,axis=0);hi=sosfiltfilt(butter(2,5500/(SR/2),'high',output='sos'),m,axis=0);mid=m-lo-hi
db=lambda x:10**(x/20);M=lo*(1+g*(db(-8.5)-1))+mid*(1+g*(db(-14.5)-1))+hi*(1+g*(db(-9.)-1));out=M+V
p=np.abs(out).max();out=np.tanh(out/.92)*.92 if p>.88 else out;out*=.84/np.abs(out).max();wavfile.write(sys.argv[3],SR,(out*32767).astype(np.int16))
i=act>.5;r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);print('voice',round(r(V[i]),1),'music under it',round(r(M[i]),1),'music elsewhere',round(r(M[~i]),1),'peak before',round(p,2))

b=bp(V,300,4000);c=bp(M,300,4000);print('voice over music in the speech tones, dB:',{k:round(r(b[int(t*SR):int((t+2)*SR)])-r(c[int(t*SR):int((t+2)*SR)]),1) for k,t in VO.items()})
