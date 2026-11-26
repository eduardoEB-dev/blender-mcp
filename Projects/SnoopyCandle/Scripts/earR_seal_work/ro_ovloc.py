# READ-ONLY: locate the cutter-based seating overlaps (same sampling + same metric as fitR.py) and characterise each hotspot.
# metric (fitR): ear surface sample q (V5_PlushEarR mesh @ seated (220,0,0)) that is inside _TMP_Head_V5_EarRSealed by >0.02 (nearest-normal);
# depth dk = (q - nearest cutter pt) . cutter normal (>0 = ear outside the cutter = would stay buried in head after the cut), search r 1.0.
import bpy, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
NN = Vector((0.97491, 0.00208, 0.22257)).normalized()
def B(me, M=None): return BVHTree.FromPolygons([(M @ v.co) if M else v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
cy = np.mean([(M @ v.co).y for v in E.data.vertices])
O = bpy.data.objects['_TMP_Head_V5_EarLSealed']; BO = B(O.data)
Sd = bpy.data.objects['_TMP_Head_V5_EarRSealed']; BSd = B(Sd.data)
K = bpy.data.objects['_TMP_CUT_EarR_v1']; BK = B(K.data)
C = bpy.data.meshes['_TMP_TRY_R1G']; BC = B(C)
def reg(c): return 'top' if c.z > 252 else ('lower' if c.z < 215 else ('front' if c.y < cy else 'back'))
def par(Bv, q, d=Vector((0.301, 0.517, 0.801)).normalized()):
    n = 0; o = q.copy()
    for _ in range(200):
        h = Bv.ray_cast(o, d)
        if h[0] is None: break
        n += 1; o = h[0] + d * 1e-5
    return n % 2 == 1
rows = []
for p in E.data.polygons:
    vs = [M @ E.data.vertices[i].co for i in p.vertices]; n = max(2, int((p.area ** 0.5) / 0.3)); en = (M.to_3x3() @ p.normal).normalized()
    for a in range(n + 1):
        for b in range(n + 1 - a):
            q = vs[0] + (vs[1] - vs[0]) * (a / n) + (vs[2] - vs[0]) * (b / n)
            s = BSd.find_nearest(q, 5.0)
            if s[0] is None or (q - s[0]).dot(s[1]) > -0.02: continue
            k = BK.find_nearest(q, 1.0)
            if k[0] is None: continue
            dk = (q - k[0]).dot(k[1])
            if dk <= 0.02: continue
            o = BO.find_nearest(q, 3.0); do = -(q - o[0]).dot(o[1]) if o[0] is not None else np.nan
            c = BC.find_nearest(q, 3.0); dc = -(q - c[0]).dot(c[1]) if c[0] is not None else np.nan
            rows.append((q.x, q.y, q.z, dk, do, dc, p.index, en.x, en.y, en.z, k[1].x, k[1].y, k[1].z, q.dot(NN), (k[0] - q).length))
R = np.array(rows); rg = np.array([reg(Vector(r[:3])) for r in R])
print('samples with dk>0.02: %d' % len(R))
out = {}
for g in ('front', 'lower', 'back', 'top'):
    m = rg == g
    if not m.any(): print(g, 'none'); continue
    S = R[m]; i = np.argmax(S[:, 3]); pk = S[i]
    d = np.linalg.norm(S[:, :3] - pk[:3], axis=1)
    fall = ' '.join('r%.1f:%.3f' % (r_, S[(d >= r_ - 0.25) & (d < r_ + 0.25), 3].max() if ((d >= r_ - 0.25) & (d < r_ + 0.25)).any() else 0) for r_ in (0.5, 1, 2, 3, 5))
    big = S[S[:, 3] > 0.1]
    print('%-5s n %d | PEAK dk %.3f at (%.2f, %.2f, %.2f) h %.3f | ear face %d n_ear (%.2f %.2f %.2f) cutter n (%.2f %.2f %.2f) | depth in ORIG head %.3f | in R1G %.3f' % (
        g, len(S), pk[3], pk[0], pk[1], pk[2], pk[13], pk[6], pk[7], pk[8], pk[9], pk[10], pk[11], pk[12], pk[4], pk[5]))
    print('      falloff max dk at dist %s | >0.1: n %d bbox %s..%s | >0.2: n %d' % (fall, len(big), np.round(big[:, :3].min(0), 2) if len(big) else '-', np.round(big[:, :3].max(0), 2) if len(big) else '-', (S[:, 3] > 0.2).sum()))
    out[g] = S
# parity check of peaks (inside sealed? inside cutter? inside orig? inside R1G?)
for g, S in out.items():
    pk = S[np.argmax(S[:, 3])]; q = Vector(pk[:3])
    print('%-5s parity at peak: in sealed %s in cutter %s in orig %s in R1G %s' % (g, par(BSd, q), par(BK, q), par(BO, q), par(BC, q)))
pickle.dump(dict(R=R, rg=rg, cy=cy), open(SD + 'ro_ovloc.pkl', 'wb'))
