import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
P = np.load(SD + 'curve_new.npy'); P0 = np.array([tuple(v.co) for v in bpy.data.objects['_TMP_EarL_CurveNow'].data.vertices])
mv = np.linalg.norm(P - P0, axis=1)
for hn in ['_TMP_Hat_GreenCurve', 'V5_HatRest']:
    h = bpy.data.objects[hn]; Ms = Matrix.Identity(4) if hn == '_TMP_Hat_GreenCurve' else h.matrix_world
    T = BVHTree.FromPolygons([Ms @ v.co for v in h.data.vertices], [tuple(p.vertices) for p in h.data.polygons])
    def pen(A):
        out = []
        for p in A:
            q = T.find_nearest(Vector(tuple(p)), 3.0)
            if q[0] is not None and (Vector(tuple(p)) - q[0]).dot(q[1]) < -1e-4: out.append(q[3])
        return out
    a, b = pen(P0), pen(P); print('%-20s seated: current crease verts inside %d (max %.3f) | proposed %d (max %.3f)' % (hn, len(a), max(a or [0]), len(b), max(b or [0])))
for lab, lo, hi in [('middle', 414.5, 418.5), ('steep right', 418.5, 425)]:
    k = (P0[:, 0] >= lo) & (P0[:, 0] < hi); print('%-11s move p50 %.3f p95 %.3f max %.3f' % (lab, np.median(mv[k]), np.percentile(mv[k], 95), mv[k].max()))
for o in bpy.data.objects:
    if o.name.startswith('_TMP_EarL_') and o.name not in ('_TMP_EarL_CurveNow', '_TMP_EarL_CurveNew'): o.hide_set(True)
print('visible overlays:', [o.name for o in bpy.data.objects if o.name.startswith('_TMP_EarL_') and o.visible_get()])
