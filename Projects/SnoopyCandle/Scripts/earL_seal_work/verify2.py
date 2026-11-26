# Live Blender READ-ONLY: post-recut verification of _TMP_Head_V5_EarLSealed vs original head + seated EarL copy (translation 220,0,0).
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
N0 = np.array([0.9117, 0.3618, -0.1949]); N0 /= np.linalg.norm(N0); NV = Vector(N0.tolist()); ZP = 259.62
U = np.cross([0, 0, 1], N0); U /= np.linalg.norm(U); VV = np.cross(N0, U)
O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; Rh = bpy.data.objects['_TMP_Head_V5_EarLSealed']; E = bpy.data.objects['V5_PlushEarL']
M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
def W(o, Mx=None): Mx = Mx or o.matrix_world; return [Mx @ v.co for v in o.data.vertices]
VO, VR, VE = W(O), W(Rh), W(E, M)
TO = BVHTree.FromPolygons(VO, [tuple(p.vertices) for p in O.data.polygons]); TR = BVHTree.FromPolygons(VR, [tuple(p.vertices) for p in Rh.data.polygons])
TE = BVHTree.FromPolygons(VE, [tuple(p.vertices) for p in E.data.polygons])
c0 = Vector((404, -22, 225))
# ---- integrity
bm = bmesh.new(); bm.from_mesh(Rh.data); bm.verts.ensure_lookup_table(); seen = set(); nc = 0
for v in bm.verts:
    if v.index in seen: continue
    nc += 1; st = [v]; seen.add(v.index)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
print('INTEGRITY shells %d nonmanifold %d open %d winding %d loose verts %d' % (nc, sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), sum(1 for v in bm.verts if not v.link_faces)))
def minang(f):
    vs = [v.co for v in f.verts]; out = []
    for k in range(len(vs)):
        a = vs[(k + 1) % len(vs)] - vs[k]; b = vs[k - 1] - vs[k]
        out.append(0 if a.length < 1e-12 or b.length < 1e-12 else math.degrees(a.angle(b)))
    return min(out)
nearE = lambda p, r: (lambda h: h[0] is not None)(TE.find_nearest(p, r))
rec = [f for f in bm.faces if (f.calc_center_median() - c0).length < 50 and nearE(f.calc_center_median(), 1.0)]
deg = [f for f in rec if f.calc_area() < 1e-6]; thin = [f for f in rec if minang(f) < 1.0]
print('RECUT faces (<1 mm of ear) %d: degenerate(area<1e-6) %d, min angle <1 deg %d, <0.1 deg %d' % (len(rec), len(deg), len(thin), sum(1 for f in thin if minang(f) < 0.1)))
for f in sorted(thin, key=minang)[:6]: print('    thin', tuple(round(x, 2) for x in f.calc_center_median()), 'ang %.3f area %.5f n.z %.2f' % (minang(f), f.calc_area(), f.normal.z))
bm.free()
# ---- self overlap (local)
pl = Rh.data.polygons
def ovl(T, polys):
    return [(i, j) for i, j in T.overlap(T) if i < j and not (set(polys[i].vertices) & set(polys[j].vertices)) and (polys[i].center - c0).length < 60]
oR = ovl(TR, pl); oO = ovl(TO, O.data.polygons)
nearcut = [(i, j) for i, j in oR if nearE(pl[i].center, 2.0) or nearE(pl[j].center, 2.0)]
print('SELF-OVERLAP pairs <60 mm: original %d, recut %d; recut pairs within 2 mm of ear %d' % (len(oO), len(oR), len(nearcut)))
for i, j in nearcut[:5]: print('    ', tuple(round(x, 2) for x in pl[i].center), tuple(round(x, 2) for x in pl[j].center))
# ---- protected: raised lip/brim verts + hat-seat plane outside the ear
kdR = KDTree(len(VR))
for i, p in enumerate(VR): kdR.insert(p, i)
kdR.balance()
lip = [p for p in VO if p.z > ZP + 0.005 and 400 < p.x < 440 and -50 < p.y < 0]
miss = [p for p in lip if kdR.find(p)[2] > 1e-5]
print('PROTECTED raised lip/brim verts (z>ZP, x400-440 y-50..0): %d, missing in recut %d' % (len(lip), len(miss)), [tuple(round(x, 2) for x in p) for p in miss[:4]])
def inside(T, p):
    v = 0
    for d in (Vector((0.31, 0.77, 0.56)).normalized(), Vector((-0.6, 0.2, -0.77)).normalized(), Vector((0.1, -0.9, 0.42)).normalized()):
        n = 0; o = p.copy()
        for k in range(300):
            h = T.ray_cast(o, d, 1000)
            if h[0] is None: break
            n += 1; o = h[0] + d * 2e-3
        v += n % 2
    return v >= 2
pv = [p for p in VO if abs(p.z - ZP) < 1e-5 and (p - c0).length < 60]
pv_out = [p for p in pv if TE.find_nearest(p, 0.3)[0] is None]
pmiss = [p for p in pv_out if TR.find_nearest(p, 1e-3)[0] is None]
pR = [p for p in VR if abs(p.z - ZP) < 0.01 and (p - c0).length < 60]
print('SEAT PLANE: original plane verts >0.3 mm from ear %d, not on recut surface %d; recut verts within 0.01 of plane %d, off-plane (1e-5..0.01) %d, above plane %d' % (len(pv_out), len(pmiss), len(pR), sum(1 for p in pR if 1e-5 < abs(p.z - ZP)), sum(1 for p in VR if ZP + 1e-5 < p.z < ZP + 0.005)))
# ---- fit: seat depth, walls, rim, exposure (both heads)
def fit(T, Vh, polys, label):
    seat = {}; walls = []; rim = []
    for p in polys:
        c = p.center
        if (c - c0).length > 55: continue
        h = TE.find_nearest(c, 0.8)
        if h[0] is None: continue
        g = (c - h[0]).length * (1 if (c - h[0]).dot(h[1]) >= 0 else -1)
        if p.normal.dot(h[1]) > -0.7: continue
        if p.normal.dot(NV) < -0.995: k = round(c.dot(NV), 3); seat[k] = seat.get(k, 0) + p.area
        else: walls.append((c.z, c.y, g))
    W_ = np.array(walls)
    print('FIT %-8s seat faces by h: %s' % (label, {k: round(v, 1) for k, v in sorted(seat.items()) if v > 2}))
    for z0 in range(185, 262, 8):
        k = (W_[:, 0] >= z0) & (W_[:, 0] < z0 + 8)
        if k.sum(): print('      walls z%3d n%4d gap p5 %.3f med %.3f p95 %.3f' % (z0, k.sum(), *np.percentile(W_[k, 2], [5, 50, 95])))
    return W_
fit(TO, VO, O.data.polygons, 'original'); fit(TR, VR, pl, 'recut')
# rim gap / exposure by region: ear surface samples outside head
ec = [(M @ p.center, p.area) for p in E.data.polygons]
def expo(T):
    out = {'front': [0, 0], 'lower': [0, 0], 'back': [0, 0], 'top': [0, 0]}
    for c, a in ec:
        if (c - c0).length > 60: continue
        reg = 'top' if c.z > 252 else ('lower' if c.z < 215 else ('front' if c.y < -25 else 'back'))
        ins = inside(T, c); out[reg][0] += a; out[reg][1] += a * (not ins)
    return out
eo, er = expo(TO), expo(TR)
print('EXPOSURE ear area outside head (mm2) original vs recut:', {k: (round(eo[k][1], 1), round(er[k][1], 1)) for k in eo})
# glue-seat separation along N (ear A @322.22 vs head seat)
print('GLUE-SEAT: ear glue face A h=322.220, pad top B h=322.369; recut seat level above -> separation A-to-seat = seat-322.220')
# locating top vs hat (unchanged objects)
for hn in ['V5_HatRest', '_TMP_Hat_GreenCurve']:
    H = bpy.data.objects[hn]; TH = BVHTree.FromPolygons(W(H), [tuple(p.vertices) for p in H.data.polygons])
    ds = []
    for p in E.data.polygons:
        if (M.to_3x3() @ p.normal).z > 0.999 and (M @ p.center).z > 265.9:
            h = TH.ray_cast(M @ p.center + Vector((0, 0, -0.01)), Vector((0, 0, 1)), 20)
            if h[0] is not None: ds.append(h[3] - 0.01)
    print('LOCATING TOP z265.95 -> %s clearance n%d min %.3f med %.3f max %.3f' % (hn, len(ds), min(ds), np.median(ds), max(ds)))
