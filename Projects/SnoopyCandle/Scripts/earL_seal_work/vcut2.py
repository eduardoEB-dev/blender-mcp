# READ-ONLY: cutter v4 spot checks: (a) clearance at each original socket wall face location (orig gap vs cutter gap), (b) where deviation
# from exact ear cutter is large, (c) self-crossing locations.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
N0 = Vector((0.9117, 0.3618, -0.1949)).normalized()
C4 = bpy.data.objects[globals().get('CUT', '_TMP_CUT_EarL_v4')]; K = bpy.data.objects['_TMP_CUT_EarL']; O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; H = bpy.data.objects['_TMP_Head_V5_EarLSealed']
E = bpy.data.objects['V5_PlushEarL']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
TE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
TK = BVHTree.FromPolygons([K.matrix_world @ v.co for v in K.data.vertices], [tuple(p.vertices) for p in K.data.polygons])
T4 = BVHTree.FromPolygons([C4.matrix_world @ v.co for v in C4.data.vertices], [tuple(p.vertices) for p in C4.data.polygons])
TH = BVHTree.FromPolygons([v.co for v in H.data.vertices], [tuple(p.vertices) for p in H.data.polygons])
sock = np.load(SD + 's0.npz')['sock']
rows = []
for p in O.data.polygons:
    if not sock[p.index] or p.normal.dot(N0) < -0.995: continue
    c = O.matrix_world @ p.center; h = TE.find_nearest(c, 1.0)
    if h[0] is None: continue
    g0 = (c - h[0]).dot(h[1]); q = T4.find_nearest(c, 1.0)
    if q[0] is None: continue
    he = TE.find_nearest(q[0], 1.0)
    if he[0] is None: continue
    rows.append((c.z, g0, (q[0] - he[0]).dot(he[1]), c.y))
R = np.array(rows)
for lab, k in [('orig gap > 0.10', R[:, 1] > 0.10), ('orig gap < 0.05', R[:, 1] < 0.05)]:
    d = R[k, 2] - R[k, 1]
    print('WALL spots %-16s n %4d: orig gap p50 %.3f | cutter gap p5 %.3f p50 %.3f p95 %.3f | diff p50 %.3f p95 |%.3f|' % (lab, k.sum(), np.median(R[k, 1]), np.percentile(R[k, 2], 5), np.median(R[k, 2]), np.percentile(R[k, 2], 95), np.median(d), np.percentile(np.abs(d), 95)))
for z0 in range(225, 262, 8):
    k = (R[:, 0] >= z0) & (R[:, 0] < z0 + 8) & (R[:, 1] > 0.10)
    if k.sum(): print('   z%3d orig>0.1 n%3d orig p50 %.3f cutter p50 %.3f' % (z0, k.sum(), np.median(R[k, 1]), np.median(R[k, 2])))
bm = bmesh.new(); bm.from_mesh(C4.data); bm.faces.ensure_lookup_table()
big = []
for f in bm.faces:
    c = C4.matrix_world @ f.calc_center_median()
    if c.z > 259.5 or TH.find_nearest(c, 0.5)[0] is None and not False: pass
    h = TK.find_nearest(c, 3.0)
    if h[0] is not None and abs((c - h[0]).dot(h[1])) > 0.3: big.append((round(abs((c - h[0]).dot(h[1])), 3), tuple(round(x, 2) for x in c)))
big.sort(reverse=True); print('DEVIATION >0.3 mm from exact ear cutter: %d faces; top' % len(big), big[:6])
if big:
    P = np.array([b[1] for b in big]); print('   bb', P.min(0), P.max(0))
Tb = BVHTree.FromBMesh(bm); xs = []
for i, j in Tb.overlap(Tb):
    if i >= j: continue
    fi, fj = bm.faces[i], bm.faces[j]
    if set(fi.verts) & set(fj.verts): continue
    for fa, fb in ((fi, fj), (fj, fi)):
        tb = [v.co for v in fb.verts]; va = [v.co for v in fa.verts]; hit = False
        for k in range(3):
            a, b = va[k], va[(k + 1) % 3]; dd = b - a; L = dd.length
            if L < 1e-9: continue
            q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / L, a, True)
            if q is not None and 1e-6 < (q - a).length < L - 1e-6 and min((q - t).length for t in tb) > 1e-5: hit = True; break
        if hit: xs.append((tuple(round(x, 2) for x in fi.calc_center_median()), round(fi.calc_area(), 5), round(fj.calc_area(), 5))); break
print('SELF-CROSSINGS %d:' % len(xs), xs[:11])
bm.free()
