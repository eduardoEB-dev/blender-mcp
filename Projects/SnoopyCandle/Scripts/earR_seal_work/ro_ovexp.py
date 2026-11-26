# READ-ONLY: export local triangles (world) around overlap peaks + seal top band for offline sections; fin test on hot samples.
import bpy, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
OUT = r'C:/Users/eduar/AppData/Local/Temp/claude/fdef9b944d65156b/195a5ec1-86e8-48aa-ae3b-fa86abba1486/scratchpad/r/'
def tri(me, Mw):
    me.calc_loop_triangles(); V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    Mw = np.array(Mw); V = V @ Mw[:3, :3].T + Mw[:3, 3]
    T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
    P = np.zeros(len(me.loop_triangles), int); me.loop_triangles.foreach_get('polygon_index', P); return V, T, P
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
src = {'ear': (E.data, M), 'cutter': (bpy.data.objects['_TMP_CUT_EarR_v1'].data, bpy.data.objects['_TMP_CUT_EarR_v1'].matrix_world),
       'sealed': (bpy.data.objects['_TMP_Head_V5_EarRSealed'].data, bpy.data.objects['_TMP_Head_V5_EarRSealed'].matrix_world),
       'orig': (bpy.data.objects['_TMP_Head_V5_EarLSealed'].data, bpy.data.objects['_TMP_Head_V5_EarLSealed'].matrix_world),
       'R1G': (bpy.data.meshes['_TMP_TRY_R1G'], np.eye(4)), 'brim': (bpy.data.objects['V5_Brim'].data, bpy.data.objects['V5_Brim'].matrix_world),
       'hatRest': (bpy.data.objects['V5_HatRest'].data, bpy.data.objects['V5_HatRest'].matrix_world)}
lo = np.array((495., -50., 165.)); hi = np.array((565., 45., 275.))
D = {}
for k, (me, Mw) in src.items():
    V, T, P = tri(me, Mw); c = V[T].mean(1); m = np.all((c >= lo) & (c <= hi), 1)
    D[k + '_V'] = V; D[k + '_T'] = T[m]; D[k + '_P'] = P[m]
    print(k, 'tris in box', m.sum())
sock = np.load(SD + 's0.npz')['sock']; D['orig_sock'] = sock
np.savez_compressed(OUT + 'loc.npz', **D)
# fin test: hot samples -> cast inward (-ear normal) from just below the sample: does the ear re-enter within 0.05 (thin sheet)?
BE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
X = pickle.load(open(SD + 'ro_ovloc.pkl', 'rb')); R = X['R']; rg = X['rg']
for g in ('front', 'back', 'top', 'lower'):
    S = R[(rg == g) & (R[:, 3] > 0.1)]; th = []
    for r in S:
        q = Vector(r[:3]); n = Vector(r[7:10]).normalized()
        h = BE.ray_cast(q - n * 1e-4, -n, 2.0)
        th.append((h[0] - q).length if h[0] is not None else np.nan)
    th = np.array(th)
    print('%-5s hot n %d | ear thickness below sample: p50 %.4f, <0.02: %d, <0.05: %d, nan %d | hot faces %d' % (g, len(S), np.nanmedian(th) if len(S) else np.nan, (th < 0.02).sum(), (th < 0.05).sum(), np.isnan(th).sum(), len(set(S[:, 6].astype(int)))))
