# people for the film: every picture holds only the people (with alpha), their shadows on the floor, lit by the light caught in the real set. python act.py name first step [scale] [spp] [only frame list]
import sys,json,os,time;sys.path.insert(0,'/tmp/ghar/w')
import numpy as np
OUT='/tmp/ghar/film/acts/';FULL=1920
P=lambda who,pose,x,y,ang,**k:dict(who=who,pose=pose,x=x,y=y,ang=ang,**k)
X='expression/units/caucasian/'
# the father smiles warmly and looks at the guests
FEX={X+'mouth-corner-puller':.92,X+'mouth-upward-retraction':.18,X+'eye-*-slit':-.20,X+'eyebrows-*-inner-up':.02,X+'eyebrows-*-extern-up':.16}
MEX={X+'mouth-corner-puller':.62,X+'eye-*-slit':-.10}
# set: which scene; t: film time whose camera sees them best; near: smallest distance in the film; at: middle of the group; go: how they move over the ground (m/s), counted from time t
A={
 'par':dict(set='a',t=16.0,near=4.6,T=4.8,n=24,key=1.25,who=[P('father','welcome',-.55,1.95,8,ex=FEX,gaze=(0,1)),P('mother','thali',.52,1.95,-9,kw=dict(R=.13),ex=MEX,gaze=(0,-1))]),
 'sis':dict(set='c',t=26.0,near=3.9,T=7.2,n=54,who=[P('sister','hang',.56,4.20,-4)]),
 'pf':dict(set='d',t=33.,near=3.5,T=4.8,n=16,probe='puja',who=[P('fatherb','welcome',-.64,.30,46,ex=FEX)]),
 'pm':dict(set='d',t=33.,near=3.5,T=4.8,n=16,probe='puja',who=[P('mother','thali',.64,.30,-46,kw=dict(R=.15),ex=MEX)]),
 # people on their own, used in more than one scene: they stand at the origin, the camera looks along +y
 'djs':dict(set='e',free=1,near=4.0,T=2.4,n=36,probe='dj',who=[P('sister','thumka',0,0,8)]),
 'girla':dict(set='e',free=1,near=3.9,T=2.4,n=36,probe='dj',who=[P('girla','thumka',0,0,-9)]),
 'boya':dict(set='g',free=1,near=5.5,T=2.4,n=36,probe='br',who=[P('boya','bhangra',0,0,16)]),
 'boyb':dict(set='g',free=1,near=4.5,T=2.4,n=36,probe='br',who=[P('boyb','bhangra',0,0,12)]),
 'djman':dict(set='e',free=1,near=8.2,T=2.4,n=36,probe='dj',who=[P('djman','bhangra',0,0,4,kw=dict(mode=1))]),
 'drummer':dict(set='g',free=1,near=4.4,T=2.4,n=36,probe='br',who=[P('drummer','dhol',0,0,20)]),
 'girlb':dict(set='f',free=1,near=7.0,T=2.4,n=36,probe='bd',who=[P('girlb','ghoomar',0,0,0,turn=360)]),
 'girlc':dict(set='f',free=1,near=6.3,T=2.4,n=36,probe='bd',who=[P('girlc','thumka',0,0,-14)]),
 'mare':dict(set='f',free=1,near=5.5,T=2.4,n=36,probe='bd',look=-26.,mare=(0,0,0,-42,1.),who=[]),
 'cpl':dict(set='h',t=67.,near=4.4,T=4.8,n=16,ground=.55,who=[P('groom','welcome',-.40,2.55,9),P('bride','welcome',.42,2.55,-9,ph=.12)]),
 'fam':dict(set='i',t=71.0,near=5.8,T=4.8,n=16,who=[P('father','welcome',-1.36,-2.50,12,ex=FEX,gaze=(0,1)),P('sister','welcome',-.84,-2.55,8,ph=.45),P('groom','welcome',-.24,-2.70,4,ph=.6),P('bride','welcome',.50,-2.70,-5,ph=.15),P('mother','welcome',1.30,-2.50,-12,ph=.3,ex=MEX,gaze=(0,-1))]),
}
HIDE={'a':['far','flags','tree','gateL','gateR','ydeco'],'c':[],'d':[],'e':['flags'],'f':['tree','flags','far'],'g':['tree','flags','far'],'h':[],'i':['tree','flags','far','gateL','gateR']}
if __name__=='__main__':
    nm=sys.argv[1];i0,st=int(sys.argv[2]),int(sys.argv[3]);sc=float(sys.argv[4]) if len(sys.argv)>4 else .92;spp=int(sys.argv[5]) if len(sys.argv)>5 else 7;a=A[nm];only=[int(q) for q in sys.argv[6].split(',')] if len(sys.argv)>6 else None
    os.makedirs(OUT+nm,exist_ok=True);import bpy,bl,importlib,plates as PL,stage as ST,folk as FK,path as PT
    from cast import cloth
    t0=time.time();q=PL.SH[a['set']];pf=OUT+a.get('probe',nm)+'_probe.exr';ys=[k['y'] for k in a['who']]+([a['mare'][1]] if 'mare' in a else []);xs=[k['x'] for k in a['who']]+([a['mare'][0]] if 'mare' in a else []);cx,cy=float(np.mean(xs)),float(np.mean(ys));gz=a.get('ground',0.)
    if not os.path.exists(pf):
        s=bl.reset();m=importlib.import_module(q['mod']);m.build(**q['kw'])
        for n in HIDE[a['set']]:
            if n in bpy.data.collections:bpy.data.collections[n].hide_render=True
        for o in bpy.data.objects:
            if o.type=='LIGHT':o.visible_camera=True
        cd=bpy.data.cameras.new('pano');co=bpy.data.objects.new('pano',cd);bpy.context.scene.collection.objects.link(co);co.location=(cx,cy,1.25+gz);co.rotation_euler=(np.pi/2,0,-np.pi/2);cd.type='PANO';cd.panorama_type='EQUIRECTANGULAR';s.camera=co;s.render.resolution_x,s.render.resolution_y=320,160;s.render.resolution_percentage=100;s.cycles.samples=96;s.render.film_transparent=False;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16';s.render.filepath=pf;bpy.ops.render.render(write_still=True);print(nm,'light caught',round(time.time()-t0,1),flush=True)
        if i0<0:sys.exit()
        os.execv(sys.executable,[sys.executable]+sys.argv)
    if i0<0:sys.exit()
    s,M=ST.studio();M=FK.extra(M);import OpenEXR
    c=OpenEXR.File(pf).channels();pv=list(c.values())[0].pixels.astype(np.float32);pv=pv if pv.ndim==3 else np.stack([c[k].pixels for k in 'RGB'],-1).astype(np.float32);sun=np.clip(pv,0,18.);im=bpy.data.images.new('probe',320,160,float_buffer=True);x=np.ones((160,320,4),np.float32);x[...,:3]=sun[::-1,:,:3];im.pixels.foreach_set(x.ravel())
    W_=bpy.data.worlds.new('W');s.world=W_;W_.use_nodes=True;nt=W_.node_tree;nt.nodes.clear();e=nt.nodes.new('ShaderNodeTexEnvironment');e.image=im;b_=nt.nodes.new('ShaderNodeBackground');b_.inputs[1].default_value=a.get('amb',1.);o_=nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(e.outputs[0],b_.inputs[0]);nt.links.new(b_.outputs[0],o_.inputs[0]);W_.cycles.sampling_method='MANUAL';W_.cycles.sample_map_resolution=320
    G=bl.mesh('floorcatch',[(cx-6,cy-6,gz),(cx+6,cy-6,gz),(cx+6,cy+6,gz),(cx-6,cy+6,gz)],[(0,1,2,3)],bl.mat('floorc','#b8a78f',rough=.9));G.is_shadow_catcher=True;before={o.name for o in bpy.data.objects}
    # the camera stands where the film camera is and looks at the group; fine enough for the closest moment of the film
    p=np.array([0.,-a['near']*1.25,1.55]) if a.get('free') else PT.camera(a['t'])[0];C=np.array([cx,cy,1.0+gz]);D=np.linalg.norm(C-p);Ff=FULL/2/np.tan(np.radians(q['fov'])/2);F=Ff*D/a['near']*sc;fv=64.;h=round(2*F*np.tan(np.radians(fv/2)));w=h;cam=bl.camera(tuple(p),tuple(C),fv,w,h)
    pc=np.array(p);kd=np.array([cx,cy,1.3+gz])-pc;kd/=np.linalg.norm(kd);sd=np.array([kd[1],-kd[0],0]);D_=a.get('key',1.);kc=a.get('keyc','#fff0dc');bl.area('key',tuple(np.array([cx,cy,1.3+gz])-kd*3.4-sd*1.9+[0,0,1.7]),(cx,cy,1.2+gz),1.5,150*D_,kc);bl.area('fill',tuple(np.array([cx,cy,1.3+gz])-kd*3.6+sd*2.4+[0,0,.4]),(cx,cy,1.1+gz),2.4,48*D_,kc)
    s.render.use_persistent_data=True;s.render.film_transparent=True;s.cycles.samples=spp;s.cycles.adaptive_threshold=.04;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.denoising_prefilter='FAST';s.cycles.denoising_quality='BALANCED'
    L=[ST.Live(M,k['who'],k['pose'],k['x'],k['ang'],k['y'],k.get('scale',1.),k.get('ex'),k.get('gaze'),z=.8193*k.get('scale',1.)+gz,ph=k.get('ph',0.),T=a['T'],turn=k.get('turn',0.),kw=k.get('kw')) for k in a['who']];H=None
    if 'mare' in a:
        import mare,rider;mare.AMP[:]=[.50,.80];H=mare.Mare(M,lambda n,tx:cloth(n,tx,rough=.6,sheen=.5));H.k=1;RD=rider.Rider(M,H,a['mare'],a['T'],kw=dict(look=a.get('look',0.)))
    def move(t):
        for q in L:q.at(t)
        if H:RD.at(t)
    def box(ts):
        lo=np.array([9.,9.]);hi=-lo
        for t in ts:
            move(t);bpy.context.view_layer.update();P_=np.array(cam.matrix_world.inverted())
            for o in bpy.data.objects:
                if o.name in before or o.type not in('MESH','CURVES'):continue
                n_=len(o.data.vertices) if o.type=='MESH' else len(o.data.attributes['position'].data)
                if n_==0:continue
                v=np.empty(n_*3,np.float32);(o.data.vertices.foreach_get('co',v) if o.type=='MESH' else o.data.attributes['position'].data.foreach_get('vector',v));v=v.reshape(-1,3)@P_[:3,:3].T+P_[:3,3];x=v[:,0]/-v[:,2];y=v[:,1]/-v[:,2];lo=np.minimum(lo,[x.min(),y.min()]);hi=np.maximum(hi,[x.max(),y.max()])
        k=.5/np.tan(np.radians(fv/2));return np.array([lo[0]*k+.5,hi[0]*k+.5,lo[1]*k+.5,hi[1]*k+.5])
    f=OUT+nm+'/meta.json';T=a['T'];n=a['n']
    if os.path.exists(f):b=json.load(open(f))['box']
    else:
        b=box([T*i/8 for i in range(8)]);dx,dy=b[1]-b[0],b[3]-b[2];b=np.clip([b[0]-.16*dx,b[1]+.16*dx,b[2]-.05*dy,b[3]+.02*dy],0,1).tolist()
    json.dump(dict(cam=[list(map(float,p)),list(map(float,C))],fov=fv,box=b,at=[cx,cy],z=.9+gz,T=T,n=n,w=w,h=h,free=a.get('free',0)),open(f,'w'))
    s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=b;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='16'
    print(nm,'ready',round(time.time()-t0,1),'s size',round((b[1]-b[0])*w),round((b[3]-b[2])*h),flush=True)
    if os.environ.get('BENCH'):
        def tt(lab):
            t1=time.process_time();s.render.filepath='/tmp/ghar/w/bench.exr';bpy.ops.render.render(write_still=True);print('BENCH',lab,round(time.process_time()-t1,1),flush=True)
        s.cycles.use_denoising=False;s.cycles.samples=4;move(.8);tt('warm 4spp');tt('4spp again')
        H_=[o for o in bpy.data.objects if o.type=='CURVES' and not o.hide_render]
        for o in H_:o.hide_render=True
        tt('no hair curves (%d)'%len(H_));C_=[o for o in bpy.data.objects if getattr(o,'is_shadow_catcher',False)];print('BENCH catchers',[o.name for o in C_])
        for o in C_:o.hide_render=True
        tt('no floor');s.cycles.use_adaptive_sampling=False;tt('no adaptive');s.cycles.use_adaptive_sampling=True;s.cycles.max_bounces=1;s.cycles.diffuse_bounces=0;s.cycles.glossy_bounces=0;tt('direct light only')
        for m_ in bpy.data.materials:
            if m_.use_nodes:
                for n_ in m_.node_tree.nodes:
                    if n_.type=='BSDF_PRINCIPLED':n_.inputs['Subsurface Weight'].default_value=0;n_.inputs['Coat Weight'].default_value=0;n_.inputs['Sheen Weight'].default_value=0
        tt('plain surfaces');sys.exit()
    for i in (only if only is not None else range(i0,n,st)):
        g=f'{OUT}{nm}/{i:03d}.exr'
        if os.path.exists(g) and only is None:continue
        t1=time.time();move(T*i/n);s.render.filepath=g;t2=time.time();bpy.ops.render.render(write_still=True);print(nm,i,round(t2-t1,1),'+',round(time.time()-t2,1),'s',flush=True)
