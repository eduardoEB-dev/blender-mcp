# READ-ONLY: trial result vs sealed dup - are verts away from the socket unchanged?
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree
R = bpy.data.meshes['_TMP_TRY_cut']; D = bpy.data.objects['_TMP_Head_V5_EarLSealed'].data
kd = KDTree(len(R.vertices))
for v in R.vertices: kd.insert(v.co, v.index)
kd.balance()
c0 = Vector((404, -22, 225))
for r0, r1 in [(0, 30), (30, 45), (45, 60), (60, 1e9)]:
    vs = [v.co for v in D.vertices if r0 <= (v.co - c0).length < r1]
    miss = [p for p in vs if kd.find(p)[2] > 1e-5]
    print('dist %3d-%-4s verts %6d not found in result %5d' % (r0, int(min(r1, 9999)), len(vs), len(miss)), [tuple(round(x, 2) for x in p) for p in miss[:3]])
