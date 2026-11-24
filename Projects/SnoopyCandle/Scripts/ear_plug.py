# Ear plug joint (2026-11-15). Run after Seam Cut preview (_SC_Piece/_SC_Rest/_SC_Cutter exist).
# Ear = PlushDog ∩ (cutter ∪ prism); head = PlushDog − (cutter ∪ prism+CLR).
# Prism = seam outline (plane fit, along n) from flat floor (DEPTH below deepest cut pt) out past cut face.
# -> flat glue face hidden inside head; ear plugs into pocket. Rerun-safe (restores _SC_bak_* meshes).
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
DEPTH = globals().get("EAR_DEPTH", 1.0)   # floor below deepest cut-face point (mm)
CLR = globals().get("EAR_CLR", 0.1)       # head pocket clearance (walls + floor)
SCALE = globals().get("EAR_SCALE", 1.0)   # plug height factor (1.0 = floor 1 mm under deepest cut pt). 0.5 tried 2026-11-15, user rejected (top caved)
INSET = globals().get("EAR_INSET", 0.0)
ZT = globals().get("EAR_ZT", 177.0)     # flat horizontal ear top (print face, user 2026-11-15); ear above -> head
OVER = globals().get("EAR_OVER", 0.4)    # max ear skin allowed past seam (mm) before local inset kicks in   # 1.5 left a curved cut-face band round the flat face (user: wants just flat) -> 0 + ZCLIP
O = bpy.data.objects["PlushDog"]; po = bpy.data.objects["_SC_Piece"]; ro = bpy.data.objects["_SC_Rest"]; cu = bpy.data.objects["_SC_Cutter"]
assert O.mode == 'OBJECT'
out = []
for ob in (po, ro):
    k = "_SC_bak_" + ob.name
    if k in bpy.data.meshes:
        old = ob.data; ob.data = bpy.data.meshes[k].copy(); assert ob.data != old; bpy.data.meshes.remove(old)
    else:
        b = ob.data.copy(); b.name = k; b.use_fake_user = True
def wverts(ob, mat=None):
    me = ob.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    M = np.array(mat or ob.matrix_world); return v @ M[:3, :3].T + M[:3, 3]
def tris(me):
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', t); return t.reshape(-1, 3)
OW = wverts(O)
RW = wverts(ro, O.matrix_world); RT = tris(ro.data)
cen = RW[RT].mean(1)
CU = wverts(cu); cbvh = BVHTree.FromPolygons([tuple(p) for p in CU], [tuple(x) for x in tris(cu.data)])
far = np.array([cbvh.find_nearest(Vector(p))[3] for p in cen]) < 0.02   # rest faces on cutter = hidden cut face
cutv = np.zeros(len(RW), bool); cutv[RT[far].ravel()] = True
skinv = np.zeros(len(RW), bool); skinv[RT[~far].ravel()] = True
loop = RW[cutv & skinv]; CW = RW[cutv]
c = loop.mean(0); u, s, vt = np.linalg.svd(loop - c); n = vt[2]
if (CU.mean(0) - c) @ n < 0: n = -n
e1 = vt[0]; e2 = np.cross(n, e1)
out.append(f"loop {len(loop)} v, plane rms {s[2]/np.sqrt(len(loop)):.2f}, n {np.round(n,3).tolist()}, cut face {far.sum()} tris")
# star-shaped outline: max radius per angle bin
A = (loop - c) @ e1; B = (loop - c) @ e2; ca, cb = A.mean(), B.mean()
ang = np.arctan2(B - cb, A - ca); rad = np.hypot(A - ca, B - cb)
NB = 360; bins = ((ang + np.pi) / (2 * np.pi) * NB).astype(int) % NB
R = np.full(NB, np.nan)
for i in range(NB):
    m = bins == i
    if m.any(): R[i] = rad[m].max()
ok = ~np.isnan(R); idx = np.arange(NB)
R = np.interp(idx, np.r_[idx[ok] - NB, idx[ok], idx[ok] + NB], np.r_[R[ok], R[ok], R[ok]])
R = np.convolve(np.r_[R[-2:], R, R[:2]], np.ones(5) / 5, 'valid')  # light smooth
th = (idx + 0.5) / NB * 2 * np.pi - np.pi
out.append(f"outline r {R.min():.1f}..{R.max():.1f}, empty bins {int((~ok).sum())}")
dC = (CW - c) @ n
TOP = dC.max() + 0.5; D0 = TOP - (TOP - (dC.min() - DEPTH)) * SCALE
out.append(f"cut face depth {dC.min():.2f}..{dC.max():.2f} -> floor {D0:.2f}, top {TOP:.2f}, plug {TOP-D0:.1f}")
EZ = np.array([0, 0, 1.0]) - n[2] * n; EZ /= np.linalg.norm(EZ)
# 2D outline (e1,e2). Top arc (shallow, <45 deg) replaced by vertical walls up past flat top -> no overhang under top face
PT = np.c_[ca + R * np.cos(th), cb + R * np.sin(th)]
ez2 = np.array([EZ @ e1, EZ @ e2]); ez2 /= np.linalg.norm(ez2); ew2 = np.array([-ez2[1], ez2[0]])
U2d = PT @ ez2; W2d = PT @ ew2; K = len(PT); t0 = int(np.argmax(U2d)); WIN = 3
def walk(step):
    i = t0
    for _ in range(K // 2):
        j = (i + step * WIN) % K
        if abs(U2d[j] - U2d[i]) >= abs(W2d[j] - W2d[i]): return i
        i = (i + step) % K
    return i
ia = walk(-1); ib = walk(+1)
UH = U2d.max() + 15.0
seq = [(ib + k) % K for k in range((ia - ib) % K + 1)]   # ib -> round the bottom -> ia
POLY = np.array([PT[k] for k in seq] + [PT[ia] + (UH - U2d[ia]) * ez2, PT[ib] + (UH - U2d[ib]) * ez2])
out.append(f"top arc replaced: w {W2d[ia]:.1f}..{W2d[ib]:.1f}, arc low point {min(U2d[ia],U2d[ib])-U2d.max():.1f} below top")
def offset(P, g):
    if np.all(np.asarray(g) == 0): return P
    nx = np.roll(P, -1, 0) - np.roll(P, 1, 0); nrm = np.c_[nx[:, 1], -nx[:, 0]]; nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    if area < 0: nrm = -nrm
    return P + nrm * g
def prism(name, grow, floor, top=None):
    top = TOP if top is None else top
    P2 = offset(POLY, float(np.max(grow)))
    bm = bmesh.new()
    def ring(d): return [bm.verts.new(Vector(c + a_ * e1 + b_ * e2 + d * n)) for a_, b_ in P2]
    lo = ring(floor); hi = ring(top); NP = len(P2)
    for i in range(NP):
        j = (i + 1) % NP; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
def boolean(ob, cut, op):
    m = ob.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = cut; m.solver = "MANIFOLD"
    bpy.context.view_layer.update()
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); nm = bpy.data.meshes.new_from_object(ev); old = ob.data
    ob.modifiers.clear(); ob.data = nm; assert ob.data == nm; bpy.data.meshes.remove(old)
def dup(src, name):
    ob = bpy.data.objects.new(name, src.data.copy()); ob.matrix_world = src.matrix_world; bpy.context.scene.collection.objects.link(ob); return ob
ZCLIP = loop[:, 2].max()
def zcap(ob, z):
    bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.active_object; b.name = "_EP_zcap"
    b.matrix_world = Matrix.Translation(Vector((c[0], c[1], z - 100))) @ Matrix.Diagonal((400, 400, 200, 1)); boolean(ob, b, 'INTERSECT'); bpy.data.objects.remove(b)
def build(ins):
    P1 = prism("_EP_prism", -ins, D0); P2 = prism("_EP_prism_clr", CLR - ins, D0 - CLR)
    U1 = dup(cu, "_EP_U1"); boolean(U1, P1, 'UNION')
    U2 = dup(cu, "_EP_U2"); boolean(U2, P2, 'UNION')
    L1 = prism("_EP_low", -ins, D0 - 40, D0); boolean(U1, L1, 'DIFFERENCE')   # cut-face bits below floor -> head
    L2 = prism("_EP_low_clr", CLR - ins, D0 - 40, D0 - CLR); boolean(U2, L2, 'DIFFERENCE')
    zcap(U1, ZT); zcap(U2, ZT + CLR)   # flat top
    E = dup(O, "_EP_ear"); boolean(E, U1, 'INTERSECT')
    Hd = dup(O, "_EP_head"); boolean(Hd, U2, 'DIFFERENCE')
    for ob in (P1, P2, L1, L2, U1, U2): bpy.data.objects.remove(ob)
    return E, Hd
# per-angle inset: 0 (flat face right to seam) except where wall grabs head skin past the seam
Mo = O.matrix_world
def bvh_of(me): return BVHTree.FromPolygons([tuple(Mo @ v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
Bo = bvh_of(O.data); Bp = bvh_of(bpy.data.meshes["_SC_bak__SC_Piece"])
ins = np.full(NB, INSET)
for it in range(1):   # report only
    E, Hd = build(ins)
    EV = np.array([tuple(Mo @ v.co) for v in E.data.vertices])
    dO = np.array([Bo.find_nearest(Vector(p))[3] for p in EV]); dP = np.array([Bp.find_nearest(Vector(p))[3] for p in EV])
    bad = (dO < 0.01) & (dP > OVER) & (EV[:, 2] < ZT - 0.05)
    out.append(f"iter {it}: inset max {ins.max():.2f} on {(ins>0).sum()} bins, skin past seam >{OVER}: {bad.sum()} v (max {dP[dO<0.01].max():.2f})")
    if bad.any(): out.append(f"   past-seam z {EV[bad,2].min():.1f}..{EV[bad,2].max():.1f} y {EV[bad,1].min():.1f}..{EV[bad,1].max():.1f}")
# hat guide (user 2026-11-15): ear top footprint at ZT extruded straight up to ZH (fills air gap under brim, into hat).
# Hat (separate part later) gets vertical pocket +CLR -> slides down onto ears.
ZH = globals().get("EAR_ZH", 181.0)
def top_loops(ob):
    me = ob.data; Mw = np.array(ob.matrix_world); V = wverts(ob); T = tris(me)
    ft = T[(np.abs(V[T][:, :, 2] - ZT) < 0.01).all(1)]
    from collections import Counter
    ed = Counter(tuple(sorted(e)) for t in ft for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])))
    adj = {}
    for (p_, q_), k in ed.items():
        if k == 1: adj.setdefault(p_, []).append(q_); adj.setdefault(q_, []).append(p_)
    seen = set(); loops = []
    for s0 in adj:
        if s0 in seen: continue
        L = [s0]; seen.add(s0); cur = s0
        while True:
            nx = [m for m in adj[cur] if m not in seen]
            if not nx: break
            cur = nx[0]; seen.add(cur); L.append(cur)
        if len(L) > 8: loops.append(V[L][:, :2])
    return loops
def vprism(name, xy, z0, z1, grow=0.0):
    P = offset(xy, grow) if grow else xy
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, z0)) for x, y in P]; hi = [bm.verts.new((x, y, z1)) for x, y in P]; N = len(P)
    for i in range(N):
        j = (i + 1) % N; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
loops = top_loops(E)
out.append(f"top footprint loops {[len(l) for l in loops]}")
for k, xy in enumerate(loops):
    X1 = vprism("_EP_ext", xy, ZT - 0.05, ZH); boolean(E, X1, 'UNION'); bpy.data.objects.remove(X1)
    X2 = vprism("_EP_ext_clr", xy, ZT - 0.05, ZH + CLR, CLR); boolean(Hd, X2, 'DIFFERENCE'); bpy.data.objects.remove(X2)
ZT_FLAT = ZH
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
    for cm in comps[:-1]: bmesh.ops.delete(bm, geom=cm, context='VERTS')
    bad = sum(1 for e in bm.edges if not e.is_manifold); vol = bm.calc_volume()
    bm.to_mesh(me); bm.free(); return rem, bad, vol
sc = O.matrix_world.to_scale()[0] ** 3
for src, dst, nm in ((E, po, "ear"), (Hd, ro, "head")):
    rem, bad, vol = biggest(src.data)
    old = dst.data; dst.data = src.data; assert dst.data == src.data; bpy.data.meshes.remove(old)
    out.append(f"{nm}: {len(dst.data.vertices)} v, loose removed {rem}, bad {bad}, vol {vol*sc/1000:.2f} cm3")
for ob in (E, Hd): bpy.data.objects.remove(ob)
# flat glue face area on ear
EW = wverts(po, O.matrix_world); ET = tris(po.data); d = (EW[ET] - c) @ n
fl = (np.abs(d - D0) < 0.02).all(1)
tri = EW[ET[fl]]; area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1).sum()
out.append(f"ear flat face {area:.0f} mm2")
# head wall under pocket floor: ray from floor centre along -n
hit = BVHTree.FromPolygons([tuple(p) for p in OW], [tuple(x) for x in tris(O.data)]).ray_cast(Vector(c + n * D0 + ca * e1 + cb * e2), Vector(-n))
out.append(f"head material behind floor centre {hit[3]:.1f} mm" if hit[0] else "no hit behind floor")
bpy.context.scene["ear_plug_frame"] = dict(c=c.tolist(), n=n.tolist(), e1=e1.tolist(), D0=D0, TOP=TOP)
print("\n".join(out))
EW2 = wverts(po, O.matrix_world); ET2 = tris(po.data); ft = (np.abs(EW2[ET2][:, :, 2] - ZT_FLAT) < 0.01).all(1)
tt = EW2[ET2[ft]]; print(f"flat top z {ZT_FLAT}: {0.5*np.linalg.norm(np.cross(tt[:,1]-tt[:,0],tt[:,2]-tt[:,0]),axis=1).sum():.0f} mm2, ear z max {EW2[:,2].max():.2f}")
