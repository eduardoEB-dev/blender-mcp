# Cut a folded flap out of a surface + refill: cut faces inside a uv polygon, refit by thin-plate
# to good surface around the hole, CDT remesh, harmonic edge correction. Works in world mm.
# Globals: OBJ, C, N (outward), POLY [(u,v)], H_RANGE, STRAP_V (v above which only loop verts sample), EDGE
import bpy, bmesh, sys, numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
sys.path.insert(0, r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts")
import importlib, knight_patch; importlib.reload(knight_patch)
from knight_patch import boundary_loops

o = bpy.data.objects[OBJ]
assert o.mode == 'OBJECT'
unit = o.matrix_world[0][0]
c, n = np.array(C, float), np.array(N, float); n /= np.linalg.norm(n)
a = np.cross(n, [0, 0, 1.0]); a /= np.linalg.norm(a)
b = np.cross(n, a)
if b[2] < 0: b = -b  # a x b = -n, so uv CW faces outward
to_uvh = lambda p: ((p - c) @ a, (p - c) @ b, (p - c) @ n)
poly = np.array(POLY, float)

def inside(pts, pg):
    x, y = pts[:, 0], pts[:, 1]
    r = np.zeros(len(pts), bool)
    for i in range(len(pg)):
        (x0, y0), (x1, y1) = pg[i], pg[(i + 1) % len(pg)]
        m = (y0 > y) != (y1 > y)
        with np.errstate(divide='ignore', invalid='ignore'):
            r ^= m & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r

bm = bmesh.new(); bm.from_mesh(o.data)
open0 = sum(e.is_boundary for e in bm.edges)
over0 = sum(1 for e in bm.edges if len(e.link_faces) > 2)
bm.faces.ensure_lookup_table()
cen = np.array([list(f.calc_center_median()) for f in bm.faces]) * unit
u, v, h = to_uvh(cen)
hit = inside(np.c_[u, v], poly) & (h > H_RANGE[0]) & (h < H_RANGE[1]) & (np.linalg.norm(cen - c, axis=1) < 15)
# chest side: take whole fans of long old triangles, a centroid-only cut leaves thin spikes that crease
bm.verts.ensure_lookup_table()
Pv = np.array([list(x.co) for x in bm.verts]) * unit
vu, vv_, vh = to_uvh(Pv)
vin = inside(np.c_[vu, vv_], poly) & (vh > H_RANGE[0]) & (vh < H_RANGE[1]) & (vv_ < FAN_V) & (np.linalg.norm(Pv - c, axis=1) < 15)
bm.verts.index_update(); hit |= np.array([any(vin[x.index] for x in f.verts) for f in bm.faces])
cut = [bm.faces[i] for i in np.where(hit)[0]]
bmesh.ops.delete(bm, geom=cut, context='FACES')
loops = boundary_loops(bm, 20)
best = min(loops, key=lambda L: np.linalg.norm(np.array([list(p.co) for p in L]).mean(0) * unit - c))
lp = best
# ears: faces with 2+ edges on the hole loop would duplicate in the refill, so cut them too
for _ in range(30):
    ls = set(lp)
    ears = {f for x in lp for f in x.link_faces
            if sum(1 for e in f.edges if e.is_boundary and e.verts[0] in ls and e.verts[1] in ls) >= 2}
    if not ears: break
    bmesh.ops.delete(bm, geom=list(ears), context='FACES')
    lp = min(boundary_loops(bm, 20), key=lambda L: np.linalg.norm(np.array([list(p.co) for p in L]).mean(0) * unit - c))
B = np.array([list(p.co) for p in lp]) * unit
ub, vb, hb = to_uvh(B)
print('cut', len(cut), 'loop', len(lp), 'from', len(loops), 'loops')

# sample good surface: outside, near hole, facing out; strap side uses only loop verts
S = set(lp); fr = set(lp); seen = set(lp)
for _ in range(8):
    fr = {e.other_vert(x) for x in fr for e in x.link_edges} - seen
    seen |= fr
bm.normal_update()
extra = []
for x in seen - S:
    p = np.array(list(x.co)) * unit
    uu, vv, hh = to_uvh(p)
    d = np.min(np.hypot(ub - uu, vb - vv))
    if d < RING and vv < STRAP_V and np.dot(list(x.normal), n) > 0.8 and -4 < hh < 1:
        extra.append((uu, vv, hh))
E = np.array(extra).reshape(-1, 3)
good_loop = (vb < STRAP_V)
su = np.r_[E[:, 0], ub]; sv = np.r_[E[:, 1], vb]; sh = np.r_[E[:, 2], hb]
def U(r2): return 0.5 * r2 * np.log(r2 + 1e-12)
def tps(pu, ph, lam):
    K = U(((pu[:, None] - pu[None]) ** 2).sum(-1)) + lam * np.eye(len(pu))
    P_ = np.c_[np.ones(len(pu)), pu]
    M = np.block([[K, P_], [P_.T, np.zeros((3, 3))]])
    sol = np.linalg.solve(M, np.r_[ph, np.zeros(3)])
    def ev(q):
        return U(((q[:, None] - pu[None]) ** 2).sum(-1)) @ sol[:-3] + np.c_[np.ones(len(q)), q] @ sol[-3:]
    return ev
pu = np.c_[su, sv]
if len(pu) > 700:
    k = np.linspace(0, len(pu) - 1, 700).astype(int); pu, sh = pu[k], sh[k]
keep = np.ones(len(pu), bool)
for _ in range(3):
    ev = tps(pu[keep], sh[keep], LAM)
    e = np.abs(ev(pu) - sh)
    keep = e < max(0.12, np.percentile(e, 92))
ev = tps(pu[keep], sh[keep], LAM)
print('samples', int(keep.sum()), '/', len(pu), 'rms', round(float((ev(pu[keep]) - sh[keep]).std()), 3))

# interior points, hex grid
Lp = np.c_[ub, vb]
Lr = Lp.copy()  # real uv; Lp = unfolded copy used for triangulation only (jagged loop can cross itself)
def crossings(L):
    m = len(L); P0 = L; P1 = np.roll(L, -1, 0); bad = set()
    def side(a_, b_, c_): return (b_[..., 0] - a_[..., 0]) * (c_[..., 1] - a_[..., 1]) - (b_[..., 1] - a_[..., 1]) * (c_[..., 0] - a_[..., 0])
    for i in range(m):
        d1 = side(P0[i], P1[i], P0); d2 = side(P0[i], P1[i], P1)
        d3 = side(P0, P1, P0[i]); d4 = side(P0, P1, P1[i])
        hit_ = (d1 * d2 < 0) & (d3 * d4 < 0)
        for j in np.where(hit_)[0]:
            if min((i - j) % m, (j - i) % m) > 1: bad |= {i, int(j)}
    return bad
for it in range(200):
    bad = crossings(Lp)
    if not bad: break
    for i in bad:
        for k in range(-3, 5):
            j = (i + k) % len(Lp)
            Lp[j] = 0.5 * Lp[j] + 0.25 * (Lp[j - 1] + Lp[(j + 1) % len(Lp)])
print('unfold iters', it, 'max shift', round(float(np.linalg.norm(Lp - Lr, axis=1).max()), 3))
gu = np.arange(ub.min(), ub.max(), EDGE)
pts = []
for j, gv in enumerate(np.arange(vb.min(), vb.max(), EDGE * 0.866)):
    pts += [(x + (j % 2) * EDGE / 2, gv) for x in gu]
G = np.array(pts)
G = G[inside(G, Lp)]
G = G[np.min(np.linalg.norm(G[:, None] - Lp[None], axis=2), axis=1) > EDGE * 0.7]
AL = np.r_[Lp, G]
N_L = len(Lp)
vc = [Vector((p[0], p[1])) for p in AL]
ed = [(i, (i + 1) % N_L) for i in range(N_L)]
ov, oe, of, oov, ooe, oof = delaunay_2d_cdt(vc, ed, [], 0, 1e-6, True)
assert len(ov) == len(AL), ('cdt added verts', len(ov), len(AL))
map_ = [ids[0] for ids in oov]
T = np.array([[map_[i] for i in f] for f in of])
ct = AL[T].mean(1)
T = T[inside(ct, Lp)]
# harmonic correction of edge mismatch
M_ = len(AL)
adj = [set() for _ in range(M_)]
for t in T:
    for i in range(3):
        adj[t[i]].add(t[(i + 1) % 3]); adj[t[(i + 1) % 3]].add(t[i])
Ni = M_ - N_L
Lm = np.zeros((Ni, Ni)); g = np.zeros(Ni)
dr = hb - ev(Lr)
for i in range(Ni):
    Lm[i, i] = 1.0
    ns = adj[i + N_L]
    for w in ns:
        if w >= N_L: Lm[i, w - N_L] -= 1.0 / len(ns)
        else: g[i] += dr[w] / len(ns)
delta = np.linalg.solve(Lm, g)
# inner grid follows the real loop where it was unfolded
gs = np.zeros((Ni, 2)); du = Lr - Lp
for i in range(Ni):
    ns = adj[i + N_L]
    for w in ns:
        if w < N_L: gs[i] += du[w] / len(ns)
G2 = G + np.linalg.solve(Lm, gs)
H = ev(G2) + delta
P3 = (c + np.outer(G2[:, 0], a) + np.outer(G2[:, 1], b) + np.outer(H, n)) / unit
nv = [bm.verts.new(p.tolist()) for p in P3]
all_v = list(lp) + nv
nf = 0
for t in T:
    p, q, r = AL[t[0]], AL[t[1]], AL[t[2]]
    area = (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])
    tt = t if area < 0 else t[::-1]
    bm.faces.new([all_v[i] for i in tt]); nf += 1
bm.normal_update()
newf = [f for v_ in nv for f in v_.link_faces]
flip = sum(1 for f in set(newf) if np.dot(list(f.normal), n) < 0)
print('flipped new faces', flip, 'of', len(set(newf)), 'h range', round(float(H.min()), 2), round(float(H.max()), 2))
open1 = sum(e.is_boundary for e in bm.edges)
nm = sum(1 for e in bm.edges if len(e.link_faces) > 2)
print('new verts', len(nv), 'faces', nf, 'open', open0, '->', open1, 'over2', over0, '->', nm, [[round(x, 2) for x in to_uvh(np.array(list(e.verts[0].co)) * unit)] for e in bm.edges if len(e.link_faces) > 2], 'edge dr max', round(float(np.abs(dr).max()), 3))
if not DRY:
    bm.to_mesh(o.data); o.data.update()
bm.free()
