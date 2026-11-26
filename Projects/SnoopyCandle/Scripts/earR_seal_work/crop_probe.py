# READ-ONLY: exact head floor level (original right socket), ear levels, safe crop planes for the cutter.
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
NN = Vector((0.97491, 0.00208, 0.22257)).normalized()
O = bpy.data.objects['_TMP_Head_V5_EarLSealed']  # identical to original around the right ear
lv = []
for p in O.data.polygons:
    n = p.normal; c = p.center
    if n.dot(NN) > 0.999 and 500 < c.x < 560 and -35 < c.y < 30 and 180 < c.z < 272: lv.append((c.dot(NN), p.area))
lv = np.array(lv); w = lv[:, 1]; print('head floor faces %d area %.0f: h weighted mean %.4f, min %.4f max %.4f' % (len(lv), w.sum(), (lv[:, 0] * w).sum() / w.sum(), lv[:, 0].min(), lv[:, 0].max()))
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0)); M3 = M.to_3x3()
for sgn, lab in ((-1, 'into head'), (1, 'out')):
    d = {}
    for p in E.data.polygons:
        n = (M3 @ p.normal).normalized()
        if n.dot(NN * sgn) > 0.999: h = round((M @ p.center).dot(NN), 3); d[h] = d.get(h, 0) + p.area
    a = np.array(sorted(d.items())); print('ear faces facing %s: h clusters' % lab, [(round(float(a[k, 0]), 3), round(float(a[k, 1]), 1)) for k in range(len(a)) if a[k, 1] > 20])
H = bpy.data.objects['_TMP_Head_V5_EarRSealed']
VE = np.array([tuple(M @ v.co) for v in E.data.vertices])
VH = np.array([tuple(v.co) for v in H.data.vertices])
foot = np.all((VH[:, 1:] > VE.min(0)[1:] - 1) & (VH[:, 1:] < VE.max(0)[1:] + 1), 1)
BE = BVHTree.FromPolygons([Vector(p) for p in VE], [tuple(p.vertices) for p in E.data.polygons])
nearE = [i for i in np.nonzero(foot)[0] if BE.find_nearest(Vector(VH[i]), 3.0)[0] is not None]
print('sealed head verts within 3 mm of ear: %d; max x %.3f; max z %.3f' % (len(nearE), VH[nearE, 0].max(), VH[nearE, 2].max()))
# head verts above ZP+1 within ear footprint (x>500)
up = VH[foot & (VH[:, 0] > 500) & (VH[:, 2] > 260.62)]
print('sealed head verts in ear y/z footprint with x>500 and z>260.62: %d, x range %s' % (len(up), (up[:, 0].min().round(2), up[:, 0].max().round(2)) if len(up) else '-'))
print('ear x range %.3f..%.3f; ear z range %.3f..%.3f' % (VE[:, 0].min(), VE[:, 0].max(), VE[:, 2].min(), VE[:, 2].max()))
