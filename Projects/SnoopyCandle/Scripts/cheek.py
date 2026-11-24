# Cheek dent fill on RemixHead (user patch cheek_pts.py, right cheek above mouth T-end; mirrored to left).
# Height field h(u,v) along patch normal NW over ellipse (centre EC, radii ER in u,v mm), grid H, dense biharmonic,
# verts set onto solved surface (soft edge) + Laplacian seam band SEAM. Region stops above mouth bead (v < VMAX).
# Rerun-safe from hidden RemixHead_precheek. Globals: PTS, H, EC, ER, VMAX, SEAM, LAP
import bpy, numpy as np
ob = bpy.data.objects["RemixHead"]; assert ob.mode == 'OBJECT'; bk = bpy.data.objects.get("RemixHead_precheek")
if bk is None:
    bk = bpy.data.objects.new("RemixHead_precheek", ob.data.copy()); bpy.context.scene.collection.objects.link(bk)
    bk.matrix_world = ob.matrix_world.copy(); bk.hide_set(True); bk.hide_render = True
mw = np.array(ob.matrix_world); R3, T3 = mw[:3, :3], mw[:3, 3]
me = ob.data; n = len(me.vertices); bk.data.vertices.foreach_get("co", (c0 := np.empty(n * 3))); c0 = c0.reshape(-1, 3)
co = c0 @ R3.T + T3; cw0 = co.copy(); me.vertices.foreach_set("co", c0.ravel()); me.update()
nr = np.empty(n * 3); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3) @ R3.T; nr /= np.linalg.norm(nr, axis=1)[:, None]
WB = np.zeros(n)
def sh(M, a, b): P = np.pad(M, 1, constant_values=False); return P[1 + a:P.shape[0] - 1 + a, 1 + b:P.shape[1] - 1 + b]
for sx in (1, -1):
    m = np.array([sx, 1, 1.0]); c = np.array(PTS).mean(0) * m; nw = np.array(NW) * m; nw /= np.linalg.norm(nw)
    u = np.cross(nw, [0, 0, 1.0]); u /= np.linalg.norm(u); v = np.cross(nw, u)
    Ug = np.arange(EC[0] - ER[0] - 4, EC[0] + ER[0] + 4 + 1e-6, H); Vg = np.arange(EC[1] - ER[1] - 4, EC[1] + ER[1] + 4 + 1e-6, H)
    UU, VV = np.meshgrid(Ug, Vg, indexing="ij")
    U = (((UU - EC[0]) / ER[0]) ** 2 + ((VV - EC[1]) / ER[1]) ** 2 < 1) & (VV < VMAX)
    d = co - c; du, dv, dh = d @ u, d @ v, d @ nw
    sel = np.nonzero((du > Ug[0] - 1) & (du < Ug[-1] + 1) & (dv > Vg[0] - 1) & (dv < Vg[-1] + 1) & (np.abs(dh) < 8) & (nr @ nw > 0.3))[0]
    hu, hv, hh = du[sel], dv[sel], dh[sel]; iu = np.round((hu - Ug[0]) / H).astype(int); iv = np.round((hv - Vg[0]) / H).astype(int)
    ok = (iu >= 0) & (iu < len(Ug)) & (iv >= 0) & (iv < len(Vg))
    S_ = np.zeros(UU.shape); C = np.zeros(UU.shape); np.add.at(S_, (iu[ok], iv[ok]), hh[ok]); np.add.at(C, (iu[ok], iv[ok]), 1)
    X = np.where(C > 0, S_ / np.maximum(C, 1), np.nan)
    for _ in range(300):
        mk = np.isnan(X)
        if not mk.any(): break
        P = np.pad(X, 1, constant_values=np.nan); X[mk] = np.nanmean(np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]]), 0)[mk]
    idx = -np.ones(UU.shape, int); idx[U] = np.arange(U.sum()); N = U.sum(); A = np.zeros((N, N)); b = np.zeros(N)
    lr = lambda i, j: [((i, j), -4.0), ((i + 1, j), 1.0), ((i - 1, j), 1.0), ((i, j + 1), 1.0), ((i, j - 1), 1.0)]
    for (i, j) in zip(*np.nonzero(U)):
        acc = {}
        for (p, w1) in lr(i, j):
            for (q, w2) in lr(*p): acc[q] = acc.get(q, 0) + w1 * w2
        for (q, w) in acc.items():
            if idx[q] >= 0: A[idx[i, j], idx[q]] += w
            else: b[idx[i, j]] -= w * X[q]
    Xn = X.copy(); Xn[U] = np.linalg.solve(A, b); D = Xn - X
    print("side", sx, "unknowns", N, "fill max", round(D[U].max(), 3), "min", round(D[U].min(), 3))
    gu = (hu - Ug[0]) / H; gv = (hv - Vg[0]) / H
    i0 = np.clip(np.floor(gu).astype(int), 0, len(Ug) - 2); j0 = np.clip(np.floor(gv).astype(int), 0, len(Vg) - 2); fu = gu - i0; fv = gv - j0
    bil = lambda G: G[i0, j0] * (1 - fu) * (1 - fv) + G[i0 + 1, j0] * fu * (1 - fv) + G[i0, j0 + 1] * (1 - fu) * fv + G[i0 + 1, j0 + 1] * fu * fv
    w = np.clip(bil(U.astype(float)), 0, 1); th = bil(Xn)
    co[sel] += (w * (th - hh))[:, None] * nw
    E = U & ~(sh(U, 1, 0) & sh(U, -1, 0) & sh(U, 0, 1) & sh(U, 0, -1)); dg = np.where(E, 0.0, 99.0); F = E.copy()
    for kk in range(1, int(SEAM / H) + 1):
        F = F | sh(F, 1, 0) | sh(F, -1, 0) | sh(F, 0, 1) | sh(F, 0, -1); dg[F & (dg > 98)] = kk * H
    wb = np.clip(1 - dg / SEAM, 0, 1); wb = wb * wb * (3 - 2 * wb)
    WB[sel] = np.maximum(WB[sel], wb[np.clip(np.round(gu).astype(int), 0, len(Ug) - 1), np.clip(np.round(gv).astype(int), 0, len(Vg) - 1)])
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
act = np.nonzero(WB > 0)[0]; e2 = ed[(WB[ed[:, 0]] > 0) | (WB[ed[:, 1]] > 0)]; deg = np.bincount(e2.ravel(), minlength=n).astype(float)
for _ in range(LAP):
    s_ = np.zeros_like(co); np.add.at(s_, e2[:, 0], co[e2[:, 1]]); np.add.at(s_, e2[:, 1], co[e2[:, 0]])
    co[act] += (0.5 * WB[act])[:, None] * (s_[act] / np.maximum(deg[act], 1)[:, None] - co[act])
assert np.isfinite(co).all(); me.vertices.foreach_set("co", ((co - T3) @ np.linalg.inv(R3).T).ravel()); me.update()
mv = np.linalg.norm(co - cw0, axis=1); print("moved", (mv > 0.02).sum(), "max", round(mv.max(), 3), "at", co[mv.argmax()].round(1))
