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
_R, _C = np.indices(m.shape); m &= (Z0 + (NZ - 1 - _R) * st) >= 35.3   # drop strip under stars (base top lip, z<35.3 source)
# drop red slab round the stars below the panel (low body surface, not star/swoosh): stars sit on the green body like the design
_x, _z = X0 + _C * st, Z0 + (NZ - 1 - _R) * st
_keep = np.isin(lab, [15, 24])
for _cm, _ in EXTRA: _keep |= _cm
LOWZ = (_x > 120) & (_x < 182) & (_z < 46) & (H < 23.0)            # body surface round the stars (outline there = yellow shapes only)
m &= ~(LOWZ & ~_keep)
m = nd.binary_opening(m, iterations=1)
STARS = (lab == 24) | ((lab == 15) & (_z < 46))                   # keep source star surface (clean faceted stars) in banner_heightfield
_l, _n = nd.label(m); _s = nd.sum(m, _l, range(1, _n + 1)); print("outline islands (mm2)", sorted(np.round(_s * st * st, 1))[-5:])
BUF = 0.0       # colour prism = exact class polygon (walls of rebuilt text)
CLS = {"cream": [], "yellow": []}
TEXT = []   # text + stars polygons (ribbon field fills these flat)
TAKEN = [Polygon()]
def take(pg):   # colour prisms must not overlap (overlapping prisms in one joined cutter break the manifold boolean)
    e = pg.difference(TAKEN[0]).buffer(0); TAKEN[0] = unary_union([TAKEN[0], pg]); return e
CREAM = [1, 2, 3, 4, 6, 7, 9, 10, 11, 12, 13, 14]
YELLOW = [15, 16, 17, 18, 24]
CUT_H = 19.3            # banner back plane (h = -y)
def polys(mask, simp=0.06, sig=0.8):
    f = nd.gaussian_filter(mask.astype(float), sig)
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
out = {"parts": {}}
for name, ids in (("cream", CREAM), ("yellow", YELLOW)):
    items = []
    for i in ids:
        cm = lab == i
        if i == 9:  # right snowflake merged with ribbon curl: keep disk around snowflake (mirror of left one, 12 mm wide)
            R_, C_ = np.indices(cm.shape); x_ = X0 + C_ * st; z_ = Z0 + (NZ - 1 - R_) * st
            cm &= (x_ - 191.4) ** 2 + (z_ - 63.4) ** 2 <= 6.4 ** 2
        cm = nd.binary_dilation(cm, iterations=1) & m_orig
        lvl = float(np.median(bg[cm]))                 # local banner surface height under feature
        if i in (15, 24): lvl = 19.6                   # stars (+ Mix- on 15): yellow full depth, no red rim under the stars
        pg = polys(cm, 0.03, 0.8 if i in (15, 24) else 1.1); pg = take(pg); CLS[name].append(pg); TEXT.append(pg); items.append({"id": i, "y0": -45.0, "y1": -(lvl - 0.6), "polys": tri(pg)})
        print(name, i, "surface h", round(lvl, 2), "area mm2", round(cm.sum() * st * st, 1))
    if name == "yellow":
        # merge 4 mm chunks into connected groups (one prism each, deepest level) -> no seams between chunks
        allm = np.zeros_like(m)
        for cm, _ in EXTRA: allm |= cm
        glab, gn = nd.label(nd.binary_closing(allm, iterations=1))
        groups = []
        for g in range(1, gn + 1):
            gm = (glab == g) & nd.binary_dilation(allm, iterations=1)
            lv = min(l for cm, l in EXTRA if (cm & gm).any())
            if gm.sum() * st * st >= 0.5: groups.append((gm, lv))
        for k, (cm, lvl) in enumerate(groups):
            pg = polys(cm, 0.03, 1.1); pg = take(pg); CLS[name].append(pg); items.append({"id": 100 + k, "y0": -45.0, "y1": -(lvl - 0.6), "polys": tri(pg)})
            print("yellow extra", 100 + k, "surface h", round(lvl, 2), "area mm2", round(cm.sum() * st * st, 1))
    out["parts"][name] = items
# outline: banner minus low zone round the stars, plus every yellow shape (stars/swoosh/streak edges define the edge there)
OUT = unary_union([polys(m & ~nd.binary_dilation(LOWZ, iterations=3)), unary_union(CLS["yellow"])]).buffer(0)
OUT = unary_union([g for g in getattr(OUT, "geoms", [OUT]) if g.area > 1.0])
_U = OUT.difference(unary_union(CLS["yellow"] + CLS["cream"]))      # red-only slivers < 1 mm2 -> tall thin red fins; drop
_ext = unary_union([g.exterior for g in getattr(OUT, "geoms", [OUT])])   # only slivers on the outer edge (interior ones = pockets, keep)
_sl = [g for g in getattr(_U, "geoms", [_U]) if g.area < 1.0 and g.distance(_ext) < 0.03]
if _sl: OUT = OUT.difference(unary_union(_sl).buffer(0.02)).buffer(0); print("dropped red slivers", len(_sl))
out["outline"] = {"y0": -45.0, "y1": -CUT_H, "polys": tri(OUT)}
json.dump(out, open(W + r"\banner_prisms.json", "w"))
# ribbon only (2026-12-09): red ribbon edge, no swoosh/stars; panel bottom edge bridged under the big star (x149 z44.9 -> x172 z40.3)
_rib = m & ~nd.binary_dilation(LOWZ, iterations=3) & ~nd.binary_dilation(STARS & (_z < 46), iterations=2)
_zb = 44.9 + (np.clip(_x, 149, 172) - 149) * (40.3 - 44.9) / 23.0
_br = (_x >= 147) & (_x <= 177) & (_z >= _zb) & (_z < 50) & m_orig
_rib = nd.binary_opening(_rib | _br, iterations=1)
_l, _n = nd.label(_rib); _s = nd.sum(_rib, _l, range(1, _n + 1)); _rib = np.isin(_l, [k + 1 for k in range(_n) if _s[k] * st * st > 50])
RIB = polys(_rib, 0.03, 1.1)
json.dump({"y0": -45.0, "y1": -CUT_H, "polys": tri(RIB)}, open(W + "/ribbon_prism.json", "w"))   # for build_ribbon.py (Blender has no shapely)
import pickle   # class polygons (unbuffered) for banner_heightfield.py
pickle.dump({"outline": shapely.to_wkb(OUT), "stars": shapely.to_wkb(polys(STARS, 0.03, 0.8)), "ribbon": shapely.to_wkb(RIB), "text": shapely.to_wkb(unary_union(TEXT)), **{k: shapely.to_wkb(unary_union(v)) for k, v in CLS.items()}}, open(W + r"\banner_classes.pkl", "wb"))
print("outline area", round(OUT.area, 1), "pieces", len(getattr(OUT, "geoms", [OUT])))
