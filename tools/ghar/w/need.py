# which in-between pictures are needed: python need.py name [truth] : for every missing picture how far things move between its neighbours
import sys;sys.path.insert(0,'.')
import film,numpy as np
from look import tone
n=sys.argv[1];a=film.Act(n);L=a.have();b=film.Act(sys.argv[2]) if len(sys.argv)>2 else None;R=[]
for i in range(a.n):
    if i in L:continue
    lo=max([q for q in L if q<i],default=L[-1]);hi=min([q for q in L if q>i],default=L[0]);f=a.flow(lo,hi);m=np.hypot(f[...,0],f[...,1])[a.raw(lo)[...,3]>.5];p=float(np.percentile(m,99.5));e=0
    if b:
        x=np.asarray(a.at(a.T*i/a.n));y=np.asarray(b.raw(i));g=lambda q:tone(q[...,:3]+(1-q[...,3:])*.18);d=np.abs(g(x)-g(y)).max(-1);e=float((d>.22).sum())
    R.append((i,round(p,1),e))
print(n,len(L),R)
