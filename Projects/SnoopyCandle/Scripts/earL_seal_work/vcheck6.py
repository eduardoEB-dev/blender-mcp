# Live Blender READ-ONLY: full check of a cutter (CUT). Bounded self-crossing test: spatial cells (CELL mm, margin), per-cell BVH self-overlap,
# numpy filter of pairs sharing a vertex, exact segment-triangle test on the remaining candidates. Plus shell/winding/degenerate/seat/pad/
# wall clearance (upper + lower spots of original socket)/rim deviation/crop-cap clearance.
import bpy, bmesh, time, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
SD = r'G:/Blender/blender-mcp/Projects/SnoopyCandle/Scripts/earL_seal_work/'
CUT = globals().get('CUT', '_TMP_CUT_EarL_v6'); CELL = float(globals().get('CELL', 6.0)); MARG = 0.6
N0 = Vector((0.9117, 0.3618, -0.1949)).normalized(); n0 = np.array(N0); HS = 322.369; HA = 322.220
t0 = time.time()
C = bpy.data.objects[CUT]; me = C.data; me.calc_loop_triangles()
V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
Mw = np.array(C.matrix_world); V = V @ Mw[:3, :3].T + Mw[:3, 3]
T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
P = V[T]; e0 = P[:, 1] - P[:, 0]; e1 = P[:, 2] - P[:, 0]; cr = np.cross(e0, e1); area = np.linalg.norm(cr, axis=1) / 2
L = np.stack([np.linalg.norm(P[:, 1] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 1], axis=1), np.linalg.norm(P[:, 0] - P[:, 2], axis=1)], 1)
def angs(P):
    out = []
    for k in range(3):
        a = P[:, (k + 1) % 3] - P[:, k]; b = P[:, (k + 2) % 3] - P[:, k]
        out.append(np.degrees(np.arccos(np.clip((a * b).sum(1) / np.maximum(np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1), 1e-30), -1, 1))))
    return np.min(out, axis=0)
ma = angs(P)
print('[%s] tris %d | degenerate: area<1e-8 %d, area<1e-6 %d, edge<1e-5 %d | min angle <0.1 deg %d, <1 deg %d (min %.4f) | max edge %.3f' % (CUT, len(T), (area < 1e-8).sum(), (area < 1e-6).sum(), (L.min(1) < 1e-5).sum(), (ma < 0.1).sum(), (ma < 1).sum(), ma.min(), L.max()))
lowA = np.nonzero(ma < 1)[0]
if len(lowA):
    cen = P[lowA].mean(1); h = cen @ n0
    print('   thin tris (<1 deg) by location: on seat cap h=322.369: %d, on seat side walls (h 322.20-322.369): %d, crop caps (x=383 or z=260.62): %d, other: %d' % (
        (np.abs(h - HS) < 1e-3).sum(), ((h > 322.199) & (h < HS - 1e-3)).sum(), ((np.abs(cen[:, 0] - 383) < 1e-3) | (np.abs(cen[:, 2] - 260.62) < 1e-3)).sum(), ((np.abs(h - HS) >= 1e-3) & ~((h > 322.199) & (h < HS - 1e-3)) & ~((np.abs(cen[:, 0] - 383) < 1e-3) | (np.abs(cen[:, 2] - 260.62) < 1e-3))).sum()))
# shells / winding (bmesh)
bm = bmesh.new(); bm.from_mesh(me); nc = 0; seen = set()
for v in bm.verts:
    if v in seen: continue
    nc += 1; st = [v]; seen.add(v)
    while st:
        x = st.pop()
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); st.append(y)
print('TOPOLOGY shells %d nonmanifold %d open %d winding %d volume %.1f | %.0fs' % (nc, sum(1 for e in bm.edges if not e.is_manifold), sum(1 for e in bm.edges if e.is_boundary), sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous), bm.calc_volume(signed=True), time.time() - t0))
bm.free()
# bounded self-crossing test
lo = P.min(1); hi = P.max(1); gmin = V.min(0); cells = np.floor((P.mean(1) - gmin) / CELL).astype(int)
keys = np.unique(cells, axis=0); cand = set(); npairs = 0
for k in keys:
    c0 = gmin + k * CELL - MARG; c1 = gmin + (k + 1) * CELL + MARG
    sel = np.nonzero(np.all(hi >= c0, 1) & np.all(lo <= c1, 1))[0]
    if len(sel) < 2: continue
    uv, inv = np.unique(T[sel].ravel(), return_inverse=True)
    bvh = BVHTree.FromPolygons([Vector(p) for p in V[uv]], inv.reshape(-1, 3).tolist(), all_triangles=True)
    pr = bvh.overlap(bvh)
    if not pr: continue
    pr = np.array(pr); pr = pr[pr[:, 0] < pr[:, 1]]; npairs += len(pr)
    gi, gj = sel[pr[:, 0]], sel[pr[:, 1]]
    ti, tj = T[gi], T[gj]
    share = (ti[:, :, None] == tj[:, None, :]).any(axis=(1, 2))
    for a, b in zip(gi[~share], gj[~share]): cand.add((int(a), int(b)))
real = []
for a, b in cand:
    hit = None
    for fa, fb in ((a, b), (b, a)):
        tb = [Vector(p) for p in P[fb]]; va = [Vector(p) for p in P[fa]]
        for k in range(3):
            s0, s1 = va[k], va[(k + 1) % 3]; dd = s1 - s0; Ln = dd.length
            if Ln < 1e-9: continue
            q = intersect_ray_tri(tb[0], tb[1], tb[2], dd / Ln, s0, True)
            if q is not None and 1e-6 < (q - s0).length < Ln - 1e-6 and min((q - t).length for t in tb) > 1e-5: hit = q; break
        if hit: break
    if hit: real.append((tuple(round(x, 2) for x in hit), round(float(area[a]), 6), round(float(area[b]), 6)))
print('SELF-CROSSINGS (cells %d, overlap pairs %d, non-adjacent candidates %d): %d %s | %.0fs' % (len(keys), npairs, len(cand), len(real), real[:8], time.time() - t0))
# seat / pad / glue
cn = cr / np.maximum(np.linalg.norm(cr, axis=1), 1e-30)[:, None]; up = (cn @ n0) > 0.995; hc = P.mean(1) @ n0
lv = {}
for h, a in zip(np.round(hc[up], 4), area[up]): lv[h] = lv.get(h, 0) + a
seat = {k: round(v, 1) for k, v in lv.items() if v > 1}
print('SEAT +N faces by level: %s; seat-plane vertex h range %.5f..%.5f' % (seat, (V @ n0)[np.abs(V @ n0 - HS) < 1e-3].min(), (V @ n0)[np.abs(V @ n0 - HS) < 1e-3].max()))
E = bpy.data.objects['V5_PlushEarL']; M = E.matrix_world.copy(); M.translation = Vector((220, 0, 0))
ea = []; eb = []
for p in E.data.polygons:
    n = M.to_3x3() @ p.normal
    if n.dot(N0) > 0.995:
        h = (M @ p.center).dot(N0)
        if abs(h - HA) < 0.03: ea.append(h)
        if abs(h - HS) < 0.01: eb.append(h)
print('GLUE: ear glue face A h p50 %.4f -> separation to cutter seat %.4f mm | pad top B h p50 %.4f -> pad-to-seat %.4f mm (flush)' % (np.median(ea), HS - np.median(ea), np.median(eb), HS - np.median(eb)))
# wall clearance spots + lower walls + rim + crop caps
TE = BVHTree.FromPolygons([M @ v.co for v in E.data.vertices], [tuple(p.vertices) for p in E.data.polygons])
TC = BVHTree.FromPolygons([Vector(p) for p in V], T.tolist(), all_triangles=True)
K = bpy.data.objects['_TMP_CUT_EarL']; TK = BVHTree.FromPolygons([K.matrix_world @ v.co for v in K.data.vertices], [tuple(p.vertices) for p in K.data.polygons])
O = bpy.data.objects['_TMP_Head_V5SmoothEyes_NoseRelief']; sock = np.load(SD + 's0.npz')['sock']
H = bpy.data.objects['_TMP_Head_V5_EarLSealed']; TH = BVHTree.FromPolygons([v.co for v in H.data.vertices], [tuple(p.vertices) for p in H.data.polygons])
rows = []
for p in O.data.polygons:
    if not sock[p.index] or p.normal.dot(N0) < -0.995: continue
    c = O.matrix_world @ p.center; h = TE.find_nearest(c, 1.0)
    if h[0] is None: continue
    q = TC.find_nearest(c, 1.0)
    if q[0] is None: continue
    he = TE.find_nearest(q[0], 1.0)
    if he[0] is None: continue
    rows.append((c.z, (c - h[0]).dot(h[1]), (q[0] - he[0]).dot(he[1])))
R = np.array(rows)
for lab, k in [('UPPER walls (orig gap > 0.10)', R[:, 1] > 0.10), ('LOWER/zero-gap walls (orig < 0.05)', R[:, 1] < 0.05)]:
    print('%-36s n %4d: original p50 %.3f | cutter p5 %.3f p50 %.3f p95 %.3f | |diff| p95 %.3f' % (lab, k.sum(), np.median(R[k, 1]), np.percentile(R[k, 2], 5), np.median(R[k, 2]), np.percentile(R[k, 2], 95), np.percentile(np.abs(R[k, 2] - R[k, 1]), 95)))
cen = P.mean(1); idx = np.nonzero((cen[:, 0] > 383.01) & (cen[:, 2] < 260.6))[0]
rim = [];
for i in idx[::7]:
    c = Vector(cen[i]); d = TH.find_nearest(c, 0.3)
    if d[0] is None: continue
    k_ = TK.find_nearest(c, 2.0)
    if k_[0] is not None: rim.append((c - k_[0]).dot(k_[1]))
rim = np.array(rim); print('RIM (cutter faces within 0.3 mm of sealed head skin = future rim, sampled): n %d deviation from exact ear (+out) p5 %.3f p50 %.3f p95 %.3f max %.3f' % (len(rim), np.percentile(rim, 5), np.median(rim), np.percentile(rim, 95), rim.max()))
capi = np.nonzero((np.abs(cen[:, 0] - 383) < 1e-3) | (np.abs(cen[:, 2] - 260.62) < 1e-3))[0]
dc = [TH.find_nearest(Vector(cen[i]), 5)[3] for i in capi[::5]]; dc = [x for x in dc if x is not None]
print('CROP CAPS (x=383, z=260.62): tris %d, min distance to sealed head %.3f mm | total %.0fs' % (len(capi), min(dc) if dc else 99, time.time() - t0))
