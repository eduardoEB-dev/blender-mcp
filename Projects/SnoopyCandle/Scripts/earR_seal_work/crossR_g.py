CAND='_TMP_TRY_R1G'
# READ-ONLY verification of _TMP_Head_V5_EarRSealed vs source _TMP_Head_V5_EarLSealed.
import bpy, math, numpy as np, pickle
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import intersect_ray_tri
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
def tri(o, M=None):
    me = o.data; me.calc_loop_triangles(); V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    M = np.array(M or o.matrix_world); V = V @ M[:3, :3].T + M[:3, 3]
    T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); return V, T.reshape(-1, 3)
import pickle
class _O: pass
H = bpy.data.objects['_TMP_Head_V5_EarRSealed']; VS, TS = tri(H)
o = _O(); C = bpy.data.meshes[globals().get('CAND', '_TMP_TRY_R1T')]; C.calc_loop_triangles()
VC = np.zeros(len(C.vertices) * 3); C.vertices.foreach_get('co', VC); VC = VC.reshape(-1, 3)
TC = np.zeros(len(C.loop_triangles) * 3, int); C.loop_triangles.foreach_get('vertices', TC); TC = TC.reshape(-1, 3)
# crossings (exact segment-tri, contact excluded) in right-ear box, source vs dup
zlo = np.array((495., -50., 165.)); zhi = np.array((565., 45., 272.))
def crossings(V, T):
    c = V[T].mean(1); idx = np.nonzero(np.all((c >= zlo) & (c <= zhi), 1))[0]
    B = BVHTree.FromPolygons([Vector(p) for p in V], T[idx].tolist(), all_triangles=True); real = []
    for a, b in B.overlap(B):
        if a >= b: continue
        ta, tb = T[idx[a]], T[idx[b]]
        if set(ta) & set(tb): continue
        hit = None
        for A, Bt in ((ta, tb), (tb, ta)):
            tv = [Vector(p) for p in V[Bt]]; va = [Vector(p) for p in V[A]]
            for k in range(3):
                s0, s1 = va[k], va[(k + 1) % 3]; dd = s1 - s0; L = dd.length
                if L < 1e-9: continue
                q = intersect_ray_tri(tv[0], tv[1], tv[2], dd / L, s0, True)
                if q is not None and 1e-6 < (q - s0).length < L - 1e-6 and min((q - t).length for t in tv) > 1e-5: hit = q; break
            if hit: break
        if hit: real.append(tuple(round(x, 2) for x in hit))
    return len(idx), real
n1, r1 = crossings(VS, TS); n2, r2 = crossings(VC, TC)
newx = [p for p in r2 if not any(np.linalg.norm(np.array(p) - np.array(q)) < 0.3 for q in r1)]
print('CROSSINGS right-ear box: sealed %d (tris %d) | candidate %d (tris %d) | NEW %d %s' % (len(r1), n1, len(r2), n2, len(newx), newx[:6]))
from collections import Counter
print('NEW by 2mm cell:', Counter(tuple(int(round(x / 2) * 2) for x in p) for p in newx).most_common(12))
pickle.dump(dict(newx=newx, old=r1), open(SD + 'crossR.pkl', 'wb'))
