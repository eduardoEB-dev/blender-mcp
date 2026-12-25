# Mouth/snout rebuild in 3D: ORIGINAL occupancy (fur smoothed) in a box, tongue volume filled as if absent, feathered into V2,
# surface nets -> solid R; box removed from head/body, R split on the existing head/body interface, unioned back; tongue recut last.
#  blender -b <blend> --python mouth_graft3d.py -- --expect-head N --expect-body N [--recut] [--renders DIR] [--dry]
# Unlike mouth_graft.py (front height map) this handles overhangs/undersides (lobe undersides, crease) natively.
import bpy, bmesh, sys, os, math, time, argparse
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--head", default="V5_Head"); ap.add_argument("--body", default="V5_Body")
ap.add_argument("--ref", default="ChubbyBeagle_FULL_ORIGINAL_Scaled"); ap.add_argument("--t", default="254.88,-240.58,112.48")
ap.add_argument("--expect-head", type=int, default=-1); ap.add_argument("--expect-body", type=int, default=-1)
ap.add_argument("--x", default="415,512"); ap.add_argument("--z", default="164,210")
ap.add_argument("--back", type=float, default=-24.0, help="y of the box back face (must be inside head/body)")
ap.add_argument("--step", type=float, default=0.25)
ap.add_argument("--sig", type=float, default=0.8, help="mm gaussian on original occupancy (fur)"); ap.add_argument("--sig-v", type=float, default=0.3)
ap.add_argument("--tongue", default="V5_PlushTongue"); ap.add_argument("--tdil", type=float, default=1.5, help="mm: tongue volume grown by this = filled as if absent")
ap.add_argument("--fill-margin", type=float, default=8.0, help="mm around the tongue for the distance field"); ap.add_argument("--fill-iter", type=int, default=400)
ap.add_argument("--deep", type=float, default=0.0, help="mm: V2 interior deeper than this forced solid (0 = off)")
ap.add_argument("--feather", type=float, default=8.0, help="mm blend into V2 at the box edges")
ap.add_argument("--inset", type=float, default=0.0, help="field offset outside the box (R just inside V2)")
ap.add_argument("--blend", type=float, default=0.0, help="mm band at the box edges Taubin-blended after union"); ap.add_argument("--blend-iter", type=int, default=15)
ap.add_argument("--rsmooth", type=int, default=3, help="Taubin passes on R")
ap.add_argument("--src", default="", help="blend to take head/body meshes from first (pre-graft checkpoint)"); ap.add_argument("--src-head", type=int, default=-1); ap.add_argument("--src-body", type=int, default=-1)
ap.add_argument("--seam-smooth", type=int, default=0)
ap.add_argument("--crease-lip", type=float, default=176.0); ap.add_argument("--crease-apex", type=lambda v: tuple(map(float, v.split(","))), default=(464.0, 186.0))
ap.add_argument("--crease-half", type=float, default=14.0); ap.add_argument("--crease-pow", type=float, default=2.0); ap.add_argument("--crease-overlap", type=float, default=1.0)
ap.add_argument("--tbehind", type=float, default=10.0, help="mm behind the tongue (+y) also re-inferred")
ap.add_argument("--no-tfill", action="store_true", help="leave the tongue region as in the original (seal it afterwards with rs_build)")
ap.add_argument("--save-as", default="", help="save to this file instead of over the open blend")
ap.add_argument("--r-only", action="store_true", help="build the graft solid only, save it as _MG_R (--save-as) for sealing")
ap.add_argument("--use-r", default="", help="graft from this existing solid (e.g. sealed _MG_R) instead of building it")
ap.add_argument("--sweep", action="store_true", help="tongue zone = cross-section swept from both sides (crease V to the cleft)")
ap.add_argument("--sw-side", type=float, default=2.0, help="mm outside the tongue silhouette for the side slices")
ap.add_argument("--sw-apex", type=lambda v: tuple(map(float, v.split(","))), default=(464.0, 186.0))
ap.add_argument("--sw-c", type=lambda v: tuple(map(float, v.split(","))), default=None, help="crease z left,right (default: measured lip)")
ap.add_argument("--sw-lipz", type=lambda v: tuple(map(float, v.split(","))), default=(164.0, 186.0))
ap.add_argument("--sw-up", type=float, default=6.0); ap.add_argument("--sw-gmin", type=float, default=0.4)
ap.add_argument("--gapfill", type=float, default=0.0, help="mm: close air gaps thinner than this between tongue and surface")
ap.add_argument("--flapcut", type=float, default=0.0, help="mm: open (erode+dilate) the solid next to the tongue, removes thin flaps")
ap.add_argument("--sw-bell", type=int, default=1); ap.add_argument("--sw-align", type=int, default=1); ap.add_argument("--sw-below", type=float, default=3.0); ap.add_argument("--sw-feather", type=float, default=3.0)
ap.add_argument("--tongue-remesh", type=float, default=0.0); ap.add_argument("--tongue-smooth", type=int, default=10)
ap.add_argument("--tongue-subd", type=int, default=0, help="repair tongue: Catmull-Clark levels applied to the tongue (saved)")
ap.add_argument("--sw-tan", type=float, default=0.0, help="mm: swept crease leaves the sides with the slope of the real crease, eased out over this length (0 = flat start)")
ap.add_argument("--sw-kink", type=float, default=0.0, help="mm gaussian along the crease direction at the two sweep borders (removes the vertical kink)")
ap.add_argument("--ledge", default="", help="z0,z1: fair the head front between these heights to the original (smooth offset, no step at the box edge)")
ap.add_argument("--ledge-len", type=float, default=3.0, help="mm: --ledge offset returns to the original shape over this length (no overshoot)")
ap.add_argument("--ledge-keep", default="_TMP_PREVIEW_EarL_Seated:2.5,V5_PlushEarR:2.5,_TMP_V5_PlushNose_BackSmooth:2,_TMP_V5_EyeL_SmoothJoin:2,_TMP_V5_EyeR_SmoothJoin:2", help="part:mm not touched by --ledge")
ap.add_argument("--recut", action="store_true"); ap.add_argument("--min-shell", type=int, default=2000)
ap.add_argument("--renders", default=""); ap.add_argument("--dry", action="store_true")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
T0 = time.time()
def out(*a): print("[%5.1fs]" % (time.time() - T0), *a); sys.stdout.flush()
def fail(m): out("FAIL", m); os._exit(1)

H = bpy.data.objects.get(A.head); B = bpy.data.objects.get(A.body); O = bpy.data.objects.get(A.ref); TG = bpy.data.objects.get(A.tongue)
if not (H and B and O and TG): fail("missing objects")
em_ = [o for o in bpy.data.objects if o.mode != "OBJECT"]   # blend saved in Edit Mode: mesh swaps are silently ignored there
if em_:
    out("EDIT MODE left:", ", ".join(o.name for o in em_)); bpy.ops.object.mode_set(mode="OBJECT")
    if any(o.mode != "OBJECT" for o in bpy.data.objects): fail("cannot leave edit mode")
if A.src:
    for o, e in ((H, A.expect_head), (B, A.expect_body)):
        if e >= 0 and len(o.data.polygons) != e: fail("%s faces %d != expected %d" % (o.name, len(o.data.polygons), e))
    with bpy.data.libraries.load(A.src, link=False) as (src_, dst_): dst_.objects = [A.head, A.body]
    for o, so, e in ((H, dst_.objects[0], A.src_head), (B, dst_.objects[1], A.src_body)):
        if so is None: fail("src object missing for %s" % o.name)
        me = so.data; bpy.data.objects.remove(so)
        if e >= 0 and len(me.polygons) != e: fail("src %s faces %d != expected %d" % (o.name, len(me.polygons), e))
        old_ = o.data; o.data = me
        if o.data != me: fail("mesh swap refused for %s" % o.name)
        if old_.users == 0: bpy.data.meshes.remove(old_)
        me.name = o.name
        out("SRC %s <- %s (%d faces)" % (o.name, os.path.basename(A.src), len(me.polygons)))
    A.expect_head = A.expect_body = -1
for o, e in ((H, A.expect_head), (B, A.expect_body)):
    if e >= 0 and len(o.data.polygons) != e: fail("%s faces %d != expected %d" % (o.name, len(o.data.polygons), e))
    if tuple(o.location) != (0, 0, 0): fail("%s not at origin" % o.name)
if (Vector(TG.location) - Vector((220, 0, 0))).length > 1e-3: fail("tongue not seated (220,0,0)")
if A.tongue_remesh > 0:   # repair folded/crumpled tongue faces: voxel remesh + light Taubin
    bm = bmesh.new(); bm.from_mesh(TG.data); v0 = bm.calc_volume(signed=True); bm.free(); f0 = len(TG.data.polygons)
    md = TG.modifiers.new("rm", "REMESH"); md.mode = "VOXEL"; md.voxel_size = A.tongue_remesh; md.adaptivity = 0.0
    dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(TG.evaluated_get(dg)); TG.modifiers.clear()
    old_ = TG.data; TG.data = nm
    if old_.users == 0: bpy.data.meshes.remove(old_)
    nm.name = TG.name
    me = TG.data; n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
    ed = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    deg = np.bincount(ed.ravel(), minlength=n).astype(float); deg[deg == 0] = 1
    for _ in range(A.tongue_smooth):
        for f in (0.5, -0.53):
            s_ = np.zeros_like(co)
            for kk in range(3): s_[:, kk] = np.bincount(ed[:, 0], co[ed[:, 1], kk], n) + np.bincount(ed[:, 1], co[ed[:, 0], kk], n)
            co = co + f * (s_ / deg[:, None] - co)
    me.vertices.foreach_set("co", co.ravel()); me.update()
    bm = bmesh.new(); bm.from_mesh(me); v1 = bm.calc_volume(signed=True); nmt = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    if nmt: fail("tongue remesh nonmanifold %d" % nmt)
    out("TONGUE repaired: remesh %.2f + taubin %d, faces %d -> %d, vol %.0f -> %.0f (%+.2f%%), nonmanifold 0" % (A.tongue_remesh, A.tongue_smooth, f0, len(me.polygons), v0, v1, (v1 - v0) / v0 * 100))
if A.tongue_subd > 0:
    bm = bmesh.new(); bm.from_mesh(TG.data); v0 = bm.calc_volume(signed=True); bm.free(); f0 = len(TG.data.polygons)
    md = TG.modifiers.new("sd", "SUBSURF"); md.levels = md.render_levels = A.tongue_subd; md.subdivision_type = "CATMULL_CLARK"
    dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(TG.evaluated_get(dg)); TG.modifiers.clear()
    old_ = TG.data; TG.data = nm
    if old_.users == 0: bpy.data.meshes.remove(old_)
    nm.name = TG.name
    bm = bmesh.new(); bm.from_mesh(nm); v1 = bm.calc_volume(signed=True); nmt = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    if nmt: fail("tongue subd nonmanifold %d" % nmt)
    out("TONGUE repaired: subd %d, faces %d -> %d, vol %.0f -> %.0f (%+.2f%%), nonmanifold 0" % (A.tongue_subd, f0, len(nm.polygons), v0, v1, (v1 - v0) / v0 * 100))
tsh = Vector(map(float, A.t.split(",")))
x0, x1 = map(float, A.x.split(",")); z0, z1 = map(float, A.z.split(",")); yb = A.back; YF = -150.0; S = A.step
def bvh(o, shift=Vector()):
    M = o.matrix_world
    return BVHTree.FromPolygons([M @ v.co + shift for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
RO = bvh(O, tsh); RH = bvh(H); RB = bvh(B); RT = bvh(TG)
out("BVH ready")
def inside(T, p):
    loc, n, i, d = T.find_nearest(p)
    return loc is not None and (p - loc).dot(n) < 0
bad = 0
for x in np.arange(x0, x1 + 1e-6, 2.0):
    for z in np.arange(z0, z1 + 1e-6, 2.0):
        p_ = Vector((x, yb, z))
        if not (inside(RH, p_) or inside(RB, p_) or inside(RT, p_)): bad += 1; out("  outside", tuple(round(c, 1) for c in p_))
if bad: out("WARN back face y=%.1f outside head/body at %d samples (V2 pockets; grid back slab follows V2)" % (yb, bad))
def mkobj(name, V, F):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.validate(); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
RT = bvh(TG)

def build_R():
    # ---- occupancy grids (fractional along y) by +Y rays with depth counting
    EXT = 1.0
    XS = np.arange(x0 - EXT, x1 + EXT + 1e-6, S); ZS = np.arange(z0 - EXT, z1 + EXT + 1e-6, S)
    D = Vector((0, 1, 0))
    def hits(T, x, z):
        res = []; p = Vector((x, YF, z)); far = yb + 5 - YF; travelled = 0.0
        while True:
            h = T.ray_cast(p, D, far - travelled)
            if h[0] is None: break
            res.append((h[0].y, 1 if h[1].y < 0 else -1)); p = h[0] + D * 1e-4; travelled = p.y - YF
            if len(res) > 64: break
        return res
    yfront = 1e9
    for x in XS[::8]:
        for z in ZS[::8]:
            for T in (RO, RH, RB):
                h = T.ray_cast(Vector((x, YF, z)), D, 300)
                if h[0] is not None: yfront = min(yfront, h[0].y)
    Y0 = math.floor(yfront - 2.0); YS = np.arange(Y0, yb + EXT + 1e-6, S)
    NX, NY, NZ = len(XS), len(YS), len(ZS)
    out("GRID %d x %d x %d (%.1fM cells), y %.1f..%.1f" % (NX, NY, NZ, NX * NY * NZ / 1e6, YS[0], YS[-1]))
    lo = YS - S / 2; hi = YS + S / 2
    def occ(trees):
        G = np.zeros((NX, NY, NZ), np.float32)
        for i, x in enumerate(XS):
            for k, z in enumerate(ZS):
                col = np.zeros(NY, np.float32)
                for T in trees:
                    hs = sorted(hits(T, x, z)); depth = 0; ya = None
                    for y, s in hs:
                        nd = depth + s
                        if depth <= 0 < nd: ya = y
                        elif depth > 0 >= nd and ya is not None:
                            col = np.maximum(col, np.clip(np.minimum(y, hi) - np.maximum(ya, lo), 0, S) / S); ya = None
                        depth = nd
                    if ya is not None: col = np.maximum(col, np.clip(hi - np.maximum(ya, lo), 0, S) / S)
                G[i, :, k] = col
        return G
    FO = occ([RO]); out("OCC original %.1f%% solid" % (100 * (FO > 0.5).mean()))
    FV = occ([RH, RB]); out("OCC V2 %.1f%% solid" % (100 * (FV > 0.5).mean()))
    FT = occ([RT]); out("OCC tongue %d cells" % (FT > 0.5).sum())

    def gblur(F, sig, mask=None):
        r = int(math.ceil(2.5 * sig / S)); k = np.exp(-0.5 * (np.arange(-r, r + 1) * S / sig) ** 2); k = (k / k.sum()).astype(np.float32)
        def b1(F):
            for ax in range(3):
                pw = [(0, 0)] * 3; pw[ax] = (r, r); P = np.pad(F, pw, mode="edge"); Fn = np.zeros_like(F); n = F.shape[ax]
                for t in range(2 * r + 1):
                    sl = [slice(None)] * 3; sl[ax] = slice(t, t + n); Fn += k[t] * P[tuple(sl)]
                F = Fn
            return F
        if mask is None: return b1(F)
        W = (~mask).astype(np.float32); return b1(F * W) / np.maximum(b1(W), 1e-6)
    def grow(M, n):
        for _ in range(n):
            M2 = M.copy(); M2[1:] |= M[:-1]; M2[:-1] |= M[1:]; M2[:, 1:] |= M[:, :-1]; M2[:, :-1] |= M[:, 1:]; M2[:, :, 1:] |= M[:, :, :-1]; M2[:, :, :-1] |= M[:, :, 1:]; M = M2
        return M

    # ---- tongue volume (grown) filled as if absent: harmonic inpaint of the smoothed field
    TM = grow(FT > 0.5, int(round(A.tdil / S)))
    if A.tbehind > 0:   # the original is solid right behind the tongue (it was sunk into the mouth): re-infer that too
        T_ = FT > 0.5; Bh = np.zeros_like(T_)
        for s_ in range(1, int(round(A.tbehind / S)) + 1): Bh[:, s_:, :] |= T_[:, :-s_, :]
        TM = TM | grow(Bh, int(round(A.tdil / S)))
    FOs = gblur(FO, A.sig, None if (A.no_tfill or A.sweep) else TM)   # fur smoothing (tongue cells excluded when filling)
    def chamfer(seed, n_it):  # 26-neighbour distance propagation (mm) from seed distances (inf = unknown)
        d = seed.copy(); offs = [(dx, dy, dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) if (dx, dy, dz) != (0, 0, 0)]
        for _ in range(n_it):
            P = np.pad(d, 1, mode="constant", constant_values=np.inf); dn = d.copy()
            for dx, dy, dz in offs:
                np.minimum(dn, P[1 + dx:P.shape[0] - 1 + dx, 1 + dy:P.shape[1] - 1 + dy, 1 + dz:P.shape[2] - 1 + dz] + S * math.sqrt(dx * dx + dy * dy + dz * dz), out=dn)
            if np.array_equal(dn, d): break
            d = dn
        return d
    def jacobi(U, M, iters):
        for _ in range(iters):
            P = np.pad(U, 1, mode="edge")
            U = np.where(M, (P[:-2, 1:-1, 1:-1] + P[2:, 1:-1, 1:-1] + P[1:-1, :-2, 1:-1] + P[1:-1, 2:, 1:-1] + P[1:-1, 1:-1, :-2] + P[1:-1, 1:-1, 2:]) / 6, U)
        return U
    if TM.any() and not A.no_tfill and not A.sweep:
        # signed distance to the ORIGINAL surface WITHOUT the tongue (crossings inside the grown tongue ignored), then harmonic fill of
        # that distance inside the tongue volume: lobes + chest continue with their own slope, crease between them stays open
        mg = int(math.ceil(A.fill_margin / S))
        ii = [np.nonzero(TM.any(axis=(1, 2)))[0], np.nonzero(TM.any(axis=(0, 2)))[0], np.nonzero(TM.any(axis=(0, 1)))[0]]
        sl = tuple(slice(max(a_[0] - mg, 0), a_[-1] + mg + 1) for a_ in ii)
        Fc = FOs[sl]; M = TM[sl]; IN_ = Fc > 0.5
        Xc = XS[sl[0]]; Zc = ZS[sl[2]]
        lip, ax_, az_, hw_, pw_ = A.crease_lip, A.crease_apex[0], A.crease_apex[1], A.crease_half, A.crease_pow
        u_ = np.clip(np.abs(Xc - ax_) / hw_, 0, 1); cx = lip + (az_ - lip) * (1 - u_) ** pw_    # crease height per x (front view)
        ABOVE = (Zc[None, None, :] > cx[:, None, None])
        def part_phi(INp):   # signed distance (mm) to the part's own surface, crossings inside the tongue ignored
            seed = np.full(Fc.shape, np.inf, np.float32)
            Fp_ = np.where(INp, np.maximum(Fc, 0.51), np.minimum(Fc, 0.49))
            for ax in range(3):
                n = Fc.shape[ax]; lo_ = [slice(None)] * 3; hi_ = [slice(None)] * 3; lo_[ax] = slice(0, n - 1); hi_[ax] = slice(1, n)
                lo_, hi_ = tuple(lo_), tuple(hi_)
                Fa, Fb = Fp_[lo_], Fp_[hi_]; cr = (INp[lo_] != INp[hi_]) & ~M[lo_] & ~M[hi_]
                t = np.where(cr, (0.5 - Fa) / np.where(cr, Fb - Fa, 1), 0)
                seed[lo_] = np.where(cr, np.minimum(seed[lo_], t * S), seed[lo_]); seed[hi_] = np.where(cr, np.minimum(seed[hi_], (1 - t) * S), seed[hi_])
            dd = chamfer(seed, int(mg * 1.5) + 4)
            ph = np.where(INp, -dd, dd); ph = np.where(np.isinf(ph), np.where(INp, -A.fill_margin, A.fill_margin), ph).astype(np.float32)
            U = np.where(M, 0.0, ph).astype(np.float32)
            for f_ in (4, 2, 1):
                if f_ > 1:
                    Mc = M[::f_, ::f_, ::f_]; Uc = jacobi(U[::f_, ::f_, ::f_].copy(), Mc, A.fill_iter)
                    U = np.where(M, np.repeat(np.repeat(np.repeat(Uc, f_, 0), f_, 1), f_, 2)[:U.shape[0], :U.shape[1], :U.shape[2]], U)
                else: U = jacobi(U, M, A.fill_iter)
            return U
        ov = A.crease_overlap
        Zg = Zc[None, None, :]; cg = cx[:, None, None]
        U = np.minimum(part_phi(IN_ & (Zg > cg - ov)), part_phi(IN_ & (Zg < cg + ov)))   # lobes (above crease) + chest (below), each continued
        out("CREASE lip z %.1f apex (%.1f, %.1f) half %.1f pow %.1f" % (lip, ax_, az_, hw_, pw_))
        slope = 1.0 / (A.sig * math.sqrt(2 * math.pi))   # occupancy slope (per mm) of the blurred field at the iso
        FOs[sl] = np.where(M, np.clip(0.5 - U * slope, 0, 1), Fc)
        out("TONGUE %d cells (grown %.1f mm) filled as if absent (distance field, crop %s)" % (TM.sum(), A.tdil, "x".join(str(v) for v in Fc.shape)))
    if A.sweep:
        # sweep the real cross-section (y-z slice of the smoothed original) from just left / right of the tongue across the tongue zone;
        # crease shifted along a V rising to the cleft apex, band narrowing toward the middle (no tongue guessing)
        T2 = (FT > 0.5).any(axis=1)                       # tongue silhouette in x-z
        xs_t = XS[T2.any(axis=1)]; zs_t = ZS[T2.any(axis=0)]
        xa = xs_t.min() - A.sw_side; xb = xs_t.max() + A.sw_side
        ia = int(np.argmin(np.abs(XS - xa))); ib = int(np.argmin(np.abs(XS - xb))); xa, xb = XS[ia], XS[ib]
        def front_y(sl2):   # first y with occupancy > 0.5, per z
            m = sl2 > 0.5; j = np.where(m.any(axis=0), m.argmax(axis=0), len(YS) - 1); return YS[j]
        def lip_z(i):
            fy = front_y(FOs[i]); zz = (ZS > A.sw_lipz[0]) & (ZS < A.sw_lipz[1]); d = np.zeros_like(fy); d[1:] = fy[:-1] - fy[1:]   # going up: y jumps forward at the lip
            k = np.argmax(np.where(zz, -d, -np.inf)); return ZS[k]
        cL = A.sw_c[0] if A.sw_c else lip_z(ia); cR = A.sw_c[1] if A.sw_c else lip_z(ib)
        xm, za = A.sw_apex
        def crease_z(i):   # front crease: largest front-y jump (either way) over 0.5 mm
            fy_ = front_y(FOs[i]); d = np.zeros_like(fy_); d[1:-1] = np.abs(fy_[2:] - fy_[:-2]); return ZS[int(np.argmax(np.where((ZS > 166) & (ZS < 188), d, -1)))]
        def lipline(xs_):   # front crease height at x (largest y jump), linear fit
            zz = [crease_z(int(np.argmin(np.abs(XS - q)))) for q in xs_]; return np.polyfit(xs_, zz, 1)
        mL = lipline(np.arange(xa - 6, xa + 0.01, 0.5))[0] if A.sw_tan else 0.0
        mR = -lipline(np.arange(xb, xb + 6.01, 0.5))[0] if A.sw_tan else 0.0
        if A.sw_tan: out("SWEEP crease side slopes %.2f / %.2f mm per mm" % (mL, mR))
        def tanadd(x):   # extra crease height: slope m at the side, 0 (value + slope) after sw_tan mm
            t_, m_ = ((x - xa), mL) if x <= xm else ((xb - x), mR)
            return m_ * t_ * (1 - t_ / A.sw_tan) ** 2 if A.sw_tan and t_ < A.sw_tan else 0.0
        out("SWEEP tongue x %.1f..%.1f z %.1f..%.1f -> slices x %.1f / %.1f, crease z %.1f / %.1f, apex (%.1f, %.1f)" % (xs_t.min(), xs_t.max(), zs_t.min(), zs_t.max(), xa, xb, cL, cR, xm, za))
        zb = zs_t.min() - A.sw_below
        SL, SR = FOs[ia].copy(), FOs[ib].copy()
        def samp(Sl, zq):   # Sl[y, z] sampled at z = zq (per y, linear)
            f = np.clip((zq - ZS[0]) / S, 0, len(ZS) - 1.001); k0 = np.floor(f).astype(int); t = f - k0
            return Sl[:, k0] * (1 - t) + Sl[:, k0 + 1] * t
        nfill = 0
        def fy(col):   # front y of one column (first crossing of 0.5, interpolated)
            m = col > 0.5
            if not m.any(): return np.nan
            j = int(m.argmax())
            if j == 0: return YS[0]
            return YS[j - 1] + S * (0.5 - col[j - 1]) / max(col[j] - col[j - 1], 1e-6)
        def zcol(Sl, zq): return samp(Sl, np.full(1, zq))[:, 0]
        FO0 = FOs.copy()
        for i in range(ia + 1, ib):
            x = XS[i]; s_ = (x - xa) / (xb - xa)
            u = (x - xa) / (xm - xa) if x <= xm else (xb - x) / (xb - xm)
            u = 0.5 - 0.5 * math.cos(math.pi * u) if A.sw_bell else u        # bell: flat at the sides (tangent to the side crease), round apex
            c = (cL if x <= xm else cR) + (za - (cL if x <= xm else cR)) * u + tanadd(x)
            g = 1 - (1 - A.sw_gmin) * u                     # band scale: 1 at the sides, gmin at the apex
            top = c + A.sw_up * g
            # align to the real surface just below / above the zone (chest roundness, lobes + cleft)
            zr0 = zb - 2 * A.sw_feather; zr1 = top + A.sw_feather
            k0_ = int(np.argmin(np.abs(ZS - zr0))); k1_ = int(np.argmin(np.abs(ZS - zr1)))
            sw0 = (1 - s_) * zcol(SL, ZS[k0_]) + s_ * zcol(SR, ZS[k0_])
            zt = (ZS[k1_] - c) / g
            sw1 = (1 - s_) * zcol(SL, cL + zt) + s_ * zcol(SR, cR + zt)
            d0 = fy(FO0[i, :, k0_]) - fy(sw0); d1 = fy(FO0[i, :, k1_]) - fy(sw1)
            d0 = 0.0 if np.isnan(d0) else d0; d1 = 0.0 if np.isnan(d1) else d1
            for k, z in enumerate(ZS):
                if z < zb - 2 * A.sw_feather or z > top + A.sw_feather: continue
                def zmap(cs):   # smooth: identity below zlo, shift (c - cs) eased in by smoothstep up to the crease, then band scaled by 1/g
                    zlo = zb - A.sw_feather
                    if z <= c:
                        h = min(max((z - zlo) / (c - zlo), 0.0), 1.0); h = h * h * (3 - 2 * h); return z - (c - cs) * h
                    return cs + (z - c) / g
                col = (1 - s_) * samp(SL, np.full(1, zmap(cL)))[:, 0] + s_ * samp(SR, np.full(1, zmap(cR)))[:, 0]
                if A.sw_align:
                    h = min(max((z - ZS[k0_]) / max(ZS[k1_] - ZS[k0_], 1e-6), 0.0), 1.0); h = h * h * (3 - 2 * h); dy = d0 + (d1 - d0) * h
                    col = np.interp(YS - dy, YS, col)
                wz = min(1.0, max(0.0, (z - (zb - 2 * A.sw_feather)) / A.sw_feather), max(0.0, ((top + A.sw_feather) - z) / A.sw_feather))
                wz = wz * wz * (3 - 2 * wz)
                FOs[i, :, k] = wz * col + (1 - wz) * FOs[i, :, k]; nfill += 1
        out("SWEEP filled %d columns (up %.1f mm, gmin %.2f, below %.1f, feather %.1f)" % (nfill, A.sw_up, A.sw_gmin, A.sw_below, A.sw_feather))
    if A.sweep and A.sw_kink > 0:
        # 1D blur along the crease direction (x, sheared in z with the crease line) in a strip at each sweep border: slope continuous there
        sg = A.sw_kink; hw = 2.5 * sg; r = int(round(2.5 * sg / S)); ks = np.exp(-0.5 * (np.arange(-r, r + 1) * S / sg) ** 2); ks /= ks.sum()
        F1 = FOs.copy()
        for xs0 in (xa, xb):
            i0 = int(np.argmin(np.abs(XS - xs0))); n1 = int(round(hw / S)); idx = np.arange(i0 - n1 - r, i0 + n1 + r + 1)
            cz = np.array([crease_z(i) for i in idx]); pf = np.pad(cz, 6, mode="reflect", reflect_type="odd"); cz = np.convolve(pf, np.ones(13) / 13, "valid")   # crease line (jitter removed)
            cs_ = np.array([(ks * cz[q - r:q + r + 1]).sum() for q in range(r, len(idx) - r)])
            for q in range(r, len(idx) - r):
                acc_ = np.zeros(FOs.shape[1:], np.float32)
                for t in range(-r, r + 1):
                    f = np.clip((ZS + (cz[q + t] - cs_[q - r]) - ZS[0]) / S, 0, len(ZS) - 1.001); k0 = np.floor(f).astype(int); tt = (f - k0).astype(np.float32)
                    Sx = FOs[idx[q + t]]; acc_ += ks[t + r] * (Sx[:, k0] * (1 - tt) + Sx[:, k0 + 1] * tt)
                wk = min(1.0, 2 * (1 - abs(q - r - n1) / n1)); wk = max(wk, 0.0); wk = wk * wk * (3 - 2 * wk)
                F1[idx[q]] = wk * acc_ + (1 - wk) * FOs[idx[q]]
        FOs = F1.astype(np.float32); out("KINK blur sigma %.1f mm at x %.1f / %.1f" % (sg, xa, xb))
    if A.gapfill > 0:   # thin air gaps between tongue and surface -> solid (no paper-thin flaps after the recut)
        n_ = max(1, int(round(A.gapfill / S))); Tb = FT > 0.5
        gap = grow(Tb, n_) & ~Tb & grow(FOs > 0.5, n_) & (FOs <= 0.5)
        FOs = np.where(gap, np.maximum(FOs, 0.75), FOs).astype(np.float32); out("GAPFILL %d cells (%.2f mm)" % (gap.sum(), A.gapfill))
    if A.flapcut > 0:   # material thinner than ~2x flapcut right next to the tongue (paper-thin flaps after the recut) -> air
        n_ = max(1, int(round(A.flapcut / S))); Tb = FT > 0.5
        S0 = (FOs > 0.5) & ~Tb
        er = ~grow(~S0, n_); op_ = grow(er, n_)
        flap = grow(Tb, 2 * n_) & S0 & ~op_
        FOs = np.where(flap, np.minimum(FOs, 0.25), FOs).astype(np.float32); out("FLAPCUT %d cells (%.2f mm)" % (flap.sum(), A.flapcut))
    if os.environ.get("MG_DUMP"):
        xi = [int(np.argmin(np.abs(XS - xv))) for xv in map(float, os.environ.get("MG_DUMPX", "452,458,464,470,476").split(","))]
        np.savez_compressed(os.environ["MG_DUMP"], XS=XS, YS=YS, ZS=ZS, xi=np.array(xi), FO=FO[xi], FT=FT[xi], FOs=FOs[xi], FV=FV[xi], TM=TM[xi])
        out("DUMP", os.environ["MG_DUMP"])
    FVs = gblur(FV, A.sig_v)
    dist = np.minimum(np.minimum(XS - x0, x1 - XS)[:, None, None], np.minimum(ZS - z0, z1 - ZS)[None, None, :]).astype(np.float32)
    w = np.clip(dist / A.feather, 0, 1); w = (w * w * (3 - 2 * w)).astype(np.float32)
    # exact V2 field near the box edges (signed distance by BVH, narrow band) so R meets V2 without a ridge/groove at the cut
    band = (dist < A.feather + 0.01) & grow((FVs > 0.02) & (FVs < 0.98), 3)
    bi = np.nonzero(band); FVx = FVs.copy()
    for n_ in range(len(bi[0])):
        i, j, k = bi[0][n_], bi[1][n_], bi[2][n_]; p_ = Vector((XS[i], YS[j], ZS[k])); sd = 1e9
        for T in (RH, RB):
            l_, nn_, _, d_ = T.find_nearest(p_, 3.0)
            if l_ is not None: sd = min(sd, d_ if (p_ - l_).dot(nn_) >= 0 else -d_)
        if sd < 1e8: FVx[i, j, k] = min(max(0.5 - sd / (2 * S), 0.0), 1.0)
    out("V2 exact band %d cells" % len(bi[0]))
    FVs = FVx; del FVx
    F = w * FOs + (1 - w) * FVs
    F = np.where(dist <= 0, FVs - A.inset, F); del w   # outside the box: just inside V2 so V2 wins the union (no ridge)
    if A.deep > 0:
        deep = ~grow(~(FV > 0.5), int(round(A.deep / S)))
        nfill = (deep & (F <= 0.5)).sum(); F = np.where(deep, np.maximum(F, 1.0), F); out("DEEP V2 interior forced solid, %d cells changed" % nfill)
    F[:, YS > yb, :] = np.maximum(F[:, YS > yb, :], FV[:, YS > yb, :])
    del FO, FT, FVs

    # ---- surface nets on F (iso 0.5), padded outside
    Fp = np.pad(F, 1, mode="constant", constant_values=0.0); IN = Fp > 0.5; del F
    X_ = np.concatenate([[XS[0] - S], XS, [XS[-1] + S]]); Y_ = np.concatenate([[YS[0] - S], YS, [YS[-1] + S]]); Z_ = np.concatenate([[ZS[0] - S], ZS, [ZS[-1] + S]])
    a, b, c = Fp.shape
    cnt = np.zeros((a - 1, b - 1, c - 1), np.uint8)
    OFF = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]
    for dx, dy, dz in OFF: cnt += IN[dx:a - 1 + dx, dy:b - 1 + dy, dz:c - 1 + dz]
    act = np.nonzero((cnt > 0) & (cnt < 8)); del cnt
    ci, cj, ck = act; N = len(ci); lin = np.ravel_multi_index(act, (a - 1, b - 1, c - 1))
    vals = np.stack([Fp[ci + dx, cj + dy, ck + dz] for dx, dy, dz in OFF], 1)
    EDG = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
    acc = np.zeros((N, 3)); n_ = np.zeros(N)
    for ea, eb in EDG:
        va, vb = vals[:, ea], vals[:, eb]; m = (va > 0.5) != (vb > 0.5)
        t = np.where(m, (0.5 - va) / np.where(m, vb - va, 1), 0)
        pa = np.array(OFF[ea], float); pb = np.array(OFF[eb], float)
        acc += m[:, None] * (pa + t[:, None] * (pb - pa)); n_ += m
    loc = acc / n_[:, None]
    VV = np.stack([X_[ci] + loc[:, 0] * S, Y_[cj] + loc[:, 1] * S, Z_[ck] + loc[:, 2] * S], 1)
    def cid(i, j, k): return np.searchsorted(lin, np.ravel_multi_index((i, j, k), (a - 1, b - 1, c - 1)))
    FF = []
    for ax in range(3):
        if ax == 0: s_ = IN[:-1, :, :] != IN[1:, :, :]; lowin = IN[:-1, :, :]
        elif ax == 1: s_ = IN[:, :-1, :] != IN[:, 1:, :]; lowin = IN[:, :-1, :]
        else: s_ = IN[:, :, :-1] != IN[:, :, 1:]; lowin = IN[:, :, :-1]
        i, j, k = np.nonzero(s_); li = lowin[i, j, k]
        if ax == 0: q = [cid(i, j - 1, k - 1), cid(i, j, k - 1), cid(i, j, k), cid(i, j - 1, k)]
        elif ax == 1: q = [cid(i - 1, j, k - 1), cid(i - 1, j, k), cid(i, j, k), cid(i, j, k - 1)]
        else: q = [cid(i - 1, j - 1, k), cid(i, j - 1, k), cid(i, j, k), cid(i - 1, j, k)]
        q = np.stack(q, 1); q[~li] = q[~li][:, ::-1]; FF.append(q)
    FF = np.concatenate(FF)
    me = bpy.data.meshes.new("_TMP_MG_R"); me.vertices.add(N); me.vertices.foreach_set("co", VV.ravel())
    me.loops.add(len(FF) * 4); me.polygons.add(len(FF)); me.loops.foreach_set("vertex_index", FF.ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, len(FF) * 4, 4)); me.update(calc_edges=True)
    R = bpy.data.objects.new("_TMP_MG_R", me); bpy.context.scene.collection.objects.link(R)
    def taubin(o, passes, lam=0.5, mu=-0.53):
        me = o.data; n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
        ed = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
        deg = np.bincount(ed.ravel(), minlength=n).astype(float); deg[deg == 0] = 1
        for _ in range(passes):
            for f in (lam, mu):
                s_ = np.zeros_like(co)
                for kk in range(3): s_[:, kk] = np.bincount(ed[:, 0], co[ed[:, 1], kk], n) + np.bincount(ed[:, 1], co[ed[:, 0], kk], n)
                co = co + f * (s_ / deg[:, None] - co)
        me.vertices.foreach_set("co", co.ravel()); me.update()
    if A.rsmooth: taubin(R, A.rsmooth)
    bm = bmesh.new(); bm.from_mesh(R.data); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    nmR = sum(1 for e in bm.edges if not e.is_manifold); bm.to_mesh(R.data); bm.free()
    out("R surface nets %d verts %d faces, nonmanifold %d" % (N, len(R.data.polygons), nmR))
    if nmR:
        md = R.modifiers.new("rm", "REMESH"); md.mode = "VOXEL"; md.voxel_size = S * 0.8
        dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(R.evaluated_get(dg)); R.modifiers.clear(); R.data = nm
        out("R voxel remeshed -> %d faces" % len(nm.polygons))
    return R

if A.use_r:
    R = bpy.data.objects.get(A.use_r)
    if R is None: fail("no R object " + A.use_r)
    bm = bmesh.new(); bm.from_mesh(R.data); nmR = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    if nmR: fail("R %s nonmanifold %d" % (A.use_r, nmR))
    R.matrix_world.identity() if tuple(R.location) == (0, 0, 0) else fail("R not at origin")
    out("R from %s: %d faces" % (A.use_r, len(R.data.polygons)))
else:
    R = build_R()
if A.r_only:
    R.name = "_MG_R"; R.data.name = "_MG_R"; dst = A.save_as or fail("--r-only needs --save-as")
    bpy.ops.wm.save_as_mainfile(filepath=dst, check_existing=False, compress=False); out("WROTE R-only", dst, len(R.data.polygons)); out("PASS"); os._exit(0)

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

# ---- head region inside the box: above the body top where head sits on body (interface); elsewhere just under the head
GS = 0.5; GX = np.arange(x0 - 1, x1 + 1 + 1e-6, GS); GY = np.arange(YF, yb + 1 + 1e-6, GS)
ZI = np.zeros((len(GX), len(GY))); IFC = np.full((len(GX), len(GY)), np.nan)
for i, x in enumerate(GX):
    for j, y in enumerate(GY):
        hb = RB.ray_cast(Vector((x, y, 400)), Vector((0, 0, -1)), 600)
        hh = RH.ray_cast(Vector((x, y, 0)), Vector((0, 0, 1)), 600)
        bt = hb[0].z if hb[0] is not None else None; hbz = hh[0].z if hh[0] is not None else None
        if hbz is not None and bt is not None and bt >= z0 - 3 and hbz - bt < 0.3: IFC[i, j] = bt   # head sits on body: seam
F_ = np.where(np.isnan(IFC), np.nanmean(IFC), IFC); kn = ~np.isnan(IFC)
for _ in range(3000):   # seam carried smoothly (harmonic) into columns without contact (air under lobes, tongue socket)
    a_ = np.pad(F_, 1, mode="edge"); F_ = np.where(kn, IFC, 0.25 * (a_[:-2, 1:-1] + a_[2:, 1:-1] + a_[1:-1, :-2] + a_[1:-1, 2:]))
inb = ((GX >= x0 + 2) & (GX <= x1 - 2))[:, None] & (GY <= yb - 2)[None, :]   # keep the box rim on the old seam
for _ in range(A.seam_smooth):
    a_ = np.pad(F_, 1, mode="edge"); F_ = np.where(inb, 0.25 * (a_[:-2, 1:-1] + a_[2:, 1:-1] + a_[1:-1, :-2] + a_[1:-1, 2:]), F_)
ZI = np.clip(F_, z0 - 5, z1 + 5)
out("SPLIT interface cells %d, seam z %.1f..%.1f" % (kn.sum(), ZI.min(), ZI.max()))
nx, ny = len(GX), len(GY); V = []; Fq = []
for i in range(nx):
    for j in range(ny): V.append((GX[i], GY[j], ZI[i, j]))
for i in range(nx):
    for j in range(ny): V.append((GX[i], GY[j], z1 + 20))
o_ = nx * ny
def vid(i, j): return i * ny + j
for i in range(nx - 1):
    for j in range(ny - 1):
        Fq.append((vid(i, j), vid(i, j + 1), vid(i + 1, j + 1), vid(i + 1, j))); Fq.append((o_ + vid(i, j), o_ + vid(i + 1, j), o_ + vid(i + 1, j + 1), o_ + vid(i, j + 1)))
for i in range(nx - 1):
    Fq.append((vid(i, 0), vid(i + 1, 0), o_ + vid(i + 1, 0), o_ + vid(i, 0))); Fq.append((vid(i, ny - 1), o_ + vid(i, ny - 1), o_ + vid(i + 1, ny - 1), vid(i + 1, ny - 1)))
for j in range(ny - 1):
    Fq.append((vid(0, j), o_ + vid(0, j), o_ + vid(0, j + 1), vid(0, j + 1))); Fq.append((vid(nx - 1, j), vid(nx - 1, j + 1), o_ + vid(nx - 1, j + 1), o_ + vid(nx - 1, j)))
HRG = mkobj("_TMP_MG_HREG", V, Fq)
bm = bmesh.new(); bm.from_mesh(HRG.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(HRG.data); bm.free()
RH_ = dup(R, "_TMP_MG_RH"); boolean(RH_, HRG, "INTERSECT")
RB_ = dup(R, "_TMP_MG_RB"); boolean(RB_, HRG, "DIFFERENCE")
Hn = dup(H, A.head + "_MG"); boolean(Hn, BX, "DIFFERENCE"); boolean(Hn, RH_, "UNION")
Bn = dup(B, A.body + "_MG"); boolean(Bn, BX, "DIFFERENCE"); boolean(Bn, RB_, "UNION")
def border_w(co):  # 1 at the box edge, 0 beyond --blend mm (front part only)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    dx = np.minimum(np.abs(x - x0), np.abs(x - x1)); dz = np.minimum(np.abs(z - z0), np.abs(z - z1))
    inx = (x > x0 - A.blend) & (x < x1 + A.blend); inz = (z > z0 - A.blend) & (z < z1 + A.blend)
    d = np.where(inz, dx, np.inf); d = np.minimum(d, np.where(inx, dz, np.inf))
    t = np.clip(1 - d / A.blend, 0, 1); t = t * t * (3 - 2 * t)
    return np.where(y < yb - 1.0, t, 0.0)
def taubin_w(o, passes, wfun, lam=0.5, mu=-0.53):
    me = o.data; n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
    ed = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    deg = np.bincount(ed.ravel(), minlength=n).astype(float); deg[deg == 0] = 1; w = wfun(co)
    for _ in range(passes):
        for f in (lam, mu):
            s_ = np.zeros_like(co)
            for kk in range(3): s_[:, kk] = np.bincount(ed[:, 0], co[ed[:, 1], kk], n) + np.bincount(ed[:, 1], co[ed[:, 0], kk], n)
            co = co + (f * w)[:, None] * (s_ / deg[:, None] - co)
    me.vertices.foreach_set("co", co.ravel()); me.update(); return int((w > 0).sum())
if A.blend > 0:
    for o in (Hn, Bn): out("BLEND %s %d verts" % (o.name, taubin_w(o, A.blend_iter, border_w)))
def ledge(o):
    # front height map: head = smoothed original + offset E. In the free zone E is replaced by a biharmonic (C1) blend from its borders.
    lz0, lz1 = map(float, A.ledge.split(",")); g = 0.5
    gx = np.arange(392, 538 + 1e-6, g); gz = np.arange(lz0 - 6, lz1 + 6 + 1e-6, g); TH = bvh(o); keep = [(bvh(bpy.data.objects[k.split(":")[0]]), float(k.split(":")[1])) for k in A.ledge_keep.split(",") if k]
    YH = np.full((len(gx), len(gz)), np.nan); YO = YH.copy(); ok_ = np.zeros(YH.shape, bool); ok_n = ok_.copy(); dv = Vector((0, 1, 0))
    for i, x in enumerate(gx):
        for j, z in enumerate(gz):
            h = TH.ray_cast(Vector((x, -140, z)), dv); q = RO.ray_cast(Vector((x, -140, z)), dv)
            if h[0] is None or q[0] is None: continue
            YH[i, j] = h[0].y; YO[i, j] = q[0].y
            ok_n[i, j] = not any(T.find_nearest(h[0], d)[0] is not None for T, d in keep); ok_[i, j] = ok_n[i, j] and abs(h[1].y) > 0.45
    bad = np.isnan(YH) | np.isnan(YO); r = 4; k = np.exp(-0.5 * (np.arange(-r, r + 1) * g / A.sig) ** 2); W_ = (~bad).astype(float); Y0 = np.where(bad, 0, YO)
    for ax in (0, 1):
        Y0 = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), ax, Y0); W_ = np.apply_along_axis(lambda v: np.convolve(v, k, "same"), ax, W_)
    E = YH - Y0 / np.maximum(W_, 1e-9); bad |= np.abs(E) > 1.8
    free = ok_ & ~bad & (gz[None, :] > (lz0 + 10 * np.exp(-0.5 * ((gx - A.sw_apex[0]) / 8) ** 2))[:, None]) & (gz < lz1)[None, :]   # starts higher in the cleft (crease shape stays)
    def shrink(M, n):
        for _ in range(n): Q = np.pad(M, 1); M = M & Q[:-2, 1:-1] & Q[2:, 1:-1] & Q[1:-1, :-2] & Q[1:-1, 2:]
        return M
    free &= shrink(~bad, 3); free = shrink(free, 1)
    for _ in range(3): Q = np.pad(free, 1); free |= ok_n & ~bad & ((Q[:-2, 1:-1] & Q[2:, 1:-1]) | (Q[1:-1, :-2] & Q[1:-1, 2:]))   # pinholes (steep cells of a union step) belong to the zone
    lab = np.zeros(free.shape, bool); lab[int((464 - gx[0]) / g), int((lz0 + 14 - gz[0]) / g)] = True   # connected to the snout only
    while True:
        Q = np.pad(lab, 1); n_ = free & (lab | Q[:-2, 1:-1] | Q[2:, 1:-1] | Q[1:-1, :-2] | Q[1:-1, 2:])
        if n_.sum() == lab.sum(): break
        lab = n_
    free = lab; E0 = np.where(bad, 0, E); near = ~shrink(~free, 2)
    def lap(U): Q = np.pad(U, 1, mode="edge"); return np.where(near & ~bad, Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:] - 4 * U, 0)
    def lapT(U): Q = np.pad(U, 1); return Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:] - 4 * U
    fixed = np.where(free, 0, E0); al_ = (g / A.ledge_len) ** 4; Aop = lambda U: np.where(free, lapT(lap(np.where(free, U, 0))) + al_ * U, 0)
    b_ = -np.where(free, lapT(lap(fixed)), 0); u = np.zeros_like(E0); rr = b_ - Aop(u); p_ = rr.copy(); rs = (rr * rr).sum(); rs0 = rs; it = 0
    while rs > 1e-14 * rs0 and it < 20000:
        Ap = Aop(p_); a_ = rs / (p_ * Ap).sum(); u += a_ * p_; rr -= a_ * Ap; r2 = (rr * rr).sum(); p_ = rr + r2 / rs * p_; rs = r2; it += 1
    D = np.where(free, u - E0, 0.0)
    for lab_, q in (("max in", D.argmax()), ("max out", D.argmin())): i, j = np.unravel_index(q, D.shape); out("LEDGE %s %.2f at x %.1f z %.1f" % (lab_, D[i, j], gx[i], gz[j]))
    if os.environ.get("MG_LEDGE"): np.savez(os.environ["MG_LEDGE"], gx=gx, gz=gz, D=D, E=E, free=free)
    me = o.data; n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(n, 3)
    fi = (co[:, 0] - gx[0]) / g; fj = (co[:, 2] - gz[0]) / g; m = (fi > 0) & (fj > 0) & (fi < len(gx) - 1.01) & (fj < len(gz) - 1.01) & (co[:, 1] < 0); ix = np.nonzero(m)[0]
    i0 = fi[ix].astype(int); j0 = fj[ix].astype(int); a = fi[ix] - i0; b = fj[ix] - j0
    bl = lambda G: G[i0, j0] * (1 - a) * (1 - b) + G[i0 + 1, j0] * a * (1 - b) + G[i0, j0 + 1] * (1 - a) * b + G[i0 + 1, j0 + 1] * a * b
    front = np.abs(bl(np.where(np.isnan(YH), 1e6, YH)) - co[ix, 1]) < 1.5; d = np.where(front, bl(D), 0.0); co[ix, 1] += d
    me.vertices.foreach_set("co", co.ravel()); me.update()
    out("LEDGE free %.0f mm2 (x %.0f..%.0f), cg %d it, residual %.1e, verts moved %d, dy %.2f..%.2f" % (free.sum() * g * g, gx[free.any(1)].min(), gx[free.any(1)].max(), it, (rs / rs0) ** .5, (np.abs(d) > 1e-4).sum(), d.min(), d.max()))
if A.ledge: ledge(Hn)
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
            cc = sum((f.calc_center_median() for f in g), Vector()) / len(g)
            out("DROP %s loose piece %d faces at (%.1f,%.1f,%.1f)" % (o.name, len(g), *cc)); kill += g
    if kill: bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(o.data)
    bm.free()
def vol(o):
    bm = bmesh.new(); bm.from_mesh(o.data); v = bm.calc_volume(signed=True); bm.free(); return v
ok = True
for o, src in ((Hn, H), (Bn, B)):
    bm, res = shells(o); nmf = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
    out("PART %s faces %d -> %d nonmanifold %d shells %d vol %.0f -> %.0f (%+.2f%%)" % (o.name, len(src.data.polygons), len(o.data.polygons), nmf, len(res), vol(src), vol(o), (vol(o) - vol(src)) / vol(src) * 100))
    ok = ok and nmf == 0 and len(res) == 1
out("GATES topology", "PASS" if ok else "FAIL")

if A.renders:
    os.makedirs(A.renders, exist_ok=True)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "SINGLE"; sc.render.resolution_x = 1200; sc.render.resolution_y = 800
    for o in (Hn, Bn, O): o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    O.location = Vector(O.location) + tsh
    camd = bpy.data.cameras.new("_c"); camd.type = "ORTHO"; camd.clip_end = 2000; cam = bpy.data.objects.new("_c", camd)
    sc.collection.objects.link(cam); sc.camera = cam
    parts = ["V5_PlushArmL", "V5_PlushArmR", A.tongue]
    def shot(fn, objs, tgt, d, scale):
        for o in sc.objects:
            if o.type == "MESH": o.hide_render = o.name not in objs
        d = Vector(d).normalized(); t = Vector(tgt); cam.location = t + d * 500; camd.ortho_scale = scale
        cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(A.renders, fn); bpy.ops.render.render(write_still=True)
    views = [("F", (464, -55, 175), (0, -1, -0.3), 100), ("Fwide", (464, -40, 200), (0, -1, 0.1), 200),
             ("FR", (500, -40, 175), (0.7, -0.7, -0.2), 90), ("FL", (428, -40, 175), (-0.7, -0.7, -0.2), 90)]
    for nm_, tgt, d, s in views:
        shot(nm_ + "_new.png", [Hn.name, Bn.name], tgt, d, s)
        shot(nm_ + "_new_parts.png", [Hn.name, Bn.name] + parts, tgt, d, s)
        shot(nm_ + "_orig.png", [O.name], tgt, d, s)
    shot("below_head.png", [Hn.name], (464, -40, 172), (0, -0.55, -1), 130)
    shot("belowfront_head.png", [Hn.name], (464, -50, 172), (0, -1, -0.6), 120)
    shot("belowfront_head_tongue.png", [Hn.name, A.tongue], (464, -50, 172), (0, -1, -0.6), 120)
    shot("tongue_closeup_parts.png", [Hn.name, Bn.name, A.tongue], (464, -60, 172), (0.3, -1, -0.2), 50)
    shot("tongue_closeup_socket.png", [Hn.name, Bn.name], (464, -60, 172), (0.3, -1, -0.2), 50)
    for n_, spec in enumerate([v for v in os.environ.get("MG_LOOK", "").split(";") if v]):   # x,y,z,scale,dx,dy,dz
        q = list(map(float, spec.split(",")))
        shot("look%d_parts.png" % n_, [Hn.name, Bn.name, A.tongue], q[:3], q[4:7], q[3]); shot("look%d.png" % n_, [Hn.name, Bn.name], q[:3], q[4:7], q[3])
    O.location = Vector(O.location) - tsh
    out("RENDERS", A.renders)

for o in (R, BX, HRG, RH_, RB_):  # R removed too (also a --use-r input)
    me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
if A.dry: out("DRY nothing saved"); os._exit(0)
if not ok: fail("gates failed, not saved")
for o, src in ((Hn, H), (Bn, B)):
    old = src.data; src.data = o.data; me = o.data
    if src.data != me: fail("mesh swap refused for %s, not saved" % src.name)
    bpy.data.objects.remove(o); me.name = src.name
    if old.users == 0: bpy.data.meshes.remove(old)
dst = A.save_as or bpy.data.filepath
bpy.ops.wm.save_as_mainfile(filepath=dst, check_existing=False, compress=False)
out("WROTE", dst, "head", len(H.data.polygons), "body", len(B.data.polygons)); out("PASS")
