"""Girl elf without Tripo's sticker ledge, step 1 (system Python, project folder). Source = the elf WITH ledge, HOME coordinates: Work/tripo_color_in.npz + tripo_labels.npz + tripo_color_front.npz (never written here).
Trim outline = colour edge, smoothed; low coloured edges lifted to TGT mm above the elf's back (2 mm are sunk in the backing), fading out inward (screened Poisson, length FADE mm = no creases), top edge rounded RND.
-> Work/girl_noledge.npz (V moved verts home mm, lab front label map) + Work/girl_noledge_trim.json (prism)."""
import numpy as np, json, shapely, contourpy, scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from PIL import Image
from scipy import ndimage as nd
from shapely.geometry import Polygon
TGT, FADE, RND, INSET, SM = 3.3, 2.2, .5, .08, 5.0
W = "Work/"; f = np.load(W + "tripo_color_front.npz"); I, Z = f["I"], f["Z"]; px, x0, z1 = float(f["px"]), float(f["x0"]), float(f["z1"]); L = np.load(W + "tripo_labels.npz")["L"]; V = np.load(W + "tripo_color_in.npz")["V"]
PAD = 60; I = np.pad(I, PAD, constant_values=-1); Z = np.pad(Z, PAD, constant_values=1e9); x0 -= PAD * px; z1 += PAD * px
M = np.where(I >= 0, L[np.maximum(I, 0)], 0); ok = M > 0; sil = nd.binary_fill_holes(nd.binary_closing(I >= 0, iterations=3))
ix = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); M = np.where(sil, M[tuple(ix)], 0); dep = np.where(sil, -69 - Z[tuple(ix)], 0); dep = nd.median_filter(dep, 5)
disk = lambda r: np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + .3
def largest(m): l, n = nd.label(m); return l == 1 + np.argmax(nd.sum(m, l, range(1, n + 1)))
col = nd.binary_fill_holes(largest(nd.binary_opening(sil & (M != 8), disk(5))))
ix = nd.distance_transform_edt(~sil, return_distances=False, return_indices=True); R = np.where(sil, col, col[tuple(ix)])          # no ledge there -> outline left alone (prism runs past it)
sd = nd.gaussian_filter((nd.distance_transform_edt(R) - nd.distance_transform_edt(~R)), SM) * px - INSET
polys = [Polygon(np.c_[x0 + (l[:, 0] + .5) * px, z1 - (l[:, 1] + .5) * px]) for l in contourpy.contour_generator(z=sd).lines(0.0) if len(l) > 20]; g = Polygon()
for p in sorted(polys, key=lambda p: -p.area): g = g.symmetric_difference(p.buffer(0))
g = max(getattr(g, "geoms", [g]), key=lambda p: p.area); g = Polygon(g.exterior).simplify(.006)
new = sil & (sd > 0); di = nd.distance_transform_edt(new) * px
band = new & (di > .1) & (di < .3); need = np.where(band, np.clip(TGT - dep, 0, None), 0); mx = nd.maximum_filter(need, 9); need = np.where(band, mx, 0)
ix = nd.distance_transform_edt(~band, return_distances=False, return_indices=True); s = 1.2 / px; nb = nd.gaussian_filter(need, s) / (nd.gaussian_filter(band.astype(float), s) + 1e-9); nb = np.where(band, nb, 0)[tuple(ix)]
K = 4; h = px * K; nc = nb[K // 2::K, K // 2::K]; inn = (new & (di >= .2))[K // 2::K, K // 2::K]; idx = np.full(inn.shape, -1); idx[inn] = np.arange(inn.sum()); y_, x_ = np.nonzero(inn); k2 = (FADE / h) ** 2; rhs = np.zeros(len(y_)); ro, co = [], []
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): j = idx[y_ + dy, x_ + dx]; m = j >= 0; ro.append(np.arange(len(y_))[m]); co.append(j[m]); rhs += np.where(m, 0, k2 * nc[y_ + dy, x_ + dx])
ro, co = np.concatenate(ro), np.concatenate(co); n_ = len(y_); lc = nc.copy(); lc[inn] = spsolve(sp.csc_matrix((np.full(len(ro), -k2), (ro, co)), (n_, n_)) + sp.identity(n_, format="csc") * (1 + 4 * k2), rhs)
yy, xx = np.mgrid[:new.shape[0], :new.shape[1]]; lift = nd.map_coordinates(nd.gaussian_filter(lc, .7), [(yy - K // 2) / K, (xx - K // 2) / K], order=1, mode="nearest"); rn = RND * np.clip(nb / .8, 0, 1); q = np.clip(1 - di / RND, 0, 1); lift -= rn * (1 - np.sqrt(1 - q * q)); d2 = dep + lift
for a, b in ((0, .3), (.8, 1.3), (1.3, 9)):
    z = new & (nb > a) & (nb <= b); print(f"need {a}-{b}: share of edge {((band & z).sum() / band.sum()):.2f}", *[f"{r}:{np.median(dep[k]):.2f}>{np.median(d2[k]):.2f}" for r in (.1, .3, .6, 1, 1.5, 2, 3, 4, 5) if (k := z & (abs(di - r) < .05)).any()])
e = new & (di > .25) & (di < .4); print("proud of backing 0.3 mm in, pct 0/1/5/50: before", np.percentile(dep[e] - 2, [0, 1, 5, 50]).round(2), "after", np.percentile(d2[e] - 2, [0, 1, 5, 50]).round(2)); print("lift max", lift.max().round(2), "area", round(g.area), "of", round(sil.sum() * px * px), "bounds", [round(v, 2) for v in g.bounds])
c = np.array([(z1 - V[:, 2]) / px - .5, (V[:, 0] - x0) / px - .5]); lf = nd.map_coordinates(np.where(new, lift, lift[tuple(nd.distance_transform_edt(~new, return_distances=False, return_indices=True))]), c, order=1, mode="nearest")
dv = -69 - V[:, 1]; r = np.clip(dv / .6, 0, 1); V = V.copy(); V[:, 1] -= lf * r * r * (3 - 2 * r)
lab = np.where(new & (M != 8) & (di > .1), M, 0); ix = nd.distance_transform_edt(lab == 0, return_distances=False, return_indices=True); lab = lab[tuple(ix)].astype("i1")
np.savez(W + "girl_noledge.npz", V=V, lab=lab, px=px, x0=x0, z1=z1)
p = shapely.segmentize(g, .3); json.dump({"tris": [list(q.exterior.coords)[:3] for q in shapely.constrained_delaunay_triangles(p).geoms], "ring": list(p.exterior.coords)[:-1]}, open(W + "girl_noledge_trim.json", "w"))
def shade(d): gy, gx = np.gradient(nd.gaussian_filter(d, 1.5), px); n = np.sqrt(1 + gx * gx + gy * gy); return np.clip((1 - .5 * gx + .5 * gy) / n / 1.25, 0, 1) * 255
Image.fromarray(np.hstack([shade(np.where(sil, dep, 2)), shade(np.where(new, np.maximum(d2, 2), 2))]).astype("u1")).save("Renders/2026-12-10_cog/girl_ledge_shade.png")
