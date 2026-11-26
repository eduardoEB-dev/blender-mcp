# Thin dent strip inside user loop (dent3_loop.py; y -10.8..7.9, z 40.2..47.2, x ±34) left after patch14.
# Strip region per y: zlow(y)-PAD .. zup(y)+PAD from loop extremes. Height field |x|(y,z) grid H, dense biharmonic over strip,
# verts set onto solved surface (soft edge), Laplacian seam band SEAM mm. Both sides.
import numpy as np
if "LOOP" not in globals(): exec(open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\dent3_loop.py").read())
o = bpy.data.objects["Remix"]; assert o.mode == 'OBJECT'
me = o.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); co0 = co.copy()
nr = np.empty(n * 3); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)
Lp = np.array(LOOP); ys = np.arange(Lp[:, 0].min(), Lp[:, 0].max() + 0.01, 0.5)
zlo = np.array([Lp[np.abs(Lp[:, 0] - y) < 0.6, 1].min() for y in ys]); zhi = np.array([Lp[np.abs(Lp[:, 0] - y) < 0.6, 1].max() for y in ys])
k = np.ones(3) / 3; zlo = np.convolve(np.pad(zlo, 1, mode="edge"), k, "valid"); zhi = np.convolve(np.pad(zhi, 1, mode="edge"), k, "valid")
Y = np.arange(ys[0] - 5, ys[-1] + 5 + 1e-6, H); Z = np.arange(zlo.min() - 5, zhi.max() + 5 + 1e-6, H)
YY, ZZ = np.meshgrid(Y, Z, indexing="ij")
U = (YY > ys[0] - PAD) & (YY < ys[-1] + PAD) & (ZZ > np.interp(YY, ys, zlo) - PAD) & (ZZ < np.interp(YY, ys, zhi) + PAD)
WB = np.zeros(n)
def sh(M, a, b): P = np.pad(M, 1, constant_values=False); return P[1 + a:P.shape[0] - 1 + a, 1 + b:P.shape[1] - 1 + b]
for sx in (-1, 1):
    sel = np.nonzero((sx * co[:, 0] > globals().get("XMIN", 26)) & (sx * nr[:, 0] > globals().get("NRT", 0.3)) & (co[:, 1] > Y[0] - 1) & (co[:, 1] < Y[-1] + 1) & (co[:, 2] > Z[0] - 1) & (co[:, 2] < Z[-1] + 1))[0]
    ax = sx * co[sel, 0]; iy = np.round((co[sel, 1] - Y[0]) / H).astype(int); iz = np.round((co[sel, 2] - Z[0]) / H).astype(int)
    ok = (iy >= 0) & (iy < len(Y)) & (iz >= 0) & (iz < len(Z))
    MX = np.full(YY.shape, -np.inf); np.maximum.at(MX, (iy[ok], iz[ok]), ax[ok])  # outer surface = max |x| per bin
    keep = ~ok | (ax > MX[np.clip(iy, 0, len(Y) - 1), np.clip(iz, 0, len(Z) - 1)] - 1.5)  # drop inner surfaces (pocket walls)
    sel, ax, iy, iz, ok = sel[keep], ax[keep], iy[keep], iz[keep], ok[keep]
    S_ = np.zeros(YY.shape); C = np.zeros(YY.shape); np.add.at(S_, (iy[ok], iz[ok]), ax[ok]); np.add.at(C, (iy[ok], iz[ok]), 1)
    X = np.where(C > 0, S_ / np.maximum(C, 1), np.nan)
    for _ in range(300):
        m = np.isnan(X)
        if not m.any(): break
        P = np.pad(X, 1, constant_values=np.nan); X[m] = np.nanmean(np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]]), 0)[m]
    assert not np.isnan(X).any(), "nan bins left"
    idx = -np.ones(YY.shape, int); idx[U] = np.arange(U.sum()); N = U.sum(); A = np.zeros((N, N)); b = np.zeros(N)
    lr = lambda i, j: [((i, j), -4.0), ((i + 1, j), 1.0), ((i - 1, j), 1.0), ((i, j + 1), 1.0), ((i, j - 1), 1.0)]
    for (i, j) in zip(*np.nonzero(U)):
        acc = {}
        for (p, w1) in lr(i, j):
            for (q, w2) in lr(*p): acc[q] = acc.get(q, 0) + w1 * w2
        for (q, w) in acc.items():
            if idx[q] >= 0: A[idx[i, j], idx[q]] += w
            else: b[idx[i, j]] -= w * X[q]
    Xn = X.copy(); Xn[U] = np.linalg.solve(A, b); D = Xn - X
    print("side", sx, "unknowns", N, "fill max", round(D[U].max(), 2), "min", round(D[U].min(), 2))
    gy = (co[sel, 1] - Y[0]) / H; gz = (co[sel, 2] - Z[0]) / H
    i0 = np.clip(np.floor(gy).astype(int), 0, len(Y) - 2); j0 = np.clip(np.floor(gz).astype(int), 0, len(Z) - 2); fy = gy - i0; fz = gz - j0
    bil = lambda G: G[i0, j0] * (1 - fy) * (1 - fz) + G[i0 + 1, j0] * fy * (1 - fz) + G[i0, j0 + 1] * (1 - fy) * fz + G[i0 + 1, j0 + 1] * fy * fz
    w = np.clip(bil(U.astype(float)), 0, 1); tx = bil(Xn)
    co[sel, 0] = sx * (ax + w * (tx - ax))
    E = U & ~(sh(U, 1, 0) & sh(U, -1, 0) & sh(U, 0, 1) & sh(U, 0, -1)); dg = np.where(E, 0.0, 99.0); F = E.copy()
    for kk in range(1, int(SEAM / H) + 1):
        F = F | sh(F, 1, 0) | sh(F, -1, 0) | sh(F, 0, 1) | sh(F, 0, -1); dg[F & (dg > 98)] = kk * H
    wb = np.clip(1 - dg / SEAM, 0, 1); wb = wb * wb * (3 - 2 * wb)
    WB[sel] = np.maximum(WB[sel], wb[np.clip(np.round(gy).astype(int), 0, len(Y) - 1), np.clip(np.round(gz).astype(int), 0, len(Z) - 1)])
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
act = np.nonzero(WB > 0)[0]; e2 = ed[(WB[ed[:, 0]] > 0) | (WB[ed[:, 1]] > 0)]; deg = np.bincount(e2.ravel(), minlength=n).astype(float)
for _ in range(LAP):
    s_ = np.zeros_like(co); np.add.at(s_, e2[:, 0], co[e2[:, 1]]); np.add.at(s_, e2[:, 1], co[e2[:, 0]])
    co[act] += (0.5 * WB[act])[:, None] * (s_[act] / np.maximum(deg[act], 1)[:, None] - co[act])
assert np.isfinite(co).all(); me.vertices.foreach_set("co", co.ravel()); me.update()
mv = np.linalg.norm(co - co0, axis=1); print("moved", (mv > 0.02).sum(), "max", round(mv.max(), 2), "at", co[mv.argmax()].round(1))
