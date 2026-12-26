# a small photo studio for people: python stage.py out.png W H spp "who:pose:x:ang[:t]" ...
import sys;sys.path.insert(0,'/tmp/ghar/w')
import mh,bl,numpy as np,cast as C,actor,poses as PO,women as W,folk as FK
try:import family as FM,kin as KN
except ImportError:FM=KN=FK      # the faces of the family are not in this folder
from rig import *
def studio():
    s=bl.reset();return s,C.mats()
CA={}
def person(M,who,poser,x,ang,t=0.,y=0.,scale=1.,ex=None,gaze=None,props=True,z=None):
    if who not in CA:CA[who]=getattr(KN if hasattr(KN,who) else FK if hasattr(FK,who) else FM,who)(M)
    c=CA[who];d=c['d'];r=d.r
    L,G=getattr(PO,poser)(r,t) if isinstance(poser,str) else poser(r,t)
    pr=G.pop('_prop',{});pm=G.pop('_palm',None);cl=G.pop('_cloth',None);RP=G.pop('_RP',None) or r.solve(L,G)
    global LAST;LAST=RP;n0=len(d.parts)
    for k in pr:
        if k=='thali':W.thali(d,M)
        if k=='garl':W.flowers(d,M,34)
    a=actor.Actor(d,c['skin'],c.get('skinmat') or M['skin'](who+'skin'),M['eye'],c['iris'],c['keep'],irissize=c['isz'],name=who,uv=c.get('uv'),mask=c.get('mask'),div=c.get('div',0.));a.place=(x,y,.8193*scale if z is None else z,ang,scale);a.pose(RP,ex or c.get('ex'),gaze or c.get('gaze',(0,-6)),palm=pm,props=pr,cloth=cl);d.parts=d.parts[:n0];return a
class Live:
    '''a person that stays in the scene and is moved from picture to picture'''
    def __init__(s,M,who,poser,x,ang,y=0.,scale=1.,ex=None,gaze=None,z=None,ph=0.,T=2.4,turn=0.,kw=None):
        s.M,s.who,s.poser,s.kw=M,who,poser,kw or {};s.x,s.y,s.ang,s.scale,s.z,s.ph,s.T,s.turn,s.ex,s.gaze=x,y,ang,scale,z,ph,T,turn,ex,gaze;s.a=None
    def at(s,t,**over):
        t=t+s.ph*s.T;kw={**s.kw,**over}
        if s.a is None:
            s.a=person(s.M,s.who,lambda r,t_:getattr(PO,s.poser)(r,t_,s.T,**kw),s.x,s.ang+s.turn*t/s.T,t,s.y,s.scale,s.ex,s.gaze,z=s.z);return s.a
        c=CA[s.who];r=c['d'].r;L,G=getattr(PO,s.poser)(r,t,s.T,**kw);pr=G.pop('_prop',{});pm=G.pop('_palm',None);cl=G.pop('_cloth',None);RP=G.pop('_RP',None) or r.solve(L,G);global LAST;LAST=RP
        s.a.place=(s.x,s.y,.8193*s.scale if s.z is None else s.z,s.ang+s.turn*t/s.T,s.scale);s.a.pose(RP,s.ex or c.get('ex'),s.gaze or c.get('gaze',(0,-6)),palm=pm,props=pr,cloth=cl);return s.a
    def objects(s):return [s.a.bob]+[e[0] for e in s.a.eye]+list(s.a.ob)
def light(k=1.):
    bl.world('#ffe9cf',.55*k);bl.area('key',(-2.6,-3.8,3.4),(0,0,.9),1.6,190*k,'#fff0dd');bl.area('fill',(3,-3,1.6),(0,0,.9),2.2,60*k,'#ffe6d0');bl.area('rim',(1,2.6,3),(0,0,1),1.4,120*k,'#ffd9a8')
if __name__=='__main__':
    out,w,h,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);cam=[float(q) for q in sys.argv[5].split(',')]   # look x, look z, height of the picture in metres
    s,M=studio()
    for q in sys.argv[6:]:
        p=(q.split(':')+['0'])[:5];person(M,p[0],p[1],float(p[2]),float(p[3]),float(p[4]))
    light();fl=bl.mat('floor','#e9d3b4',rough=.8);bl.mesh('floor',[(-9,-9,0),(9,-9,0),(9,2.5,0),(-9,2.5,0)],[(0,1,2,3)],fl);bl.mesh('wall',[(-9,2.5,0),(9,2.5,0),(9,2.5,8),(-9,2.5,8)],[(0,1,2,3)],bl.mat('wall','#f0dcc0',rough=.9))
    D=9.;bl.camera((cam[0],-D,cam[1]+.25),(cam[0],0,cam[1]),2*np.degrees(np.arctan(cam[2]/2/D)),w,h);bl.render(out,spp)
