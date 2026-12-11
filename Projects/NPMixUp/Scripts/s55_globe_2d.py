"""globe insert of the 55 % machine: outline (globe + stars + swoosh + white rim) from the front view map -> Work/s55_globe.json. python -I"""
import json, numpy as np, shapely
from scipy import ndimage as nd
from contourpy import contour_generator
from shapely.geometry import Polygon
from shapely.ops import unary_union
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; K = .55; GAP_IN, GAP_OUT, FLOOR_H = .05, .10, .96               # 0.15 between the parts per side; pocket floor = 6 layers of 0.16
q = np.load(W + "puzzle_map_Machine.npz"); C = q["C"]; nm = [str(s) for s in q["names"]]; px, x0, z0 = float(q["px"]), float(q["x0"]), float(q["z0"])
g = nd.binary_fill_holes(nd.binary_opening(C == nm.index("NP7_Globe"), iterations=2)); col = np.flatnonzero(g.any(0)); low = g[:, col].argmax(0).astype(float); ok = col < np.percentile(col, 88); w_ = np.ones(ok.sum(), bool)      # swoosh touches the gold collar: the collar's top edge = smooth curve under the purple
for _ in range(12): f = np.polyfit(col[ok][w_], low[ok][w_], 4); r = low[ok] - np.polyval(f, col[ok]); w_ = r < 2.5
print("collar edge fit: columns used", int(w_.sum()), "of", int(ok.sum()), "rest px", round(float(np.abs(r[w_]).max()), 1)); edge = np.full(C.shape[1], 1e9); edge[col[ok]] = np.polyval(f, col[ok]); top = np.where(g.any(0), C.shape[0] - 1 - g[::-1].argmax(0), -1); row = np.arange(C.shape[0])[:, None]
g |= (row >= edge) & (row <= top) & np.isin(C, [nm.index("NP5_Gold"), nm.index("NP5_White")]); g = nd.binary_fill_holes(nd.binary_opening(nd.binary_closing(g, iterations=4), iterations=6)); wh = C == nm.index("NP5_White"); m = g | (wh & (nd.distance_transform_edt(~g) * px < 1.75)); m = nd.binary_opening(nd.binary_closing(m, iterations=6), iterations=6); l, n = nd.label(m); m = l == 1 + np.argmax(np.bincount(l.ravel())[1:])
L = contour_generator(z=nd.gaussian_filter(m.astype("f4"), 2)).lines(.5); P = max((Polygon(c) for c in L if len(c) > 10), key=lambda p: p.area); P = shapely.affinity.translate(shapely.affinity.scale(P, px, px, origin=(0, 0)), x0, z0); P = shapely.affinity.scale(P, K, K, origin=(0, 0)).simplify(.01)
P = P.buffer(.35).buffer(-.7).buffer(.35)                                                              # no corner sharper than r 0.35 (0.4 nozzle pocket)
def tri(p): p = shapely.segmentize(p, .6); return [{"tris": [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(p).geoms], "rings": [list(p.exterior.coords)[:-1]]}]
a, b = P.buffer(-GAP_IN).simplify(.004), P.buffer(GAP_OUT).simplify(.004); json.dump({"insert": tri(a), "pocket": tri(b), "floor": FLOOR_H, "insert_wkt": a.wkt}, open(W + "s55_globe.json", "w"))
print("insert", np.round([a.bounds[2] - a.bounds[0], a.bounds[3] - a.bounds[1]], 2), "mm, area", round(a.area, 1), "gap", round(b.exterior.distance(a), 3))

from PIL import Image, ImageDraw
RGB = {"NP5_Green": (13, 138, 52), "NP5_Red": (207, 20, 34), "NP5_White": (245,) * 3, "NP5_Black": (16,) * 3, "NP5_Gold": (241, 181, 24), "NP5_Rim": (27, 42, 94), "NP7_Globe": (75, 46, 184)}; S = np.full((*C.shape, 3), 200, "u1")
for k, n_ in enumerate(nm):
    if n_ in RGB: S[C == k] = RGB[n_]
I = Image.fromarray(S[::-1].copy()); d = ImageDraw.Draw(I); pt = [((x / K - x0) / px, C.shape[0] - 1 - (z / K - z0) / px) for x, z in a.exterior.coords]; d.line(pt, fill=(0, 255, 255), width=4); X, Z = zip(*pt); I.crop((int(min(X)) - 60, int(min(Z)) - 60, int(max(X)) + 60, int(max(Z)) + 60)).save(W + "s55_globe_cut.png")
