import OpenEXR,numpy as np,sys
def load(p):
    f=OpenEXR.File(p,separate_channels=True);c={k:v for q in f.parts for k,v in q.channels.items()};g=lambda *n:next(c[k].pixels for k in c for m in n if k.endswith(m));return np.stack([g('Combined.'+q) for q in 'RGBA'],-1).astype(np.float32),g('Depth.Z','Depth.V').astype(np.float32)
if __name__=='__main__':
    for q in sys.argv[1:]:a,z=load(q);print(q.split('/')[-1],a.shape,z.shape,a.min(),round(float(a.max()),2),'depth',round(float(z.min()),2),np.percentile(z,[5,50,95]).round(2))
