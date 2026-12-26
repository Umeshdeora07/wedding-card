# puts a dressed person into Blender and moves it
import bpy,numpy as np,mh
from rig import *
from dress import *
import parts as pt,bl
S=.1
def yup(v): return np.stack([v[:,0],-v[:,2],v[:,1]],1)
class Actor:
    def __init__(s,d,skincol,skinmat,eyemat,iris=('#8a5226','#2a1408'),bodykeep=None,sub=2,coll=None,name='p',irissize=33.,extra_skin=None,uv=None,mask=None,div=0.):
        s.d=d;s.r=d.r;s.obs=[];s.iris=iris;s.isz=irissize;s.div=div;s.name=name;s.coll=coll
        f=mh.faces('body');V=mh.V0
        if bodykeep is not None:f=f[bodykeep(V[f].mean(1),f)]
        i=np.unique(f);mp=-np.ones(len(V),int);mp[i]=np.arange(len(i));s.bi=i;s.bob=bl.mesh(name+'skin',d.V[i],mp[f],skinmat,subsurf=sub,vcol=skincol[i],coll=coll,uv=None if uv is None else uv[i])
        if mask is not None:
            ca=s.bob.data.color_attributes['Col'];q=np.ones((len(i),4),np.float32);q[:,:3]=skincol[i];q[:,3]=mask[i];ca.data.foreach_set('color',q.ravel())
        s.eye=[]
        for sd in(1,-1):
            c,rr,D,ef=pt.eyeball(d,sd);o=bl.mesh(name+'eye',c+D*rr,ef,eyemat,vcol=pt.eyecol(D,(0,0),iris,irissize,asp=rr[0]/rr[1]),coll=coll);s.eye.append((o,c,rr,D))
        s.ob=[]
        for p in d.parts:
            if 'curve' in p:
                m,n=p['curve'];c=bpy.data.hair_curves.new(name+p['name']);c.add_curves([n]*m);a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',(p['rad']*S).astype(np.float32).ravel());o=bpy.data.objects.new(name+p['name'],c);(coll or bpy.context.scene.collection).objects.link(o);c.materials.append(p['mat'])
            else:o=bl.mesh(name+p['name'],p['v'],p['f'],p['mat'],uv=p['uv'],vcol=p['vcol'],subsurf=p['sub'],solid=p['solid']*S,smooth=p['smooth'],coll=coll)
            s.ob.append(o)
        s.place=(0,0,0,0,1)
    def put(s,v):
        x,y,z,a,k=s.place;w=yup(v)*S*k;a=np.radians(a);c,n=np.cos(a),np.sin(a);return np.stack([w[:,0]*c-w[:,1]*n+x,w[:,0]*n+w[:,1]*c+y,w[:,2]+z],1).astype(np.float32)
    def pose(s,RP,ex=None,gaze=(0,0),cloth=None,palm=None,props=None):
        r=s.r;rest=r.face(ex);dl=rest-r.rest if ex else None
        me=s.bob.data;sk=r.skin(rest,RP)
        if palm is not None:
            for sd,q in((1,'.L'),(-1,'.R')):
                m=(np.isin(WI,[IDX[b] for b in below('wrist'+q)])*WW).sum(1)>.5;sk[m,0]=palm+sd*np.maximum((sk[m,0]-palm)*sd,.004)
        me.vertices.foreach_set('co',s.put(sk[s.bi]).ravel());me.update()
        R,P=RP;h=IDX['head'];J=r.J['head']
        for (o,c,rr,D) in s.eye:
            o.data.vertices.foreach_set('co',s.put((c+D*rr-J)@R[h].T+P[h]).ravel());a=o.data.color_attributes['Col'];q=np.ones((len(D),4),np.float32);q[:,:3]=pt.eyecol(D,(gaze[0]+(s.div if c[0]>0 else -s.div),gaze[1]),s.iris,s.isz,asp=rr[0]/rr[1]);a.data.foreach_set('color',q.ravel());o.data.update()
        for p,o in zip(s.d.parts,s.ob):
            v=p['v']
            if 'src' in p and dl is not None:v=v+dl[p['src']]
            if p['bind'] is not None and dl is not None:i,w=p['bind'];v=v+(dl[i]*w[...,None]).sum(1)
            v=r.skin(v,RP,p['wi'],p['ww'])
            if cloth and p['name'] in cloth:v=cloth[p['name']](v,p,RP)
            if 'prop' in p:
                q=(props or {}).get(p['prop'])
                if callable(q):v=q(p)
                else:v=p['v']+(np.asarray(q) if q is not None and not isinstance(q,tuple) else 0) if not isinstance(q,tuple) else p['v']@np.asarray(q[1]).T+np.asarray(q[0])
            v=s.put(v)
            if 'curve' in p:o.data.attributes['position'].data.foreach_set('vector',v.ravel());o.data.update_tag()
            else:o.data.vertices.foreach_set('co',v.ravel());o.data.update()
