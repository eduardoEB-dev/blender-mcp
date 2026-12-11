"""From-scratch ribbon (2026-12-09): 2D layout masks from Images/The Great North Pole Magic Mix-Up Ribbon.png -> Work/ribbon2d.npz.
Classes: back (tails + strip under panel, L1), panel (L2), curl (left fold), cream (text/snowflakes), yel_text, yel_rim (top wings), yel_border (bottom), stars (stars + swoosh, own piece)."""
from PIL import Image; import numpy as np
from scipy import ndimage as nd
P = r"G:\Blender\blender-mcp\Projects\NPMixUp"
im = Image.open(P + r"\Images\The Great North Pole Magic Mix-Up Ribbon.png").convert("RGBA"); a = np.asarray(im).astype(float) / 255
fg = a[..., 3] > 0.5
hsv = np.asarray(im.convert("RGB").convert("HSV")).astype(float) / 255; h, s, v = hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2]
cream = fg & (s < 0.35) & (v > 0.6); yellow = fg & (h > 30) & (h < 65) & (s >= 0.35) & (v > 0.45)
lc, nc = nd.label(cream); sc = nd.sum(cream, lc, range(1, nc + 1)); yd = nd.binary_dilation(yellow, iterations=3)
for k in range(nc):                                   # highlight specks on yellow (star ridges) -> yellow
    cm = lc == k + 1
    if sc[k] < 3000 and (yd & cm).sum() > 0.5 * cm.sum(): yellow |= cm; cream &= ~cm
yellow = nd.binary_closing(yellow, iterations=2) & fg; cream = nd.binary_closing(cream, iterations=1) & fg & ~yellow
red = fg & ~cream & ~yellow
# red levels: seeded watershed on local-contrast shadow lines
L = 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
e = np.clip(0.5 + (L - nd.gaussian_filter(L, 12)) * 6, 0, 1)
cost = (255 * (1 - nd.gaussian_filter(e, 1.0))).astype(np.uint8); cost[~red] = 0
Y, X = np.indices(L.shape); disk = lambda cx, cy, r: ((X - cx) ** 2 + (Y - cy) ** 2 < r * r) & fg
mk = np.zeros(L.shape, np.int16); mk[~fg] = 1
mk[disk(900, 330, 40) | disk(700, 600, 30) | disk(1200, 600, 30) | disk(300, 280, 20) | disk(1500, 280, 20) | disk(900, 120, 20)] = 2
mk[disk(80, 630, 25) | disk(330, 790, 15) | disk(1690, 640, 25) | disk(1450, 790, 15)] = 3
mk[disk(222, 600, 10)] = 5
lev = nd.watershed_ift(cost, mk)
# yellow split
Ly, ny = nd.label(yellow); Sy = nd.sum(yellow, Ly, range(1, ny + 1))
big = Ly == (np.argmax(Sy) + 1)
cx, cyv, th = [], [], []
for x in range(275, 1040):
    r = np.nonzero(big[:, x])[0]
    if not len(r): continue
    run = [r[0]]
    for q in r[1:]:
        if q == run[-1] + 1: run.append(q)
        else: break
    cx.append(x); cyv.append((run[0] + run[-1]) / 2); th.append(len(run))
cf = np.polyfit(cx, cyv, 3); T = np.median(th)
border = big & (np.abs(Y - np.polyval(cf, X)) <= T / 2 + 4) & (X <= 1075)          # border runs behind the stars; stop at big star left edge
stars = big & ~nd.binary_dilation(border, iterations=2)
stars = nd.binary_opening(stars, iterations=2)
ls, ns = nd.label(stars); ss = nd.sum(stars, ls, range(1, ns + 1)); stars = np.isin(ls, [k + 1 for k in range(ns) if ss[k] > 400])
border = big & ~stars
rim = np.zeros_like(yellow); ytext = np.zeros_like(yellow)
for k in range(ny):
    cm = Ly == k + 1
    if cm is big or Sy[k] < 300 or (cm & big).any(): continue
    ys = np.nonzero(cm)[0]
    (rim if ys.min() < 200 else ytext)[...] |= cm
cream = nd.binary_opening(cream, iterations=1); lc, nc = nd.label(cream); sc = nd.sum(cream, lc, range(1, nc + 1)); cream = np.isin(lc, [k + 1 for k in range(nc) if sc[k] > 200])
np.savez_compressed(P + r"\Work\ribbon2d.npz", fg=fg, panel=(lev == 2), back=(lev == 3), curl=(lev == 5), cream=cream, ytext=ytext, rim=rim, border=border, stars=stars)
col = {"back": [70, 110, 230], "panel": [200, 30, 50], "curl": [255, 140, 0], "rim": [255, 230, 0], "border": [255, 200, 60], "ytext": [240, 190, 0], "stars": [150, 255, 80], "cream": [245, 235, 210]}
D = dict(panel=lev == 2, back=lev == 3, curl=lev == 5, cream=cream, ytext=ytext, rim=rim, border=border, stars=stars)
out = np.full(L.shape + (3,), 40, np.uint8)
for k in ("back", "panel", "curl", "rim", "border", "ytext", "stars", "cream"): out[D[k]] = col[k]
Image.fromarray(out).save(P + r"\Renders\2026-12-09_banner-gold\ribbon2d_classes.png")
print({k: int(v.sum()) for k, v in D.items()}, "border poly", np.round(cf, 6), "T", T)
