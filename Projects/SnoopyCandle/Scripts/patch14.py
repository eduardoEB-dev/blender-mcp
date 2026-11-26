# Side hollow above user's contour line (dent2_pts.py: x ±34, y -12 z 40.6 -> y 0.6 z 42.4 -> y 7.9 z 47.5) = sag left by
# noarms2.py fair (unconverged CG). Height field X(y,z)=|x| of outer side on 0.5 mm grid; region = above line-1.5, below z TOPZ,
# y Y0..Y1 -> biharmonic solve (dense, fixed 2+ rings outside) -> verts moved in x to new surface (blend 1.5 mm at edge). Both sides.
import numpy as np
exec(open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\dent2_pts.py").read())
o = bpy.data.objects["Remix"]; assert o.mode == 'OBJECT'
me = o.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); co0 = co.copy()
nr = np.empty(n * 3); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)
L = np.array(DENT2); L = L[np.argsort(L[:, 1])]
zl = lambda yy: np.interp(yy, L[:, 1], L[:, 2]) - 1.5
H = 0.5; Y = np.arange(Y0 - 6, Y1 + 6 + 1e-6, H); Z = np.arange(30.0, TOPZ + 6 + 1e-6, H)
YY, ZZ = np.meshgrid(Y, Z, indexing="ij")
WB = np.zeros(n)  # seam-band weight for final Laplacian
for sx in (-1, 1):
    sel = np.nonzero((sx * co[:, 0] > 22) & (sx * nr[:, 0] > 0.3) & (co[:, 1] > Y[0] - 1) & (co[:, 1] < Y[-1] + 1) & (co[:, 2] > Z[0] - 1) & (co[:, 2] < Z[-1] + 1))[0]
    ax = sx * co[sel, 0]; iy = np.round((co[sel, 1] - Y[0]) / H).astype(int); iz = np.round((co[sel, 2] - Z[0]) / H).astype(int)
    ok = (iy >= 0) & (iy < len(Y)) & (iz >= 0) & (iz < len(Z))
    S = np.zeros(YY.shape); C = np.zeros(YY.shape)
    np.add.at(S, (iy[ok], iz[ok]), ax[ok]); np.add.at(C, (iy[ok], iz[ok]), 1)
    X = np.where(C > 0, S / np.maximum(C, 1), np.nan)
    # fill empty bins by neighbour averaging
    for _ in range(10):
        m = np.isnan(X)
        if not m.any(): break
        P = np.pad(X, 1, constant_values=np.nan); nb = np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]])
        X[m] = np.nanmean(nb, 0)[m]
    print("  nan bins", np.isnan(X).sum(), "at z", np.unique(ZZ[np.isnan(X)])[:8], "y", np.unique(YY[np.isnan(X)])[:8])
    U = (YY > Y0) & (YY < Y1) & (ZZ > zl(YY)) & (ZZ < TOPZ)  # unknowns
    idx = -np.ones(YY.shape, int); idx[U] = np.arange(U.sum())
    # biharmonic: discrete Laplacian applied twice; equations at unknown cells
    def lap_rows(i, j):
        return [((i, j), -4.0), ((i + 1, j), 1.0), ((i - 1, j), 1.0), ((i, j + 1), 1.0), ((i, j - 1), 1.0)]
    N = U.sum(); A = np.zeros((N, N)); b = np.zeros(N)
    for (i, j) in zip(*np.nonzero(U)):
        r = idx[i, j]; acc = {}
        for (p, w1) in lap_rows(i, j):
            for (q, w2) in lap_rows(*p):
                acc[q] = acc.get(q, 0) + w1 * w2
        for (q, w) in acc.items():
            if idx[q] >= 0: A[r, idx[q]] += w
            else: b[r] -= w * X[q]
    assert np.isfinite(b).all(), "nan in boundary"
    sol = np.linalg.solve(A, b); Xn = X.copy(); Xn[U] = sol
    D = np.nan_to_num(Xn - X)  # outward fill amount
    print("side", sx, "unknowns", N, "fill max", round(D.max(), 2), "min", round(D.min(), 2))
    # vertex -> solved surface directly (bin noise not copied); soft weight = blurred region mask
    Wg = U.astype(float); Xs = np.where(U, Xn, X)
    for _ in range(3):
        P = np.pad(Wg, 1, mode="edge"); Wg = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:] + 4 * Wg) / 8
    Wg = np.where(U, np.maximum(Wg, 0), Wg) * 1.0; Wg = np.clip((Wg - 0.0) / 0.5, 0, 1) * U + 0 * Wg
    # outside U keep 0, ramp inside over ~1.5 mm from edge
    gy = (co[sel, 1] - Y[0]) / H; gz = (co[sel, 2] - Z[0]) / H
    i0 = np.clip(np.floor(gy).astype(int), 0, len(Y) - 2); j0 = np.clip(np.floor(gz).astype(int), 0, len(Z) - 2); fy = gy - i0; fz = gz - j0
    bil = lambda G: G[i0, j0] * (1 - fy) * (1 - fz) + G[i0 + 1, j0] * fy * (1 - fz) + G[i0, j0 + 1] * (1 - fy) * fz + G[i0 + 1, j0 + 1] * fy * fz
    w = bil(Wg); w = w * w * (3 - 2 * w); tx = bil(Xn)
    co[sel, 0] = sx * (ax + w * (tx - ax))
    # seam band: grid distance to region edge (dilate/erode steps of H), weight 1 at edge -> 0 at SEAM mm
    def sh(M, a, b): P = np.pad(M, 1, constant_values=False); return P[1 + a:P.shape[0] - 1 + a, 1 + b:P.shape[1] - 1 + b]
    E = U & ~(sh(U, 1, 0) & sh(U, -1, 0) & sh(U, 0, 1) & sh(U, 0, -1)); dg = np.where(E, 0.0, 99.0); F = E.copy()
    for k in range(1, int(SEAM / H) + 1):
        F = F | sh(F, 1, 0) | sh(F, -1, 0) | sh(F, 0, 1) | sh(F, 0, -1); dg[F & (dg > 98)] = k * H
    wb = np.clip(1 - dg / SEAM, 0, 1); wb = wb * wb * (3 - 2 * wb)
    WB[sel] = np.maximum(WB[sel], wb[np.clip(np.round(gy).astype(int), 0, len(Y) - 1), np.clip(np.round(gz).astype(int), 0, len(Z) - 1)])
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
act = np.nonzero(WB > 0)[0]; e2 = ed[(WB[ed[:, 0]] > 0) | (WB[ed[:, 1]] > 0)]; deg = np.bincount(e2.ravel(), minlength=n).astype(float)
for _ in range(LAP):
    s_ = np.zeros_like(co); np.add.at(s_, e2[:, 0], co[e2[:, 1]]); np.add.at(s_, e2[:, 1], co[e2[:, 0]])
    co[act] += (0.5 * WB[act])[:, None] * (s_[act] / np.maximum(deg[act], 1)[:, None] - co[act])
print("seam band verts", len(act))
assert np.isfinite(co).all()
me.vertices.foreach_set("co", co.ravel()); me.update()
mv = np.linalg.norm(co - co0, axis=1); print("moved", (mv > 0.02).sum(), "max", round(mv.max(), 2), "at", co[mv.argmax()].round(1))
