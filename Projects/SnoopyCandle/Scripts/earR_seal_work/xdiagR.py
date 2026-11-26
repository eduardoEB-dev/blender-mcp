import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
from mathutils.kdtree import KDTree
NAME = globals().get('NAME', '_TMP_TRY_R1T')
zlo = np.array((500., -48., 175.)); zhi = np.array((545., 42., 268.))
me = bpy.data.meshes[NAME]; me.calc_loop_triangles()
V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
PI = np.zeros(len(me.loop_triangles), int); me.loop_triangles.foreach_get('polygon_index', PI)
nv = np.array([len(p.vertices) for p in me.polygons])
S = bpy.data.objects['_TMP_Head_V5_EarRSealed'].data; Vs = np.zeros(len(S.vertices) * 3); S.vertices.foreach_get('co', Vs); Vs = Vs.reshape(-1, 3)
ks = KDTree(len(Vs))
for i, p in enumerate(Vs): ks.insert(Vector(p), i)
ks.balance()
P = V[T]; cen = P.mean(1); idx = np.nonzero(np.all((cen >= zlo) & (cen <= zhi), 1))[0]
B = BVHTree.FromPolygons([Vector(p) for p in V], T[idx].tolist(), all_triangles=True)
cand = [(idx[a], idx[b]) for a, b in B.overlap(B) if a < b and not (set(T[idx[a]]) & set(T[idx[b]]))]
def info(t):
    p = V[T[t]]; L = [np.linalg.norm(p[(k + 1) % 3] - p[k]) for k in range(3)]; a = np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2
    kept = sum(ks.find(Vector(q))[2] < 1e-7 for q in p)
    return 'ngon%d minE %.1e area %.1e kept %d' % (nv[PI[t]], min(L), a, kept)
n = 0
for a, b in cand:
    hit = None; depth = 0
    for fa, fb in ((a, b), (b, a)):
        tb = [Vector(p) for p in V[T[fb]]]; va = [Vector(p) for p in V[T[fa]]]
        for k in range(3):
            s0, s1 = va[k], va[(k + 1) % 3]; dd = s1 - s0; L = dd.length
            if L < 1e-9: continue
            q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / L, s0, True)
            if q is not None and 1e-6 < (q - s0).length < L - 1e-6 and min((q - t).length for t in tb) > 1e-5: hit = q; depth = min((q - s0).length, L - (q - s0).length); break
        if hit: break
    if hit:
        n += 1; print('X %s seg-depth %.1e | A %s | B %s | same polygon %s' % (tuple(round(x, 3) for x in hit), depth, info(a), info(b), PI[a] == PI[b]))
print('real', n)
