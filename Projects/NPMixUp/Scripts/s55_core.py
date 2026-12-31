"""55 % parts: keep dark filament out from behind light colours (paint only, shape untouched, front view unchanged).
Hidden faces get the colour of what is in front of them, so the slicer fills the inside with that colour, not navy / black:
  - navy ledge walls below LEDGE mm (inside the backing pocket, 1.1 deep) + every back face -> colour of the nearest front face above (navy ledge top excluded)
  - dark (black / navy) side walls of details higher up (crack, gauge marks) -> colour of the nearest light front face beside them
  - FLAT: a sloped dark floor (machine crack, 6.06..6.42) cut by 2 slice planes spreads black far under the green -> its vertices snap to one layer boundary (0.2 + 0.16 k), moves <= 0.22 mm
Work/s55_{Part}.npz -> Work/s55_{Part}c.npz. python -I Scripts/s55_core.py MachineP [ElfGirl ...]   (ledge top of the machine = 1.5 above its back)"""
import sys, numpy as np
from scipy.spatial import cKDTree
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; LEDGE = float(__import__("os").environ.get("LEDGE", 1.45)); DARKW = __import__("os").environ.get("DARKW", "NP5_Rim,NP5_Black").split(",");   # env LEDGE=1.05 keeps the visible ledge band (pocket 1.1) navy; DARKW=NP5_Black: only black detail walls repainted
DARK = ("NP5_Rim", "NP5_Black"); FLAT = {"MachineP": [("NP5_Black", 7.0)]}; L0, LH = .2, .16     # (colour, only faces lower than h mm)
for p in sys.argv[1:]:
    q = np.load(W + f"s55_{p}.npz"); V, T, M = q["V"].copy(), q["T"], q["M"].copy(); nm = [str(s) for s in q["names"]]; back = V[:, 1].max()
    for cn, hm in FLAT.get(p, []):
        a0 = V[T]; n0 = np.cross(a0[:, 1] - a0[:, 0], a0[:, 2] - a0[:, 0]); n0 = n0[:, 1] / (np.linalg.norm(n0, axis=1) + 1e-12); f = (M == nm.index(cn)) & ((back - a0[:, :, 1].mean(1)) < hm) & (n0 < -.9); vi = np.unique(T[f]); h = back - V[vi, 1]; k = L0 + LH * round(((h.min() + h.max()) / 2 - L0) / LH)
        V[vi, 1] = back - k; print(p, cn, "floor", len(vi), "verts", np.round([h.min(), h.max()], 2), "-> h", round(k, 2), "max move", round(float(abs(h - k).max()), 3))
    a = V[T]; n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; ny = n[:, 1]
    back = V[:, 1].max(); c = a.mean(1); h = back - c[:, 1]; dark = np.isin(np.array(nm)[M], DARK)
    src = (ny < -.3) & ~dark                                                               # light front faces = colour sources
    kd = cKDTree(c[src][:, [0, 2]]); col = M[src]
    led = (M == nm.index("NP5_Rim")) & (((abs(ny) <= .5) & (a[:, :, 1].min(1) > back - LEDGE - .06) & (back - a[:, :, 1].max(1) < LEDGE)) | (ny > .5)) if "NP5_Rim" in nm else np.zeros(len(M), bool)
    bk = ny > .5                                                                           # all back faces (glued, never seen)
    wall = np.isin(np.array(nm)[M], DARKW) & (abs(ny) <= .5) & (h > 1.75)                                       # dark walls of raised details
    for lab, m in (("ledge walls + navy back", led), ("other back", bk & ~led), ("dark detail walls", wall)):
        if m.any(): _, i = kd.query(c[m][:, [0, 2]]); old = M[m].copy(); M[m] = col[i]; print(p, lab, "faces", int(m.sum()), "changed", int((old != M[m]).sum()))
    ar = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) / 2
    print(p, "navy area front/side/back after:", [round(float(ar[(M == nm.index("NP5_Rim")) & s].sum())) for s in (ny < -.5, abs(ny) <= .5, ny > .5)] if "NP5_Rim" in nm else "-")
    np.savez_compressed(W + f"s55_{p}c{__import__('os').environ.get('SUF', '')}.npz", **{k: q[k] for k in q.files if k not in ("M", "V")}, V=V, M=M)
