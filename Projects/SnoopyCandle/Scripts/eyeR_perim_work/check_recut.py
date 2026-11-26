# Checks for _TMP_Head_V5SmoothEyes_EyeRRecut vs source (_UpperFace) and sealed preview. Read-only except removing _FAIL markers.
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
for x in [x for x in bpy.data.objects if x.name.startswith('_FAIL_EyeRCut_')]: bpy.data.objects.remove(x)
src = bpy.data.objects['_TMP_Head_V5SmoothEyes_UpperFace']; seal = bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRSealed']; rc = bpy.data.objects['_TMP_Head_V5SmoothEyes_EyeRRecut']
J = bpy.data.objects['_TMP_V5_EyeR_SmoothJoin']; Dm = bpy.data.objects['V5_EyeR_dome']; CJ = bpy.data.objects['_CUT_EyeR_Join']; CD = bpy.data.objects['_CUT_EyeR_Dome']
EYES = ['_TMP_V5_EyeR_SmoothJoin', 'V5_EyeR_dome', '_TMP_V5_EyeL_SmoothJoin', 'V5_EyeL_dome']
C0 = Vector((479.07, -53.40, 245.14)); AX = Vector((0.371, -0.863, 0.344)).normalized(); B1 = Vector((0.919, 0.395, 0)).normalized(); B2 = AX.cross(B1)
def th(p): y = p - C0; return math.degrees(math.atan2(y.dot(B2), y.dot(B1)))
def region(t): return 'bridge' if (t > 110 or t < -150) else ('lower' if -150 <= t <= -30 else 'upper/outer')
def bvh(o, rad=None):
    M = o.matrix_world; vs = [M @ v.co for v in o.data.vertices]; fl = [tuple(p.vertices) for p in o.data.polygons]
    if rad: fl = [f for f in fl if (vs[f[0]] - C0).length < rad]
    return BVHTree.FromPolygons(vs, fl), vs, fl
# 1 topology + crossings (local 28 mm)
def topo(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    r = (sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous))
    deg = sum(1 for f in bm.faces if (o.matrix_world @ f.calc_center_median() - C0).length < 28 and f.calc_area() < 1e-7); bm.free(); return r + (deg,)
TS, VS_, FS = bvh(seal, 28); TR, VR, FR = bvh(rc, 28)
def si(T, fl): return [(i, j) for i, j in T.overlap(T) if i < j and not set(fl[i]) & set(fl[j])]
ss = si(TS, FS); sr = si(TR, FR)
TCJ, _, _ = bvh(CJ); TCD, _, _ = bvh(CD)
def oncut(c):
    a = TCJ.find_nearest(c, 0.05); b = TCD.find_nearest(c, 0.05); return a[0] is not None or b[0] is not None
crc = [p for p in sr if oncut(sum((VR[k] for k in FR[p[0]]), Vector()) / len(FR[p[0]])) or oncut(sum((VR[k] for k in FR[p[1]]), Vector()) / len(FR[p[1]]))]
print('TOPOLOGY recut: nonmanifold %d open %d winding %d degenerate(local) %d | sealed: %d %d %d %d' % (topo(rc) + topo(seal)))
print('CROSSINGS local (<28 mm): sealed %d recut %d | recut pairs touching the cut surface %d' % (len(ss), len(sr), len(crc)))
# stitch ring: crossings near the stitch boundary sphere (24-28 mm)
st = [p for p in sr if 24 < (VR[FR[p[0]][0]] - C0).length < 28]; st0 = [p for p in ss if 24 < (VS_[FS[p[0]][0]] - C0).length < 28]
print('CROSSINGS at stitch band 24-28 mm: sealed %d recut %d' % (len(st0), len(st)))
# 2 flipped pocket faces: faces lying on the cutter must face into the cutter (normal opposite cutter outward normal)
M = rc.matrix_world; fl = 0; tot = 0
for p in rc.data.polygons:
    c = M @ p.center
    if (c - C0).length > 26: continue
    best = None
    for T in (TCJ, TCD):
        h = T.find_nearest(c, 0.02)
        if h[0] is not None and (best is None or h[3] < best[3]): best = h
    if best is None: continue
    tot += 1; n = (M.to_3x3() @ p.normal).normalized()
    if n.dot(best[1]) > 0: fl += 1
print('POCKET faces on cutter surface: %d, flipped (facing out of pocket) %d' % (tot, fl))
# 3 outside identical to sealed
kd = KDTree(len(rc.data.vertices))
for i, v in enumerate(rc.data.vertices): kd.insert(M @ v.co, i)
kd.balance()
out = [v for v in (seal.matrix_world @ x.co for x in seal.data.vertices) if (v - C0).length > 27]
print('OUTSIDE (>27 mm): sealed verts %d, unmatched in recut %d' % (len(out), sum(1 for v in out if kd.find(v)[2] > 1e-6)))
# 4 eye fit: dense samples on EyeR join+dome, signed distance to head (source vs recut), by region
TA, VA, FA = bvh(src); TB, VB, FB = bvh(rc)
samp = []
for o in (J, Dm):
    Mo = o.matrix_world; vv = [Mo @ v.co for v in o.data.vertices]
    samp += vv + [sum((vv[k] for k in p.vertices), Vector()) / len(p.vertices) for p in o.data.polygons]
def fit(T):
    out = {}
    for s in samp:
        h = T.find_nearest(s, 1.0)
        if h[0] is None: out[id(s)] = None; continue
        sd = (s - h[0]).dot(h[1]); out[id(s)] = sd if abs(sd) > 1e-9 else 0.0
    return out
fa = fit(TA); fb = fit(TB)
stats = {}
for s in samp:
    r = region(th(s)); a = fa[id(s)]; b = fb[id(s)]; st_ = stats.setdefault(r, dict(n=0, ca=0, cb=0, gap=0, newc=0, ia=0, ib=0, mxa=0, mxb=0))
    st_['n'] += 1
    ca = a is not None and abs(a) < 0.05; cb = b is not None and abs(b) < 0.05
    st_['ca'] += ca; st_['cb'] += cb; st_['gap'] += ca and not cb; st_['newc'] += cb and not ca
    if a is not None and a < -0.02: st_['ia'] += 1; st_['mxa'] = max(st_['mxa'], -a)
    if b is not None and b < -0.02: st_['ib'] += 1; st_['mxb'] = max(st_['mxb'], -b)
for r, s in stats.items():
    print('EYEFIT %-11s samples %5d | contact(<0.05) source %5d recut %5d | lost (gap) %4d new %4d | eye inside head >0.02: source %d (max %.3f) recut %d (max %.3f)' % (r, s['n'], s['ca'], s['cb'], s['gap'], s['newc'], s['ia'], s['mxa'], s['ib'], s['mxb']))
# 5 exposure, split by region of the ray's eye hit
def expo(Th, d):
    d = Vector(d).normalized(); u = d.cross(Vector((0, 0, 1))).normalized(); w = u.cross(d); res = []
    for a in np.arange(-22, 22.01, 0.15):
        for b in np.arange(-20, 20.01, 0.15):
            o = C0 + u * a + w * b - d * 60
            hh = Th.ray_cast(o, d, 200); best = (hh[3] if hh[0] else 1e9, None)
            for T in (TJ_, TD_):
                r = T.ray_cast(o, d, 200)
                if r[0] and r[3] < best[0]: best = (r[3], r[0])
            res.append(region(th(best[1])) if best[1] is not None else None)
    return res
TJ_, _, _ = bvh(J); TD_, _, _ = bvh(Dm)
for dv in [(0, 0.913, -0.407), tuple(-AX), (-0.35, 0.9, -0.2), (0.35, 0.9, -0.2), (0, 0.75, 0.63), (0, 0.97, 0.25)]:
    ea = expo(TA, dv); eb = expo(TB, dv)
    ch = {}
    for x, y in zip(ea, eb):
        if (x is None) != (y is None):
            r = x or y; k = ch.setdefault(r, [0, 0]); k[0 if x else 1] += 1
    print('EXPOSURE view %s: eye rays source %d recut %d | changed by region (eye->head, head->eye): %s' % (tuple(round(v, 2) for v in dv), sum(x is not None for x in ea), sum(y is not None for y in eb), ch))
mw = {n: [list(r) for r in bpy.data.objects[n].matrix_world] for n in EYES}
print('EYE transforms (rows):', {n: [round(x, 6) for x in sum(mw[n], [])][:4] for n in EYES[:2]})
