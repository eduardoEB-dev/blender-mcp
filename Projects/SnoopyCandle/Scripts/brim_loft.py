# Brim split by LOFT (2026-11-15, user: clean crescent separation, no dense/bulging Seam Cut face).
# Seam traced on PlushHat edges through Parts/Brim.md picks; skin split along it; both pieces closed by ONE lofted face
# between top-crease and underside halves of the seam (triangles use only seam verts -> coarse, no new interior geometry).
#   .venv python brim_loft.py <hat_src.npz> <out.npz>
import sys; sys.path.insert(0, r"D:\Blender\blender-mcp\Projects\Workflows\Seam Cut")
import numpy as np, sc_core
from collections import Counter
src, outp = sys.argv[1], sys.argv[2]
d = np.load(src); V, F = d["V"], d["F"].copy()
# source triangulation fix: 2 ngons split on the same diagonal -> edge used by 4 tris. Flip one pair's diagonal.
def edge_use(F):
    u = {}
    for k, f in enumerate(F.tolist()):
        for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): u.setdefault(tuple(sorted(e)), []).append(k)
    return u
for (a, b), ks in [(e, ks) for e, ks in edge_use(F).items() if len(ks) > 2]:
    k1, k2 = ks[0], ks[1]; t1 = F[k1].tolist(); c = [v for v in t1 if v not in (a, b)][0]; dd = [v for v in F[k2].tolist() if v not in (a, b)][0]
    i = t1.index(a)
    if t1[(i + 1) % 3] == b: F[k1] = [c, a, dd]; F[k2] = [c, dd, b]
    else: F[k1] = [c, b, dd]; F[k2] = [c, dd, a]
    print(f"src fix: flipped diagonal at {V[a].round(2).tolist()}")
Q = np.asarray(sc_core.order_picks(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Parts\Brim.md")["points"])
# tips trimmed (Brim.md): densify straight across gaps > 3 mm so the trace cuts across the tip instead of following the crease round the lobe/tail
QQ = []
for a_, b_ in zip(Q, np.r_[Q[1:], Q[:1]]):
    QQ.append(a_); g = np.linalg.norm(b_ - a_)
    if g > 3: QQ += [a_ + (b_ - a_) * f for f in np.linspace(0, 1, int(g / 0.5) + 1)[1:-1]]
Q = np.array(QQ)
_dj = sc_core.dijkstra   # tips closed across 6-11 mm gaps: surface path wraps the brim end > default 25 limit
sc_core.dijkstra = lambda G, indices, return_predecessors, limit: _dj(G, indices=indices, return_predecessors=return_predecessors, limit=80)
r = sc_core.trace_seam(V, F, Q)
path, lab = r["path"], r["lab"]
print("seam", {k: r[k] for k in ("components", "loop_verts", "loop_mm", "concave_frac", "regions")})
assert r["components"] == 2, "loop does not split hat in 2"
bl = min(r["regions"], key=lambda g: g["area"])["label"]
# corner trims (user 2026-11-15: thin corner pieces off): brim skin faces past L line / in user's L selection / R corner (y>-9.3) -> hat.
# new seam = boundary between brim and hat skin faces (on mesh edges)
import json
from matplotlib.path import Path as _Path
from scipy.spatial import ConvexHull
fcn = V[F].mean(1); isb = lab == bl
P1, P2 = np.array([214.8, -35.0]), np.array([222.1, -28.1]); ref = np.array([240.0, -38.0])
side = lambda q: np.sign((P2[0]-P1[0])*(q[..., 1]-P1[1]) - (P2[1]-P1[1])*(q[..., 0]-P1[0]))
cutL = (side(fcn[:, :2]) != side(ref)) & (fcn[:, 0] < 224) & (fcn[:, 1] > -36)
sel = np.array(json.load(open(r"C:\\Users\\eduar\\AppData\\Local\\Temp\\claude\\7403c20d23d06083\\378d78bb-8448-4f4c-9061-831fb05b10c1\\scratchpad\lobe_pts.json")))[:, :2] + [0, 70]
hull = sel[ConvexHull(sel).vertices]; cutS = _Path(hull).contains_points(fcn[:, :2], radius=1.0) & (fcn[:, 2] < 260)
cutR = (fcn[:, 1] > -9.3) & (fcn[:, 0] > 270)
mv = isb & (cutS | cutR) & globals().get("TRIM", False)   # label trims zigzag -> jagged ends: off; corners cut by planes in Blender (brim_corners.py). cutL (line tip->x222) chopped the real brim tip: dropped
lab = np.where(mv, 1 - bl if bl in (0, 1) else -1, lab)
# keep largest brim component (face adjacency)
E_ = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; fi = np.tile(np.arange(len(F)), 3); kk = np.sort(E_, 1)
o_ = np.lexsort((kk[:, 1], kk[:, 0])); ks = kk[o_]; fo = fi[o_]; same = np.all(ks[1:] == ks[:-1], 1)
f1, f2 = fo[:-1][same], fo[1:][same]
import scipy.sparse as _sp
from scipy.sparse.csgraph import connected_components as _cc
bm_ = lab == bl; ok_ = bm_[f1] & bm_[f2]
nc_, cl_ = _cc(_sp.coo_matrix((np.ones(ok_.sum()), (f1[ok_], f2[ok_])), shape=(len(F), len(F))), directed=False)
big = np.bincount(cl_[bm_]).argmax(); stray = bm_ & (cl_ != big); lab = np.where(stray, 1 - bl, lab)
print(f"corner trim: L line {int((isb&cutL).sum())}, L sel {int((isb&cutS).sum())}, R {int((isb&cutR).sum())} faces -> hat, strays {int(stray.sum())}; brim area {0.5*np.linalg.norm(np.cross(V[F[lab==bl]][:,1]-V[F[lab==bl]][:,0],V[F[lab==bl]][:,2]-V[F[lab==bl]][:,0]),axis=1).sum():.0f} mm2")
# new seam loop from label boundary
bnd = (lab[f1] == bl) != (lab[f2] == bl); be = ks[:-1][same][bnd]
adj = {}
for a_, b_ in be: adj.setdefault(int(a_), []).append(int(b_)); adj.setdefault(int(b_), []).append(int(a_))
assert all(len(v) == 2 for v in adj.values()), f"seam not a simple loop (deg {Counter(len(v) for v in adj.values())})"
st = next(iter(adj)); path = [st]; prv = None
while True:
    nx_ = [w for w in adj[path[-1]] if w != prv]; prv = path[-1]
    if nx_[0] == st: break
    path.append(nx_[0])
assert len(path) == len(adj), "seam has more than one loop"
path = np.array(path)
# tips: seam verts nearest the left-most pick and the back-most (R end) pick
P = V[path]; K = len(path)
hi = P[:, 2] > 261.0                                   # top crease run (z~263-265) vs underside (z~257-259)
rot = int(np.argmax(~hi & np.roll(hi, 1)))             # first low vert after a high run
pr = np.roll(np.arange(K), -rot); hr = hi[pr]
ks_ = np.flatnonzero(hr); assert np.all(np.diff(ks_) == 1), "top crease not one run"
iL_, iR_ = pr[ks_[0]], pr[ks_[-1]]                      # top run ends (tips)
a1 = [path[(iL_ + k) % K] for k in range((iR_ - iL_) % K + 1)]; a2 = [path[(iR_ + k) % K] for k in range((iL_ - iR_) % K + 1)][::-1]
top, bot = a1, a2
if V[top[0]][0] > V[top[-1]][0]: top, bot = top[::-1], bot[::-1]
print(f"tips L {V[top[0]].round(1)} R {V[top[-1]].round(1)}; top {len(top)} v z~{V[top][:,2].mean():.1f}, bottom {len(bot)} v z~{V[bot][:,2].mean():.1f}")
# loft: min-total-length monotone pairing (DTW) -> triangle strip
A, B = V[top], V[bot]; n, m = len(A), len(B)
D = np.linalg.norm(A[:, None] - B[None], axis=2); C = np.full((n, m), np.inf); C[0, 0] = 0
for i in range(n):
    for j in range(m):
        if i == j == 0: continue
        best = min(C[i-1, j] + D[i, j] if i else np.inf, C[i, j-1] + D[i, j] if j else np.inf)
        C[i, j] = best
i, j = n - 1, m - 1; steps = []
while i or j:
    if i and (not j or C[i-1, j] <= C[i, j-1]): steps.append(("T", i - 1, j)); i -= 1
    else: steps.append(("B", i, j - 1)); j -= 1
L = []
for kind, i, j in steps[::-1]:
    t = (top[i], top[i+1], bot[j]) if kind == "T" else (top[i], bot[j+1], bot[j])
    if len(set(t)) == 3: L.append(t)
L = [list(t) for t in L]
# loft edge that is also a skin edge (seam pinch) -> flip that quad's diagonal
seam_e = set(tuple(sorted((path[k], path[(k + 1) % len(path)]))) for k in range(len(path)))
skin_e = set(tuple(sorted(e)) for f in F.tolist() for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))) - seam_e
for _ in range(5):
    le = {}
    for k, t in enumerate(L):
        for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): le.setdefault(tuple(sorted(e)), []).append(k)
    clash = [(e, ks) for e, ks in le.items() if e in skin_e and len(ks) == 2]
    if not clash: break
    for (a, b), (k1, k2) in clash:
        c = [v for v in L[k1] if v not in (a, b)][0]; dd = [v for v in L[k2] if v not in (a, b)][0]
        t1 = L[k1]; i = t1.index(a)
        if t1[(i + 1) % 3] == b: L[k1] = [c, a, dd]; L[k2] = [c, dd, b]   # keep winding of t1 (a->b)
        else: L[k1] = [c, b, dd]; L[k2] = [c, dd, a]
    print(f"flipped {len(clash)} loft diagonals at pinch")
L = np.array(L)
# refine loft: longest-edge bisection (conforming) until edges <= EMAX (seam edges are short, never split),
# then pull new verts that are outside / at the skin PULL mm inside (straight wall left the solid where skin bulges: R tail 1.05, L end 0.4 mm)
EMAX = 2.0; PULL = 0.4   # 1.5/0.15 + adaptive passes -> 63k tris, still 0.2 out near seam: dropped
nv0 = len(V); VV = [p for p in V]
def mid(a, b, mids):
    k = (min(a, b), max(a, b))
    if k not in mids: VV.append((VV[a] + VV[b]) / 2); mids[k] = len(VV) - 1
    return mids[k]
def ek(a, b): return (min(a, b), max(a, b))
def elen(e): return float(np.linalg.norm(VV[e[0]] - VV[e[1]]))
L = [list(map(int, t)) for t in L]
for _ in range(12):
    Mk = set(ek(a, b) for t in L for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if elen(ek(a, b)) > EMAX) - seam_e   # seam edges shared w/ skin: never split
    if not Mk: break
    ch = True
    while ch:
        ch = False
        for t in L:
            es = [ek(t[0], t[1]), ek(t[1], t[2]), ek(t[2], t[0])]
            if any(e in Mk for e in es):
                lo = max([e for e in es if e not in seam_e], key=elen)
                if lo not in Mk: Mk.add(lo); ch = True
    mids = {}; NL = []
    for t in L:
        es = [ek(t[0], t[1]), ek(t[1], t[2]), ek(t[2], t[0])]
        if not any(e in Mk for e in es): NL.append(t); continue
        k = int(np.argmax([elen(e) if e in Mk else -1 for e in es])); a, b, c = t[k], t[(k + 1) % 3], t[(k + 2) % 3]   # ab longest
        m = mid(a, b, mids); bc = ek(b, c) in Mk; ca = ek(c, a) in Mk
        if bc: m1 = mid(b, c, mids); NL += [[m, b, m1], [m, m1, c]]
        else: NL.append([m, b, c])
        if ca: m2 = mid(c, a, mids); NL += [[a, m, m2], [m, c, m2]]
        else: NL.append([a, m, c])
    L = NL
L = np.array(L); VV = np.array(VV)
# pull new verts inside: nearest dense skin sample (+ face normal) near the seam
from scipy.spatial import cKDTree
Tn = V[F]; fc = Tn.mean(1); near = cKDTree(V[path]).query(fc)[0] < 20
Tn = Tn[near]; fn = np.cross(Tn[:, 1] - Tn[:, 0], Tn[:, 2] - Tn[:, 0]); ar = np.linalg.norm(fn, axis=1) / 2; fn /= (2 * ar[:, None] + 1e-12)
ns = np.maximum(1, np.ceil(ar / 0.1 ** 2)).astype(int); rep = np.repeat(np.arange(len(Tn)), ns)
u = np.random.default_rng(0).random((len(rep), 2)); fl = u.sum(1) > 1; u[fl] = 1 - u[fl]
S_ = Tn[rep, 0] + u[:, :1] * (Tn[rep, 1] - Tn[rep, 0]) + u[:, 1:] * (Tn[rep, 2] - Tn[rep, 0]); SN = fn[rep]
kd = cKDTree(S_); ids = np.arange(nv0, len(VV)); _, nn = kd.query(VV[ids])
sd = ((VV[ids] - S_[nn]) * SN[nn]).sum(1); mv = sd > -PULL
VV[ids[mv]] = S_[nn[mv]] - PULL * SN[nn[mv]]
print(f"loft refined: {len(L)} tris, {len(ids)} new verts, pulled in {mv.sum()} (were outside up to {sd.max():.2f} mm)")
rl =np.array([np.linalg.norm(V[top[i]] - V[bot[j]]) for _, i, j in steps])
print(f"loft rulings: ruling len max {rl.max():.1f} median {np.median(rl):.1f}")
def piece(faces, cap):
    # orient cap opposite to the skin along the shared seam edges
    sk = Counter((int(a), int(b)) for f in faces for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])))
    cp = Counter((int(a), int(b)) for f in cap for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])))
    same = sum(1 for e in cp if e in sk)
    if same: cap = cap[:, ::-1]
    allf = np.vstack([faces, cap])
    ck = Counter(tuple(sorted(f)) for f in allf.tolist())                  # skin face == loft face (seam runs both sides of a tiny strip): cancel both
    allf = np.array([f for f in allf.tolist() if ck[tuple(sorted(f))] == 1])
    used = np.unique(allf); remap = -np.ones(len(VV), int); remap[used] = np.arange(len(used))
    Fn = remap[allf]; ec = Counter(tuple(sorted(e)) for f in Fn for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])))
    de = Counter((int(a), int(b)) for f in Fn for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])))
    bad = sum(1 for c in ec.values() if c != 2); flipd = sum(1 for e, c in de.items() if c > 1)
    return VV[used], Fn, bad, flipd, same
Vb, Fb, bb, fb, sb = piece(F[lab == bl], L); Vh, Fh, bh, fh, sh = piece(F[lab != bl], L)
print(f"brim {len(Vb)} v {len(Fb)} f, bad edges {bb}, same-dir edges {fb}; hat {len(Vh)} v {len(Fh)} f, bad {bh}, same-dir {fh}")
RT = np.array([V[top[i]] for _, i, j in steps]); RB = np.array([V[bot[j]] for _, i, j in steps])
np.savez(outp, rul_T=RT, rul_B=RB, brim_V=Vb, brim_F=Fb, hat_V=Vh, hat_F=Fh, loft_V=VV, loft_F=L)
