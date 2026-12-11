"""Outline of the red part of the loop pipe (user 2026-12-10: remove it) -> Scripts/loop_red.wkt, source mm after the hook warp of machine_cut.py. One-off: made from the labels BEFORE the removal, don't run again (no red left there). System Python, project folder."""
import json, numpy as np, shapely
from PIL import Image, ImageDraw
from scipy.ndimage import label
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
J = json.load(open("Scripts/placement.json")); K, CX, Z0 = J["machine_k"], J["machine_cx"], J["machine_z0"]
f = np.load("Work/machine_color_front.npz"); I = f["I"]; L = np.load("Work/machine_labels.npz")["L"]; R = np.where(I >= 0, L[I], 0) == 2
H, W = I.shape; x = (float(f["x0"]) + np.arange(W) * .05 - CX) / K; z = (198 - np.arange(H) * .05 - Z0) / K
R &= (x[None] < -26) & (x[None] > -54) & (z[:, None] > 38) & (z[:, None] < 84); c, n = label(R); R = c == np.bincount(c[c > 0]).argmax(); r, q = np.where(R)
print("red px", R.sum(), "x", x[q.min()].round(1), x[q.max()].round(1), "z", z[r.max()].round(1), z[r.min()].round(1))
d = .05 / K; runs = []                                                       # row runs -> boxes -> polygon
for i in range(r.min(), r.max() + 1):
    e = np.flatnonzero(np.diff(np.r_[0, R[i].astype("i1"), 0]))
    for a, b in zip(e[::2], e[1::2]): runs.append(box(x[0] + a * d, z[i] - d, x[0] + b * d, z[i] + .01))
g = unary_union(runs).buffer(.4).buffer(-.8).buffer(.4); g = max(getattr(g, "geoms", [g]), key=lambda p: p.area)
top = g.bounds[3]; g = unary_union([g, Polygon([(-55, 40), (-40.5, 40), (-41, 60), (-39.8, 79), (-51, 79), (-55, 79)])])      # + the part the elves hide now
g = g.buffer(.2).buffer(1).buffer(-1).simplify(.02); open("Scripts/loop_red.wkt", "w").write(g.wkt); print("outline", g.geom_type, [round(v, 1) for v in g.bounds], "top before", round(top, 2))
a = np.load("Work/machine_labels.npz")["L"]; P = np.array([[255, 0, 255], [20, 140, 50], [220, 20, 30], [110, 60, 220], [0, 255, 255], [245, 245, 245], [15, 15, 15], [245, 185, 20], [20, 35, 90]], "u1")
im = np.full(I.shape + (3,), 200, "u1"); im[I >= 0] = P[a[I[I >= 0]]]; im = Image.fromarray(im); D = ImageDraw.Draw(im); D.line([((X - x[0]) / d, (z[0] - Z) / d) for X, Z in g.exterior.coords], fill=(0, 255, 255), width=2); im.crop((180, 850, 900, 1750)).save("Renders/2026-12-10_elf-tilt/loop_red.png")
