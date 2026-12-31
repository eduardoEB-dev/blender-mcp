"""Flat (unlit) orthographic top + bottom views of the cap paint, exact scale, for SVG tracing.
Usage: python -I cap_views.py <Work dir> <out dir> [px_per_mm=20]
Frame: model_cap.npz XY, image covers x,y in [-H, H] (H = half of the larger XY extent), x right, y UP.
Bottom view = seen THROUGH from the top (same x/y as the top view, not mirrored): lowest surface per pixel.
Background = pure green #00FF00 (not a filament color). Writes CapTop.png, CapBottom.png, cap_views.json (frame)."""
import sys, os, json
import numpy as np
from PIL import Image

work, out = sys.argv[1], sys.argv[2]
ppm = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0
os.makedirs(out, exist_ok=True)
d = np.load(os.path.join(work, "model_cap.npz")); V, F = d["V"], d["F"]
L = np.load(os.path.join(work, "labels_cap.npy"))
b = json.load(open(os.path.join(work, "build.json")))
FIL, HEX = b["filaments"], b["hex"]
pal = np.array([[int(HEX[c][i:i + 2], 16) for i in (1, 3, 5)] for c in FIL], np.uint8)
H = float(max(np.abs(V[:, :2]).max(), 1e-6))
N = int(round(2 * H * ppm))


def view(top):
    zbuf = np.full((N, N), -np.inf if top else np.inf); img = np.zeros((N, N, 3), np.uint8); img[:] = (0, 255, 0)
    P = V[F]                                         # (n,3,3)
    px = (P[:, :, 0] + H) * ppm - 0.5; py = (H - P[:, :, 1]) * ppm - 0.5
    for t in range(len(F)):
        x0, x1 = int(np.floor(px[t].min())), int(np.ceil(px[t].max())); y0, y1 = int(np.floor(py[t].min())), int(np.ceil(py[t].max()))
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, N - 1), min(y1, N - 1)
        if x1 < x0 or y1 < y0: continue
        (ax, bx, cx), (ay, by, cy) = px[t], py[t]
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
        w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not m.any(): continue
        z = w0 * P[t, 0, 2] + w1 * P[t, 1, 2] + w2 * P[t, 2, 2]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        better = m & ((z > sub) if top else (z < sub))
        sub[better] = z[better]
        img[y0:y1 + 1, x0:x1 + 1][better] = pal[L[t] - 1]
    return img


for nm, top in (("CapTop", True), ("CapBottom", False)):
    Image.fromarray(view(top)).save(os.path.join(out, nm + ".png")); print("wrote", os.path.join(out, nm + ".png"), N, "px")
json.dump({"half_mm": H, "px_per_mm": ppm, "px": N, "frame": "model_cap XY, x right, y up, image center = (0,0)",
           "bottom": "seen through from the top (not mirrored)", "bg": "#00FF00"}, open(os.path.join(out, "cap_views.json"), "w"), indent=1)
