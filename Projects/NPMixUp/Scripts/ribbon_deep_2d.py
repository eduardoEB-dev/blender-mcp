"""Deep ribbon, step 1 (system Python): Work/ribbon_svg.json outlines (unchanged) + edge / lip / dish shape MEASURED on Ribbon.glb (Work/ribbon_glb_hf.npz) -> Work/ribbon_deep_{NAME}.json for ribbon_deep_build.py.
Red panel height from the flat back = D(x,z) (bowed: deepest in the middle, lower at the sides + bottom) + GLB profile by distance to the panel edge. No wrinkles. Snowflakes = user SVG, cream, same height as the letters.
Run: python -I Scripts/ribbon_deep_2d.py NAME TOP SIDE BOT   (mm ABOVE THE NAVY: middle / loss at the sides / loss at the bottom)"""
import sys, json, numpy as np, shapely
from shapely.geometry import Polygon, MultiPoint
from shapely.ops import unary_union
import os; FLAT = os.environ.get("FLAT") == "1"   # FLAT=1 (user 2026-12-11): panel one flat level (no bow, no dish), round edge kept; letters / stars flat
P = "G:/Blender/blender-mcp/Projects/NPMixUp"; NAME = sys.argv[1]; TOP, SIDE, BOT = map(float, sys.argv[2:5]); SUNK = 2.0
TAIL = 5.5 + SUNK; KE = 1.35; PLATE = 2.0                          # tail face; GLB round edge enlarged KE (same shape); red plate under rims / border = hidden in the navy pocket
J = json.load(open(P + "/Work/ribbon_svg.json"))
geo = lambda polys: unary_union([Polygon(p["rings"][0], p["rings"][1:]).buffer(0) for p in polys])
outline, panel = geo(J["red"][0]["polys"]), geo(J["red"][1]["polys"]); I = {i["name"]: i for i in J["inlays"]}; G = {k: geo(v["polys"]) for k, v in I.items()}
star = geo(J["stars"]["polys"])
big = lambda g: max(getattr(g, "geoms", [g]), key=lambda q: q.area)
pillow = panel.union(G["border"].buffer(.02)).difference(G["rim"].buffer(.02)); pillow = big(pillow.buffer(-.4, join_style=1).buffer(.8, join_style=1).buffer(-.4, join_style=1)).intersection(outline)
pillow = Polygon(big(pillow).exterior)
def D(xy): x, z = np.asarray(xy, float).T; return SUNK + TOP + 0 * x if FLAT else SUNK + TOP - SIDE * (np.abs(x) / 75) ** 3 - BOT * np.clip((55 - z) / 45, 0, None) ** 2
# ---- GLB profile
d = np.load(P + "/Work/ribbon_glb_hf.npz"); H = d["H"]; x0, z0, r = float(d["x0"]), float(d["z0"]), float(d["res"])
bad = unary_union([G["cream"].buffer(3), G["ytext"].buffer(3), G["rim"].buffer(2.5), G["border"].buffer(2.5), star.buffer(3), shapely.Point(-56.5, 46.5).buffer(12), shapely.Point(58, 46).buffer(12)])
iz, ix = np.nonzero(H > 5); s = np.random.default_rng(1).choice(len(iz), 250000, replace=False); pt = np.c_[x0 + (ix[s] + .5) * r, z0 + (iz[s] + .5) * r]; hh = H[iz[s], ix[s]]
gp = shapely.points(pt); m = shapely.contains(pillow, gp) & ~shapely.contains(bad, gp); dist = shapely.distance(gp[m], pillow.exterior); hh = hh[m]
bins = np.arange(3, 30, 1.5); med = [(b + .75, float(np.median(hh[(dist >= b) & (dist < b + 1.5)])), int(((dist >= b) & (dist < b + 1.5)).sum())) for b in bins]
med = [(a, b) for a, b, n in med if n > 60]; print("GLB dish:", [(round(a, 1), round(b, 2)) for a, b in med])
E_P = np.array([4.30, 4.95, 5.38, 5.89, 6.31, 6.61, 6.84, 7.05, 7.21, 7.26, 7.32, 7.35, 7.36]); E_D = np.array([0, .1] + [.2 * k for k in range(1, 12)])          # GLB top edge, measured
E_T = np.array([2.58, 3.0, 3.38, 3.78, 3.97, 4.23, 4.39, 4.50, 4.63, 4.70, 4.74]); E_TD = np.arange(11) * .2                                                        # GLB tail edge
a = np.array([q[0] for q in med]); b = np.minimum.accumulate([min(q[1], 7.36) for q in med]); dd = np.arange(0, 45, .25); dish = np.interp(dd, np.r_[2.8, 4, a[1:]], np.r_[7.36, 7.34, b[1:]])
from scipy.ndimage import gaussian_filter1d
dish = gaussian_filter1d(dish, 6, mode="nearest") - 7.36; dish = np.where(dd < 3, 0, np.minimum(dish - np.interp(3, dd, dish), 0)); dish = gaussian_filter1d(dish, 3, mode="nearest")
fe = lambda t: KE * (np.interp(t / KE, E_D, E_P) - 7.36); fd = lambda t: 0 * np.asarray(t) if FLAT else np.interp(t, dd, dish)
hp = lambda xy: D(xy) + fe(shapely.distance(shapely.points(xy), pillow.exterior)) + fd(shapely.distance(shapely.points(xy), pillow.exterior))
hb = lambda xy: TAIL + KE * (np.interp(shapely.distance(shapely.points(xy), outline.boundary) / KE, E_TD, E_T) - 4.74)
print("dish max", round(float(dish.min()), 2))
def layer(g, hf, ds, grid, keep=None):
    """points + constraint edges: the outline and its inset curves, plus a grid inside"""
    pts, hs, ed = [], [], []
    def ring(c):
        c = c[:-1] if np.allclose(c[0], c[-1]) else c; n = sum(map(len, pts)); pts.append(c); ed.extend((n + i, n + (i + 1) % len(c)) for i in range(len(c)))
    for k, t in enumerate(ds):
        q = g if t == 0 else g.buffer(-t, join_style=1, quad_segs=6).simplify(.004)
        for p in getattr(q, "geoms", [q]):
            if p.is_empty or p.area < .3: continue
            for R in [p.exterior, *p.interiors]: ring(np.asarray(shapely.segmentize(shapely.LineString(R.coords), .5 if k else .4).coords))
    nc = sum(map(len, pts)); core = g.buffer(-ds[-1] - .3); b = g.bounds
    xx, zz = np.meshgrid(np.arange(b[0], b[2], grid), np.arange(b[1], b[3], grid)); xx[1::2] += grid / 2; q = np.c_[xx.ravel(), zz.ravel()]; pts.append(q[shapely.contains(core, shapely.points(q))])
    Q = np.vstack(pts)
    return {"pts": Q.round(5).tolist(), "h": hf(Q).round(5).tolist(), "edges": ed}
EP = [0, .06, .15, .3, .5, .75, 1.05, 1.4, 1.8, 2.25, 2.8, 3.5]; ET = [0, .12, .27, .5, .8, 1.15, 1.6, 2.1, 2.7]
R = outline.difference(pillow).buffer(-.04).buffer(.04, join_style=2).intersection(outline); R = unary_union([q for q in getattr(R, "geoms", [R]) if q.area > 1])
back = R.buffer(1.5).intersection(unary_union([R.buffer(.01).intersection(outline), pillow.buffer(-.06, join_style=2)])).buffer(0)           # tails + rim floor only, tucked 1.5 under the panel: no wall shared with it
back = unary_union([q for q in getattr(back, "geoms", [back]) if q.area > 1]); print("back pieces", [round(q.area) for q in getattr(back, "geoms", [back])]); out = {"back": layer(back, hb, ET, 1.5), "panel": layer(pillow, hp, EP, 1.0), "pocket": J["pocket"], "parts": {}}
def tri(g):
    res = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.area < .02 or p.geom_type != "Polygon": continue
        p = shapely.segmentize(p, .5); t = shapely.constrained_delaunay_triangles(p); res.append({"tris": [list(q.exterior.coords)[:3] for q in t.geoms], "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    return res
def snowflake():
    """user SVG (SVG/Snowflake/Snowflake.svg), centred, 1 mm high"""
    import re
    d = re.search(r' d="([^"]+)"', open(P + "/SVG/Snowflake/Snowflake.svg").read()).group(1); g = Polygon()
    for sub in re.split(r"(?=M)", d.strip()):
        pts = []
        for c, a in re.findall(r"([MLC])([^MLCZz]*)", sub):
            v = np.array(re.findall(r"-?[\d.]+", a), float).reshape(-1, 2)
            if c != "C": pts += list(v); continue
            for k in range(0, len(v), 3):
                q = [pts[-1], *v[k:k + 3]]; pts += [(1 - u) ** 3 * q[0] + 3 * (1 - u) ** 2 * u * q[1] + 3 * (1 - u) * u * u * q[2] + u ** 3 * q[3] for u in (.34, .67, 1)]
        if len(pts) > 2: g = g.symmetric_difference(Polygon(pts).buffer(0))
    b = g.bounds; h = b[3] - b[1]; return shapely.transform(g, lambda xy: np.c_[(xy[:, 0] - (b[0] + b[2]) / 2) / h, -(xy[:, 1] - (b[1] + b[3]) / 2) / h])
def rsteps(g, dd_, w, n=8):                                          # same rounded front edge as the letters (ribbon_svg.py steps)
    o = []
    for k in range(1, n + 1):
        i0 = w - w * np.cos((k - 1) * np.pi / (2 * n)); q = g.buffer(-i0, join_style=1, quad_segs=4).simplify(.01) if i0 > 1e-6 else g; o.append({"h": round(dd_ - w + w * np.sin(k * np.pi / (2 * n)), 4), "polys": tri(q)})
    return o
STAR_CH = 0.8
SNOW_GAP, SNOW_EDGE, SNOW_MAX = 1.3, 3.6, 18.5                        # mm to letters / to the panel edge (stay off the rounded lip) / max height
F0 = snowflake(); letters = unary_union([G["cream"], G["ytext"]]); room = pillow.buffer(-SNOW_EDGE).difference(letters.buffer(SNOW_GAP)); best = []
for cx, cz in ((-56.4, 47.1), (57.6, 46.9)):                          # GLB places; biggest size that fits near there
    b = (0,)
    for x in np.arange(cx - 5, cx + 5.01, .5):
        for z in np.arange(cz - 7, cz + 7.01, .5):
            lo, hi = b[0], SNOW_MAX
            fit = lambda h: room.contains(shapely.transform(F0, lambda xy: xy * h + (x, z)))
            if hi <= lo: hi = lo
            if lo and not fit(lo + .05): continue
            for _ in range(8):
                m_ = (lo + hi) / 2; lo, hi = (m_, hi) if fit(m_) else (lo, m_)
            if lo > b[0] + .03: b = (lo, x, z)
    best.append(b)
hs_ = min(b[0] for b in best); print("SNOWFLAKE fits (height, x, z)", [tuple(round(float(v), 1) for v in b) for b in best], "-> height", round(hs_, 1))
for b in best:
    g = shapely.transform(F0, lambda xy: xy * hs_ + b[1:]).simplify(.01); I["cream"]["polys"] += tri(g)
    for st_, q in zip(I["cream"]["steps"], rsteps(g, I["cream"]["d1"], J["bevel"]["cream"])): st_["polys"] += q["polys"]
    print("  flake area", round(g.area, 1), "to letters", round(g.distance(letters), 2), "to edge", round(g.distance(pillow.exterior), 2), "thinnest arm >= .8:", g.buffer(-.4).geom_type, round(g.buffer(-.4).buffer(.41).area / g.area, 2))
for k in ("cream", "ytext"):                                        # every letter = flat tile, tilted to the plane of the red under it: offset a + b x + c z
    its = []
    for p in I[k]["polys"]:
        g = Polygon(p["rings"][0], p["rings"][1:]).buffer(0); b = g.bounds; q = np.stack(np.meshgrid(np.linspace(b[0], b[2], 25), np.linspace(b[1], b[3], 25)), -1).reshape(-1, 2); q = q[shapely.contains(g.buffer(.3), shapely.points(q))]
        A = np.c_[np.ones(len(q)), q]; h = hp(q); c = np.linalg.lstsq(A, h - 5.0, rcond=None)[0]; e = h - 5 - A @ c; its.append({"p": p, "off": c.tolist()}); 
        if np.abs(e).max() > .35: print("  letter", k, [round(v) for v in g.centroid.coords[0]], "red under it off plane by", e.min().round(2), e.max().round(2))
    out["parts"][k] = {"off": [i["off"] for i in its], "polys": I[k]["polys"], "steps": I[k]["steps"], "d0": 5 - 1.2}
def wpts(g): return g
for k in ("rim", "border"):
    keep = outline.buffer(-.02).difference(G[k].buffer(.02))                  # red that must stay; the cutter runs .6 past the outline: no skin left on the outer wall
    cut = G[k].buffer(.6, join_style=2).difference(keep); cut = cut.buffer(-.03, join_style=2).buffer(.03, join_style=2).intersection(G[k].buffer(.6, join_style=2)); cut = cut.union(G[k]).buffer(.004).simplify(.003)
    cut = unary_union([q for q in getattr(cut, "geoms", [cut]) if q.area > .05])
    out["parts"][k] = {"cut": tri(cut), "steps": I[k]["steps"], "d0": PLATE}
c = np.asarray(star.centroid.coords); out["star"] = {"f": J["stars"]["facet"], "off": float(D(c)[0] - 5)}
ss = J["small"]; c2 = np.asarray([ss["star"]["facet"]["c"]]); out["small"] = {"f": ss["star"]["facet"], "off": float(D(c2)[0] - 5), "sw": ss["swoosh"]["steps"]}
out["D"] = [SUNK, TOP, 0 if FLAT else SIDE, 0 if FLAT else BOT]; out["flat"] = FLAT
if FLAT:                                                             # flat star = 45 deg chamfer, top at the old apex height
    sw_ = unary_union([Polygon(p["rings"][0], p["rings"][1:]).buffer(0) for p in J["small"]["swoosh"]["steps"][0]["polys"]]); gaps = []        # fused now -> close the old 0.15 star clearance + the swoosh end dip (user 2026-12-12: channel)
    stars_ = [Polygon(J["stars"]["facet"]["pts"]), Polygon(J["small"]["star"]["facet"]["pts"])]; U_ = unary_union([G["border"], sw_, *stars_]); C_ = U_.buffer(1.0, join_style=1).buffer(-1.0, join_style=1).difference(U_)
    gaps += [q for q in getattr(C_, "geoms", [C_]) if q.area > .02 and min(q.distance(t) for t in stars_) < .3 and min(q.distance(G["border"]), q.distance(sw_)) < .3]                          # closes every notch / sliver where swoosh + stars meet
    gaps += [g_.intersection(t.buffer(.7, join_style=2)) for g_ in (G["border"], sw_) for t in stars_]                                       # swoosh rounded edge beside a star: squared off, no groove
    gp_ = unary_union(gaps).buffer(.05, join_style=2); out["gapfill"] = tri(gp_); out["gap_h"] = 6.0 + float(D([[0, 0]])[0] - 5); print("gap fill", [round(q.area, 2) for q in getattr(gp_, "geoms", [gp_])], "top", out["gap_h"])
    for k, f in (("star", J["stars"]["facet"]), ("small", J["small"]["star"]["facet"])):
        g = Polygon(f["pts"]); q = g.buffer(-STAR_CH, join_style=2); out[k]["top"] = np.asarray(q.exterior.coords)[:-1].tolist(); out[k]["ch"] = STAR_CH; print(k, "star pts", len(f["pts"]), "top pts", len(out[k]["top"]), "e a", f["e"], f["a"])
json.dump(out, open(P + f"/Work/ribbon_deep_{NAME}.json", "w"))
print("rim outside panel", round(G["rim"].difference(panel).area / G["rim"].area, 2), "border", round(G["border"].difference(panel).area / G["border"].area, 2), "pillow", [round(v, 1) for v in pillow.bounds], round(pillow.area), "panel", round(panel.area), "| pts", len(out["back"]["pts"]), len(out["panel"]["pts"]))
for n, q in (("top middle", (0, 75)), ("top x-38", (-38, 68)), ("x-62 top", (-62, 58)), ("x47 top", (47, 62)), ("side", (-74, 50)), ("centre", (0, 45)), ("bottom", (0, 22)), ("star", c[0]), ("small star", c2[0])): print(f"  D above navy {n}: {D([q])[0] - SUNK:.1f}", end="")
print()
