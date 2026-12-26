# the groom on the mare
import numpy as np,stage as ST
from rig import IDX
class Rider:
    def __init__(s,M,H,place,T=2.4,scale=.95,who='groomr',pose='ride',kw=None):s.H,s.pl,s.T,s.sc=H,place,T,scale;seat,_=H.move(0,T,place);s.p=ST.Live(M,who,pose,seat[0],place[3]+90,seat[1],scale,z=seat[2]+.05*scale,T=T,kw=kw)
    def at(s,t):
        seat,_=s.H.move(t,s.T,s.pl);s.p.x,s.p.y,s.p.z=seat[0],seat[1],seat[2]+.05*s.sc;a=s.p.at(t);P=ST.LAST[1];h=[a.put(np.mean([P[IDX[b+q]] for b in('finger2-2','finger3-2','finger4-2','finger2-1','finger3-1')],axis=0)[None])[0] for q in('.L','.R')];s.H.move(t,s.T,s.pl,hands=h);return a
def up(M,H,t,place,T=2.4,**k):r=Rider(M,H,place,T,**k);r.at(t);return r
