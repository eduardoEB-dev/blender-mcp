import numpy as np, sys
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu
t = float(sys.argv[1]); out = sys.argv[2]; it = int(sys.argv[3]); src = sys.argv[4]
d = np.load(src); V0 = d['V']; F = d['F']; n = len(V0); pin = d['pin'].astype(bool)
SF = F[~pin[F].all(1)]                       # skin faces: everything except locked socket/seat faces
E = np.unique(np.sort(np.concatenate([SF[:, [0, 1]], SF[:, [1, 2]], SF[:, [2, 0]]]), 1), axis=0)
W = coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(n, n)).tocsr()
deg = np.asarray(W.sum(1)).ravel(); deg[deg == 0] = 1; D = diags(deg); L = (D - W).tocsr()
A = (D + t * L @ diags(1 / deg) @ L).tocsr()
fr = np.where(~pin)[0]; fx = np.where(pin)[0]
lu = splu(A[fr][:, fr].tocsc()); Afx = A[fr][:, fx]
def normals(X, FF):
    N = np.zeros_like(X); fn = np.cross(X[FF[:, 1]] - X[FF[:, 0]], X[FF[:, 2]] - X[FF[:, 0]])
    for k in range(3): np.add.at(N, FF[:, k], fn)
    return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-30)
def vol(X): return (X[F[:, 0]] * np.cross(X[F[:, 1]], X[F[:, 2]])).sum() / 6
X = V0.copy()
for _ in range(it):
    N = normals(X, SF); Y = X.copy(); Y[fr] = lu.solve((D @ X)[fr] - Afx @ X[fx])
    dn = ((Y - X) * N).sum(1); X = X + N * dn[:, None]
nn = ((X - V0) * normals(V0, SF)).sum(1); a = np.abs(nn[~pin])
print('t', t, 'it', it, 'vol %.0f -> %.0f (%+.2f%%)' % (vol(V0), vol(X), 100 * (vol(X) / vol(V0) - 1)))
print('move p50 %.3f p95 %.3f p99 %.3f max %.3f at %s; pinned max %.4f' % (*np.percentile(a, [50, 95, 99]), a.max(), X[fr][a.argmax()].round(1), np.abs(X[pin] - V0[pin]).max()))
np.savez(out, V=X, F=F, pin=pin)
