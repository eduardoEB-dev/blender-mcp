"""Flat letter tops (user rule 2026-12-11: letters always flat). Each raised letter / snowflake of the ribbon: top verts -> one plane = its highest top, snapped up to the layer grid (0.2 + 0.16 k).
Big curved gold parts (border, rims, swoosh) stay. Work/s55_Ribbon_{Cream,Gold}.npz -> s55_Ribbon_{Cream,Gold}F.npz. python -I Scripts/s55_flat_letters.py"""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; L0, LH = .2, .16
back = np.vstack([np.load(W + f"s55_Ribbon_{p}.npz")["V"] for p in ("Red", "Cream", "Gold")])[:, 1].max()
for p in ("Cream", "Gold"):
    q = dict(np.load(W + f"s55_Ribbon_{p}.npz")); V = q["V"].astype("f8"); T = q["T"].astype("i8"); n = len(V); e = np.r_[T[:, [0, 1]], T[:, [1, 2]]]
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)
    a = V[T]; nn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); nz = -nn[:, 1] / (np.linalg.norm(nn, axis=1) + 1e-12); z = back - V[:, 1]; fl = lab[T[:, 0]]
    for c in range(lab.max() + 1):
        vm = lab == c; tv = np.unique(T[(fl == c) & (nz > .995)])
        if np.ptp(V[vm, 0]) > 20 or z[vm].min() < 5: print(p, c, "skip (border / rim / swoosh)"); continue
        zt = L0 + np.ceil((z[tv].max() - L0) / LH - 1e-3) * LH; vi = np.where(vm)[0]; zb = z[vi].min(); X = lambda P: np.c_[np.ones(len(P)), P[:, 0], P[:, 2], P[:, 0] ** 2, P[:, 0] * P[:, 2], P[:, 2] ** 2]; cf = np.linalg.lstsq(X(V[tv]), z[tv], rcond=None)[0]; zl = X(V[vi]) @ cf
        res = np.abs(X(V[tv]) @ cf - z[tv]).max(); V[vi, 1] = back - np.minimum(zt, zb + (z[vi] - zb) * (zt - zb) / (zl - zb)); V[tv, 1] = back - zt; print(p, c, f"top {z[tv].min():.2f}..{z[tv].max():.2f} -> {zt:.2f}, fit res {res:.3f}")   # stretch per column: bottom stays, smooth top (quadratic fit) -> zt, walls scale; plateau snapped exactly
    _, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); inv = inv.ravel(); first = np.full(inv.max() + 1, -1); first[inv[::-1]] = np.arange(n)[::-1]; T = first[inv][T]   # weld collapsed step risers
    M = q["M"]; k = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); T, M = T[k], M[k]; k = np.sort(np.unique(np.sort(T, 1), axis=0, return_index=True)[1]); T, M = T[k], M[k]   # drop collapsed + doubled faces
    used = np.unique(T); remap = np.full(n, -1); remap[used] = np.arange(len(used)); V = V[used]; T = remap[T]; q["T"] = T.astype("i4"); q["M"] = M
    a = V[T]; nn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); print(p, "near-zero faces", (np.linalg.norm(nn, axis=1) < 1e-8).sum(), "of", len(T))
    q["V"] = V.astype("f4"); np.savez_compressed(W + f"s55_Ribbon_{p}F.npz", **q)
