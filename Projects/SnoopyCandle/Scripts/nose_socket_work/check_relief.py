# Read-only checks on _NoseRecut: seat depth, nose/key fit, crossings, slivers, degenerates (vs sealed + original baselines).
import bpy, bmesh, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)
def fr(p): p = np.array(p) - cen; return np.array([p @ u, p @ w, p @ n])
def to3(x, y, z): return Vector(cen + x * u + y * w + z * n)
nV = Vector(n); C3 = Vector(cen)
def wbm(name):
    o = bpy.data.objects[name]; b = bmesh.new(); b.from_mesh(o.data); b.transform(o.matrix_world); b.normal_update(); return b
def tree(b): return BVHTree.FromBMesh(b)
HN = {"recut": "_TMP_Head_V5SmoothEyes_NoseRecut", "relief": "_TMP_Head_V5SmoothEyes_NoseRelief", "orig": "_TMP_Head_V5SmoothEyes_EyesMirrorClean"}
B = {k: wbm(v) for k, v in HN.items()}; T = {k: tree(b) for k, b in B.items()}
nose = wbm("_TMP_V5_PlushNose_BackSmooth"); TN = tree(nose)
keys = {k: wbm(k) for k in ["V5_GlueKey12", "V5_GlueKey13"]}
# 1 seat: rays from nose back plane (z=-0.3, in nose) along +n -> first head hit z; grid in nose flat outline, skipping pockets
KB = []
for kb in keys.values():
    Q = np.array([fr(v.co) for v in kb.verts]); KB.append((Q[:, 0].min() - 1, Q[:, 0].max() + 1, Q[:, 1].min() - 1, Q[:, 1].max() + 1))
flat = [f for f in nose.faces if abs(f.normal.dot(nV) - 1) < 1e-4 and abs(fr(f.calc_center_median())[2]) < 1e-3]
FT = BVHTree.FromPolygons([v.co.copy() for v in nose.verts], [[v.index for v in f.verts] for f in flat]) if flat else None
nose.verts.index_update()
FT = BVHTree.FromPolygons([v.co.copy() for v in nose.verts], [[v.index for v in f.verts] for f in flat])
for name in ["recut", "relief"]:
    zs = []
    for x in np.arange(-15, 15, 0.5):
        for y in np.arange(-12, 12, 0.5):
            if any(a < x < b and c < y < d for a, b, c, d in KB): continue
            p = to3(x, y, -0.3)
            if FT.ray_cast(p, nV, 0.6)[0] is None: continue   # not over nose flat back
            h = T[name].ray_cast(to3(x, y, -2.0), nV, 10)
            zs.append(fr(h[0])[2] if h[0] else np.nan)
    zs = np.array(zs)
    print("SEAT %-6s samples %d | head surface z under nose back: median %.4f p1 %.4f p99 %.4f | |z|<0.01: %.1f%%" % (name, len(zs), np.nanmedian(zs), np.nanpercentile(zs, 1), np.nanpercentile(zs, 99), 100 * np.mean(np.abs(zs) < 0.01)))
# 2 nose vs head: nose surface points inside recut head (penetration) and gap to head along nose normal
def inside(tr, p):
    # ray parity along 3 directions (majority) + nearest distance
    votes = 0
    for dv in (Vector((0.123, 0.981, 0.149)), Vector((-0.7, 0.1, 0.707)), Vector((0.3, -0.5, -0.81))):
        dv.normalize(); org = p.copy(); k = 0
        for _ in range(50):
            h = tr.ray_cast(org + dv * 1e-5, dv, 1000)
            if h[0] is None: break
            k += 1; org = h[0]
        votes += k % 2
    h = tr.find_nearest(p); return votes >= 2, (h[3] if h[0] else 9)
nose.normal_update()
for name in ["recut", "relief"]:
    pen = []; gaps = []
    for v in nose.verts:
        z = fr(v.co)[2]
        if not (-6 < z < -0.02): continue
        h = T[name].ray_cast(v.co - v.normal * 1e-4, v.normal, 2.0)   # start just inside nose surface, go outward into head
        if h[0] is None: continue
        if h[1].dot(v.normal) > 0: pen.append((round(h[3] - 1e-4, 4), tuple(np.round(fr(v.co), 2))))   # leaving head material => nose vert inside head
        elif h[3] < 0.2: gaps.append(h[3] - 1e-4)
    gaps = np.array(gaps)
    print("NOSE %-6s wall verts facing socket: %d | in head material: %d (max depth %.4f) | gap p5 %.4f p50 %.4f p95 %.4f" % (name, len(gaps) + len(pen), len(pen), max([p[0] for p in pen] or [0]), *np.percentile(gaps, [5, 50, 95])))
    if pen: print("     inside:", sorted(pen, reverse=True)[:6])
    print("     crossing tri pairs nose x head:", len(TN.overlap(T[name])))
# 3 keys
for kn, kb in keys.items():
    TK = tree(kb)
    for name in ["recut", "relief"]:
        Q = np.array([fr(v.co) for v in kb.verts])
        # clearance from key verts/faces to head
        dmin = min(T[name].find_nearest(v.co)[3] for v in kb.verts)
        ov = len(TK.overlap(T[name]))
        # floor gap: ray from key back face center along +n
        kc = Vector(np.array([v.co for v in kb.verts]).mean(0)); kb_back = max(Q[:, 2])
        h = T[name].ray_cast(to3(Q[:, 0].mean(), Q[:, 1].mean(), kb_back - 0.01), nV, 5)
        # side gaps: rays from key center plane z=2.4 along +-u, +-w
        sg = []
        for dv in (u, -u, w, -w):
            dd = Vector(dv); org = to3(Q[:, 0].mean(), Q[:, 1].mean(), 2.4)
            hk = TK.ray_cast(org, dd, 10); hh = T[name].ray_cast(org, dd, 10)
            sg.append((hh[3] - hk[3]) if hk[0] and hh[0] else float('nan'))
        if ov and name == "relief":
            kb.faces.ensure_lookup_table(); B[name].faces.ensure_lookup_table()
            for a_, b_ in TK.overlap(T[name])[:5]:
                fh = B[name].faces[b_]; print("     key x head face at", tuple(np.round(fr(fh.calc_center_median()), 3)), "area %.5f" % fh.calc_area())
        print("KEY %s %-6s crossings %d | min dist %.3f | floor gap %.3f | side gaps (+u,-u,+w,-w) %s" % (kn, name, ov, dmin, (h[3] - 0.01) if h[0] else float('nan'), np.round(sg, 3)))
# 4 local mesh quality within 24 mm of nose: crossings, slivers, degenerates
def q(f):
    a = f.calc_area(); L = max(e.calc_length() for e in f.edges); return 4 * a / (math.sqrt(3) * L * L) if L > 0 else 0
for name in ["recut", "relief"]:
    b = B[name]
    LF = [f for f in b.faces if (f.calc_center_median() - C3).length < 24]
    LV = list({v for f in LF for v in f.verts}); ix = {v: i for i, v in enumerate(LV)}
    tr = BVHTree.FromPolygons([v.co.copy() for v in LV], [[ix[v] for v in f.verts] for f in LF])
    cr = [(i, j) for i, j in tr.overlap(tr) if i < j and not set(LF[i].verts) & set(LF[j].verts)]
    qs = np.array([q(f) for f in LF])
    flips = sum(1 for e in {e for f in LF for e in f.edges} if len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < -0.5)
    print("QUAL %-6s faces %d | crossings %d | slivers q<0.02 %d (q<0.1 %d) | degenerate area<1e-6 %d | folds>120deg %d" % (name, len(LF), len(cr), (qs < 0.02).sum(), (qs < 0.1).sum(), sum(f.calc_area() < 1e-6 for f in LF), flips))
    if name == "relief":
        for i, j in cr[:10]:
            c = fr(LF[i].calc_center_median()); print("   crossing at phi %.0f rho %.2f z %.2f" % (math.degrees(math.atan2(c[1], c[0])), math.hypot(c[0], c[1]), c[2]))
        sl = [f for f, qq in zip(LF, qs) if qq < 0.02]
        import collections
        cnt = collections.Counter()
        for f in sl:
            c = fr(f.calc_center_median()); zone = "floor" if abs(c[2]) < 0.01 else ("pocket" if c[2] > 0.01 else ("wall(in nose)" if TN.find_nearest(f.calc_center_median())[3] < 0.01 else "skin"))
            cnt[zone] += 1
        print("   slivers by zone:", dict(cnt))


# gap nose wall -> head wall (relief): nose verts with z in (-6, -0.02), not on floor, distance to head by depth band
for name in ["recut", "relief"]:
    b2 = bmesh.new(); b2.from_mesh(bpy.data.objects[HN[name]].data); t2 = BVHTree.FromBMesh(b2)
    rows = []
    for v in nose.verts:
        z = fr(v.co)[2]
        if -6 < z < -0.02:
            h = t2.find_nearest(v.co); rows.append((z, h[3]))
    R_ = np.array(rows); b2.free()
    sock = R_[R_[:, 1] < 0.1]
    print("GAP %-6s nose wall verts touching/near socket (<0.1): %d | dist p5 %.4f p50 %.4f p95 %.4f max %.4f | exact contact <0.002: %d" % (name, len(sock), *np.percentile(sock[:, 1], [5, 50, 95]), sock[:, 1].max(), (sock[:, 1] < 0.002).sum()))

for b in list(B.values()) + [nose] + list(keys.values()): b.free()
