import sys,os,soundfile as sf,numpy as np;sys.path.insert(0,'/tmp/ghar/voice')
from st import say;from lines import LINES
out,sp=sys.argv[1],float(sys.argv[2]);os.makedirs(out,exist_ok=True);keys=sys.argv[3].split(',') if len(sys.argv)>3 else None;T={}
for k,w,t in LINES:
    if keys and k not in keys:continue
    x,r=say(t,w,sp,20);e=np.sqrt(np.convolve(x*x,np.ones(800)/800,'same'));i=np.where(e>e.max()*.02)[0];x=x[max(0,i[0]-900):i[-1]+2400];sf.write(f'{out}/{k}.wav',x,r);T[k]=len(x)/r;print(k,w,round(len(x)/r,2),'s  peak',round(float(np.abs(x).max()),2),t)
print('total',round(sum(T.values()),1))
