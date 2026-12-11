"""Elf Girl relief from SVG (2026-12-09), system Python: SVG/Elf Girl/Drafts/ElfGirl_v2 (+ relief details from the original image) -> Work/elf_svg.json + 2D preview.
Rules (user 2026-12-09): no black outlines (only eyes, mouth, brows black); peach merged into skin (nose bump, inner-ear dips = relief).
Outline lines between two regions -> given to the FRONT (higher) region; strokes inside one region (finger lines, lashes) -> shallow grooves.
Each colour region starts at d0 = just under its lowest visible neighbour edge; below that = one core part (fewer colour swaps per layer).
Run: python -I G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/elf_svg.py"""
import os, sys, json, numpy as np, shapely
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elf_regions import layer, parts, LJ, S, VW, VH
P = "G:/Blender/blender-mcp/Projects/NPMixUp"
OUT = P + "/Renders/2026-12-09_elf-girl"
COLOR_OF = {"Peach": "Skin"}                       # user: peach -> skin filament
POCKET = 2.0                                       # elf sits 2 mm deep in the backing: walls below this are hidden
GROOVE_D, GROOVE_W = 0.7, 0.6                      # interior strokes -> grooves (min width for the nozzle)
OPEN_R = 0.9                                       # outline reach when handing lines to the regions
# v2 (traced from the original). name: (point inside, mm y-up, top height mm from flat back, front-edge rounding mm)
R = {"hat": ((13.0, 56.2), 3.0, 1.0), "hat_fold": ((14.5, 48.6), 2.4, 0.6), "hat_fold_g": ((13.1, 48.6), 2.4, 0.6),
     "band": ((27.0, 50.8), 4.6, 1.0), "pompom": ((6.5, 37.2), 4.8, 2.0), "hair": ((26.6, 43.4), 5.6, 1.2), "ponytail": ((14.8, 19.8), 3.6, 1.2),
     "face": ((52.5, 35.3), 5.2, 1.5), "eye_L": ((39.0, 36.3), 5.4, 0.3), "eye_R": ((53.4, 40.2), 5.4, 0.3),
     "shine_L": ((39.1, 38.6), 5.8, 0.3), "shine_R": ((53.3, 42.5), 5.8, 0.3), "brow_L": ((32.0, 44.1), 5.7, 0.3), "brow_R": ((52.8, 49.0), 5.7, 0.3),
     "mouth": ((48.3, 29.2), 4.4, 0.3), "tongue": ((47.7, 26.4), 4.8, 0.4), "cuff_L": ((35.2, 17.7), 6.4, 0.8), "cuff_R": ((56.9, 18.6), 6.4, 0.8),
     "collar": ((48.8, 17.0), 5.4, 0.8), "collar_L": ((27.4, 21.6), 5.0, 0.8), "torso": ((41.1, 9.0), 5.0, 1.0),
     "arm_L": ((28.6, 9.7), 6.0, 1.2), "arm_R": ((59.3, 9.3), 6.0, 1.2), "button": ((46.8, 10.6), 5.8, 0.8)}
RCOL = {"hat_fold": "Green"}
OPEN_ONLY = {"hat_fold": 0.4}                      # the fold wedge is joined to the hat outline in the trace                       # black hat-fold wedge of the trace = underside of the hat tail (recessed green)
# relief details from the ORIGINAL image (the flat SVG can't carry them). px of "Elf Girl GIMP.png" -> SVG mm:
OM = lambda pts: [((x - 71) * 0.060189 + 0.15, 70.0 - (y - 16) * 0.060189) for x, y in pts]
RM = lambda pts: [(x * 0.04, 70.04 - y * 0.04) for x, y in pts]          # px of Renders/.../regions_ElfGirl_v2.png
# cut out of a parent region -> own region (name: parent, polygon mm, h, w)
CUTS = {"hand_L": ("face", RM([(745, 925), (905, 950), (950, 1040), (1005, 1100), (1028, 1190), (1035, 1300), (725, 1300), (718, 1150), (730, 1000)]), 7.0, 1.2),
        "hand_R": ("face", RM([(1395, 985), (1440, 910), (1530, 900), (1590, 990), (1590, 1260), (1290, 1260), (1300, 1150), (1360, 1070)]), 7.0, 1.2),
        "nose": ("face", None, 6.0, 0.8),
        "ear_dip_L": ("face", OM([(312, 633), (360, 622), (410, 625), (460, 648), (500, 680), (525, 720), (505, 728), (460, 733), (410, 718), (360, 690), (325, 655)]), 4.5, 0.5),
        "ear_dip_R": ("face", OM([(1122, 435), (1105, 457), (1080, 490), (1060, 525), (1050, 555), (1055, 580), (1075, 585), (1100, 565), (1117, 525), (1126, 480)]), 4.5, 0.5)}
_c = np.array(OM([(894, 582.5)])[0]); _t = np.radians(20); _a, _b = 35 * 0.060189, 31 * 0.060189      # nose: tilted oval bump
CUTS["nose"] = ("face", [tuple(_c + [_a * np.cos(u) * np.cos(_t) - _b * np.sin(u) * np.sin(_t), _a * np.cos(u) * np.sin(_t) + _b * np.sin(u) * np.cos(_t)]) for u in np.linspace(0, 2 * np.pi, 48, endpoint=False)], 6.0, 0.8)
# extra grooves (parent, polyline mm): finger lines, bangs-swirl creases
XGROOVES = [("hand_L", OM([(631, 649), (633, 690), (635, 737)])), ("hand_R", OM([(1060, 630), (1065, 690), (1055, 725)])), ("hand_R", OM([(1092, 650), (1097, 715)])),
            ("hair", OM([(800, 267), (830, 300), (832, 350), (817, 385)])), ("hair", OM([(672, 290), (720, 310), (737, 350), (725, 400), (697, 422)]))]
MIN_AREA = 1.0                                     # smaller islands (stray green bit) join the line pool

regs = {}; pool = []                               # pool = outline lines + stray islands, handed out below
for L in LJ["layers"]:
    for q in parts(layer(L["color"])):
        hit = [n for n, (pt, h, w) in R.items() if q.contains(Point(pt))]
        if hit and hit[0] in OPEN_ONLY:                                  # keep only the thick part holding the seed; thin rest = outline pool
            th = q.buffer(-OPEN_ONLY[hit[0]], join_style=1).buffer(OPEN_ONLY[hit[0]], join_style=1).intersection(q)
            keep = [g_ for g_ in parts(th) if g_.buffer(0.3).contains(Point(R[hit[0]][0]))] or [max(parts(th), key=lambda g_: g_.area)]
            pool.append(q.difference(keep[0].buffer(0.01))); q = keep[0]
        if hit and q.area >= MIN_AREA or (hit and L["color"] == "Black"):
            regs[hit[0]] = dict(g=q, color=RCOL.get(hit[0], COLOR_OF.get(L["color"], L["color"])), hex=L["hex"] if L["color"] not in COLOR_OF else None, h=R[hit[0]][1], w=R[hit[0]][2])
        else: pool.append(q)
miss = [n for n in R if n not in regs]
if miss: raise SystemExit(f"regions not found: {miss}")
HEX = {L["color"]: L["hex"] for L in LJ["layers"]}
for n, (par, poly, h_, w_) in CUTS.items():                            # hands / nose / ear dips cut out of the face
    pg = Polygon(poly).buffer(0); piece = regs[par]["g"].intersection(pg)
    regs[par]["g"] = regs[par]["g"].difference(pg)
    regs[n] = dict(g=unary_union([q for q in parts(piece) if q.area > 0.3]), color=regs[par]["color"], hex=None, h=h_, w=w_)
    print(f"CUT {n:10s} from {par}: {regs[n]['g'].area:6.1f} mm2")
lines = unary_union(pool)
sil = unary_union([lines] + [r["g"] for r in regs.values()]).buffer(0.05).buffer(-0.05)
sil = Polygon(max(parts(sil), key=lambda q: q.area).exterior)         # outer silhouette, holes closed later by regions/bg
bg = box(-5, -5, VW * S + 5, VH * S + 5).difference(unary_union([lines] + [r["g"] for r in regs.values()]))
bg = unary_union([q for q in parts(bg) if q.intersects(box(-5, -5, VW * S + 5, -4))] + [q for q in parts(bg) if q.area > 30])   # outside + the hole under the hat tail
# boundary lines (near two different regions, bg counts) vs interior strokes (near one region only)
B = {n: r["g"].buffer(OPEN_R) for n, r in regs.items()}; B["_bg"] = bg.buffer(OPEN_R)
keys = list(B); near2 = []
for i, a in enumerate(keys):
    for b_ in keys[i + 1:]:
        if B[a].bounds[0] > B[b_].bounds[2] or B[b_].bounds[0] > B[a].bounds[2]: continue
        x = B[a].intersection(B[b_])
        if not x.is_empty: near2.append(x)
near2 = unary_union(near2)
bnd = lines.intersection(near2); strokes = lines.difference(near2.buffer(0.05))
rem = bnd
for n in sorted(regs, key=lambda n: -regs[n]["h"]):                  # front region takes its outline
    take = rem.intersection(regs[n]["g"].buffer(OPEN_R + 0.3))
    if not take.is_empty: regs[n]["g"] = unary_union([regs[n]["g"], take]); rem = rem.difference(take)
grooves = {}
for q in parts(strokes):                                              # strokes -> region that holds them + groove
    if q.area < 0.05: continue
    n = max(regs, key=lambda n: regs[n]["g"].buffer(OPEN_R).intersection(q).area)
    regs[n]["g"] = unary_union([regs[n]["g"], q.buffer(0.05)])
    grooves.setdefault(n, []).append(q.buffer(max(0, (GROOVE_W - 0.45) / 2), join_style=1))
SMOOTH = 0.3                                       # round off junction spikes (close then open), big regions only
for n, r in regs.items():
    if r["w"] >= 0.8: r["g"] = r["g"].buffer(SMOOTH, join_style=1).buffer(-2 * SMOOTH, join_style=1).buffer(SMOOTH, join_style=1)
from shapely.geometry import LineString
def chaikin(pl, n=3):
    p_ = np.asarray(pl)
    for _ in range(n): q_ = np.repeat(p_, 2, axis=0)[1:-1].reshape(-1, 2, 2); p_ = np.vstack([p_[:1], np.c_[0.75 * q_[:, 0] + 0.25 * q_[:, 1], 0.25 * q_[:, 0] + 0.75 * q_[:, 1]].reshape(-1, 2), p_[-1:]])
    return p_
for par, pl in XGROOVES: grooves.setdefault(par, []).append(LineString(chaikin(pl)).buffer(GROOVE_W / 2, cap_style=1))
# tidy: no overlaps (front wins), fill leftover slivers inside the silhouette
taken = Polygon()
for n in sorted(regs, key=lambda n: -regs[n]["h"]):
    g = regs[n]["g"].buffer(0.02).difference(taken).buffer(0); regs[n]["g"] = g; taken = taken.union(g)
left = sil.difference(bg).difference(taken)
for q in parts(left):
    if q.area < 1e-3: continue
    n = max(regs, key=lambda n: regs[n]["g"].buffer(0.1).intersection(q.buffer(0.1)).area)
    regs[n]["g"] = regs[n]["g"].union(q.buffer(0.01)).difference(unary_union([regs[m]["g"] for m in regs if m != n]))
SIL_OPEN = 0.55                                    # outer silhouette: drop line-end nubs < 1.1 mm wide (user circles 2026-12-09)
sil = sil.buffer(SMOOTH, join_style=1).buffer(-2 * SMOOTH, join_style=1).buffer(SMOOTH, join_style=1).buffer(-SIL_OPEN, join_style=1).buffer(SIL_OPEN, join_style=1)
for n in regs: regs[n]["g"] = regs[n]["g"].intersection(sil)
NUB_R, NUB_A = 0.5, 2.0                            # nubs between two regions (line ends): opened off, handed to the region they poke into
gift = []
for n, r in regs.items():
    if r["w"] < 0.8: continue
    g = r["g"]; cut = g.difference(g.buffer(-NUB_R, join_style=1).buffer(NUB_R, join_style=1))
    for q in parts(cut):
        if q.area > NUB_A or q.area < 1e-4: continue
        ring = q.buffer(0.2).difference(g)
        if ring.intersection(bg).area > 0.5 * ring.area: continue       # silhouette tips stay (handled by SIL_OPEN)
        m = max((m for m in regs if m != n), key=lambda m: regs[m]["g"].intersection(ring).area)
        gift.append((n, m, q))
for n, m, q in gift: regs[n]["g"] = regs[n]["g"].difference(q); regs[m]["g"] = regs[m]["g"].union(q.buffer(0.01))
print("NUBS moved", len(gift))
for n in regs:
    g = regs[n]["g"].buffer(0); regs[n]["g"] = unary_union([q for q in parts(g) if q.area > 0.05])
for n, gs in grooves.items(): grooves[n] = unary_union(gs).intersection(regs[n]["g"].buffer(-0.2))
# d0: colour starts just under the lowest visible neighbour edge (bg = backing face at POCKET)
for n, r in regs.items():
    nb = [regs[m]["h"] - regs[m]["w"] for m in regs if m != n and r["g"].buffer(0.3).intersects(regs[m]["g"])]
    if r["g"].buffer(0.3).intersects(bg): nb.append(POCKET)
    r["d0"] = round(max(0.0, min(nb + [r["h"] - r["w"]]) - 0.3), 2)
full = unary_union([r["g"] for r in regs.values()])
print("SIZE", [round(v, 1) for v in full.bounds], "| holes", len(Polygon(max(parts(full), key=lambda q: q.area)).interiors) if False else "",
      "| lines in", round(lines.area, 1), "-> boundary", round(bnd.area, 1), "strokes", round(strokes.area, 1), "left", round(rem.area, 2))
for n, r in sorted(regs.items(), key=lambda kv: kv[1]["h"]):
    print(f"  {n:10s} {r['color']:9s} h {r['h']:.1f} d0 {r['d0']:.1f} w {r['w']:.1f} area {r['g'].area:7.1f}" + (f" grooves {grooves[n].area:.1f}" if n in grooves else ""))

# ---------- JSON (same layout helpers as ribbon_svg) ----------
def tri(g):
    res = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.area < 0.05 or p.geom_type != "Polygon": continue
        p = shapely.segmentize(p, 0.6); t = shapely.constrained_delaunay_triangles(p)
        res.append({"tris": [list(q.exterior.coords)[:3] for q in t.geoms],
                    "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    return res
NSTEP = 6
def steps(g, d, w):
    out = []
    for k in range(1, NSTEP + 1):
        a0, a1 = (k - 1) * np.pi / (2 * NSTEP), k * np.pi / (2 * NSTEP)
        i0 = w - w * np.cos(a0); h = d - w + w * np.sin(a1)
        q = g.buffer(-i0, join_style=1, quad_segs=4).simplify(0.01) if i0 > 1e-6 else g
        if q.is_empty or q.area < 0.05: break
        out.append({"h": round(h, 4), "polys": tri(q)})
    return out
J = {"groove_d": GROOVE_D, "size": [round(v, 3) for v in full.bounds], "regions": [], "core": tri(full), "silhouette": full.wkt}
for n, r in regs.items():
    g = r["g"].simplify(0.01)
    J["regions"].append({"name": n, "color": r["color"], "hex": HEX[r["color"]], "h": r["h"], "d0": r["d0"], "w": r["w"], "polys": tri(g), "steps": steps(g, r["h"], r["w"]),
                         "grooves": tri(grooves[n]) if n in grooves and not grooves[n].is_empty else []})
json.dump(J, open(P + "/Work/elf_svg.json", "w"))
open(P + "/Work/elf_silhouette.wkt", "w").write(full.wkt)

# ---------- 2D shaded preview ----------
def rast(g, shape):
    img = Image.new("L", (shape[1], shape[0]), 0); d = ImageDraw.Draw(img)
    for q in parts(g):
        m = Image.new("L", img.size, 0); dm = ImageDraw.Draw(m); dm.polygon(list(q.exterior.coords), fill=255)
        for h_ in q.interiors: dm.polygon(list(h_.coords), fill=0)
        img.paste(255, (0, 0), m)
    return np.asarray(img) > 127
RES = 0.04; mnx, mny, mxx, mxy = full.bounds; Wp, Hp = int((mxx - mnx) / RES) + 20, int((mxy - mny) / RES) + 20
tomap = lambda g: shapely.transform(g, lambda xy: np.c_[(xy[:, 0] - mnx) / RES + 10, (mxy - xy[:, 1]) / RES + 10])
Hm = np.full((Hp, Wp), -1.0); Cm = np.zeros((Hp, Wp, 3))
for n, r in sorted(regs.items(), key=lambda kv: kv[1]["h"]):
    m = rast(tomap(r["g"]), (Hp, Wp)); w = r["w"]; dist = nd.distance_transform_edt(m) * RES
    h = r["h"] - w + np.sqrt(np.clip(w * w - (w - np.minimum(dist, w)) ** 2, 0, None))
    if n in grooves and not grooves[n].is_empty:
        gm = rast(tomap(grooves[n]), (Hp, Wp)); h = np.where(gm, h - GROOVE_D, h)
    Hm[m] = h[m]; Cm[m] = tuple(int(HEX[r["color"]][i:i + 2], 16) for i in (1, 3, 5))
gy, gx = np.gradient(np.where(Hm < 0, 0, Hm), RES); nrm = np.dstack([-gx, gy, np.ones_like(gx)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
L_ = np.array([-0.5, 0.6, 0.62]); L_ /= np.linalg.norm(L_); sh = np.clip(nrm @ L_, 0, 1) * 0.75 + 0.3
img = np.clip(Cm * sh[..., None], 0, 255); img[Hm < 0] = 45
Image.fromarray(img.astype(np.uint8)).save(OUT + "/elf_preview.png")
print("PREVIEW", OUT + "/elf_preview.png")
