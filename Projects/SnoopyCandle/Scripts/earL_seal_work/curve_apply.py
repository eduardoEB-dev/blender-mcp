# Live Blender on _TMP_Head_V5_EarLSealed (object mode): apply approved fair lip curve + rebuild fans on both sides.
# 1) curve path verts -> curve_new.npy targets, movement capped: middle (414.5<=x<418.5) 0.09, steep right (x>=418.5) 0.38; low-left and
#    flat-top run unchanged (they were fixed in the fit).
# 2) band = faces within BAND of the curve (both sides), excluding seat-plane faces, flat-top faces (all verts z>=ZT), eye (<1.5 mm).
#    split band-interior edges > LMAX, beautify (curve + band-boundary edges locked), relax free verts (harmonic + bilaplacian flow),
#    beautify again. Fixed: curve verts, band boundary, plane verts. Pre-step copy kept in memory (_precurve). NEVER saves.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; ZT = 264.97; BAND = float(globals().get('BAND', 1.5)); LMAX = float(globals().get('LMAX', 0.45))
path_oids = pickle.load(open(SD + 'curve_path.pkl', 'rb')); Pn = np.load(SD + 'curve_new.npy')
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']
bk = bpy.data.meshes.get('_TMP_Head_V5_EarLSealed_precurve')
if bk is None: bk = D.data.copy(); bk.name = '_TMP_Head_V5_EarLSealed_precurve'
bm = bmesh.new(); bm.from_mesh(bk); L = bm.verts.layers.int['oid']
def T(n):
    o = bpy.data.objects[n]; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TEy = [T('_TMP_V5_EyeL_SmoothJoin'), T('V5_EyeL_dome')]
# map path oids -> verts (pick the one nearest the recorded current-curve point)
P0 = np.array([tuple(v.co) for v in bpy.data.objects['_TMP_EarL_CurveNow'].data.vertices])
cand = {}
for v in bm.verts:
    if v[L] in set(path_oids): cand.setdefault(v[L], []).append(v)
curve = []
for o, p0 in zip(path_oids, P0):
    vs = cand.get(o, []); v = min(vs, key=lambda x: (x.co - Vector(tuple(p0))).length) if vs else None
    if v is None or (v.co - Vector(tuple(p0))).length > 1e-4: raise RuntimeError('curve vertex mapping failed for oid %d' % o)
    curve.append(v)
mv = []
for v, p0, pn in zip(curve, P0, Pn):
    d = Vector(tuple(pn - p0)); cap = 0.38 if p0[0] >= 418.5 else (0.09 if p0[0] >= 414.5 else 0.0)
    if d.length > cap: d = d * (cap / max(d.length, 1e-12))
    v.co = Vector(tuple(p0)) + d; mv.append(d.length)
print('curve verts %d moved: middle max %.3f, steep right max %.3f, low-left/flat-top max %.3f' % (len(curve), max([m for m, p in zip(mv, P0) if 414.5 <= p[0] < 418.5] or [0]), max([m for m, p in zip(mv, P0) if p[0] >= 418.5 and p[2] <= 264.7] or [0]), max([m for m, p in zip(mv, P0) if p[0] < 414.5 or p[2] > 264.7] or [0])))
cset = set(curve); cedges = set(e for v in curve for e in v.link_edges if e.other_vert(v) in cset)
TC = BVHTree.FromPolygons([v.co for v in curve] + [v.co for v in curve], [(i, i + 1, len(curve) + i) for i in range(len(curve) - 1)])
def near_curve(p, r): return TC.find_nearest(p, r)[0] is not None
def excluded(f):
    if all(abs(v.co.z - ZP) < 1e-4 for v in f.verts): return True
    if all(v.co.z >= ZT for v in f.verts): return True
    return any(t.find_nearest(f.calc_center_median(), 1.5)[0] is not None for t in TEy)
def band_faces(): return set(f for f in bm.faces if near_curve(f.calc_center_median(), BAND) and not excluded(f))
BF = band_faces()
def bnd_edges(BF): return set(e for f in BF for e in f.edges if sum(1 for g in e.link_faces if g in BF) == 1)
BE = bnd_edges(BF); lock = cedges | BE
print('band faces %d (BAND %.1f mm); hubs (valence>12) in band before: %d' % (len(BF), BAND, sum(1 for v in set(x for f in BF for x in f.verts) if len(v.link_edges) > 12)))
# fan re-fill: each hub (valence>12) in band; sides split at curve edges (and sharp > 20 deg edges); hub kept if on curve, removed otherwise.
from mathutils.geometry import delaunay_2d_cdt
def sharp(e): return len(e.link_faces) == 2 and math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) > 20
def refill_side(h, g, keep_hub):
    cnt = {}
    be = [e for f in g for e in f.edges if sum(1 for x in e.link_faces if x in g) == 1]
    adj = {}
    for e in be:
        a_, b_ = e.verts; adj.setdefault(a_, []).append(b_); adj.setdefault(b_, []).append(a_)
    if any(len(n) != 2 for n in adj.values()): return 'loop not simple'
    start = h if (keep_hub and h in adj) else next(iter(adj))
    if keep_hub and h not in adj: return 'hub interior'
    loop = [start]; prev = None
    while True:
        nx = [w for w in adj[loop[-1]] if w is not prev]
        if nx[0] is start: break
        prev = loop[-1]; loop.append(nx[0])
        if len(loop) > len(adj): return 'loop order'
    if len(loop) != len(adj): return 'loop order'
    P = np.array([tuple(x.co) for x in loop]); c = P.mean(0); _, _, Wt = np.linalg.svd(P - c); n = Wt[2]
    nref = sum((f.normal for f in g), Vector()).normalized()
    if n @ np.array(tuple(nref)) < 0: n = -n
    e1 = Wt[0]; e2 = np.cross(n, e1); uv = np.array([((p - c) @ e1, (p - c) @ e2) for p in P])
    inside_v = set(x for f in g for x in f.verts) - set(loop)
    ring = set(loop) | set(w for x in loop for e in x.link_edges for w in [e.other_vert(x)] if w not in inside_v)
    Q = np.array([tuple(x.co) for x in ring]) - c; xq, yq, zq = Q @ e1, Q @ e2, Q @ n
    cf, *_ = np.linalg.lstsq(np.c_[np.ones_like(xq), xq, yq, xq * xq, xq * yq, yq * yq], zq, rcond=None)
    a_ = uv; b_ = np.roll(uv, -1, 0); ab = b_ - a_; l2 = np.maximum((ab ** 2).sum(1), 1e-12); rs = np.median(np.sqrt(l2))
    def segd(p):
        t = np.clip(((p - a_) * ab).sum(1) / l2, 0, 1); return np.linalg.norm(p - (a_ + t[:, None] * ab), axis=1).min()
    def inside(p):
        x, y = p; ins = False; j = len(uv) - 1
        for i in range(len(uv)):
            if (uv[i, 1] > y) != (uv[j, 1] > y) and x < (uv[j, 0] - uv[i, 0]) * (y - uv[i, 1]) / (uv[j, 1] - uv[i, 1] + 1e-15) + uv[i, 0]: ins = not ins
            j = i
        return ins
    g0 = max(0.03, rs * 0.5); spf = lambda d: min(rs + 0.45 * d, 0.3); cand = []
    for i, y in enumerate(np.arange(uv[:, 1].min(), uv[:, 1].max(), g0 * 0.866)):
        for x in np.arange(uv[:, 0].min() + (i % 2) * g0 / 2, uv[:, 0].max(), g0):
            if inside((x, y)):
                d = segd(np.array((x, y)))
                if d > 0.7 * spf(d): cand.append(((x, y), d))
    cand.sort(key=lambda t: t[1]); ip = []
    for p, d in cand:
        s_ = spf(d) * 0.95
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= s_ * s_ for q in ip): ip.append(p)
    out = delaunay_2d_cdt([Vector(p) for p in uv] + [Vector(p) for p in ip], [(i, (i + 1) % len(uv)) for i in range(len(uv))], [list(range(len(uv)))], 1, 1e-7)
    ov, of, ovo = out[0], out[2], out[3]
    if len(ov) != len(uv) + len(ip): return 'CDT added verts'
    idx = {}
    for k, p in enumerate(ov):
        src = ovo[k][0] if ovo[k] else None
        idx[k] = src if (src is not None and src < len(uv)) else None
    # chord check: triangle edge between two loop verts not consecutive in the loop that already exists outside g
    nL = len(loop)
    for tri in of:
        for i in range(3):
            a1, b1 = idx[tri[i]], idx[tri[(i + 1) % 3]]
            if a1 is None or b1 is None: continue
            if (a1 - b1) % nL in (1, nL - 1): continue
            ex = bm.edges.get((loop[a1], loop[b1]))
            if ex is not None: return 'chord conflict'
    vm = {}; nn = []
    for k, p in enumerate(ov):
        if idx[k] is not None: vm[k] = loop[idx[k]]
        else:
            z = cf @ np.array([1, p.x, p.y, p.x * p.x, p.x * p.y, p.y * p.y]); nv = bm.verts.new(Vector(tuple(c + p.x * e1 + p.y * e2 + z * n))); nv[L] = -5; vm[k] = nv; nn.append(nv)
    bmesh.ops.delete(bm, geom=list(g), context='FACES_ONLY')
    if not keep_hub and h.is_valid and not h.link_faces: bm.verts.remove(h)
    for tri in of:
        nf = bm.faces.new([vm[k] for k in tri]); nf.normal_update()
        if nf.normal.dot(nref) < 0: nf.normal_flip()
    newverts.extend(nn); return 'ok %d->%d' % (len(g), len(of))
newverts = []; rep = []
BV = set(x for f in BF for x in f.verts)
for h in sorted([v for v in BV if len(v.link_edges) > 12], key=lambda v: -len(v.link_edges)):
    if not h.is_valid: continue
    fan = list(h.link_faces)
    if any(excluded(f) for f in fan): rep.append((tuple(round(c, 2) for c in h.co), 'fan touches seat plane/top/eye')); continue
    on_curve = h in cset
    groups = []; left = set(fan)
    while left:
        f0 = left.pop(); gg = {f0}; st = [f0]
        while st:
            f = st.pop()
            for e in f.edges:
                if h not in e.verts or e in cedges or sharp(e): continue
                for f2 in e.link_faces:
                    if f2 in left: left.discard(f2); gg.add(f2); st.append(f2)
        groups.append(gg)
    keep = on_curve or len(groups) > 1
    for gg in groups:
        if len(gg) < 4: continue
        rep.append((tuple(round(c, 2) for c in h.co), 'curve hub' if on_curve else 'hub', refill_side(h, gg, keep)))
for r in rep: print('  ', r)
# relax: new verts + free band verts
BF = band_faces(); BE = bnd_edges(BF); bv = set(v for e in BE for v in e.verts)
free = [v for v in set(x for f in BF for x in f.verts) if v not in cset and v not in bv and abs(v.co.z - ZP) > 1e-4 and v.co.z < ZT and len(v.link_edges) <= 12]
for it in range(300):
    for v in free:
        nb = [e.other_vert(v).co for e in v.link_edges]; v.co = sum(nb, Vector()) / len(nb)
lap = lambda v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) - v.co
for it in range(150):
    Lv = {v: lap(v) for v in set(free) | set(w for v in free for e in v.link_edges for w in [e.other_vert(v)])}
    upd = {v: v.co - 0.08 * (sum((Lv[e.other_vert(v)] for e in v.link_edges), Vector()) / len(v.link_edges) - Lv[v]) for v in free}
    for v, p in upd.items(): v.co = p
BF = band_faces()
print('band faces after %d; hubs (valence>12) in band after: %d %s' % (len(BF), sum(1 for v in set(x for f in BF for x in f.verts) if len(v.link_edges) > 12), [(len(v.link_edges), tuple(round(c, 2) for c in v.co)) for v in set(x for f in BF for x in f.verts) if len(v.link_edges) > 12][:5]))
print('MESH nonmanifold %d open %d winding %d' % (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)))
pickle.dump(dict(curve_pts=[tuple(v.co) for v in curve if v.is_valid]), open(SD + 'curve_applied.pkl', 'wb'))
me = bpy.data.meshes.new('_TMP_c'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
old = D.data; D.data = me; me.name = '_TMP_Head_V5_EarLSealed'
if old is not bk and old.users == 0: bpy.data.meshes.remove(old)
