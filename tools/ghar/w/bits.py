# small things for the film: gate leaves, marigold curtain, petals. python bits.py what...
import sys,os,time;sys.path.insert(0,'/tmp/ghar/w')
import numpy as np,bpy,bl,hk
from hk import Decor
OUT='/tmp/ghar/film/bits/';os.makedirs(OUT,exist_ok=True)
def shoot(n,x0,x1,z0,z1,px,spp=24,y=-30,ly=0.):
    """straight-on picture without perspective of the piece x0..x1, z0..z1"""
    s=bpy.context.scene;w,h=x1-x0,z1-z0;c=bl.camera(((x0+x1)/2,y,(z0+z1)/2),((x0+x1)/2,ly,(z0+z1)/2),30,round(w*px),round(h*px));c.data.type='ORTHO';c.data.ortho_scale=max(w,h);c.data.sensor_fit='AUTO';c.data.clip_end=200;s.render.film_transparent=True;s.cycles.samples=spp;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='16';s.render.filepath=OUT+n+'.exr';t=time.time();bpy.ops.render.render(write_still=True);print(n,round(w*px),round(h*px),round(time.time()-t,1),'s',flush=True)
def gate(mode='day'):
    s=bl.reset();import street;street.build(mode=mode,gate=True);keep=[o.name for c in('gateL','gateR') for o in bpy.data.collections[c].all_objects]
    for o in bpy.data.objects:
        if o.type not in('LIGHT','CAMERA') and o.name not in keep:o.visible_camera=False
    for sd,n in((-1,'L'),(1,'R')):
        bpy.data.collections['gate'+('R' if sd<0 else 'L')].hide_render=False
        for o in bpy.data.collections['gate'+('R' if sd<0 else 'L')].all_objects:o.visible_camera=False
        for o in bpy.data.collections['gate'+n].all_objects:o.visible_camera=True
        shoot(f'gate{n}_{mode}',-1.74 if sd<0 else 0.,0. if sd<0 else 1.74,0.,4.27,420,32,y=-8.)
def lamps(H=9.):
    s=bpy.context.scene;bl.area('k',(-7,-13,H+5),(0,0,H*.6),7,3600,'#fff1dc');bl.area('f',(9,-11,H*.3),(0,0,H*.45),8,1500,'#ffd9b0');w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,.86,.66,1);w.node_tree.nodes['Background'].inputs[1].default_value=.42
def curtain():
    """a full curtain of marigold strings with leaves between them; it swings through the picture between two scenes. Eight strings are drawn and set side by side three times"""
    s=bl.reset();hk.PROTO.clear();D=Decor(hi=False,seed=9);r=np.random.default_rng(5);H=21.;st=15./22;n=8;W=n*st;L_=[H*(1-.05*r.random()) for _ in range(n)]
    for i in range(-1,n+1):
        x=st*(i+.5);j=i%n;L=L_[j];y=.35*(j%2);D.string([(x,y,H),(x+.05*np.sin(j),y,H-L+1.2)],.62 if j%2==0 else .52,('oy','yo','ow','yr')[j%4],pack=.56);D.one((x,y,H-L+.7),.95,'r');D.one((x,y,H-L+.15),.55,'y')
    for i in range(-2,n*2+2):
        x=st*(i+.5)/2;D.leaves([(x,.6,H),(x,.6,1.4)],.42,.85)
    D.flush();lamps(H/2);shoot('curtain8',0,W,0,H,84,10,y=-30)
    import see,OpenEXR;e=see.lay(OUT+'curtain8.exr');e=np.tile(e,(1,3,1)).astype(np.float16);OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGBA':e}).write(OUT+'curtain.exr');print(e.shape)
def petals():
    """marigold and rose petals tumbling: 16 pictures each in a row"""
    s=bl.reset();lamps(0.);cols=(('o','#ff8a10','#e05a00'),('y','#ffcf2a','#f09a00'),('p','#f0508f','#c01858'));u=np.linspace(-1,1,13);t=np.linspace(0,1,15)
    for k,(c,a,b) in enumerate(cols):
        wd=np.sin(np.pi*np.minimum(1,t**.72*.96))**.75*(.46 if c!='p' else .60);V=[];C=[]
        for i,q in enumerate(t):
            for v in u:V.append((v*wd[i],.20*(v*v)*wd[i]+.28*(q-.5)**2-.05*np.sin(5*q)+.02*np.sin(9*v),(q-.5)*1.15+(.05*np.cos(5*v) if i==14 else 0)));C.append(q)
        F=[(i*13+j,i*13+j+1,(i+1)*13+j+1,(i+1)*13+j) for i in range(14) for j in range(12)];A,B=(np.array(bl.srgb(h)) for h in(a,b));q=np.array(C)[:,None]
        for f in range(16):
            o=bl.mesh(f'p{c}{f}',V,F,bl.mat('pt'+c,a,rough=.55,vcol='Col',sheen=.4,sss=.2,sssr=(1,.5,.2),sssc=.05),smooth=True,vcol=B*(1-q)+A*q);w=2*np.pi*f/16;o.rotation_euler=(w,.5*np.sin(w)+.3*k,w*1.0+k);o.location=(f*1.6,0,-k*1.6)
    shoot('petals',-.8,16*1.6-.8,-2*1.6-.8,.8,80,24)
if __name__=='__main__':
    for w in sys.argv[1:]:
        if w=='gate':gate()
        elif w=='curtain':curtain()
        elif w=='petals':petals()
