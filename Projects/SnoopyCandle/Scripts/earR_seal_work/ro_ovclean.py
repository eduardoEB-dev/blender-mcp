# READ-ONLY: (1) fitR overlap metric restricted to CLEAN ear faces (not in an ear self-crossing pair, no fold >120 deg within 1 vertex ring);
# (2) ear vs sealed head beyond the cutter crop caps (z > 260.62 or x > 538.5), parity-tested; (3) where the ear self-crossings are.
import bpy, bmesh, numpy as np, pickle
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earR_seal_work/'
NN = Vector((0.97491, 0.00208, 0.22257)).normalized()
def B(me, M=None): return BVHTree.FromPolygons([(M @ v.co) if M else v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
E = bpy.data.objects['V5_PlushEarR']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
cy = np.mean([(M @ v.co).y for v in E.data.vertices])
Sd = bpy.data.objects['_TMP_Head_V5_EarRSealed']; BSd = B(Sd.data); BK = B(bpy.data.objects['_TMP_CUT_EarR_v1'].data); BO = B(bpy.data.objects['_TMP_Head_V5_EarLSealed'].data)
def reg(c): return 'top' if c.z > 252 else ('lower' if c.z < 215 else ('front' if c.y < cy else 'back'))
X = pickle.load(open(SD + 'ro_earchk.pkl', 'rb')); xf = set(a for a, b, _ in X) | set(b for a, b, _ in X)
bm = bmesh.new(); bm.from_mesh(E.data); bm.transform(M); bm.normal_update(); bm.faces.ensure_lookup_table()
fold = set()
for e in bm.edges:
    if len(e.link_faces) == 2 and (e.link_faces[0].normal.length < 1e-9 or e.link_faces[1].normal.length < 1e-9 or e.link_faces[0].normal.angle(e.link_faces[1].normal) > np.radians(120)): fold |= set(f.index for f in e.link_faces)
bad = set(xf) | set(fold); bad |= set(g.index for f in list(bad) for v in bm.faces[f].verts for g in v.link_faces)
print('ear faces: in self-crossing %d, fold>120 %d, flagged incl ring %d of %d' % (len(xf), len(fold), len(bad), len(bm.faces)))
# where are the crossings (h along seat axis vs. head)
pts = np.array([c for _, _, c in X]); hh = pts @ np.array(NN)
print('ear self-crossings by h (seat 552.39; ~562-564 = socket rim): ' + str(np.histogram(hh, bins=[540, 552.3, 556, 560, 562, 564, 568, 600])[0].tolist()) + ' | by region ' + str(Counter(reg(Vector(p)) for p in pts)))
res = {g: [0.0, None, 0.0, None] for g in ('front', 'lower', 'back', 'top')}
for p in E.data.polygons:
    if p.index in bad: continue
    vs = [M @ E.data.vertices[i].co for i in p.vertices]; n = max(2, int((p.area ** 0.5) / 0.3))
    for a in range(n + 1):
        for b in range(n + 1 - a):
            q = vs[0] + (vs[1] - vs[0]) * (a / n) + (vs[2] - vs[0]) * (b / n)
            s = BSd.find_nearest(q, 5.0)
            if s[0] is None or (q - s[0]).dot(s[1]) > -0.02: continue
            k = BK.find_nearest(q, 1.0); dk = max((q - k[0]).dot(k[1]), 0.0) if k[0] is not None else 0.0
            o = BO.find_nearest(q, 3.0); do = max(-(q - o[0]).dot(o[1]), 0.0) if o[0] is not None else 0.0
            r = res[reg(q)]
            if dk > r[0]: r[0] = dk; r[1] = tuple(round(x, 2) for x in q)
            if do > r[2]: r[2] = do; r[3] = tuple(round(x, 2) for x in q)
for g, r in res.items(): print('CLEAN faces %-5s cutter-based max %.3f at %s | orig (r3) max %.3f at %s' % (g, *r))
# beyond crop caps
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
cnt = 0; ins = []
for v in E.data.vertices:
    q = M @ v.co
    if q.z <= 260.62 and q.x <= 538.5: continue
    cnt += 1
    if inside(BSd, q): s = BSd.find_nearest(q, 10.0); ins.append(((q - s[0]).length, tuple(round(x, 2) for x in q)))
ins.sort(reverse=True)
print('ear verts beyond crop caps %d, inside sealed head (parity) %d, deepest %s' % (cnt, len(ins), ins[:3]))
zt = max(Sd.matrix_world @ v.co for v in Sd.data.vertices if 495 < (Sd.matrix_world @ v.co).x < 545 and -40 < (Sd.matrix_world @ v.co).y < 35 and (Sd.matrix_world @ v.co).z < 275 and (Sd.matrix_world @ v.co).z > 250).z if False else None
bm.free()
