"""Cog outlines (system Python), world x/z.  trim: Work/machine_sil.wkt + GAP -> Work/cog_trim.json = room for the cog.  final: Work/cog_clipped.npz (cog after the RibbonClip) -> Work/cog_sil.wkt, cog_foot.wkt (read by machine_outline.py final)."""
import sys, json, numpy as np, shapely
from shapely import wkt
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; GAP = .5; J = json.load(open(W + "../Scripts/placement.json"))["cog"]
if sys.argv[1] == "trim":
    m = wkt.loads(open(W + "machine_sil.wkt").read()); m = unary_union([Polygon(p.exterior) for p in getattr(m, "geoms", [m])]).buffer(GAP)
    g = box(120, 30, 240, 140).difference(m)
    for b in J["drop"]: g = g.difference(Polygon(b))                                 # scraps left of the hub: polygons x, z
    g = g.buffer(-.6).buffer(.6).simplify(.01); P = []
    for p in getattr(g, "geoms", [g]):
        if p.area < 50: continue
        p = shapely.segmentize(p, .5); P.append({"tris": [list(q.exterior.coords)[:3] for q in shapely.constrained_delaunay_triangles(p).geoms], "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    json.dump(P, open(W + "cog_trim.json", "w")); print("room pieces", len(P))
else:
    d = np.load(W + "cog_clipped.npz"); V, T = d["V"], d["T"]
    def shadow(k): t = V[T[k]][:, :, [0, 2]]; p, q = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; a = np.abs(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]); return unary_union(shapely.polygons(t[a > 1e-7]).tolist()).buffer(.01).buffer(-.01)
    Y = V[T][:, :, 1]; n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    foot = shadow((Y > -71.0).any(1) | (Y > -69.01).all(1)); sil = shadow(n[:, 1] < 0).union(foot)
    for k, g in (("sil", sil), ("foot", foot)): print(k, [round(v, 1) for v in g.bounds], "pieces", [round(p.area, 1) for p in getattr(g, "geoms", [g])], "holes", [round(Polygon(i).area, 1) for p in getattr(g, "geoms", [g]) for i in p.interiors]); open(W + f"cog_{k}.wkt", "w").write(g.simplify(.005).wkt)
