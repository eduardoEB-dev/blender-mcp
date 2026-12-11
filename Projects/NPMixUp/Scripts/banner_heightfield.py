"""Clean banner surfaces (source frame, h = -y) -> Work/banner_hf.npz, for build_banner_hf.py.
Hred : red banner surface, continuous under all features (features + RED_GAP flare replaced by surrounding red), facet-free.
Hfeat: feature tops (cream/yellow), core only (CORE mm in from edge: drops the faceted rounded flank), nearest-filled everywhere.
Walls come later from the smooth colour prisms (part = Hfeat solid ∩ prism), so text = flat-sided clean rebuild.
Smoothing = class-constrained bilateral (removes facets, keeps steps)."""
import pickle, numpy as np, shapely
from scipy import ndimage as nd
W = r"G:\Blender\blender-mcp\Projects\NPMixUp\Work"
st0, X0, Z0, NZ = 0.2, 74.0, 7.0, 755
G = 0.2
RED_GAP, CORE = 0.5, 0.4
ITER, RAD, SS, SR = 3, 4, 0.45, 0.10   # bilateral: passes, radius px, spatial sigma mm, range sigma mm
H0 = -np.flipud(np.load(W + r"\depth_full.npy"))
bad = ~np.isfinite(H0)
if bad.any():
    idx = nd.distance_transform_edt(bad, return_distances=False, return_indices=True); H0 = H0[tuple(idx)]
C = {k: shapely.from_wkb(v) for k, v in pickle.load(open(W + r"\banner_classes.pkl", "rb")).items()}
x0, z0, x1, z1 = C["outline"].bounds; x0 -= 1; z0 -= 1; x1 += 1; z1 += 1
xs = np.arange(x0, x1 + G / 2, G); zs = np.arange(z0, z1 + G / 2, G)
XX, ZZ = np.meshgrid(xs, zs)                                   # [iz, ix], z ascending
H = nd.map_coordinates(H0, [NZ - 1 - (ZZ - Z0) / st0, (XX - X0) / st0], order=1, mode="nearest").astype(np.float64)
inside = shapely.contains_xy(C["outline"], XX, ZZ)
cls = np.zeros(H.shape, np.int8)
cls[shapely.contains_xy(C["cream"], XX, ZZ)] = 1
cls[shapely.contains_xy(C["yellow"], XX, ZZ)] = 2
feat = cls > 0
def nearest(valid, A):
    idx = nd.distance_transform_edt(~valid, return_distances=False, return_indices=True); return A[tuple(idx)]
def bilateral(H, valid):
    out = H.copy()
    for _ in range(ITER):
        num = np.zeros_like(H); den = np.zeros_like(H)
        P = np.pad(out, RAD, mode="edge"); V = np.pad(valid, RAD, mode="constant")
        for dy in range(-RAD, RAD + 1):
            for dx in range(-RAD, RAD + 1):
                ws = np.exp(-((dy * G) ** 2 + (dx * G) ** 2) / (2 * SS ** 2))
                sl = (slice(RAD + dy, RAD + dy + H.shape[0]), slice(RAD + dx, RAD + dx + H.shape[1]))
                n = P[sl]; w = ws * np.exp(-((n - out) ** 2) / (2 * SR ** 2)) * V[sl]
                num += w * n; den += w
        out = np.where(den > 0, num / np.maximum(den, 1e-12), out)
    return out
# red: valid = red pixels inside outline, away from features
redv = (cls == 0) & inside & (nd.distance_transform_edt(~feat) * G > RED_GAP)
Hred = nearest(redv, bilateral(nearest(redv, H), redv))
# features: core pixels only
core = feat & (nd.distance_transform_edt(feat) * G > CORE)
Hb = bilateral(nearest(core, H), core)
FS = 0.6 / G                                                   # smooth continuation of core tops out to the walls (no terraces/pits)
num = nd.gaussian_filter(np.where(core, Hb, 0.0), FS); den = nd.gaussian_filter(core.astype(float), FS)
Hfeat = num / np.maximum(den, 1e-9)                             # one smooth field everywhere (core edge = no step/pit)
Hfeat = np.where(den > 1e-4, Hfeat, nearest(core, Hb))
# stars: keep the source surface (clean designed facets), just de-noised
stars = shapely.contains_xy(C["stars"], XX, ZZ)
score = stars & (nd.distance_transform_edt(stars) * G > 0.3)     # drop steep aliased flank, keep facets/ridges
Hst = bilateral(nearest(score, H), score)
n2 = nd.gaussian_filter(np.where(score, Hst, 0.0), 0.3 / G); d2 = nd.gaussian_filter(score.astype(float), 0.3 / G)
Hst = np.where(score, Hst, n2 / np.maximum(d2, 1e-9)); Hst = np.where(score | (d2 > 1e-4), Hst, nearest(score, Hst))
Hfeat = np.where(nd.binary_dilation(stars, iterations=2), Hst, Hfeat)
# ribbon only: everything except text/stars (red + top streak rims + bottom border relief), text filled from surrounding ribbon
text = shapely.contains_xy(C["text"], XX, ZZ)
ribv = inside & ~text & (nd.distance_transform_edt(~text) * G > RED_GAP)
def membrane(valid, A):
    """Laplace fill: unknowns (~valid) get the smoothest surface matching valid values at their border (no seams)."""
    import scipy.sparse as sp, scipy.sparse.linalg as spl
    ny, nx = A.shape; idx = -np.ones(A.shape, np.int64); unk = ~valid; idx[unk] = np.arange(unk.sum())
    rows, cols, vals = [], [], []; b = np.zeros(unk.sum())
    iy, ix = np.nonzero(unk); k = idx[iy, ix]; deg = np.zeros(len(k))
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        jy, jx = iy + dy, ix + dx; ok = (jy >= 0) & (jy < ny) & (jx >= 0) & (jx < nx)
        deg += ok
        jyo, jxo, ko = jy[ok], jx[ok], k[ok]
        u = unk[jyo, jxo]
        rows += list(ko[u]); cols += list(idx[jyo[u], jxo[u]]); vals += [-1.0] * int(u.sum())
        np.add.at(b, ko[~u], A[jyo[~u], jxo[~u]])
    rows += list(k); cols += list(k); vals += list(deg)
    M = sp.csr_matrix((vals, (rows, cols)), shape=(len(k), len(k)))
    out = A.copy(); out[unk] = spl.spsolve(M, b); return out
_l, _n = nd.label(ribv); _s = nd.sum(ribv, _l, range(1, _n + 1))
ribv &= np.isin(_l, [k + 1 for k in range(_n) if _s[k] * G * G >= 3.0])   # tiny source patches (letter counters) -> filled, no dimples
Hrib = membrane(ribv, bilateral(nearest(ribv, H), ribv))
# bottom rim under the big star (bridged edge): transplant rim profile measured just left of the star (x 132-145)
rib = shapely.contains_xy(C["ribbon"], XX, ZZ)
D0 = int(round(3.4 / G))
def bottom(ix):
    r = np.nonzero(rib[:, ix] & (zs > 37.5))[0]; return r.min() if len(r) else None
prof = []
for ix in np.nonzero((xs >= 132) & (xs <= 145))[0]:
    b = bottom(ix)
    if b is not None: prof.append(Hrib[b:b + D0 + 1, ix] - Hrib[b + D0, ix])
P = np.median(np.array(prof), 0)
for ix in np.nonzero((xs > 145) & (xs < 178))[0]:
    b = bottom(ix)
    if b is None: continue
    w = np.clip(min(xs[ix] - 145, 178 - xs[ix]) / 2.0, 0, 1)        # blend in/out over 2 mm
    Hrib[b:b + D0 + 1, ix] = (1 - w) * Hrib[b:b + D0 + 1, ix] + w * (Hrib[b + D0, ix] + P)
print("rim profile mm", np.round(P[::3], 2))
np.savez_compressed(W + r"\banner_hf.npz", Hred=Hred.astype(np.float32), Hfeat=Hfeat.astype(np.float32), Hrib=Hrib.astype(np.float32), x0=x0, z0=z0, g=G)
print("grid", H.shape, "| red change p50/p99", *np.round(np.percentile(np.abs(Hred - H)[redv], [50, 99]), 3),
      "| feat change p50/p99", *np.round(np.percentile(np.abs(Hfeat - H)[core], [50, 99]), 3), "| core px", core.sum(), "feat px", feat.sum())
