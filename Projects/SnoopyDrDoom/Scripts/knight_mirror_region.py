# Offline (numpy/scipy): replace right rolled band window with mirrored left band.
# argv: full.npz sym.npy out.npz   Figure is turned, so mirror plane = neck plane tilted ~15 deg + fit.
import sys, numpy as np
from collections import defaultdict
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
import scipy.sparse as sp, scipy.sparse.linalg as spl
fn, symf, out = sys.argv[1:4]
d = np.load(fn); P, F, FP = d['P'], d['F'], d['FP']; x = np.load(symf)
m0 = np.array([.966, -.259, 0]); p0 = np.array([1.7, 4.8, 87])
def T(p):
    Q = p - 2 * ((p - p0) @ m0)[:, None] * m0
    return R.from_rotvec(x[:3]).apply(Q - p0) + p0 + x[3:]
c = np.array([0., 0., 0.]); e_ = np.array([.966, -.259, 0]); z_ = np.array([0, 0, 1.]); fr = np.array([-.259, -.966, 0])
n = fr; a = e_; b = z_
uvh = lambda V: np.c_[V @ e_, V @ z_, V @ fr]   # screen x, z, depth toward viewer
POLY = np.array([(3.2, 83.6), (5, 81.5), (10, 80.7), (14, 81.7), (15.6, 84.5), (16.4, 87.3), (18.9, 87.4), (19, 88.2),
                 (22, 89.6), (24, 89.5), (26, 92), (26, 92.8), (24, 92.5), (19, 91.3), (13, 92.5), (9.5, 91), (7, 88.5), (4.6, 85.5)])
GAP, R_BLEND = 0.2, 1.6
from matplotlib.path import Path
def inwin(q, s=0.):
    r = Path(POLY).contains_points(q[:, :2], radius=-s if Path(POLY).contains_point(POLY.mean(0), radius=-s) else s)
    return r & (q[:, 2] > 6 - 0.6 * (q[:, 0] - 5))
def comp(Fs):
    # largest face-connected component
    e2f = defaultdict(list)
    for i, f in enumerate(Fs):
        for j in range(3): e2f[tuple(sorted((f[j], f[(j + 1) % 3])))].append(i)
    seen = np.zeros(len(Fs), bool); best = []
    for s in range(len(Fs)):
        if seen[s]: continue
        st = [s]; seen[s] = True; cur = []
        while st:
            i = st.pop(); cur.append(i); f = Fs[i]
            for j in range(3):
                for k in e2f[tuple(sorted((f[j], f[(j + 1) % 3])))]:
                    if not seen[k]: seen[k] = True; st.append(k)
        if len(cur) > len(best): best = cur
    return np.array(best)
def bloops(Fs):
    c_ = defaultdict(int); dr = {}
    for f in Fs:
        for j in range(3):
            e = (f[j], f[(j + 1) % 3]); k = tuple(sorted(e)); c_[k] += 1; dr[k] = e
    nx = defaultdict(list)
    for k, v in c_.items():
        if v == 1: p_, q_ = dr[k]; nx[p_].append(q_)
    return nx
def walk(nx):
    left = set(nx); loops = []
    while left:
        s = next(iter(left)); lp = [s]; left.discard(s); v = nx[s][0]
        while v != s:
            lp.append(v); left.discard(v); v = nx[v][0]
        loops.append(lp)
    return loops

# --- hole on right
q = uvh(P); cen = q[F].mean(1)
near = (P[F].mean(1)[:, 0] > 0) & (np.abs(P[F].mean(1)[:, 2] - 88) < 14)
hit = inwin(cen) & near
polys = set(FP[hit].tolist())
inc = np.isin(FP, list(polys))
for it in range(40):
    # whole polygons, outer rest; drop ears until loop is clean
    keepF = F[~inc]
    nx = bloops(keepF)
    # boundary edges adjacent to cut only
    cutE = {tuple(sorted((f[j], f[(j + 1) % 3]))) for f in F[inc] for j in range(3)}
    nxc = {k: [w for w in v if tuple(sorted((k, w))) in cutE] for k, v in nx.items()}
    nxc = defaultdict(list, {k: v for k, v in nxc.items() if v})
    add = set()
    bad = [k for k, v in nxc.items() if len(v) > 1]
    bset = set(nxc)
    for i, f in enumerate(F):
        if inc[i] or not all(v in bset for v in f): continue
        cnt = sum(1 for j in range(3) if f[(j + 1) % 3] in nxc.get(f[j], []))
        if cnt >= 2: add.add(FP[i])
    for k in bad:
        add |= set(FP[(F == k).any(1) & ~inc].tolist())
    if not add: break
    polys |= add; inc = np.isin(FP, list(polys))
print('iters', it, 'added last', len(add), 'polys', len(polys), 'bnd', len(nxc))
ends = [v for vs in nxc.values() for v in vs if v not in nxc]
print('dead ends', [(int(e), P[e].round(2).tolist()) for e in ends][:8])
hole = walk(nxc)
print('loops', sorted(len(l) for l in hole), 'cut verts', len(np.unique(F[inc])))
hole = max(hole, key=len)
print('cut polys', len(polys), 'hole', len(hole), 'iters', it)

# --- source patch: mirrored left
TP = T(P); tq = uvh(TP)
sh = inwin(tq[F].mean(1), 0.3) & (P[F].mean(1)[:, 0] < 3)
Fs = F[sh]; Fs = Fs[comp(Fs)]
sloops = walk(bloops(Fs))
print('src faces', len(Fs), 'src loops', sorted(len(l) for l in sloops))
# fill tiny holes in source by dropping nothing: only accept one outer loop + tiny
outer = max(sloops, key=len)
extra = [l for l in sloops if l is not outer]
vid = np.unique(Fs); rid = -np.ones(len(P), int); rid[vid] = np.arange(len(vid))
S = TP[vid].copy(); FS = rid[Fs][:, ::-1]   # mirror flips winding
L1 = rid[outer][::-1]
hP = P[hole]
# nearest point on hole polyline
A_ = hP; B_ = np.roll(hP, -1, 0)
def nearest(p):
    ab = B_ - A_; t = np.clip(((p - A_) * ab).sum(1) / (ab * ab).sum(1), 0, 1)
    z = A_ + t[:, None] * ab; dd = np.linalg.norm(z - p, axis=1); i = dd.argmin(); return z[i]
tgt = np.array([nearest(p) for p in S[L1]])
dirn = S[L1] - tgt; dl = np.linalg.norm(dirn, axis=1, keepdims=True)
tgt = tgt + dirn / np.maximum(dl, 1e-6) * np.minimum(dl, GAP)
disp = tgt - S[L1]
# over the strap: no pull, strip becomes a sloped groove wall, so the roll keeps its shape
ql = uvh(S[L1])
gain = 1 - ((ql[:, 0] > 15.8) & (ql[:, 0] < 19.2) & (ql[:, 1] < 88.6))
disp = disp * gain[:, None]
print('edge disp mean/max', np.linalg.norm(disp, axis=1).mean().round(2), np.linalg.norm(disp, axis=1).max().round(2))
# harmonic extension of disp, faded by distance from edge
N = len(S); I = np.r_[FS[:, 0], FS[:, 1], FS[:, 2], FS[:, 1], FS[:, 2], FS[:, 0]]; J = np.r_[FS[:, 1], FS[:, 2], FS[:, 0], FS[:, 0], FS[:, 1], FS[:, 2]]
Ad = sp.coo_matrix((np.ones(len(I)), (I, J)), shape=(N, N)).tocsr(); Ad.data[:] = 1
Lap = sp.diags(np.asarray(Ad.sum(1)).ravel()) - Ad
fix = np.zeros(N, bool); fix[L1] = True
free = np.where(~fix)[0]
D = np.zeros((N, 3)); D[L1] = disp
Ls = spl.factorized(Lap[free][:, free].tocsc())
rhs = -Lap[free][:, L1] @ disp
for k in range(3): D[free, k] = Ls(np.asarray(rhs[:, k]).ravel())
dist, _ = cKDTree(S[L1]).query(S)
t = np.clip(1 - dist / R_BLEND, 0, 1); w = t * t * (3 - 2 * t)
S2 = S + D * w[:, None]

# --- zip strip L1 <-> hole, both ordered same way round
def orient(idx, pts):
    q2 = uvh(pts)[:, :2]; ar = 0.5 * np.sum(q2[:, 0] * np.roll(q2[:, 1], -1) - np.roll(q2[:, 0], -1) * q2[:, 1])
    return ar
L = list(L1); H = list(hole)
if orient(L, S2[L]) * orient(H, P[H]) < 0: H = H[::-1]
# start at closest pair, then DP: minimum total diagonal length round the loop
dm = np.linalg.norm(S2[L][:, None] - P[H][None], axis=2)
il, ih = np.unravel_index(np.argmin(dm), dm.shape)
L = L[il:] + L[:il]; H = H[ih:] + H[:ih]
nl, nh = len(L), len(H)
L2 = S2[L + [L[0]]]; H2 = P[H + [H[0]]]
D2 = np.linalg.norm(L2[:, None] - H2[None], axis=2)
C = np.full((nl + 1, nh + 1), np.inf); C[0, 0] = 0
back = np.zeros((nl + 1, nh + 1), np.int8)
for i in range(nl + 1):
    for j in range(nh + 1):
        if i and C[i - 1, j] + D2[i, j] < C[i, j]: C[i, j] = C[i - 1, j] + D2[i, j]; back[i, j] = 1
        if j and C[i, j - 1] + D2[i, j] < C[i, j]: C[i, j] = C[i, j - 1] + D2[i, j]; back[i, j] = 2
LV = lambda k: ('s', L[k % nl]); HV = lambda k: ('h', H[k % nh])
pos = lambda t_: S2[t_[1]] if t_[0] == 's' else P[t_[1]]
nf_ = []; i, j = nl, nh
while i or j:
    if back[i, j] == 1: nf_.append((LV(i - 1), LV(i), HV(j))); i -= 1
    else: nf_.append((LV(i), HV(j), HV(j - 1))); j -= 1
print('strip longest edge', round(float(max(D2[i_, j_] for i_ in range(0, nl, 7) for j_ in [int(np.argmin(D2[i_]))])), 2))
# outward by n
Fout = []
enc = lambda t_: -(t_[1] + 1) if t_[0] == 's' else t_[1]
for f in nf_:
    p, q_, r = [pos(t_) for t_ in f]
    nn = np.cross(q_ - p, r - p)
    Fout.append([enc(t_) for t_ in (f if nn @ n > 0 else f[::-1])])
Fall = np.r_[-(FS + 1), np.array(Fout)]
qq = uvh(S2)
print('src h range', qq[:, 2].min().round(2), qq[:, 2].max().round(2), 'new verts', len(S2), 'new faces', len(Fall), 'strip', len(Fout))
np.savez(out, polys=np.array(sorted(polys)), V=S2, F=Fall, hole=np.array(H))
