# READ-ONLY: per-vertex roughness = |residual| to local quadratic fit (radius RAD) on precut skin under the brim; map in strip frame.
import bpy, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; RAD = float(globals().get('RAD', 2.5)); SRC = globals().get('SRC', 'precut')
me = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precut'] if SRC == 'precut' else bpy.data.objects['_TMP_Head_V5_EarLSealed'].data
nb = np.array([-0.591, -0.669, 0.32]); nb /= np.linalg.norm(nb); eh = np.cross([0, 0, 1], nb); eh /= np.linalg.norm(eh); ev = np.cross(nb, eh)
O0 = np.array([417.5, -35.6, 259.0])
V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
vn = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('normal', vn); vn = vn.reshape(-1, 3)
box = np.nonzero((V[:, 0] > 395) & (V[:, 0] < 450) & (V[:, 1] > -65) & (V[:, 1] < -10) & (V[:, 2] > 225) & (V[:, 2] < 268))[0]
kd = KDTree(len(box))
for k, i in enumerate(box): kd.insert(V[i], k)
kd.balance()
def T(n):
    o = bpy.data.objects[n]; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TEy = [T('_TMP_V5_EyeL_SmoothJoin'), T('V5_EyeL_dome')]; TB = T('V5_Brim'); TH = T('V5_HatRest')
rough = {}
for k, i in enumerate(box):
    p = V[i]; n = vn[i]
    if n @ nb < 0.2: continue
    q = p - O0; u, v = q @ eh, q @ ev
    if abs(u) > 24 or v < -22 or v > 9: continue
    nbrs = [box[j] for (_, j, _) in kd.find_range(p, RAD)]
    nbrs = [j for j in nbrs if vn[j] @ n > 0.5]
    if len(nbrs) < 8: continue
    t1 = np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
    Q = V[nbrs] - p; x, y, z = Q @ t1, Q @ t2, Q @ n
    A = np.c_[np.ones_like(x), x, y, x * x, x * y, y * y]
    c, *_ = np.linalg.lstsq(A, z, rcond=None); r = abs(c[0])
    fl = ''
    if abs(p[2] - ZP) < 1e-4: fl = '.'
    elif any(t.find_nearest(Vector(p.tolist()), 1.5)[0] is not None for t in TEy): fl = 'E'
    elif TB.find_nearest(Vector(p.tolist()), 0.05)[0] is not None: fl = 'B'
    elif TH.find_nearest(Vector(p.tolist()), 0.05)[0] is not None: fl = 'H'
    key = (int(math.floor(u)), int(math.floor(v)))
    a = rough.setdefault(key, [0, set(), 0]); a[0] = max(a[0], r); a[1].add(fl); a[2] = max(a[2], p[2])
ref = [a[0] for (u, v), a in rough.items() if 10 <= u <= 18 and -20 <= v <= -8 and not (a[1] - {''})]
print('SRC', SRC, 'RAD', RAD, '| clean ref (u10..18, v-20..-8) residual p50 %.3f p95 %.3f max %.3f mm' % (np.median(ref), np.percentile(ref, 95), max(ref)))
print('cell = max |resid| in 0.01 mm (capped 99); flag . plane, E eye, B brim, H hat')
print('  v\\u ' + ''.join('%4d' % u for u in range(-24, 24, 2)))
for v in range(8, -23, -1):
    row = []
    for u in range(-24, 24, 2):
        xs = [rough[k] for k in ((u, v), (u + 1, v)) if k in rough]
        if not xs: row.append('    '); continue
        r = max(x[0] for x in xs); fl = set().union(*[x[1] for x in xs]) - {''}
        row.append('%3d%s' % (min(99, round(r * 100)), ''.join(sorted(fl))[:1] if fl else ' '))
    print('%4d  ' % v + ''.join(row))
pickle.dump(rough, open(SD + 'rough_%s.pkl' % SRC, 'wb'))
