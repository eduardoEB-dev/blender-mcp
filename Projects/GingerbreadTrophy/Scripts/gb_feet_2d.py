"""BASE step 1 (python -I): foot outlines of the boy body (print coords, feet on z 0) -> Work/gb_feet.json.
Pocket outline = union of the foot sections z 0.02..DEPTH (rounded foot edge is wider higher up) + GAP per side."""
import numpy as np, json, shapely
from shapely.ops import unary_union, polygonize
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"; DEPTH, GAP = 1.5, 0.15
b = open(P + "STL/Boy/Boy_Body.stl", "rb").read(); n = np.frombuffer(b[80:84], "<u4")[0]
T = np.frombuffer(b[84:84 + n * 50], np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))["v"].reshape(-1, 3, 3).astype(float)
T = T[T[:, :, 2].min(1) < DEPTH + 0.1]
def section(z0):
    t = T[(T[:, :, 2].min(1) <= z0) & (T[:, :, 2].max(1) >= z0)]; segs = []
    for tri in t:
        d = tri[:, 2] - z0; p = [tri[i] + d[i] / (d[i] - d[(i + 1) % 3]) * (tri[(i + 1) % 3] - tri[i]) for i in range(3) if (d[i] > 0) != (d[(i + 1) % 3] > 0)]
        if len(p) == 2: segs.append([tuple(p[0][:2].round(5)), tuple(p[1][:2].round(5))])
    return unary_union(list(polygonize(shapely.MultiLineString(segs))))
S = {z: section(z) for z in (0.02, 0.3, 0.6, 0.9, 1.2, 1.5)}
for z, g in S.items(): print(f"z {z:4.2f} parts {len(getattr(g, 'geoms', [g]))} area {g.area:7.1f} bounds {np.round(g.bounds, 2).tolist()}")
U = unary_union(list(S.values())).buffer(0.05).buffer(-0.05); pk = U.buffer(GAP, join_style=1).simplify(0.01)
print("pocket", len(pk.geoms), "area", round(pk.area, 1), "bounds", np.round(pk.bounds, 2).tolist())
json.dump(dict(depth=DEPTH, gap=GAP, pocket=[list(g.exterior.coords) for g in pk.geoms], foot=[list(g.exterior.coords) for g in getattr(S[0.02], "geoms", [S[0.02]])]), open(P + "Work/gb_feet.json", "w"))
