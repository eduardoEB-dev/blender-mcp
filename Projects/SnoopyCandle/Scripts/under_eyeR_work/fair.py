# Fair the patch: tangential relax of new verts (in eye plane) + bilaplacian heights (along ax).
# Rim + outer boundary verts fixed; outer boundary rows include kept 1-ring -> slope continuity.
# usage: python fair.py [in.pkl] [out.pkl] [mu]   mu = weight pulling toward pre-fair heights
import pickle, sys
from lib2 import *
from scipy.sparse import lil_matrix, vstack as svstack, diags
from scipy.sparse.linalg import lsqr, spsolve
fin = sys.argv[1] if len(sys.argv) > 1 else 'patch_f.pkl'
fout = sys.argv[2] if len(sys.argv) > 2 else 'patch_g.pkl'
MU = float(sys.argv[3]) if len(sys.argv) > 3 else 0.02
D, V, PL = load_head(); c0, ax, b1, b2, R = frame(); P = pickle.load(open(SD + fin, 'rb'))
V2 = np.vstack([V, P['EBV'].reshape(-1, 3), P['NP']]); T = P['T']; nB = len(V) + len(P['EBV'])
L = P['L']; innerB = P['innerB']
Y = V2 - c0; X2 = np.c_[Y @ b1, Y @ b2]; H = Y @ ax
adj = defaultdict(set)
for t in T:
    for k in range(3): adj[t[k]].add(t[(k + 1) % 3]); adj[t[k]].add(t[(k + 2) % 3])
# kept 1-ring of outer boundary verts
Zs = set(P['Z'].tolist())
outer = set(int(v) for v, inn in zip(L, innerB) if not inn)
for i, f in enumerate(PL):
    if i in Zs: continue
    fs = [int(x) for x in f]
    for x in fs:
        if x in outer:
            for y in fs:
                if y != x: adj[x].add(y)
I = np.arange(nB, len(V2)); idx = {v: k for k, v in enumerate(I)}
def orient(Xp):
    a = Xp[T[:, 1]] - Xp[T[:, 0]]; b = Xp[T[:, 2]] - Xp[T[:, 0]]; return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
s0 = np.sign(np.median(orient(X2)))
bad0 = (orient(X2) * s0 <= 0).sum()
# 1. tangential relax (uniform Laplacian in plane), reject steps that fold the 2D projection
for it in range(30):
    Xn = X2.copy()
    for v in I:
        nb = list(adj[v]); Xn[v] = 0.6 * X2[v] + 0.4 * X2[nb].mean(0)
    if (orient(Xn) * s0 <= 0).sum() > bad0: print('relax stop at', it); break
    X2 = Xn
print('2D folded tris before/after relax', bad0, (orient(X2) * s0 <= 0).sum())
# 2. bilaplacian heights: rows = interior + outer boundary verts; rim rows skipped
rows = list(I) + sorted(outer)
A = lil_matrix((len(rows), len(I))); rhs = np.zeros(len(rows))
for r, v in enumerate(rows):
    nb = list(adj[v]); w = 1.0 / len(nb)
    if v in idx: A[r, idx[v]] += 1
    else: rhs[r] -= H[v]
    for u in nb:
        if u in idx: A[r, idx[u]] -= w
        else: rhs[r] += w * H[u]
# Lh = 0 rows -> energy ||A h - rhs||^2 ; but bilaplacian = ||L h||^2 over these rows (rows are Laplacians)
H0 = H[I].copy()
# re-evaluate prior height at relaxed xy is unknown; use pre-relax heights as weak prior
A = A.tocsr()
M = (A.T @ A) + MU * diags(np.ones(len(I)))
b = A.T @ rhs + MU * H0
Hn = spsolve(M.tocsc(), b)
print('height change: p50 %.3f p95 %.3f max %.3f' % tuple(np.percentile(np.abs(Hn - H0), [50, 95, 100])))
V2[I] = c0 + np.outer(X2[I, 0], b1) + np.outer(X2[I, 1], b2) + np.outer(Hn, ax)
P['NP'] = V2[nB:]
nn = np.cross(V2[T[:, 1]] - V2[T[:, 0]], V2[T[:, 2]] - V2[T[:, 0]]); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-15)[:, None]
print('n.ax<0: %d' % ((nn @ ax) < 0).sum())
pickle.dump(P, open(SD + fout, 'wb'))
