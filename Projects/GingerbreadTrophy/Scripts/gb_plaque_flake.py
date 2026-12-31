"""PLAQUE step 1 (python -I): NPMixUp55 snowflake (left flake of NamePlate55_Text_Lily.stl) scaled to H tall, arms thickened +D/side
(~0.38 = 2 lines of a 0.2 nozzle), centred on 0,0 -> Work/gb_flake.json (triangles of the 2D shape + outline rings). gb_plaque.py puts it between JRES and 2026."""
import numpy as np, json, shapely
from shapely import affinity as A
from shapely.ops import unary_union
H, D = 3.4, 0.04                       # user: snowflake; +0.04/side keeps the branch gaps open (0.085 closed them), arms ~0.38
b = open("G:/Blender/blender-mcp/Projects/NPMixUp/STL/Size55/NamePlates/NamePlate55_Text_Lily.stl", "rb").read(); n = np.frombuffer(b[80:84], "<u4")[0]
t = np.frombuffer(b[84:84 + n * 50], np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3, 3).astype(float)
t = t[(t[:, :, 2] > 1.41).all(1) & (t[:, :, 0] < -18.6).all(1)]
G = unary_union([shapely.Polygon(x[:, :2]).buffer(1e-4) for x in t]); x0, y0, x1, y1 = G.bounds
G = A.translate(G, -(x0 + x1) / 2, -(y0 + y1) / 2); s = H / (y1 - y0); G = A.scale(G, s, s, origin=(0, 0))
d = D
G = shapely.set_precision(G.buffer(d).simplify(0.004), 1e-4); G = shapely.geometry.polygon.orient(G)
tri = [np.array(q.exterior.coords)[:3].tolist() for q in shapely.constrained_delaunay_triangles(G).geoms]
json.dump(dict(tris=tri, rings=[list(G.exterior.coords)] + [list(r.coords) for r in G.interiors], size=[round(v, 3) for v in np.ptp(np.array(G.exterior.coords), 0)]), open("G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Work/gb_flake.json", "w"))
print(f"FLAKE scale {s:.3f} thicken {d:.3f} size {np.ptp(np.array(G.exterior.coords), 0).round(2).tolist()} holes {len(G.interiors)} tris {len(tri)}")
