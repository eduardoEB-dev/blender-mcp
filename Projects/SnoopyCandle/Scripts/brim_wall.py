# Brim wall + tongue (2026-11-15, user: flat wall at brim root, very minor intrusion into hat, no supports).
# Run after Seam Cut preview PlushHat -> PlushBrim (_SC_Piece = brim, _SC_Rest = hat, _SC_Cutter) and brim_wall_curves.py.
# Wall = ruled surface top crease -> underside line. Only a slab (WP brim side / WM hat side) round the wall changes owner;
# elsewhere Seam Cut field decides. Tongue on brim, D deep, 45 deg chamfers, into hat pocket (+CLR).
# brim = PlushHat ∩ ((cutter − Wm) ∪ Wp ∪ Tg);  hat = PlushHat − ((cutter − Wm) ∪ Wp ∪ Tgc).  Rerun-safe.
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
RUL = globals().get("BW_RULINGS", r"C:\Users\eduar\AppData\Local\Temp\claude\7403c20d23d06083\378d78bb-8448-4f4c-9061-831fb05b10c1\scratchpad\brim_rulings.npz")
WP = globals().get("BW_WP", 6.0); WM = globals().get("BW_WM", 8.0)
D = globals().get("BW_D", 1.0); EDGE = globals().get("BW_EDGE", 1.0); CLR = globals().get("BW_CLR", 0.1); MINL = globals().get("BW_MINL", 4.5)
H = bpy.data.objects["PlushHat"]; po = bpy.data.objects["_SC_Piece"]; ro = bpy.data.objects["_SC_Rest"]; cu = bpy.data.objects["_SC_Cutter"]
assert H.mode == 'OBJECT'
out = []
for ob in (po, ro):
    k = "_SC_bak_" + ob.name
    if k in bpy.data.meshes:
        old = ob.data; ob.data = bpy.data.meshes[k].copy(); assert ob.data != old; bpy.data.meshes.remove(old)
    else:
        b = ob.data.copy(); b.name = k; b.use_fake_user = True
d = np.load(RUL); T0, B0 = d["T"], d["B"]
# uniform resample of ruling sequence (DTW path repeats endpoints)
mid = (T0 + B0) / 2; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]
M = int(s[-1] / 0.4); t = np.linspace(0, s[-1], M)
T = np.c_[[np.interp(t, s, T0[:, j]) for j in range(3)]].T; B = np.c_[[np.interp(t, s, B0[:, j]) for j in range(3)]].T
# trim: L tip (rulings < MINR long -> spikes) and R tail (loop wraps back along x~280 beside earflap = hat underside, not brim)
TAILY = globals().get("BW_TAILY", -9.0); MINR = globals().get("BW_MINR", 1.5)
Lr = np.linalg.norm(B - T, axis=1); my = (T[:, 1] + B[:, 1]) / 2
i0 = int(np.argmax(Lr > MINR)); i1 = int(np.argmax((my >= TAILY) & (np.arange(M) > M // 2))) - 1
T, B, t = T[i0:i1 + 1], B[i0:i1 + 1], t[i0:i1 + 1]; M = len(T)
R = B - T; L = np.linalg.norm(R, axis=1); rh = R / np.maximum(L, 1e-6)[:, None]
tg = np.gradient(T, axis=0) + np.gradient(B, axis=0); n = np.cross(tg, R)
n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
ok = L > 1.0
for i in range(M):                                   # tips: copy nearest good normal
    if not ok[i]: n[i] = n[np.flatnonzero(ok)[np.argmin(np.abs(np.flatnonzero(ok) - i))]]
for _ in range(10): n[1:-1] = (n[:-2] + 2 * n[1:-1] + n[2:]) / 4
n /= np.linalg.norm(n, axis=1)[:, None]
# orient: brim side = +n (more brim-skin verts there)
Mh = H.matrix_world
Hb0 = BVHTree.FromPolygons([tuple(Mh @ v.co) for v in H.data.vertices], [tuple(p.vertices) for p in H.data.polygons])
BV = np.array([tuple(Mh @ v.co) for v in bpy.data.meshes["_SC_bak__SC_Piece"].vertices])
BV = BV[[Hb0.find_nearest(Vector(p))[3] < 0.02 for p in BV]]          # brim SKIN only (cut face bulges into hat)
kd = KDTree(len(BV)); [kd.insert(Vector(p), i) for i, p in enumerate(BV)]; kd.balance()
mc = (T + B) / 2
sc_ = np.array([len(kd.find_range(Vector(m + 3 * nn), 3.0)) - len(kd.find_range(Vector(m - 3 * nn), 3.0)) for m, nn in zip(mc, n)], float)
sc_ = np.convolve(np.r_[[sc_[0]] * 7, sc_, [sc_[-1]] * 7], np.ones(15) / 15, 'valid')
flip = sc_ < 0; n[flip] = -n[flip]
for _ in range(5): n[1:-1] = (n[:-2] + 2 * n[1:-1] + n[2:]) / 4
n /= np.linalg.norm(n, axis=1)[:, None]
out.append(f"trim i0 {i0} i1 {i1} (end mid {((T[-1]+B[-1])/2).round(1).tolist()}); rulings {M}, len {L.min():.1f}..{L.max():.1f} med {np.median(L):.1f}, flipped {flip.sum()} (runs at i {np.flatnonzero(np.diff(flip.astype(int))!=0).tolist()}), weak score {(np.abs(sc_)<2).sum()}")
def sweep(name, secs):
    """secs: (M,k,3) cross-section rings along i -> closed solid (end caps)."""
    bm = bmesh.new(); k = secs.shape[1]
    vs = [[bm.verts.new(tuple(p)) for p in sec] for sec in secs]
    for i in range(len(secs) - 1):
        for j in range(k):
            a, b2, c2, d2 = vs[i][j], vs[i][(j + 1) % k], vs[i + 1][(j + 1) % k], vs[i + 1][j]
            bm.faces.new((a, b2, c2)); bm.faces.new((a, c2, d2))
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
# slabs: wall extended 1 mm past T and B along ruling so it fully crosses the solid near creases
Te = T - rh * 1.0; Be = B + rh * 1.0
dz = np.array([0, 0, -6.0])                          # both slabs run straight down past the underside line (air below) -> no slivers
Wp = sweep("_BW_wp", np.stack([Te, Be, Be + dz, Be + dz + WP * n, Te + WP * n], 1))
Wm = sweep("_BW_wm", np.stack([Te, Te - WM * n, Be + dz - WM * n, Be + dz, Be], 1))
# tongue (hat side), only where wall tall enough; depth ramps 45 deg at run ends
good = L >= MINL
dep = np.zeros(M)
idx = np.flatnonzero(good)
runs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1) if len(idx) else []
run = max(runs, key=len) if runs else np.array([], int)
if len(run) > 10:
    sr = s_run = t[run] - t[run[0]]; span = s_run[-1]
    dep[run] = np.clip(np.minimum(s_run - 1.0, span - 1.0 - s_run), 0, D)   # 1 mm flat start, then 45 deg ramp to D
def tongue(name, g):
    i0, i1 = run[0], run[-1]
    secs = []
    for i in range(i0, i1 + 1):
        dd = max(dep[i], 0.02) + (g if dep[i] > 0 else 0.0) + 0.0
        a = EDGE - g; b = L[i] - EDGE + g
        p1 = T[i] + rh[i] * a; p4 = T[i] + rh[i] * b
        p2 = T[i] + rh[i] * (a + dd) - n[i] * dd; p3 = T[i] + rh[i] * (b - dd) - n[i] * dd
        secs.append([p1 + 0.3 * n[i], p1, p2, p3, p4, p4 + 0.3 * n[i]])
    return sweep(name, np.array(secs))
Tg = tongue("_BW_tg", 0.0); Tgc = tongue("_BW_tgc", CLR)
out.append(f"tongue: rulings {len(run)} ({t[run[-1]]-t[run[0]]:.1f} mm), depth max {dep.max():.2f}, wall len in run {L[run].min():.1f}..{L[run].max():.1f}")
def boolean(ob, cut, op):
    m = ob.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = cut; m.solver = "MANIFOLD"
    bpy.context.view_layer.update()
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); nm = bpy.data.meshes.new_from_object(ev); old = ob.data
    ob.modifiers.clear(); ob.data = nm; assert ob.data == nm; bpy.data.meshes.remove(old)
def dup(src, name):
    ob = bpy.data.objects.new(name, src.data.copy()); ob.matrix_world = src.matrix_world; bpy.context.scene.collection.objects.link(ob); return ob
X1 = dup(cu, "_BW_X1"); boolean(X1, Wm, 'DIFFERENCE'); boolean(X1, Wp, 'UNION')
X2 = dup(X1, "_BW_X2"); boolean(X1, Tg, 'UNION'); boolean(X2, Tgc, 'UNION')
TB = globals().get("BW_TAILBOX", (266.0, 300.0, TAILY, 30.0))        # R tail strip -> hat
tb = sweep("_BW_tail", np.array([[[TB[0], TB[2], z], [TB[1], TB[2], z], [TB[1], TB[3], z], [TB[0], TB[3], z]] for z in (240.0, 285.0)]))
boolean(X1, tb, 'DIFFERENCE'); boolean(X2, tb, 'DIFFERENCE'); bpy.data.objects.remove(tb)
Br = dup(H, "_BW_brim"); boolean(Br, X1, 'INTERSECT')
Ht = dup(H, "_BW_hat"); boolean(Ht, X2, 'DIFFERENCE')
for ob in (Wp, Wm, Tg, Tgc, X1, X2): bpy.data.objects.remove(ob)
def biggest(me):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen = set(); comps = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; comp = []; seen.add(v.index)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        comps.append(comp)
    comps.sort(key=len); rem = [len(cm) for cm in comps[:-1]]
    big = [(len(cm), np.array([tuple(Mh @ v.co) for v in cm]).mean(0).round(1).tolist()) for cm in comps[:-1] if len(cm) > 30]
    for cm in comps[:-1]: bmesh.ops.delete(bm, geom=cm, context='VERTS')
    bad = sum(1 for e in bm.edges if not e.is_manifold); vol = bm.calc_volume()
    bm.to_mesh(me); bm.free(); return rem, big, bad, vol
sc = Mh.to_scale()[0] ** 3
# loose slivers at wall/underside line are ~0 volume (brim+hat = source - tongue clearance): dropped by biggest()
for src, dst, nm in ((Br, po, "brim"), (Ht, ro, "hat")):
    rem, big, bad, vol = biggest(src.data)
    old = dst.data; dst.data = src.data; assert dst.data == src.data; bpy.data.meshes.remove(old)
    out.append(f"{nm}: {len(dst.data.vertices)} v, loose {len(rem)} (big {big}), bad {bad}, vol {vol*sc/1000:.2f} cm3")
for ob in (Br, Ht): bpy.data.objects.remove(ob)
# skin that changed owner vs Seam Cut, and how far from the wall it is (earflap grab check)
def wv(me): return np.array([tuple(Mh @ v.co) for v in me.vertices])
Hb = BVHTree.FromPolygons([tuple(Mh @ v.co) for v in H.data.vertices], [tuple(p.vertices) for p in H.data.polygons])
def skin_tris(me):
    me.calc_loop_triangles(); V = wv(me); Tr = np.array([lt.vertices[:] for lt in me.loop_triangles]); C = V[Tr].mean(1)
    sk = np.array([Hb.find_nearest(Vector(c))[3] < 0.02 for c in C]); return C[sk]
old_b = skin_tris(bpy.data.meshes["_SC_bak__SC_Piece"]); new_b = skin_tris(po.data)
ko = KDTree(len(old_b)); [ko.insert(Vector(p), i) for i, p in enumerate(old_b)]; ko.balance()
kn = KDTree(len(new_b)); [kn.insert(Vector(p), i) for i, p in enumerate(new_b)]; kn.balance()
gained = np.array([p for p in new_b if ko.find(Vector(p))[2] > 0.3]); lost = np.array([p for p in old_b if kn.find(Vector(p))[2] > 0.3])
WL = np.vstack([T, B]); kw = KDTree(len(WL)); [kw.insert(Vector(p), i) for i, p in enumerate(WL)]; kw.balance()
for nm, P in (("brim gained skin", gained), ("brim lost skin", lost)):
    if len(P): dw = np.array([kw.find(Vector(p))[2] for p in P]); out.append(f"{nm}: {len(P)} tris, dist from wall edge max {dw.max():.1f} p95 {np.percentile(dw,95):.1f}" + (f"  far(>3mm) at {P[dw>3].mean(0).round(1).tolist()} n{(dw>3).sum()}" if (dw > 3).any() else ""))
    else: out.append(f"{nm}: 0")
print("\n".join(out))
