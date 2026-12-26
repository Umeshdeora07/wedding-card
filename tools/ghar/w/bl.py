# small helpers around Blender: meshes from arrays, materials, lights, camera, render
import bpy,numpy as np,math,time
from mathutils import Vector,Matrix
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.render.threads_mode='AUTO'
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.02
    s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=4;s.cycles.transparent_max_bounces=12;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False;s.cycles.sample_clamp_indirect=4
    s.view_settings.view_transform='Standard';s.view_settings.look='None'
    s.render.use_persistent_data=True
    return s
def srgb(h):
    if isinstance(h,str):
        h=h.lstrip('#');h=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in h)
def mat(name,color='#888888',rough=.6,metal=0,sss=0,sheen=0,coat=0,vcol=None,emit=None,estr=0,tex=None,bump=None,spec=.5,alpha=None,trans=0,sssr=(1,.35,.2),sssc=.05,extra=None):
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes.get('Principled BSDF') or nt.nodes.new('ShaderNodeBsdfPrincipled')
    I=b.inputs;I['Base Color'].default_value=(*srgb(color),1);I['Roughness'].default_value=rough;I['Metallic'].default_value=metal
    I['Specular IOR Level'].default_value=spec
    if sss:I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=sssr;I['Subsurface Scale'].default_value=sssc
    if sheen:I['Sheen Weight'].default_value=sheen;I['Sheen Roughness'].default_value=.4
    if coat:I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.05
    if trans:I['Transmission Weight'].default_value=trans
    if emit:I['Emission Color'].default_value=(*srgb(emit),1);I['Emission Strength'].default_value=estr
    if vcol:
        n=nt.nodes.new('ShaderNodeVertexColor');n.layer_name=vcol;nt.links.new(n.outputs['Color'],I['Base Color'])
    if tex:
        n=nt.nodes.new('ShaderNodeTexImage');n.image=tex if not isinstance(tex,str) else bpy.data.images.load(tex);nt.links.new(n.outputs['Color'],I['Base Color'])
        if alpha=='tex':nt.links.new(n.outputs['Alpha'],I['Alpha'])
    if alpha not in(None,'tex'):I['Alpha'].default_value=alpha
    if extra:extra(nt,b)
    return m
def hairbsdf(name,melanin=.93,red=.55,rough=.34,radial=.45,tint='#ffffff',rand=.12):
    """real hair shading for the strands"""
    m=bpy.data.materials.get(name)
    if m:return m
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');h=nt.nodes.new('ShaderNodeBsdfHairPrincipled');h.model='CHIANG';h.parametrization='MELANIN';I=h.inputs
    for k,v in(('Melanin',melanin),('Melanin Redness',red),('Roughness',rough),('Radial Roughness',radial),('Coat',.15),('IOR',1.5),('Random Color',rand),('Random Roughness',.15)):
        if k in I:I[k].default_value=v
    if 'Tint' in I:I['Tint'].default_value=(*srgb(tint),1)
    nt.links.new(h.outputs[0],o.inputs['Surface']);return m
def mesh(name,v,f,material=None,smooth=True,subsurf=0,vcol=None,uv=None,coll=None,solid=0,yup=False):
    """v n x 3; f list/array of quads or tris (-1 ends a tri); vcol per vertex linear rgb; uv per corner or per vertex"""
    v=np.asarray(v,np.float64)
    if yup:v=np.stack([v[:,0],-v[:,2],v[:,1]],1)
    f=[[int(i) for i in q if i>=0] for q in f]
    me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],f);me.update()
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if vcol is not None:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT');c=np.ones((len(v),4),np.float32);c[:,:3]=vcol;a.data.foreach_set('color',c.ravel())
    if uv is not None:
        l=me.uv_layers.new(name='UV');u=np.asarray(uv,np.float32)
        if len(u)==len(v) :
            idx=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',idx);u=u[idx]
        l.data.foreach_set('uv',u.ravel())
    ob=bpy.data.objects.new(name,me);(coll or bpy.context.scene.collection).objects.link(ob)
    if material:me.materials.append(material)
    if solid:
        m=ob.modifiers.new('solid','SOLIDIFY');m.thickness=solid;m.offset=0
    if subsurf:
        m=ob.modifiers.new('sub','SUBSURF');m.levels=subsurf;m.render_levels=subsurf
    return ob
def area(name,loc,look,size,power,color='#ffffff',spread=None):
    l=bpy.data.lights.new(name,'AREA');l.shape='DISK';l.size=size;l.energy=power;l.color=srgb(color)
    if spread:l.spread=spread
    o=bpy.data.objects.new(name,l);bpy.context.scene.collection.objects.link(o);o.location=loc;aim(o,look);return o
def sun(name,direction,strength,angle=.05,color='#fff1dc'):
    l=bpy.data.lights.new(name,'SUN');l.energy=strength;l.angle=angle;l.color=srgb(color)
    o=bpy.data.objects.new(name,l);bpy.context.scene.collection.objects.link(o);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(direction).to_track_quat('-Z','Y');return o
def aim(o,look):
    o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(look)-Vector(o.location)).to_track_quat('-Z','Y')
def world(color='#ffffff',strength=1):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*srgb(color),1);b.inputs[1].default_value=strength;return w
def camera(loc,look,fov=30,w=540,h=960,sensor='VERTICAL'):
    c=bpy.data.cameras.new('cam');c.sensor_fit=sensor;c.angle=math.radians(fov);o=bpy.data.objects.new('cam',c);bpy.context.scene.collection.objects.link(o);o.location=loc;aim(o,look)
    s=bpy.context.scene;s.camera=o;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;return o
def render(path,samples=32,transparent=False,quiet=True):
    s=bpy.context.scene;s.cycles.samples=samples;s.render.film_transparent=transparent;s.render.filepath=path
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA' if transparent else 'RGB'
    t=time.time();bpy.ops.render.render(write_still=True);print('render',path.split('/')[-1],round(time.time()-t,1),'s',flush=True)
