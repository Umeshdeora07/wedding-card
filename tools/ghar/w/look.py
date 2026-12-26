# from the light values of a plate to a picture: glow of the lamps, soft shoulder; also puts layers together for a look. python look.py out.jpg cols name...
import sys,numpy as np;sys.path.insert(0,'/tmp/ghar/w')
from exr import load
from scipy.ndimage import gaussian_filter as G
from PIL import Image
P='/tmp/ghar/film/plates/'
def glow(rgb,k=1.,th=1.05,cap=7.):
    """light that spills round the lamps, three widths"""
    h=np.clip(rgb-th,0,cap);s=rgb.shape[1]/1080;return k*sum(w*np.stack([G(h[...,c],r*s) for c in range(3)],-1) for r,w in((3.5,.50),(11,.30),(34,.20)))
def tone(x):
    """linear light to picture values with a soft shoulder above .8"""
    x=np.maximum(x,0);a=.78;y=np.where(x<a,x,a+(1-a)*(1-np.exp(-(x-a)/(1-a)*.85)));return np.where(y<=.0031308,12.92*y,1.055*np.power(np.maximum(y,1e-9),1/2.4)-.055)
SKY={'a':((.10,.30,.68),(.78,.80,.72)),'b':((.10,.30,.68),(.60,.78,.90)),'e':((.004,.006,.03),(.03,.02,.10)),'f':((.05,.05,.20),(.85,.36,.22)),'g':((.003,.006,.03),(.03,.03,.12)),'h':((.01,.004,.02),(.03,.01,.04)),'i':((.003,.006,.03),(.03,.03,.12))}
def comp(k,n):
    import os
    a,z=load(f'{P}{k}{n}_0.exr');c=a[...,:3]+glow(a[...,:3]);h=np.linspace(0,1,c.shape[0])[:,None,None];s=SKY.get(k,((1,1,1),(1,1,1)));c=c+(1-a[...,3:])*(np.array(s[0])*(1-h)+np.array(s[1])*h)
    f=f'{P}{k}{n}_1.exr'
    if os.path.exists(f):b,zb=load(f);m=(zb<z+.03)[...,None];q=b*m;c=q[...,:3]+glow(q[...,:3])+c*(1-q[...,3:])
    return Image.fromarray((np.clip(tone(c),0,1)*255+.5).astype(np.uint8))
if __name__=='__main__':
    out,cols=sys.argv[1],int(sys.argv[2]);I=[comp(q[0],q[1]) for q in sys.argv[3:]];w,h=I[0].size;W=Image.new('RGB',(cols*w,-(-len(I)//cols)*h))
    for i,im in enumerate(I):W.paste(im,(i%cols*w,i//cols*h))
    W.save(out,quality=92);print(W.size)
