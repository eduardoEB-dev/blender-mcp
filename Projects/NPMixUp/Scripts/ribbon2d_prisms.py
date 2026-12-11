"""From-scratch ribbon: Work/ribbon2d.npz (ribbon2d.py) -> smooth polygons (mm) -> Work/ribbon2d_prisms.json for build_ribbon2d.py (Blender, no shapely).
Frame: x right, z up (image), front = -y. Depth d measured from flat back (y = -d). Width WIDTH mm.
Levels (mm from back): back ribbon 3.0, curl 3.8, panel 5.0; inlays (bottom->top): rim 4.4->5.6, border 2.4->6.2, text/snowflakes 4.4->6.4.
Stars+swoosh = own piece 0->7.0; red/inlays get a pocket = star outline + CLEAR."""
import json, numpy as np, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from scipy import ndimage as nd
import contourpy
P = r"G:\Blender\blender-mcp\Projects\NPMixUp"
D = np.load(P + r"\Work\ribbon2d.npz")
WIDTH, CLEAR = 115.0, 0.15
LEV = dict(back=3.0, curl=3.8, panel=5.0)
INL = dict(rim=(4.4, 5.6), border=(2.4, 6.2), ytext=(4.4, 6.4), cream=(4.4, 6.4))
STAR_H = 7.0
fg = D["fg"]; cols = np.nonzero(fg.any(0))[0]; rows = np.nonzero(fg.any(1))[0]
S = WIDTH / (cols.max() - cols.min() + 1); C0 = (cols.min() + cols.max()) / 2; R1 = rows.max()
def polys(mask, sig=1.5, simp=0.02):
    f = nd.gaussian_filter(mask.astype(float), sig)
    gen = contourpy.contour_generator(z=np.pad(f, 2), fill_type="OuterOffset")
    out = []
    pts_l, offs_l = gen.filled(0.5, 2.0)
    for pts, offs in zip(pts_l, offs_l):
        rings = [pts[offs[k]:offs[k + 1]] for k in range(len(offs) - 1)]
        conv = lambda a: [((c - 2 - C0) * S, (R1 - (r - 2)) * S) for c, r in a]
        p = Polygon(conv(rings[0]), [conv(r) for r in rings[1:]]).buffer(0).simplify(simp)
        if p.area > 0.3: out.append(p)
    return unary_union(out)
def tri(g):
    res = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.area < 0.05: continue
        p = shapely.segmentize(p, 0.6); t = shapely.constrained_delaunay_triangles(p)
        res.append({"tris": [list(q.exterior.coords)[:3] for q in t.geoms],
                    "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    return res
fgp = polys(fg)
up = D["panel"] | D["cream"] | D["ytext"] | D["rim"]
up = nd.binary_closing(up, iterations=3) & fg & ~D["back"] & ~D["curl"]
panel = polys(up); curl = polys(D["curl"])
star = polys(D["stars"], 1.2)
pocket = star.buffer(CLEAR, join_style=2)
inl = {k: polys(D[k], 1.2 if k in ("cream", "ytext") else 1.5).difference(pocket) for k in INL}
# keep inlays inside their support: rim/text on panel, border on whole ribbon
for k in ("rim", "ytext", "cream"): inl[k] = inl[k].intersection(panel)
inl["border"] = inl["border"].intersection(fgp)
J = {"scale_mm_per_px": S,
     "red": [{"name": "base", "d": LEV["back"], "polys": tri(fgp)},
             {"name": "curl", "d": LEV["curl"], "polys": tri(curl)},
             {"name": "panel", "d": LEV["panel"], "polys": tri(panel)}],
     "inlays": [{"name": k, "d0": a, "d1": b, "polys": tri(inl[k])} for k, (a, b) in INL.items()],
     "pocket": tri(pocket), "stars": {"d": STAR_H, "polys": tri(star)}}
json.dump(J, open(P + r"\Work\ribbon2d_prisms.json", "w"))
b = fgp.bounds
print("mm/px", round(S, 4), "size", round(b[2] - b[0], 1), "x", round(b[3] - b[1], 1),
      {k: round(v.area, 1) for k, v in dict(outline=fgp, panel=panel, curl=curl, star=star, **inl).items()})
