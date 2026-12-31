"""55 % elf split: Work/split55_*.npz x 0.55 -> Work/s55_Sp*.npz + Work/s55_split_plans.json (read by s55_seed.py). python -I Scripts/s55_split_plates.py"""
import numpy as np, json, glob, os; import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from s55_unpinch import fix
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; K = .55; SZ = {}; PARTS = {}
for f in sorted(glob.glob(W + "split55_Elf*_*.npz")):
    _, e, n = os.path.basename(f)[:-4].split("_"); q = np.load(f); V = q["V"] * K; k = f"Sp{e[3:]}{n}"; np.savez(W + f"s55_{k}.npz", V=V, T=q["T"], M=q["M"], names=q["names"]); np.savez(W + f"s55_{k}1.npz", V=V, T=q["T"], M=q["M"] * 0, names=np.array(["NP5_HairBrown"]))
    SZ[k] = np.ptp(V, axis=0)[[0, 2]]; PARTS[k] = [k]; PARTS[k + "1"] = [k + "1"]; SZ[k + "1"] = SZ[k]
def pack(L, bed, gap, tower=None, m=10):
    """rows from the front; tower = (w, h) kept free in the back right corner"""
    out = []; L0 = 24 if bed > 200 else m; x = L0; y = m; h = 0     # X2D aux nozzle cannot reach x < 20.5
    for k in sorted(L, key=lambda k: -SZ[k][1]):
        w, d = SZ[k]
        if x + w > bed - m or (tower and x + w > bed - m - tower[0] and y + d > bed - m - tower[1]): x = L0; y += h + gap; h = 0
        assert y + d <= bed - m, ("does not fit", k, len(out)); out.append((k, round(float(x + w / 2 - 50), 2), round(float(y + d / 2 - 30), 2))); x += w + gap; h = max(h, d)
    return out
# merged set (split55m_*, MERGE=1 in s55_split_2d / _build): hat + bell, torso + button, face + mouth = Sm*
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
q = np.load(W + "puzzle_map_ElfGirl.npz"); nmm = [str(v) for v in q["names"]]; px, x0, z0 = [float(q[k]) for k in ("px", "x0", "z0")]; BD = nd.distance_transform_edt(q["C"] != nmm.index("NP5_Black")) * px
for f in sorted(glob.glob(W + "split55m_Elf*_*.npz")):
    _, e, n = os.path.basename(f)[:-4].split("_")
    if n not in ("Hat", "Face", "Body"): continue                # hair, bangs, tuft = same as the Sp* ones
    q = np.load(f); V, T, M, N = q["V"], q["T"], q["M"].copy(), [str(v) for v in q["names"]]; k = f"Sm{e[3:]}{n}"
    if k == "SmGirlHat":                                         # bell slits .35 mm wide at 55 % -> black + .2 mm (print size) all round, on gold only
        c = V[T].mean(1); i = np.rint((c[:, 2] - z0) / px).astype(int).clip(0, BD.shape[0] - 1); j = np.rint((c[:, 0] - x0) / px).astype(int).clip(0, BD.shape[1] - 1); nr = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); s = (M == N.index("NP5_Gold")) & (BD[i, j] <= .2 / K) & (nr[:, 1] < 0)
        M[s] = N.index("NP5_Black"); print("bell: gold -> black tris", s.sum(), "longest edge mm", (np.linalg.norm(V[T[s]] - V[T[s][:, [1, 2, 0]]], axis=2).max() * K).round(2))
    if n == "Face":                                              # red sleeve bits beside the white cuffs / on cut walls -> nearest face colour; only the tongue stays red
        r = N.index("NP5_Red"); m = np.load(W + f"puzzle_map_{e}.npz"); o = np.load(W + f"split55_near_{e}.npz")["Face"]; MN = [str(v) for v in m["names"]]; px, x0, z0 = [float(m[h]) for h in ("px", "x0", "z0")]; c = V[T].mean(1); tx, tz = {"ElfGirl": (90.5, 118.1), "ElfBoy": (86.4, 114.2)}[e]
        R = np.flatnonzero(M == r); t = T[R]; h = np.r_[t[:, :2], t[:, 1:]]; l = cc(coo_matrix((np.ones(len(h)), (h[:, 0], h[:, 1])), shape=(len(V),) * 2), False)[1][t[:, 0]]; s = np.zeros(len(T), bool); s[R[l != l[np.hypot(c[R, 0] - tx, c[R, 2] - tz).argmin()]]] = True; i = np.rint((c[:, 2] - z0) / px).astype(int).clip(0, o.shape[0] - 1); j = np.rint((c[:, 0] - x0) / px).astype(int).clip(0, o.shape[1] - 1); M[s] = np.array([N.index(v) if v in N else 0 for v in MN])[o[i, j]][s]; print(k, "stray red tris", s.sum(), "left", (M == r).sum())
        M[M == r] = N.index("NP5_White")                         # user 2026-12-15: tongue printed white, painted with a red acrylic marker
        b = N.index("NP5_Black"); Q = np.flatnonzero(M == b); t = T[Q]; h = np.r_[t[:, :2], t[:, 1:]]; l = cc(coo_matrix((np.ones(len(h)), (h[:, 0], h[:, 1])), shape=(len(V),) * 2), False)[1][t[:, 0]]; mx, mz = {"ElfGirl": (90.4, 121.2), "ElfBoy": (86.6, 117.7)}[e]
        s = Q[l == l[np.hypot(c[Q, 0] - mx, c[Q, 2] - mz).argmin()]]; M[s] = N.index("NP5_White"); print(k, "mouth black -> white tris", len(s))     # user 2026-12-16: whole mouth white (eyes, brows, lashes stay black)
    V, T = fix(V * K, T); np.savez(W + f"s55_{k}.npz", V=V, T=T, M=M, names=q["names"]); SZ[k] = np.ptp(V, axis=0)[[0, 2]]; PARTS[k] = [k]
G = lambda *n: [f"SpGirl{k}" for k in n for _ in range(13)]; B = lambda *n: [f"SpBoy{k}" for k in n]; T = (70, 70)
GIRL = ["Hat", "Tuft", "Bell", "Hair", "Bangs", "Face", "Body", "Button", "Mouth"]
P = {"split_fit": pack([f"SpGirl{n}1" for n in GIRL], 180, 10), "split_brown": pack(G("Hair", "Bangs", "Tuft") + B("Hair"), 180, 6), "split_gold": pack(G("Bell", "Button") + B("Bell"), 180, 10, T),
     "split_hats": pack(G("Hat") + B("Hat"), 256, 10, T), "split_bodies": pack(G("Body") + B("Body"), 256, 10, T), "split_faces": pack(G("Face") + B("Face"), 256, 10, T), "split_mouths": pack(G("Mouth") + B("Mouth"), 180, 10, T)}
GM = lambda n: ["SmGirl" + n] * 13 + ["SmBoy" + n]
P |= {"m_faces": pack(GM("Face"), 256, 10, T), "m_face1": pack(["SmGirlFace"], 256, 10, T), "m_hats": pack(GM("Hat"), 256, 10, T), "m_bodies": pack(GM("Body"), 256, 10, T)}
json.dump({"parts": PARTS, "plans": P}, open(W + "s55_split_plans.json", "w")); print({k: len(v) for k, v in P.items()})
