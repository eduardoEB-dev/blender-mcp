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
rep = []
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
