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
D = bpy.data.objects['_TMP_Head_V5_EarRSealed']; Sx = bpy.data.objects['_TMP_Head_V5_EarLSealed']
VD, TD = tri(D); VS, TS = tri(Sx)
ks = KDTree(len(VS))
for i, p in enumerate(VS): ks.insert(Vector(p), i)
ks.balance()
dS = np.array([ks.find(Vector(p))[2] for p in VD]); new = dS > 1e-6
print('dup verts %d: new (not in source) %d, bbox %s..%s' % (len(VD), new.sum(), VD[new].min(0).round(2), VD[new].max(0).round(2)))
# left-ear region intact: source verts in left ear box all present in dup, exactly
kd = KDTree(len(VD))
for i, p in enumerate(VD): kd.insert(Vector(p), i)
kd.balance()
lb = np.all((VS > (360, -62, 178)) & (VS < (430, 10, 270)), 1)
miss = sum(1 for p in VS[lb] if kd.find(Vector(p))[2] > 1e-7)
print('LEFT-EAR region (x360-430): source verts %d, missing/moved in dup %d' % (lb.sum(), miss))
gone = np.array([ks.find(Vector(p))[2] for p in VS[::1]]) if False else None
print('source verts removed (zone interior): %d; removed bbox' % (len(VS) - (len(VD) - new.sum())), end=' ')
rem = np.array([p for p in VS[np.all((VS > (495, -50, 165)) & (VS < (565, 45, 275)), 1)] if kd.find(Vector(p))[2] > 1e-7])
print(rem.min(0).round(2), rem.max(0).round(2), 'n', len(rem))
print('seat plane z=259.62 verts source %d dup %d | flat top z>=264.97 source %d dup %d' % ((abs(VS[:, 2] - 259.62) < 1e-4).sum(), (abs(VD[:, 2] - 259.62) < 1e-4).sum(), (VS[:, 2] >= 264.97).sum(), (VD[:, 2] >= 264.97).sum()))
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
n1, r1 = crossings(VS, TS); n2, r2 = crossings(VD, TD)
newx = [p for p in r2 if not any(np.linalg.norm(np.array(p) - np.array(q)) < 0.3 for q in r1)]
print('CROSSINGS right-ear box: source %d (tris %d) | dup %d (tris %d) | NEW %d %s' % (len(r1), n1, len(r2), n2, len(newx), newx[:6]))
# degenerates / slivers in new tris
nt = np.array([new[t].any() for t in TD]); P = VD[TD[nt]]
ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2
def minang(P):
    r = []
    for k in range(3):
        a = P[:, (k + 1) % 3] - P[:, k]; b = P[:, (k + 2) % 3] - P[:, k]
        r.append(np.degrees(np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-30), -1, 1))))
    return np.min(r, axis=0)
ma = minang(P); print('NEW tris %d: area<1e-6 %d | min angle <1 %d <5 %d (p5 %.1f) | edge len p50 %.2f max %.2f' % (nt.sum(), (ar < 1e-6).sum(), (ma < 1).sum(), (ma < 5).sum(), np.percentile(ma, 5), np.median(np.linalg.norm(P[:, 1] - P[:, 0], axis=1)), np.linalg.norm(P[:, 1] - P[:, 0], axis=1).max()))
pickle.dump(dict(new=new), open(SD + 'verify_new.pkl', 'wb'))
