# paints the wall, floor and stone pictures of the home (all tile in both directions); height maps end in _h
import numpy as np,os
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))+'/hx/'
def noise(w,h,s,seed=0,oct=4,p=.5):
    r=np.random.default_rng(seed);o=np.zeros((h,w));a=1
    for k in range(oct):
        n=max(2,int(round(w/(s/2**k))));m=max(2,int(round(h/(s/2**k))));g=r.random((m,n));y=np.linspace(0,m,h,endpoint=False);x=np.linspace(0,n,w,endpoint=False);yi=y.astype(int);xi=x.astype(int);fy=(y-yi)[:,None];fx=(x-xi)[None];fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx);G=lambda a_,b_:g[a_%m][:,b_%n]
        o+=a*((G(yi,xi)*(1-fx)+G(yi,xi+1)*fx)*(1-fy)+(G(yi+1,xi)*(1-fx)+G(yi+1,xi+1)*fx)*fy-.5);a*=p
    return o/o.std()
def sv(n,a): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(D+n+'.png')
def h2(s): s=s.lstrip('#');return np.array([int(s[i:i+2],16)/255 for i in(0,2,4)])
def blocks(W,H,rows,cols,seed,jit=.18,half=True):
    """running bond: for every pixel the block number and the distances to its edges (0..1 of the block)"""
    r=np.random.default_rng(seed);y=np.arange(H)/H*rows;j=y.astype(int);fy=y-j;idn=np.zeros((H,W),int);u=np.zeros((H,W));bw=np.zeros((H,W))
    for k in range(rows):
        e=np.arange(cols)+(.5 if half and k%2 else 0)+r.uniform(-jit,jit,cols);e=np.sort(e%cols);x=np.arange(W)/W*cols;i=np.searchsorted(e,x,'right')-1;a=e[i%cols];b=e[(i+1)%cols];w=(b-a)%cols;t=((x-a)%cols)/w;s=j==k;idn[s]=k*cols+(i%cols);u[s]=t;bw[s]=w
    return idn,u,np.repeat(fy[:,None],W,1),bw
def stone():
    """split stone blocks of the front: 2.4 m wide, 2.0 m high, rows of 20 cm"""
    W,H=1536,1280;i,u,v,bw=blocks(W,H,10,5,3);r=np.random.default_rng(5);ex=np.minimum(u,1-u)*bw*W/5;ey=np.minimum(v,1-v)*H/10;e=np.minimum(ex,ey);b=np.clip(e/16,0,1)**.6
    n=noise(W,H,150,7,5,.55);n2=noise(W,H,60,8,3);tilt=r.uniform(-1,1,(200,2))[i%200];dome=np.sin(np.pi*np.clip(v,0,1))**.7*np.sin(np.pi*np.clip(u,0,1))**.35;ridge=np.abs(((n*.9+v*2.2+tilt[...,1]*.8)%1)-.5)*2
    h=b*(.45+.28*dome+.13*ridge+.05*n2+.10*(tilt[...,0]*(u-.5)+tilt[...,1]*(v-.5)));h=np.where(e<4,.02,h);sv('stone_h',h)
    t=r.uniform(-1,1,200)[i%200];c=h2('#f3dfa6')*(1+.055*t[...,None]+.02*n2[...,None]);c=c*(1-.24*(1-b))[...,None];sv('stone',c)
def brick():
    """whitewashed brick wall: 2.4 x 1.6 m"""
    W,H=1536,1024;i,u,v,bw=blocks(W,H,12,8,11,.05);r=np.random.default_rng(2);ex=np.minimum(u,1-u)*bw*W/8;ey=np.minimum(v,1-v)*H/12;e=np.minimum(ex,ey);b=np.clip(e/13,0,1)**.7;n=noise(W,H,120,3,5);n2=noise(W,H,26,4,2);m=np.clip((noise(W,H,420,9,3)+1.1)/1.8,0,1)
    h=.35+(b*(.45+.06*r.uniform(-1,1,200)[i%200])-.35)*(.35+.65*m)+.05*n+.03*n2;sv('brick_h',h*.8+.1);c=h2('#f6f1e6')*(1+.012*n[...,None]);c=c*(1-.10*((1-b)*(.35+.65*m)))[...,None];sv('brick',c)
def slabs(name,W,H,rows,cols,base,var,grout,g=3,seed=1,half=True,vein=None,speck=None,jit=0.,hue=None):
    i,u,v,bw=blocks(W,H,rows,cols,seed,jit,half);r=np.random.default_rng(seed);ex=np.minimum(u,1-u)*bw*W/cols;ey=np.minimum(v,1-v)*H/rows;e=np.minimum(ex,ey);t=r.uniform(-1,1,(400,3))[i%400];c=h2(base)*(1+var*t[...,:1])
    if hue is not None:c=c*(1-np.abs(t[...,1:2])*.5)+h2(hue)*np.abs(t[...,1:2])*.5
    if vein:
        # soft streaks that run another way in every slab
        rr=np.random.default_rng(seed+3);f=[noise(W,H,(W*.9 if k%2 else W*.12),seed+20+k,5,.55) for k in range(2)];st=noise(W,H,W/2.2,seed+31,5,.62);yy,xx=np.mgrid[0:H,0:W];sh=(rr.integers(0,W,(400,2)))[i%400];X=(xx+sh[...,0])%W;Y=(yy+sh[...,1])%H;q=st[Y,X]*.55+(X*(.8+.4*(i%3))/W*2+Y/H*1.1*np.where(i%2,1,-1))*1.0;q=q*3.2;k=np.clip(np.sin(q*2*np.pi*.5)**2,0,1)**3.2*np.clip(.55+.45*st[X.T%H,Y.T%W] if H==W else 1,0,1);k=k*np.clip(.6+.4*noise(W,H,W/6,seed+9,4),0,1.2);c=c*(1-vein[1]*k[...,None])+h2(vein[0])*vein[1]*k[...,None];c=c*(1+.018*noise(W,H,W/5,seed+9,4)[...,None])
    if speck:
        q=np.random.default_rng(seed+1).random((H,W));from scipy.ndimage import gaussian_filter as G;q=G(q,.8,mode='wrap');q=(q-q.mean())/q.std();c=c+(h2(speck[0])-c)*np.clip((q-speck[2])/.6,0,1)[...,None]*speck[1]
        if len(speck)>3:c=c+(h2(speck[3])-c)*np.clip((-q-speck[2])/.6,0,1)[...,None]*speck[1]
    k=np.clip((e-g/2)/1.6,0,1)[...,None];c=h2(grout)*(1-k)+c*k;sv(name,c);sv(name+'_h',.3+.6*np.clip(e/(g+3),0,1))
def floor():
    slabs('granite',1536,1536,4,3,'#4a4340',.10,'#2a2523',3,2,True,None,('#8d837b',.55,.7,'#1f1b1a'))
    slabs('marble',1536,1536,3,4,'#f3eee3',.030,'#c4b9a5',2,6,True,('#c9bca4',.55),None,.0)
    slabs('tilew',1024,1024,4,4,'#f7f6f2',.008,'#b7b4ad',4,3,False,('#dfe3e4',.18),None)
    slabs('gstep',1024,512,1,2,'#c3beb4',.03,'#c3beb4',0,4,False,None,('#6f6a63',.7,.75,'#e6e2da'))
    # the yard: smooth grey cement and, in the back part, a band with red and cream stones
    W,H=2048,2048;n=noise(W,H,500,1,6,.55);n2=noise(W,H,90,2,4);c=h2('#b9b4ab')*(1+.035*n+.02*n2)[...,None];sv('cement',c);sv('cement_h',.5+.10*n2)
    r=np.random.default_rng(8);from PIL import ImageDraw,ImageFilter;im=Image.new('RGB',(W,H),(166,160,150));d=ImageDraw.Draw(im);m=Image.new('L',(W,H),0);dm=ImageDraw.Draw(m);cols=['#a8534a','#c98d6a','#dcc9a4','#b3a894','#8f8a80','#c4b293','#9c4a44','#d8bf93'];y=20
    while y<H-60:
        h=int(r.uniform(88,120));x=int(r.uniform(-60,0))
        while x<W:
            w=int(r.uniform(130,270));
            if r.random()<.62:
                k=cols[r.integers(len(cols))];pts=[];rr=26
                for a in np.linspace(0,2*np.pi,30,endpoint=False):
                    cx,cy=np.cos(a),np.sin(a);s=(abs(cx)**4+abs(cy)**4)**-.25;pts.append((x+w/2+cx*s*(w/2-14)*(1+.03*r.normal()),y+h/2+cy*s*(h/2-12)*(1+.03*r.normal())))
                for ox in(0,-W,W):d.polygon([(p+ox,q) for p,q in pts],fill=k);dm.polygon([(p+ox,q) for p,q in pts],fill=255)
            x+=w
        y+=h
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)),float)/255*(1+.05*n+.05*n2)[...,None];sv('stones',a);sv('stones_h',.35+np.asarray(m.filter(ImageFilter.GaussianBlur(6)),float)/255*.4+.03*n2)
    W=1024;n=noise(W,W,300,21,6,.6);n2=noise(W,W,24,22,3);c=h2('#d9bd8f')*(1+.022*n+.03*n2)[...,None];sv('sand',c);sv('sand_h',.5+.05*n+.10*n2)
def wood():
    W,H=1024,1024;y,x=np.mgrid[0:H,0:W]/1024;n=noise(W,H,900,5,3);g=noise(W,H,40,6,3);g=np.repeat(g[:,::16][:, :W//16],16,1) if False else g;f=noise(W,H,512,7,2);st=noise(1024,1024,14,8,3)[:, :1];st=np.repeat(st,W,1);c=h2('#f0bd8d')*(1+.035*st+.02*n)[...,None];rows=16;v=(y*rows)%1;k=np.clip(np.minimum(v,1-v)/.07,0,1);c=c*(1-.38*(1-k))[...,None];sv('board',c);sv('board_h',.2+.7*k*(.8+.2*np.sin(np.pi*v)))
    i,u,v,bw=blocks(1024,1024,8,6,4,0);e=np.minimum(np.minimum(u,1-u)*1024/6,np.minimum(v,1-v)*128);t=np.random.default_rng(3).uniform(-1,1,100)[i%100];c=h2('#b8505c')*(1+.09*t)[...,None]*(.62+.38*np.clip(e/6,0,1))[...,None];sv('redtile',c);sv('redtile_h',.2+.7*np.clip(e/9,0,1))
def rangoli(name,W=1400,seed=1,cols=('#e8306d','#ff9a1f','#ffd23c','#ffffff','#19a08a','#7b2fa0')):
    """a flower pattern of coloured powder on a clear ground"""
    from PIL import ImageDraw,ImageFilter
    k=2;im=Image.new('RGBA',(W*k,W*k),(0,0,0,0));d=ImageDraw.Draw(im);c=W*k/2;R=c*.97
    def petal(r0,r1,w,a,col,pw=1.):
        t=np.linspace(0,1,30);r=r0+(r1-r0)*t;s=np.sin(np.pi*t**pw)*w/2;P=[(c+np.cos(a)*q-np.sin(a)*z,c+np.sin(a)*q+np.cos(a)*z) for q,z in zip(r,s)]+[(c+np.cos(a)*q+np.sin(a)*z,c+np.sin(a)*q-np.cos(a)*z) for q,z in zip(r[::-1],s[::-1])];d.polygon(P,fill=col)
    disc=lambda r,col:d.ellipse((c-r,c-r,c+r,c+r),fill=col);dot=lambda r,a,s,col:d.ellipse((c+np.cos(a)*r-s,c+np.sin(a)*r-s,c+np.cos(a)*r+s,c+np.sin(a)*r+s),fill=col)
    P,O,Y,Wh,T,V=cols;n=16;A=lambda n,o=0:[2*np.pi*(i+o)/n for i in range(n)]
    for a in A(n):petal(R*.58,R*1.0,R*.30,a,P,.8)
    for a in A(n):petal(R*.60,R*.94,R*.20,a,Y,.8)
    for a in A(n):petal(R*.62,R*.86,R*.11,a,O,.8)
    for a in A(n,.5):dot(R*.93,a,R*.030,Wh);dot(R*.86,a,R*.018,P)
    disc(R*.70,Wh);disc(R*.685,T);disc(R*.60,Wh);disc(R*.588,O)
    for a in A(32):dot(R*.645,a,R*.020,Wh)
    for a in A(12):petal(R*.24,R*.59,R*.24,a,Y,.85)
    for a in A(12):petal(R*.26,R*.53,R*.15,a,P,.85)
    for a in A(12):petal(R*.28,R*.46,R*.07,a,Wh,.85)
    disc(R*.31,Wh);disc(R*.30,V)
    for a in A(8):petal(R*.05,R*.29,R*.17,a,Wh,.8)
    for a in A(8):petal(R*.07,R*.26,R*.11,a,O,.8)
    disc(R*.075,Y);disc(R*.045,P);im=im.resize((W,W),Image.LANCZOS);a=np.asarray(im).astype(float)/255;g=np.random.default_rng(seed).normal(0,1,(W,W));from scipy.ndimage import gaussian_filter as G;g=G(g,.9);g/=g.std();a[...,:3]*=(1+.07*g)[...,None];e=G(a[...,3],1.2);a[...,3]=np.clip((e-.5+.12*g*(e<.97))*4+.5,0,1);Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(D+name+'.png')
if __name__=='__main__':
    import sys,time
    for f in sys.argv[1:]:t=time.time();globals()[f.split(':')[0]](*f.split(':')[1:]);print(f,round(time.time()-t,1))
