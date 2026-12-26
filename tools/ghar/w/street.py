# the street front: day, dusk or night
from home import *
import home
XL0,XL1,XR=-9.7,-2.55,5.3      # left part, right part
def front(D,mode='day',gate=True,deco=True):
    use('house');night=mode!='day';c,c2,w,p,st=M('cream'),M('cream2'),M('white'),M('plum'),M('stone')
    # ------------------------------------------------ left part: plinth, two shutters, band, balcony, first floor, parapet
    K.box(XL0-.1,XL1+.35,-1.35,.0,0,.55,M('plinth'),.03);K.box(XL0-.1,XL1+.35,-1.40,.02,.50,.60,M('gstep'),.02);K.box(-6.9,-5.3,-1.75,-1.33,0,.28,M('plinth'),.02);K.box(-6.9,-5.3,-1.78,-1.33,.26,.31,M('gstep'),.01)
    S1,S2=(-8.75,-6.75),(-5.55,-3.55)
    for a,b in((XL0,S1[0]),(S1[1],S2[0]),(S2[1],XL1)):K.box(a,b,.0,.30,.6,3.95,st,.0)
    K.box(XL0,XL1,.0,.30,3.42,4.95,c,.0)
    for a,b in(S1,S2):
        shutter(a,b,.6,3.42,.16)
        for x in(a-.13,b):K.box(x,x+.13,-.035,.05,.6,3.55,c2,.012)
        K.box(a-.13,b+.13,-.035,.05,3.42,3.55,c2,.012)
    K.box(XL0-.05,XL1+.05,-.62,.05,3.86,3.92,w,.01);K.box(XL0-.05,XL1+.05,-.62,.05,3.92,4.28,p,.015)
    for x in(-8.35,-7.35,-5.05,-4.05):K.lathe([(.115,0),(.115,.03),(.085,.03),(.085,-.06)],(x,.02,4.58),c2,20,axis='y');K.lathe([(0,0),(.085,0)],(x,-.012,4.58),M('dark'),20,axis='y')
    y=-1.30
    def panel(z0,z1,n=15,side=True):
        K.box(XL0,XL1,y,y+.10,z0,z1,c2,.008);K.box(XL1-.10,XL1,y,.0,z0,z1,c2,.008);K.box(XL0,XL0+.10,y,.0,z0,z1,c2,.008)
        for a,b in((z0-.02,z0+.05),(z1-.05,z1+.02)):K.box(XL0-.02,XL1+.02,y-.035,y+.02,a,b,p,.008);K.box(XL1-.02,XL1+.03,y-.03,.0,a,b,p,.008)
        for i in range(n+1):
            x=XL0+(XL1-XL0)*i/n;x=min(max(x,XL0+.02),XL1-.02);K.box(x-.026,x+.026,y-.03,y+.02,z0,z1,p,.006)
        for i in(1,2):K.box(XL1-.01,XL1+.025,y+1.3*i/3-.025,y+1.3*i/3+.025,z0,z1,p,.006)
    K.box(XL0,XL1,y,.3,4.80,4.92,w,.01);panel(4.92,5.86)
    for x in(-8.6,-6.4,-4.1):K.box(x-.12,x+.12,y+.06,.0,4.66,4.82,w,.01)
    rail(((XL0+.03,y+.05,5.88),(XL1-.03,y+.05,5.88)),.66,M('iron'),M('plumd'),step=.125);rail(((XL1-.05,y+.05,5.88),(XL1-.05,-.0,5.88)),.66,M('iron'),M('plumd'),step=.125)
    K.box(XL0,-8.45,.0,.3,4.9,8.35,c,.0);K.box(-7.0,XL1,.0,.3,4.9,8.35,c,.0);K.box(-8.45,-7.0,.0,.3,7.75,8.35,c,.0);K.box(-8.45,-7.0,1.1,1.2,5.8,7.8,M('cream2'),.0);K.box(-8.47,-8.42,.0,1.1,5.8,7.8,c,.0);K.box(-7.03,-6.98,.0,1.1,5.8,7.8,c,.0);door2(-8.20,-7.25,5.88,7.55,1.05,handles=False)
    for x in(-9.62,-6.55,-4.7,-2.75):K.box(x-.09,x+.09,-.03,.05,5.9,8.3,c2,.01)
    K.box(XL0-.03,XL1+.03,y-.03,.3,8.28,8.40,w,.01);K.box(XL0-.05,XL1+.05,y-.06,y+.02,8.33,8.43,p,.01)
    for x in(-7.75,-5.7,-3.9):lampglass(x,-.62,8.28,.15)
    K.box(XL0,XL1,-.25,.3,8.40,9.0,c,.0)
    for x in(-8.35,-7.55,-4.9,-4.1):K.lathe([(.115,0),(.115,.03),(.085,.03),(.085,-.06)],(x,-.235,8.72),c2,20,axis='y');K.lathe([(0,0),(.085,0)],(x,-.262,8.72),M('dark'),20,axis='y')
    K.box(XL0,XL1,y,.3,8.93,9.02,w,.01);panel(9.02,10.0);K.box(XL0,XL1,y,.0,9.98,10.02,w,.0)
    # ------------------------------------------------ right part with the gate
    K.box(XL1,-GW-.16,.0,.45,0,5.42,c,.0);K.box(GW+.16,XR,.0,.45,0,5.42,c,.0);K.box(-GW-.16,GW+.16,.0,.45,GH+.02,5.42,c,.0)
    for s in(-1,1):K.box(min(s*GW,s*(GW+.16)),max(s*GW,s*(GW+.16)),-.02,.62,0,GH+.03,c2,.015)
    K.box(-GW-.42,GW+.42,-.34,.02,GH+.02,GH+.20,c2,.02)
    for s in(-1,1):K.lathe([(0,0),(.13,0),(.13,.34),(0,.34)],(s*(GW+.42),.0,GH+.11),c2,20,axis='y',smooth=False)
    yo=-1.18;K.box(XL1+.02,XR,yo,.45,5.42,5.52,w,.01)
    for x in(-1.15,1.15):K.box(x-.09,x+.09,yo+.04,.0,5.30,5.43,w,.012)
    K.lathe([(.03,0),(.03,-.10),(.045,-.10),(.045,-.16)],(0,-.55,5.42),M('dark'),12);K.ball((0,-.55,5.20),.072,M('glow'),16,12,(1,1,1.25))
    q=K.quad([(-1.10,-.006,4.60),(1.10,-.006,4.60),(1.10,-.006,5.134),(-1.10,-.006,5.134)],decal('bhavan',HX+'s_bhavan.png'))
    # first floor above the gate
    K.box(XL1+.02,-2.05,yo,.4,5.5,9.6,c,.0);K.box(-.75,1.05,yo,.4,5.5,9.6,c,.0);K.box(2.35,XR,yo,.4,5.5,9.6,c,.0)
    for a,b in((-2.05,-.75),(1.05,2.35)):
        K.box(a,b,yo,.4,5.5,6.35,c,.0);K.box(a,b,yo,.4,8.05,9.6,c,.0);K.box(a,b,yo+.32,yo+.36,6.35,8.05,S('win','#2a3036' if not night else '#ffcf7a',rough=.12,coat=.6,emit=None if not night else '#ffb84d',estr=0 if not night else 1.6),.0)
        for t in np.linspace(a,b,6)[1:-1]:K.box(t-.012,t+.012,yo+.16,yo+.185,6.35,8.05,M('iron'),.0)
        for z in np.linspace(6.35,8.05,7)[1:-1]:K.box(a,b,yo+.16,yo+.185,z-.012,z+.012,M('iron'),.0)
        for u,v,z0,z1 in((a-.10,a,6.25,8.15),(b,b+.10,6.25,8.15),(a-.10,b+.10,6.25,6.35),(a-.10,b+.10,8.05,8.15)):K.box(u,v,yo-.05,yo+.12,z0,z1,p,.012)
        K.box(a-.22,b+.22,yo-.42,yo,8.22,8.31,c2,.012);K.box(a-.24,b+.24,yo-.45,yo-.38,8.20,8.34,p,.01)
    K.box(XL1+.02,XR,yo-.05,yo+.02,5.42,5.62,c2,.012);K.box(XL1+.02,XR,yo-.07,yo+.02,5.80,5.87,p,.008);K.box(XL1+.02,XR,yo-.10,yo+.45,9.55,9.68,p,.015);K.box(XL1+.02,XR,yo-.02,yo+.45,9.4,9.56,c2,.01)
    # outside steps at the far right
    for i in range(11):K.box(3.05+i*.21,XR+.25,-1.05,.0,.21*i,.21*(i+1),c2 if i%1==0 else c,.012)
    K.box(XR,XR+.35,-1.18,.5,0,9.6,c,.0)
def ground(D,mode='day'):
    use('ground');K.grid([[(x,y,-.02+.03*math.sin(x*.9)*math.cos(y*.7)) for x in np.linspace(-40,40,60)] for y in np.linspace(-45,-1.0,50)],M('sand'),name='ground');K.box(-2.55,XR+.4,-3.9,1.2,-.10,.012,M('gstep'),.02);K.box(-40,40,-1.0,3,-.2,-.01,M('plinth'),.0)
    for x in(-2.55,XR+.36):K.box(x-.06,x+.06,-3.95,-.3,-.1,.05,M('plinth'),.01)
    K.quad([(-1.55,-3.75,.018),(1.55,-3.75,.018),(1.55,-.65,.018),(-1.55,-.65,.018)],decal('rangoli1',HX+'rangoli1.png',rough=.9),name='rangoli')
def neighbours(mode='day'):
    """plain houses left and right and behind, a little paler"""
    use('far');r=np.random.default_rng(6);night=mode!='day'
    for x0,x1,y0,h,col in((-19.5,-10.2,.4,7.2,'#f0c9b0'),(-29,-19.9,1.2,9.2,'#cfe0dd'),(5.9,13.5,.6,6.4,'#e9d8ee'),(13.9,24,1.6,8.8,'#f5dfb4'),(24.5,34,2.5,7,'#cddfe8')):
        m=S('far'+col[1:],col,rough=.9,var=.03);t=S('fart'+col[1:],mixh(col,'#6b4a50',.42),rough=.8);K.box(x0,x1,y0,y0+5,0,h,m,.02);K.box(x0-.1,x1+.1,y0-.35,y0+.1,h-.05,h+.12,t,.02);K.box(x0-.05,x1+.05,y0-.8,y0,3.3,3.45,t,.02);n=int((x1-x0)/2.2)
        for i in range(n):
            cx=x0+(x1-x0)*(i+.5)/n;lit=night and r.random()<.75;wm=S('winf'+str(int(lit)),'#5d6a73' if not lit else '#ffd27a',rough=.3,emit='#ffbf5e' if lit else None,estr=1.5 if lit else 0)
            for z in(1.0,4.3)+((7.0,) if h>8.5 else()):
                K.prism(archpoly(cx,z,1.0,1.7),y0-.03,y0+.05,wm,'y');K.prism(archpoly(cx,z-.08,1.24,1.9),y0-.015,y0+.05,t,'y')
        for i in range(int((x1-x0)/.9)):K.box(x0+.45+i*.9-.09,x0+.45+i*.9+.09,y0-.3,y0-.18,h+.1,h+.75,m,.02)
        K.box(x0-.05,x1+.05,y0-.34,y0-.14,h+.72,h+.84,t,.02)
def mixh(a,b,t):
    a,b=(A(*[int(q.lstrip('#')[i:i+2],16) for i in(0,2,4)]) for q in(a,b));return '#%02x%02x%02x'%tuple(int(round(v)) for v in a+(b-a)*t)
def decorate(D,mode='day'):
    use('deco');y=-1.36;yo=-1.24;night=mode!='day'
    # flower bows on the parapet, the balcony and above the gate
    D.swags((XL0,y,9.98),(XL1,y,9.98),6,.42,.13,'oooyyy',drop=.9);D.swags((XL0,y,5.86),(XL1,y,5.86),6,.44,.13,'yyyooo',drop=1.0)
    D.swags((XL1+.1,yo-.05,9.52),(XR,yo-.05,9.52),6,.45,.13,'oooyyy',drop=1.0)
    scallop((XL1+.05,yo-.02,5.86),(XR,yo-.02,5.86),5,.44,silk('silkp'),name='bow',h=.5);D.swags((XL1+.05,yo-.10,5.86),(XR,yo-.10,5.86),5,.60,.115,'wwyyoo',drop=.0)
    return D
def gatedeco(D,mode='day'):
    use('gatedeco')
    # curtain of flower strings on both sides of the gate and the toran above it
    yg=-.36
    for s in(-1,1):
        for i,(x,l) in enumerate(((GW+.40,3.4),(GW+.27,3.0),(GW+.14,2.45),(GW+.01,1.8),(GW-.12,1.15))):D.drop((s*x,yg-.03*i,GH+.16),l,.105,'ooyy' if i%2 else 'yyoo')
    P=np.array([(x,yg-.02,GH+.13) for x in np.linspace(-GW-.45,GW+.45,60)]);D.string(P,.13,'oooyyy',fat=2);D.leaves(P-[0,.02,.03],.085,.26)
    D.swags((-GW+.1,yg-.05,GH+.10),(GW-.1,yg-.05,GH+.10),4,.30,.10,'ooyy',drop=.42)
    for x in(-GW-.45,GW+.45):D.ball((x,yg-.04,GH+.14),.23,.115,'ooy')
    # pots beside the gate, lamps along the plinth
    for s in(-1,1):
        K.box(s*2.45-.30,s*2.45+.30,-1.0,-.40,0,.34,M('plinth'),.02);K.box(s*2.45-.33,s*2.45+.33,-1.03,-.37,.34,.38,M('red'),.01);pot(s*2.45,-.70,.38,1.35);D.string([(s*2.45+.30*np.cos(a),-.70+.30*np.sin(a),.62-.06*np.cos(3*a)) for a in np.linspace(0,2*np.pi,40)],.075,'oy')
        for z,q in((0,0),(0,1),(0,2)):diya(s*(2.0+.0*q),-1.5-.55*q,.015,1.5)
    # the rest is on the house again
    return D
def flags(D,mode='day'):
    y=-1.36;yo=-1.24;night=mode!='day';use('deco')
    for i,x in enumerate(np.linspace(XL0+.3,XL1,9)):diya(x,-1.15,.60,1.3)
    # flags across the street and strings of lamps
    use('flags');pennants((-13,-1.0,8.4),(3.6,-6.5,7.4),.9,42,['silkp','silky','silkt','silkr','silkw'],.34);pennants((-2.6,-1.3,9.7),(12,-7,7.6),.9,36,['silky','silkr','silkw','silkt','silkp'],.34);use('deco')
    col='warm'
    if night:
        D.curtain((XL0+.05,y-.06,9.0),(XL1,y-.06,9.0),.24,2.55,.17,.017,col);D.curtain((XL1+.15,yo-.10,9.4),(XR,yo-.10,9.4),.24,1.15,.17,.017,col)
        D.curtain((XL0+.05,y-.04,4.86),(XL1,y-.04,4.86),.24,.62,.15,.017,col)
    # the cloth sign on the balcony
    xm=(XL0+XL1)/2;x=np.linspace(-1.75,1.75,40);P=np.array([[(xm+q,y-.10-.03*math.sin(q*4+z*2),5.98-z*(.98+.05*math.cos(q*1.8))) for q in x] for z in np.linspace(0,1,10)]);K.grid(P,silk('silkr'),name='sign');K.quad([(xm-1.45,y-.155,5.06),(xm+1.45,y-.155,5.06),(xm+1.45,y-.155,5.872),(xm-1.45,y-.155,5.872)],decal('shubh',HX+'s_shubh.png'),name='signt')
    for a,b in(((xm-1.75,y-.13,5.99),(xm+1.75,y-.13,5.99)),((xm-1.75,y-.13,4.97),(xm+1.75,y-.13,4.97))):D.string([a,b],.10,'yyoo')
    for z in(10.03,5.90):D.lights([(XL0,y-.05,z),(XL1,y-.05,z)],.16,.020,col)
    D.lights([(XL1,yo-.14,9.70),(XR,yo-.14,9.70)],.16,.020,col)
def sky(mode):
    if mode=='day':bl.world('#cfe2ff',.55);bl.sun('sun',(.62,1.0,-.78),2.9,.035,'#ffe6be');bl.area('bounce',(-2,-14,1.0),(-2,0,4),9,330,'#ffe3bd')
    if mode=='dusk':bl.world('#8a86c8',.36);bl.sun('sun',(.8,1.,-.30),.9,.25,'#ffa86b');bl.area('warm',(-3,-9,6.5),(-1,0,3),6,620,'#ffc58a')
    if mode=='night':bl.world('#2c3a78',.22);bl.sun('moon',(-.5,1.,-1.1),.16,.05,'#a9bdff');bl.area('warm',(-3,-10,7),(-1,0,3.5),6,560,'#ffcf96')
def build(mode='day',gate=True,hi=False,inside=False):
    D=Decor(hi=hi);G=Decor(hi=True,seed=2);front(D,mode);ground(D,mode);neighbours(mode);decorate(D,mode);gatedeco(G,mode);flags(D,mode)
    if inside:
        import court;P=Decor(seed=5);court.passage(P,'day');court.yard(P,'day');use('ydeco');court.dressyard(P,'day');use('yard');K.flush();use('ydeco');P.flush(lamp=2.);bl.area('pin',(.35,1.0,3.9),(.0,1.2,0),.8,75 if mode=='day' else 90,'#ffd3a0');bl.area('pin2',(.35,4.2,3.9),(.0,4.2,0),.8,50,'#ffd3a0');bl.area('yin',(.2,12.5,9.0),(.2,12.5,0),6,300 if mode=='day' else 60,'#eef3ff' if mode=='day' else '#ffc98c')
    if gate:gateleaf(-1,'gateL');gateleaf(1,'gateR')
    if not inside:use('house');K.box(-2.2,2.2,.42,.44,0,4.5,M('dark'),.0)
    use('tree');neem(4.35,-3.0,7.2,(1.75,1.5,1.9),n=3400);use('house');K.flush();use('gatedeco');G.flush();use('deco');D.flush(lamp=5. if mode!='day' else 2.2);sky(mode)
