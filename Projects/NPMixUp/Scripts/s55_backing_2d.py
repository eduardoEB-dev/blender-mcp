"""55 % backings, outlines: full-size backing cut into (x, z) sections, x 0.55, real gaps kept (pocket 0.2, base 0.3), tab 55 x 4 x 6 for the s55 base slot -> Work/s55_backing.json. python -I"""
import json, numpy as np, shapely
from shapely.affinity import scale
from shapely.geometry import box, Polygon, Point
from shapely.ops import polygonize, unary_union
W = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; K = .55; CX, ZT = 112.75 * K, 22.614 * K
FRONT, FLOOR, BACK = -71 * K, -69 * K, -71 * K + 4.0; BEV = .6; NUB = (1.0, .6)                     # y levels (4.0 thick, pocket 1.1); nub d2 x 0.6 in the parts' d2.475 holes
def section(V, T, y, solid=False):
    a = V[T]; d = a[:, :, 1] - y; s = (d > 0).sum(1); k = (s == 1) | (s == 2); a, d = a[k], d[k]; seg = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        m = (d[:, i] > 0) != (d[:, j] > 0); t = np.where(m, d[:, i] / np.where(m, d[:, i] - d[:, j], 1), np.nan); seg.append(a[:, i] + t[:, None] * (a[:, j] - a[:, i]))
    P = np.stack(seg, 1)[:, :, [0, 2]]; L = []
    for p in P:
        q = np.round(p[~np.isnan(p[:, 0])], 4)
        if len(q) == 2 and np.hypot(*(q[0] - q[1])) > 1e-6: L.append(shapely.LineString(q))
    G = [g for g in polygonize(unary_union(L)) if g.area > .05]
    if not solid: return G
    A = np.array([l.coords[0] for l in L]); B_ = np.array([l.coords[-1] for l in L]); out = []                  # solid = odd number of walls to the left
    for g in G:
        x, z = np.array(g.representative_point().coords[0]) + 1.7e-6; m = (A[:, 1] > z) != (B_[:, 1] > z); xx = A[m, 0] + (z - A[m, 1]) / (B_[m, 1] - A[m, 1]) * (B_[m, 0] - A[m, 0])
        if (xx < x).sum() % 2: out.append(g)
    return out
def tri(g):
    res = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.area < .02: continue
        res.append({"tris": [list(q.exterior.coords)[:3] for q in shapely.constrained_delaunay_triangles(p).geoms], "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    return res
up = lambda g: scale(g, K, K, origin=(0, 0)); load = lambda f: (lambda q: (q["V"].astype("f8"), q["T"]))(np.load(W + f))
HW, NT, NS, NP, HH = 58.5, 59.5, 11.25, 2.55, 20.1; B = up(shapely.affinity.translate(Polygon([(-NT, 0), (NT, 0), (NT + NS, -HH), (NT + NS + NP, -HH), (NT + NS + NP, -26.8), (-NT - NS - NP, -26.8), (-NT - NS - NP, -HH), (-NT - NS, -HH)]), 112.75, 22.614))
N = json.load(open(W + "print_nubs.json")); J = {"y": [FRONT, FLOOR, BACK], "bev": BEV, "nub": NUB, "parts": {}}
for b in ("Girl", "Boy"):
    V, T = load(f"print_src_NP7_Backing_{b}.npz"); out = up(max(section(V, T, -65.5), key=lambda g: g.area)); land = unary_union([up(g) for g in section(V, T, -70.0, True)]); pocket = out.difference(land).buffer(-.03).buffer(.03 + .09, join_style=1)
    body = out.difference(box(CX - 60, 0, CX + 60, ZT + .3)) .union(out.intersection(box(0, 0, 300, ZT + .3)).difference(B.buffer(.3, join_style=2))); body = max(getattr(body, "geoms", [body]), key=lambda g: g.area).buffer(-.2).buffer(.2)
    tab = box(CX - 27.5, ZT - 6.0, CX + 27.5, ZT + .8); body = unary_union([body, tab]); body = Polygon(body.exterior).simplify(.005)
    rest = body.difference(pocket); keep = unary_union([g for g in getattr(rest.buffer(-.4).buffer(.4).intersection(rest), "geoms", [rest])  if g.area > 2.0]); pocket = body.buffer(.3).difference(keep).difference(body.exterior.buffer(.31).difference(pocket.buffer(.3))).buffer(-.05).buffer(.05).simplify(.005)
    steps = []                                                                                          # rounded front edge, tab stays square
    for k in range(1, 4):
        a0, a1 = (k - 1) * np.pi / 6, k * np.pi / 6; ins = BEV * (1 - np.cos(a0)); steps.append([FRONT + BEV - BEV * np.sin(a1), tri(unary_union([body.buffer(-ins, join_style=1), tab.intersection(box(0, 0, 300, ZT))]).simplify(.005) if ins else body)])
    nubs = [[p[0] * K, p[1] * K] for q in (f"Elf{b}", "Machine", "Cog", "Ribbon") for p in N[q]]
    assert all(pocket.contains(Point(p).buffer(NUB[0] + .2)) for p in nubs)
    J["parts"][b] = {"steps": steps, "pocket": tri(pocket), "nubs": nubs}; print(b, "size", np.round(np.ptp(np.array(body.exterior.coords), axis=0), 1), "pocket mm2", round(pocket.area), "narrowest rim", round(body.exterior.distance(pocket), 2), "gap to base", round(Polygon(body.difference(tab).buffer(-.01).geoms[0].exterior if hasattr(body.difference(tab).buffer(-.01), "geoms") else body.difference(tab).exterior).distance(B), 2))
    for p in (f"Elf{b}", "Machine", "Cog", "Ribbon_Red", "Ribbon_Gold"):                                 # fit of the real parts
        V, T = load(f"s55_{p}.npz"); bad = 0; gap = 9
        for y in (FLOOR - .05, FLOOR - .5, FRONT + .05):
            g = unary_union(section(V, T, y, True)); bad = max(bad, g.difference(pocket).area); gap = min(gap, pocket.boundary.distance(g)); w = g.difference(pocket); w.area > .01 and print("      y", round(y, 2), np.round(w.bounds, 1))
        print("   ", p, "outside the pocket mm2", round(bad, 3), "tightest gap", round(gap, 3))
json.dump(J, open(W + "s55_backing.json", "w"))
