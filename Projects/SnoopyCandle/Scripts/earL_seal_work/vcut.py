# READ-ONLY: verify cutter v4 - self-crossings, deviation from exact seated-ear cutter (+ intended offset), wall clearance by z band vs original
# socket, seat level / glue baseline, locating top untouched (cutter cropped below hat seat +1 mm).
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
N0 = Vector((0.9117, 0.3618, -0.1949)).normalized(); ZP = 259.62
C4 = bpy.data.objects['_TMP_CUT_EarL_v4']; K = bpy.data.objects['_TMP_CUT_EarL']; O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; H = bpy.data.objects['_TMP_Head_V5_EarLSealed']
E = bpy.data.objects['V5_PlushEarL']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
TE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
TK = BVHTree.FromPolygons([K.matrix_world @ v.co for v in K.data.vertices], [tuple(p.vertices) for p in K.data.polygons])
TH = BVHTree.FromPolygons([v.co for v in H.data.vertices], [tuple(p.vertices) for p in H.data.polygons])
bm = bmesh.new(); bm.from_mesh(C4.data); bm.faces.ensure_lookup_table()
Tb = BVHTree.FromBMesh(bm); n = 0; cand = 0
for i, j in Tb.overlap(Tb):
    if i >= j: continue
    fi, fj = bm.faces[i], bm.faces[j]
    if set(fi.verts) & set(fj.verts): continue
    cand += 1; hit = False
    for fa, fb in ((fi, fj), (fj, fi)):
        tb = [v.co for v in fb.verts]; va = [v.co for v in fa.verts]
        for k in range(3):
            a, b = va[k], va[(k + 1) % 3]; dd = b - a; L = dd.length
            if L < 1e-9: continue
            q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / L, a, True)
            if q is not None and 1e-6 < (q - a).length < L - 1e-6 and min((q - t).length for t in tb) > 1e-5: hit = True; break
        if hit: break
    n += hit
nc = 0; seen = set()
for v in bm.verts:
    if v in seen: continue
    nc += 1; st = [v]; seen.add(v)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
print('CUTTER v4 faces %d shells %d nonmanifold %d open %d winding %d | self-crossings %d (of %d non-adjacent overlap candidates)' % (len(bm.faces), nc, sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), n, cand))
# relevant part: v4 surface inside / near the sealed head (that becomes pocket wall)
rel = [f for f in bm.faces if TH.find_nearest(f.calc_center_median(), 0.5)[0] is not None or f.calc_center_median().z < 259.5]
# signed distance v4 surface -> seated ear surface (clearance), by z band, compared to original socket walls
sock = np.load(SD + 's0.npz')['sock']
def band_stats(pts_gaps):
    A = np.array(pts_gaps); out = {}
    for z0 in range(185, 262, 8):
        k = (A[:, 0] >= z0) & (A[:, 0] < z0 + 8)
        if k.sum() > 5: out[z0] = (int(k.sum()), np.percentile(A[k, 1], 5), np.median(A[k, 1]), np.percentile(A[k, 1], 95))
    return out
cg = []
for f in rel:
    if f.normal.dot(N0) > 0.995: continue
    c = f.calc_center_median(); h = TE.find_nearest(c, 1.0)
    if h[0] is None: continue
    cg.append((c.z, (c - h[0]).dot(h[1])))
og = []
for p in O.data.polygons:
    if not sock[p.index] or p.normal.dot(N0) < -0.995: continue
    c = O.matrix_world @ p.center; h = TE.find_nearest(c, 1.0)
    if h[0] is not None: og.append((c.z, (c - h[0]).dot(h[1])))
bo, bc = band_stats(og), band_stats(cg)
print('WALL clearance to seated ear by z band (p5 / median / p95):')
for z0 in sorted(set(bo) | set(bc)):
    a = bo.get(z0); b = bc.get(z0)
    print('   z%3d  original socket %s | cutter v4 %s' % (z0, ('n%4d %.3f/%.3f/%.3f' % a) if a else '-', ('n%5d %.3f/%.3f/%.3f' % b) if b else '-'))
# deviation of v4 from exact ear cutter where no offset intended (original gap ~0)
dv = []
for f in rel:
    c = f.calc_center_median(); h = TK.find_nearest(c, 2.0)
    if h[0] is not None: dv.append((c.z, (c - h[0]).dot(h[1])))
D_ = np.array(dv); lo = D_[:, 0] < 225
print('DEVIATION v4 vs exact ear cutter (+out): z<225 (no offset intended) p5 %.3f p50 %.3f p95 %.3f |max| %.3f; z>=233 p50 %.3f p95 %.3f' % (np.percentile(D_[lo, 1], 5), np.median(D_[lo, 1]), np.percentile(D_[lo, 1], 95), np.abs(D_[lo, 1]).max(), np.median(D_[D_[:, 0] >= 233, 1]), np.percentile(D_[D_[:, 0] >= 233, 1], 95)))
lv = {}
for f in bm.faces:
    if f.normal.dot(N0) > 0.995: h = round(f.calc_center_median().dot(N0), 4); lv[h] = lv.get(h, 0) + f.calc_area()
print('SEAT: cutter +N faces', {k: round(v, 1) for k, v in lv.items() if v > 1}, '-> glue face A h=322.220 -> separation %.3f mm; pad top B h=322.369 flush' % (max(lv) - 322.220))
print('LOCATING TOP: cutter max z %.2f (cropped at hat seat +1 mm) -> ear top z265.95 / hat pocket untouched' % max(v.co.z for v in bm.verts))
bm.free()
