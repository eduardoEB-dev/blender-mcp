# Graft the ORIGINAL surface (fur smoothed) into the mouth area of V5_Head/V5_Body, tongue removed, then (optional) recut tongue.
#  blender -b <blend> --python mouth_graft.py -- --expect-head N --expect-body N [--recut] [--renders DIR] [--dry]
# Original occupancy sampled by +Y rays (union of overlapping shells, depth counting) on an x/z grid inside a box,
# -> front height map (bilateral fur smoothing, tongue filled as if absent, feathered into V2 at the box edges) -> R. Box removed from head/body, R split along the existing head/body interface
# (body top; under the cheek lobes the split sits just under the lobe), unioned back. Tongue cut last (--recut).
import bpy, bmesh, sys, os, math, time, argparse
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--head", default="V5_Head"); ap.add_argument("--body", default="V5_Body")
ap.add_argument("--ref", default="ChubbyBeagle_FULL_ORIGINAL_Scaled"); ap.add_argument("--t", default="254.88,-240.58,112.48")
ap.add_argument("--expect-head", type=int, default=-1); ap.add_argument("--expect-body", type=int, default=-1)
ap.add_argument("--x", default="415,512"); ap.add_argument("--z", default="158,205")
ap.add_argument("--back", type=float, default=-15.0, help="y of the box back face (must be inside head/body)")
ap.add_argument("--step", type=float, default=0.25); ap.add_argument("--voxel", type=float, default=0.2)
ap.add_argument("--smooth", type=int, default=25, help="Taubin smooth passes on the graft (sampling grid + fur)"); ap.add_argument("--lam", type=float, default=0.5)
ap.add_argument("--blend", type=float, default=0.0, help="mm band at the box edges smoothed into V2"); ap.add_argument("--blend-iter", type=int, default=40)
ap.add_argument("--tongue", default="V5_PlushTongue"); ap.add_argument("--tnear", type=float, default=1.5, help="mm: original surface this close to our tongue = original tongue"); ap.add_argument("--terode", type=float, default=0.0, help="mm: tongue rim kept as original, inside filled")
ap.add_argument("--tgap", type=float, default=0.3, help="tongue cells: tongue front within this of the original"); ap.add_argument("--tback", type=float, default=0.3)
ap.add_argument("--hiter", type=int, default=4000)
ap.add_argument("--sig-s", type=float, default=1.2, help="bilateral spatial sigma mm"); ap.add_argument("--sig-r", type=float, default=0.8, help="bilateral range sigma mm")
ap.add_argument("--carve-tilt", type=float, default=35.0, help="deg: also carve air seen from front-below (lobe undersides, crease); 0 = off")
ap.add_argument("--wall-iter", type=int, default=30, help="Taubin passes on steep (wall) vertices of the graft"); ap.add_argument("--bil-iter", type=int, default=2); ap.add_argument("--feather", type=float, default=5.0, help="mm blend into V2 at the box edges")
ap.add_argument("--recut", action="store_true", help="boolean-difference the tongue from head and body at the end")
ap.add_argument("--min-shell", type=int, default=2000)
ap.add_argument("--renders", default=""); ap.add_argument("--dry", action="store_true")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
T0 = time.time()
def out(*a): print("[%5.1fs]" % (time.time() - T0), *a); sys.stdout.flush()
def fail(m): out("FAIL", m); os._exit(1)

H = bpy.data.objects.get(A.head); B = bpy.data.objects.get(A.body); O = bpy.data.objects.get(A.ref); TG = bpy.data.objects.get(A.tongue)
if not (H and B and O and TG): fail("missing objects")
for o, e in ((H, A.expect_head), (B, A.expect_body)):
    if e >= 0 and len(o.data.polygons) != e: fail("%s faces %d != expected %d" % (o.name, len(o.data.polygons), e))
    if tuple(o.location) != (0, 0, 0): fail("%s not at origin" % o.name)
if (Vector(TG.location) - Vector((220, 0, 0))).length > 1e-3: fail("tongue not seated (220,0,0)")
tsh = Vector(map(float, A.t.split(",")))
x0, x1 = map(float, A.x.split(",")); z0, z1 = map(float, A.z.split(",")); yb = A.back; YF = -150.0
def bvh(o, shift=Vector()):
    M = o.matrix_world
    return BVHTree.FromPolygons([M @ v.co + shift for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
RO = bvh(O, tsh); RH = bvh(H); RB = bvh(B)
out("BVH ready")

# ---- back face must be inside head or body
def inside(T, p):
    loc, n, i, d = T.find_nearest(p)
    return loc is not None and (p - loc).dot(n) < 0
bad = 0
for x in np.arange(x0, x1 + 1e-6, 2.0):
    for z in np.arange(z0, z1 + 1e-6, 2.0):
        p = Vector((x, yb, z))
        if not (inside(RH, p) or inside(RB, p)):
            bad += 1
            if bad <= 12 or bad % 20 == 0: out("  outside", tuple(round(c, 1) for c in p))
if bad: fail("back face y=%.1f outside head/body at %d samples" % (yb, bad))

# ---- front height maps (y of first hit along +Y) on an x/z grid: original, V2 (head+body), tongue
def mkobj(name, V, F):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.validate(); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
RT = bvh(TG); EXT = 0.6
XS = np.arange(x0 - EXT, x1 + EXT + 1e-6, A.step); ZS = np.arange(z0 - EXT, z1 + EXT + 1e-6, A.step); NX, NZ = len(XS), len(ZS)
D = Vector((0, 1, 0))
def hit(T, x, z):
    h = T.ray_cast(Vector((x, YF, z)), D, yb - YF)
    return h[0].y if h[0] is not None else np.nan
HO = np.array([[hit(RO, x, z) for z in ZS] for x in XS])
HV = np.array([[np.nanmin([hit(RH, x, z), hit(RB, x, z)]) for z in ZS] for x in XS])
HT = np.array([[hit(RT, x, z) for z in ZS] for x in XS])
if np.isnan(HV).any(): fail("V2 height map has %d holes" % np.isnan(HV).sum())
HO = np.where(np.isnan(HO), HV, HO)
out("HEIGHTMAPS %d x %d, orig-vs-V2 at box edge p50 %.2f max %.2f mm" % (NX, NZ, np.nanmedian(np.abs((HO - HV)[[0, -1], :])), np.nanmax(np.abs((HO - HV)[[0, -1], :]))))
# tongue: cells where it shows (or nearly) -> filled as if absent (harmonic from around), kept behind the tongue
TM = ~np.isnan(HT) & (HT <= HO + A.tgap)   # our tongue visible
NEAR = np.zeros_like(TM)
for i in range(NX):
    for j in range(NZ):
        if not np.isnan(HO[i, j]):
            q = RT.find_nearest(Vector((XS[i], HO[i, j], ZS[j])), A.tnear)
            if q[0] is not None: NEAR[i, j] = True
TM = TM | NEAR   # + the original's own tongue surface (within --tnear of ours)
def shift(a, dx, dz, fill):
    r = np.full_like(a, fill)
    xs0, xs1 = max(dx, 0), NX + min(dx, 0); zs0, zs1 = max(dz, 0), NZ + min(dz, 0)
    r[xs0:xs1, zs0:zs1] = a[xs0 - dx:xs1 - dx, zs0 - dz:zs1 - dz]; return r
TMd = TM.copy()   # interior of the tongue silhouette (eroded): filled as if absent; the rim keeps the original
for _ in range(int(round(A.terode / A.step))): TMd = TMd & shift(TMd, 1, 0, False) & shift(TMd, -1, 0, False) & shift(TMd, 0, 1, False) & shift(TMd, 0, -1, False)
# bilateral smoothing of the original (fur), tongue cells excluded
k = int(math.ceil(2 * A.sig_s / A.step)); G = HO.copy()
for _ in range(A.bil_iter):
    num = np.zeros_like(G); den = np.zeros_like(G)
    for dx in range(-k, k + 1):
        for dz in range(-k, k + 1):
            ws = math.exp(-0.5 * ((dx * dx + dz * dz) * A.step * A.step) / A.sig_s ** 2)
            Gs = shift(G, dx, dz, np.nan); Ms = shift(TMd, dx, dz, True)
            w = ws * np.exp(-0.5 * ((Gs - G) / A.sig_r) ** 2); w = np.where(np.isnan(Gs) | Ms, 0, w)
            num += w * np.nan_to_num(Gs); den += w
    G = np.where(den > 1e-9, num / np.maximum(den, 1e-9), G)
out("BILATERAL sigma %.2f mm / range %.2f mm x%d, fur change p95 %.2f mm" % (A.sig_s, A.sig_r, A.bil_iter, np.nanpercentile(np.abs(G - HO)[~TMd], 95)))
if TMd.any():
    U = G.copy()
    for _ in range(A.hiter):
        Un = 0.25 * (shift(U, 1, 0, np.nan) + shift(U, -1, 0, np.nan) + shift(U, 0, 1, np.nan) + shift(U, 0, -1, np.nan))
        Un = np.where(np.isnan(Un), U, Un); U = np.where(TMd, Un, G)
    G = np.where(TMd & ~np.isnan(HT), np.maximum(U, HT + A.tback), U)
    out("TONGUE cells %d (dilated %d) filled as if absent, kept %.1f mm behind it" % (TM.sum(), TMd.sum(), A.tback))
# blend into V2 toward the box edges; outside the box (EXT ring) sit just inside V2 so the union overlaps
XX, ZZ = np.meshgrid(XS, ZS, indexing="ij")
dist = np.minimum.reduce([XX - x0, x1 - XX, ZZ - z0, z1 - ZZ])
w = np.clip(dist / A.feather, 0, 1); w = w * w * (3 - 2 * w)
HF = w * G + (1 - w) * HV
HF = np.where(dist <= 0, HV + 0.05, HF)
V = []; F = []
for i in range(NX):
    for j in range(NZ): V.append((XS[i], HF[i, j], ZS[j]))
for i in range(NX):
    for j in range(NZ): V.append((XS[i], yb + 0.3, ZS[j]))
o_ = NX * NZ
def vid(i, j): return i * NZ + j
for i in range(NX - 1):
    for j in range(NZ - 1):
        F.append((vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)))
        F.append((o_ + vid(i, j), o_ + vid(i, j + 1), o_ + vid(i + 1, j + 1), o_ + vid(i + 1, j)))
for i in range(NX - 1):
    F.append((vid(i, 0), o_ + vid(i, 0), o_ + vid(i + 1, 0), vid(i + 1, 0)))
    F.append((vid(i, NZ - 1), vid(i + 1, NZ - 1), o_ + vid(i + 1, NZ - 1), o_ + vid(i, NZ - 1)))
for j in range(NZ - 1):
    F.append((vid(0, j), vid(0, j + 1), o_ + vid(0, j + 1), o_ + vid(0, j)))
    F.append((vid(NX - 1, j), o_ + vid(NX - 1, j), o_ + vid(NX - 1, j + 1), vid(NX - 1, j + 1)))
R = mkobj("_TMP_MG_R", V, F)
bm = bmesh.new(); bm.from_mesh(R.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(R.data); bm.free()
out("R height-map solid %d faces" % len(R.data.polygons))
def wall_w(co):  # vertices of steep faces (normal mostly sideways/vertical, not facing -Y) in the front surface
    me = R.data; nf = len(me.polygons); fn = np.zeros(nf * 3); me.polygons.foreach_get("normal", fn); fn = fn.reshape(nf, 3)
    fv = np.zeros(nf * 3, int); me.polygons.foreach_get("vertices", fv); fv = fv.reshape(nf, 3)
    steep = (np.abs(fn[:, 1]) < 0.6)
    w = np.zeros(len(co)); np.maximum.at(w, fv[steep].ravel(), 1.0)
    for _ in range(3):  # widen 3 rings
        w2 = w.copy(); np.maximum.at(w2, fv.ravel(), np.repeat(w[fv].max(1), 3)); w = w2
    w[co[:, 1] > yb - 0.5] = 0; w[(co[:, 0] < x0) | (co[:, 0] > x1) | (co[:, 2] < z0) | (co[:, 2] > z1)] = 0
    return w
def taubin(o, passes, wfun=None, lam=0.5, mu=-0.53):
    me = o.data; n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
    ed = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    deg = np.bincount(ed.ravel(), minlength=n).astype(float); deg[deg == 0] = 1
    w = np.ones(n) if wfun is None else wfun(co)
    act = w > 0
    for _ in range(passes):
        for f in (lam, mu):
            s_ = np.zeros_like(co)
            for k in range(3):
                s_[:, k] = np.bincount(ed[:, 0], co[ed[:, 1], k], n) + np.bincount(ed[:, 1], co[ed[:, 0], k], n)
            co = co + (f * w)[:, None] * (s_ / deg[:, None] - co)
    me.vertices.foreach_set("co", co.ravel()); me.update(); return int(act.sum())

if A.wall_iter > 0: out("WALLS relaxed %d verts" % taubin(R, A.wall_iter, wall_w))
def boxobj(name, a, b):
    (ax, ay, az), (bx, by, bz) = a, b
    return mkobj(name, [(ax, ay, az), (bx, ay, az), (bx, by, az), (ax, by, az), (ax, ay, bz), (bx, ay, bz), (bx, by, bz), (ax, by, bz)],
                 [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
BX = boxobj("_TMP_MG_BX", (x0, YF + 1, z0), (x1, yb, z1))

def boolean(o, other, op):
    md = o.modifiers.new("b", "BOOLEAN"); md.operation = op; md.object = other; md.solver = "MANIFOLD"
    dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); old = o.data; o.data = nm; nm.name = o.name
    if old.users == 0: bpy.data.meshes.remove(old)
    if len(nm.polygons) == 0: fail("boolean %s %s %s -> empty" % (o.name, op, other.name))
def dup(o, name):
    c = o.copy(); c.data = o.data.copy(); c.name = name; bpy.context.scene.collection.objects.link(c); return c
def grid_solid(name, US, WS, SF, sb, d, W):  # closed solid between s=SF[u,w] and s=sb in frame (X, W, d)
    nu, nw = len(US), len(WS); V = []; F = []
    for i in range(nu):
        for j in range(nw): V.append(tuple(Vector((US[i], 0, 0)) + W * WS[j] + d * SF[i, j]))
    for i in range(nu):
        for j in range(nw): V.append(tuple(Vector((US[i], 0, 0)) + W * WS[j] + d * sb))
    o2 = nu * nw
    def v_(i, j): return i * nw + j
    for i in range(nu - 1):
        for j in range(nw - 1):
            F.append((v_(i, j), v_(i + 1, j), v_(i + 1, j + 1), v_(i, j + 1))); F.append((o2 + v_(i, j), o2 + v_(i, j + 1), o2 + v_(i + 1, j + 1), o2 + v_(i + 1, j)))
    for i in range(nu - 1):
        F.append((v_(i, 0), o2 + v_(i, 0), o2 + v_(i + 1, 0), v_(i + 1, 0))); F.append((v_(i, nw - 1), v_(i + 1, nw - 1), o2 + v_(i + 1, nw - 1), o2 + v_(i, nw - 1)))
    for j in range(nw - 1):
        F.append((v_(0, j), v_(0, j + 1), o2 + v_(0, j + 1), o2 + v_(0, j))); F.append((v_(nu - 1, j), o2 + v_(nu - 1, j), o2 + v_(nu - 1, j + 1), v_(nu - 1, j + 1)))
    o = mkobj(name, V, F)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
    return o
if A.carve_tilt > 0:  # air seen from front-below, inside the inner box -> carved out of R
    t_ = math.radians(A.carve_tilt); dC = Vector((0, math.cos(t_), math.sin(t_))); WC = Vector((0, -math.sin(t_), math.cos(t_)))
    fz = A.feather; cx0, cx1, cz0, cz1 = x0 + fz, x1 - fz, z0, z1 - fz
    ws_ = [Vector((0, y, z)).dot(WC) for y in (-100, yb) for z in (cz0, cz1)]
    US = np.arange(cx0 - 1, cx1 + 1 + 1e-6, A.step); WS = np.arange(min(ws_) - 1, max(ws_) + 1 + 1e-6, A.step)
    SC = np.full((len(US), len(WS)), 300.0)
    for i, u in enumerate(US):
        for j, w_ in enumerate(WS):
            o_p = Vector((u, 0, 0)) + WC * w_ - dC * 300
            h1 = RO.ray_cast(o_p, dC, 600); h2 = RT.ray_cast(o_p, dC, 600)
            ss = [hh[3] - 300 for hh in (h1, h2) if hh[0] is not None]
            if ss: SC[i, j] = min(ss)
    # bilateral as for the front map
    def shift2(a, dx, dz, fill):
        r = np.full_like(a, fill); n0, n1 = a.shape
        r[max(dx, 0):n0 + min(dx, 0), max(dz, 0):n1 + min(dz, 0)] = a[max(dx, 0) - dx:n0 + min(dx, 0) - dx, max(dz, 0) - dz:n1 + min(dz, 0) - dz]; return r
    Gc = SC.copy(); kk = int(math.ceil(2 * A.sig_s / A.step))
    for _ in range(A.bil_iter):
        num = np.zeros_like(Gc); den = np.zeros_like(Gc)
        for dx in range(-kk, kk + 1):
            for dz in range(-kk, kk + 1):
                ws = math.exp(-0.5 * ((dx * dx + dz * dz) * A.step * A.step) / A.sig_s ** 2); Gs = shift2(Gc, dx, dz, np.nan)
                w = ws * np.exp(-0.5 * ((Gs - Gc) / A.sig_r) ** 2); w = np.where(np.isnan(Gs), 0, w); num += w * np.nan_to_num(Gs); den += w
        Gc = np.where(den > 1e-9, num / np.maximum(den, 1e-9), Gc)
    AIR = grid_solid("_TMP_MG_AIR", US, WS, np.minimum(Gc, SC + 0.0) - 0.02, -300, dC, WC)
    CB = boxobj("_TMP_MG_CB", (cx0, YF + 1, cz0), (cx1, yb - 1, cz1)); boolean(AIR, CB, "INTERSECT")
    boolean(R, AIR, "DIFFERENCE")
    for o in (AIR, CB): me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    out("CARVE from below %.0f deg: R now %d faces" % (A.carve_tilt, len(R.data.polygons)))

# ---- head region inside the box: above the body top where head sits on body (interface); elsewhere just under the head
GS = 0.5; GX = np.arange(x0 - 1, x1 + 1 + 1e-6, GS); GY = np.arange(YF, yb + 1 + 1e-6, GS)
ZI = np.zeros((len(GX), len(GY))); IFC = np.full((len(GX), len(GY)), np.nan)
for i, x in enumerate(GX):
    for j, y in enumerate(GY):
        hb = RB.ray_cast(Vector((x, y, 400)), Vector((0, 0, -1)), 600)     # body top
        hh = RH.ray_cast(Vector((x, y, 0)), Vector((0, 0, 1)), 600)        # head bottom
        bt = hb[0].z if hb[0] is not None else None; hbz = hh[0].z if hh[0] is not None else None
        if hbz is None or bt is None or bt < z0 - 3: ZI[i, j] = np.nan   # no head / no body near the seam: seam height from neighbours
        elif hbz - bt < 0.3: ZI[i, j] = bt; IFC[i, j] = bt   # interface
        else: ZI[i, j] = hbz - 1.0                 # air gap under the head: split just under it
# carry the interface (seam) height outward into the no-head columns
F_ = np.where(np.isnan(IFC), np.nanmean(IFC), IFC); kn = ~np.isnan(IFC)
for _ in range(3000):
    a_ = np.pad(F_, 1, mode="edge"); F_ = np.where(kn, IFC, 0.25 * (a_[:-2, 1:-1] + a_[2:, 1:-1] + a_[1:-1, :-2] + a_[1:-1, 2:]))
out("SPLIT interface cells %d, no-head cells %d -> seam z %.1f..%.1f" % (kn.sum(), np.isnan(ZI).sum(), np.nanmin(np.where(np.isnan(ZI), F_, np.nan)) if np.isnan(ZI).any() else 0, np.nanmax(np.where(np.isnan(ZI), F_, np.nan)) if np.isnan(ZI).any() else 0))
ZI = np.where(np.isnan(ZI), F_, ZI)
ZI = np.clip(ZI, z0 - 5, z1 + 5)
nx, ny = len(GX), len(GY); V = []; F = []
for i in range(nx):
    for j in range(ny): V.append((GX[i], GY[j], ZI[i, j]))
for i in range(nx):
    for j in range(ny): V.append((GX[i], GY[j], z1 + 20))
o_ = nx * ny
def vid(i, j): return i * ny + j
for i in range(nx - 1):
    for j in range(ny - 1):
        F.append((vid(i, j), vid(i, j + 1), vid(i + 1, j + 1), vid(i + 1, j)))
        F.append((o_ + vid(i, j), o_ + vid(i + 1, j), o_ + vid(i + 1, j + 1), o_ + vid(i, j + 1)))
for i in range(nx - 1):
    F.append((vid(i, 0), vid(i + 1, 0), o_ + vid(i + 1, 0), o_ + vid(i, 0)))
    F.append((vid(i, ny - 1), o_ + vid(i, ny - 1), o_ + vid(i + 1, ny - 1), vid(i + 1, ny - 1)))
for j in range(ny - 1):
    F.append((vid(0, j), o_ + vid(0, j), o_ + vid(0, j + 1), vid(0, j + 1)))
    F.append((vid(nx - 1, j), vid(nx - 1, j + 1), o_ + vid(nx - 1, j + 1), o_ + vid(nx - 1, j)))
HRG = mkobj("_TMP_MG_HREG", V, F)
bm = bmesh.new(); bm.from_mesh(HRG.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(HRG.data); bm.free()
RH_ = dup(R, "_TMP_MG_RH"); boolean(RH_, HRG, "INTERSECT")
RB_ = dup(R, "_TMP_MG_RB"); boolean(RB_, HRG, "DIFFERENCE")
Hn = dup(H, A.head + "_MG"); boolean(Hn, BX, "DIFFERENCE"); boolean(Hn, RH_, "UNION")
Bn = dup(B, A.body + "_MG"); boolean(Bn, BX, "DIFFERENCE"); boolean(Bn, RB_, "UNION")
def border_w(co):  # 1 at the box edge faces, 0 beyond --blend mm (front part only)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    dx = np.minimum(np.abs(x - x0), np.abs(x - x1)); dz = np.minimum(np.abs(z - z0), np.abs(z - z1))
    inx = (x > x0 - A.blend) & (x < x1 + A.blend); inz = (z > z0 - A.blend) & (z < z1 + A.blend)
    d = np.where(inz, dx, np.inf); d = np.minimum(d, np.where(inx, dz, np.inf))
    t = np.clip(1 - d / A.blend, 0, 1); t = t * t * (3 - 2 * t)
    return np.where(y < yb - 1.0, t, 0.0)
if A.blend > 0:
    for o in (Hn, Bn): out("BLEND %s %d verts" % (o.name, taubin(o, A.blend_iter, border_w)))
if A.recut:
    for o in (Hn, Bn): boolean(o, TG, "DIFFERENCE")
out("GRAFT done%s" % (" + tongue recut" if A.recut else ""))

def shells(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen = set(); res = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); grp = []
        while st:
            x = st.pop(); grp.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        res.append(grp)
    return bm, res
for o in (Hn, Bn):
    bm, res = shells(o); kill = []
    for g in res:
        if len(g) < A.min_shell:
            c = sum((f.calc_center_median() for f in g), Vector()) / len(g)
            out("DROP %s loose piece %d faces at (%.1f,%.1f,%.1f)" % (o.name, len(g), *c)); kill += g
    if kill: bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(o.data)
    bm.free()
def vol(o):
    bm = bmesh.new(); bm.from_mesh(o.data); v = bm.calc_volume(signed=True); bm.free(); return v
ok = True
for o, src in ((Hn, H), (Bn, B)):
    bm, res = shells(o); nmf = sum(1 for e in bm.edges if not e.is_manifold)
    for g in sorted(res, key=len)[:-1]:
        c = sum((f.calc_center_median() for f in g), Vector()) / len(g); out("  extra shell %s %d faces at (%.1f,%.1f,%.1f)" % (o.name, len(g), *c))
    bm.free()
    out("PART %s faces %d -> %d nonmanifold %d shells %d vol %.0f -> %.0f (%+.2f%%)" % (o.name, len(src.data.polygons), len(o.data.polygons), nmf, len(res), vol(src), vol(o), (vol(o) - vol(src)) / vol(src) * 100))
    ok = ok and nmf == 0 and len(res) == 1
out("GATES topology", "PASS" if ok else "FAIL")

if A.renders:
    os.makedirs(A.renders, exist_ok=True)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "SINGLE"; sc.render.resolution_x = 1000; sc.render.resolution_y = 800
    for o in (Hn, Bn, H, B, O):
        o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    O.location = Vector(O.location) + tsh
    camd = bpy.data.cameras.new("_c"); camd.type = "ORTHO"; cam = bpy.data.objects.new("_c", camd)
    sc.collection.objects.link(cam); sc.camera = cam
    parts = ["V5_PlushArmL", "V5_PlushArmR", A.tongue]
    def shot(fn, objs, tgt, d, scale):
        for o in sc.objects:
            if o.type == "MESH": o.hide_render = o.name not in objs
        d = Vector(d).normalized(); t = Vector(tgt); cam.location = t + d * 500; camd.ortho_scale = scale
        cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(A.renders, fn); bpy.ops.render.render(write_still=True)
    views = [("F", (464, -55, 175), (0, -1, -0.3), 100), ("Fwide", (464, -40, 200), (0, -1, 0.1), 200),
             ("FR", (500, -40, 175), (0.7, -0.7, -0.2), 90), ("FL", (428, -40, 175), (-0.7, -0.7, -0.2), 90),
             ("R", (521, -10, 172), (1, 0, -0.15), 70), ("L", (405, -10, 172), (-1, 0, -0.15), 70)]
    for nm_, tgt, d, s in views:
        shot(nm_ + "_new.png", [Hn.name, Bn.name], tgt, d, s)
        shot(nm_ + "_new_parts.png", [Hn.name, Bn.name] + parts, tgt, d, s)
        shot(nm_ + "_orig.png", [O.name], tgt, d, s)
    O.location = Vector(O.location) - tsh
    out("RENDERS", A.renders)

for o in (R, BX, HRG, RH_, RB_):
    me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
if A.dry: out("DRY nothing saved"); os._exit(0)
if not ok: fail("gates failed, not saved")
for o, src in ((Hn, H), (Bn, B)):
    old = src.data; src.data = o.data; me = o.data; bpy.data.objects.remove(o); me.name = src.name
    if old.users == 0: bpy.data.meshes.remove(old)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, check_existing=False, compress=False)
out("WROTE", bpy.data.filepath, "head", len(H.data.polygons), "body", len(B.data.polygons)); out("PASS")
