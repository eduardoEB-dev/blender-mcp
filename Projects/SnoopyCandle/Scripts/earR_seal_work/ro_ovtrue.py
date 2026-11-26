# READ-ONLY: fitR overlap metric redone (a) with orig search radius 3.0 (fitR used 0.3 -> capped near 0.3) and (b) excluding ear samples that are not on
# the ear's real boundary (folded / zero-thickness sheets): sample real if q - 0.01n is inside the ear AND q + 0.01n outside (ray parity, 3-ray vote).
import bpy, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
def B(me, M=None): return BVHTree.FromPolygons([(M @ v.co) if M else v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0)); M3 = M.to_3x3()
BE = B(E.data, M); cy = np.mean([(M @ v.co).y for v in E.data.vertices])
BO = B(bpy.data.objects['_TMP_Head_V5_EarLSealed'].data); BSd = B(bpy.data.objects['_TMP_Head_V5_EarRSealed'].data); BK = B(bpy.data.objects['_TMP_CUT_EarR_v1'].data)
def reg(c): return 'top' if c.z > 252 else ('lower' if c.z < 215 else ('front' if c.y < cy else 'back'))
DIRS = [Vector(d).normalized() for d in ((0.301, 0.517, 0.801), (-0.62, 0.21, -0.75), (0.13, -0.93, 0.34))]
def inside(Bv, q):
    v = 0
    for d in DIRS:
        n = 0; o = q.copy()
        for _ in range(100):
            h = Bv.ray_cast(o, d)
            if h[0] is None: break
            n += 1; o = h[0] + d * 1e-6
        v += n % 2
    return v >= 2
res = {g: dict(dk_all=0.0, do_all=0.0, dk_real=0.0, do_real=0.0, pk_dk=None, pk_do=None, nfold=0) for g in ('front', 'lower', 'back', 'top')}
for p in E.data.polygons:
    vs = [M @ E.data.vertices[i].co for i in p.vertices]; n = max(2, int((p.area ** 0.5) / 0.3)); en = (M3 @ p.normal).normalized()
    for a in range(n + 1):
        for b in range(n + 1 - a):
            q = vs[0] + (vs[1] - vs[0]) * (a / n) + (vs[2] - vs[0]) * (b / n)
            s = BSd.find_nearest(q, 5.0)
            if s[0] is None or (q - s[0]).dot(s[1]) > -0.02: continue
            k = BK.find_nearest(q, 1.0); dk = max((q - k[0]).dot(k[1]), 0.0) if k[0] is not None else 0.0
            o = BO.find_nearest(q, 3.0); do = max(-(q - o[0]).dot(o[1]), 0.0) if o[0] is not None else 0.0
            if dk < 0.02 and do < 0.02: continue
            r = res[reg(q)]; r['dk_all'] = max(r['dk_all'], dk); r['do_all'] = max(r['do_all'], do)
            real = inside(BE, q - en * 0.01) and not inside(BE, q + en * 0.01)
            if not real: r['nfold'] += 1; continue
            if dk > r['dk_real']: r['dk_real'] = dk; r['pk_dk'] = tuple(round(x, 2) for x in q)
            if do > r['do_real']: r['do_real'] = do; r['pk_do'] = tuple(round(x, 2) for x in q)
for g, r in res.items():
    print('%-5s ALL samples: cutter-based %.3f | orig (r3) %.3f || REAL-surface only: cutter-based %.3f at %s | orig %.3f at %s | fold/sheet samples dropped %d' % (
        g, r['dk_all'], r['do_all'], r['dk_real'], r['pk_dk'], r['do_real'], r['pk_do'], r['nfold']))
