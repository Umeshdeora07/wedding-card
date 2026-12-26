# full-size film pictures side by side: python full.py out.jpg scale t...
import sys,time;sys.path.insert(0,'/tmp/ghar/w')
import film,os
from PIL import Image
F=film.Film(1080,1920);k=float(sys.argv[2]);I=[]
for t in sys.argv[3:]:
    t0=time.time();m=Image.fromarray(F.frame(float(t),os.environ.get('L','en')));print(t,round(time.time()-t0,2),'s');I.append(m.resize((round(1080*k),round(1920*k)),Image.LANCZOS) if k!=1 else m)
W=Image.new('RGB',(sum(i.width for i in I),I[0].height));x=0
for i in I:W.paste(i,(x,0));x+=i.width
W.save(sys.argv[1],quality=93)
