# READ-ONLY: map the right-ear seal's top boundary. Sealed faces = KEPT (all verts on _TMP_Head_V5_EarLSealed verts) or NEW (fill).
# Which faces does the cutter actually intersect; long kept faces; seal boundary loop; R1G new crossings vs these. Exports npz for offline plots.
import bpy, bmesh, numpy as np, pickle
from collections import Counter, defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
OUT = r'C:/Users/eduar/AppData/Local/Temp/claude/fdef9b944d65156b/195a5ec1-86e8-48aa-ae3b-fa86abba1486/scratchpad/r/'
lo = Vector((495, -50, 165)); hi = Vector((565, 45, 275))
def inb(c): return all(lo[i] <= c[i] <= hi[i] for i in range(3))
S = bpy.data.objects['_TMP_Head_V5_EarRSealed'].data; O = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data
ko = KDTree(len(O.vertices))
for v in O.vertices: ko.insert(v.co, v.index)
ko.balance()
onO = np.array([ko.find(v.co)[2] < 1e-5 for v in S.vertices])
bm = bmesh.new(); bm.from_mesh(S); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table(); bm.normal_update()
F = [f for f in bm.faces if inb(f.calc_center_median())]
kept = {f.index: all(onO[v.index] for v in f.verts) for f in F}
# cutter overlap
K = bpy.data.objects['_TMP_CUT_EarR_v1'].data; BK = BVHTree.FromPolygons([v.co for v in K.vertices], [tuple(p.vertices) for p in K.polygons])
loc = [f.index for f in F]; BL = BVHTree.FromPolygons([v.co for v in bm.verts], [[v.index for v in bm.faces[i].verts] for i in loc])
hit = set(loc[a] for a, b in BL.overlap(BK))
def info(f):
    zs = [v.co.z for v in f.verts]; L = [e.calc_length() for e in f.edges]
    return dict(i=f.index, c=tuple(round(x, 2) for x in f.calc_center_median()), zmin=round(min(zs), 3), zmax=round(max(zs), 3), maxe=round(max(L), 2), mine=round(min(L), 3), area=round(f.calc_area(), 3), n=tuple(round(x, 2) for x in f.normal))
hk = [bm.faces[i] for i in hit if kept[i]]; hn = [bm.faces[i] for i in hit if not kept[i]]
print('box faces %d (kept %d new %d) | cutter-hit faces: kept %d, new %d' % (len(F), sum(kept.values()), len(F) - sum(kept.values()), len(hk), len(hn)))
print('cutter-hit KEPT faces by zmax: ' + str(Counter('<=259.62' if f.calc_center_median().z < 0 else ('zmax<=259.63' if max(v.co.z for v in f.verts) <= 259.63 else ('zmax<=260.62' if max(v.co.z for v in f.verts) <= 260.62 else 'zmax>260.62')) for f in hk)))
hk.sort(key=lambda f: -max(e.calc_length() for e in f.edges))
for f in hk[:14]: print('  KEPT hit', info(f))
asp = lambda f: max(e.calc_length() for e in f.edges) ** 2 / max(f.calc_area(), 1e-9)
hn_top = [f for f in hn if f.calc_center_median().z > 255]
print('cutter-hit NEW faces z>255: %d | max edge p50 %.2f max %.2f | aspect(L^2/A) p50 %.1f p95 %.1f max %.1f' % (len(hn_top), np.median([max(e.calc_length() for e in f.edges) for f in hn_top]), max(max(e.calc_length() for e in f.edges) for f in hn_top), *np.percentile([asp(f) for f in hn_top], [50, 95, 100])))
# seal boundary (kept|new edges)
bedges = []
for f in F:
    if kept[f.index]: continue
    for e in f.edges:
        o = [g for g in e.link_faces if g is not f]
        if o and o[0].index in kept and kept[o[0].index]: bedges.append(e)
bz = np.array([[(e.verts[0].co + e.verts[1].co).x / 2, (e.verts[0].co + e.verts[1].co).y / 2, (e.verts[0].co + e.verts[1].co).z / 2, e.calc_length()] for e in bedges])
print('seal boundary edges %d | z>259: %d, of which length>5 mm: %d | longest top-boundary edges:' % (len(bz), (bz[:, 2] > 259).sum(), ((bz[:, 2] > 259) & (bz[:, 3] > 5)).sum()))
for r in bz[np.argsort(-bz[:, 3])][:6]: print('   mid (%.2f, %.2f, %.2f) len %.2f' % tuple(r))
# R1G new crossings -> nearest sealed face class
X = pickle.load(open(SD + 'crossR.pkl', 'rb'))['newx']; BS = BVHTree.FromBMesh(bm)
cc = Counter(); near_long = Counter()
for p in X:
    co, n, i, d = BS.find_nearest(Vector(p), 5.0)
    if i is None: cc['none'] += 1; continue
    f = bm.faces[i]; cc[('kept' if onO[[v.index for v in f.verts]].all() else 'new') + (' z>259.6' if p[2] > 259.6 else ' z<=259.6')] += 1
    if any((Vector(p) - h.calc_center_median()).length < max(e.calc_length() for e in h.edges) for h in hk[:3]): near_long['near 3 longest kept hit faces'] += 1
print('R1G NEW crossings %d -> nearest sealed face class %s | %s' % (len(X), dict(cc), dict(near_long)))
# exports
V = np.array([v.co[:] for v in bm.verts]); T = [[v.index for v in f.verts] for f in F]
np.savez_compressed(OUT + 'band.npz', V=V, T=np.array([t for t in T if len(t) == 3]), kept=np.array([kept[f.index] for f in F if len(f.verts) == 3]),
                    hit=np.array([f.index in hit for f in F if len(f.verts) == 3]), fidx=np.array([f.index for f in F if len(f.verts) == 3]), bz=bz, X=np.array(X))
print('non-tri faces in box', sum(1 for t in T if len(t) != 3))
bm.free()
