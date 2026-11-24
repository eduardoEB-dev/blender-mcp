# Build a clean closed round medal from full-res verts/tris (numpy arrays, world mm).
# Front = rays along medal axis; rim band revolved so it's truly round; back = quadratic fit to real back.
import numpy as np, json, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def build(v, t, fit, dr=0.08, n_th=600, rim_from=6.35):
    C = np.array(fit['c']); n = np.array(fit['n']); u = np.array(fit['u']); w = np.array(fit['w']); R = fit['R']
    keep = np.linalg.norm(v[t].mean(1) - C, axis=1) < 16
    T = t[keep]; ids, inv = np.unique(T, return_inverse=True)
    bvh = BVHTree.FromPolygons(v[ids].tolist(), inv.reshape(-1, 3).tolist())
    rs = np.arange(dr, R + 1e-6, dr); rs[-1] = R
    th = np.linspace(0, 2 * np.pi, n_th, endpoint=False)
    F = np.full((len(rs), n_th), np.nan); Bk = np.full((len(rs), n_th), np.nan)
    D = Vector((-n).tolist())
    for i, r in enumerate(rs):
        for j, a in enumerate(th):
            p = C + r * np.cos(a) * u + r * np.sin(a) * w
            o = Vector((p + 7 * n).tolist())
            hit = bvh.ray_cast(o, D, 12)
            if hit[0] is None:
                continue
            f = (np.array(hit[0]) - C) @ n
            F[i, j] = f
            o2 = Vector((np.array(hit[0]) - n * 0.15).tolist())
            h2 = bvh.ray_cast(o2, D, 9)
            if h2[0] is not None:
                Bk[i, j] = (np.array(h2[0]) - C) @ n
    # fill misses
    for i in range(len(rs)):
        m = np.isnan(F[i])
        if m.any():
            F[i, m] = np.nanmedian(F[i])
    # revolve rim, blend into raw face
    prof = np.nanmedian(F, axis=1)
    # outermost rings fall off the rim onto the chest: hold the rim height to the edge
    e_i = np.searchsorted(rs, R - 0.2)
    prof[e_i:] = prof[e_i]
    for i, r in enumerate(rs):
        k = np.clip((r - (rim_from - 0.2)) / 0.2, 0, 1)
        F[i] = (1 - k) * F[i] + k * prof[i]
    # back: robust quadratic from real back hits inside the rim
    A, Th = np.meshgrid(rs, th, indexing='ij')
    x = A * np.cos(Th); y = A * np.sin(Th)
    Q = lambda X, Y: np.c_[np.ones(X.size), X.ravel(), Y.ravel(), X.ravel()**2, (X * Y).ravel(), Y.ravel()**2]
    mk = (~np.isnan(Bk)) & (A < R - 0.4) & (Bk < F - 0.5)
    X, Y, Z = x[mk], y[mk], Bk[mk]
    for _ in range(8):
        c = np.linalg.lstsq(Q(X, Y), Z, rcond=None)[0]
        e = np.abs(Q(X, Y) @ c - Z)
        g = e < max(0.1, np.percentile(e, 80))
        X, Y, Z = X[g], Y[g], Z[g]
    rms = float((Q(X, Y) @ c - Z).std())
    B_edge = (Q(R * np.cos(th), R * np.sin(th)) @ c)
    verts, faces = [], []
    def add(r, a, h):
        verts.append((C + r * np.cos(a) * u + r * np.sin(a) * w + h * n).tolist())
        return len(verts) - 1
    # front
    cf = len(verts); verts.append((C + float(prof[0]) * n).tolist())
    fr = [[add(rs[i], th[j], F[i, j]) for j in range(n_th)] for i in range(len(rs))]
    for j in range(n_th):
        faces.append((cf, fr[0][j], fr[0][(j + 1) % n_th]))
    for i in range(len(rs) - 1):
        for j in range(n_th):
            k = (j + 1) % n_th
            faces.append((fr[i][j], fr[i + 1][j], fr[i + 1][k], fr[i][k]))
    # back
    nb = 28
    brs = np.linspace(R, R / nb, nb)
    br = []
    for r in brs:
        xx = r * np.cos(th); yy = r * np.sin(th)
        h = Q(xx, yy) @ c
        br.append([add(r, th[j], h[j]) for j in range(n_th)])
    cb = len(verts); verts.append((C + float(c[0]) * n).tolist())
    # wall, rim outer edge down to back edge
    for j in range(n_th):
        k = (j + 1) % n_th
        faces.append((fr[-1][j], br[0][j], br[0][k], fr[-1][k]))
    for i in range(nb - 1):
        for j in range(n_th):
            k = (j + 1) % n_th
            faces.append((br[i][j], br[i + 1][j], br[i + 1][k], br[i][k]))
    for j in range(n_th):
        faces.append((cb, br[-1][(j + 1) % n_th], br[-1][j]))
    info = dict(R=R, rim_h=float(prof[np.argmin(abs(rs - (R - .3)))]), top=float(np.nanmax(F)), edge_wall_min=float((prof[-1] - B_edge).min()),
                edge_wall_max=float((prof[-1] - B_edge).max()), back_rms=rms, back_pts=int(len(Z)), thick_c=float(prof[0] - c[0]), back_coef=[float(x) for x in c])
    return verts, faces, info, prof, rs
