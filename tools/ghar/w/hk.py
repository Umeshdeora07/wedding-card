# building kit for the home: boxes, turned pieces, flowers, lights, cloth. metres, z up, street at y<0
import bpy,numpy as np,math,os,bl
from mathutils import Matrix,Vector
HX=os.path.dirname(os.path.abspath(__file__))+'/hx/'
A=lambda *a:np.asarray(a,float)
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def coll(n):
    c=bpy.data.collections.get(n)
    if not c:c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c)
    return c
CUR=['home']
def use(n):CUR[0]=n
def surf(name,color=None,tex=None,size=(1,1),rough=.7,bump=0.,dist=.02,metal=0.,coat=0.,spec=.4,noise=0.,nscale=3.,tint=None,emit=None,estr=0.,var=0.,sss=0.,off=(0,0),flat=False,rot=0.,ref=None):
    """a painted surface; pictures are laid on by position in the room (box projection), size = metres of one picture"""
    m=bpy.data.materials.get(name)
    if m:return m
    m=bl.mat(name,color or '#ffffff',rough=rough,metal=metal,coat=coat,spec=spec,emit=emit,estr=estr,sss=sss,sssc=.04);nt=m.node_tree;b=nt.nodes['Principled BSDF'];N=nt.nodes.new;L=nt.links.new;tc=N('ShaderNodeTexCoord');geo=N('ShaderNodeNewGeometry');P=geo.outputs['Position'];nor=None
    def img(f,colr):
        mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/size[0],1/size[0],1/size[1]) if not flat else (1/size[0],1/size[1],1);mp.inputs['Location'].default_value=(off[0],off[0],off[1]) if not flat else (off[0],off[1],0);mp.inputs['Rotation'].default_value=(0,0,rot);L(P,mp.inputs['Vector']);i=N('ShaderNodeTexImage');i.image=bpy.data.images.load(HX+f+'.png',check_existing=True);i.projection='BOX' if not flat else 'FLAT';i.projection_blend=.05 if not flat else 0
        if not colr:i.image.colorspace_settings.name='Non-Color'
        L(mp.outputs[0],i.inputs['Vector']);return i.outputs['Color']
    if tex:
        c=img(tex,True)
        if tint:
            x=N('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;L(c,x.inputs['A']);x.inputs['B'].default_value=(*bl.srgb(tint),1);c=x.outputs['Result']
        L(c,b.inputs['Base Color'])
        if bump:
            q=N('ShaderNodeBump');q.inputs['Strength'].default_value=bump;q.inputs['Distance'].default_value=dist;L(img(tex+'_h',False),q.inputs['Height']);nor=q
    if noise or var:
        n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=nscale;n.inputs['Detail'].default_value=6;L(P,n.inputs['Vector'])
        if noise:
            q=N('ShaderNodeBump');q.inputs['Strength'].default_value=noise;q.inputs['Distance'].default_value=.01;L(n.outputs[0],q.inputs['Height'])
            if nor:L(nor.outputs[0],q.inputs['Normal'])
            nor=q
        if var and not tex:
            x=N('ShaderNodeMix');x.data_type='RGBA';L(n.outputs[0],x.inputs['Factor']);c=np.array(bl.srgb(color));x.inputs['A'].default_value=(*np.clip(c*(1-var),0,1),1);x.inputs['B'].default_value=(*np.clip(c*(1+var),0,1),1);L(x.outputs['Result'],b.inputs['Base Color'])
    if nor:L(nor.outputs[0],b.inputs['Normal'])
    return m
def decal(name,png,emit=0.,rough=.8):
    """a picture with a clear ground, for signs and rangoli"""
    m=bpy.data.materials.get(name)
    if m:return m
    m=bl.mat(name,'#ffffff',rough=rough,tex=png,alpha='tex')
    if emit:
        nt=m.node_tree;b=nt.nodes['Principled BSDF'];i=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0];nt.links.new(i.outputs['Color'],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
    return m
class Kit:
    """collects boxes and pieces of one material and makes one object of each group"""
    def __init__(s):s.g={}
    def _g(s,mat,bev,smooth):
        k=(mat.name,bev,smooth,CUR[0]);return s.g.setdefault(k,dict(v=[],f=[],n=0,m=mat))
    def add(s,v,f,mat,bev=0.,smooth=False):
        g=s._g(mat,bev,smooth);v=np.asarray(v,float);g['v'].append(v);g['f']+=[[int(i)+g['n'] for i in q if i>=0] for q in f];g['n']+=len(v)
    def box(s,x0,x1,y0,y1,z0,z1,mat,bev=.012,rot=0.,at=None):
        s.k=getattr(s,'k',0)+1;e=.0002+.0011*((s.k*.6180339)%1)      # no two faces may lie exactly in one plane
        x0-=e;x1+=e;y0-=e;y1+=e;z0-=e;z1+=e
        v=np.array([(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)],float)
        if rot:
            c=np.array(at if at is not None else ((x0+x1)/2,(y0+y1)/2));a=math.radians(rot);R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]);v[:,:2]=(v[:,:2]-c)@R.T+c
        s.add(v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mat,bev)
    def prism(s,poly,a0,a1,mat,axis='y',bev=.0,smooth=False,cap=True):
        """an outline drawn on a wall (axis = the direction of its thickness), from a0 to a1"""
        P=np.asarray(poly,float);n=len(P);area=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))
        if area<0:P=P[::-1]
        def put(a):
            o=np.full(n,a)
            return np.stack([P[:,0],o,P[:,1]],1) if axis=='y' else np.stack([o,P[:,0],P[:,1]],1) if axis=='x' else np.stack([P[:,0],P[:,1],o],1)
        v=np.concatenate([put(a0),put(a1)]);f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        if cap:f+=[tuple(range(n))[::-1],tuple(range(n,2*n))]
        s.add(v,f,mat,bev,smooth)
    def lathe(s,prof,at,mat,n=20,bev=0.,smooth=True,scale=1.,axis='z',cap=True):
        """turned piece: prof = [(radius, height)...]"""
        p=np.asarray(prof,float)*scale;a=np.linspace(0,2*np.pi,n,endpoint=False);v=np.array([(r*np.cos(q),r*np.sin(q),h) for r,h in p for q in a])
        if axis=='y':v=np.stack([v[:,0],-v[:,2],v[:,1]],1)
        if axis=='x':v=np.stack([v[:,2],v[:,1],-v[:,0]],1)
        m=len(p);f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)]
        if cap and p[0][0]>1e-4:f.append(tuple(range(n))[::-1])
        if cap and p[-1][0]>1e-4:f.append(tuple(range((m-1)*n,m*n)))
        s.add(v+np.asarray(at,float),f,mat,bev,smooth)
    def tube(s,path,r,mat,n=10,smooth=True,cap=True):
        P=np.asarray(path,float);r=np.broadcast_to(np.asarray(r,float),(len(P),));t=nrm(np.gradient(P,axis=0));u=np.zeros_like(P);g=np.array([0,0,1.]) if abs(t[0][2])<.9 else np.array([1.,0,0])
        for i in range(len(P)):g=nrm(g-t[i]*(g@t[i]));u[i]=g
        w=np.cross(t,u);a=np.linspace(0,2*np.pi,n,endpoint=False);v=(P[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w[:,None])).reshape(-1,3);m=len(P);f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)]
        if cap:f+=[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]
        s.add(v,f,mat,0.,smooth)
    def ball(s,c,r,mat,nu=16,nv=10,sq=(1,1,1)):
        h=np.linspace(-np.pi/2,np.pi/2,nv);s.lathe_sq([(np.cos(a)*r,np.sin(a)*r) for a in h],c,mat,nu,sq)
    def lathe_sq(s,prof,c,mat,n,sq):
        p=np.asarray(prof,float);a=np.linspace(0,2*np.pi,n,endpoint=False);v=np.array([(r*np.cos(q)*sq[0],r*np.sin(q)*sq[1],h*sq[2]) for r,h in p for q in a]);m=len(p);s.add(v+np.asarray(c,float),[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)],mat,0.,True)
    def quad(s,pts,mat,uv=((0,0),(1,0),(1,1),(0,1)),name='decal'):
        ob=bl.mesh(name,pts,[(0,1,2,3)],mat,smooth=False,uv=np.array(uv,float),coll=coll(CUR[0]));return ob
    def grid(s,P,mat,smooth=True,solid=0.,uv=None,name='sheet',sub=0):
        """a cloth or other sheet from a k x m grid of points"""
        P=np.asarray(P,float);k,m=P.shape[:2];f=[(j*m+i,j*m+i+1,(j+1)*m+i+1,(j+1)*m+i) for j in range(k-1) for i in range(m-1)]
        if uv is None:u,v=np.meshgrid(np.linspace(0,1,m),np.linspace(0,1,k));uv=np.stack([u,v],-1)
        return bl.mesh(name,P.reshape(-1,3),f,mat,smooth=smooth,uv=np.asarray(uv,float).reshape(-1,2),coll=coll(CUR[0]),solid=solid,subsurf=sub)
    def flush(s):
        for (mn,bev,smooth,cn),g in s.g.items():
            o=bl.mesh('g_'+mn,np.concatenate(g['v']),g['f'],g['m'],smooth=smooth,coll=coll(cn))
            if bev:
                m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=2;m.limit_method='ANGLE';m.angle_limit=.6;m.harden_normals=False
        s.g={}
# ---------------------------------------------------------------- many small things (flowers, leaves, lamps) as copies of one model
PROTO={}
def proto(name,v,f,mat,vcol=None,smooth=True):
    """a model that is copied; kept out of the picture itself"""
    if name in PROTO:return PROTO[name]
    c=coll('protos');o=bl.mesh('P_'+name,v,f,mat,smooth=smooth,vcol=vcol,coll=c);PROTO[name]=(o.data);bpy.data.objects.remove(o);return PROTO[name]
def scatter(name,me,pos,scale,normal=None,seed=0,spin=True):
    """copies of the model me at the points pos: one tiny face for each copy carries its place, direction and size"""
    pos=np.asarray(pos,float);n=len(pos);r=np.random.default_rng(abs(int(seed)))
    if n==0:return
    z=nrm(r.normal(size=(n,3))) if normal is None else nrm(np.broadcast_to(np.asarray(normal,float),(n,3)));a=r.normal(size=(n,3)) if spin else np.broadcast_to(np.array([1.,.001,.002]),(n,3));x=nrm(a-z*(a*z).sum(1,keepdims=True));y=np.cross(z,x);h=np.broadcast_to(np.asarray(scale,float),(n,))[:,None]*.5
    v=np.stack([pos-x*h-y*h,pos+x*h-y*h,pos+x*h+y*h,pos-x*h+y*h],1).reshape(-1,3);p=bl.mesh('S_'+name,v,(np.arange(4*n).reshape(n,4)).tolist(),None,smooth=False,coll=coll(CUR[0]))
    c=bpy.data.objects.new('C_'+name,me);coll(CUR[0]).objects.link(c);c.parent=p;p.instance_type='FACES';p.use_instance_faces_scale=True;p.instance_faces_scale=1.;p.show_instancer_for_render=False;return p
def rose(petals=74,seed=1,hi=True):
    """a marigold head, 1 unit wide: many short ruffled petals on a ball"""
    r=np.random.default_rng(seed);V=[];F=[];C=[];k=0;m=3 if hi else 2
    for i in range(petals):
        t=(i+.5)/petals;ph=i*2.39996;el=np.arccos(1-1.62*t);d=np.array([np.sin(el)*np.cos(ph),np.sin(el)*np.sin(ph),np.cos(el)]);u=nrm(np.cross(d,[.01,.02,1.]));w=np.cross(u,d) ;up=nrm(np.cross(d,u));L=.20+.05*r.random();W=.15+.05*t;b=.27+.10*np.sin(el)
        for j in range(m):
            for q in(-1,0,1) if hi else(-1,1):
                s=j/(m-1);ruf=.035*np.sin(q*2.+i)*s;p=d*(b+L*s*.55+ruf)+up*(s*L*.42-.02)*(-1 if el>1.2 else 1)*np.sin(el)**.5+u*q*W*(.35+.65*s)*.5*(1.05 if q else 1);V.append(p);C.append(.52+.48*s-.10*r.random())
        c=3 if hi else 2
        for j in range(m-1):
            for q in range(c-1):F.append((k+j*c+q,k+j*c+q+1,k+(j+1)*c+q+1,k+(j+1)*c+q))
        k+=m*c
    V=np.array(V);V/=np.abs(V).max()*2;core=len(V);n=8;a=np.linspace(0,2*np.pi,n,endpoint=False)
    for h in(-.30,-.1,.12,.26):
        rr=np.sqrt(max(.0,.10-h*h))*.95+.03;V=np.concatenate([V,np.stack([rr*np.cos(a),rr*np.sin(a),np.full(n,h)],1)]);C+=[.34]*n
    for j in range(3):
        for i in range(n):F.append((core+j*n+i,core+j*n+(i+1)%n,core+(j+1)*n+(i+1)%n,core+(j+1)*n+i))
    return V,F,np.array(C)
FCOL={'o':('#ff8a10','#d24a00'),'y':('#ffc81e','#e08a00'),'w':('#fffaf0','#e6d9b8'),'p':('#f0418a','#a80f4e'),'r':('#d81e2c','#7c0713'),'k':('#ffb3d0','#e0588f')}
def flowermat(k):
    m=bpy.data.materials.get('fl_'+k)
    if m:return m
    a,b=FCOL[k];m=bl.mat('fl_'+k,a,rough=.65,vcol='Col',sheen=.3,spec=.2,sss=.25,sssr=(1,.6,.2),sssc=.03);return m
def flower(k,hi):
    n=f'fl_{k}_{int(hi)}'
    if n in PROTO:return PROTO[n]
    v,f,c=rose(74 if hi else 26,1 if hi else 2,hi);a,b=(np.array(bl.srgb(q)) for q in FCOL[k]);t=np.clip((c-.35)/.6,0,1)[:,None];return proto(n,v,f,flowermat(k),vcol=b*(1-t)+a*t)
def sag(a,b,s,n=40):
    a,b=np.asarray(a,float),np.asarray(b,float);t=np.linspace(0,1,n)[:,None];p=a+(b-a)*t;p[:,2]-=(4*s*(t*(1-t))[:,0]);return p
def along(P,step):
    P=np.asarray(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(1,int(round(d[-1]/step)));t=np.linspace(0,d[-1],n+1);return np.stack([np.interp(t,d,P[:,k]) for k in range(3)],1)
class Decor:
    """collects flowers, leaves and lamps and makes them all at the end"""
    def __init__(s,hi=False,seed=1):s.f={};s.hi=hi;s.r=np.random.default_rng(seed);s.lv=[];s.lt={}
    def string(s,P,size=.085,cols='oy',hi=None,pack=.62,fat=1):
        """a garland along the line P; cols are laid in turn in blocks (o orange, y yellow, w white, p pink, r red)"""
        q=along(P,size*pack);k=len(cols);b=max(1,int(round(6/len(set(cols)))))
        for i,p in enumerate(q):
            for _ in range(fat):s.f.setdefault((cols[(i//b)%k],s.hi if hi is None else hi),[]).append((*(p+s.r.normal(0,size*(.07 if fat==1 else .22),3)),size*s.r.uniform(.92,1.12)))
        return q
    def swags(s,a,b,n,sagd,size=.085,cols='oy',drop=0.,hi=None,tassel=True,dcols=None):
        """n hanging bows between a and b, with strings that hang down where the bows meet"""
        a,b=np.asarray(a,float),np.asarray(b,float)
        for i in range(n):s.string(sag(a+(b-a)*i/n,a+(b-a)*(i+1)/n,sagd,30),size,cols,hi)
        if drop:
            for i in range(n+1):s.drop(a+(b-a)*i/n,drop,size,dcols or cols[::-1],hi)
    def drop(s,p,L,size=.085,cols='oy',hi=None,end='r'):
        p=np.asarray(p,float);s.string(np.stack([p,p-[0,0,L]]),size,cols,hi)
        if end:s.one(p-[0,0,L+size*.5],size*1.5,end,hi)
    def one(s,p,size,c='o',hi=None):s.f.setdefault((c,s.hi if hi is None else hi),[]).append((*p,size))
    def ball(s,p,R,size=.09,cols='oy',hi=None):
        n=int(12.5*(R/size)**2*.95)
        for i in range(n):
            t=(i+.5)/n;e=np.arccos(1-2*t);a=i*2.39996;s.one(np.asarray(p)+R*np.array([np.sin(e)*np.cos(a),np.sin(e)*np.sin(a),np.cos(e)]),size*s.r.uniform(.95,1.15),cols[i%len(cols)],hi)
    def leaves(s,P,step=.10,L=.20,n=(0,-1,0)):
        """mango leaves hanging from the line P"""
        for p in along(P,step):s.lv.append((*p,L*s.r.uniform(.85,1.1),*n))
    def lights(s,P,step=.16,r=.016,col='warm'):
        s.lt.setdefault((col,r),[]).extend(along(P,step).tolist())
    def curtain(s,a,b,step,L,ls=.16,r=.014,col='warm',var=.25):
        """strings of small lamps that hang down between a and b"""
        a,b=np.asarray(a,float),np.asarray(b,float);n=int(round(np.linalg.norm(b-a)/step))
        for i in range(n+1):
            p=a+(b-a)*i/n;l=L*(1-var*(i%2));s.lights(np.stack([p,p-[0,0,l]]),ls,r,col if isinstance(col,str) else col[i%len(col)])
    def flush(s,lamp=6.):
        for (c,hi),q in s.f.items():q=np.array(q);scatter('fl'+c+str(int(hi)),flower(c,hi),q[:,:3],q[:,3],seed=len(q))
        if s.lv:
            q=np.array(s.lv);t=np.linspace(0,1,7);w=np.sin(np.pi*t**.75)*.16;v=np.concatenate([np.stack([-w,.05*np.sin(t*3),-t],1),np.stack([0*w,.05*np.sin(t*3)+.05*np.sin(np.pi*t),-t],1),np.stack([w,.05*np.sin(t*3),-t],1)]);v=np.stack([v[:,0],v[:,2],-v[:,1]],1);f=[(i+7*k,i+7*(k+1),i+1+7*(k+1),i+1+7*k) for k in range(2) for i in range(6)];me=proto('mango',v,f,surf('mango','#3f8f2e',rough=.4,coat=.2,sss=.15));z=q[:,4:7];n=len(q);r=np.random.default_rng(4);nz=nrm(z+r.normal(0,.16,(n,3)));y=np.broadcast_to(np.array([0,0,1.]),(n,3))+r.normal(0,.10,(n,3));y=nrm(y-nz*(y*nz).sum(1,keepdims=True));x=np.cross(y,nz);h=q[:,3:4]/2;P=q[:,:3];V=np.stack([P-x*h-y*h,P+x*h-y*h,P+x*h+y*h,P-x*h+y*h],1).reshape(-1,3);p=bl.mesh('S_mango',V,np.arange(4*n).reshape(n,4).tolist(),None,smooth=False,coll=coll(CUR[0]));c=bpy.data.objects.new('C_mango',me);coll(CUR[0]).objects.link(c);c.parent=p;p.instance_type='FACES';p.use_instance_faces_scale=True;p.show_instancer_for_render=False
        for (col,r),q in s.lt.items():
            c={'warm':'#ffc46a','white':'#fff3da','pink':'#ff4f9a','green':'#4dff8a','blue':'#4aa8ff','red':'#ff4a3a','gold':'#ffb030','violet':'#b06aff'}[col];n=10;a=np.linspace(0,2*np.pi,n,endpoint=False);h=np.linspace(-np.pi/2,np.pi/2,6);v=np.array([(np.cos(e)*np.cos(b),np.cos(e)*np.sin(b),np.sin(e)*1.25) for e in h for b in a]);f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(5) for i in range(n)]
            me=proto('lamp_'+col,v,f,bl.mat('lamp_'+col,c,rough=.3,emit=c,estr=lamp));scatter('lt'+col,me,np.array(q),2*r,normal=(0,0,1))
        s.f={};s.lv=[];s.lt={}
