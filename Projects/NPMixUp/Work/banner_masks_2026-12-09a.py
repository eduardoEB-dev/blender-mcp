"""Banner masks (from depth map of source Trophy2, front view, 0.2 mm) -> prism meshes JSON for Blender.
Source frame: x right, z up, view +y. Prism polygon in (x,z), extruded y0..y1."""
import json, sys, numpy as np, shapely
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from scipy import ndimage as nd
import contourpy
W = r"G:\Blender\blender-mcp\Projects\NPMixUp\Work"
st, X0, Z0, NZ = 0.2, 74.0, 7.0, 755
m = np.load(W + r"\m2.npy"); lab = np.load(W + r"\raised_lab.npy"); bg = np.load(W + r"\bg.npy")
sys.path.insert(0, r"G:\Blender\blender-mcp\Projects\NPMixUp\Scripts")
from banner_extras import extras
H = -np.flipud(np.load(W + r"\depth_full.npy"))
m_orig = m.copy(); m, EXTRA = extras(m, H, lab)   # 2026-12-09: top streaks, bottom border, lower swoosh (swoosh added to outline)
CREAM = [1, 2, 3, 4, 6, 7, 9, 10, 11, 12, 13, 14]
YELLOW = [15, 16, 17, 18, 24]
CUT_H = 19.3            # banner back plane (h = -y)
def polys(mask, simp=0.06):
    f = nd.gaussian_filter(mask.astype(float), 0.8)
    gen = contourpy.contour_generator(z=np.pad(f, 2), fill_type="OuterOffset")
    out = []
    pts_l, offs_l = gen.filled(0.5, 2.0)
    for pts, offs in zip(pts_l, offs_l):
        rings = [pts[offs[k]:offs[k + 1]] for k in range(len(offs) - 1)]
        conv = lambda a: [(X0 + (c - 2) * st, Z0 + (NZ - 1 - (r - 2)) * st) for c, r in a]
        p = Polygon(conv(rings[0]), [conv(r) for r in rings[1:]]).buffer(0).simplify(simp)
        if p.area > 0.5: out.append(p)
    return unary_union(out)
def tri(g):
    res = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty: continue
        V, F = [], []
        p = shapely.segmentize(p, 0.5); tris = shapely.constrained_delaunay_triangles(p)
        res.append({"tris": [list(t.exterior.coords)[:3] for t in tris.geoms],
                    "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    return res
out = {"outline": {"y0": -45.0, "y1": -CUT_H, "polys": tri(polys(m))}, "parts": {}}
for name, ids in (("cream", CREAM), ("yellow", YELLOW)):
    items = []
    for i in ids:
        cm = lab == i
        if i == 9:  # right snowflake merged with ribbon curl: keep disk around snowflake (mirror of left one, 12 mm wide)
            R_, C_ = np.indices(cm.shape); x_ = X0 + C_ * st; z_ = Z0 + (NZ - 1 - R_) * st
            cm &= (x_ - 191.4) ** 2 + (z_ - 63.4) ** 2 <= 6.4 ** 2
        cm = nd.binary_dilation(cm, iterations=1) & m_orig
        lvl = float(np.median(bg[cm]))                 # local banner surface height under feature
        if i == 15: lvl = 21.0                         # Mix- + swoosh + big star: star sits low, colour it to its base
        items.append({"id": i, "y0": -45.0, "y1": -(lvl - 0.6), "polys": tri(polys(cm, 0.04))})
        print(name, i, "surface h", round(lvl, 2), "area mm2", round(cm.sum() * st * st, 1))
    if name == "yellow":
        for k, (cm, lvl) in enumerate(EXTRA):
            items.append({"id": 100 + k, "y0": -45.0, "y1": -(lvl - 0.6), "polys": tri(polys(cm, 0.04))})
            print("yellow extra", 100 + k, "surface h", round(lvl, 2), "area mm2", round(cm.sum() * st * st, 1))
    out["parts"][name] = items
json.dump(out, open(W + r"\banner_prisms.json", "w"))
print("outline area", round(polys(m).area, 1))
