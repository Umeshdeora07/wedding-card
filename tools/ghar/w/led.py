# how high the bars of the DJ's wall stand, taken from the music itself. python led.py music.wav
import sys,numpy as np
from scipy.io import wavfile
SR,x=wavfile.read(sys.argv[1]);x=x.astype(np.float32).mean(1)/32768;t0=36.;n=int(7.2*30)+12;out=np.zeros((n,19),np.float32);N=4096;w=np.hanning(N);fr=np.fft.rfftfreq(N,1/SR);E=np.geomspace(45,9000,20)
for i in range(n):
    c=int((t0+i/30)*SR);s=np.abs(np.fft.rfft(x[c-N//2:c+N//2]*w));out[i]=[np.sqrt((s[(fr>=a)&(fr<max(b,a+12))]**2).mean()) for a,b in zip(E[:-1],E[1:])]
out=np.log(out+1e-3);out=(out-np.percentile(out,8,0))/(np.percentile(out,98,0)-np.percentile(out,8,0));out=np.clip(out,0,1)
for i in range(1,n):out[i]=np.maximum(out[i],out[i-1]-.055)
np.save('/tmp/ghar/film/led.npy',.12+.88*out);print(out.mean(0).round(2))
