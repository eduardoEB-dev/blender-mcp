# Fill rear cleft under tail on Remix underside: height field z(x,y) of LOWEST surface, grid H. Target per y row = lower
# convex hull over |x|<=RX (bridges buttock lobes), mixed K, blurred BLUR passes; faded in from Y0 (split forward kept),
# out at Y1 (tail root), and at |x| -> RX (XF/YF ramps). Verts set onto target (soft edge) + Laplacian seam SEAM.
# (biharmonic fill tried first: only re-interpolates the groove, its ends sit in the cleft.) Rerun-safe from hidden Remix_prebutt.
# Globals: H, RX, Y0, Y1, YF, XF, K, BLUR, SEAM, LAP
import bpy, numpy as np
ob = bpy.data.objects["Remix"]; assert ob.mode == 'OBJECT'; bk = bpy.data.objects.get("Remix_prebutt")
if bk is None:
    bk = bpy.data.objects.new("Remix_prebutt", ob.data.copy()); bpy.context.scene.collection.objects.link(bk)
    bk.matrix_world = ob.matrix_world.copy(); bk.hide_set(True); bk.hide_render = True
me = ob.data; n = len(me.vertices); co = np.empty(n * 3); bk.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
me.vertices.foreach_set("co", co.ravel()); me.update(); co0 = co.copy()
nr = np.empty(n * 3); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)
def sh(M, a, b): P = np.pad(M, 1, constant_values=False); return P[1 + a:P.shape[0] - 1 + a, 1 + b:P.shape[1] - 1 + b]
Xg = np.arange(-RX - 5, RX + 5 + 1e-6, H); Yg = np.arange(Y0 - 5, Y1 + 5 + 1e-6, H)
XX, YY = np.meshgrid(Xg, Yg, indexing="ij")
sel = np.nonzero((co[:, 0] > Xg[0] - 1) & (co[:, 0] < Xg[-1] + 1) & (co[:, 1] > Yg[0] - 1) & (co[:, 1] < Yg[-1] + 1) & (co[:, 2] < 25) & (nr[:, 2] < -0.2))[0]
hz = co[sel, 2]; ix = np.round((co[sel, 0] - Xg[0]) / H).astype(int); iy = np.round((co[sel, 1] - Yg[0]) / H).astype(int)
ok = (ix >= 0) & (ix < len(Xg)) & (iy >= 0) & (iy < len(Yg))
MN = np.full(XX.shape, np.inf); np.minimum.at(MN, (ix[ok], iy[ok]), hz[ok])
keep = ok & (hz < MN[np.clip(ix, 0, len(Xg) - 1), np.clip(iy, 0, len(Yg) - 1)] + 1.5)  # lowest surface only (not tail top etc.)
sel, hz, ix, iy = sel[keep], hz[keep], ix[keep], iy[keep]
S_ = np.zeros(XX.shape); C = np.zeros(XX.shape); np.add.at(S_, (ix, iy), hz); np.add.at(C, (ix, iy), 1)
Z = np.where(C > 0, S_ / np.maximum(C, 1), np.nan)
for _ in range(300):
    mk = np.isnan(Z)
    if not mk.any(): break
    P = np.pad(Z, 1, constant_values=np.nan); Z[mk] = np.nanmean(np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]]), 0)[mk]
def hull_row(x, z):  # lower convex envelope of z(x)
    st = []
    for k in range(len(x)):
        while len(st) >= 2 and (z[st[-1]] - z[st[-2]]) * (x[k] - x[st[-2]]) >= (z[k] - z[st[-2]]) * (x[st[-1]] - x[st[-2]]): st.pop()
        st.append(k)
    return np.interp(x, x[st], z[st])
xm = np.abs(Xg) <= RX; Hl = Z.copy()
for j in range(len(Yg)): Hl[xm, j] = hull_row(Xg[xm], Z[xm, j])
T = Z + K * (Hl - Z)
for _ in range(int(BLUR)):  # ~gaussian blur of target (rounds hull corners)
    P = np.pad(T, 1, mode="edge"); T = (P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:] + 4 * T) / 8
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
Wt = ss(Y0, Y0 + YF, YY) * ss(Y1, Y1 - YF, YY) * ss(RX, RX - XF, np.abs(XX)); U = Wt > 0
Zn = Z + Wt * (T - Z); D = Zn - Z
print("fill (down=-) min", round(D.min(), 2), "max", round(D.max(), 2), "centre col", [(y, round(Z[np.argmin(np.abs(Xg)), np.argmin(np.abs(Yg - y))], 2), round(Zn[np.argmin(np.abs(Xg)), np.argmin(np.abs(Yg - y))], 2)) for y in (10, 14, 18, 22, 26, 30, 33)])
gx = (co[sel, 0] - Xg[0]) / H; gy = (co[sel, 1] - Yg[0]) / H
i0 = np.clip(np.floor(gx).astype(int), 0, len(Xg) - 2); j0 = np.clip(np.floor(gy).astype(int), 0, len(Yg) - 2); fx = gx - i0; fy = gy - j0
bil = lambda G: G[i0, j0] * (1 - fx) * (1 - fy) + G[i0 + 1, j0] * fx * (1 - fy) + G[i0, j0 + 1] * (1 - fx) * fy + G[i0 + 1, j0 + 1] * fx * fy
co[sel, 2] = hz + np.clip(bil(Wt), 0, 1) * (bil(T) - hz)  # own height -> smooth target (no bin noise)
E = U & ~(sh(U, 1, 0) & sh(U, -1, 0) & sh(U, 0, 1) & sh(U, 0, -1)); dg = np.where(E, 0.0, 99.0); F = E.copy()
for kk in range(1, int(SEAM / H) + 1):
    F = F | sh(F, 1, 0) | sh(F, -1, 0) | sh(F, 0, 1) | sh(F, 0, -1); dg[F & (dg > 98)] = kk * H
wb = np.clip(1 - dg / SEAM, 0, 1); wb = wb * wb * (3 - 2 * wb); WB = np.zeros(n)
WB[sel] = wb[np.clip(np.round(gx).astype(int), 0, len(Xg) - 1), np.clip(np.round(gy).astype(int), 0, len(Yg) - 1)]
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
act = np.nonzero(WB > 0)[0]; e2 = ed[(WB[ed[:, 0]] > 0) | (WB[ed[:, 1]] > 0)]; deg = np.bincount(e2.ravel(), minlength=n).astype(float)
for _ in range(LAP):
    s_ = np.zeros_like(co); np.add.at(s_, e2[:, 0], co[e2[:, 1]]); np.add.at(s_, e2[:, 1], co[e2[:, 0]])
    co[act] += (0.5 * WB[act])[:, None] * (s_[act] / np.maximum(deg[act], 1)[:, None] - co[act])
assert np.isfinite(co).all(); me.vertices.foreach_set("co", co.ravel()); me.update()
mv = np.linalg.norm(co - co0, axis=1); print("moved", (mv > 0.02).sum(), "max", round(mv.max(), 2), "at", co[mv.argmax()].round(1), "min z", round(co[:, 2].min(), 3))
