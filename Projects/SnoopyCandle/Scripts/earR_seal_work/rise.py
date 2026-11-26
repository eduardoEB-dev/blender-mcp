import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
H = bpy.data.objects['_TMP_Head_V5_EarRSealed']; Sx = bpy.data.objects['_TMP_Head_V5_EarLSealed']
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
BE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons]); cy = np.mean([(M @ v.co).y for v in E.data.vertices])
BS = BVHTree.FromPolygons([v.co for v in Sx.data.vertices], [tuple(p.vertices) for p in Sx.data.polygons])
ks = KDTree(len(Sx.data.vertices))
for v in Sx.data.vertices: ks.insert(v.co, v.index)
ks.balance()
bm = bmesh.new(); bm.from_mesh(H.data); bm.normal_update(); rows = []
for v in bm.verts:
    if not (v.co.y > cy and 212 < v.co.z < 259.6) or ks.find(v.co)[2] < 1e-7: continue
    co, n, i, d = BE.find_nearest(v.co, 40.0); de = (v.co - co).dot(n)
    if de < 0.15: continue
    if any(BE.ray_cast(f.calc_center_median() + f.normal * 0.01, f.normal, 25.0)[0] is not None for f in v.link_faces): continue
    c2 = BS.find_nearest(v.co, 10.0)
    if c2[0] is not None: rows.append((de, (v.co - c2[0]).dot(c2[1])))
R = np.array(rows)
print('surviving-visible back new verts: rise vs distance outside ear')
for a, b in ((0.15, 0.5), (0.5, 1), (1, 2), (2, 3), (3, 5), (5, 8), (8, 14)):
    k = (R[:, 0] >= a) & (R[:, 0] < b)
    if k.any(): print('  %4.2f-%4.1f mm: n %4d rise p50 %.2f p95 %.2f max %.2f' % (a, b, k.sum(), np.median(R[k, 1]), np.percentile(R[k, 1], 95), R[k, 1].max()))
bm.free()
