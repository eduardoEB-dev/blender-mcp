"""Render a painted part from Work/<Name>_mesh.json with its real per-triangle paint (what Bambu gets), flat + simple shading.
Usage: python -I paint_check.py <mesh.json> <build.json> <part name> <out.png> [view=top|front|iso|below] [px_per_mm=25]
Coordinates = print orientation (as on the plate)."""
import sys, json, math
import numpy as np
from PIL import Image

mj, bj, part, out = sys.argv[1:5]
view = sys.argv[5] if len(sys.argv) > 5 else "top"; ppm = float(sys.argv[6]) if len(sys.argv) > 6 else 25.0
b = json.load(open(bj)); FIL, HEX = b["filaments"], b["hex"]
pal = np.array([[int(HEX[c][i:i + 2], 16) for i in (1, 3, 5)] for c in FIL], float)
p = [r for r in json.load(open(mj))["parts"] if r["name"] == part][0]
V = np.array(p["vertices"], float); F = np.array(p["triangles"]); L = np.array(p["paint"] or [FIL.index(p["color"]) + 1] * len(F))
V -= V.mean(0)
def rot(ax, a):
    c, s = math.cos(a), math.sin(a)
    return {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[ax]
R = {"top": np.eye(3), "below": rot("x", math.pi), "front": rot("x", -math.pi / 2), "iso": rot("x", -math.radians(55)) @ rot("z", math.radians(30))}[view]
W = V @ R.T                                           # camera looks down -z: larger z = closer
P = W[F]; nrm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
lo, hi = W[:, :2].min(0) - 1, W[:, :2].max(0) + 1; Nx, Ny = int((hi[0] - lo[0]) * ppm), int((hi[1] - lo[1]) * ppm)
img = np.full((Ny, Nx, 3), 60, np.uint8); zb = np.full((Ny, Nx), -np.inf)
px = (P[:, :, 0] - lo[0]) * ppm; py = (hi[1] - P[:, :, 1]) * ppm
light = np.array([0.3, 0.4, 0.87]); light /= np.linalg.norm(light)
for t in np.nonzero(nrm[:, 2] > 0)[0]:
    xa, xb = int(max(np.floor(px[t].min()), 0)), int(min(np.ceil(px[t].max()), Nx - 1)); ya, yb = int(max(np.floor(py[t].min()), 0)), int(min(np.ceil(py[t].max()), Ny - 1))
    if xb < xa or yb < ya: continue
    (ax, bx, cx), (ay, by, cy) = px[t], py[t]; den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(den) < 1e-12: continue
    gx, gy = np.meshgrid(np.arange(xa, xb + 1) + .5, np.arange(ya, yb + 1) + .5)
    w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den; w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den; w2 = 1 - w0 - w1
    m = (w0 >= 0) & (w1 >= 0) & (w2 >= 0); z = w0 * P[t, 0, 2] + w1 * P[t, 1, 2] + w2 * P[t, 2, 2]
    sub = zb[ya:yb + 1, xa:xb + 1]; bt = m & (z > sub); sub[bt] = z[bt]
    img[ya:yb + 1, xa:xb + 1][bt] = np.clip(pal[L[t] - 1] * (0.55 + 0.45 * max(nrm[t] @ light, 0)), 0, 255).astype(np.uint8)
Image.fromarray(img).save(out); print("wrote", out, img.shape)
