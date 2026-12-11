"""55 % print parts: Work/print_{Part}.npz x 0.55 -> Work/s55_{Part}.npz (--fine = for a 0.2 nozzle -> s55_{Part}_fine.npz). Black + white details thinner than one good print line are widened to W_MIN (paint only, shape untouched):
the mesh is refined just there, then coloured from the widened front view map (Work/puzzle_map_{Part}.npz). python -I Scripts/s55_parts.py [ElfGirl ElfBoy Machine ...]"""
import sys, numpy as np
from scipy import ndimage as nd
from PIL import Image
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; K = .55; W_MIN = .30 if "--fine" in sys.argv else .52                                  # printed mm
# only these spots are touched: (colour, box in % of the front view from the left / top, way, colours it may cover). grow = widen thin strokes, puff = whole shape + r printed mm, kill = small bits -> other colour
PAINT = {"ElfGirl": [("NP5_Black", (44.8, 40, 51.6, 49.5), "grow", ("NP5_Skin",)), ("NP5_Black", (74.5, 27.5, 82.5, 33.2), "grow", ("NP5_Skin",)), ("NP5_Black", (5, 49, 13.5, 61), "grow", ("NP5_Gold",)), ("NP5_White", (70, 30, 84, 45), "grow", ("NP5_Black",))],
         "ElfBoy": [("NP5_Gold", (60, 80, 80, 90), "kill", "NP5_Green")],
         "Machine": [("NP5_White", (37, 27, 70.5, 43.5), "puff", .1), ("NP5_White", (40, 34, 65.5, 44), "trim", "NP5_Gold"), ("NP5_Gold", (37, 34.3, 67.5, 43.6), "grow", ("NP7_Globe",))]}
if "--fine" in sys.argv: PAINT["Machine"] = [("NP5_White", (40, 34, 65.5, 44), "grow", ("NP5_Gold", "NP7_Globe")), ("NP5_Gold", (37, 34.3, 67.5, 43.6), "grow", ("NP7_Globe",))]      # globe insert, 0.2 nozzle: stars as drawn, white line whole
RGB = {"NP5_Green": (13, 138, 52), "NP5_Red": (207, 20, 34), "NP5_HairBrown": (123, 59, 24), "NP5_Skin": (241, 187, 140), "NP5_White": (245,) * 3, "NP5_Black": (16,) * 3, "NP5_Gold": (241, 181, 24), "NP5_Rim": (27, 42, 94), "NP7_Globe": (75, 46, 184)}
disc = lambda r: (lambda y, x: x * x + y * y <= r * r)(*np.ogrid[-int(r) - 1:int(r) + 2, -int(r) - 1:int(r) + 2])
def grow(m, px, rmin):
    """m + a disc of rmin round every thin spot of its middle line"""
    D = nd.distance_transform_edt(m) * px; ridge = m & (D >= nd.maximum_filter(D, 3) - 1e-6) & (D < rmin); lab, n = nd.label(m, np.ones((3, 3))); area = np.bincount(lab.ravel()) * px * px
    ridge &= (area > .6)[lab]                                                                           # specks stay out
    return m | (nd.distance_transform_edt(~ridge) * px <= rmin if ridge.any() else m)
def split(T, V, M, mark):
    """conforming midpoint split of the marked edges (bool per tri edge 01 12 20, made symmetric)"""
    E = np.sort(T[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1); key = E[:, 0].astype("i8") * len(V) + E[:, 1]; u, inv = np.unique(key, return_inverse=True); on = np.zeros(len(u), bool); on[inv[mark.reshape(-1)]] = True
    idx = np.full(len(u), -1, "i8"); idx[on] = len(V) + np.arange(on.sum()); a, b = u[on] // len(V), u[on] % len(V); V2 = np.vstack([V, (V[a] + V[b]) / 2]); mid = idx[inv].reshape(-1, 3); n = (mid >= 0).sum(1); outT, outM = [T[n == 0]], [M[n == 0]]
    def add(t, m): outT.append(t); outM.append(m)
    s = np.nonzero(n == 3)[0]; t, q = T[s], mid[s]
    for c in ((t[:, 0], q[:, 0], q[:, 2]), (q[:, 0], t[:, 1], q[:, 1]), (q[:, 2], q[:, 1], t[:, 2]), (q[:, 0], q[:, 1], q[:, 2])): add(np.stack(c, 1), M[s])
    for k in range(3):
        s = np.nonzero((n == 1) & (mid[:, k] >= 0))[0]; t = np.roll(T[s], -k, 1); q = mid[s, k]; add(np.stack((t[:, 0], q, t[:, 2]), 1), M[s]); add(np.stack((q, t[:, 1], t[:, 2]), 1), M[s])
        s = np.nonzero((n == 2) & (mid[:, k] < 0))[0]; t = np.roll(T[s], -k, 1); q1, q2 = mid[s, (k + 1) % 3], mid[s, (k + 2) % 3]                                    # edge 0-1 whole, 1-2 and 2-0 split
        add(np.stack((t[:, 0], t[:, 1], q1), 1), M[s]); add(np.stack((t[:, 0], q1, q2), 1), M[s]); add(np.stack((q2, q1, t[:, 2]), 1), M[s])
    return np.vstack(outT).astype("i8"), V2, np.concatenate(outM)
def closed(T):
    E = np.sort(T[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1); return int((np.unique(E, axis=0, return_counts=True)[1] != 2).sum())
if __name__ == "__main__":
    SUF = "_fine" if "--fine" in sys.argv else ""
    for p in [x for x in sys.argv[1:] if x[0] != "-"] or ["ElfGirl", "ElfBoy", "Machine", "Cog", "Ribbon_Red", "Ribbon_Cream", "Ribbon_Gold"]:
        q = np.load(W + f"print_{p}.npz"); V, T, M, nm = q["V"].astype("f8"), q["T"].astype("i8"), q["M"].copy(), [str(s) for s in q["names"]]; n0 = len(T); e0 = closed(T)
        if p in PAINT:
            m = np.load(W + f"puzzle_map_{p}.npz"); C, Y, x0, z0, px = m["C"].astype("i8"), m["Y"], float(m["x0"]), float(m["z0"]), float(m["px"]); N = C.copy()
            ins = nd.binary_dilation(C >= 0, disc(1)); hh, ww = C.shape
            for c, (x1, y1, x2, y2), way, arg in PAINT[p]:
                k = nm.index(c); B = np.zeros(C.shape, bool); B[int(hh * (1 - y2 / 100)):int(hh * (1 - y1 / 100)), int(ww * x1 / 100):int(ww * x2 / 100)] = True
                if way == "kill": N[B & (C == k)] = nm.index(arg); continue
                if way == "trim":                                                                      # only the wide middle keeps the colour, thin ends -> other colour (little stars stay)
                    m = (C == k) & B; l, n = nd.label(m); a = np.bincount(l.ravel()) * px * px; big = a > 10; big[0] = False; m = big[l]; e = nd.distance_transform_edt(m) * px >= .62 / K / 2; N[m & ~(nd.distance_transform_edt(~e) * px <= .62 / K / 2)] = nm.index(arg); continue
                if way == "puff":                                                                      # small separate shapes inside the box (little stars)
                    l, n = nd.label(C == k); a = np.bincount(l.ravel()) * px * px; ok = (a > 1) & (a < 6); ok[0] = False; s_ = ok[l] & B; N[(nd.distance_transform_edt(~s_) * px <= arg / K) & (C >= 0) & (C != k)] = k; print("  stars", len(np.unique(l[s_]))); continue
                g = grow(N == k, px, W_MIN / K / 2) & B; N[g & np.isin(C, [nm.index(o) for o in arg])] = k
            ch = N != C; zone = nd.binary_dilation(ch, disc(.35 / px))
            def look(T, V):
                a = V[T]; c = a.mean(1); j = np.clip(((c[:, 0] - x0) / px).round().astype(int), 0, C.shape[1] - 1); i = np.clip(((c[:, 2] - z0) / px).round().astype(int), 0, C.shape[0] - 1); ny = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])[:, 1]
                return i, j, (ny < 0) & (np.abs(c[:, 1] - Y[i, j]) < .35)
            for L in (.8, .4, .2, .12):
                for _ in range(4):
                    i, j, f = look(T, V); a = V[T]; ln = np.linalg.norm(a - np.roll(a, -1, 1), axis=2); hit = f & zone[i, j]
                    if L == .8: hit |= f & nd.maximum_filter(zone, 15)[i, j]                                # big triangles whose middle is outside
                    mk = (ln > L) & hit[:, None]
                    if not mk.any(): break
                    T, V, M = split(T, V, M, mk)
            i, j, f = look(T, V); s = f & ch[i, j]; M[s] = N[i, j][s]
            S = np.zeros((*C.shape, 3), "u1") + 255
            for A, name in ((C, "before"), (N, "after")):
                S[:] = 255
                for k, c in enumerate(nm):
                    if c in RGB: S[A == k] = RGB[c]
                Image.fromarray(S[::-1]).save(W + f"s55_map_{p}_{name}{SUF}.png")
            print(p, "widened mm2 (printed)", round(ch.sum() * px * px * K * K, 1), "painted tris", int(s.sum()))
        np.savez_compressed(W + f"s55_{p}{SUF}.npz", V=(V * K).astype("f4"), T=T.astype("i4"), M=M, names=q["names"]); print(p, "tris", n0, "->", len(T), "open edges", e0, "->", closed(T), "size", np.ptp(V * K, axis=0).round(1))
