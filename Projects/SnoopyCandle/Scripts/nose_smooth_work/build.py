# Nose back-rim rebuild on duplicate.
# Globals: DST, ZB (band depth mm), H (spacing), KO (outline Fourier order), ANG (meet angle deg), L1, L2 (handle fractions)
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.kdtree import KDTree
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
SRC = "V5_PlushNose"
src = bpy.data.objects[SRC]
old = bpy.data.objects.get(DST)
if old:
    me_old = old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(me_old)
mw = src.matrix_world.copy(); mwi = mw.inverted()
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)


def fr(p):
    p = np.asarray(p) - cen
    return p @ u, p @ w, p @ n


def to3(x, y, z):
    return cen + x * u + y * w + z * n


bm = bmesh.new(); bm.from_mesh(src.data); bm.transform(mw)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
keys = []
for k in ["V5_GlueKey12", "V5_GlueKey13"]:
    K = np.load(WD + rf"\{k}.npy"); kx, ky, kz = fr(K)
    keys.append((kx.min() - 0.8, kx.max() + 0.8, ky.min() - 0.8, ky.max() + 0.8))


def in_key(x, y):
    return any(a <= x <= b and c <= y <= d for a, b, c, d in keys)


def vz(v):
    return fr(v.co)[2]


pocket = set()
for f in bm.faces:
    if all(in_key(*fr(v.co)[:2]) for v in f.verts) and any(vz(v) < -1e-3 for v in f.verts):
        pocket.add(f)
pocket_v = set(v for f in pocket for v in f.verts)
pocket_co0 = {v: v.co.copy() for v in pocket_v}
print("pocket faces", len(pocket), "verts", len(pocket_v))

flat = [f for f in bm.faces if all(abs(vz(v)) < 0.005 for v in f.verts) and f not in pocket]
fs = set(flat)
ob = []
for f in flat:
    for e in f.edges:
        lf = [g for g in e.link_faces if g is not f]
        if lf and lf[0] not in fs and lf[0] not in pocket:
            for v in e.verts:
                x, y, _ = fr(v.co); ob.append((np.arctan2(y, x), np.hypot(x, y)))
ob = np.array(ob)


def fb(phi, K):
    phi = np.atleast_1d(phi); c = [np.ones_like(phi)]
    for k in range(1, K + 1):
        c += [np.cos(k * phi), np.sin(k * phi)]
    return np.array(c).T


def rfit(phi, r, K, it=8):
    wt = np.ones_like(r)
    for _ in range(it):
        B = fb(phi, K); c = np.linalg.lstsq(B * wt[:, None], r * wt, rcond=None)[0]
        res = r - B @ c; s = 1.4826 * np.median(np.abs(res)) + 1e-6
        wt = np.sqrt(np.minimum(1, 1.5 * s / np.maximum(np.abs(res), 1e-9)))
    return c, res


cO, resO = rfit(ob[:, 0], ob[:, 1], KO)
print("outline pts", len(ob), "resid rms %.3f max %.3f" % (np.sqrt((resO ** 2).mean()), np.abs(resO).max()))


def R0(phi):
    return fb(phi, KO) @ cO


# dome tangent per phi from radial sections of original, z in [-ZB-SD, -ZB]
VV = np.array([fr(v.co) for v in bm.verts]).reshape(-1, 3)
FF = [[v.index for v in f.verts] for f in bm.faces if f not in pocket]
E = set()
for f in FF:
    for i in range(len(f)):
        a, b = f[i], f[(i + 1) % len(f)]; E.add((min(a, b), max(a, b)))
E = np.array(sorted(E))
A_, B_ = VV[E[:, 0]], VV[E[:, 1]]
mz = (np.maximum(A_[:, 2], B_[:, 2]) > -ZB - SD - 0.5) & (np.minimum(A_[:, 2], B_[:, 2]) < -ZB + 0.2)
A_, B_ = A_[mz], B_[mz]
sp = []; ss = []
for t in np.linspace(-np.pi, np.pi, 180, endpoint=False):
    dv_ = np.array([np.cos(t), np.sin(t)]); nv = np.array([-np.sin(t), np.cos(t)])
    sa = A_[:, :2] @ nv; sb = B_[:, :2] @ nv; m = sa * sb < 0
    tt = sa[m] / (sa[m] - sb[m]); Q = A_[m] + (B_[m] - A_[m]) * tt[:, None]
    r = Q[:, :2] @ dv_; k = (r > 4) & (Q[:, 2] <= -ZB + 1e-6) & (Q[:, 2] >= -ZB - SD)
    if k.sum() >= 3:
        c = np.polyfit(Q[k, 2], r[k], 1); sp.append(t); ss.append(c[0])
sp = np.array(sp); ss = np.array(ss)
cS, resS = rfit(sp, ss, KS)
print("section slopes", len(sp), "raw %.2f..%.2f fit resid rms %.3f" % (ss.min(), ss.max(), np.sqrt((resS ** 2).mean())))


def slope(phi):
    return fb(phi, KS) @ cS


sg = slope(np.linspace(-np.pi, np.pi, 72))
print("dome drho/dz range %.2f..%.2f" % (sg.min(), sg.max()))

# bisect outer faces at z=-ZB
gf = [f for f in bm.faces if f not in pocket]
geom = gf + list(set(e for f in gf for e in f.edges)) + list(set(v for f in gf for v in f.verts))
pc = Vector(to3(0, 0, -ZB)); pn = Vector(n)
bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=pc, plane_no=pn)
bm.faces.ensure_lookup_table()
pocket = set(f for f in bm.faces if all(v in pocket_v for v in f.verts))
dele = [f for f in bm.faces if f not in pocket and f.calc_center_median().dot(pn) - pc.dot(pn) > 1e-6]
bmesh.ops.delete(bm, geom=dele, context='FACES_ONLY')
for v in [v for v in bm.verts if not v.link_faces]:
    bm.verts.remove(v)
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
bnd = [e for e in bm.edges if len(e.link_faces) == 1]
bv = set(v for e in bnd for v in e.verts)
loopv = [v for v in bv if abs(vz(v) + ZB) < 1e-4]
topv = [v for v in bv if abs(vz(v)) < 1e-3]
print("boundary edges", len(bnd), "bottom loop", len(loopv), "pocket rim", len(topv), "other", len(bv) - len(loopv) - len(topv))
L = np.array([fr(v.co) for v in loopv]).reshape(-1, 3)
lphi = np.arctan2(L[:, 1], L[:, 0]); lr = np.hypot(L[:, 0], L[:, 1])
o = np.argsort(lphi); lphi_s = lphi[o]; lr_s = lr[o]


def RL(phi):
    pp = np.r_[lphi_s - 2 * np.pi, lphi_s, lphi_s + 2 * np.pi]; rr = np.r_[lr_s, lr_s, lr_s]
    return np.interp(phi, pp, rr)


NP = 1440; PH = np.linspace(-np.pi, np.pi, NP, endpoint=False); T = np.linspace(0, 1, 241)
r0 = R0(PH); rl = RL(PH); sl = slope(PH)
print("gap rho_loop-outline min %.2f max %.2f" % ((rl - r0).min(), (rl - r0).max()))
prof = []; S = []
a3 = np.radians(ANG)
for i in range(NP):
    P0 = np.array([rl[i], -ZB]); P3 = np.array([r0[i], 0.0])
    ch = np.linalg.norm(P3 - P0)
    t0 = np.array([sl[i], 1.0]); t0 /= np.linalg.norm(t0)
    t3 = np.array([-np.cos(a3), np.sin(a3)])
    P1 = P0 + t0 * ch * L1; P2 = P3 - t3 * ch * L2
    Bz = ((1 - T) ** 3)[:, None] * P0 + (3 * (1 - T) ** 2 * T)[:, None] * P1 + (3 * (1 - T) * T ** 2)[:, None] * P2 + (T ** 3)[:, None] * P3
    Bz = Bz[::-1]  # from outline to loop
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Bz, axis=0), axis=1))]
    prof.append(Bz); S.append(s)
prof = np.array(prof); S = np.array(S); SL = S[:, -1]
dr = np.diff(prof[:, :, 0], axis=1)
print("profile arc len %.2f..%.2f; rho reversal (should be >=0) min dr %.4f" % (SL.min(), SL.max(), dr.min()))


def tab(phi):
    f = (phi + np.pi) / (2 * np.pi) * NP; i0 = int(np.floor(f)) % NP; return i0, (i0 + 1) % NP, f - np.floor(f)


def Qmax(phi):
    i0, i1, a = tab(phi); return R0(phi)[0] + (1 - a) * SL[i0] + a * SL[i1]


def q_to3(phi, q):
    r0i = R0(phi)[0]
    if q <= r0i + 1e-6:
        return to3(q * np.cos(phi), q * np.sin(phi), 0.0)
    i0, i1, a = tab(phi)
    frac = (q - r0i) / ((1 - a) * SL[i0] + a * SL[i1])
    def at(i):
        s = frac * SL[i]
        return np.array([np.interp(s, S[i], prof[i][:, 0]), np.interp(s, S[i], prof[i][:, 1])])
    p = (1 - a) * at(i0) + a * at(i1)
    return to3(p[0] * np.cos(phi), p[0] * np.sin(phi), p[1])


co2 = []; ids = []; cons = []


def add_pt(xy, vid):
    co2.append(Vector(xy)); ids.append(vid); return len(co2) - 1


bidx = {}
for v in loopv:
    x, y, _ = fr(v.co); p_ = np.arctan2(y, x); q = Qmax(p_)
    bidx[v] = add_pt((q * np.cos(p_), q * np.sin(p_)), v)
for v in topv:
    x, y, _ = fr(v.co); bidx[v] = add_pt((x, y), v)
for e in bnd:
    cons.append((bidx[e.verts[0]], bidx[e.verts[1]]))
# constrained outline ring at q = R0(phi)
NR = int(2 * np.pi * 11 / H)
ring = []
for t in np.linspace(-np.pi, np.pi, NR, endpoint=False):
    q = R0(t)[0]; ring.append(add_pt((q * np.cos(t), q * np.sin(t)), None))
for i in range(NR):
    cons.append((ring[i], ring[(i + 1) % NR]))
ring_set = set(ring)
nb = len(co2)
kd = KDTree(nb)
for i, c in enumerate(co2):
    kd.insert((c.x, c.y, 0), i)
kd.balance()
for j, yy in enumerate(np.arange(-20, 20, H * 0.866)):
    for xx in np.arange(-20, 20, H) + (H / 2 if j % 2 else 0):
        p_ = np.arctan2(yy, xx); q = np.hypot(xx, yy)
        if q >= Qmax(p_) - 0.5 * H or in_key(xx, yy):
            continue
        if kd.find((xx, yy, 0))[2] < 0.6 * H:
            continue
        add_pt((xx, yy), None)
vo, eo, fo, ovi, oei, ofi = delaunay_2d_cdt(co2, cons, [], 3, 1e-7, True)
print("cdt in", len(co2), "out v", len(vo), "f", len(fo))
newv = {}


def get_v(k):
    if k in newv:
        return newv[k]
    orig = [i for i in ovi[k] if i < len(ids)]
    if orig and ids[orig[0]] is not None:
        newv[k] = ids[orig[0]]; return newv[k]
    xx, yy = vo[k]; p_ = np.arctan2(yy, xx); q = np.hypot(xx, yy)
    newv[k] = bm.verts.new(Vector(q_to3(p_, q))); return newv[k]


TV = np.array([[co2[bidx[v]].x, co2[bidx[v]].y] for v in topv])
rims = [TV[TV[:, 0] < 0], TV[TV[:, 0] >= 0]]
rimbox = [(r[:, 0].min(), r[:, 0].max(), r[:, 1].min(), r[:, 1].max()) for r in rims]
print("rim boxes", [tuple(round(a, 2) for a in b) for b in rimbox], [len(r) for r in rims])
cnt = 0; fail = 0; hole = 0
for f in fo:
    cx = sum(vo[k].x for k in f) / len(f); cy = sum(vo[k].y for k in f) / len(f)
    if any(a < cx < b and c < cy < d for a, b, c, d in rimbox):
        hole += 1; continue
    vs = [get_v(k) for k in f]
    if len(set(vs)) < 3:
        fail += 1; continue
    try:
        bm.faces.new(vs); cnt += 1
    except ValueError:
        fail += 1
print("faces added", cnt, "failed", fail, "hole", hole)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update(); bm.edges.ensure_lookup_table()
nm = sum(1 for e in bm.edges if not e.is_manifold)
print("nonmanifold", nm, "verts", len(bm.verts), "faces", len(bm.faces), "vol", round(bm.calc_volume(signed=True), 2))
print("pocket vert max move", max((v.co - c).length for v, c in pocket_co0.items() if v.is_valid))
bm.transform(mwi)
me = bpy.data.meshes.new(DST); bm.to_mesh(me); bm.free()
ob2 = bpy.data.objects.new(DST, me); ob2.matrix_world = mw
for c in src.users_collection:
    c.objects.link(ob2)
for mat in src.data.materials:
    me.materials.append(mat)
bm2 = bmesh.new(); bm2.from_mesh(src.data); bm2.transform(mw); print("src vol", round(bm2.calc_volume(signed=True), 2)); bm2.free()
