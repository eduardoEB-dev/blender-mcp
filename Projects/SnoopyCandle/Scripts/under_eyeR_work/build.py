# Rebuild EyeR lower-strip exterior: delete zone faces, graded constrained fill, TPS + harmonic heights.
# usage: python build.py [smoothing]   -> patch.npz
from lib2 import *
import sys
from scipy.spatial import Delaunay, cKDTree
from scipy.interpolate import RBFInterpolator
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
from matplotlib.path import Path
from zone import seg_intersections
SMOOTH = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
D, V, PL = load_head(); c0, ax, b1, b2, R = frame()
TH0, TH1, THF, RO = -158., -55., 8., 3.5
th, rho, h, _ = polar(V, c0, ax, b1, b2, R)
near = np.linalg.norm(V - c0, axis=1) < 25
cand = [i for i, f in enumerate(PL) if near[f].all()]
N = {i: pnormal(V, PL[i]) for i in cand}

def ro(t):
    s = np.clip(np.minimum((t - (TH0 - THF)) / THF, ((TH1 + THF) - t) / THF), 0, 1); s = s * s * (3 - 2 * s)
    return np.where((t > TH0 - THF) & (t < TH1 + THF), 0.4 + (RO - 0.4) * s, -9)

rov = ro(th); okv = (rho < rov) & (rho > -0.3) & (np.abs(h) < 9)
ed = np.load(SD + 'eyedist.npy')
wall = set(i for i in cand if abs(N[i] @ ax) < 0.5 and rho[PL[i]].max() < 0.6)
ci = [i for i in cand if okv[PL[i]].all() and i not in wall and ed[PL[i]].max() > 0.15]  # skip faces lying on the eye (all verts in contact)
E = edges_of(PL, ci); nbr = defaultdict(list)
for fs in E.values():
    if len(fs) == 2: nbr[fs[0]].append(fs[1]); nbr[fs[1]].append(fs[0])
seed = [i for i in ci if N[i] @ ax > 0.5 and 1.2 < rho[PL[i]].mean() < rov[PL[i]].mean() - 0.3]
Z = set(seed); st = list(seed)
while st:
    i = st.pop()
    for j in nbr[i]:
        if j not in Z: Z.add(j); st.append(j)

# absorb dangling slivers: kept face with a vertex whose other faces are all zone (and vertex not on the eye)
vf = defaultdict(list)
for i in cand:
    for x in PL[i]: vf[int(x)].append(i)
absorbed = []
for it in range(10):
    add = set()
    for i in cand:
        if i in Z: continue
        f = PL[i]
        if not any(j in Z for x in f for j in vf[int(x)]): continue
        for x in f:
            others = [j for j in vf[int(x)] if j != i]
            if others and all(j in Z for j in others) and ed[int(x)] > 0.15 and near[int(x)]:
                add.add(i); break
    if not add: break
    Z |= add; absorbed += sorted(add)
print('absorbed dangling slivers', len(absorbed), [(i, round(float(th[PL[i]].mean()), 1), round(float(rho[PL[i]].max()), 2)) for i in absorbed])

def components(Z):
    EZ = edges_of(PL, Z); nb2 = defaultdict(list)
    for fs in EZ.values():
        if len(fs) == 2: nb2[fs[0]].append(fs[1]); nb2[fs[1]].append(fs[0])
    comps = []; seen = set()
    for s in Z:
        if s in seen: continue
        c = [s]; seen.add(s); q = [s]
        while q:
            x = q.pop()
            for y in nb2[x]:
                if y not in seen: seen.add(y); c.append(y); q.append(y)
        comps.append(c)
    return comps

dropped = []
for it in range(20):
    EZ = edges_of(PL, Z); be = [e for e, fs in EZ.items() if len(fs) == 1]
    deg = defaultdict(int)
    for a, b in be: deg[a] += 1; deg[b] += 1
    pin = set(v for v, dg in deg.items() if dg != 2)
    if not pin: break
    rm = [i for i in Z if any(int(v) in pin for v in PL[i])]; Z -= set(rm); dropped += rm
    big = max(components(Z), key=len); dropped += list(Z - set(big)); Z = set(big)
Z = np.array(sorted(Z))
print('zone faces', len(Z), 'dropped for pinch', len(dropped),
      'dropped at theta', sorted(set(int(round(th[PL[i]].mean())) for i in dropped)))

# directed boundary loop (face winding)
cnt = defaultdict(int); dire = {}
for i in Z:
    f = PL[i]
    for k in range(len(f)):
        a, b = int(f[k]), int(f[(k + 1) % len(f)]); key = (min(a, b), max(a, b)); cnt[key] += 1; dire[key] = (a, b)
be = [dire[k] for k, c in cnt.items() if c == 1]; nxt = {a: b for a, b in be}
assert len(nxt) == len(be)
loops = []; used = set()
for a, _ in be:
    if a in used: continue
    Lp = [a]; used.add(a); c = nxt[a]
    while c != a: Lp.append(c); used.add(c); c = nxt[c]
    loops.append(Lp)
print('loops', [len(l) for l in loops])
if len(loops) > 1:
    # small enclosed islands of kept faces -> absorb into zone and redo the loop
    main = max(loops, key=len); add = []
    for lp in loops:
        if lp is main: continue
        ls_ = set(lp)
        add += [i for i in cand if i not in set(Z.tolist()) and set(int(x) for x in PL[i]) <= ls_]
    print('absorbing island faces', add, [(len(PL[i]), round(abs(pnormal(V, PL[i]) @ ax), 2), round(rho[PL[i]].mean(), 2), round(th[PL[i]].mean(), 1)) for i in add])
    Z = np.array(sorted(set(Z.tolist()) | set(add)))
    cnt = defaultdict(int); dire = {}
    for i in Z:
        f = PL[i]
        for k in range(len(f)):
            a, b = int(f[k]), int(f[(k + 1) % len(f)]); key = (min(a, b), max(a, b)); cnt[key] += 1; dire[key] = (a, b)
    be = [dire[k] for k, c in cnt.items() if c == 1]; nxt = {a: b for a, b in be}
    loops = []; used = set()
    for a, _ in be:
        if a in used: continue
        Lp = [a]; used.add(a); c = nxt[a]
        while c != a: Lp.append(c); used.add(c); c = nxt[c]
        loops.append(Lp)
    print('loops now', [len(l) for l in loops])
assert len(loops) == 1
L = np.array(loops[0])

allE = edges_of(PL, cand); Zs = set(Z.tolist())
inner = np.zeros(len(L), bool)
for k in range(len(L)):
    a, b = L[k], L[(k + 1) % len(L)]; fs = [f for f in allE[(min(a, b), max(a, b))] if f not in Zs]
    inner[k] = any((f in wall) or rho[PL[f]].max() < 0.6 for f in fs)
dif = np.diff(np.r_[inner[-1], inner].astype(int))
starts = np.nonzero(dif == 1)[0]; lens = []
for s in starts:
    l = 0
    while inner[(s + l) % len(L)] and l < len(L): l += 1
    lens.append(l)
print('inner runs (start,len)', list(zip(starts.tolist(), lens)))
s = starts[int(np.argmax(lens))]; L = np.roll(L, -s); inner = np.roll(inner, -s); nin = max(lens)

# param: u = arc length along eye outline, v = rho
tg = np.linspace(-180, 180, 3601); Rg = Rof(tg, R)
Ug = np.r_[0, np.cumsum(0.5 * (Rg[1:] + Rg[:-1]) * np.radians(np.diff(tg)))]
U = lambda t: np.interp(t, tg, Ug); Uinv = lambda u: np.interp(u, Ug, tg)
u = U(th[L]); v = rho[L].copy()
iu = u[:nin + 1]; sgn = np.sign(iu[-1] - iu[0])
# longest strictly monotone subsequence (keepers); others interpolated by 3D arc length between keepers
import bisect
x = sgn * iu; n_ = len(x); tails = []; tidx = []; prev = [-1] * n_
for k in range(n_):
    j = bisect.bisect_left(tails, x[k])
    if j == len(tails): tails.append(x[k]); tidx.append(k)
    else: tails[j] = x[k]; tidx[j] = k
    prev[k] = tidx[j - 1] if j > 0 else -1
keep = []; k = tidx[-1]
while k != -1: keep.append(k); k = prev[k]
keep = keep[::-1]
if keep[0] != 0: keep = [0] + [q for q in keep if sgn * (iu[q] - iu[0]) > 0]
if keep[-1] != n_ - 1: keep = [q for q in keep if sgn * (iu[n_ - 1] - iu[q]) > 0] + [n_ - 1]
Pin = V[L[:nin + 1]]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pin, axis=0), axis=1))]
iu2 = np.interp(arc, arc[keep], iu[keep])
print('inner run: u shifted max %.3f mm (count %d of %d)' % (np.abs(iu2 - iu).max(), (np.abs(iu2 - iu) > 1e-6).sum(), nin + 1))
u[:nin + 1] = iu2
ou = u[nin:]; print('outer run monotone', bool(np.all(np.diff(ou) * (-sgn) > 0)), 'outer verts', len(ou))
P2 = np.c_[u, v]
cr = seg_intersections(P2, list(range(len(L)))); print('param loop crossings', cr); assert cr == 0

# interior sampling, graded from rim
S0, G, SMAX = 0.15, 0.28, 0.9
sp = lambda t: np.minimum(S0 + G * t, SMAX)
ug = P2[:nin + 1][np.argsort(P2[:nin + 1, 0])]
def env(uq, w=0.35):
    out = np.empty(len(uq))
    for k, x in enumerate(uq):
        m = np.abs(ug[:, 0] - x) < w; out[k] = ug[m, 1].max() if m.any() else np.interp(x, ug[:, 0], ug[:, 1])
    return out
path = Path(np.r_[P2, P2[:1]])
A = P2; B = np.roll(P2, -1, 0)
def segdist(Q):
    d = np.full(len(Q), 1e9)
    for s0 in range(0, len(A), 200):
        a = A[s0:s0 + 200]; b = B[s0:s0 + 200]; ab = b - a; l2 = np.maximum((ab ** 2).sum(1), 1e-12)
        t = np.clip(((Q[:, None, :] - a[None]) * ab[None]).sum(2) / l2[None], 0, 1)
        p = a[None] + t[..., None] * ab[None]; d = np.minimum(d, np.linalg.norm(Q[:, None, :] - p, axis=2).min(1))
    return d
umin, umax = P2[:, 0].min(), P2[:, 0].max(); pts = []; t = S0; row = 0
while t < RO + 0.5:
    s_ = sp(t); us = np.arange(umin, umax, s_) + (row % 2) * s_ / 2; row += 1
    Q = np.c_[us, env(us) + t]
    Q = Q[path.contains_points(Q)]
    if len(Q):
        Q = Q[segdist(Q) > 0.6 * s_]
        if pts and len(Q):
            dd, _ = cKDTree(np.vstack(pts)).query(Q); Q = Q[dd > 0.7 * s_]
        if len(Q): pts.append(Q)
    t += s_ * 0.866
IP = np.vstack(pts); print('interior pts', len(IP))

# boundary as editable lists: global ids (new split verts get ids >= len(V)), param pts, inner flag
Bid = list(L.tolist()); BP = [p for p in P2]; Bin = [k <= nin for k in range(len(L))]
EBV = []; splits = defaultdict(list)   # (a,b) original kept edge -> inserted ids (ordered a->b along param insert)
def pos3(i): return V[i] if i < len(V) else EBV[i - len(V)]
for it in range(12):
    P2b = np.array(BP); nb_ = len(P2b); pathb = Path(np.r_[P2b, P2b[:1]])
    X = np.vstack([P2b, IP]); S = Delaunay(X).simplices
    S = S[pathb.contains_points(X[S].mean(1))]
    es = set()
    for t3 in S:
        for k in range(3): a_, b_ = t3[k], t3[(k + 1) % 3]; es.add((min(a_, b_), max(a_, b_)))
    miss = [k for k in range(nb_) if (min(k, (k + 1) % nb_), max(k, (k + 1) % nb_)) not in es]
    if not miss: break
    # first remove interior pts encroaching, then split boundary edges still missing on 2nd+ hit
    rm = np.zeros(len(IP), bool)
    for k in miss:
        p, q = BP[k], BP[(k + 1) % nb_]; mid = (p + q) / 2; r = np.linalg.norm(p - q) / 2
        rm |= np.linalg.norm(IP - mid, axis=1) < r * 1.3 + 0.02
    if rm.any():
        print('iter', it, 'missing', len(miss), 'removing interior pts', rm.sum()); IP = IP[~rm]; continue
    for k in sorted(miss, reverse=True):
        ia, ib = Bid[k], Bid[(k + 1) % nb_]
        m3 = (pos3(ia) + pos3(ib)) / 2; nid = len(V) + len(EBV); EBV.append(m3)
        splits[(ia, ib)].append(nid)
        Bid.insert(k + 1, nid); BP.insert(k + 1, (BP[k] + BP[(k + 1) % nb_]) / 2); Bin.insert(k + 1, Bin[k])
    print('iter', it, 'split boundary edges', len(miss))
assert not miss, miss
P2 = np.array(BP); L = np.array(Bid); innerB = np.array(Bin); nb_ = len(L)
import os
if os.environ.get('UE_EARSPLIT'):
    # split tris spanning 3 boundary verts (rim ears) 1->3 at centroid: gives the fill a free vertex there
    S = [list(t) for t in S]; IPl = list(IP); add = 0
    for k3 in range(len(S)):
        t3 = S[k3]
        if all(q < nb_ for q in t3):
            g = len(X); X = np.vstack([X, X[t3].mean(0)]); IPl.append(X[-1]); a_, b_, c_ = t3
            S[k3] = [a_, b_, g]; S.append([b_, c_, g]); S.append([c_, a_, g]); add += 1
    S = np.array(S); IP = np.array(IPl); print('ear tris split', add)

print('boundary verts', nb_, 'split verts', len(EBV))
def sarea(P): return 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
ta = 0.5 * np.cross(X[S[:, 1]] - X[S[:, 0]], X[S[:, 2]] - X[S[:, 0]])
print('tris', len(S), 'area tris %.4f poly %.4f' % (np.abs(ta).sum(), abs(sarea(P2))))
# every boundary vertex used, interior verts used
assert len(set(S.ravel())) == len(X), 'unused pts'

# 3D positions
ti = Uinv(IP[:, 0]); ri = Rof(ti, R) + IP[:, 1]; xi = ri * np.cos(np.radians(ti)); yi = ri * np.sin(np.radians(ti))
Vb = np.array([pos3(i) for i in L]); Yb = Vb - c0; hb = Yb @ ax
Y = V - c0; xv, yv = Y @ b1, Y @ b2
ring = near & (rho > RO) & (rho < 7.5) & (th > TH0 - THF - 20) & (th < TH1 + THF + 20) & (np.abs(h) < 9)
ring[L[L < len(V)]] = False
ri_ = np.nonzero(ring)[0]
rbf = RBFInterpolator(np.r_[np.c_[Yb @ b1, Yb @ b2], np.c_[xv[ri_], yv[ri_]]], np.r_[hb, h[ri_]], kernel='thin_plate_spline', smoothing=SMOOTH)
hi = rbf(np.c_[xi, yi]); res_b = hb - rbf(np.c_[Yb @ b1, Yb @ b2])
print('fit residual at boundary: inner p95 %.3f max %.3f | outer p95 %.3f max %.3f' % (
    np.percentile(np.abs(res_b[innerB]), 95), np.abs(res_b[innerB]).max(),
    np.percentile(np.abs(res_b[~innerB]), 95), np.abs(res_b[~innerB]).max()))
Ad = defaultdict(set)
for t3 in S:
    for k in range(3): a, b = t3[k], t3[(k + 1) % 3]; Ad[a].add(b); Ad[b].add(a)
ni = len(IP); M = lil_matrix((ni, ni)); rhs = np.zeros(ni)
for k in range(ni):
    g = nb_ + k; nbk = list(Ad[g]); M[k, k] = len(nbk)
    for j in nbk:
        if j >= nb_: M[k, j - nb_] -= 1
        else: rhs[k] += res_b[j]
corr = spsolve(M.tocsr(), rhs); hi2 = hi + corr
print('harmonic corr max %.3f' % np.abs(corr).max())
NP = c0 + np.outer(xi, b1) + np.outer(yi, b2) + np.outer(hi2, ax)

gi = np.r_[L, len(V) + len(EBV) + np.arange(ni)]
Tn = gi[S]
a, b = L[0], L[1]; ok = None
for t3 in Tn:
    for k in range(3):
        if t3[k] == a and t3[(k + 1) % 3] == b: ok = True
        if t3[k] == b and t3[(k + 1) % 3] == a: ok = False
if not ok: Tn = Tn[:, ::-1]
print('orientation', 'kept' if ok else 'flipped')
V2 = np.vstack([V] + ([np.array(EBV)] if EBV else []) + [NP])
nn = np.cross(V2[Tn[:, 1]] - V2[Tn[:, 0]], V2[Tn[:, 2]] - V2[Tn[:, 0]]); ar = np.linalg.norm(nn, axis=1) / 2
nn /= np.maximum(2 * ar, 1e-12)[:, None]
print('new tris n.ax min %.3f (<0.5: %d, <0: %d) min area %.5f' % ((nn @ ax).min(), ((nn @ ax) < 0.5).sum(), ((nn @ ax) < 0).sum(), ar.min()))
spl = [(a_, b_, *ids) for (a_, b_), ids in splits.items()]
import pickle; pickle.dump(dict(Z=Z, NP=NP, EBV=np.array(EBV).reshape(-1, 3), T=Tn, L=L, innerB=innerB, IP=IP, P2=P2, S=S, splits=dict(splits), nV=len(V)), open(SD + 'patch.pkl', 'wb'))
