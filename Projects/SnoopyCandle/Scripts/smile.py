# Smile v3 (user 2026-10-31, ref figurine): original smile on RemixHead = ONE continuous raised U-line: chin arc
# (x 0 y -41.5 z 104 -> x ±30 y -32 z 115) then steep up both cheeks to z 139. Erase whole line (bi-Laplacian fill, CG),
# carve one continuous rounded groove: chin arc on original path -> flatter cheek rise -> T crossbar at each end
# (user photo: short rounded dash, line meets its middle). Groove = inlay/paint line.
# Rerun-safe: restores original coords from driver_namespace["smile_orig"] (captured on first run = saved approved state).
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

o = bpy.data.objects["RemixHead"]; assert o.mode == 'OBJECT'
me = o.data; n = len(me.vertices)
ns = bpy.app.driver_namespace
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
if "smile_orig" not in ns or len(ns["smile_orig"]) != n:
    ns["smile_orig"] = co.copy()
co = ns["smile_orig"].copy(); co0 = co.copy()
me.vertices.foreach_set("co", co.ravel()); me.update()
nr = np.empty(n * 3); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)

ARC_X = globals().get("SM_ARC_X", 22.0)       # chin arc kept on original path for |x| <= ARC_X, cheek part beyond
P2 = Vector(globals().get("SM_P2", (-18.0, 125.0)))      # cheek end (y, z) = T center
END_DIR = Vector(globals().get("SM_END_DIR", (1.0, 1.1))).normalized()   # end tangent (y, z): upturn ~48 deg (user: smile curves up, not toward ear)
START_DIR = Vector(globals().get("SM_START_DIR", (1.0, 0.25))).normalized()   # cheek start (y, z), None = follow arc
BAR_L = globals().get("SM_BAR_L", 7.0)        # crossbar length (mm)
BAR_W = globals().get("SM_BAR_W", 1.7)        # crossbar half-width (wider than line, like ref dash)
GR_D, GR_W = globals().get("GR_D", 0.8), globals().get("GR_W", 1.1)   # groove depth, half-width (~2.2 wide line)
RAISE = globals().get("SM_RAISE", 0.0)        # >0: raised bead of this height instead of groove (user 2026-11-01: eyes ~2.0 proud -> mouth 1.0)
if RAISE > 0: GR_D = -RAISE
FREE_R = globals().get("FREE_R", 5.0)          # erase radius around old ridge (3D mm)
FREE_R_TOP = globals().get("FREE_R_TOP", 8.0)  # old cheek top end had a broad puff -> wider erase

ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
box = (co[:, 1] > -80) & (co[:, 1] < 5) & (co[:, 2] > 92) & (co[:, 2] < 155)
loc = np.nonzero(box)[0]; g2l = -np.ones(n, int); g2l[loc] = np.arange(len(loc))
e2 = ed[box[ed[:, 0]] & box[ed[:, 1]]]; e2 = g2l[e2]; m = len(loc)
deg = np.bincount(e2.ravel(), minlength=m).astype(float)


def lap(v):
    s = np.zeros_like(v); np.add.at(s, e2[:, 0], v[e2[:, 1]]); np.add.at(s, e2[:, 1], v[e2[:, 0]])
    return deg[:, None] * v - s


def seg_dist(p, A):
    """distance from points p (k,3) to polyline A (j,3)"""
    d = np.full(len(p), np.inf)
    for a, b in zip(A[:-1], A[1:]):
        ab = b - a; t = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
        d = np.minimum(d, np.linalg.norm(p - (a + t[:, None] * ab), axis=1))
    return d


def tri_bvh(c):
    return BVHTree.FromPolygons([Vector(v) for v in c], [tuple(p.vertices) for p in me.polygons])


# ---- find original ridge verts (detail = vertex - smoothed, along normal) ----
cl = co[loc]; sm = cl.copy()
for _ in range(60):
    sm += 0.6 * (-lap(sm) / np.maximum(deg, 1)[:, None])
det = ((cl - sm) * nr[loc]).sum(1)
ax_, y_, z_ = np.abs(cl[:, 0]), cl[:, 1], cl[:, 2]
ridge = (det > 0.25) & (y_ > -46) & (y_ < -20) & (z_ > 100) & (z_ < 142) & (ax_ < 46) & ~((ax_ < 22) & (y_ > -30))
R = np.nonzero(ridge)[0]
print("ridge verts", len(R), "x", cl[R, 0].min().round(1), cl[R, 0].max().round(1), "z", z_[R].min().round(1), z_[R].max().round(1))

kd = KDTree(len(R))
for i, k in enumerate(R): kd.insert(Vector(cl[k]), i)
kd.balance()
reg = np.nonzero((y_ > -52) & (y_ < -12) & (z_ > 96) & (z_ < 148) & (ax_ < 50))[0]
free = np.zeros(m, bool)
for k in reg:
    _, i, d = kd.find(Vector(cl[k]))
    if d < FREE_R or (d < FREE_R_TOP and z_[R[i]] > 125): free[k] = True
print("free verts", free.sum())

# ---- erase: solve (L^2)_FF x_F = -(L^2)_F,rest x_rest by CG ----
F = np.nonzero(free)[0]
v0 = cl.copy(); v0[F] = 0; rhs = -lap(lap(v0))[F]
def A(x):
    v = np.zeros((m, 3)); v[F] = x; return lap(lap(v))[F]
x = cl[F].copy(); r = rhs - A(x); p = r.copy(); rs = (r * r).sum(0)
for it in range(8000):
    Ap = A(p); al = rs / np.maximum((p * Ap).sum(0), 1e-30); x += al * p; r -= al * Ap
    rn = (r * r).sum(0)
    if np.sqrt(rn.max()) < 1e-7: break
    p = r + (rn / rs) * p; rs = rn
print("CG iters", it, "res", float(np.sqrt(rn.max())))
cl[F] = x; co[loc] = cl
print("erase max move", round(float(np.linalg.norm(co - co0, axis=1).max()), 2))
me.vertices.foreach_set("co", co.ravel()); me.update()
nr = np.empty(n * 3); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)
bvh = tri_bvh(co)

# ---- new path ----
# chin arc: original ridge centre per 1 mm x bin (|x| <= ARC_X), smoothed, snapped onto filled surface
Rc = cl[R][np.abs(cl[R, 0]) <= ARC_X + 2]
xs = np.arange(-ARC_X, ARC_X + 0.01, 1.0)
arc = np.array([Rc[np.abs(Rc[:, 0] - xb) < 0.75].mean(0) for xb in xs])
for _ in range(3):
    arc[1:-1, 1:] = (arc[:-2, 1:] + 2 * arc[1:-1, 1:] + arc[2:, 1:]) / 4
arc = np.array([np.array(bvh.find_nearest(Vector(p))[0]) for p in arc])


def cheek(sx):
    """cubic bezier in (y, z) from arc end (tangent-continuous) to P2, projected on surface along x"""
    e = arc[-1] if sx > 0 else arc[0]; e1 = arc[-4] if sx > 0 else arc[3]
    J = Vector((e[1], e[2])); t0 = Vector((e[1] - e1[1], e[2] - e1[2])).normalized()
    L = (P2 - J).length
    t0 = START_DIR if START_DIR is not None else t0   # shallow start + steep end = concave-up smile (path smoothing rounds the join)
    c1, c2 = J + t0 * L * 0.35, P2 - END_DIR * L * 0.4
    yz = [J * (1 - t) ** 3 + c1 * 3 * t * (1 - t) ** 2 + c2 * 3 * t * t * (1 - t) + P2 * t ** 3 for t in np.linspace(0, 1, 80)]
    pts = []
    for q in yz:
        hit = bvh.ray_cast(Vector((sx * 90, q[0], q[1])), Vector((-sx, 0, 0)))
        if hit[0] is not None: pts.append(np.array(hit[0]))
    q = Vector((-END_DIR.y, END_DIR.x))
    bar = []
    for s in np.linspace(-BAR_L / 2, BAR_L / 2, 25):
        b = P2 + q * s; hit = bvh.ray_cast(Vector((sx * 90, b[0], b[1])), Vector((-sx, 0, 0)))
        if hit[0] is not None: bar.append(np.array(hit[0]))
    return np.array(pts), np.array(bar)


cR, bR = cheek(1); cL, bL = cheek(-1)
line = np.vstack([cL[::-1], arc, cR])
# resample 0.5 mm + gaussian smooth (SM_SIG mm) -> no kink at arc/cheek joins; ends fixed (T centers); snap to surface
SIG = globals().get("SM_SIG", 4.0)
sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); su = np.arange(0, sl[-1], 0.5)
line = np.stack([np.interp(su, sl, line[:, i]) for i in range(3)], 1); e0, e1 = line[0].copy(), line[-1].copy()
kr = int(3 * SIG / 0.5); kw = np.exp(-0.5 * (np.arange(-kr, kr + 1) * 0.5 / SIG) ** 2); kw /= kw.sum()
line = np.stack([np.convolve(np.pad(line[:, i], kr, mode="reflect", reflect_type="odd"), kw, "valid") for i in range(3)], 1)
line[0], line[-1] = e0, e1
line = np.array([np.array(bvh.find_nearest(Vector(q))[0]) for q in line])
seg = np.linalg.norm(np.diff(line, axis=0), axis=1)
print("line len", round(float(seg.sum()), 1), "max gap", round(float(seg.max()), 2), "arc ends", arc[0].round(1), arc[-1].round(1),
      "T centers", cR[-1].round(1), cL[-1].round(1))

# ---- carve groove + T bars (smooth max of profiles -> filleted joints) ----
k_sm = 0.15
near = np.nonzero((co[:, 1] > -55) & (co[:, 1] < -5) & (co[:, 2] > 96) & (co[:, 2] < 145) & (np.abs(co[:, 0]) < 52))[0]
pn = co[near]
g = lambda d, w: (1 - np.clip(d / w, 0, 1) ** 2) ** 2
g1 = g(seg_dist(pn, line), GR_W); g2 = np.maximum(g(seg_dist(pn, bR), BAR_W), g(seg_dist(pn, bL), BAR_W))
h = -GR_D * k_sm * np.log(np.exp(g1 / k_sm) + np.exp(g2 / k_sm) - 1)
co[near] += h[:, None] * nr[near]
assert np.isfinite(co).all(); me.vertices.foreach_set("co", co.ravel()); me.update()
mv = np.linalg.norm(co - co0, axis=1); print("moved", (mv > 0.02).sum(), "max", round(mv.max(), 2))
