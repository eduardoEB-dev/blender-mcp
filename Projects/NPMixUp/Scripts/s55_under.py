"""What colour sits UNDER the top surface? Sliced 3MF -> picture per depth (0 = what you see, then 0.4 / 0.8 / 1.2 mm below the top).
python -I Scripts/s55_under.py <out.3mf> <out.png> <x0,y0,x1,y1 bed mm> <hex,hex,... per filament | auto> [label]"""
import sys, re, json, zipfile, numpy as np
from PIL import Image, ImageDraw
src, dst, box, cols = sys.argv[1:5]; lab = sys.argv[5] if len(sys.argv) > 5 else ""
x0, y0, x1, y1 = map(float, box.split(",")); R = 10                       # px per mm
W, H = int((x1 - x0) * R), int((y1 - y0) * R); zf = zipfile.ZipFile(src); cols = ",".join(json.loads(zf.read("Metadata/project_settings.config"))["filament_colour"]) if cols == "auto" else cols  # auto = colours from the 3MF
col = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in cols.split(",")]
g = zipfile.ZipFile(src).read("Metadata/plate_1.gcode").decode(errors="replace").splitlines()
L = []; cur = None; z = 0; x = y = 0; t = 0; rel = False
for s in g:
    if s.startswith("G1") or s.startswith("G0"):
        m = dict((k, float(v)) for k, v in re.findall(r"([XYZE])(-?[\d.]+)", s))
        if "Z" in m: z = m["Z"]
        nx, ny = m.get("X", x), m.get("Y", y)
        if m.get("E", 0) > 0 and ("X" in m or "Y" in m) and x0 <= nx <= x1 and y0 <= ny <= y1:
            if cur is None or cur[0] != round(z, 3): cur = (round(z, 3), Image.new("L", (W, H), 0)); L.append(cur); dr = ImageDraw.Draw(cur[1])
            dr.line([((x - x0) * R, (y1 - y) * R), ((nx - x0) * R, (y1 - ny) * R)], fill=t + 1, width=3)
        x, y = nx, ny
    elif re.match(r"^T\d+(\s|$)", s): t = int(re.match(r"^T(\d+)", s)[1])
L.sort(key=lambda a: a[0]); Z = np.array([a[0] for a in L]); V = np.stack([np.array(a[1]) for a in L])  # layers, H, W
top = np.where((V > 0).any(0), V.shape[0] - 1 - np.argmax((V > 0)[::-1], 0), -1)
lh = np.median(np.diff(Z)); out = []; UND = {}
for d in (0, 0.4, 0.8, 1.2):
    k = np.clip(top - int(round(d / lh)), 0, None); v = np.take_along_axis(V, k[None], 0)[0]; v[top < 0] = 0; UND[f'u{d}'] = v.copy()
    im = np.full((H, W, 3), 40, np.uint8)
    for i, c in enumerate(col): im[v == i + 1] = c
    out.append(Image.fromarray(im))
pad = 30; S = Image.new("RGB", (4 * W + 5 * 10, H + pad + 10), (255, 255, 255)); dr = ImageDraw.Draw(S)
for i, (im, d) in enumerate(zip(out, (0, 0.4, 0.8, 1.2))): S.paste(im, (10 + i * (W + 10), pad)); dr.text((10 + i * (W + 10), 8), f"{lab}  {'surface' if d == 0 else f'{d} mm under the top'}", fill=(0, 0, 0))
np.savez_compressed(dst[:-4] + "_top.npz", z=np.where(top >= 0, Z[np.clip(top, 0, None)], 0), t=np.where(top >= 0, np.take_along_axis(V, np.clip(top, 0, None)[None], 0)[0], 0), **UND, V=V, Z=Z); S.save(dst); print(dst, "layers", len(Z), "lh", lh)
