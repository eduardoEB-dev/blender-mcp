# READ-ONLY: vertical ray hits (z, normal z) through dup, cutter, trial result at given XY
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def T(me, M=None):
    vs = [(M @ v.co) if M else v.co for v in me.vertices]; return BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons])
K = bpy.data.objects['_TMP_CUT_EarL']
trees = {'dup': T(bpy.data.objects['_TMP_Head_V5_EarLSealed'].data), 'cutter': T(K.data, K.matrix_world), 'result': T(bpy.data.meshes['_TMP_TRY_cut'])}
for xy in [(418.651, -27.225), (414.081, -24.721), (412.773, -17.462), (407.0, -23.2)]:
    print('XY', xy)
    for k, t in trees.items():
        o = Vector((xy[0], xy[1], 275)); d = Vector((0, 0, -1)); hs = []
        for i in range(12):
            h = t.ray_cast(o, d, 200)
            if h[0] is None or h[0].z < 240: break
            hs.append((round(h[0].z, 3), round(h[1].z, 2))); o = h[0] + d * 2e-3
        print('   %-7s' % k, hs)
