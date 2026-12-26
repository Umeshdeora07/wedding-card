# a look at people over their plate: python see.py out.jpg plate(e.g. a5 or none) act frame [act frame ...] (all with the camera of the first act)
import sys,json,numpy as np;sys.path.insert(0,'/tmp/ghar/w')
import OpenEXR,os
from look import tone,glow,SKY
from exr import load
from PIL import Image
A='/tmp/ghar/film/acts/'
def lay(p):
    c=OpenEXR.File(p).channels();k=list(c)[0];return c[k].pixels.astype(np.float32) if c[k].pixels.ndim==3 else np.stack([c[q].pixels for q in 'RGBA'],-1).astype(np.float32)
def pic(e):
    """linear picture with premultiplied alpha -> display colour and alpha; shadows keep their strength"""
    a=np.clip(e[...,3],0,1);c=e[...,:3]/np.maximum(a,1e-4)[...,None];l=c.max(-1);k=np.clip(1-l/.02,0,1);a2=a*(1-k)+k*(1-np.power(1-a,1/2.2));return tone(c),a2
if __name__=='__main__':
    out,bgname=sys.argv[1:3];q=sys.argv[3:];m=json.load(open(A+q[0]+'/meta.json'));e0=lay(A+q[0]+'/%03d.exr'%int(q[1]));b=m['box'];sc=e0.shape[1]/max(1,(b[1]-b[0]));W=round(sc);H=round(W*16/9);im=np.zeros((H,W,3))+np.array([.75,.70,.62])
    if bgname!='none':
        from look import comp;bg=comp(bgname[0],bgname[1]);im=np.asarray(bg.resize((W,H),Image.LANCZOS)).astype(float)/255
    for n,i in zip(q[::2],q[1::2]):
        m=json.load(open(A+n+'/meta.json'));b=m['box'];c,a=pic(lay(A+n+'/%03d.exr'%int(i)));x=round(b[0]*W);y=round((1-b[3])*H);h,w=a.shape;h=min(h,H-y);w=min(w,W-x);im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-a[:h,:w,None])+c[:h,:w]*a[:h,:w,None]
    Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(out,quality=93);print(im.shape)
