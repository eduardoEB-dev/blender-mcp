# READ-ONLY: check curve band on dup vs _precurve: per segment dihedral/residual, slivers, crossings, stitch, seat/eye fixed, seated hat overlap.
import bpy, bmesh, math, numpy as np, pickle
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import intersect_ray_tri
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
ZP = 259.62; ZT = 264.97
CP = [Vector(p) for p in pickle.load(open(SD + 'curve_applied.pkl', 'rb'))['curve_pts']]
TC = BVHTree.FromPolygons(CP + CP, [(i, i + 1, len(CP) + i) for i in range(len(CP) - 1)])
D = bpy.data.objects['_TMP_Head_V5_EarLSealed']; pre = bpy.data.meshes['_TMP_Head_V5_EarLSealed_precurve']
bm = bmesh.new(); bm.from_mesh(D.data); bp = bmesh.new(); bp.from_mesh(pre)
Xn = np.array([tuple(v.co) for v in bm.verts]); Xp = np.array([tuple(v.co) for v in bp.verts])
mv = np.linalg.norm(Xn - Xp, axis=1) if len(Xn) == len(Xp) else None
print('topology unchanged: %s; verts moved %d, max %.3f' % (len(Xn) == len(Xp), (mv > 1e-7).sum(), mv.max()))
seat = np.abs(Xp[:, 2] - ZP) < 1e-4; print('seat-plane verts moved max %.6f; flat-top verts moved max %.6f' % (mv[seat].max(), mv[Xp[:, 2] >= ZT].max()))
def T(n, M=None):
    o = bpy.data.objects[n]; M = M or o.matrix_world; return BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
TEy = [T('_TMP_V5_EyeL_SmoothJoin'), T('V5_EyeL_dome')]
eyev = [i for i, p in enumerate(Xp) if mv[i] > 1e-7 and any(t.find_nearest(Vector(tuple(p)), 1.5)[0] is not None for t in TEy)]
print('moved verts within 1.5 mm of eye: %d' % len(eyev))
def seg(p): return 'low left' if p[0] < 414.5 else ('middle' if p[0] < 418.5 else 'steep right')
def stats(b):
    out = {}
    for f in b.faces:
        c = f.calc_center_median()
        if TC.find_nearest(c, 1.5)[0] is None or all(abs(v.co.z - ZP) < 1e-4 for v in f.verts) or all(v.co.z >= ZT for v in f.verts): continue
        p = [v.co for v in f.verts]; ma = min(math.degrees((p[(k + 1) % len(p)] - p[k]).angle(p[k - 1] - p[k], 0)) for k in range(len(p)))
        s = seg(c); d = out.setdefault(s, {'dh': [], 'ma': [], 'on': []})
        d['ma'].append(ma)
        for e in f.edges:
            if len(e.link_faces) == 2:
                a = math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0))
                (d['on'] if TC.find_nearest((e.verts[0].co + e.verts[1].co) / 2, 0.02)[0] is not None else d['dh']).append(a)
    return out
s0, s1 = stats(bp), stats(bm)
for s in ('low left', 'middle', 'steep right'):
    a, b = s0.get(s), s1.get(s)
    if not b: continue
    print('%-11s off-curve dihedral p50 %.2f p95 %.2f max %.1f (before p95 %.2f max %.1f) | along-curve crease p50 %.1f | min angle <5 deg %d (min %.2f)' % (
        s, np.median(b['dh']), np.percentile(b['dh'], 95), max(b['dh']), np.percentile(a['dh'], 95), max(a['dh']), np.median(b['on']) if b['on'] else 0, sum(1 for x in b['ma'] if x < 5), min(b['ma'])))
# residual (dents) in band, off curve
V = [v for v in bm.verts if TC.find_nearest(v.co, 3.0)[0] is not None]; X = np.array([tuple(v.co) for v in V]); VN = np.array([tuple(v.normal) for v in V])
kd = KDTree(len(V))
for i, p in enumerate(X): kd.insert(p, i)
kd.balance(); res = {}
for i, v in enumerate(V):
    if TC.find_nearest(v.co, 1.5)[0] is None or TC.find_nearest(v.co, 0.15)[0] is not None or abs(v.co.z - ZP) < 1e-4 or v.co.z >= ZT: continue
    n = VN[i]; nb = [j for (_, j, _) in kd.find_range(X[i], 1.2) if VN[j] @ n > 0.7]
    if len(nb) < 8: continue
    t1 = np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(n, t1)
    Q = X[nb] - X[i]; x, y, z = Q @ t1, Q @ t2, Q @ n
    c, *_ = np.linalg.lstsq(np.c_[np.ones_like(x), x, y, x * x, x * y, y * y], z, rcond=None); res.setdefault(seg(X[i]), []).append(abs(c[0]))
print('RESIDUAL off-curve band verts:', {k: 'p50 %.3f p95 %.3f max %.3f' % (np.median(r), np.percentile(r, 95), max(r)) for k, r in res.items()})
# crossings in band
loc = [f for f in bm.faces if TC.find_nearest(f.calc_center_median(), 3.0)[0] is not None]; tris = []
for f in loc:
    p = [v.co for v in f.verts]
    for k in range(1, len(p) - 1): tris.append((p[0], p[k], p[k + 1], f))
Tb = BVHTree.FromPolygons([q for t in tris for q in t[:3]], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(tris))]); nx = 0
for i, j in Tb.overlap(Tb):
    if i >= j or tris[i][3] is tris[j][3] or set(tris[i][3].verts) & set(tris[j][3].verts): continue
    tb = tris[j][:3]; va = tris[i][:3]
    for k in range(3):
        a, b = va[k], va[(k + 1) % 3]; dd = b - a; Ln = dd.length
        if Ln < 1e-9: continue
        q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / Ln, a, True)
        if q is not None and 1e-6 < (q - a).length < Ln - 1e-6 and min((q - t).length for t in tb) > 1e-5: nx += 1; break
print('CROSSINGS within 3 mm of curve: %d' % nx)
for hn in ['_TMP_Hat_GreenCurve', 'V5_HatRest']:
    h = bpy.data.objects[hn]; Th = T(hn, Matrix.Identity(4) if hn == '_TMP_Hat_GreenCurve' else None)
    def pen(pts):
        out = []
        for p in pts:
            q = Th.find_nearest(p, 3.0)
            if q[0] is not None and (p - q[0]).dot(q[1]) < -1e-4: out.append((q[3], tuple(round(c, 2) for c in p)))
        return out
    sel = [i for i in range(len(Xn)) if mv[i] > 1e-7]
    a = pen([Vector(tuple(Xp[i])) for i in sel]); b = pen([Vector(tuple(Xn[i])) for i in sel])
    print('HAT %-20s (seated) moved head verts inside: before %d (max %.3f) | after %d (max %.3f) deepest at %s' % (hn, len(a), max([d for d, _ in a] or [0]), len(b), max([d for d, _ in b] or [0]), max(b)[1] if b else '-'))
bm.free(); bp.free()
