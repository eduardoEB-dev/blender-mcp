"""Gold filler for the 0.15 gaps round both stars (ribbon prints as ONE piece) -> Work/print_filler.json (world x/z prism). Run: python -I Scripts/print_filler.py"""
import json, numpy as np, shapely
from shapely import wkt
from shapely.geometry import Polygon
from shapely.ops import unary_union
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; J = json.load(open(W + "ribbon_svg.json")); D = json.load(open(W + "ribbon_deep_d17s.json"))
star = Polygon(J["stars"]["facet"]["pts"]); ss = Polygon(J["small"]["star"]["facet"]["pts"]); sil = wkt.loads(open(W + "ribbon_silhouette.wkt").read())
b = np.load(W + "print_src_NP3_Stars.npz")["V"]; dx, dz = b[:, 0].min() - star.bounds[0], b[:, 2].min() - star.bounds[1]
sw = unary_union([Polygon(p["rings"][0]) for p in J["small"]["swoosh"]["polys"]]); every = unary_union([sil, star, ss, sw])
F = every.buffer(.3).buffer(-.3).intersection(unary_union([star.buffer(.22, join_style=2).difference(star.buffer(-.4, join_style=2)), ss.buffer(.1, join_style=2).difference(ss.buffer(-.4, join_style=2))]))
F = F.buffer(-.02).buffer(.02).simplify(.005); F = shapely.transform(F, lambda q: q + (dx, dz)); P = [p for p in getattr(F, "geoms", [F]) if p.area > .05]
h = min(J["stars"]["facet"]["e"] + D["star"]["off"], J["small"]["star"]["facet"]["e"] + D["small"]["off"]) - .5
tri = lambda p: {"tris": [list(q.exterior.coords)[:3] for q in shapely.constrained_delaunay_triangles(p).geoms], "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]}
json.dump({"h": h, "polys": [tri(p) for p in P]}, open(W + "print_filler.json", "w")); print("shift", round(dx, 3), round(dz, 3), "filler", [round(p.area, 2) for p in P], "h", round(h, 2))
