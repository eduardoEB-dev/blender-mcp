# READ-ONLY: where cutter v5 deviates > 0.3 mm from the exact ear cutter (excluding crop cap), and whether inside sealed head
import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
C = bpy.data.objects['_TMP_CUT_EarL_v5']; K = bpy.data.objects['_TMP_CUT_EarL']; H = bpy.data.objects['_TMP_Head_V5_EarLSealed']
TK = BVHTree.FromPolygons([K.matrix_world @ v.co for v in K.data.vertices], [tuple(p.vertices) for p in K.data.polygons])
TH = BVHTree.FromPolygons([v.co for v in H.data.vertices], [tuple(p.vertices) for p in H.data.polygons])
rows = []
for p in C.data.polygons:
    c = p.center
    if c.x < 383.01: continue
    h = TK.find_nearest(c, 3.5)
    if h[0] is not None and abs((c - h[0]).dot(h[1])) > 0.3:
        dh = TH.find_nearest(c, 50)[3]; rows.append((abs((c - h[0]).dot(h[1])), c.x, c.y, c.z, dh, p.area))
R = np.array(rows); print('faces >0.3 mm off: %d, area %.2f mm2' % (len(R), R[:, 5].sum()))
for lo in (383.0, 383.5, 385, 390):
    k = R[:, 1] >= lo; print('   x>=%.1f: n %d area %.2f max dev %.3f; min dist to sealed head %.2f' % (lo, k.sum(), R[k, 5].sum(), R[k, 0].max() if k.any() else 0, R[k, 4].min() if k.any() else 0))
k = R[:, 1] >= 385
for r in R[k][np.argsort(-R[k, 0])][:6]: print('   dev %.3f at (%.2f, %.2f, %.2f) dist-to-head-surface %.2f' % tuple(r[:5]))
