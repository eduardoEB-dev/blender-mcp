import bpy, bmesh, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def wt(name):
    o = bpy.data.objects[name]; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TR, TL = wt("_TMP_Head_V5SmoothEyes_NoseRecut"), wt("_TMP_Head_V5SmoothEyes_NoseRelief")
N = bpy.data.objects["_TMP_V5_PlushNose_BackSmooth"]
NBm = bmesh.new(); NBm.from_mesh(N.data); NBm.transform(N.matrix_world); NBm.normal_update()
cnt = 0
for v in NBm.verts:
    c = fr(v.co)
    if not (-6 < c[2] < -0.02): continue
    hl = TL.find_nearest(v.co); hr = TR.find_nearest(v.co)
    sgn = (v.co - hl[0]).dot(hl[1])
    if sgn < -1e-4:
        cnt += 1
        if cnt <= 8:
            # ray along nose outward normal: distance to relief head and to recut head
            a = TL.ray_cast(v.co + v.normal * 1e-4, v.normal, 1); b = TR.ray_cast(v.co + v.normal * 1e-4, v.normal, 1)
            print("V z %.2f rho %.2f | relief nearest %.4f sign %.4f | recut nearest %.4f | ray(+n_nose) relief %s recut %s | nose n.n %.2f" % (c[2], math.hypot(c[0], c[1]), hl[3], sgn, hr[3], None if a[0] is None else round(a[3], 4), None if b[0] is None else round(b[3], 4), float(np.array(v.normal) @ n)))
print("nose verts with head-normal sign < 0 (relief):", cnt)
