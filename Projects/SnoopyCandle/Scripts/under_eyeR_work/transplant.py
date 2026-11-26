# Pull EyeR lip band (new patch verts + nearby original rim/wall verts) onto the mirrored EyeL head surface.
# usage: python transplant.py [in.pkl] [out.pkl]
import pickle, sys
from lib2 import *
from scipy.spatial import cKDTree
fin = sys.argv[1] if len(sys.argv) > 1 else 'patch_f.pkl'
fout = sys.argv[2] if len(sys.argv) > 2 else 'patch_t.pkl'
TH0, TH1, THF = -166., -47., 8.      # strip + taper
R_FULL, R_ZERO = 1.2, 3.3             # skin-side fade (rho)
WALL_D = 1.0                          # wall-side fade: distance below rim along -ax
D, V, PL = load_head(); c0, ax, b1, b2, R = frame(); P = pickle.load(open(SD + fin, 'rb'))
M = np.load(SD + 'mirror.npz'); n, d = M['n'], M['d']
mir = lambda X: X - 2 * ((X @ n - d)[:, None]) * n
nE = len(P['EBV']); V2 = np.vstack([V, P['EBV'].reshape(-1, 3), P['NP']]); nB = len(V) + nE
# reference surface: head tris around EyeL, mirrored to the EyeR side
cL = mir(c0[None])[0]
nearL = np.linalg.norm(V - cL, axis=1) < 24
TL = []
for f in PL:
    if nearL[f].all():
        for j in range(1, len(f) - 1): TL.append((f[0], f[j], f[j + 1]))
TL = np.array(TL); VM = mir(V)
A, B, C = VM[TL[:, 0]], VM[TL[:, 1]], VM[TL[:, 2]]
kd = cKDTree((A + B + C) / 3)
def closest_on_tri(p, a, b, c):
    # Ericson, vectorised over candidate tris
    ab = b - a; ac = c - a; ap = p - a
    d1 = (ab * ap).sum(1); d2 = (ac * ap).sum(1)
    bp = p - b; d3 = (ab * bp).sum(1); d4 = (ac * bp).sum(1)
    cp = p - c; d5 = (ab * cp).sum(1); d6 = (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2
    den = np.where(np.abs(va + vb + vc) < 1e-20, 1e-20, va + vb + vc)
    v_ = vb / den; w_ = vc / den
    res = a + ab * v_[:, None] + ac * w_[:, None]
    # regions
    m = (d1 <= 0) & (d2 <= 0); res[m] = a[m]
    m = (d3 >= 0) & (d4 <= d3); res[m] = b[m]
    m = (d6 >= 0) & (d5 <= d6); res[m] = c[m]
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0); t = d1 / np.where(d1 - d3 == 0, 1e-20, d1 - d3); res[m] = (a + ab * t[:, None])[m]
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0); t = d2 / np.where(d2 - d6 == 0, 1e-20, d2 - d6); res[m] = (a + ac * t[:, None])[m]
    m = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0); t = (d4 - d3) / np.where((d4 - d3) + (d5 - d6) == 0, 1e-20, (d4 - d3) + (d5 - d6)); res[m] = (b + (c - b) * t[:, None])[m]
    return res
def project(p):
    _, cand = kd.query(p, 40)
    q = closest_on_tri(np.repeat(p[None], len(cand), 0), A[cand], B[cand], C[cand])
    k = np.argmin(np.linalg.norm(q - p, axis=1)); return q[k]
th, rho, h, _ = polar(V2, c0, ax, b1, b2, R)
def tw(t):
    s = np.clip(np.minimum((t - (TH0 - THF)) / THF, ((TH1 + THF) - t) / THF), 0, 1); return s * s * (3 - 2 * s)
# rim height reference per theta: max h of patch boundary inner verts (wall top)
L = P['L']; inn = P['innerB']; rimv = np.array([v for v, i in zip(L, inn) if i])
ord_ = np.argsort(th[rimv]); rt, rh = th[rimv][ord_], h[rimv][ord_]
def rimh(t): return np.interp(t, rt, rh)
zone_v = set(int(x) for i in P['Z'] for x in PL[i])
kept_local = [i for i, f in enumerate(PL) if i not in set(P['Z'].tolist()) and np.linalg.norm(V[f[0]] - c0) < 22]
kept_v = set(int(x) for i in kept_local for x in PL[i])
cand_orig = np.array(sorted(v for v in kept_v if (TH0 - THF) < th[v] < (TH1 + THF) and -1.5 < rho[v] < R_ZERO))
cand = np.r_[cand_orig, np.arange(nB, len(V2))]
w = tw(th[cand])
ws = np.clip((R_ZERO - rho[cand]) / (R_ZERO - R_FULL), 0, 1); ws = ws * ws * (3 - 2 * ws)
depth = rimh(th[cand]) - h[cand]                  # >0 below the rim, down the wall
wd = np.clip(1 - depth / WALL_D, 0, 1); wd = wd * wd * (3 - 2 * wd)
w = w * ws * np.where(rho[cand] < 0.2, wd, 1.0)
moved = {}
newpos = V2.copy()
for v, wv in zip(cand, w):
    if wv <= 1e-3: continue
    q = project(V2[v]); newpos[v] = V2[v] + wv * (q - V2[v])
dm = np.linalg.norm(newpos[cand] - V2[cand], axis=1)
print('candidates', len(cand), '(orig %d)' % len(cand_orig), 'moved >1e-4:', (dm > 1e-4).sum(), 'move p50 %.3f p95 %.3f max %.3f' % (np.median(dm[dm > 1e-4]), np.percentile(dm[dm > 1e-4], 95), dm.max()))
om = cand_orig[np.linalg.norm(newpos[cand_orig] - V[cand_orig], axis=1) > 1e-6]
print('original verts moved', len(om), 'max %.3f' % np.linalg.norm(newpos[om] - V[om], axis=1).max())
P['NP'] = newpos[nB:]; P['MOVE'] = {int(v): newpos[v] for v in om}
pickle.dump(P, open(SD + fout, 'wb'))
