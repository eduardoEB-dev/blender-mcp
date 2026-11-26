# READ-ONLY: cutter (_TMP_CUT_EarL) self-crossings: location, whether inside / near the sealed head, fold size.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
K = bpy.data.objects['_TMP_CUT_EarL']; H = bpy.data.objects['_TMP_Head_V5_EarLSealed']
TH = BVHTree.FromPolygons([v.co for v in H.data.vertices], [tuple(p.vertices) for p in H.data.polygons])
def inside(T, p):
    v = 0
    for d in (Vector((0.31, 0.77, 0.56)).normalized(), Vector((-0.6, 0.2, -0.77)).normalized(), Vector((0.1, -0.9, 0.42)).normalized()):
        n = 0; o = p.copy()
        for k in range(400):
            h = T.ray_cast(o, d, 1000)
            if h[0] is None: break
            n += 1; o = h[0] + d * 2e-3
        v += n % 2
    return v >= 2
bm = bmesh.new(); bm.from_mesh(K.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.faces.ensure_lookup_table()
Tb = BVHTree.FromBMesh(bm); pts = []; fv = set()
for i, j in Tb.overlap(Tb):
    if i >= j: continue
    fi, fj = bm.faces[i], bm.faces[j]
    if set(fi.verts) & set(fj.verts): continue
    hit = None
    for fa, fb in ((fi, fj), (fj, fi)):
        tb = [v.co for v in fb.verts]; va = [v.co for v in fa.verts]
        for k in range(3):
            a, b = va[k], va[(k + 1) % 3]; dd = b - a; L = dd.length
            if L < 1e-9: continue
            q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / L, a, True)
            if q is not None and 1e-6 < (q - a).length < L - 1e-6 and min((q - t).length for t in tb) > 1e-5: hit = q; break
        if hit: break
    if hit: pts.append(hit.copy()); fv |= set(fi.verts) | set(fj.verts)
print('cutter crossings', len(pts))
cls = {'inside head': 0, 'within 0.5 of head surface': 0, 'outside head': 0}; where = {}
for p in pts:
    d = TH.find_nearest(p, 0.5)[3]
    c = 'within 0.5 of head surface' if d is not None else ('inside head' if inside(TH, p) else 'outside head'); cls[c] += 1
    where.setdefault(c, []).append(tuple(p))
print(cls)
for c, ps in where.items():
    P = np.array(ps); print('  %-28s bb %s %s' % (c, P.min(0).round(1), P.max(0).round(1)))
# fold size: crossing-face verts spread vs neighbours
fv = list(fv); E = [e.calc_length() for v in fv for e in v.link_edges]
print('verts in crossing faces %d; their edge length p50 %.3f; area of crossing faces p50 %.4f' % (len(fv), np.median(E), np.median([f.calc_area() for v in fv for f in v.link_faces])))
bm.free()
