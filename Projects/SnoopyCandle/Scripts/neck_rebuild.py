# Rebuild ChubbyBeagle neck band (head underside + body top) from the ORIGINAL, low-passed (no fur), re-cut along its crease.
#  blender -b <blend> --python neck_rebuild.py -- --expect-head N --expect-body N [--renders DIR] [--dry]
# Rays from C0 (elevation phi, azimuth theta) sample: original (first exit), V2 head/body (last exit).
# Arms/tongue (and ears) masked -> filled as if absent (recut later). Gaussian low-pass --lp mm kills fur ripples.
# Band phi_bot(theta)..phi_top(theta) (surface z --zlo .. --zhi, --zhi-ear near ears) blends to V2 at both rims.
# Crease = min radius per theta (masked thetas interpolated). Head = band above cone(crease) and above back plane.
# Head_new = (Head - W) U (NS & HeadRegion); Body_new = (Body - W) U (NS - HeadRegion). W = band cone sector.
import bpy, bmesh, sys, os, math, argparse, shutil, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ap = argparse.ArgumentParser()
ap.add_argument("--head", default="V5_Head"); ap.add_argument("--body", default="V5_Body")
ap.add_argument("--ref", default="ChubbyBeagle_FULL_ORIGINAL_Scaled"); ap.add_argument("--t", default="254.88,-240.58,112.48", help="add to ref world -> V2 frame")
ap.add_argument("--expect-head", type=int, default=-1); ap.add_argument("--expect-body", type=int, default=-1)
ap.add_argument("--c0", default="464,-12,172")
ap.add_argument("--zlo", type=float, default=150); ap.add_argument("--zhi", type=float, default=190)
ap.add_argument("--zhi-ear", type=float, default=182); ap.add_argument("--ear-deg", type=float, default=30)
ap.add_argument("--blend", type=float, default=4.0, help="mm at top rim blending to V2 surface")
ap.add_argument("--blend-bot", type=float, default=8.0)
ap.add_argument("--ext", type=float, default=1.5, help="deg the new band extends past each rim, 0.05 mm inside V2")
ap.add_argument("--lp", type=float, default=1.5, help="gaussian sigma mm")
ap.add_argument("--mask", default="V5_PlushArmL,V5_PlushArmR,V5_PlushTongue,V5_PlushEarR,_TMP_PREVIEW_EarL_Seated")
ap.add_argument("--mask-gap", type=float, default=2.0)
ap.add_argument("--vfill", default="NONE", help="mask parts filled top-to-bottom (others around the neck)")
ap.add_argument("--hfill", default="NONE", help="mask parts filled by smooth 2D (harmonic) fill from the original around them (keeps cheek lobes)")
ap.add_argument("--hgap", type=float, default=1.0, help="mask gap mm for --hfill parts"); ap.add_argument("--hdilate", type=float, default=1.0)
ap.add_argument("--hiter", type=int, default=6000); ap.add_argument("--v2floor", default="", help="th_lo,th_hi,zmin: in this front window (deg) above zmin the surface goes no deeper than the old V2 (cleft between cheek lobes)"); ap.add_argument("--zhi-front", default="", help="th_lo,th_hi,z: band top z in this theta window (cover the old tongue socket)"); ap.add_argument("--union-exit", action="store_true", help="original = overlapping shells: sample the exit of their union"); ap.add_argument("--front-fill", default="", help="th_lo,th_hi,zmin: here solid = everything behind the original seen from the front (-Y); fills undercuts under the cheek lobes"); ap.add_argument("--hback", type=float, default=0.3, help="hfill surface kept this far behind the part (mm)")
ap.add_argument("--dilate", type=float, default=2.5, help="mm mask dilation")
ap.add_argument("--core", type=float, default=8.0, help="mm hollow core radius around C0 (old cut kept inside)")
ap.add_argument("--min-shell", type=int, default=2000, help="drop loose pieces smaller than this (faces)")
ap.add_argument("--wmargin", type=float, default=250.0, help="old surface removed up to this far outside the new band")
ap.add_argument("--dilate-v", type=float, default=5.0); ap.add_argument("--blend-v", type=float, default=4.0)
ap.add_argument("--kink", default="7.2,174.1"); ap.add_argument("--angle", type=float, default=32.5)
ap.add_argument("--dth", type=float, default=0.5); ap.add_argument("--dph", type=float, default=0.25)
ap.add_argument("--nph", type=int, default=0, help="rows in band (0 = auto ~0.5 mm)")
ap.add_argument("--renders", default=""); ap.add_argument("--dry", action="store_true")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
T0 = time.time()
def out(*a): print("[%5.1fs]" % (time.time() - T0), *a); sys.stdout.flush()
def fail(m): out("FAIL", m); os._exit(1)

H = bpy.data.objects.get(A.head); B = bpy.data.objects.get(A.body); O = bpy.data.objects.get(A.ref)
if not (H and B and O): fail("missing objects")
for o, e in ((H, A.expect_head), (B, A.expect_body)):
    if e >= 0 and len(o.data.polygons) != e: fail("%s faces %d != expected %d" % (o.name, len(o.data.polygons), e))
    if tuple(o.location) != (0, 0, 0) or tuple(o.rotation_euler) != (0, 0, 0): fail("%s not at origin" % o.name)
C0 = Vector(map(float, A.c0.split(","))); tsh = Vector(map(float, A.t.split(",")))
ky, kz = map(float, A.kink.split(",")); tg = math.tan(math.radians(A.angle))

def bvh(o, shift=Vector()):
    M = o.matrix_world
    return BVHTree.FromPolygons([M @ v.co + shift for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
RO = bvh(O, tsh); RH = bvh(H); RB = bvh(B)
MKN = [n for n in A.mask.split(",") if n in bpy.data.objects]
for n in MKN:  # mating parts must be seated (moved-aside parts would mask the wrong area)
    if (Vector(bpy.data.objects[n].location) - Vector((220, 0, 0))).length > 1e-3: fail("%s not seated: location %s (expected 220,0,0)" % (n, tuple(round(x, 2) for x in bpy.data.objects[n].location)))
MK = [bvh(bpy.data.objects[n]) for n in MKN]
VERT = [k for k, n in enumerate(MKN) if n in A.vfill.split(",")]
HARM = [k for k, n in enumerate(MKN) if n in A.hfill.split(",")]
out("BVH ready, masks", len(MK))

def first_exit(T, d):
    if not A.union_exit:
        h = T.ray_cast(C0, d, 400); return h[3] if h[0] is not None else np.nan
    # overlapping shells: start inside (depth 1), exit = first point where depth reaches 0
    dep = 1
    for r_, outw in all_hits(T, d):
        dep += -1 if outw else 1
        if dep <= 0: return r_
    return np.nan


FF = tuple(map(float, A.front_fill.split(","))) if A.front_fill else None
YM = Vector((0, -1, 0))
def front_solid(q): return RO.ray_cast(q, YM, 400)[0] is not None  # something of the original in front of q
def front_exit(d, r):
    q = C0 + d * r
    if q.z < FF[2] or not front_solid(q + d * 0.05): return r
    t0, t1 = r, r
    while t1 < r + 40 and front_solid(C0 + d * t1): t0 = t1; t1 += 0.5
    for _ in range(12):
        tm = 0.5 * (t0 + t1)
        if front_solid(C0 + d * tm): t0 = tm
        else: t1 = tm
    return 0.5 * (t0 + t1)
def all_hits(T, d):
    p = C0.copy(); tot = 0.0; res = []
    for _ in range(16):
        h = T.ray_cast(p, d, 400)
        if h[0] is None: break
        tot += h[3] + 1e-3; res.append((tot, h[1].dot(d) > 0)); p = h[0] + d * 1e-3
    return res
def v2_exit(d, near):
    ex = [r for r, o in all_hits(RH, d) + all_hits(RB, d) if o]
    if not ex: return np.nan
    return min(ex, key=lambda r: abs(r - near))
TH = np.radians(np.arange(0, 360, A.dth)); PH = np.radians(np.arange(-40, 35 + 1e-9, A.dph))
NT, NP = len(TH), len(PH)
def dirv(t, p): return Vector((math.cos(p) * math.cos(t), math.cos(p) * math.sin(t), math.sin(p)))
RO_ = np.full((NT, NP), np.nan); MASK = np.zeros((NT, NP), bool); MASKV = np.zeros((NT, NP), bool); MASKH = np.zeros((NT, NP), bool); TR = np.full((NT, NP), np.nan)
for i, t in enumerate(TH):
    for j, p in enumerate(PH):
        d = dirv(t, p); r = first_exit(RO, d)
        if FF and not np.isnan(r) and FF[0] <= math.degrees(t) <= FF[1]:
            r = front_exit(d, r)
        RO_[i, j] = r
        if np.isnan(r): MASK[i, j] = True; continue
        hp = C0 + d * r
        for k, T in enumerate(MK):
            if k in HARM:  # mask only where the part shows: its front (last exit) at/over the original surface, or close to it
                exs = [rr for rr, oo in all_hits(T, d) if oo]
                vis = bool(exs) and max(exs) >= r - A.hgap
                if vis or T.find_nearest(hp, A.hgap)[0] is not None:
                    MASK[i, j] = True; MASKH[i, j] = True
                    if exs and max(exs) >= r - 0.2: TR[i, j] = max(exs)  # clamp only where it sticks out
                continue
            h = T.ray_cast(C0, d, r + 0.5); n = T.find_nearest(hp, A.mask_gap)
            if h[0] is not None or n[0] is not None:
                MASK[i, j] = True
                if k in VERT: MASKV[i, j] = True
out("RAYS orig %d x %d, masked %.1f%% (top-to-bottom %d cells) masks %s vfill %s" % (NT, NP, 100 * MASK.mean(), MASKV.sum(), MKN, VERT))

# ---- low-pass (normalized gaussian, masked cells weight 0), then harmonic fill of masked cells
def gauss1d(a, w, sig, axis, periodic):
    if sig < 0.3: return a, w
    k = int(math.ceil(3 * sig)); x = np.arange(-k, k + 1); g = np.exp(-0.5 * (x / sig) ** 2)
    def conv(v):
        v = np.moveaxis(v, axis, 0)
        if periodic: vp = np.concatenate([v[-k:], v, v[:k]])
        else: vp = np.concatenate([np.repeat(v[:1], k, 0) * 0, v, np.repeat(v[-1:], k, 0) * 0])
        r = sum(g[m] * vp[m:m + v.shape[0]] for m in range(2 * k + 1))
        return np.moveaxis(r, 0, axis)
    return conv(a * w), conv(w)
Wt = (~MASK).astype(float); R0 = np.where(MASK, 0, RO_)
rbar = np.nanmean(np.where(MASK, np.nan, RO_))
# theta pass: per row sigma differs (cos phi); use rbar
num = np.zeros_like(R0); den = np.zeros_like(R0)
for j, p in enumerate(PH):
    s = A.lp / (rbar * math.cos(p) * math.radians(A.dth))
    a, w = gauss1d(R0[:, j:j + 1] , Wt[:, j:j + 1], s, 0, True); num[:, j:j + 1] = a; den[:, j:j + 1] = w
R1 = np.where(den > 1e-6, num / np.maximum(den, 1e-9), np.nan); W1 = (den > 0.3).astype(float) * (~MASK)
a, w = gauss1d(np.nan_to_num(R1), W1, A.lp / (rbar * math.radians(A.dph)), 1, False)
RL = np.where(w > 1e-6, a / np.maximum(w, 1e-9), np.nan)
def blur2(a, sig_mm):
    out_ = np.zeros_like(a); W2 = np.ones_like(a)
    for j, p in enumerate(PH):
        x_, w_ = gauss1d(a[:, j:j + 1], W2[:, j:j + 1], sig_mm / (rbar * math.cos(p) * math.radians(A.dth)), 0, True)
        out_[:, j:j + 1] = x_ / w_
    x_, w_ = gauss1d(out_, W2, sig_mm / (rbar * math.radians(A.dph)), 1, False); return x_ / w_
def shift_phi(m, k):
    if k > 0: return np.c_[np.zeros((m.shape[0], k), bool), m[:, :-k]]
    return np.c_[m[:, -k:], np.zeros((m.shape[0], -k), bool)]
MASK0 = MASK | np.isnan(RL)
def dilate(M0, mm):
    MD = M0.copy()
    kp = max(1, int(round(mm / (rbar * math.radians(A.dph)))))
    for k in range(1, kp + 1): MD |= shift_phi(M0, k) | shift_phi(M0, -k)
    MT = MD.copy()
    for j, p in enumerate(PH):
        kt = max(1, int(round(mm / (rbar * math.cos(p) * math.radians(A.dth)))))
        col = MD[:, j].copy()
        for k in range(1, kt + 1): col |= np.roll(MD[:, j], k) | np.roll(MD[:, j], -k)
        MT[:, j] = col
    return MT
def ramp(core, mm):  # 1 on core, smooth fall to 0 about mm outside
    w = np.clip(blur2(core.astype(float), mm / 2.0) * 2.0, 0, 1); w[core] = 1.0; return w * w * (3 - 2 * w)
MASKA = MASK0 & ~MASKV & ~MASKH
FH = dilate(MASKA, A.dilate); FV = dilate(MASKV, A.dilate_v); FVw = dilate(MASKV, A.dilate_v + A.blend_v)
# arms/ears: fill along the circumference per row (head underside / neck continue across the arm), smoothed
RA = RL.copy()
for j in range(NP):
    g_ = ~FH[:, j]
    if g_.sum() >= 2:
        RA[:, j] = np.where(g_, RL[:, j], np.interp(TH, np.r_[TH[g_] - 2 * np.pi, TH[g_], TH[g_] + 2 * np.pi], np.r_[RL[g_, j], RL[g_, j], RL[g_, j]]))
RA = np.where(np.isnan(RA), np.nanmean(RA), RA); RA = blur2(RA, A.lp)
wa = ramp(FH, 2 * A.lp)
RL = np.where(np.isnan(RL), RA, RL); RL = wa * RA + (1 - wa) * RL
# hfill parts: harmonic (Laplace) fill of the hidden cells from the surrounding original (anisotropic grid weights)
FHH = dilate(MASKH, A.hdilate) if MASKH.any() else MASKH
if FHH.any():
    wt_ = (1.0 / (np.cos(PH) * math.radians(A.dth)) ** 2)[None, :]; wp_ = 1.0 / math.radians(A.dph) ** 2
    U = RL.copy()
    for j in range(NP):  # start from per-row interpolation (fast convergence)
        g_ = ~FHH[:, j] & ~np.isnan(U[:, j])
        if g_.sum() >= 2: U[:, j] = np.where(g_, U[:, j], np.interp(TH, np.r_[TH[g_] - 2 * np.pi, TH[g_], TH[g_] + 2 * np.pi], np.r_[U[g_, j], U[g_, j], U[g_, j]]))
    Ub = U.copy()
    for _ in range(A.hiter):
        up_ = np.c_[U[:, 1:], U[:, -1:]]; dn_ = np.c_[U[:, :1], U[:, :-1]]
        Un = (wt_ * (np.roll(U, 1, 0) + np.roll(U, -1, 0)) + wp_ * (up_ + dn_)) / (2 * wt_ + 2 * wp_)
        U = np.where(FHH, Un, Ub)
    clamp = ~np.isnan(TR) & (U > TR - A.hback)
    U = np.where(clamp, TR - A.hback, U)
    RL = U
    out("HFILL clamped behind part %d cells;" % clamp.sum(), " cells %d (dilated %d) iters %d" % (MASKH.sum(), FHH.sum(), A.hiter))
# tongue: current V2 surface (already sealed + recut around the tongue), faded out over --blend-v mm
RV = RL.copy(); RVn = 0
for i in range(NT):
    for j in np.where(FVw[i])[0]:
        d = dirv(TH[i], PH[j])
        ex = [r for r, o in all_hits(RH, d) + all_hits(RB, d) if o and r < RL[i, j] + 15]
        if not ex: continue
        RV[i, j] = max(ex) if MASKV[i, j] else min(ex, key=lambda r: abs(r - RL[i, j])); RVn += 1
wv = np.zeros_like(RL); wv[FVw] = 1.0
wv = np.clip(blur2(FV.astype(float), A.blend_v / 2.0) * 2.0, 0, 1); wv[FV] = 1.0; wv[~FVw] = 0.0; wv = wv * wv * (3 - 2 * wv)
RL = wv * RV + (1 - wv) * RL
FILL = FH | FVw | FHH
if A.v2floor:
    tl_, th_, zf_ = map(float, A.v2floor.split(",")); nfl = 0
    for i in range(NT):
        dg_ = math.degrees(TH[i]); wth = min(1.0, max(0.0, min(dg_ - tl_, th_ - dg_) / 3.0))
        if wth <= 0: continue
        for j in range(NP):
            if C0.z + RL[i, j] * math.sin(PH[j]) < zf_: continue
            rv = v2_exit(dirv(TH[i], PH[j]), RL[i, j])
            if not np.isnan(rv) and rv > RL[i, j]: RL[i, j] += wth * (rv - RL[i, j]); nfl += 1
    RL = np.where(np.isnan(RL), np.nanmean(RL), RL)
    out("V2FLOOR raised %d cells in %s" % (nfl, A.v2floor))
if os.environ.get("NR_COL"):
    ic = int(round(float(os.environ["NR_COL"]) / A.dth)) % NT
    for j in range(0, NP, 4):
        if not (-5 < math.degrees(PH[j]) < 35): continue
        dd = dirv(TH[ic], PH[j]); q1 = C0 + dd * RO_[ic, j] if not np.isnan(RO_[ic, j]) else None; q2 = C0 + dd * RL[ic, j]
        out("COL phi %5.1f raw y %s z %s | final y %.1f z %.1f mask %d fill %d" % (math.degrees(PH[j]), "%.1f" % q1.y if q1 else "-", "%.1f" % q1.z if q1 else "-", q2.y, q2.z, MASK[ic, j], FILL[ic, j]))
out("LOWPASS sigma %.1f mm, filled %d cells, tongue cells from V2 %d" % (A.lp, FILL.sum(), RVn))

# ---- surface z per cell, band rows, crease
Pz = C0.z + RL * np.sin(PH)[None, :]
def row_at_z(i, z, from_top):
    col = Pz[i]
    js = range(NP - 1, -1, -1) if from_top else range(NP)
    # first crossing scanning from the band centre outward
    jc = int(np.argmin(np.abs(PH)))
    if from_top:
        for j in range(jc, NP - 1):
            if col[j] <= z < col[j + 1] or col[j + 1] <= z < col[j]: return PH[j] + (PH[j + 1] - PH[j]) * (z - col[j]) / (col[j + 1] - col[j])
        return PH[-2]
    for j in range(jc, 0, -1):
        if col[j - 1] <= z < col[j] or col[j] <= z < col[j - 1]: return PH[j - 1] + (PH[j] - PH[j - 1]) * (z - col[j - 1]) / (col[j] - col[j - 1])
    return PH[1]
deg = np.degrees(TH)
near_ear = np.minimum(np.abs(((deg + 180) % 360) - 180), np.abs(deg - 180)) < A.ear_deg
zt_ = np.where(near_ear, A.zhi_ear, A.zhi).astype(float)
if A.zhi_front:
    fl_, fh_, fz_ = map(float, A.zhi_front.split(","))
    zt_ = np.where((deg >= fl_) & (deg <= fh_), fz_, zt_)
ph_top = np.array([row_at_z(i, zt_[i], True) for i in range(NT)])
ph_bot = np.array([row_at_z(i, A.zlo, False) for i in range(NT)])
def smooth_c(a, n=9):
    k = np.ones(n) / n; ap_ = np.r_[a[-n:], a, a[:n]]; return np.convolve(ap_, k, "same")[n:-n]
ph_top = smooth_c(smooth_c(ph_top)); ph_bot = smooth_c(smooth_c(ph_bot))
# crease: min radius in phi window [-15, +10] deg, unmasked columns
jw = (np.degrees(PH) > -15) & (np.degrees(PH) < 10)
phc = np.full(NT, np.nan)
for i in range(NT):
    col = np.where(jw & ~FILL[i], RL[i], np.inf)
    if np.isfinite(col).sum() < 10 or FILL[i, jw].mean() > 0.3: continue
    j = int(np.argmin(col))
    if 0 < j < NP - 1 and np.isfinite(col[j - 1:j + 2]).all():
        a_, b_, c_ = col[j - 1], col[j], col[j + 1]; dd = a_ - 2 * b_ + c_
        phc[i] = PH[j] + (0.5 * (a_ - c_) / dd if dd > 0 else 0) * (PH[1] - PH[0])
    else: phc[i] = PH[j]
good = ~np.isnan(phc)
out("CREASE clean columns %d / %d" % (good.sum(), NT))
phc = np.interp(TH, np.r_[TH[good] - 2 * np.pi, TH[good], TH[good] + 2 * np.pi], np.r_[phc[good], phc[good], phc[good]])
phc = smooth_c(smooth_c(phc, 7), 7)
def interp_r(i, p): return np.interp(p, PH, RL[i])
zc = np.array([C0.z + interp_r(i, phc[i]) * math.sin(phc[i]) for i in range(NT)])
out("CREASE z %.2f..%.2f (theta of min %d, max %d deg)" % (zc.min(), zc.max(), deg[zc.argmin()], deg[zc.argmax()]))

# ---- V2 radii at band rims (last exit of head for top rim, body for bottom rim) + blend
nph = A.nph or int(np.ceil(np.median((ph_top - ph_bot) * rbar) / 0.5))
U = np.linspace(0, 1, nph)
NE = 3; NSr = np.zeros((NT, nph + 2 * NE)); NSp = np.zeros((NT, nph + 2 * NE)); dev_rim = []
for i, t in enumerate(TH):
    ps = ph_bot[i] + (ph_top[i] - ph_bot[i]) * U
    r = interp_r(i, ps)
    rt = v2_exit(dirv(t, ps[-1]), r[-1]); rb = v2_exit(dirv(t, ps[0]), r[0])
    if np.isnan(rt) or np.isnan(rb): fail("rim ray missed V2 at theta %.1f" % deg[i])
    dev_rim.append((rt - r[-1], rb - r[0]))
    arc = (ps - ps[0]) * r; L = arc[-1]
    wt = np.clip(1 - (L - arc) / A.blend, 0, 1); wb = np.clip(1 - arc / A.blend_bot, 0, 1)
    wt = wt * wt * (3 - 2 * wt); wb = wb * wb * (3 - 2 * wb)
    rr = r + wt * (rt - r[-1]) + wb * (rb - r[0])
    # extensions past each rim: V2 surface 0.05 mm inside (hidden in the old part, so the union fuses)
    e = math.radians(A.ext); ne = NE
    pe_b = ps[0] - e * np.linspace(1, 1.0 / ne, ne); pe_t = ps[-1] + e * np.linspace(1.0 / ne, 1, ne)
    rb_e = [v2_exit(dirv(t, q), rb) - 0.05 for q in pe_b]; rt_e = [v2_exit(dirv(t, q), rt) - 0.05 for q in pe_t]
    NSr[i] = np.r_[rb_e, rr, rt_e]; NSp[i] = np.r_[pe_b, ps, pe_t]
dev_rim = np.array(dev_rim)
out("RIM signed median top %+.2f bottom %+.2f" % (np.median(dev_rim[:, 0]), np.median(dev_rim[:, 1])))
out("RIM V2-vs-lowpassed-orig top p50 %.2f p95 %.2f max %.2f | bottom p50 %.2f p95 %.2f max %.2f mm" % (
    np.median(np.abs(dev_rim[:, 0])), np.percentile(np.abs(dev_rim[:, 0]), 95), np.abs(dev_rim[:, 0]).max(),
    np.median(np.abs(dev_rim[:, 1])), np.percentile(np.abs(dev_rim[:, 1]), 95), np.abs(dev_rim[:, 1]).max()))

# ---- solids
Ct = C0 + Vector((0, 0, 0.05)); Cb = C0 - Vector((0, 0, 0.05))
def mkobj(name, V, F):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.validate(); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def sector(rr, pp, apb, apt):
    nt, n = rr.shape; V = []
    for i in range(nt):
        for k in range(n):
            d = dirv(TH[i], pp[i, k]); V.append(C0 + d * rr[i, k])
    V.append(apb); V.append(apt); ib = nt * n; it = ib + 1; F = []
    for i in range(nt):
        i2 = (i + 1) % nt
        for k in range(n - 1):
            F.append((i * n + k, i2 * n + k, i2 * n + k + 1, i * n + k + 1))
        F.append((ib, i2 * n, i * n)); F.append((it, i * n + n - 1, i2 * n + n - 1))
    return V, F
def ring(rr, pp, rin):  # annular sector: rays pp from r=rin to r=rr (hollow core around C0, no pinch)
    nt, n = rr.shape; V = []
    for i in range(nt):
        for k in range(n):
            d = dirv(TH[i], pp[i, k]); V.append(C0 + d * rr[i, k])
    for i in range(nt):
        for k in range(n):
            d = dirv(TH[i], pp[i, k]); V.append(C0 + d * rin)
    o_ = nt * n; F = []
    for i in range(nt):
        i2 = (i + 1) % nt
        for k in range(n - 1):
            F.append((i * n + k, i2 * n + k, i2 * n + k + 1, i * n + k + 1))
            F.append((o_ + i * n + k, o_ + i * n + k + 1, o_ + i2 * n + k + 1, o_ + i2 * n + k))
        F.append((i * n, i * n + o_, i2 * n + o_, i2 * n))
        F.append((i * n + n - 1, i2 * n + n - 1, i2 * n + n - 1 + o_, i * n + n - 1 + o_))
    return V, F
NS = mkobj("_TMP_NS", *ring(NSr, NSp, A.core))
Wo = mkobj("_TMP_W", *ring(NSr[:, NE:-NE] + A.wmargin, NSp[:, NE:-NE], A.core))
# head region: cone above crease (phi from phc to 80 deg) intersected with half-space above back plane
cp = np.c_[phc, np.full(NT, math.radians(80))]
CU = mkobj("_TMP_CU", *sector(np.c_[np.full(NT, 300.0), np.full(NT, 300.0)], cp, C0 - Vector((0, 0, 0.0)), C0 + Vector((0, 0, 400))))
def pz(y): return kz + tg * (y - ky)
x0, x1, y0, y1 = 200, 800, -300, 300
HSV = [(x0, y0, pz(y0)), (x1, y0, pz(y0)), (x1, y1, pz(y1)), (x0, y1, pz(y1)), (x0, y0, 900), (x1, y0, 900), (x1, y1, 900), (x0, y1, 900)]
HS = mkobj("_TMP_HS", HSV, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
out("SOLIDS NS rows %d (%.2f mm), cols %d" % (nph, np.median((ph_top - ph_bot) * rbar) / (nph - 1), NT))

def boolean(o, other, op):
    md = o.modifiers.new("b", "BOOLEAN"); md.operation = op; md.object = other; md.solver = "MANIFOLD"
    dg = bpy.context.evaluated_depsgraph_get(); nm = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); old = o.data; o.data = nm; nm.name = o.name
    if old.users == 0: bpy.data.meshes.remove(old)
    if len(nm.polygons) == 0: fail("boolean %s %s %s -> empty" % (o.name, op, other.name))
def dup(o, name):
    c = o.copy(); c.data = o.data.copy(); c.name = name; bpy.context.scene.collection.objects.link(c); return c
HR = dup(CU, "_TMP_HR"); boolean(HR, HS, "INTERSECT")
NSH = dup(NS, "_TMP_NSH"); boolean(NSH, HR, "INTERSECT")
NSB = dup(NS, "_TMP_NSB"); boolean(NSB, HR, "DIFFERENCE")
Hn = dup(H, A.head + "_NR"); boolean(Hn, Wo, "DIFFERENCE"); boolean(Hn, NSH, "UNION")
Bn = dup(B, A.body + "_NR"); boolean(Bn, Wo, "DIFFERENCE"); boolean(Bn, NSB, "UNION")

def drop_small(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); seen = set(); kill = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); grp = []
        while st:
            x = st.pop(); grp.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        if len(grp) < A.min_shell:
            c = sum((g.calc_center_median() for g in grp), Vector()) / len(grp)
            out("DROP %s loose piece %d faces at (%.1f,%.1f,%.1f)" % (o.name, len(grp), *c)); kill += grp
    if kill: bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(o.data)
    bm.free()
drop_small(Hn); drop_small(Bn)
def stats(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold); vol = bm.calc_volume(signed=True)
    seen = set(); shells = []
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); n = 0; cs = Vector()
        while st:
            x = st.pop(); n += 1; cs += x.calc_center_median()
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        shells.append(n)
        if n < 5000: out("  shell %s %d faces at (%.1f,%.1f,%.1f)" % (o.name, n, *(cs / n)))
    mang = 180.0
    for f in bm.faces:
        if len(f.verts) == 3:
            for l in f.loops: mang = min(mang, math.degrees(l.calc_angle()))
    bm.free(); return len(o.data.polygons), nm, vol, sorted(shells, reverse=True), mang
def vol(o):
    bm = bmesh.new(); bm.from_mesh(o.data); v = bm.calc_volume(signed=True); bm.free(); return v
sh = stats(Hn); sb = stats(Bn); v0 = vol(H) + vol(B)
for o, s, src in ((Hn, sh, H), (Bn, sb, B)):
    out("PART %s faces %d -> %d nonmanifold %d shells %d %s vol %.0f -> %.0f (%+.2f%%) min angle %.2f" % (
        o.name, len(src.data.polygons), s[0], s[1], len(s[3]), s[3][1:5], vol(src), s[2], (s[2] - vol(src)) / vol(src) * 100, s[4]))
out("CHECK total vol %+.3f%%" % ((sh[2] + sb[2] - v0) / v0 * 100))
ok = sh[1] == 0 and sb[1] == 0 and len(sh[3]) == 1 and len(sb[3]) == 1
out("GATES topology", "PASS" if ok else "FAIL")

if A.renders:
    os.makedirs(A.renders, exist_ok=True)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "SINGLE"; sc.render.resolution_x = 1000; sc.render.resolution_y = 800
    for o in (Hn, Bn, O):
        o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    O.location = Vector(O.location) + tsh
    camd = bpy.data.cameras.new("_c"); camd.type = "ORTHO"; cam = bpy.data.objects.new("_c", camd)
    sc.collection.objects.link(cam); sc.camera = cam
    parts = ["V5_PlushArmL", "V5_PlushArmR", "V5_PlushTongue"]
    def shot(fn, objs, tgt, d, scale):
        for o in sc.objects:
            if o.type == "MESH": o.hide_render = o.name not in objs
        d = Vector(d).normalized(); t = Vector(tgt); cam.location = t + d * 500; camd.ortho_scale = scale
        cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(A.renders, fn); bpy.ops.render.render(write_still=True)
    views = [("F", (464, -55, 175), (0, -1, -0.3), 100), ("R", (521, -10, 172), (1, 0, -0.15), 70),
             ("L", (405, -10, 172), (-1, 0, -0.15), 70), ("FR", (500, -40, 175), (0.7, -0.7, -0.2), 90),
             ("FL", (428, -40, 175), (-0.7, -0.7, -0.2), 90), ("BR", (500, 30, 180), (0.7, 0.7, -0.1), 100)]
    for nm_, tgt, d, s in views:
        shot(nm_ + "_new.png", [Hn.name, Bn.name], tgt, d, s)
        shot(nm_ + "_old.png", [H.name, B.name], tgt, d, s)
        shot(nm_ + "_orig.png", [O.name], tgt, d, s)
        shot(nm_ + "_new_parts.png", [Hn.name, Bn.name] + parts, tgt, d, s)
    Hn.location.z += 30
    shot("exploded_FR.png", [Hn.name, Bn.name], (464, -12, 190), (0.6, -1, 0.35), 220)
    shot("exploded_BR.png", [Hn.name, Bn.name], (464, -12, 190), (0.6, 1, 0.35), 220)
    Hn.location.z -= 30
    shot("head_under.png", [Hn.name], (464, -12, 172), (0, -0.3, -1), 160)
    shot("body_top.png", [Bn.name], (464, -12, 172), (0, -0.3, 1), 160)
    O.location = Vector(O.location) - tsh
    out("RENDERS", A.renders)

if os.environ.get("NR_PROBE"):  # debug: front rays (+Y) at x through z range: first hit y per object
    px = float(os.environ["NR_PROBE"]); TT = {"orig": RO, "H_old": RH, "B_old": RB, "H_new": bvh(Hn), "B_new": bvh(Bn), "NS": bvh(NS), "tongue": bvh(bpy.data.objects["V5_PlushTongue"])}
    for z in range(176, 212, 2):
        row = []
        for k_, T_ in TT.items():
            h = T_.ray_cast(Vector((px, -200, z)), Vector((0, 1, 0)), 400)
            row.append("%s %s" % (k_, "%.1f" % h[0].y if h[0] is not None else "-"))
        out("PROBE z %d: %s" % (z, " | ".join(row)))
for o in (NS, Wo, CU, HS, HR, NSH, NSB):
    me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
if A.dry: out("DRY nothing saved"); os._exit(0)
if not ok: fail("gates failed, not saved")
for o, n in ((H, A.head), (B, A.body)):
    newo = Hn if o is H else Bn
    old = o.data; o.data = newo.data; o.data.name = n
    bpy.data.objects.remove(newo)
    if old.users == 0: bpy.data.meshes.remove(old)
fp = bpy.data.filepath; shutil.copy2(fp, fp + "1")
bpy.ops.wm.save_as_mainfile(filepath=fp, compress=False)
out("WROTE %s (previous -> .blend1) head %d faces, body %d faces" % (fp, sh[0], sb[0]))
out("PASS"); os._exit(0)
