# still pictures of the home from the places of the film's camera, each with its distances. python plates.py shot number [size] [spp] ; without number: list
import sys,json,os,time;sys.path.insert(0,'/tmp/ghar/w')
import numpy as np
OUT='/tmp/ghar/film/plates/'
# camera places: position, point looked at, angle of view (upright); front = groups of things that stand before the rest
SH={
 'a':dict(mod='street',kw=dict(mode='day',gate=True,inside=True),fov=50,front=['tree','flags','gatedeco'],hide=['gateL','gateR'],cams=[((-9.4,-25.5,2.6),(-2.7,0,7.1)),((-5.0,-19.2,2.2),(-1.5,0,5.3)),((-1.2,-13.4,1.85),(-.4,0,3.45)),((-.1,-9.0,1.65),(0,.3,2.55)),((0,-5.4,1.58),(0,1.5,1.92)),((0,-2.5,1.50),(0,1.95,1.62))]),
 'b':dict(mod='court',kw=dict(mode='day'),fov=52,front=['flags'],hide=[],cams=[((.35,.9,1.60),(.15,17,2.2)),((.32,4.7,1.62),(.05,17,2.55)),((.10,8.6,1.66),(-.15,18,3.0))]),
 'c':dict(mod='hall',kw=dict(mode='hall'),fov=48,front=[],hide=[],cams=[((-.45,-1.25,1.50),(.10,4.7,1.62)),((.28,.35,1.42),(.38,4.7,1.50))]),
 'd':dict(mod='hall',kw=dict(mode='puja'),fov=46,front=[],hide=[],cams=[((.30,-4.55,1.55),(0,1.0,1.42)),((-.05,-3.35,1.45),(0,1.0,1.40))]),
 'e':dict(mod='court',kw=dict(mode='night'),fov=50,front=['flags'],hide=[],cams=[((.95,7.1,1.62),(-.75,18,2.75)),((-.35,8.9,1.50),(-.85,18,2.35))]),
 'f':dict(mod='street',kw=dict(mode='dusk',gate=True),fov=50,front=['tree','flags','gatedeco'],hide=[],cams=[((-7.2,-16.2,1.75),(-3.6,0,4.3)),((-3.6,-14.6,1.65),(-2.3,0,4.0))]),
 'g':dict(mod='street',kw=dict(mode='night',gate=True),fov=50,front=['tree','flags','gatedeco'],hide=[],cams=[((4.0,-16.6,1.60),(-.9,0,4.3)),((1.2,-14.0,1.50),(-1.0,0,3.9))]),
 'h':dict(mod='recep',kw=dict(mode='night'),fov=47,front=[],hide=[],cams=[((.35,-5.6,1.85),(0,3.6,2.25)),((.12,-3.4,1.62),(0,3.6,1.95)),((0,-1.7,1.50),(0,3.6,1.72))]),
 'i':dict(mod='street',kw=dict(mode='night',gate=True,inside=True),fov=50,front=['tree','flags','gatedeco'],hide=['gateL','gateR'],cams=[((0,-8.4,1.62),(0,0,2.35)),((-.4,-13.6,2.0),(-.5,0,4.6)),((-1.2,-20.5,2.5),(-1.4,0,7.4))]),
}
WIDE=1.10     # the stills see a little more than the film
def cam(p,l,fov,w,h):
    import bl;f=2*np.degrees(np.arctan(np.tan(np.radians(fov/2))*WIDE));return bl.camera(p,l,f,w,h)
if __name__=='__main__':
    if len(sys.argv)<3:print({k:len(v['cams']) for k,v in SH.items()});sys.exit()
    k,ns=sys.argv[1],[int(q) for q in sys.argv[2].split(',')];w=int(sys.argv[3]) if len(sys.argv)>3 else 1296;spp=int(sys.argv[4]) if len(sys.argv)>4 else 24;h=round(w*16/9);q=SH[k]
    import bpy,bl,importlib,hk
    t=time.time();s=bl.reset();m=importlib.import_module(q['mod']);m.build(**q['kw']);import home
    vl=bpy.context.view_layer;vl.use_pass_z=True;s.render.image_settings.media_type='MULTI_LAYER_IMAGE';s.render.image_settings.file_format='OPEN_EXR_MULTILAYER';s.render.image_settings.color_depth='32';s.render.film_transparent=True;s.cycles.samples=spp;s.cycles.adaptive_threshold=.03
    for n in q['hide']:bpy.data.collections[n].hide_render=True
    fr=[o for n in q['front'] for o in bpy.data.collections[n].objects];ids={o.name for o in fr};lamps=[o for o in bpy.data.objects if o.type=='LIGHT'];bk=[o for o in bpy.data.objects if o.type=='MESH' and o.name not in ids]
    print(k,'built',round(time.time()-t,1),'s',flush=True)
    if 0 in ns:json.dump([[round(float(v),4) for v in f] for f in home.FL],open(OUT+k+'_fl.json','w'))
    for n in ns:
        p,l=q['cams'][n];cam(p,l,q['fov'],w,h)
        for ly in ('0',)+(('1',) if fr else ()):
            for o in bk:o.visible_camera=ly=='0'
            for o in fr:o.visible_camera=ly=='1'
            f=f'{OUT}{k}{n}_{ly}.exr'
            if os.path.exists(f):continue
            s.render.filepath=f;t=time.time();bpy.ops.render.render(write_still=True);print(k,n,ly,round(time.time()-t,1),'s',flush=True)
