"""Align nubs: 2 per glued part, far apart, where its back is wide + thick enough -> Work/print_nubs.json (world x, z). Same spots on both backings for machine / cog / ribbon.
Needs Work/print_src_*.npz (bx print_dump.py). Run: python -I Scripts/print_nubs.py"""
import json, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw
P = "G:/Blender/blender-mcp/Projects/NPMixUp/"; R = .2; BACK = -69.0
EDGE, THICK = 4.6, 5.0                                   # hole r 2.25 (2.55 at the mouth) + 2 mm wall; solid mm above the back all round the hole
out = {}; sheet = []
for part, objs in (("ElfGirl", ["NP5_Elf"]), ("ElfBoy", ["NP6_Elf"]), ("Machine", ["NP7_Machine"]), ("Cog", ["NP7_Cog"]), ("Ribbon", ["NP3_Red"])):
    Q = [np.load(P + f"Work/print_src_{n}.npz") for n in objs]; A = np.vstack([q["V"][q["T"]] for q in Q]); lo = A.min((0, 1)) - 2; w, h = (np.ptp(A.reshape(-1, 3), axis=0)[[0, 2]] / R + 20).astype(int)
    back = (A[:, :, 1] > BACK - .01).all(1); img = Image.new("L", (w, h)); d = ImageDraw.Draw(img)
    for t in A[back]: d.polygon([((p[0] - lo[0]) / R, (p[2] - lo[2]) / R) for p in t], fill=1, outline=1)
    foot = nd.binary_opening(np.asarray(img) > 0, iterations=1)
    H = np.full((h, w), 99.0); F = A[~back]; rng = np.random.default_rng(0); ar = np.linalg.norm(np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]), axis=1) / 2; n = np.clip((ar / R ** 2 * 6).astype(int), 3, 4000); I = np.repeat(np.arange(len(F)), n)
    u = rng.random((len(I), 2)); m = u.sum(1) > 1; u[m] = 1 - u[m]; G = F[I]; p = G[:, 0] + u[:, :1] * (G[:, 1] - G[:, 0]) + u[:, 1:] * (G[:, 2] - G[:, 0])
    np.minimum.at(H, (((p[:, 2] - lo[2]) / R).astype(int), ((p[:, 0] - lo[0]) / R).astype(int)), BACK - p[:, 1])                      # first surface seen from the back = solid thickness
    ok = foot & (H > THICK); dist = nd.distance_transform_edt(np.pad(ok, 1))[1:-1, 1:-1] * R; good = dist > EDGE
    y, x = np.nonzero(good); s = np.random.default_rng(1).permutation(len(y))[:3000]; C = np.c_[x[s], y[s]] * R; Dd = np.linalg.norm(C[:, None] - C[None], axis=2)
    marg = np.minimum(dist[y[s], x[s]], 7); sc = Dd + 3 * (marg[:, None] + marg[None]); i, j = np.unravel_index(np.argmax(np.where(Dd > 8, sc, -1)), sc.shape)
    pts = sorted([(float(C[k][0] + lo[0] + R / 2), float(C[k][1] + lo[2] + R / 2)) for k in (i, j)]); out[part] = [[round(a, 2), round(b, 2)] for a, b in pts]
    print(part, "footprint mm2", round(foot.sum() * R * R), "nubs", out[part], "apart", round(float(Dd[i, j]), 1), "wall round hole centre", round(float(dist[y[s][i], x[s][i]]), 1), round(float(dist[y[s][j], x[s][j]]), 1))
    im = np.zeros((h, w, 3), "u1"); im[foot] = (120, 120, 120); im[good] = (60, 170, 60); im = Image.fromarray(im); d = ImageDraw.Draw(im)
    for a, b in pts: q = ((a - lo[0]) / R, (b - lo[2]) / R); d.ellipse((q[0] - 11, q[1] - 11, q[0] + 11, q[1] + 11), fill=(255, 60, 60))
    sheet.append(im.transpose(Image.FLIP_TOP_BOTTOM))
json.dump(out, open(P + "Work/print_nubs.json", "w"), indent=1)
S = Image.new("RGB", (sum(i.width for i in sheet) + 100, max(i.height for i in sheet)), (30, 30, 50)); x = 0
for i in sheet: S.paste(i, (x, 0)); x += i.width + 20
import os; O = P + "Renders/2026-12-10_print-prep/"; os.makedirs(O, exist_ok=True); S.save(O + "nub_spots.png")
