# the time plan of the film and the way of the camera (the same for the pictures of the gate and for the film)
import numpy as np
from scipy.interpolate import PchipInterpolator as PC
FPS=30;BAR=2.4;END=84.0
T=dict(s1=0.,s2=9.6,s3=16.8,s4=21.6,s5=28.8,s6=36.0,s7=43.2,s8=50.4,s9=60.0,s10=69.6,end=84.0)
GATE=(9.75,11.75)          # the gate opens
VO={'1a':1.0,'1b':4.5,'2a':11.9,'3a':22.3,'3b':25.4,'4a':29.3,'4b':33.0,'5a':36.6,'5b':40.6,'6a':43.8,'6b':47.0,'7a':51.0,'7b':56.0,'8a':60.7,'8b':65.1,'9a':71.0,'9b':74.9}
def ss(a,b,x):
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
_pc=lambda x,y:PC(np.array(x,float),np.array(y,float))
# shot: set of still pictures, time -> place on the row of still pictures
SHOTS=[('a',0.,16.8,_pc([0,1.2,5.2,8.8,9.8,11.6,14.6,16.8,17.4],[0,.10,1.30,2.55,2.85,3.35,4.70,5.0,5.02])),
 ('b',16.8,21.6,_pc([16.4,16.8,19.2,21.6,22.],[-.02,.06,1.02,1.94,2.])),
 ('c',21.6,28.8,_pc([21.2,21.6,25.,28.8,29.2],[.0,.06,.66,.97,.99])),
 ('d',28.8,36.0,_pc([28.4,28.8,36.0,36.4],[0,.05,.97,1.])),
 ('e',36.0,43.2,_pc([35.6,36.0,43.2,43.6],[0,.05,.97,1.])),
 ('f',43.2,50.4,_pc([42.8,43.2,50.4,50.8],[0,.05,.97,1.])),
 ('g',50.4,60.0,_pc([50.,50.4,60.0,60.4],[0,.04,.97,1.])),
 ('h',60.0,69.6,_pc([59.6,60.,62.6,65.2,67.6,69.6,70.],[0,.03,.22,.42,1.20,1.88,1.94])),
 ('i',69.6,84.0,_pc([69.2,69.6,72.6,77.2,79.6,84.4],[.10,.13,.28,1.35,1.86,2.]))]
def smooth_cams(C):
    """a soft curve through the camera places: position, look, both as functions of the place number"""
    C=[(np.array(p,float),np.array(l,float)) for p,l in C];k=np.arange(len(C));A=np.array([np.r_[p,l] for p,l in C])
    if len(C)<3:return lambda u:(A[0]*(1-u)+A[1]*u)
    f=PC(k,A,axis=0);g=lambda u:f(np.clip(u,0,len(C)-1));w=np.linspace(-.35,.35,9);h=np.exp(-(w/.2)**2);h/=h.sum();return lambda u:sum(a*g(u+b) for a,b in zip(h,w)) if 0 else g(u)
def camera(t,shot=None):
    """position, look, angle of view, set, place number at film time t"""
    from plates import SH
    q=shot or next((s for s in SHOTS if s[1]<=t<s[2]),SHOTS[-1]);u=float(np.clip(q[3](t),0,len(SH[q[0]]['cams'])-1));A=smooth_cams(SH[q[0]]['cams'])(u);p,l=A[:3].copy(),A[3:].copy();s=ord(q[0])
    if q[0]=='a':l[2]+=4.0*float(1-ss(2.2,7.2,t))      # the whole house under the names, then down to the gate
    p+=np.array([.018*np.sin(.83*t+s),.0,.012*np.sin(1.1*t+2*s)]);l+=np.array([.02*np.sin(.7*t+1+s),0,.015*np.sin(.9*t+s)]);return p,l,SH[q[0]]['fov'],q[0],u
if __name__=='__main__':
    for t in np.arange(0,84,1.2):p,l,f,k,u=camera(t);print(round(t,1),k,round(u,2),p.round(2),l.round(2))
