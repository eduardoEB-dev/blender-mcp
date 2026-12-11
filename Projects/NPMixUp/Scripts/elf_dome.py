"""Elf Girl v1 DOMED relief (2026-12-09), system Python: SVG/Elf Girl/Drafts/ElfGirl_v1 -> Work/elf_dome.npz + Work/elf_dome.json + 2D preview.
User picks 2026-12-09: v1 SVG (own Hands / EarRight / HairRight layers = depth parts), puffy domes instead of flat terraces (Trophy look).
Each region: top = e + D*sqrt(u/umax), u = Poisson inflation (Lap u = -1, u = 0 on the edge) -> round, smooth pillow.
Face / hat domes run under the parts in front (amodal), front parts are lifted to clear what is behind (+GAP).
Inlays (eyes, shines, brows, mouth, tongue, button) ride on their parent surface; nose bump / ear dips are carved into the skin.
Colour walls stay exact: Blender cuts the height field with each region's outline prism (build_elf_dome.py).
Run: python -I G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/elf_dome.py"""
import os, sys, json, numpy as np, shapely
os.environ.setdefault("ELF_DRAFT", "ElfGirl_v1")
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve
from shapely.geometry import Point, Polygon, box, LineString
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elf_regions import layer, parts, LJ, S, VW, VH
P = "G:/Blender/blender-mcp/Projects/NPMixUp"
OUT = P + "/Renders/2026-12-09_elf-girl"
COLOR_OF = {"Peach": "Skin", "Hands": "Skin", "EarRight": "Skin", "HairRight": "HairBrown"}   # depth layers -> real filaments
POCKET, GAP = 2.0, 0.4                             # backing pocket depth; min step from a part to the one behind it
GROOVE_D, GROOVE_W = 0.6, 0.6
OPEN_R, MIN_AREA, SMOOTH, RES = 0.9, 1.0, 0.3, 0.1
# name: (point inside, mm y-up, rim height e, dome rise D). Order front/back = e (lifted later if needed)
R = {"hat": ((16.3, 56.3), 2.6, 1.4), "band": ((24.8, 50.7), 4.0, 0.8), "pompom": ((6.5, 37.2), 3.6, 2.6),
     "ponytail": ((16.5, 18.7), 3.0, 1.4), "ear_R": ((62.3, 40.3), 4.0, 0.8), "hair_R": ((54.3, 50.6), 4.6, 0.6),
     "face": ((54.9, 35.4), 5.0, 1.7), "hair": ((41.7, 44.1), 5.6, 1.0), "collar_L": ((27.9, 22.1), 4.6, 0.6),
     "arm_L": ((28.5, 10.1), 5.0, 1.8), "arm_R": ((59.0, 9.7), 5.0, 1.8), "collar": ((46.2, 17.8), 5.6, 0.6),
     "cuff_L": ((35.1, 17.6), 6.4, 0.7), "cuff_R": ((57.0, 18.6), 6.4, 0.7), "hand_L": ((34.7, 25.4), 6.6, 1.6), "hand_R": ((58.2, 27.0), 6.6, 1.6)}
# inlays ride on the parent surface: name: (point, offset, own dome). Processed in this order (shine after eye, tongue after mouth)
INLAY = {"eye_L": ((39.0, 36.5), 0.25, 0.2), "eye_R": ((53.4, 40.3), 0.25, 0.2), "shine_L": ((39.2, 38.6), 0.3, 0.15), "shine_R": ((53.4, 42.7), 0.3, 0.15),
         "brow_L": ((32.1, 44.2), 0.3, 0.1), "brow_R": ((52.9, 49.1), 0.3, 0.1), "mouth": ((48.3, 29.2), -0.6, 0.0), "tongue": ((47.8, 26.4), 0.3, 0.3),
         "button": ((46.8, 11.3), 0.3, 0.5)}
MODS = {"nose": ((48.9, 35.7), "face", 0.9), "ear_dip_L": ((23.1, 30.3), "face", 0.0), "ear_dip_R": ((59.1, 39.5), "ear_R", 0.0)}   # peach -> skin (ear marks replaced by EARS hollows)
AMODAL = {"face": ["hand_L", "hand_R"], "hat": ["band"]}   # domes continue under these front parts
SPLIT = []                                         # regions whose strokes split them into separate pillows (not just grooves)
OM = lambda pts: [((x - 71) * 0.060189 + 0.15, 70.0 - (y - 16) * 0.060189) for x, y in pts]   # px of "Elf Girl GIMP.png" (original) -> SVG mm (v1 = v2 frame)
FINGERS = {"hand_L": [[(586, 658), (581, 690), (584, 720), (595, 756)], [(632, 646), (627, 680), (630, 710), (637, 740)]],   # creases from the original:
           "hand_R": [[(1048, 620), (1058, 660), (1063, 690), (1060, 722)], [(1090, 634), (1100, 670), (1102, 700), (1096, 728)]]}  # each finger = own pillow
def chaikin(pl, n=3):
    p_ = np.asarray(pl, float)
    for _ in range(n): q_ = np.repeat(p_, 2, axis=0)[1:-1].reshape(-1, 2, 2); p_ = np.vstack([p_[:1], np.c_[0.75 * q_[:, 0] + 0.25 * q_[:, 1], 0.25 * q_[:, 0] + 0.75 * q_[:, 1]].reshape(-1, 2), p_[-1:]])
    return p_

SEEDS = {**{n: v[0] for n, v in R.items()}, **{n: v[0] for n, v in INLAY.items()}, **{n: v[0] for n, v in MODS.items()}}
regs = {}; pool = []
for L in LJ["layers"]:
    for q in parts(layer(L["color"])):
        hit = [n for n, pt in SEEDS.items() if q.contains(Point(pt))]
        if hit and (q.area >= MIN_AREA or hit[0] in INLAY):
            n = hit[0]; regs[n] = dict(g=q, color=COLOR_OF.get(L["color"], L["color"]), layer=L["color"],
                                       h=R[n][1] if n in R else 20.0, w=1.0 if n in R else 0.3)
        else: pool.append(q)
miss = [n for n in SEEDS if n not in regs]
if miss: raise SystemExit(f"regions not found: {miss}")
HEX = {L["color"]: L["hex"] for L in LJ["layers"]}
mods = {}
for n, (pt, par, dz) in MODS.items():                                  # peach -> part of the parent skin, kept as a relief mask
    mods[n] = (par, regs[n]["g"], dz); regs[par]["g"] = unary_union([regs[par]["g"], regs[n]["g"].buffer(0.02)]); del regs[n]
lines = unary_union(pool)
sil = unary_union([lines] + [r["g"] for r in regs.values()]).buffer(0.05).buffer(-0.05)
sil = Polygon(max(parts(sil), key=lambda q: q.area).exterior)
bg = box(-5, -5, VW * S + 5, VH * S + 5).difference(unary_union([lines] + [r["g"] for r in regs.values()]))
bg = unary_union([q for q in parts(bg) if q.intersects(box(-5, -5, VW * S + 5, -4))] + [q for q in parts(bg) if q.area > 30])
B = {n: r["g"].buffer(OPEN_R) for n, r in regs.items()}; B["_bg"] = bg.buffer(OPEN_R)
keys = list(B); near2 = []
for i, a in enumerate(keys):
    for b_ in keys[i + 1:]:
        if B[a].bounds[0] > B[b_].bounds[2] or B[b_].bounds[0] > B[a].bounds[2]: continue
        x = B[a].intersection(B[b_])
        if not x.is_empty: near2.append(x)
near2 = unary_union(near2)
bnd = lines.intersection(near2); strokes = lines.difference(near2.buffer(0.05)); rem = bnd
for n in sorted([n for n in regs if n not in INLAY], key=lambda n: -regs[n]["h"]):   # front region takes its outline (inlays never: user 2026-12-09, brow_R grew into the hair)
    take = rem.intersection(regs[n]["g"].buffer(OPEN_R + 0.3))
    if not take.is_empty: regs[n]["g"] = unary_union([regs[n]["g"], take]); rem = rem.difference(take)
grooves = {}
for q in parts(strokes):
    if q.area < 0.05: continue
    n = max(regs, key=lambda n: regs[n]["g"].buffer(OPEN_R).intersection(q).area)
    regs[n]["g"] = unary_union([regs[n]["g"], q.buffer(0.05)])
    grooves.setdefault(n, []).append(q.buffer(max(0, (GROOVE_W - 0.45) / 2), join_style=1))
    print(f"STROKE -> {n:9s} area {q.area:5.2f} at {[round(v, 1) for v in q.representative_point().coords[0]]}")
for n, r in regs.items():
    if r["w"] >= 0.8: r["g"] = r["g"].buffer(SMOOTH, join_style=1).buffer(-2 * SMOOTH, join_style=1).buffer(SMOOTH, join_style=1)
taken = Polygon()
for n in sorted(regs, key=lambda n: -regs[n]["h"]):
    g = regs[n]["g"].buffer(0.02).difference(taken).buffer(0); regs[n]["g"] = g; taken = taken.union(g)
for q in parts(sil.difference(bg).difference(taken)):
    if q.area < 1e-3: continue
    n = max(regs, key=lambda n: regs[n]["g"].buffer(0.1).intersection(q.buffer(0.1)).area)
    regs[n]["g"] = regs[n]["g"].union(q.buffer(0.01)).difference(unary_union([regs[m]["g"] for m in regs if m != n]))
SIL_OPEN = 0.55
sil = sil.buffer(SMOOTH, join_style=1).buffer(-2 * SMOOTH, join_style=1).buffer(SMOOTH, join_style=1).buffer(-SIL_OPEN, join_style=1).buffer(SIL_OPEN, join_style=1)
for n in regs: regs[n]["g"] = regs[n]["g"].intersection(sil)
NUB_R, NUB_A = 0.5, 2.0
gift = []
for n, r in regs.items():
    if r["w"] < 0.8: continue
    g = r["g"]; cut = g.difference(g.buffer(-NUB_R, join_style=1).buffer(NUB_R, join_style=1))
    for q in parts(cut):
        if q.area > NUB_A or q.area < 1e-4: continue
        ring = q.buffer(0.2).difference(g)
        if ring.intersection(bg).area > 0.5 * ring.area: continue
        m = max((m for m in regs if m != n), key=lambda m: regs[m]["g"].intersection(ring).area)
        gift.append((n, m, q))
for n, m, q in gift: regs[n]["g"] = regs[n]["g"].difference(q); regs[m]["g"] = regs[m]["g"].union(q.buffer(0.01))
for n in regs:
    g = regs[n]["g"].buffer(0); regs[n]["g"] = unary_union([q for q in parts(g) if q.area > 0.05])
for n, gs in grooves.items(): grooves[n] = unary_union(gs).intersection(regs[n]["g"].buffer(-0.2))
BEND = (("hat", "pompom"), (-2.0, 2.6), 8.0)       # user 2026-12-09: hat tail curves the pom-pom up/out, away from the ear (move mm, falloff radius mm)
_c = np.array(regs["pompom"]["g"].centroid.coords[0])
def _warp(xy):
    d = np.hypot(*(xy - _c).T); s = np.clip(1 - np.maximum(d - 6.5, 0) / BEND[2], 0, 1); w = s * s * (3 - 2 * s)   # full move on the ball, eases out over the tail
    return xy + np.outer(w, BEND[1])
for n in BEND[0]: regs[n]["g"] = shapely.transform(shapely.segmentize(regs[n]["g"], 0.25), _warp).buffer(0)
regs["pompom"]["g"] = regs["pompom"]["g"].convex_hull; regs["hat"]["g"] = regs["hat"]["g"].difference(regs["pompom"]["g"])   # round ball (no outline bite)
HAT_EDGE = (box(-5, 46.2, 14, 58.5), 48.0)         # user 2026-12-09: hat left edge above pom-pom straight, not curved in -> fill the dip up to the hull (zone, min fill centroid y)
_h = regs["hat"]["g"].intersection(HAT_EDGE[0]); _f = _h.convex_hull.difference(regs["hat"]["g"]).difference(unary_union([r["g"] for n, r in regs.items() if n != "hat"]).buffer(0.05))
_f = unary_union([q for q in parts(_f) if q.centroid.y > HAT_EDGE[1] and q.centroid.x < 9 and q.area > 0.01])
regs["hat"]["g"] = unary_union([regs["hat"]["g"], _f.buffer(0.002)]).buffer(0); print(f"HAT_EDGE fill {_f.area:.2f} mm2")
BAND_EDGE = ("band", "Red", box(13.0, 30.0, 18.0, 46.75))   # user 2026-12-09: band left edge below the hat = v1 red edge (straight; band had taken the outline stroke -> bump)
_v1 = next(q for q in parts(layer(BAND_EDGE[1])) if q.contains(Point(R[BAND_EDGE[0]][0]))); _v1 = _v1.union(shapely.transform(_v1, lambda xy: xy - [0, 0.5]))   # keep the bottom joint (face) as built
_g = regs[BAND_EDGE[0]]["g"]; _cut = _g.intersection(BAND_EDGE[2]).difference(_v1)
_g = unary_union([q for q in parts(_g.difference(_cut).buffer(0)) if q.area > 0.05]); _z = box(16.5, 35.8, 18.0, 37.2)   # round the jog at the bottom-left corner
_s = _g.buffer(-0.2, join_style=1).buffer(0.4, join_style=1).buffer(-0.2, join_style=1).difference(unary_union([r["g"] for n, r in regs.items() if n != BAND_EDGE[0]]))
regs[BAND_EDGE[0]]["g"] = _g.difference(_z).union(_s.intersection(_z)).buffer(0.002).buffer(-0.002); print(f"BAND_EDGE cut {_cut.area:.2f} mm2")
_z = box(13.9, 45.3, 15.6, 49.0)                    # hat corner next to the band = v1 green wedge (no hook / spike), rounded
_vg = unary_union([q for q in parts(layer("Green")) if q.intersects(_z)]).intersection(_z)
_others = unary_union([r["g"] for n, r in regs.items() if n != "hat"])
_hz = regs["hat"]["g"].union(_vg).union(regs["band"]["g"]).buffer(0.6, join_style=1).buffer(-0.6, join_style=1).buffer(-0.15, join_style=1).buffer(0.15, join_style=1)
_hz = _hz.intersection(_z).intersection(_vg.buffer(0.05).union(box(13.9, 46.8, 15.6, 49.0))).difference(_others.buffer(0.01))   # closes the hat/band sliver, no hook; lower edge = v1 green
regs["hat"]["g"] = unary_union([q for q in parts(regs["hat"]["g"].difference(_z).union(_hz).buffer(0.002).buffer(-0.002)) if q.area > 0.05])
EAR_TIP = ("face", [(13.07, 35.01), (9.4, 33.85), (12.64, 29.48), (13.5, 32.5)], 0.6)   # tip rounded r 0.6 like the right ear (user)   # user 2026-12-09: left ear tip pointy like the right ear (edges extended to a point)
_tip = Polygon(EAR_TIP[1]).difference(unary_union([r["g"] for n, r in regs.items() if n != EAR_TIP[0]]))
_g = unary_union([regs[EAR_TIP[0]]["g"], _tip]); _z = Polygon(EAR_TIP[1]).buffer(1.5)      # close the joint notch near the tip only
_g = _g.union(_g.buffer(0.6, join_style=1).buffer(-0.6, join_style=1).intersection(_z).difference(unary_union([r["g"] for n, r in regs.items() if n != EAR_TIP[0]])))
_r = EAR_TIP[2]; _g = _g.difference(_z).union(_g.buffer(-_r, join_style=1).buffer(_r, join_style=1).intersection(_z))   # round the tip
regs[EAR_TIP[0]]["g"] = _g.buffer(0.002).buffer(-0.002)
if os.environ.get("ELF_DBG"):
    import pickle; pickle.dump({n: r["g"] for n, r in regs.items()}, open(P + "/Work/_elf_dbg.pkl", "wb"))
BROW_GAP = 0.7                                      # user 2026-12-09: brows sit on skin, not touching the hair (v1 gap 0.37 mm was lost to SMOOTH) -> skin ring
for b_ in ("brow_L", "brow_R"):
    zone = regs[b_]["g"].buffer(BROW_GAP + 0.8, join_style=1).buffer(-0.8, join_style=1)        # smooth ring (ignores lash spikes)
    for m in [m for m in regs if m not in ("face", b_) and m not in INLAY]:
        take = regs[m]["g"].intersection(zone)
        if take.area > 1e-3:
            regs[m]["g"] = regs[m]["g"].difference(zone).buffer(0); regs["face"]["g"] = unary_union([regs["face"]["g"], take.buffer(0.002)])
            print(f"BROW_GAP {b_}: {take.area:.2f} mm2 {m} -> skin")
    free = zone.difference(unary_union([r["g"] for n, r in regs.items() if n != "face"]))       # no holes left in the ring
    regs["face"]["g"] = unary_union([regs["face"]["g"], free.buffer(0.002)]).buffer(0)
SEP = [("face", "pompom", 0.8)]                    # user 2026-12-09: ear tip must not touch the pom-pom -> gap (backing shows), trim the ear
for a_, b_, gap in SEP:
    g = regs[a_]["g"].difference(regs[b_]["g"].buffer(gap, join_style=1))
    cut = regs[a_]["g"].area - g.area
    print(f"SEP {a_} / {b_}: trim {cut:.2f} mm2")
    if cut < 0.01: continue                                                                    # already clear (pom-pom bent away)
    loc = regs[b_]["g"].buffer(4.0)                                                           # tidy only near the cut (thin face strips elsewhere stay)
    g = g.difference(loc).union(g.buffer(-0.3, join_style=1).buffer(0.3, join_style=1).intersection(loc)).buffer(0.002).buffer(-0.002)
    regs[a_]["g"] = unary_union([q for q in parts(g) if q.area > 0.05])
full = unary_union([r["g"] for r in regs.values()])

# ---------- raster + domes ----------
mnx, mny, mxx, mxy = full.bounds; PAD = 6
Wp, Hp = int((mxx - mnx) / RES) + 2 * PAD, int((mxy - mny) / RES) + 2 * PAD
X0, Y1 = mnx - PAD * RES, mxy + PAD * RES                                   # pixel (i, j) centre = (X0 + (j+.5)RES, Y1 - (i+.5)RES)
tomap = lambda g: shapely.transform(g, lambda xy: np.c_[(xy[:, 0] - X0) / RES, (Y1 - xy[:, 1]) / RES])
def rast(g):
    img = Image.new("L", (Wp, Hp), 0)
    for q in parts(tomap(g)):
        m = Image.new("L", img.size, 0); dm = ImageDraw.Draw(m); dm.polygon(list(q.exterior.coords), fill=255)
        for h_ in q.interiors: dm.polygon(list(h_.coords), fill=0)
        img.paste(255, (0, 0), m)
    return np.asarray(img) > 127
ORDER = sorted(R, key=lambda n: R[n][1]) + list(INLAY)                  # back to front; front owns shared edge pixels
own = np.full((Hp, Wp), -1)
for k, n in enumerate(ORDER): own[rast(regs[n]["g"])] = k
M = {n: own == k for k, n in enumerate(ORDER)}
def lap(dom, rhs_of):
    """5-point Laplacian on dom (outside = Dirichlet). rhs_of(ys, xs, outside_nbr_list) -> rhs."""
    ys, xs = np.nonzero(dom); n = len(ys); idx = -np.ones(dom.shape, int); idx[ys, xs] = np.arange(n)
    rows, cols, vals, outs = [np.arange(n)], [np.arange(n)], [np.full(n, 4.0)], []
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yy, xx = np.clip(ys + dy, 0, Hp - 1), np.clip(xs + dx, 0, Wp - 1); j = idx[yy, xx]; k = j >= 0
        rows.append(np.arange(n)[k]); cols.append(j[k]); vals.append(-np.ones(k.sum())); outs.append((yy, xx, ~k))
    A = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    out = np.zeros(dom.shape); out[ys, xs] = spsolve(A.tocsc(), rhs_of(n, outs)); return out
def poisson(dom, zero=None, pw=0.5):                       # inflation profile 0 (edge) .. 1 (middle), round edge
    m = dom & ~zero if zero is not None else dom
    u = lap(m, lambda n, outs: np.ones(n)); return (u / u.max()) ** pw
def harmonic(dom, bval):                           # smooth base that meets bval on the pixels around dom
    return lap(dom, lambda n, outs: sum(np.where(o, bval[yy, xx], 0.0) for yy, xx, o in outs))
def near(mask, px=2): return nd.binary_dilation(mask, iterations=px)
CR_R, CR_D = 1.2, 0.9                              # finger crease: rounded shoulders radius / depth (fades to 0 at the line end)
def crease(lines):
    line = np.zeros((Hp, Wp), bool); par = np.zeros((Hp, Wp))
    for pl in lines:
        pts = chaikin(OM(pl)); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        for s in np.linspace(0, seg[-1], int(seg[-1] / (RES / 3)) + 2):
            x, y = np.interp(s, seg, pts[:, 0]), np.interp(s, seg, pts[:, 1])
            i, j = int((Y1 - y) / RES), int((x - X0) / RES)
            if 0 <= i < Hp and 0 <= j < Wp: line[i, j] = True; par[i, j] = s / seg[-1]
    d, (iy, ix) = nd.distance_transform_edt(~line, return_indices=True); d = d * RES
    fade = np.clip((1 - par[iy, ix]) / 0.35, 0, 1) ** 0.7                  # full depth on the top 65 %, eases out at the bottom
    t_ = 1 - np.minimum(d, CR_R) / CR_R
    return nd.gaussian_filter(CR_D * fade * (1 - np.sqrt(np.clip(1 - t_ ** 2, 0, 1))), 1.2)   # quarter-circle shoulder: 0 at R, CR_D at the line; de-stepped
H = np.full((Hp, Wp), np.nan)
for n in sorted(R, key=lambda n: R[n][1]):                                 # back to front
    e, D = R[n][1], R[n][2]
    dom = M[n].copy()
    for c in AMODAL.get(n, []) + [c for c in INLAY if (near(M[c], 2) & M[n]).any()]: dom |= M[c]
    dom = nd.binary_fill_holes(dom)
    zero = rast(grooves[n].buffer(0.1)) if n in SPLIT and n in grooves else None
    bval = np.where(np.isnan(H), e, np.maximum(e, np.nan_to_num(H) + GAP))   # rise only where a part behind is taller
    base = harmonic(dom, bval); hd = base + D * poisson(dom, zero)
    if n in FINGERS: hd = hd - crease(FINGERS[n])
    H[M[n]] = hd[M[n]]; regs[n]["H"] = hd
    print(f"DOME {n:9s} rim {base[M[n]].min():4.1f}..{base[M[n]].max():4.1f} top {hd[M[n]].max():4.1f}")
for n, (par, g, dz) in mods.items():                                       # nose bump / ear dips
    m = rast(g) & M[par]; bump = nd.gaussian_filter(dz * poisson(rast(g), pw=0.8), 1.0)       # softer edge than the parts
    H[m] += bump[m]; regs[par]["H"] = np.where(m, regs[par]["H"] + bump, regs[par]["H"])
# ears like Trophy1: puffy rounded rim around a leaf-shaped hollow (user 2026-12-09)
EARS = {"ear_L": ("face", box(0, 23.0, 29.0, 37.5), 1.8, 29.0), "ear_R": ("ear_R", None, 1.1, None)}   # parent, clip box (ear part of the face), rim mm, base x (ear joins cheek)
EAR_PUFF, EAR_HD, EAR_W, EAR_END = 0.6, 1.2, 0.9, 4.0   # ear dome rise, hollow depth, rounded lip width, hollow stops this far before the base
XG = X0 + (np.arange(Wp) + 0.5) * RES
for n, (par, clipb, rim, bx) in EARS.items():
    eg = regs[par]["g"].intersection(clipb) if clipb is not None else regs[par]["g"]
    eg = max(parts(eg), key=lambda q: q.area); hg = eg.buffer(-rim, join_style=1)
    if bx is not None: hg = hg.difference(box(bx - EAR_END, -10, 200, 200))
    hg = hg.buffer(-1.8, join_style=1).buffer(1.8, join_style=1)                 # leaf shape, rounded ends
    em = rast(eg) & M[par]; hm = rast(hg)
    dd = nd.distance_transform_edt(hm) * RES
    ramp = np.ones(Wp) if bx is None else np.clip((bx - XG) / 3.0, 0, 1) ** 2 * (3 - 2 * np.clip((bx - XG) / 3.0, 0, 1))   # puff eases into the cheek
    puff = EAR_PUFF * poisson(rast(eg.buffer(3.0).intersection(clipb)) if clipb is not None else rast(eg)) * ramp[None, :]
    dz = puff - nd.gaussian_filter(EAR_HD * np.sin(np.pi / 2 * np.minimum(dd / EAR_W, 1)) * hm, 1.6)
    H[em] += dz[em]; regs[par]["H"] = np.where(em, regs[par]["H"] + dz, regs[par]["H"])
    print(f"EAR {n}: area {eg.area:5.1f} hollow {hg.area:5.1f} mm2")
for n, (pt, off, D) in INLAY.items():
    par = {"tongue": "mouth", "shine_L": "eye_L", "shine_R": "eye_R"}.get(n) or max((m for m in regs if m != n and "H" in regs[m]), key=lambda m: (near(M[n], 2) & M[m]).sum())
    dom = M[n] | (M["shine_L"] | M["shine_R"] if n.startswith("eye") else M["tongue"] if n == "mouth" else False)
    hd = regs[par]["H"] + off + D * poisson(dom); regs[n]["H"] = hd; H[M[n]] = hd[M[n]]; regs[n]["parent"] = par
    print(f"INLAY {n:8s} on {par:7s} {off:+.2f}")
for n, gm in grooves.items():                                              # rounded grooves follow the surface
    soft = nd.gaussian_filter(rast(gm).astype(float), 0.25 / RES); soft = np.clip(soft / max(soft.max(), 1e-6), 0, 1)
    m = M[n]; H[m] -= GROOVE_D * soft[m]
# d0: colour starts just under the lowest neighbour surface it touches (bg = pocket)
bgm = ~np.any(list(M.values()), axis=0)
_lab, _n = nd.label(bgm); _sz = nd.sum(bgm, _lab, range(1, _n + 1))
bgm = np.isin(_lab, 1 + np.nonzero(_sz >= 50)[0])                           # raster specks between regions are not background
for n, r in regs.items():
    ring = near(M[n]) & ~M[n]; nb = list(H[ring & ~bgm & ~np.isnan(H)])
    lo = min(nb) if nb else 99
    if (ring & bgm).any(): lo = min(lo, POCKET)
    r["d0"] = round(max(0.0, min(lo, np.nanmin(H[M[n]])) - 0.3), 2)
for n, r in sorted(regs.items(), key=lambda kv: np.nanmax(H[M[kv[0]]])):
    print(f"  {n:9s} {r['color']:9s} d0 {r['d0']:4.1f} top {np.nanmax(H[M[n]]):4.1f} area {r['g'].area:6.1f}" + (f" grooves {grooves[n].area:.1f}" if n in grooves else ""))
print("SIZE", [round(v, 1) for v in full.bounds], "max height", round(float(np.nanmax(H)), 2))

# ---------- per-region height fields (filled outward so Blender's prism cut gives exact walls) + JSON ----------
cols = sorted({r["color"] for r in regs.values()}); npz = {"RES": RES, "X0": X0, "Y1": Y1}
for n in regs:
    m = M[n] if M[n].any() else ~np.isnan(H)
    _, (iy, ix) = nd.distance_transform_edt(~m, return_indices=True)
    Hn = np.nan_to_num(np.where(m, H, H[iy, ix]), nan=POCKET)
    ys, xs = np.nonzero(near(rast(regs[n]["g"]), 4)); i0, i1, j0, j1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    npz[n] = Hn[i0:i1, j0:j1].astype(np.float32); npz[n + "_ij"] = np.array([i0, j0])
np.savez_compressed(P + "/Work/elf_dome.npz", **npz)
def tri(g):
    res = []
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.area < 0.05 or p.geom_type != "Polygon": continue
        p = shapely.segmentize(p, 0.6); t = shapely.constrained_delaunay_triangles(p)
        res.append({"tris": [list(q.exterior.coords)[:3] for q in t.geoms], "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    return res
J = {"size": [round(v, 3) for v in full.bounds], "hex": {c: HEX.get(c) for c in cols}, "regions": [
     {"name": n, "color": r["color"], "d0": r["d0"], "top": round(float(np.nanmax(H[M[n]])), 3), "polys": tri(r["g"].simplify(0.01))} for n, r in regs.items()]}
json.dump(J, open(P + "/Work/elf_dome.json", "w"))
open(P + "/Work/elf_silhouette.wkt", "w").write(full.wkt)

# ---------- 2D shaded preview ----------
Cm = np.zeros((Hp, Wp, 3))
for n, r in regs.items(): Cm[M[n]] = tuple(int(HEX[r["color"]][i:i + 2], 16) for i in (1, 3, 5))
Hs = np.nan_to_num(H, nan=0.0); gy, gx = np.gradient(Hs, RES); nrm = np.dstack([-gx, gy, np.ones_like(gx)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
L_ = np.array([-0.5, 0.6, 0.62]); L_ /= np.linalg.norm(L_); sh = np.clip(nrm @ L_, 0, 1) * 0.75 + 0.3
img = np.clip(Cm * sh[..., None], 0, 255); img[np.isnan(H)] = 45
up = Image.fromarray(img.astype(np.uint8)).resize((Wp * 2, Hp * 2), Image.LANCZOS); up.save(OUT + "/elf_dome_preview.png")
hm = np.clip(Hs / np.nanmax(H), 0, 1); Image.fromarray((hm * 255).astype(np.uint8)).save(OUT + "/elf_dome_height.png")
print("PREVIEW", OUT + "/elf_dome_preview.png")
