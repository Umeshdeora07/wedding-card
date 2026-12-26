# the hanging wedding boards: dark red, raised gold letters, gold rim, marigold strings. python boards.py name... [-s scale]
import sys,json,os,time;sys.path.insert(0,'/tmp/ghar/w')
import numpy as np,bpy,bl,hk
from hk import Decor
B='/tmp/ghar/boards/';S=json.load(open(B+'size.json'));OUT='/tmp/ghar/film/boards/';TOP=430;BOT=150;SIDE=60
def outline(w,h,d=0.,r=52,crest=52,n=14):
    """board shape: hollow corners, a pointed arch in the middle of the upper edge (x right, z up, upper edge at 0); d: this much further inside"""
    R=r+d;f=np.arcsin(d/R);a=np.linspace(f,np.pi/2-f,n);P=[]
    P+=[(-w/2+R*np.sin(t),-R*np.cos(t)) for t in a]            # upper left hollow
    c=w*.20;t=np.linspace(-1,1,33);z=crest*(np.cos(np.pi*np.abs(t))*.5+.5)**.85+crest*.35*np.exp(-(np.abs(t)/.10)**1.2);P+=[(c*u*(1-d/c*.10),v-d*(1+.05*(1-abs(u)))) for u,v in zip(t,z)]
    P+=[(w/2-R*np.cos(t),-R*np.sin(t)) for t in a]
    P+=[(w/2-R*np.sin(t),-h+R*np.cos(t)) for t in a]
    P+=[(-w/2+R*np.cos(t),-h+R*np.sin(t)) for t in a];return np.array(P)
def inset(P,d):
    A=np.roll(P,1,0);C=np.roll(P,-1,0);t=C-A;t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9);return P+np.stack([t[:,1],-t[:,0]],1)*d
def face(png):
    m=bpy.data.materials.new('face');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new;L=nt.links.new
    im=N('ShaderNodeTexImage');im.image=bpy.data.images.load(png);im.image.colorspace_settings.name='Non-Color';im.interpolation='Cubic';sp=N('ShaderNodeSeparateColor');L(im.outputs[0],sp.inputs[0])
    def ram(o,a,b):r=N('ShaderNodeMapRange');r.inputs[1].default_value,r.inputs[2].default_value=a,b;L(o,r.inputs[0]);return r.outputs[0]
    mx=N('ShaderNodeMath');mx.operation='MAXIMUM';L(sp.outputs[0],mx.inputs[0]);L(sp.outputs[1],mx.inputs[1]);bp=N('ShaderNodeBump');bp.inputs['Strength'].default_value=.9;bp.inputs['Distance'].default_value=.085;L(mx.outputs[0],bp.inputs['Height'])
    red=N('ShaderNodeBsdfPrincipled');c=N('ShaderNodeMix');c.data_type='RGBA';c.inputs[6].default_value=(*bl.srgb('#7d0b22')[:3],1.);c.inputs[7].default_value=(*bl.srgb('#a5203a')[:3],1.);L(sp.outputs[2],c.inputs[0]);L(c.outputs[2],red.inputs['Base Color']);red.inputs['Roughness'].default_value=.42;red.inputs['Coat Weight'].default_value=.35;red.inputs['Coat Roughness'].default_value=.18
    gold=N('ShaderNodeBsdfPrincipled');gold.inputs['Base Color'].default_value=(*bl.srgb('#ffd873')[:3],1.);gold.inputs['Metallic'].default_value=.80;gold.inputs['Roughness'].default_value=.26;gold.inputs['Emission Color'].default_value=(*bl.srgb('#ffbe48')[:3],1.);gold.inputs['Emission Strength'].default_value=.30
    cream=N('ShaderNodeBsdfPrincipled');cream.inputs['Base Color'].default_value=(*bl.srgb('#fff3d8')[:3],1.);cream.inputs['Roughness'].default_value=.4;cream.inputs['Emission Color'].default_value=(*bl.srgb('#ffeecb')[:3],1.);cream.inputs['Emission Strength'].default_value=.22
    for b in(red,gold,cream):L(bp.outputs[0],b.inputs['Normal'])
    a=N('ShaderNodeMixShader');L(ram(sp.outputs[0],.25,.75),a.inputs[0]);L(red.outputs[0],a.inputs[1]);L(gold.outputs[0],a.inputs[2]);b=N('ShaderNodeMixShader');L(ram(sp.outputs[1],.25,.75),b.inputs[0]);L(a.outputs[0],b.inputs[1]);L(cream.outputs[0],b.inputs[2]);o=N('ShaderNodeOutputMaterial');L(b.outputs[0],o.inputs[0]);return m
def make(n,sc=1.4,spp=14):
    w,h=S[n][:2];hk.PROTO.clear() if hasattr(hk,'PROTO') else None;s=bl.reset();u=.01;P=outline(w,h);Q=inset(P,3);th=.16
    gold=bl.mat('rim','#ffc64a',rough=.24,metal=.92);k=len(P)
    # the face: a fan of triangles is not good for a hollow shape, so one flat many-cornered face
    me=bpy.data.meshes.new('f');v=[(x*u,0,z*u) for x,z in Q];me.from_pydata(v,[],[tuple(range(len(v)))]);uv=me.uv_layers.new();me.polygons[0].flip() if me.polygons[0].normal.y>0 else None
    for l in me.loops:x,_,z=v[l.vertex_index];uv.data[l.index].uv=((x/u+w/2)/w,1+z/u/h)
    me.materials.append(face(B+n+'.png'));o=bpy.data.objects.new('f',me);s.collection.objects.link(o)
    side=bl.mat('side','#5c0a1a',rough=.5);bl.mesh('sd',[(x*u,0,z*u) for x,z in P]+[(x*u,th,z*u) for x,z in P],[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],side)
    from cloth_tube import ring
    ring('r1',np.c_[P[:,0]*u,np.full(k,-.03),P[:,1]*u],.105,gold);ring('r2',np.c_[(I:=outline(w,h,25))[:,0]*u,np.full(k,-.01),I[:,1]*u],.028,gold)
    D=Decor(hi=True,seed=4);W,H=w*u,h*u
    for sd in(-1,1):
        x=sd*W*.385;D.string([(x,-.02,.16),(x,-.02,.16+(TOP+60)*u)],.36,'oy',pack=.50);D.one((x,-.12,.10),.62,'r');D.one((x-.30,-.05,.02),.44,'y');D.one((x+.30,-.05,.02),.44,'o')
        for c,z in(('o',-H+.10),):D.one((sd*(W/2-.16),-.10,z),.60,c);D.one((sd*(W/2-.52),-.08,z-.06),.42,'y');D.one((sd*(W/2+.02),-.08,z+.40),.42,'y')
    D.one((0,-.10,.66),.50,'r');[D.one((q*.36,-.05,.60),.36,'y') for q in(-1,1)]
    m=6;xs=np.linspace(-W/2+.62,W/2-.62,m+1);[D.string(hk.sag((xs[i],-.06,-H-.06),(xs[i+1],-.06,-H-.06),.30,24),.235,'oy' if i%2 else 'yo',pack=.72) for i in range(m)]
    for i in range(1,m):D.drop((xs[i],-.07,-H-.10),.42 if i%2 else .66,.235,'oy');
    D.leaves([(xs[0]+.1,-.02,-H-.05),(xs[-1]-.1,-.02,-H-.05)],.30,.46);D.flush()
    # light: large warm lamps, a bright and dark world for the gold
    bl.area('k',(-7,-13,7),(0,0,-H/2),6,2300,'#fff1dc');bl.area('f',(9,-10,-2),(0,0,-H/2),7,760,'#ffd9b0');bl.area('t',(0,-3,9),(0,0,-H*.4),5,620,'#ffe9c4')
    wd=bpy.data.worlds.new('w');s.world=wd;wd.use_nodes=True;nt=wd.node_tree;nt.nodes.clear();tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tc.outputs['Generated'],sp.inputs[0]);cr=nt.nodes.new('ShaderNodeValToRGB');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-1;nt.links.new(sp.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],cr.inputs[0]);e=cr.color_ramp.elements;e[0].position=.30;e[0].color=(.10,.03,.02,1);e[1].position=.75;e[1].color=(.95,.72,.42,1);x=e.new(.52);x.color=(.80,.56,.29,1);bg=nt.nodes.new('ShaderNodeBackground');bg.inputs[1].default_value=.75;ou=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(cr.outputs[0],bg.inputs[0]);nt.links.new(bg.outputs[0],ou.inputs[0])
    iw,ih=w+2*SIDE,h+TOP+BOT;cz=(TOP-(h+BOT))/2*u;c=bl.camera((0,-40,cz),(0,0,cz),30,round(iw*sc),round(ih*sc));c.data.type='ORTHO';c.data.ortho_scale=max(iw,ih)*u;c.data.sensor_fit='AUTO'
    s.render.film_transparent=True;s.cycles.samples=spp;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='16';s.render.filepath=OUT+n+'.exr';t=time.time();bpy.ops.render.render(write_still=True);print(n,round(iw*sc),round(ih*sc),round(time.time()-t,1),'s',flush=True)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);a=sys.argv[1:];sc=1.4
    if '-s' in a:i=a.index('-s');sc=float(a[i+1]);del a[i:i+2]
    for n in a or list(S):make(n,sc)
