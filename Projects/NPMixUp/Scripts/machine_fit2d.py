"""2D fit test (system Python, project folder): machine reference image as silhouette beside BOTH elves, above the ribbon -> biggest scale per clearance + preview. World x/z mm.
Once the GLB is cut, use its real outline instead of the image."""
import json, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, binary_fill_holes
from shapely import wkt
from shapely.affinity import translate
G = .4; X0, X1, Z0, Z1 = 20, 230, 0, 215; W_, H_ = int((X1 - X0) / G), int((Z1 - Z0) / G); R = lambda n: wkt.loads(open("Work/" + n).read())
def ras(g):
    im = Image.new("1", (W_, H_)); d = ImageDraw.Draw(im)
    for p in getattr(g, "geoms", [g]): d.polygon([((x - X0) / G, (Z1 - z) / G) for x, z in p.exterior.coords], fill=1)
    return np.array(im)
lift = json.load(open("Work/boy_backing.json"))["variants"]["FINAL"]["lift"]
boy, girl, rib = ras(R("boy_elf_sil.wkt")), ras(R("tripo_elf_sil.wkt")), ras(translate(R("ribbon_silhouette.wkt"), 112.75, 22.614 + lift))
rib = np.cumsum(rib, axis=0) > 0                                                   # everything below the ribbon top = hidden / clipped
far = edt(~(boy | girl)) * G
im = np.array(Image.open("Images/Whimsical Green Steam Machine Sticker.png").convert("RGBA")).astype(int); al = im[:, :, 3] > 128
navy = (im[:, :, 2] > im[:, :, 0] + 15) & (im[:, :, :3].max(2) < 130)
core = al & ~navy; core[270:530, 440:840] |= al[270:530, 440:840]                  # without the navy sticker outline; the dome's navy stays
yy, xx = np.where(core); px0, px1, py0, py1 = xx.min(), xx.max(), yy.min(), yy.max(); P = np.c_[xx, yy][::7]; print("core px", px0, px1, py0, py1)
FOOT = 1000                                                                        # image row: everything below (gold foot) should be behind the ribbon
def fit(clear, xmax, show=False):
    best = None
    for k in np.arange(.05, .12, .001):                                            # mm per px
        for zf in np.arange(84, 98, 1.0):                                          # world z of the FOOT row
            z = zf - (P[:, 1] - FOOT) * k
            for x1 in np.arange(xmax - 12, xmax + .1, 1.0):
                x = x1 - (px1 - P[:, 0]) * k; c, r = ((x - X0) / G).astype(int), ((Z1 - z) / G).astype(int)
                if (r < 0).any() or (c < 0).any(): continue
                vis = ~rib[r, c]
                if far[r, c][vis].min() >= clear and (best is None or k > best[0] + 1e-9): best = (k, zf, x1)
    return best
out = []
for clear in (2, 4):
    for xmax in (189, 197):
        b = fit(clear, xmax)
        if b: k, zf, x1 = b; print(f"clear {clear} mm, right edge <= {xmax}: {k:.3f} mm/px, machine x {x1 - (px1 - px0) * k:.0f}..{x1:.0f}, top z {zf + (FOOT - py0) * k:.0f}, full height {(py1 - py0) * k:.0f}, foot row z {zf:.0f}"); out.append((clear, xmax, b))
tiles = []
for clear, xmax, (k, zf, x1) in out:
    v = np.full((H_, W_, 3), 255, "u1"); v[girl] = (240, 190, 190); v[boy] = (150, 200, 150); v[girl & boy] = (205, 200, 170)
    s = Image.fromarray(np.dstack([im[:, :, :3], core * 255]).astype("u1")).resize((int(im.shape[1] * k / G), int(im.shape[0] * k / G)))
    q = Image.fromarray(v); q.paste(s, (int((x1 - px1 * k - X0) / G), int((Z1 - (zf + FOOT * k)) / G)), s); a = np.array(q); a[rib] = (200, 60, 80); q = Image.fromarray(a); ImageDraw.Draw(q).text((4, 4), f"clear {clear}  right {xmax}", fill=0); tiles.append(q)
S = Image.new("RGB", (W_ * 2, H_ * ((len(tiles) + 1) // 2)), "white")
for i, t in enumerate(tiles): S.paste(t, (i % 2 * W_, i // 2 * H_))
S.save("Renders/2026-12-09_elf-boy/machine_fit2d.png")
