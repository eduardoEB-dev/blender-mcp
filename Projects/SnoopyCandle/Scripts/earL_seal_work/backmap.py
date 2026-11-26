# READ-ONLY: back upper junction of EarL socket (cut meets hat seat) on recut dup _TMP_Head_V5_EarLSealed.
# Per 1 mm cell in local frame: max residual to local quadratic fit (0.01 mm) + flag: . seat plane, H hat contact, W cut wall (on cutter),
# S old seal-patch stitch line (<0.4 mm of f1 boundary), P old patch interior, E eye. Also max dihedral per cell.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; RAD = 2.5
C0 = np.array([400.0, 2.0, 256.5])
R = bpy.data.objects['_TMP_Head_V5_EarLSealed']; me = R.data
V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
VN = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('normal', VN); VN = VN.reshape(-1, 3)
near = np.nonzero(np.linalg.norm(V - C0, axis=1) < 4)[0]; nb = VN[near][VN[near][:, 2] < 0.95].mean(0); nb /= np.linalg.norm(nb)
eh = np.cross([0, 0, 1], nb); eh /= np.linalg.norm(eh); ev = np.cross(nb, eh)
print('back frame n', nb.round(3), 'u', eh.round(3), 'v', ev.round(3), 'origin', C0)
def T(o, Mx=None):
    Mx = Mx or o.matrix_world; return BVHTree.FromPolygons([Mx @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TH = T(bpy.data.objects['V5_HatRest']); TG = T(bpy.data.objects['_TMP_Hat_GreenCurve']); TK = T(bpy.data.objects['_TMP_CUT_EarL'])
TEy = [T(bpy.data.objects['_TMP_V5_EyeL_SmoothJoin'])]
E = bpy.data.objects['V5_PlushEarL']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0)); TE = T(E, M)
P = pickle.load(open(SD + 'f1_patch.pkl', 'rb')); Va = np.vstack([np.load(SD + 's0.npz')['V'], P['EBV'], P['NP']])
kL = KDTree(len(P['L']))
for k, i in enumerate(P['L']): kL.insert(Vector(Va[i].tolist()), k)
kL.balance()
kN = KDTree(len(P['NP']))
for k, p in enumerate(P['NP']): kN.insert(Vector(p.tolist()), k)
kN.balance()
box = np.nonzero(np.linalg.norm(V - C0, axis=1) < 22)[0]
kd = KDTree(len(box))
for k, i in enumerate(box): kd.insert(V[i], i)
kd.balance()
cells = {}
for i in box:
    p = V[i]; n = VN[i]
    if n @ nb < 0.0 and abs(p[2] - ZP) > 1e-4: continue
    q = p - C0; u, v = q @ eh, q @ ev
    if abs(u) > 16 or v < -14 or v > 7: continue
    nbrs = [j for (_, j, _) in kd.find_range(p, RAD) if VN[j] @ n > 0.5]
    r = 0
    if len(nbrs) >= 8:
        t1 = np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
        Q = V[nbrs] - p; x, y, z = Q @ t1, Q @ t2, Q @ n
        c, *_ = np.linalg.lstsq(np.c_[np.ones_like(x), x, y, x * x, x * y, y * y], z, rcond=None); r = abs(c[0])
    pv = Vector(p.tolist()); fl = ''
    if abs(p[2] - ZP) < 1e-4: fl = '.'
    elif TK.find_nearest(pv, 0.002)[0] is not None: fl = 'W'
    elif TH.find_nearest(pv, 0.05)[0] is not None or TG.find_nearest(pv, 0.05)[0] is not None: fl = 'H'
    elif kL.find(pv)[2] < 0.4: fl = 'S'
    elif kN.find(pv)[2] < 1e-4: fl = 'P'
    key = (int(math.floor(u)), int(math.floor(v))); a = cells.setdefault(key, [0, set(), []]); a[0] = max(a[0], r); a[1].add(fl); a[2].append(p)
print('cell = max resid 0.01 mm; flags . plane, W cut wall, H hat contact, S old stitch line, P old patch')
print('  v|u ' + ''.join('%4d' % u for u in range(-16, 16, 1)))
for v in range(7, -15, -1):
    row = []
    for u in range(-16, 16):
        a = cells.get((u, v))
        if not a: row.append('    '); continue
        fl = a[1] - {''}; f = ('.' if '.' in fl else 'W' if 'W' in fl else 'H' if 'H' in fl else 'S' if 'S' in fl else 'P' if 'P' in fl else ' ')
        row.append('%3d%s' % (min(99, round(a[0] * 100)), f))
    print('%4d  ' % v + ''.join(row))
ref = [a[0] for a in cells.values() if not (a[1] - {''})]
print('unflagged skin resid p50 %.3f p95 %.3f' % (np.median(ref), np.percentile(ref, 95)))
pickle.dump(dict(C0=C0, nb=nb, eh=eh, ev=ev), open(SD + 'backframe.pkl', 'wb'))
