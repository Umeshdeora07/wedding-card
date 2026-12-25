"""The glass cutter: cuts any flat shape into small mirror pieces, the way thikri craftsmen do.
Rows of pieces follow the outline of the shape, thin parts get smaller pieces, and every piece has 8 corners
(so one piece can turn into any other). Units: a picture is about 1000 wide, y points down."""
import numpy as np, shapely
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
rng = np.random.default_rng(21)

def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for q in getattr(g, 'geoms', []) for p in polys(q)]

def eight(p):
    """a polygon with exactly 8 corners, starting at the left and going round"""
    v = np.array(p.exterior.coords)[:-1]
    while len(v) > 8:
        a, b = np.roll(v, 1, 0), np.roll(v, -1, 0)
        area = np.abs((a[:, 0]-v[:, 0])*(b[:, 1]-v[:, 1])-(b[:, 0]-v[:, 0])*(a[:, 1]-v[:, 1]))
        v = np.delete(v, area.argmin(), 0)
    while len(v) < 8:
        b = np.roll(v, -1, 0); k = np.hypot(*(b-v).T).argmax(); v = np.insert(v, k+1, (v[k]+b[k])/2, 0)
    if Polygon(v).exterior.is_ccw: v = v[::-1]
    c = np.array(p.centroid.coords[0]); w = v-c
    return c, np.roll(w, -np.arctan2(w[:, 1], w[:, 0]).argmin(), 0)

def cells(region, seeds, gap):
    """each seed gets the part of the region nearest to it"""
    out = []; seeds = np.asarray(seeds)
    if not len(seeds): return out
    if len(seeds) == 1: parts = [box(*region.buffer(9).bounds)]
    else:
        far = np.array(region.bounds); m = max(far[2]-far[0], far[3]-far[1])*3+9; cx, cy = (far[0]+far[2])/2, (far[1]+far[3])/2
        from scipy.spatial import Voronoi
        vo = Voronoi(np.vstack([seeds, [[cx-m, cy], [cx+m, cy], [cx, cy-m], [cx, cy+m]]]))
        parts = [Polygon(vo.vertices[vo.regions[vo.point_region[i]]]) if -1 not in vo.regions[vo.point_region[i]] else None for i in range(len(seeds))]
    for s, c in zip(seeds, parts):
        if c is None: continue
        for q in polys(c.intersection(region)):
            q = max(polys(q.buffer(-gap/2, join_style='mitre')), key=lambda a: a.area, default=None)
            if q is not None and q.area > gap*gap*1.4: out.append(q)
    return out

def along(line, step, phase=0.):
    n = max(3 if line.is_ring else 1, round(line.length/step)); d = line.length/n
    return [line.interpolate((i+(phase if line.is_ring else .5))*d).coords[0] for i in range(n)]

def rings(g):
    return [LineString(r.coords) for p in polys(g) for r in [p.exterior, *p.interiors]]

def merge(s, d):
    """two seeds that are too close become one, so a narrow stroke gets one neat row"""
    from scipy.spatial import cKDTree
    while len(s) > 1:
        pairs = cKDTree(s).query_pairs(d, output_type='ndarray')
        if not len(pairs): break
        pairs = pairs[np.hypot(*(s[pairs[:, 0]]-s[pairs[:, 1]]).T).argsort()]; used, new = set(), []
        for a, b in pairs:
            if a not in used and b not in used: used |= {a, b}; new.append((s[a]+s[b])/2)
        s = np.vstack([np.delete(s, list(used), 0), new])
    return s

def rows(region, size, ratio=1.15, gap=1.6, least=.34, wob=.06):
    """seeds in rows that follow the outline; what is too thin for a row gets smaller pieces"""
    out = []
    for part in polys(region):
        part = part.buffer(0)
        solid = part.buffer(-size*.46).buffer(size*.52).intersection(part)   # wide enough for this size
        thin = [t for t in polys(part.difference(solid)) if t.area > (size*least)**2*.7]
        if thin and size*.62 > 4.2: 
            keep = unary_union(thin); solid = part.difference(keep)
            for t in thin: out += rows(t, size*.62, ratio, gap, least, wob)
        elif thin: solid = part
        for q in polys(solid):
            seeds, k = [], 0
            while True:
                inner = q.buffer(-(k+.5)*size, join_style='round')
                rs = rings(inner)
                if not rs: break
                for r in rs:
                    if r.length > size*1.2: seeds += along(r, size*ratio, (k % 2)*.5)
                    else: seeds.append(Polygon(r.coords).centroid.coords[0] if len(r.coords) > 3 else r.coords[0])
                left = q.buffer(-(k+1)*size)
                k += 1
                if left.is_empty: break
            if not seeds:
                r = q.minimum_rotated_rectangle; e = np.array(r.exterior.coords) if r.geom_type == 'Polygon' else None
                if e is None: continue
                a, b = e[1]-e[0], e[2]-e[1]
                if np.hypot(*a) < np.hypot(*b): a, b = b, a
                c = np.array(q.centroid.coords[0]); n = max(1, round(np.hypot(*a)/(size*ratio)))
                seeds = [c+a*((i+.5)/n-.5) for i in range(n)]
            seeds = merge(np.array(seeds), size*.62)
            seeds = seeds+rng.normal(0, size*wob, (len(seeds), 2))
            out += cells(q, seeds, gap)
    return out

# ---- letters
def word(font, text, spread=0):
    """the outline of a word as one shape, 1000 units to the em, baseline at y=0"""
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    import uharfbuzz as hb
    f = TTFont(font); gs = f.getGlyphSet(); k = 1000/f['head'].unitsPerEm; names = f.getGlyphOrder()
    ft = hb.Font(hb.Face(hb.Blob.from_file_path(font))); buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties(); hb.shape(ft, buf)
    x, out = 0, []
    for i, p in zip(buf.glyph_infos, buf.glyph_positions):
        pen = DecomposingRecordingPen(gs); gs[names[i.codepoint]].draw(pen); loops, cur = [], []
        def q(p0, p1, p2, n=10): return [((1-t)**2*np.array(p0)+2*t*(1-t)*np.array(p1)+t*t*np.array(p2)) for t in np.linspace(0, 1, n+1)[1:]]
        def c3(p0, p1, p2, p3, n=12): return [((1-t)**3*np.array(p0)+3*t*(1-t)**2*np.array(p1)+3*t*t*(1-t)*np.array(p2)+t**3*np.array(p3)) for t in np.linspace(0, 1, n+1)[1:]]
        for op, a in pen.value:
            if op == 'moveTo': cur = [np.array(a[0], float)]
            elif op == 'lineTo': cur.append(np.array(a[0], float))
            elif op == 'curveTo': cur += c3(cur[-1], *a)
            elif op == 'qCurveTo':
                pts = list(a)
                if pts[-1] is None:                                    # a loop with no corner of its own
                    pts = pts[:-1]; first = (np.array(pts[-1])+np.array(pts[0]))/2; cur = [first]; pts.append(first)
                for j in range(len(pts)-1):
                    e = pts[j+1] if j == len(pts)-2 else (np.array(pts[j])+np.array(pts[j+1]))/2
                    cur += q(cur[-1], pts[j], e)
            elif op in ('closePath', 'endPath') and len(cur) > 2: loops.append(np.array(cur))
        g = Polygon()
        for l in sorted((Polygon(l).buffer(0) for l in loops), key=lambda a: -a.area): g = g.symmetric_difference(l)
        out.append(affinity.affine_transform(g, [k, 0, 0, -k, (x+p.x_offset)*k, -p.y_offset*k])); x += p.x_advance+spread/k
    return unary_union(out)

def fit(g, w, cx=0, cy=0, h=None):
    """scale a shape to a width (or height) and put its middle at cx, cy"""
    a, b, c, d = g.bounds; s = w/(c-a) if w else h/(d-b)
    if w and h: s = min(w/(c-a), h/(d-b))
    return affinity.affine_transform(g, [s, 0, 0, s, cx-s*(a+c)/2, cy-s*(b+d)/2])

def show(pieces, path, size=1000, bg='#3a0714', scale=1., lines=()):
    """a quick look at the pieces"""
    from PIL import Image, ImageDraw
    S = 2; im = Image.new('RGB', (int(size*scale*S),)*2, bg); d = ImageDraw.Draw(im)
    for w, q in lines: d.line([tuple(((v*scale+size*scale/2)*S)) for v in q], fill=(214, 156, 72), width=max(1, round(w*2*scale*S)))
    for p, col in pieces:
        c, w = eight(p); j = rng.uniform(.8, 1.12); rgb = tuple(int(min(255, x*j)) for x in col)
        d.polygon([tuple(((c+q)*scale+size*scale/2)*S) for q in w], fill=rgb)
    im.resize((int(size*scale),)*2, Image.LANCZOS).save(path)
