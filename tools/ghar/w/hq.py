import sys;sys.path.insert(0,'/tmp/ghar/w')
import see,numpy as np
from look import tone
from PIL import Image
A='/tmp/ghar/film/acts/';I=[]
for q in sys.argv[2:]:
    n,i=q.split(':')[:2];e=see.lay(A+f'{n}/{int(i):03d}.exr');c=e[...,:3]+(1-e[...,3:])*np.array([.30,.22,.14]);im=Image.fromarray((np.clip(tone(c),0,1)*255).astype(np.uint8))
    if q.count(':')>1:x0,y0,x1,y1=[float(v) for v in q.split(':')[2].split(',')];im=im.crop((round(x0*im.width),round(y0*im.height),round(x1*im.width),round(y1*im.height)))
    if q.count(':')>2:k=float(q.split(':')[3]);im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    I.append(im)
W=Image.new('RGB',(sum(i.width for i in I),max(i.height for i in I)));x=0
for i in I:W.paste(i,(x,0));x+=i.width
W.save(sys.argv[1]);print(W.size)
