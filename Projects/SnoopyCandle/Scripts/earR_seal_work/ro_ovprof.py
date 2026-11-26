# READ-ONLY: 1D sections through each overlap peak along the ear normal: every surface crossing (ear, cutter, sealed, orig, R1G, brim, hats).
import bpy, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
NN = Vector((0.97491, 0.00208, 0.22257)).normalized()
def Bo(o, me=None):
    me = me or o.data; Mw = o.matrix_world if o else None
    return BVHTree.FromPolygons([(Mw @ v.co) if Mw else v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
BE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
T = {'ear': BE, 'cutter': Bo(bpy.data.objects['_TMP_CUT_EarR_v1']), 'sealed': Bo(bpy.data.objects['_TMP_Head_V5_EarRSealed']),
     'orig': Bo(bpy.data.objects['_TMP_Head_V5_EarLSealed']), 'R1G': Bo(None, bpy.data.meshes['_TMP_TRY_R1G']),
     'brim': Bo(bpy.data.objects['V5_Brim']), 'hatRest': Bo(bpy.data.objects['V5_HatRest']), 'hatGreen': Bo(bpy.data.objects['_TMP_Hat_GreenCurve'])}
D = pickle.load(open(SD + 'ro_ovloc.pkl', 'rb')); R = D['R']; rg = D['rg']
def hits(Bv, o, d, L):
    out = []; p = o - d * L
    for _ in range(400):
        h = Bv.ray_cast(p, d, 2 * L)
        if h[0] is None: break
        t = (h[0] - o).dot(d)
        if t > L: break
        out.append((round(t, 3), '+' if h[1].dot(d) > 0 else '-')); p = h[0] + d * 1e-5
    return out
for g in ('front', 'top', 'back', 'lower'):
    S = R[rg == g]; pk = S[np.argmax(S[:, 3])]; q = Vector(pk[:3]); en = Vector(pk[7:10]).normalized()
    print('== %s peak (%.2f, %.2f, %.2f) dk %.3f, ray = ear normal (%.3f %.3f %.3f); t>0 outward from ear; sign + = leaving solid' % (g, *pk[:3], pk[3], *en))
    for k, Bv in T.items():
        hh = hits(Bv, q, en, 4.0)
        if hh: print('   %-8s %s' % (k, hh))
    for k in ('brim', 'hatRest', 'hatGreen'):
        n = T[k].find_nearest(q, 50.0); print('   nearest %s %.2f mm' % (k, (n[0] - q).length if n[0] is not None else -1))
