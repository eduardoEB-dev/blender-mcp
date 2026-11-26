# Seal EarR socket (adapted from earL_seal_work/fill.py): radial height field from interior C (stereographic coords), TPS on intact side ring + harmonic boundary blend,
# r = min(r_side, r_plane) -> hat-seat continuation exactly planar at ZP. Lip/brim skin (z>ZP) outside zone (zone.py). Never touches Blender.
# usage: python fill.py [SMOOTH=1.0] [S0=0.5] [S1=1.0] [RING=6]
from common import *
from scipy.spatial import cKDTree, Delaunay
from scipy.interpolate import RBFInterpolator
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve
from matplotlib.path import Path
import pickle
kw = dict(a.split('=') for a in sys.argv[1:]); SMOOTH = float(kw.get('SMOOTH', 1.0)); S0 = float(kw.get('S0', 0.5)); S1 = float(kw.get('S1', 1.0)); RING = float(kw.get('RING', 6))
S, V, PL = load(); Zd = pickle.load(open(SD + 'zone.pkl', 'rb')); L = Zd['L']; Z = Zd['Z']; zv = set(int(x) for i in Z for x in PL[i])
C = np.load(SD + 'starC.npy'); vn = np.load(SD + 'ringvn.npy')
def dirs(P):
    d = P - C; r = np.linalg.norm(d, axis=1); return d / r[:, None], r
dB, rB = dirs(V[L]); m = dB.mean(0); m /= np.linalg.norm(m)
e1 = np.cross(m, [0, 0, 1]); e1 /= np.linalg.norm(e1); e2 = np.cross(m, e1)
Rm = np.median(rB); K = 2 * Rm
def stereo(d): return K * np.c_[d @ e1, d @ e2] / (1 + d @ m)[:, None]
def istereo(q):
    q = q / K; s = (q ** 2).sum(1); return (2 * q[:, :1] * e1 + 2 * q[:, 1:] * e2 + (1 - s)[:, None] * m) / (1 + s)[:, None]
def rplane(d):  # ray C + t d hits z=ZP
    return np.where(d[:, 2] > 1e-6, (ZP - C[2]) / np.maximum(d[:, 2], 1e-6), 1e9)
P2 = stereo(dB); print('boundary %d, loop crossings %d, Rm %.1f' % (len(L), seg_intersections(P2, list(range(len(L)))), Rm))
# ring samples: intact side skin outside the zone
near = np.linalg.norm(V - C, axis=1) < 90; nn_ = np.nonzero(near)[0]
kb = cKDTree(V[L]); dd = kb.query(V[nn_])[0]
ZLO = float(kw.get('ZLO', 177.0)); sv = set(int(x) for i in np.nonzero(S['sock'])[0] for x in PL[i])
ring = np.array([x for x, d in zip(nn_, dd) if 0.3 < d < RING and x not in zv and x not in sv and ZLO < V[x, 2] < ZP - 0.05])
dr, rr = dirs(V[ring]); ring = ring[(dr * vn[ring]).sum(1) > 0.15]
dr, rr = dirs(V[ring]); Qr = stereo(dr)
path = Path(np.r_[P2, P2[:1]]); ins = path.contains_points(Qr); ring = ring[~ins]; Qr = Qr[~ins]; rr = rr[~ins]
side_b = V[L, 2] < ZP - 0.005
Xf = np.r_[P2[side_b], Qr]; Hf = np.r_[rB[side_b], rr]
print('ring samples %d (side boundary %d, plane boundary %d)' % (len(ring), side_b.sum(), (~side_b).sum()))
rbf = RBFInterpolator(Xf, Hf, kernel='thin_plate_spline', smoothing=SMOOTH)
scale = np.median(np.linalg.norm(np.diff(np.r_[P2, P2[:1]], axis=0), axis=1) / np.maximum(np.linalg.norm(np.diff(np.r_[V[L], V[L[:1]]], axis=0), axis=1), 1e-9))
A_ = P2; B_ = np.roll(P2, -1, 0); ab = B_ - A_; l2 = np.maximum((ab ** 2).sum(1), 1e-12)
def segdist(Q):
    d = np.full(len(Q), 1e9)
    for s0 in range(0, len(Q), 300):
        q = Q[s0:s0 + 300]; t = np.clip(((q[:, None, :] - A_[None]) * ab[None]).sum(2) / l2[None], 0, 1)
        d[s0:s0 + 300] = np.linalg.norm(q[:, None, :] - (A_[None] + t[..., None] * ab[None]), axis=2).min(1)
    return d
s_b = max(S0 * scale, np.median(np.sqrt(l2)))
spf = lambda d: np.minimum(s_b + 0.3 * d, S1 * scale)
g0 = 0.15 * scale; xs = np.arange(P2[:, 0].min(), P2[:, 0].max(), g0); ys = np.arange(P2[:, 1].min(), P2[:, 1].max(), g0 * 0.866)
G = np.array([(x + (k % 2) * g0 / 2, y) for k, y in enumerate(ys) for x in xs]); G = G[path.contains_points(G)]
dG = segdist(G); keep = dG > 0.6 * spf(dG); G = G[keep]; dG = dG[keep]
acc = []; cell = defaultdict(list); CS = S1 * scale
for k in np.argsort(dG):
    p = G[k]; s = spf(dG[k]) * 0.95; cx, cy = int(p[0] // CS), int(p[1] // CS); ok = True
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for q in cell[(cx + i, cy + j)]:
                if (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 < s * s: ok = False; break
            if not ok: break
        if not ok: break
    if ok: acc.append(p); cell[(cx, cy)].append(p)
IP = np.array(acc); print('interior pts', len(IP), 'scale %.4f s_b(2D) %.4f' % (scale, s_b))
Bid = list(L.tolist()); BP = [p for p in P2]; EBV = []; splits = defaultdict(list)
def pos3(i): return V[i] if i < len(V) else EBV[i - len(V)]
for it in range(20):
    P2b = np.array(BP); nb_ = len(P2b); pathb = Path(np.r_[P2b, P2b[:1]])
    X = np.vstack([P2b, IP]); Sx = Delaunay(X).simplices; Sx = Sx[pathb.contains_points(X[Sx].mean(1))]
    es = set((min(t3[k], t3[(k + 1) % 3]), max(t3[k], t3[(k + 1) % 3])) for t3 in Sx for k in range(3))
    miss = [k for k in range(nb_) if (min(k, (k + 1) % nb_), max(k, (k + 1) % nb_)) not in es]
    if not miss: break
    rm = np.zeros(len(IP), bool)
    for k in miss:
        p, q = BP[k], BP[(k + 1) % nb_]; rm |= np.linalg.norm(IP - (p + q) / 2, axis=1) < np.linalg.norm(p - q) / 2 * 1.3 + 0.02 * scale
    if rm.any() and it < 12: IP = IP[~rm]; continue
    for k in sorted(miss, reverse=True):
        ia, ib = Bid[k], Bid[(k + 1) % nb_]; nid = len(V) + len(EBV); EBV.append((pos3(ia) + pos3(ib)) / 2)
        splits[(ia, ib)].append(nid); Bid.insert(k + 1, nid); BP.insert(k + 1, (BP[k] + BP[(k + 1) % nb_]) / 2)
assert not miss, 'boundary edges missing'; assert len(set(Sx.ravel())) == len(X), 'unused pts'
L2 = np.array(Bid); nb_ = len(L2); Vb = np.array([pos3(i) for i in L2]); dBb, rBb = dirs(Vb); ni = len(IP)
dI = istereo(IP); rsI = rbf(IP); rpI = rplane(dI)
rs_b = rbf(np.array(BP)); rp_b = rplane(dBb)
onplane_b = Vb[:, 2] > ZP - 0.005
res_b = np.where(onplane_b, np.maximum(0, rp_b - rs_b) + 0.3, rBb - rs_b)
Ad = defaultdict(set)
for t3 in Sx:
    for k in range(3): a, b = t3[k], t3[(k + 1) % 3]; Ad[a].add(b); Ad[b].add(a)
M = lil_matrix((ni, ni)); rhs = np.zeros(ni)
for k in range(ni):
    nbk = list(Ad[nb_ + k]); M[k, k] = len(nbk)
    for j in nbk:
        if j >= nb_: M[k, j - nb_] -= 1
        else: rhs[k] += res_b[j]
corr = spsolve(M.tocsr(), rhs); rsI2 = rsI + corr
rI = np.minimum(rsI2, rpI); onpl = rpI <= rsI2
print('side boundary residual p95 %.3f max %.3f; harmonic corr max %.3f; interior on plane %d / %d' % (np.percentile(np.abs(res_b[~onplane_b]), 95), np.abs(res_b[~onplane_b]).max(), np.abs(corr).max(), onpl.sum(), ni))
# crease snap: move one vertex of each side/plane sign-change edge onto the zero crossing (f = r_side - r_plane = 0)
if int(kw.get('SNAP', 1)):
    f = rsI2 - rpI; snapped = np.zeros(ni, bool); IPs = IP.copy(); nsn = 0
    E2 = set()
    for t3 in Sx:
        for k in range(3):
            a_, b_ = t3[k] - nb_, t3[(k + 1) % 3] - nb_
            if a_ >= 0 and b_ >= 0: E2.add((min(a_, b_), max(a_, b_)))
    for a_, b_ in sorted(E2, key=lambda e: min(abs(f[e[0]]), abs(f[e[1]]))):
        if np.sign(f[a_]) == np.sign(f[b_]) or snapped[a_] or snapped[b_]: continue
        t = f[a_] / (f[a_] - f[b_]); v_, w_, tt = (a_, b_, t) if t < 0.5 else (b_, a_, 1 - t)
        if tt > 0.45: continue
        IPs[v_] = IP[v_] + tt * (IP[w_] - IP[v_]); cv = corr[v_] + tt * (corr[w_] - corr[v_])
        d1 = istereo(IPs[v_:v_ + 1]); rs1 = rbf(IPs[v_:v_ + 1])[0] + cv; rp1 = rplane(d1)[0]
        dI[v_] = d1[0]; rI[v_] = min(rs1, rp1); rpI[v_] = rp1; f[v_] = 0; snapped[v_] = True; nsn += 1
    IP = IPs; onpl = np.abs((C + dI * rI[:, None])[:, 2] - ZP) < 1e-6
    print('crease snapped %d verts; interior on plane now %d' % (nsn, onpl.sum()))
NP = C + dI * rI[:, None]
gi =np.r_[L2, len(V) + len(EBV) + np.arange(ni)]; Tn = gi[Sx]
a, b = L[0], L[1]; ok = None
for t3 in Tn:
    for k in range(3):
        if t3[k] == a and t3[(k + 1) % 3] == b: ok = True
        if t3[k] == b and t3[(k + 1) % 3] == a: ok = False
if not ok: Tn = Tn[:, ::-1]
splits = {}
oi = [k for k in range(len(L2)) if L2[k] < len(V)]
for a_i, b_i in zip(oi, oi[1:] + [oi[0] + len(L2)]):
    mid = [int(L2[k % len(L2)]) for k in range(a_i + 1, b_i)]
    if mid: splits[(int(L2[a_i]), int(L2[b_i % len(L2)]))] = mid
print('split boundary edges %d (inserted verts %d)' % (len(splits), sum(len(v) for v in splits.values())))
P = dict(Z=Z, NP=NP, EBV=np.array(EBV).reshape(-1, 3), T=Tn, L=L2, splits=splits, nV=len(V), onpl=onpl, C=C)
V2all = np.vstack([V, P['EBV'], NP])
nrm = np.cross(V2all[Tn[:, 1]] - V2all[Tn[:, 0]], V2all[Tn[:, 2]] - V2all[Tn[:, 0]]); ar = np.linalg.norm(nrm, axis=1); nrm /= np.maximum(ar, 1e-15)[:, None]
cen = V2all[Tn].mean(1); dc, _ = dirs(cen)
print('new tris %d; facing outward (n.d>0) %d, n.d<0.05 %d; min area %.4f' % (len(Tn), ((nrm * dc).sum(1) > 0).sum(), ((nrm * dc).sum(1) < 0.05).sum(), ar.min() / 2))
pickle.dump(P, open(SD + 'f1_patch.pkl', 'wb'))
V2, PL2, remap = compose(V, PL, P)
save_state(SD + 'f1.npz', V2, PL2)
print('STATE f1.npz', len(V2), len(PL2), 'removed faces', len(Z))
