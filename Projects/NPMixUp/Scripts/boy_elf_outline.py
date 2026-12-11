"""NP6_Elf outlines (system Python): silhouette -> Work/boy_elf_sil.wkt (backing border), back 2 mm section -> Work/boy_elf_foot.wkt (pocket). World x/z."""
import numpy as np, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; d = np.load(W + "boy_elf_world.npz"); V, T = d["V"], d["T"].astype(np.int64)
def section(c):
    s = V[:, 1] > c; q = s[T]; n = q.sum(1); tr = T[(n == 1) | (n == 2)]; s = s[tr]
    pts, seg = {}, []
    odd = np.where(s.sum(1) == 1, s.argmax(1), (~s).argmax(1)); r = np.arange(len(tr)); a = tr[r, odd]; b = tr[r, (odd + 1) % 3]; e = tr[r, (odd + 2) % 3]
    def P(i, j): lo, hi = np.minimum(i, j), np.maximum(i, j); t = (c - V[lo, 1]) / (V[hi, 1] - V[lo, 1]); return lo * len(V) + hi, (V[lo] + (V[hi] - V[lo]) * t[:, None])[:, [0, 2]]
    k1, p1 = P(a, b); k2, p2 = P(a, e); adj = {}
    for x, y, p, w in zip(k1, k2, p1, p2): adj.setdefault(x, []).append(y); adj.setdefault(y, []).append(x); pts[x] = p; pts[y] = w
    out, seen = [], set()
    for st in adj:
        if st in seen: continue
        loop, cur = [], st
        while cur is not None: seen.add(cur); loop.append(pts[cur]); cur = next((z for z in adj[cur] if z not in seen), None)
        if len(loop) > 3: out.append(Polygon(loop).buffer(0))
    g = Polygon()
    for p in sorted(out, key=lambda p: -p.area): g = g.symmetric_difference(p)
    return g.buffer(0)
y1 = V[:, 1].max(); y0 = V[:, 1].min()
foot = unary_union([section(y) for y in np.linspace(y1 - 0.02, y1 - 2.0, 9)]).buffer(0.02).simplify(0.01)
sil = unary_union([foot] + [section(y) for y in np.arange(y1 - 2.3, y0, -0.35)])
sil = sil.buffer(0.1).buffer(-0.1); sil = max(getattr(sil, "geoms", [sil]), key=lambda p: p.area); foot = unary_union([p for p in getattr(foot, "geoms", [foot]) if p.area > 0.3])
foot = foot.buffer(0.4).buffer(-0.4)      # no < 0.8 mm backing slivers between two pocket edges (ear / hat)
print("sil", [round(v, 1) for v in sil.bounds], round(sil.area), "holes", [round(Polygon(i).area, 1) for i in sil.interiors])
print("foot", foot.geom_type, round(foot.area), "pieces", [round(p.area, 1) for p in getattr(foot, "geoms", [foot])], "overhang past foot mm2", round(sil.difference(foot).area, 1))
open(W + "boy_elf_sil.wkt", "w").write(sil.wkt); open(W + "boy_elf_foot.wkt", "w").write(foot.wkt)
