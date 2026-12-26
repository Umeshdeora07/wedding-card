import numpy as np,bl
def ring(name,P,r,mat,n=12):
    """closed tube along P"""
    P=np.asarray(P,float);k=len(P);t=np.roll(P,-1,0)-np.roll(P,1,0);t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9);y=np.array([0,1.,0]);u=np.cross(t,y);u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-9);a=np.linspace(0,2*np.pi,n,endpoint=False);V=np.concatenate([P+r*(np.cos(b)*u+np.sin(b)*y) for b in a]);return bl.mesh(name,V,[(i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j) for i in range(n) for j in range(k)],mat,smooth=True)
