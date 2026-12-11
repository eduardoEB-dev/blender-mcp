"""Ribbon from SVG outlines (2026-12-09), system Python: SVG/Ribbon/Drafts/Ribbon_v1/Ribbon_*.svg -> Work/ribbon_svg.json + 2D preview.
Replaces the image-mask pipeline of ribbon_v2.py (same JSON layout, same layer heights). Snowflakes dropped (user adds them in Bambu).
Run: python -I G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/ribbon_svg.py"""
import os, re, json, numpy as np, shapely
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
P = "G:/Blender/blender-mcp/Projects/NPMixUp"
SVG = P + "/SVG/Ribbon/Drafts/Ribbon_v1"
OUT = P + "/Renders/2026-12-09_ribbon-v2"; os.makedirs(OUT, exist_ok=True)
LEV = dict(back=3.0, panel=5.0)                 # red levels, mm from flat back
INL = dict(rim=(4.4, 6.0), border=(2.4, 6.0), ytext=(4.4, 7.0), cream=(4.4, 7.0))   # layer 2.5 = 6.0 (gold rims, border), layer 3 = 7.0 (text)
STAR_H, SWOOSH_H = 7.0, 6.0
BEV = dict(back=1.5, panel=1.5, rim=0.6, border=0.8, ytext=0.5, cream=0.5, stars=1.0, swoosh=0.5)
VH = 59.8204; CX = 57.9                         # svg viewBox height; x centre of the tails (0.4 .. 115.4)
RS = 1.325                                      # ribbon scale (user pick S133, 2026-12-09): 115 -> 152 mm wide; depths/bevels unchanged

def rings(name):
    d = re.search(r' d="([^"]+)"', open(f"{SVG}/Ribbon_{name}.svg").read()).group(1)
    out = []
    for s in re.split(r"(?=M )", d.strip()):
        p = [((float(x) - CX) * RS, (VH - float(y)) * RS) for x, y in re.findall(r"[ML] ([\d.\-]+) ([\d.\-]+)", s)]
        if len(p) > 2: out.append(Polygon(p).buffer(0))
    return out
def evenodd(rs):
    g = Polygon()
    for r in rs: g = g.symmetric_difference(r)
    return g
def parts(g): return [q for q in getattr(g, "geoms", [g]) if not q.is_empty]
sm = lambda g, r: g.buffer(-r, join_style=1).buffer(2 * r, join_style=1).buffer(-r, join_style=1)   # round off blips + nicks

red = rings("Red"); panel_p = max(red, key=lambda q: q.area)                       # outer ring only; inlays cut their own holes
tails = unary_union(rings("BackRed"))
star = unary_union(rings("Star")); swoosh = unary_union(rings("Swoosh"))
FACET_E, FACET_K = 6.3, 0.17                      # faceted stars: edge height, apex rise = K * tip radius (peak in the middle, ridges to the tips)
def star10(g):
    """sharp 10-point star from a traced outline: 5 tips = radius maxima, 5 inner corners = radius minima between them"""
    v = np.asarray(g.exterior.coords)[:-1]; c = np.asarray(g.centroid.coords[0]); d = v - c
    r = np.hypot(d[:, 0], d[:, 1]); a = np.arctan2(d[:, 1], d[:, 0]); tips = []
    for _ in range(5):
        ok = np.ones(len(v), bool)
        for t in tips: ok &= np.abs(np.angle(np.exp(1j * (a - a[t])))) > np.pi / 5
        tips.append(int(np.argmax(np.where(ok, r, -1))))
    tips.sort(key=lambda t: a[t]); pts = []
    for i, t in enumerate(tips):
        t2 = tips[(i + 1) % 5]; da = np.angle(np.exp(1j * (a - a[t]))) % (2 * np.pi); span = np.angle(np.exp(1j * (a[t2] - a[t]))) % (2 * np.pi)
        m = (da > 0.05) & (da < span - 0.05); pts += [v[t], v[np.flatnonzero(m)[np.argmin(r[m])]]]
    return Polygon(pts)
def facet(g):
    v = np.asarray(g.exterior.coords)[:-1]; c = np.asarray(g.centroid.coords[0]); R = np.hypot(*(v[::2] - c).T).max() if False else max(np.hypot(*(p - c)) for p in v)
    return {"pts": v.tolist(), "c": c.tolist(), "e": FACET_E, "a": round(FACET_E + FACET_K * R, 3)}
star = star10(star)
pv = np.asarray(panel_p.exterior.coords)[:-1]; near = shapely.distance(shapely.points(pv), star.boundary) < 0.4
panel_p = Polygon(pv[~near]).buffer(0)                                            # svg red is cut around the star: drop those points -> edge runs straight behind it
gold = evenodd(rings("Gold")); cream = evenodd(rings("Cream"))
RIMZ = shapely.affinity.scale(box(-60, VH - 23.5, -29, 60).union(box(29, VH - 23.5, 60, 60)), RS, RS, origin=(0, 0))           # top wings (svg y < 23.5, outer x)
rim = unary_union([q for q in parts(gold) if q.intersects(RIMZ) and q.centroid.y > (VH - 23.5) * RS])
ytext = gold.difference(rim)
SNOWZ = shapely.affinity.scale(box(-60, 0, -36, 60).union(box(36, 0, 60, 60)), RS, RS, origin=(0, 0))                             # snowflakes sit at |x| > 36
ctext = unary_union([q for q in parts(cream) if not SNOWZ.contains(q.centroid)])

outline = unary_union([panel_p, tails, rim, swoosh.difference(star)]).buffer(1.5, join_style=1).buffer(-1.5, join_style=1)   # close tail/panel dimples
outline = sm(outline, 0.5); panel_p = sm(panel_p, 0.5).intersection(outline)
pocket = star.buffer(0.15, join_style=2)
inl = dict(rim=rim, border=swoosh, ytext=ytext, cream=ctext)
for k in ("ytext", "cream"): inl[k] = inl[k].intersection(panel_p).difference(pocket)
for k in ("rim", "border"): inl[k] = inl[k].intersection(outline).difference(pocket)
swo = Polygon()
# small star + its swoosh (user SVG, units = px of the v1 image): image px -> ribbon mm, then shifted so it keeps its place next to the big star
SS = P + "/SVG/Bottom Star and Swoosh/Bottom Star and Swoosh.svg"
SPX, IMG0, SVG0, OFF_IMG, BIGD = 0.0712388, (40, 49), (0.4, 0.4), (504, 693), (1.71, 0.66)
def ss_layer(gid):
    t = open(SS).read(); d = re.search(r'<g id="%s".*?<path[^>]* d="([^"]+)"' % gid, t, re.S).group(1); out = []
    for seg in re.split(r"(?=M )", d.strip()):
        pts = [(((float(x) + OFF_IMG[0] - IMG0[0]) * SPX + SVG0[0] + BIGD[0] - CX) * RS, (VH - ((float(y) + OFF_IMG[1] - IMG0[1]) * SPX + SVG0[1] + BIGD[1])) * RS)
               for x, y in re.findall(r"[ML] ([\d.\-]+),?\s*([\d.\-]+)", seg)]
        if len(pts) > 2: out.append(Polygon(pts).buffer(0))
    return unary_union(out)
sstar_full = star10(ss_layer("star")); sstar = sstar_full.difference(pocket); sswoosh = ss_layer("swoosh").difference(sstar_full.buffer(0.01)).difference(pocket)
print("SMALL star", round(sstar.area, 1), "swoosh", round(sswoosh.area, 1), "| overlap red", round(sswoosh.union(sstar).intersection(outline).area, 1),
      "border", round(sswoosh.union(sstar).intersection(inl["border"]).area, 1))

def tri(g):
    res = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.area < 0.05 or p.geom_type != "Polygon": continue
        p = shapely.segmentize(p, 0.6); t = shapely.constrained_delaunay_triangles(p)
        res.append({"tris": [list(q.exterior.coords)[:3] for q in t.geoms],
                    "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    return res
NSTEP = 8                                       # rounded front edge = stacked inset prisms, quarter-circle profile
def steps(g, d, w):
    """[(top height, polys)]: step k = g inset by the profile at angle a(k-1), up to the height at a(k) (outer envelope)"""
    out = []
    for k in range(1, NSTEP + 1):
        a0, a1 = (k - 1) * np.pi / (2 * NSTEP), k * np.pi / (2 * NSTEP)
        i0 = w - w * np.cos(a0); h = d - w + w * np.sin(a1)
        q = g.buffer(-i0, join_style=1, quad_segs=4).simplify(0.01) if i0 > 1e-6 else g
        if q.is_empty or q.area < 0.05: break
        out.append({"h": round(h, 4), "polys": tri(q)})
    return out
J = {"bevel": BEV, "nstep": NSTEP,
     "red": [{"name": "back", "d": LEV["back"], "polys": tri(outline), "steps": steps(outline, LEV["back"], BEV["back"])},
             {"name": "panel", "d": LEV["panel"], "polys": tri(panel_p), "steps": steps(panel_p, LEV["panel"], BEV["panel"])}],
     "inlays": [{"name": k, "d0": a_, "d1": b_, "polys": tri(inl[k]), "steps": steps(inl[k], b_, BEV[k])} for k, (a_, b_) in INL.items()],
     "pocket": tri(pocket), "stars": {"d": STAR_H, "polys": tri(star), "steps": steps(star, STAR_H, BEV["stars"]), "facet": facet(star)}, "swoosh": {"d": SWOOSH_H, "polys": tri(swo)},
     "small": {"star": {"d": STAR_H, "polys": tri(sstar), "steps": steps(sstar, STAR_H, BEV["stars"]), "facet": facet(sstar_full)},
               "swoosh": {"d": SWOOSH_H, "polys": tri(sswoosh), "steps": steps(sswoosh, SWOOSH_H, BEV["swoosh"])}}}
json.dump(J, open(P + "/Work/ribbon_svg.json", "w"))
sil = unary_union([outline, star, sstar_full, sswoosh]); open(P + "/Work/ribbon_silhouette.wkt", "w").write(sil.wkt)   # for the backing
b = sil.bounds
print("DONE size", round(b[2] - b[0], 1), "x", round(b[3] - b[1], 1), "mm |", {k: round(v.area, 1) for k, v in dict(outline=outline, panel=panel_p, star=star, **inl).items()})

# ---------- 2D shaded preview (check before building) ----------
def rast(g, shape):
    img = Image.new("L", (shape[1], shape[0]), 0); d = ImageDraw.Draw(img)
    for q in getattr(g, "geoms", [g]):
        if q.geom_type != "Polygon": continue
        d.polygon(list(q.exterior.coords), fill=255)
        for h_ in q.interiors: d.polygon(list(h_.coords), fill=0)
    return np.asarray(img) > 127
RES = 0.08
mnx, mny, mxx, mxy = b; Wp, Hp = int((mxx - mnx) / RES) + 20, int((mxy - mny) / RES) + 20
tomap = lambda g: shapely.transform(g, lambda xy: np.c_[(xy[:, 0] - mnx) / RES + 10, (mxy - xy[:, 1]) / RES + 10])
layers = [("back", outline, LEV["back"], (200, 25, 40)), ("panel", panel_p, LEV["panel"], (215, 30, 45)), ("rim", inl["rim"], INL["rim"][1], (250, 205, 20)),
          ("border", inl["border"], INL["border"][1], (250, 205, 20)), ("ytext", inl["ytext"], INL["ytext"][1], (250, 210, 0)),
          ("cream", inl["cream"], INL["cream"][1], (245, 235, 215)), ("swoosh", sswoosh, SWOOSH_H, (242, 186, 18)), ("facet", sstar, sstar_full, (255, 212, 43)), ("facet", star, star, (255, 215, 30))]
Hm = np.full((Hp, Wp), -1.0); Cm = np.zeros((Hp, Wp, 3))
for name, g, d, colr in layers:
    if g.is_empty: continue
    if name == "facet":                                    # faceted star: plane height per (centre, v_i, v_i+1) triangle
        F = facet(d); V = np.asarray(F["pts"]); c = np.asarray(F["c"]); clip = rast(tomap(g), (Hp, Wp))
        for i in range(len(V)):
            tri3 = Polygon([c, V[i], V[(i + 1) % len(V)]]); m = rast(tomap(tri3), (Hp, Wp)) & clip
            P3 = np.array([[c[0], c[1], F["a"]], [*V[i], F["e"]], [*V[(i + 1) % len(V)], F["e"]]]); nrm = np.cross(P3[1] - P3[0], P3[2] - P3[0])
            yy, xx = np.nonzero(m); wx = (xx - 10) * RES + mnx; wy = mxy - (yy - 10) * RES
            h = P3[0, 2] - (nrm[0] * (wx - P3[0, 0]) + nrm[1] * (wy - P3[0, 1])) / nrm[2]
            top = h >= Hm[yy, xx]; Hm[yy[top], xx[top]] = h[top]; Cm[yy[top], xx[top]] = colr
        continue
    m = rast(tomap(g), (Hp, Wp))
    if not m.any(): continue
    w = BEV[name]; dist = nd.distance_transform_edt(m) * RES
    h = d - w + np.sqrt(np.clip(w * w - (w - np.minimum(dist, w)) ** 2, 0, None))
    top = m & (h >= Hm); Hm[top] = h[top]; Cm[top] = colr
gy, gx = np.gradient(np.where(Hm < 0, 0, Hm), RES); n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
L_ = np.array([-0.5, 0.6, 0.62]); L_ /= np.linalg.norm(L_); sh = np.clip(n @ L_, 0, 1) * 0.75 + 0.3
img = np.clip(Cm * sh[..., None], 0, 255); img[Hm < 0] = 45
Image.fromarray(img.astype(np.uint8)).save(OUT + "/svg_preview.png")
print("PREVIEW", OUT + "/svg_preview.png")
