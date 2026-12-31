"""Lossless reduce: every flat same-colour area (field, pocket floor, back) -> constrained triangulation of its outline only.
Curved parts + all outline vertices untouched, so the mesh stays closed. python -I flat_reduce.py <Obj> [...]
Work/print_<Obj>.npz -> overwritten with the reduced mesh (full one kept as print_<Obj>_full.npz)."""
import sys, os, numpy as np, shapely
from shapely.geometry import Polygon
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
W = r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Work"
def nonman(T, n):
    E = np.sort(T[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1); _, c = np.unique(E[:, 0].astype("i8") * n + E[:, 1], return_counts=True); return int((c != 2).sum())
for name in sys.argv[1:]:
    fp = os.path.join(W, f"print_{name}.npz"); full = os.path.join(W, f"print_{name}_full.npz")
    if not os.path.exists(full): os.replace(fp, full)
    q = np.load(full); V, T, M, names = q["V"], q["T"], q["M"], q["names"]; nV = len(V)
    a = V[T]; nr = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ln = np.linalg.norm(nr, axis=1); ny = nr[:, 1] / np.maximum(ln, 1e-15)
    yy = a[:, :, 1]; flat = (np.ptp(yy, 1) < 1e-6) & (np.abs(ny) > 0.999)
    key = np.where(flat, np.round(yy[:, 0], 5) * 10 + np.sign(ny) * 3 + M * 0.5, np.nan)
    keep = np.ones(len(T), bool); new = []; ok_n = skip_n = 0
    for kv in np.unique(key[flat]):
        idx = np.nonzero(key == kv)[0]; t = T[idx]
        e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); fid = np.tile(np.arange(len(t)), 3)
        k = np.minimum(e[:, 0], e[:, 1]).astype("i8") * nV + np.maximum(e[:, 0], e[:, 1]); o = np.argsort(k); ks = k[o]
        same = ks[1:] == ks[:-1]; A = fid[o][:-1][same]; B = fid[o][1:][same]
        nc, lab = connected_components(coo_matrix((np.ones(len(A)), (A, B)), shape=(len(t), len(t))), directed=False)
        for c in range(nc):
            ci = np.nonzero(lab == c)[0]
            if len(ci) < 50: continue
            tc = t[ci]; de = np.concatenate([tc[:, [0, 1]], tc[:, [1, 2]], tc[:, [2, 0]]])
            kk = np.minimum(de[:, 0], de[:, 1]).astype("i8") * nV + np.maximum(de[:, 0], de[:, 1]); u, inv, cnt = np.unique(kk, return_inverse=True, return_counts=True)
            bd = de[cnt[inv] == 1]
            if len(np.unique(bd[:, 0])) != len(bd): skip_n += 1; continue         # pinch vertex -> keep as is
            nxt = dict(zip(bd[:, 0].tolist(), bd[:, 1].tolist())); loops = []; seen = set()
            for s in nxt:
                if s in seen: continue
                L = [s]; seen.add(s); v = nxt[s]
                while v != s: L.append(v); seen.add(v); v = nxt[v]
                loops.append(L)
            P2 = [V[L][:, [0, 2]] for L in loops]; ar = [Polygon(p).area for p in P2]; oi = int(np.argmax(ar))
            poly = Polygon(P2[oi], [P2[i] for i in range(len(P2)) if i != oi])
            if not poly.is_valid: skip_n += 1; continue
            tri = shapely.constrained_delaunay_triangles(poly)
            look = {(float(x), float(z)): v for L in loops for v, (x, z) in zip(L, V[L][:, [0, 2]].tolist())}
            try: NT = np.array([[look[(float(x), float(z))] for x, z in list(g.exterior.coords)[:3]] for g in tri.geoms])
            except KeyError: skip_n += 1; continue
            nh = len(loops) - 1; nv = sum(len(L) for L in loops)
            if len(NT) != nv - 2 + 2 * nh or abs(sum(g.area for g in tri.geoms) - poly.area) > 1e-6 * poly.area: skip_n += 1; continue
            b = V[NT]; s2 = np.cross(b[:, 1] - b[:, 0], b[:, 2] - b[:, 0])[:, 1]
            NT[np.sign(s2) != np.sign(ny[idx[ci[0]]])] = NT[np.sign(s2) != np.sign(ny[idx[ci[0]]])][:, ::-1]
            keep[idx[ci]] = False; new.append((NT, np.full(len(NT), M[idx[ci[0]]]))); ok_n += 1
    T2 = np.concatenate([T[keep]] + [n_[0] for n_ in new]); M2 = np.concatenate([M[keep]] + [n_[1] for n_ in new])
    used = np.zeros(nV, bool); used[T2.ravel()] = True; rm = np.cumsum(used) - 1; V2 = V[used]; T2 = rm[T2]
    np.savez(fp, V=V2, T=T2, M=M2, names=names)
    print(f"@@ {name}: {len(T)} -> {len(T2)} tris ({ok_n} flat areas redone, {skip_n} kept), nonmanifold edges {nonman(T2, len(V2))}, "
          + ", ".join(f"{names[i]} {int((M2 == i).sum())}" for i in range(len(names))))
