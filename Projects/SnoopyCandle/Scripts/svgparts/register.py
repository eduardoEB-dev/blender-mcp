# Fit gimp-mcp SVG outlines (SnoopyHeadSVGs) onto RemixHead: rebuild their arc-length charts from cast.py grids, detect
# the relief outline with their feat.py, rigid-ICP the SVG polygon onto it, map SVG points back to 3D -> outlines.json.
import numpy as np, re, json, sys, os
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.interpolate import griddata
SRC = r"D:\gimp-mcp\Projects\SVG\Scripts\SnoopyHead"; SVG = r"D:\gimp-mcp\Projects\SVG\SnoopyHeadSVGs"
sys.path.insert(0, SRC)
from feat import feature_mask
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))

def chart(P, right, up):
    ci, cj = P.shape[0] // 2, P.shape[1] // 2
    dc = np.linalg.norm(np.diff(P, axis=1), axis=-1); dr = np.linalg.norm(np.diff(P, axis=0), axis=-1)
    X = np.concatenate([np.zeros((P.shape[0], 1)), np.cumsum(dc, 1)], 1); X -= X[:, [cj]]
    Y = np.concatenate([np.zeros((1, P.shape[1])), np.cumsum(dr, 0)], 0); Y -= Y[[ci], :]
    if (P[ci, -1] - P[ci, 0]) @ right < 0: X = -X
    if (P[-1, cj] - P[0, cj]) @ up < 0: Y = -Y
    return X, Y

def contours(M):
    cs = plt.contour(nd.gaussian_filter(M.astype(float), 1.5), [0.5]); plt.close("all")
    return [p for p in cs.allsegs[0] if len(p) > 20]

def to_mm(seg, X, Y):
    rc = np.c_[seg[:, 1], seg[:, 0]].T
    return np.c_[nd.map_coordinates(X, rc, order=1), -nd.map_coordinates(Y, rc, order=1)]

def svg_polys(fn):
    d = re.search(r' d="([^"]+)"', open(os.path.join(SVG, fn)).read()).group(1)
    return [np.array([[float(a) for a in q.split(",")] for q in re.findall(r"-?[\d.]+,-?[\d.]+", s)]) for s in d.split("Z") if s.strip()]

def resample(p, step):
    q = np.vstack([p, p[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    t = np.arange(0, L[-1], step); return np.c_[np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])]

def icp(A, B, it=60):
    """rigid fit of point set A onto curve points B; returns R, t, rms"""
    R = np.eye(2); t = B.mean(0) - A.mean(0); kd = cKDTree(B)
    for _ in range(it):
        Q = A @ R.T + t; dd, ii = kd.query(Q); Bm = B[ii]
        ca, cb = A.mean(0), Bm.mean(0); H = (A - ca).T @ (Bm - cb); U, S, Vt = np.linalg.svd(H)
        R = Vt.T @ U.T
        if np.linalg.det(R) < 0: Vt[1] *= -1; R = Vt.T @ U.T
        t = cb - ca @ R.T
    dd, _ = kd.query(A @ R.T + t); return R, t, np.sqrt((dd ** 2).mean()), dd.max()

out = {}
for nm, fn, svgf in (("EyeL", "z_eL.npz", "Eye_L.svg"), ("EyeR", "z_eR.npz", "Eye_R.svg"), ("Smile", "cyl.npz", "Smile.svg")):
    f = np.load(os.path.join(HERE, fn)); P, N = f["P"], f["N"]
    if nm.startswith("Eye"):
        d = f["d"]; up = np.array([0, 0, 1.]); right = np.cross(d, up); right /= np.linalg.norm(right); up = np.cross(right, d); px = 0.05
        c = np.array(N.shape[:2]) // 2
        M, _ = feature_mask(N, px, Pz=P[..., 2], thr=5, sel=lambda m: m[c[0]-40:c[0]+40, c[1]-40:c[1]+40].any())
    else:
        right, up, px = np.array([-1., 0, 0]), np.array([0, 1., 0]), 0.1
        M, _ = feature_mask(N, px, thr=5)
        lab, nl = nd.label(M); ext = [np.ptp(np.nonzero(lab == i)[1]) for i in range(1, nl + 1)]; M = lab == 1 + int(np.argmax(ext))
    X, Y = chart(np.nan_to_num(P), right, up)
    mine = [nd.gaussian_filter1d(to_mm(s, X, Y), 3, axis=0, mode="wrap") for s in contours(M)]
    sv = svg_polys(svgf)
    A = np.vstack([resample(p, 0.1) for p in sv]); B = np.vstack([resample(p, 0.05) for p in mine])
    R, t, rms, mx = icp(A, B)
    print(f"{nm}: svg polys {len(sv)} mine {len(mine)}  icp rms {rms:.3f} max {mx:.3f}  rot {np.degrees(np.arctan2(R[1,0],R[0,0])):.2f} deg")
    # SVG (registered) chart coords -> 3D: interpolate P over (X, Y) samples near outline
    rings = []
    for p in sv:
        q = resample(p, 0.2) @ R.T + t; q2 = np.c_[q[:, 0], -q[:, 1]]          # back to chart (X, Y up)
        ok = np.isfinite(P[..., 0])
        lo, hi = q2.min(0) - 2, q2.max(0) + 2
        sel = ok & (X > lo[0]) & (X < hi[0]) & (Y > lo[1]) & (Y < hi[1])
        pts = np.c_[X[sel], Y[sel]]
        P3 = np.stack([griddata(pts, P[..., k][sel], q2, method="linear") for k in range(3)], 1)
        N3 = np.stack([griddata(pts, N[..., k][sel], q2, method="linear") for k in range(3)], 1)
        assert np.isfinite(P3).all(), nm + " outline off grid"
        if nm.startswith("Eye"): D3 = np.tile(-f["d"], (len(q2), 1))
        else: D3 = np.c_[P3[:, 0], np.zeros(len(P3)), P3[:, 2] - float(f["zc"])]; D3 /= np.linalg.norm(D3, axis=1, keepdims=True)
        rings.append(dict(p=P3.tolist(), dir=D3.tolist(), uv=q2.tolist()))
    out[nm] = rings
    plt.figure(figsize=(8, 8)); [plt.plot(*m.T, "r-", lw=.6) for m in mine]
    [plt.plot(*(p @ R.T + t).T, "b-", lw=.6) for p in sv]; plt.axis("equal"); plt.gca().invert_yaxis(); plt.title(nm + " red=relief blue=svg")
    plt.savefig(os.path.join(HERE, f"fit_{nm}.png"), dpi=80); plt.close("all")
json.dump(out, open(os.path.join(HERE, "outlines.json"), "w"))
print("saved")
