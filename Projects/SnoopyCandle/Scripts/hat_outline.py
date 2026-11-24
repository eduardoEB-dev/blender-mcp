# Hat plug outline (2026-11-15). Run in Seam Cut .venv (numpy/scipy/skimage).
#   python hat_outline.py <scene.npz> <hatfaces.npy> <hatseam.npy> <out_outline.npy> [ZF] [MARGIN]
# scene.npz: PlushDog_V/F/P (world tris + polygon idx), PlushEarR/L_V/F. hatfaces = PlushDog polygon idx on ref hat skin.
# Outline = seam polygon (xy) minus MARGIN disks round any head skin above ZF inside it (ear pockets ignored:
# they belong in the hat). Vertical prism from ZF up = hat plug; never grabs head skin.
import sys, numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage
from skimage import measure
from matplotlib.path import Path
a = sys.argv[1:]
ZF = float(a[4]) if len(a) > 4 else 173.0
MARGIN = float(a[5]) if len(a) > 5 else 0.6
RES = 0.1
EARGROW = int(a[6]) if len(a) > 6 else 30   # ear guide zone grow (px of RES); 5 left orphan earflap strip outside L guide
d = np.load(a[0]); hf = np.load(a[1]); L = np.load(a[2])
V, F, P = d['PlushDog_V'], d['PlushDog_F'], d['PlushDog_P']
hat = np.isin(P, hf); T = V[F]
def sample(V_, F_, step=0.3):   # dense surface pts (ear guide walls are long thin tris)
    out = []
    for t in V_[F_]:
        k = max(1, int(np.ceil(max(np.linalg.norm(t[1] - t[0]), np.linalg.norm(t[2] - t[1]), np.linalg.norm(t[0] - t[2])) / step)))
        i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing='ij'); m = i + j <= k
        u, v = i[m] / k, j[m] / k; out.append(t[0] + u[:, None] * (t[1] - t[0]) + v[:, None] * (t[2] - t[0]))
    return np.vstack(out)
E = np.vstack([sample(d[k + '_V'], d[k + '_F']) for k in ('PlushEarR', 'PlushEarL')])
# head skin samples: verts + centroid of head tris above ZF
ht = T[~hat]; pts = np.vstack([ht.reshape(-1, 3), ht.mean(1)])
pts = pts[pts[:, 2] > ZF]
de, _ = cKDTree(E).query(pts); pts = pts[de > 1.0]          # ear pocket walls -> stay in hat
pts = pts[~((pts[:, 0] > 270) & (np.abs(pts[:, 1]) < 13) & (pts[:, 2] < 177.2))]   # R-ear zone below 177 = head tongue (hat_plug RZONE)
lo = L[:, :2].min(0) - 3; hi = L[:, :2].max(0) + 3
nx, ny = np.ceil((hi - lo) / RES).astype(int) + 1
gx = lo[0] + np.arange(nx) * RES; gy = lo[1] + np.arange(ny) * RES
GX, GY = np.meshgrid(gx, gy, indexing='ij')
inside = Path(L[:, :2]).contains_points(np.c_[GX.ravel(), GY.ravel()]).reshape(nx, ny)
# + ear guide footprints (dilated EARGROW*RES) -> whole guide pocket inside plug, no head band over guides
for k, zt in (('PlushEarR', 181.0), ('PlushEarL', 177.3)):
    EV = d[k + '_V']; tp = EV[np.abs(EV[:, 2] - zt) < 0.02]
    g = np.zeros_like(inside); q = np.round((tp[:, :2] - lo) / RES).astype(int); g[q[:, 0], q[:, 1]] = True
    g = ndimage.binary_fill_holes(ndimage.binary_closing(g, iterations=15))
    inside |= ndimage.binary_dilation(g, iterations=EARGROW)
hitm = np.zeros_like(inside)
ij = np.round((pts[:, :2] - lo) / RES).astype(int)
ok = (ij >= 0).all(1) & (ij[:, 0] < nx) & (ij[:, 1] < ny); ij = ij[ok]
hitm[ij[:, 0], ij[:, 1]] = True
dist = ndimage.distance_transform_edt(~hitm) * RES
keep = inside & (dist > MARGIN)
lab, n = ndimage.label(keep); sizes = ndimage.sum(keep, lab, range(1, n + 1))
keep = lab == (1 + int(np.argmax(sizes)))
keep = ndimage.binary_opening(keep, iterations=3)          # kill hairline necks
keep = ndimage.binary_fill_holes(keep)
lab, n = ndimage.label(keep); sizes = ndimage.sum(keep, lab, range(1, n + 1)); keep = lab == (1 + int(np.argmax(sizes)))
cs = measure.find_contours(np.pad(keep, 1).astype(float), 0.5)
c = max(cs, key=len) - 1
xy = lo + c * RES
# resample ~0.4 mm, light smooth
seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
s = np.arange(0, seg[-1], 0.4); xy = np.c_[np.interp(s, seg, xy[:, 0]), np.interp(s, seg, xy[:, 1])]
for _ in range(3): xy = (np.roll(xy, 1, 0) + 2 * xy + np.roll(xy, -1, 0)) / 4
np.save(a[3], xy)
sd = cKDTree(L[:, :2]).query(xy)[0]
area_seam = inside.sum() * RES * RES; area = keep.sum() * RES * RES
print(f"ZF {ZF} margin {MARGIN}: head pts above ZF {len(pts)}, outline {len(xy)} pts, area {area:.0f} / seam {area_seam:.0f} mm2, "
      f"inset from seam: median {np.median(sd):.2f} max {sd.max():.2f}, >1mm on {np.mean(sd>1)*100:.0f}% of outline")
