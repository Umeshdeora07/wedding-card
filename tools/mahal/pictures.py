"""Draws the pictures of the film as shapes, cuts them into mirror pieces and writes mosaic.js.

  pip install shapely scipy fonttools brotli uharfbuzz pillow
  python3 pictures.py            all pictures
  python3 pictures.py look       also saves a flat preview of each one next to this file's work folder"""
import sys, os, json, base64, struct, tempfile, subprocess, re, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'mosaic.js')
WORK = os.environ.get('WORK', tempfile.gettempdir())
MIRROR, GOLD, GLASS1, GLASS2, LEAF, RELIEF, PEARL, DARK, RUBY, PINK, EMERALD, TEAL, SAPPHIRE, VIOLET, SAFFRON, AQUA = range(16)

def font(name, query):
    p = os.path.join(WORK, name+'.ttf')
    if not os.path.exists(p):
        css = subprocess.run(['curl', '-sf', '-A', 'Mozilla/4.0', 'https://fonts.googleapis.com/css?family='+query], capture_output=True, check=True).stdout.decode()
        open(p, 'wb').write(subprocess.run(['curl', '-sf', re.search(r'url\((https://[^)]+)\)', css)[1]], capture_output=True, check=True).stdout)
    return p

def balls(g, least=12):
    """the round drops at the ends of letters: circles that touch the outline nearly all the way round"""
    found = []
    for p in polys(g):
        a, b, c, d = p.bounds; X, Y = np.meshgrid(np.arange(a, c, 3), np.arange(b, d, 3)); pts = shapely.points(X.ravel(), Y.ravel())
        dist = np.where(shapely.contains(p, pts), shapely.distance(p.boundary, pts), 0).reshape(X.shape)
        for y, x in zip(*np.nonzero(dist > least)):
            r = dist[y, x]
            if r < dist[max(0, y-4):y+5, max(0, x-4):x+5].max(): continue
            t = np.linspace(0, 6.2832, 48, False); q = shapely.points(X[y, x]+np.cos(t)*r*1.16, Y[y, x]+np.sin(t)*r*1.16)
            if (~shapely.contains(p, q)).mean() > .52: found.append((X[y, x], Y[y, x], r))
    out = []
    for f in sorted(found, key=lambda f: -f[2]):
        if all(math.hypot(f[0]-o[0], f[1]-o[1]) > f[2] for o in out): out.append(f)
    return out

def circle(x, y, r): return Point(x, y).buffer(r, 24)
def outline(g, grow=0, w=2.2): return [(w, np.array(r.simplify(.35).coords)) for r in rings(g.buffer(grow))]

def lettering(g, size, col, jewel):
    """letters as inlay: a gem in every round drop, mirror rows in the strokes, a gold edge"""
    P, gems = [], balls(g, size*.62)
    rest = g
    for x, y, r in gems:
        rest = rest.difference(circle(x, y, r+1.2)); P.append((circle(x, y, r*.60), jewel, 0))
        n = max(6, round(6.28*r*.82/(size*.62))); ring = circle(x, y, r).difference(circle(x, y, r*.66))
        P += [(c, col, 0) for c in cells(ring, [(x+math.cos(a)*r*.83, y+math.sin(a)*r*.83) for a in np.arange(n)/n*6.2832], 1.5)]
    P += [(p, col, 0) for p in rows(rest, size, 1.12, 2.2)]
    return P, outline(g, 3.2)

def names():
    F = font('ElsieSwashCaps', 'Elsie+Swash+Caps:900')
    u, t = (fit(word(F, w).buffer(7, join_style='round'), 900) for w in ('Umesh', 'Taniya'))
    s = min(u.bounds[3]-u.bounds[1], 999)
    u = affinity.translate(u, 0, -205); t = affinity.translate(t, 0, 188)
    w = fit(word(F, 'weds', 26).buffer(5), 236, 0, 0)
    A, a = lettering(u, 23, MIRROR, RUBY); B, b = lettering(t, 23, MIRROR, RUBY); C, c = [(p, RELIEF, 0) for p in rows(w, 21, 1.3, .5, wob=.02)], []
    return A+B+C, a+b+c

# ---- drawing tools
def path(d, n=12):
    """an SVG path (M L C Q Z, capital letters) as a shape"""
    out, cur, i = [], [], 0; t = re.findall(r'[MLCQZ]|-?\d+\.?\d*', d)
    num = lambda k: [np.array([float(t[i+1+2*j]), float(t[i+2+2*j])]) for j in range(k)]
    op = None
    while i < len(t):
        if t[i] in 'MLCQZ': op = t[i]
        else: i -= 1
        if op == 'Z': i += 1; continue
        k = {'M': 1, 'L': 1, 'C': 3, 'Q': 2}[op]; q = num(k); i += 1+2*k; u = np.linspace(0, 1, n+1)[1:, None]
        if op == 'M': cur = [q[0]]; out.append(cur); op = 'L'
        elif op == 'L': cur.append(q[0])
        elif op == 'Q': a = cur[-1]; cur += list((1-u)**2*a+2*u*(1-u)*q[0]+u*u*q[1])
        else: a = cur[-1]; cur += list((1-u)**3*a+3*u*(1-u)**2*q[0]+3*u*u*(1-u)*q[1]+u**3*q[2])
    return unary_union([Polygon(c).buffer(0) for c in out if len(c) > 2])

def curve(pts, n=40):
    """points on a smooth line through pts (x, y, width...)"""
    from scipy.interpolate import CubicSpline, PchipInterpolator
    p = np.array(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; q = np.linspace(0, s[-1], n)
    return np.column_stack([CubicSpline(s, p[:, :2])(q), PchipInterpolator(s, p[:, 2:])(q)]) if p.shape[1] > 2 else CubicSpline(s, p)(q)

def tube(pts, n=30):
    c = curve(pts, n); b = [Point(x, y).buffer(w/2, 12) for x, y, w in c]
    return unary_union([unary_union(b[i:i+2]).convex_hull for i in range(n-1)])

def petal(x, y, turn, L, w, bend=0, sharp=.05):
    """a petal from its foot at x, y; turn 0 points up, bend curls the tip sideways"""
    g = path(f'M0 0C{-w*.50} {-L*.14} {-w*.70} {-L*.52} {-w*.36} {-L*.80}C{-w*.20} {-L*.92} {-w*sharp} {-L*.95} 0 {-L}C{w*sharp} {-L*.95} {w*.20} {-L*.92} {w*.36} {-L*.80}C{w*.70} {-L*.52} {w*.50} {-L*.14} 0 0Z')
    g = Polygon([(q+bend*(r/L)**2, r) for q, r in g.exterior.coords]).buffer(0)
    return affinity.translate(affinity.rotate(g, turn, origin=(0, 0)), x, y)

def leaf(x, y, turn, a, b, k=8):
    """one pointed piece, a long and b wide (half sizes), turn in degrees, 0 points right"""
    p = [(1, 0), (.52, .58), (0, .8), (-.52, .58), (-1, 0), (-.52, -.58), (0, -.8), (.52, -.58)]
    return affinity.translate(affinity.rotate(Polygon([(u*a, v*b) for u, v in p]), turn, origin=(0, 0)), x, y)

def bead(x, y, r): return Polygon([(x+math.cos(a)*r, y+math.sin(a)*r) for a in np.arange(8)*math.pi/4])
def kite(x, y, r, q=1.): return Polygon([(x+r, y), (x, y+r*q), (x-r, y), (x, y-r*q)])
def flip(g): return affinity.scale(g, -1, 1, origin=(0, 0))

class Art:
    """Pieces are laid from the front to the back: a new shape only fills what is still free."""
    def __init__(self): self.P, self.L, self.G, self.B = [], [], [], []
    def lay(self, g): self.G.append(g); self.B.append(g.bounds)
    def near(self, g, pad=0.):
        if not self.G: return Polygon()
        b = np.array(self.B); x0, y0, x1, y1 = g.bounds
        return unary_union([self.G[i] for i in np.nonzero((b[:, 0] < x1+pad) & (b[:, 2] > x0-pad) & (b[:, 1] < y1+pad) & (b[:, 3] > y0-pad))[0]])
    def free(self, g, pad=2.4): n = self.near(g, pad); return g if n.is_empty else g.difference(n.buffer(pad, 4))
    def shape(self, g, size, col, part=0, edge=1.9, gap=2., ratio=1.15, both=False, pad=2.4):
        if both: self.shape(g, size, col, part, edge, gap, ratio, False, pad); return self.shape(flip(g), size, col, part, edge, gap, ratio, False, pad)
        g = self.free(g, pad).buffer(-1).buffer(1)
        if g.is_empty: return
        for p in rows(g, size, ratio, gap):
            c = p.centroid; k = col(c.x, c.y) if callable(col) else col[len(self.P) % len(col)] if isinstance(col, (list, tuple)) else col
            self.P.append((p, k, part))
        if edge: self.L += outline(g.buffer(0), 1.6, edge)
        self.lay(g)
    def gem(self, g, col, part=0, both=False, edge=0, strict=True):
        """a whole shape as one piece"""
        for q in ([g, flip(g)] if both else [g]):
            if strict and self.near(q).intersection(q).area > q.area*.06: continue
            self.P.append((q, col, part)); self.lay(q)
            if edge: self.L += outline(q, 2.2, edge)
    def ring(self, x, y, r0, r1, n, col, part=0, gap=2., phase=0., both=False):
        """a round band cut into n pieces"""
        for sx in ([1, -1] if both else [1]):
            for i in range(n):
                a, b = ((i+phase)/n*2*math.pi, (i+1+phase)/n*2*math.pi); t = np.linspace(a, b, 5)
                q = Polygon([(sx*(x+math.cos(u)*r1), y+math.sin(u)*r1) for u in t]+[(sx*(x+math.cos(u)*r0), y+math.sin(u)*r0) for u in t[::-1]]).buffer(-gap/2)
                self.gem(q, col[i % len(col)] if isinstance(col, (list, tuple)) else col, part, strict=False) if q.geom_type == 'Polygon' and not q.is_empty else None
    def jewel(self, x, y, r, col, rim=MIRROR, part=0, n=10, both=False):
        """a gem in a ring of little mirrors"""
        self.gem(bead(x, y, r*.60), col, part, both, strict=False); self.ring(x, y, r*.68, r, n, rim, part, 1.6, both=both)
        for sx in ([1, -1] if both else [1]): self.L += [(1.7, np.array(circle(sx*x, y, r+1.6).exterior.coords))]
    def chain(self, pts, step, make, col, part=0, both=False):
        """pieces strung along a line; make(x, y, turn, i) gives the shape"""
        l = LineString(curve(pts, 60)); n = max(1, round(l.length/step))
        for i in range(n):
            q, w = l.interpolate((i+.5)/n, normalized=True), l.interpolate(min(1, (i+.5)/n+.004), normalized=True)
            self.gem(make(q.x, q.y, math.degrees(math.atan2(w.y-q.y, w.x-q.x)), i), col[i % len(col)] if isinstance(col, (list, tuple)) else col, part, both, strict=False)
    def wire(self, pts, w=1.6, both=False, smooth=True):
        c = curve(pts, max(12, 9*len(pts)))[:, :2] if smooth else np.array(pts, float)
        self.L.append((w, c)); both and self.L.append((w, c*[-1, 1]))
    def done(self, w=960, h=960):
        """moved and scaled so that everything is inside w x h, with the middle at 0, 0"""
        b = np.array([p.bounds for p, _, _ in self.P]); x0, y0, x1, y1 = b[:, 0].min(), b[:, 1].min(), b[:, 2].max(), b[:, 3].max()
        k = min(w/(x1-x0), h/(y1-y0)); cx, cy = (x0+x1)/2, (y0+y1)/2; f = [k, 0, 0, k, -cx*k, -cy*k]
        return [(affinity.affine_transform(p, f), c, n) for p, c, n in self.P], [(q*k, (v-[cx, cy])*k) for q, v in self.L]

# ---- the pictures
def ganesh():
    A = Art()
    # tilak, eyes, brows, tusks
    A.gem(affinity.rotate(leaf(0, -122, 90, 21, 13), 0), RUBY, edge=1.5); A.shape(tube([(-24, -150, 7), (-20, -100, 10), (0, -84, 11), (20, -100, 10), (24, -150, 7)]), 9, GOLD, edge=1.1)
    eye = affinity.rotate(path('M-42 4C-24 -22 14 -26 42 -4C16 20 -18 22 -42 4Z'), 6, origin=(0, 0)); eye = affinity.translate(eye, 86, -52)
    A.gem(bead(84, -53, 11.5), DARK, both=True); A.shape(eye, 14, PEARL, edge=1.7, both=True, pad=1.4)
    A.shape(tube([(40, -92, 5), (84, -104, 12), (136, -82, 5)]), 13, DARK, edge=0, both=True)
    A.shape(tube([(70, 86, 27), (112, 122, 22), (166, 118, 7)]), 17, PEARL, edge=1.7); A.shape(tube([(-70, 86, 27), (-98, 108, 25), (-112, 116, 21)]), 17, PEARL, edge=1.7)
    # beads down the trunk
    for i, y in enumerate(np.linspace(-52, 96, 7)): A.gem(bead(-i*.3, y, 9.4-i*.7), [RUBY, GOLD][i % 2])
    A.gem(path('M-112 238C-134 236 -136 214 -120 202C-112 196 -110 190 -108 182C-106 190 -104 196 -96 202C-80 214 -82 236 -112 238Z').buffer(0), SAFFRON, edge=1.6)
    trunk = tube([(0, -70, 128), (0, 30, 112), (-2, 130, 98), (-18, 214, 86), (-66, 284, 74), (-142, 296, 62), (-190, 244, 50), (-176, 186, 38), (-148, 172, 28)], 50)
    A.shape(trunk, 23, MIRROR, ratio=1.0)
    # crown
    A.gem(path('M0 -262C-34 -290 -30 -330 0 -372C30 -330 34 -290 0 -262Z'), RUBY, edge=1.8); A.jewel(74, -276, 21, EMERALD, PEARL, n=8, both=True); A.gem(bead(0, -466, 13), RUBY, edge=1.4)
    band = path('M-176 -164C-90 -206 90 -206 176 -164L184 -212C92 -254 -92 -254 -184 -212Z')
    for i in range(-4, 5): A.gem(affinity.rotate(leaf(i*40, -221+abs(i)**1.7*3.1, 90, 15, 11), i*4), [EMERALD, RUBY][i % 2], strict=False)
    A.shape(band, 18, PEARL, ratio=1.0)
    A.shape(path('M-158 -230C-170 -290 -124 -312 -100 -344C-74 -378 -40 -396 -26 -424C-16 -444 -10 -450 0 -452C10 -450 16 -444 26 -424C40 -396 74 -378 100 -344C124 -312 170 -290 158 -230C90 -254 -90 -254 -158 -230Z'), 21, GOLD)
    A.jewel(206, -196, 25, RUBY, GOLD, n=9, both=True)
    # head and ears
    A.shape(path('M0 -180C70 -184 134 -178 162 -150C190 -100 190 -30 158 24C132 64 104 82 80 116C50 150 -50 150 -80 116C-104 82 -132 64 -158 24C-190 -30 -190 -100 -162 -150C-134 -178 -70 -184 0 -180Z'), 25, MIRROR)
    A.jewel(262, 168, 22, SAFFRON, PEARL, n=8, both=True); A.gem(leaf(262, 212, 90, 17, 10), RUBY, both=True, edge=1.2)
    ear = path('M158 -156C200 -244 312 -268 372 -208C428 -150 418 -26 360 56C322 108 270 150 226 132C188 114 172 66 164 22C184 -30 184 -104 158 -156Z')
    A.shape(affinity.scale(ear, .66, .70, origin=(262, -60)), 25, lambda x, y: PINK if (abs(x)-262)**2/52**2+(y+56)**2/80**2 > .8 else RUBY, both=True)
    A.shape(ear, 25, MIRROR, both=True, edge=2.2)
    # lotus seat
    for t, L in ((0, 150), (27, 156), (52, 166), (74, 178)):
        for k in ({t, -t}): A.shape(petal(k*1.5, 486, k, L, 84), 22, lambda x, y, k=k: PINK if math.hypot(x-k*1.5, y-486) > 84 else RUBY)
    # halo
    n = 30
    for i in range(n):
        a = i/n*360; r = math.radians(a-90); q = petal(math.cos(r)*366, math.sin(r)*366-16, a, 104, 66)
        A.shape(q, 27, [SAFFRON, RUBY][i % 2], edge=1.5, ratio=1.3)
    for i in range(60):
        r = math.radians(i*6-90); A.gem(bead(math.cos(r)*348, math.sin(r)*348-16, 9), [MIRROR, GOLD][i % 2])
    return A.done()

def peacocks():
    A = Art(); R = np.array([238., 206.])
    def eye(x, y, turn, s):
        f = lambda g: affinity.translate(affinity.rotate(affinity.scale(g, s, s, origin=(0, 0)), turn, origin=(0, 0)), x, y)
        A.gem(f(path('M0 -2C-9 -15 -22 -8 -17 6C-13 17 -5 20 0 21C5 20 13 17 17 6C22 -8 9 -15 0 -2Z')), SAPPHIRE, both=True, strict=False)
        A.shape(f(path('M0 -20C-20 -20 -30 -6 -27 11C-22 29 -10 33 0 34C10 33 22 29 27 11C30 -6 20 -20 0 -20Z')), 15*s, AQUA, edge=0, both=True, pad=1.8, ratio=2.5)
        A.shape(f(path('M0 -58C-22 -42 -44 -26 -44 4C-44 34 -24 50 0 52C24 50 44 34 44 4C44 -26 22 -42 0 -58Z')), 26*s, [SAFFRON, GOLD], both=True, edge=1.7, pad=1.8, ratio=1.5)
    # bird: beak, eye, head, crest, wing, neck, body
    A.gem(bead(118, -214, 6.5), DARK, both=True); A.ring(118, -214, 8.5, 15, 6, PEARL, gap=1.4, both=True)
    A.shape(path('M96 -228C78 -222 62 -208 50 -190C66 -194 82 -194 98 -196Z'), 13, GOLD, both=True, edge=1.5)
    A.shape(circle(120, -210, 32), 15, SAPPHIRE, both=True, edge=1.8)
    for k, L in ((-34, 66), (-14, 78), (6, 82), (26, 76), (46, 62)):
        r = math.radians(k-90); a = np.array([128, -240]); e = a+np.array([math.cos(r), math.sin(r)])*L
        A.wire([a, (a+e)/2+[2, 0], e], 1.2, both=True); A.gem(leaf(*e, k-90, 13, 10), [EMERALD, SAPPHIRE][(k//2) % 2], both=True, strict=False)
    wing = path('M128 128C176 70 262 96 322 196C268 236 176 236 134 186C124 166 122 146 128 128Z')
    A.shape(wing, 21, lambda x, y: [SAFFRON, GOLD, MIRROR, TEAL][int((abs(x)-128+(y-150)*.3)//34) % 4], both=True)
    body = tube([(120, -190, 48), (104, -140, 44), (90, -84, 54), (92, -8, 78), (112, 76, 118), (152, 150, 146), (214, 200, 112), (266, 226, 40)], 50)
    A.shape(body, 21, lambda x, y: AQUA if y > 118 else TEAL if y > 34 else SAPPHIRE, both=True, edge=2.2)
    # tail: eyes in three rows, leaves along the stems
    end = np.array([(212, -404), (304, -432), (392, -398), (450, -318), (474, -220), (478, -118), (466, -18), (440, 78)], float)
    mid = np.array([(222, -270), (294, -300), (360, -262), (400, -186), (410, -96), (400, -4), (372, 78)], float)
    low = np.array([(236, -142), (296, -156), (336, -90), (338, -4), (310, 74)], float)
    turn = lambda e: math.degrees(math.atan2(e[1]-R[1], e[0]-R[0]))+90
    for row, s in ((end, .84), (mid, .72), (low, .60)):
        for e in row: eye(*e, turn(e), s)
    for row, s in ((end, .84), (mid, .72), (low, .60)):
        for e in row:
            bow = np.array([-(e-R)[1], (e-R)[0]])*.05*(1 if e[0] < 330 else -1); foot = e+(R-e)/np.hypot(*(R-e))*50*s; c = curve([R, (R+foot)/2+bow, foot], 40); A.wire(c[::6].tolist()+[foot], 1.3, both=True); l = LineString(c)
            for k in np.arange(64, l.length-16, 33):
                q, w = l.interpolate(k), l.interpolate(k+1); a = math.degrees(math.atan2(w.y-q.y, w.x-q.x))
                for side in (1, -1):
                    r = math.radians(a+side*90); A.gem(leaf(q.x+math.cos(r)*8.5, q.y+math.sin(r)*8.5, a+side*24, 17, 8.8), [EMERALD, TEAL, EMERALD, MIRROR][int(k/33) % 4], both=True)
    # feet on a vine with a lotus in the middle
    for x in (150, 186): A.wire([(x, 214), (x-4, 268), (x-8, 318)], 3.2, both=True); A.wire([(x-30, 326), (x-8, 316), (x+16, 328)], 2.6, both=True)
    for t, L in ((0, 108), (30, 108), (58, 112), (84, 118)):
        for k in ({t, -t}): A.shape(petal(k*.4, 392, k, L, 62), 20, lambda x, y, k=k: PINK if math.hypot(x-k*.4, y-392) > 56 else RUBY)
    for sg in (1,):
        A.wire([(24, 398), (110, 366), (220, 338), (330, 360), (440, 330)], 2.6, both=True)
        for i, (x, y, a) in enumerate([(96, 344, -50), (116, 392, 28), (176, 372, 34), (232, 312, -48), (258, 368, 40), (306, 330, -36), (330, 386, 34), (388, 322, -56), (404, 366, 20)]): A.gem(leaf(x, y, a, 23, 13), [EMERALD, TEAL][i % 2], both=True)
        A.jewel(446, 326, 22, SAFFRON, PINK, n=8, both=True)
    return A.done()

def lotus():
    A = Art(); F = (0, 268)
    def P(t, L, w, size, bend=0, tones=(RUBY, PINK, PEARL)):
        for k in ({t, -t}):
            x0, y0 = F[0]+k*.55, F[1]-abs(k)*.10
            A.shape(petal(x0, y0, k, L, w, bend*np.sign(k)), size, lambda x, y: tones[min(2, int(math.hypot(x-x0, y-y0)/L*2.55))], edge=2.1)
    P(0, 300, 178, 26); P(27, 318, 172, 26, 8); P(53, 336, 168, 26, 14); P(78, 352, 150, 26, 22); P(102, 330, 120, 25, 26)
    P(13.5, 392, 160, 27, 0, (RUBY, RUBY, PINK)); P(40, 410, 160, 27, 10, (RUBY, RUBY, PINK)); P(66, 424, 150, 27, 18, (RUBY, RUBY, PINK))
    # leaves and water
    for k, x, y in ((112, 40, 300), (128, 30, 306)): A.shape(petal(x, y, k, 330 if k < 120 else 250, 108, 18), 25, lambda x, y: EMERALD if int(abs(x)/52) % 2 else TEAL, both=True)
    for j in range(4):
        y = 366+j*30; n = 13-j*2
        for i in range(-n, n+1):
            A.gem(leaf(i*36+(j % 2)*18, y+math.sin(i*1.3+j)*4, 0, 15, 6.5), [AQUA, SAPPHIRE, MIRROR][(i+j) % 3])
    # rays of light over it
    for j, (r, n) in enumerate(((486, 17), (536, 18), (590, 17), (648, 18))):
        for i in range(n):
            a = (i-(n-1)/2)*(7.4 if j % 2 == 0 else 7.4); q = math.radians(a-90); x, y = F[0]+math.cos(q)*r, F[1]+math.sin(q)*r
            if abs(x) > 470: continue
            A.gem(leaf(x, y, a-90, 22 if j % 2 else 13, 8.5 if j % 2 else 12), [GOLD, SAFFRON, MIRROR, GOLD][j])
    return A.done()

def horse():
    A = Art()
    # bridle, plume, eye, ear
    A.gem(bead(288, -276, 7.5), DARK); A.gem(leaf(253, -412, 78, 40, 13), RUBY, edge=1.4); A.gem(leaf(222, -404, 62, 34, 11), SAFFRON, edge=1.4); A.gem(leaf(283, -400, 100, 34, 11), SAFFRON, edge=1.4)
    A.jewel(248, -354, 17, EMERALD, GOLD, n=7)
    A.shape(path('M214 -326C200 -352 204 -376 222 -388C232 -372 236 -352 232 -330Z').buffer(0), 15, MIRROR)
    A.chain([(264, -334), (268, -290), (276, -244), (286, -196)], 14, lambda x, y, a, i: bead(x, y, 6), [RUBY, GOLD]); A.chain([(338, -258), (330, -220), (322, -186)], 12, lambda x, y, a, i: bead(x, y, 5.4), [GOLD, RUBY]); A.jewel(276, -246, 13, RUBY, GOLD, n=6)
    A.wire([(276, -246), (302, -240), (332, -232)], 2.2)
    # garland and necklace
    for i, (a, b, c) in enumerate((((84, -136), (150, 2), (244, -62)), ((118, -178), (176, -66), (246, -112)))):
        A.chain([a, b, c], 24-i*4, lambda x, y, t, k, i=i: bead(x, y, 11-i*2), [[SAFFRON, PEARL], [GOLD, RUBY]][i])
    # saddle and cloth
    A.shape(path('M-104 -150C-96 -196 -58 -190 -34 -160C-6 -168 26 -196 56 -192C74 -176 66 -150 60 -132C16 -116 -50 -118 -104 -150Z'), 19, GOLD)
    A.jewel(-22, -28, 40, EMERALD, SAFFRON, n=11)
    for i in range(8): r = i*math.pi/4; A.gem(leaf(-22+math.cos(r)*60, -28+math.sin(r)*60, i*45, 14, 9), [MIRROR, PINK][i % 2], strict=False)
    cloth = path('M-126 -146C-60 -112 10 -110 74 -128C92 -70 100 0 96 62C40 92 -76 94 -150 58C-154 -8 -146 -80 -126 -146Z')
    A.shape(cloth.difference(cloth.buffer(-24)), 21, [GOLD, SAFFRON], ratio=1.0); A.shape(cloth, 23, RUBY)
    A.chain([(-148, 74), (-76, 104), (-10, 110), (50, 102), (96, 78)], 21, lambda x, y, a, i: leaf(x, y+4, 90, 12, 7.5), [PEARL, GOLD])
    # legs: near ones first
    hoof = lambda x, y, t: affinity.translate(affinity.rotate(path('M-17 -16L15 -16L24 12L-22 12Z'), t, origin=(0, 0)), x, y)
    for x, y, t in ((190, 380, 0), (-232, 384, 0), (262, 262, 24), (-146, 384, 0)): A.shape(hoof(x, y, t), 15, GOLD, edge=1.7)
    L1 = tube([(176, 20, 96), (182, 100, 58), (184, 178, 38), (183, 262, 27), (188, 330, 28), (190, 366, 30)]); L2 = tube([(-206, 0, 150), (-232, 88, 104), (-262, 176, 52), (-262, 214, 40), (-240, 300, 28), (-232, 370, 31)])
    for q in ((183, 292), (-243, 300)): A.ring(q[0], q[1], 0, 17, 6, [RUBY, GOLD])
    torso = path('M60 -118C110 -150 118 -250 158 -302C180 -332 212 -348 238 -340C262 -330 286 -310 302 -288C332 -254 366 -234 392 -204C404 -188 400 -168 384 -162C366 -156 350 -164 338 -174C318 -184 300 -188 282 -188C266 -186 256 -180 248 -168C240 -130 246 -80 236 -36C228 14 214 52 176 84C120 112 40 114 -40 110C-100 106 -150 98 -180 92C-250 100 -292 20 -282 -50C-274 -104 -230 -134 -170 -136C-110 -138 -60 -110 0 -108C25 -108 45 -110 60 -118Z')
    mane = path('M236 -346C196 -384 134 -338 112 -278C92 -224 86 -172 30 -132C48 -106 74 -108 84 -128C128 -168 128 -250 166 -300C186 -326 210 -340 236 -346Z')
    A.shape(mane, 18, lambda x, y: [RUBY, SAFFRON][int((x-y)/30) % 2])
    A.shape(unary_union([torso, L1, L2]), 24, MIRROR, edge=2.4)
    A.shape(tube([(196, 10, 90), (246, 78, 50), (306, 118, 38), (296, 178, 26), (274, 226, 25), (266, 250, 28)]), 21, AQUA, edge=2.2); A.shape(tube([(-170, 30, 120), (-160, 110, 78), (-184, 188, 42), (-176, 226, 34), (-156, 304, 26), (-148, 370, 30)]), 21, AQUA, edge=2.2)
    A.shape(path('M-266 -104C-334 -156 -404 -92 -410 14C-414 114 -384 196 -434 300C-360 262 -330 176 -338 92C-342 12 -330 -36 -280 -50Z'), 21, lambda x, y: [RUBY, SAFFRON, GOLD][int((y+200)/46) % 3], edge=2.2)
    # ground: a row of flowers
    for i in range(-6, 6):
        x = i*74+18; A.gem(leaf(x, 440, 0, 24, 11), [EMERALD, TEAL][i % 2]); A.gem(bead(x+37, 440, 12), [SAFFRON, PINK][i % 2], edge=1.2)
    A.wire([(-470, 416), (0, 416), (470, 416)], 2, smooth=False); A.wire([(-470, 464), (0, 464), (470, 464)], 2, smooth=False)
    return A.done()

def dhol():
    """the drum under the umbrella (it is not scaled: turning.js puts it in its place)"""
    A = Art()
    for x in (-1, 1):
        A.shape(affinity.translate(affinity.scale(circle(0, 0, 62), .34, 1), x*132, 0), 20, PEARL, edge=1.8); A.shape(affinity.translate(affinity.scale(circle(0, 0, 80), .36, 1), x*130, 0), 15, GOLD, edge=1.8)
    body = path('M-128 -78C-60 -112 60 -112 128 -78L128 78C60 112 -60 112 -128 78Z')
    for i in range(6): x = -88+i*35; A.gem(affinity.translate(affinity.rotate(leaf(0, 0, 0, 74, 7.5), 78 if i % 2 else -78, origin=(0, 0)), x, 0), GOLD, strict=False)
    A.shape(body, 25, lambda x, y: RUBY if abs(y) < 52 else EMERALD)
    A.shape(tube([(-122, -86, 5), (-60, -150, 6), (0, -172, 6)]), 14, GOLD, edge=0); A.shape(tube([(122, -86, 5), (60, -150, 6), (0, -172, 6)]), 14, GOLD, edge=0)
    return A.P, []

def circles():
    """seven rings round the holy fire, seen from above; the part number says which ring"""
    A = Art()
    for j, (r, c) in enumerate(((74, GOLD), (56, RUBY), (38, SAFFRON))):
        sq = affinity.rotate(box(-r, -r, r, r), 45, origin=(0, 0)); inner = affinity.rotate(box(-r+15, -r+15, r-15, r-15), 45, origin=(0, 0)); A.shape(sq.difference(inner), 15, c, 0, edge=1.3, ratio=1.2)
    tone = [(RUBY, GOLD), (SAFFRON, MIRROR), (PINK, GOLD), (EMERALD, MIRROR), (SAPPHIRE, GOLD), (VIOLET, MIRROR), (RUBY, SAFFRON)]
    for k in range(7):
        r = 132+k*54; n = 2*round(math.pi*r/(33 if k % 2 else 37)); a, b = tone[k]
        for i in range(n):
            t = (i+.5*(k % 2))/n*2*math.pi; x, y, d = math.cos(t)*r, math.sin(t)*r, math.degrees(t)
            if k % 3 == 0: A.gem(leaf(x, y, d, 21, 14) if i % 2 else bead(x, y, 9), a if i % 2 else b, k+1, strict=False)
            elif k % 3 == 1: A.gem(affinity.rotate(kite(x, y, 17, .86), d, origin=(x, y)) if i % 2 else affinity.rotate(leaf(x, y, 0, 19, 8), d, origin=(x, y)), a if i % 2 else b, k+1, strict=False)
            else: A.gem(leaf(x, y, d+90, 22, 11) if i % 2 else affinity.rotate(kite(x, y, 11), d, origin=(x, y)), a if i % 2 else b, k+1, strict=False)
        A.L.append((1.5, np.array(circle(0, 0, r+27).exterior.coords)))
    return A.done()

def pack(P):
    b = bytearray()
    for p, col, part in P:
        c, w = eight(p); R = max(.5, float(np.abs(w).max())); q = min(255, math.ceil(R*2))
        b += struct.pack('<hhBBB16b', round(c[0]*40), round(c[1]*40), q, col, part, *[max(-127, min(127, round(v/(q/2)*127))) for v in w.ravel()])
    return base64.b64encode(bytes(b)).decode()

PICTURES = {'names': names, 'ganesh': ganesh, 'peacocks': peacocks, 'lotus': lotus, 'horse': horse, 'dhol': dhol, 'circles': circles}
LOOK = {0: (225, 232, 240), 1: (245, 190, 90), 5: (220, 160, 70), 6: (250, 240, 215), 7: (50, 20, 40), 8: (225, 30, 60), 9: (245, 80, 150), 10: (20, 160, 100), 11: (0, 150, 165), 12: (50, 80, 220), 13: (150, 85, 215), 14: (255, 150, 30), 15: (170, 215, 235), 2: (225, 30, 60), 3: (245, 190, 90), 4: (20, 160, 100)}
def one(k):
    rng.bit_generator.state = np.random.default_rng(21).bit_generator.state
    P, L = PICTURES[k](); b = np.array([p.bounds for p, _, _ in P])
    if LOOKING: show([(p, LOOK[c]) for p, c, _ in P], os.path.join(WORK, k+'.png'), lines=L)
    print(k, len(P), 'pieces,', len(L), 'gold lines', flush=True)
    return k, {'n': len(P), 'h': round(float(b[:, 3].max()-b[:, 1].min())), 'd': pack(P), 'l': [[round(w, 1), *[round(float(v)) for v in q.ravel()]] for w, q in L]}

LOOKING = 'look' in sys.argv
if __name__ == '__main__':
    from multiprocessing import Pool
    only = [a for a in sys.argv[1:] if a in PICTURES]; out = {}
    if os.path.exists(OUT) and only: out = json.loads(re.search(r'=(\{.*\})', open(OUT).read(), re.S)[1])
    with Pool(4) as pool: out.update(pool.imap_unordered(one, only or list(PICTURES), 1))
    out = {k: out[k] for k in PICTURES if k in out}
    open(OUT, 'w').write('/* The mirror pieces of every picture. Made by tools/mahal/pictures.py, do not edit by hand. */\nconst MOSAIC='+json.dumps(out, separators=(',', ':'))+';\n')
    print(round(os.path.getsize(OUT)/1024), 'KB')
