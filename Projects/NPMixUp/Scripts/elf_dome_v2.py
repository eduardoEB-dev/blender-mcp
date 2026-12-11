"""Elf Girl v2 DOMED relief (2026-12-09), system Python: user's per-part layers SVG/Elf Girl v2 Layers (wide-eyed sticker girl)
-> Work/elf_dome.npz + Work/elf_dome.json + Work/elf_silhouette.wkt (same files as elf_dome.py = v1, so the rebuild chain is unchanged)
+ 2D preview Renders/2026-12-09_elf-girl/elf_v2_preview.png.
Each layer = one region (multi-part layers split). Top = rim e + D * inflation (Poisson). Black outline strokes are absorbed: the front
neighbour takes the line (no black lines printed), strokes inside one region -> grooves. Peach layers = skin relief (ear bowls / finger
creases = dips, nose = bump, neck = skin part). Inlays (eyes, brows, mouth, tongue, button, bell slots) ride on their parent surface.
Run: python -I G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/elf_dome_v2.py"""
import os, sys, json, numpy as np, shapely
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elf_v2_layers import layers, parts, S, VW, VH
P = "G:/Blender/blender-mcp/Projects/NPMixUp"
OUT = P + "/Renders/2026-12-09_elf-girl"
FIL = {"#4F8213": "Green", "#ED171B": "Red", "#A4511A": "HairBrown", "#F9C69D": "Skin", "#E5915C": "Skin", "#F9F4EF": "White",
       "#18120F": "Black", "#FFCA19": "Gold"}                                    # 7 filaments (peach = skin relief)
HEXF = {"Green": "#4F8213", "Red": "#ED171B", "HairBrown": "#A4511A", "Skin": "#F9C69D", "White": "#F9F4EF", "Black": "#18120F", "Gold": "#FFCA19"}
POCKET, GAP = 2.0, 0.4                             # backing pocket depth; min step from a part to the one behind it
GROOVE_D, GROOVE_W = 0.6, 0.6
OPEN_R, MIN_AREA, SMOOTH, RES = 0.9, 1.0, 0.3, 0.1
# layer id: (rim e, dome rise D) -- back/front order = e (a part is lifted to clear a taller neighbour behind it)
R = {"hat-crown": (2.6, 1.4), "hat-fold": (3.0, 0.6), "hat-trim": (4.0, 0.8),
     "hair-16-recessed-back-lock": (2.8, 0.8), "hair-09-outer-back-wave": (3.0, 1.2), "hair-10-inner-back-wave": (3.4, 0.8),
     "hair-11-center-back-lock": (3.2, 1.2), "hair-12-front-spiral": (3.6, 1.6), "hair-17-lower-spiral-return": (4.0, 0.6),
     "hair-13-curl-behind-spiral": (3.0, 0.8), "hair-14-lower-wave": (3.2, 1.2), "hair-15-bottom-tip": (3.0, 0.6),
     "hair-01-temple-behind-bow": (4.4, 0.6), "hair-07-lock-behind-ear": (4.4, 0.5), "hair-08-cheek-tendril": (5.4, 0.8),
     "hair-02-fringe-under-lock": (5.4, 0.6), "hair-03-swept-fringe": (5.8, 0.8), "hair-04-center-ringlet": (5.8, 0.8),
     "hair-05-outer-ringlet": (5.6, 0.8), "hair-06-viewer-right-temple": (5.6, 0.6),
     "face": (5.0, 1.7), "left-ear-rim": (4.4, 1.0), "right-ear-rim": (4.0, 0.8), "neck": (4.4, 0.2),
     "jacket": (4.4, 1.4), "left-sleeve": (4.8, 1.8), "right-sleeve": (4.8, 1.8), "collar": (5.4, 0.6),
     "left-cuff": (6.2, 0.7), "right-cuff": (6.2, 0.7), "left-hand": (6.6, 1.6), "right-hand": (6.6, 1.6),
     "bow-lower-loop": (4.4, 1.2), "bow-upper-loop": (4.6, 1.2), "bow-knot": (5.2, 0.8), "hat-bell": (3.6, 2.6)}
# inlays ride on the parent surface: id: (offset, own dome, parent or None = most touching). Processed in this order.
INLAY = {"left-eye-white": (0.25, 0.2, "face"), "right-eye-white": (0.25, 0.2, "face"), "left-eye-and-lashes": (0.3, 0.2, None),
         "right-eye-and-lashes": (0.3, 0.2, None), "eye-catchlights": (0.3, 0.15, None), "eyebrows": (0.3, 0.1, "face"),
         "mouth": (-0.6, 0.0, "face"), "tongue": (0.3, 0.3, "mouth"), "jacket-button": (0.3, 0.5, "jacket"), "bell-cutouts": (-0.5, 0.0, "hat-bell")}
MODS = {"nose": 0.9, "left-ear-bowl": -1.2, "right-ear-bowl": -1.0, "finger-creases": -0.7}   # peach relief carved into the skin part it sits in (mm)
AMODAL = {"face": ["left-hand", "right-hand"], "hat-crown": ["hat-trim", "hat-fold"]}   # domes continue under these front parts

regs = {}; pool = []; mods = {}; outline = None
for lid, lab, hx, g in layers():
    if lid == "outline": outline = g; continue
    ps = sorted(parts(g), key=lambda q: -q.area)
    for k, q in enumerate(ps):
        n = lid if k == 0 else f"{lid}_{k}"
        if lid in MODS: mods[n] = (lid, q); continue
        if lid in INLAY: regs[n] = dict(g=q, color=FIL[hx], h=20.0 + len(regs) * 0.01, w=0.3, base=lid); continue
        if q.area < MIN_AREA: pool.append(q); continue
        regs[n] = dict(g=q, g0=q, color=FIL[hx], h=R[lid][0], w=1.0, base=lid)
RB = lambda n: R[regs[n]["base"]]
INL = [n for n in regs if regs[n]["base"] in INLAY]
for n, (lid, q) in mods.items():                                   # relief -> part of the skin region it sits in
    par = max((m for m in regs if m not in INL), key=lambda m: regs[m]["g"].buffer(0.3).intersection(q).area)
    regs[par]["g"] = unary_union([regs[par]["g"], q.buffer(0.02)]); mods[n] = (par, q, MODS[lid])
lines = unary_union([outline] + pool)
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
for n in sorted([n for n in regs if n not in INL], key=lambda n: -regs[n]["h"]):   # front region takes its outline (inlays never)
    take = rem.intersection(regs[n]["g"].buffer(OPEN_R + 0.3))
    if not take.is_empty: regs[n]["g"] = unary_union([regs[n]["g"], take]); rem = rem.difference(take)
grooves = {}
for q in parts(strokes):
    if q.area < 0.05: continue
    n = max(regs, key=lambda n: regs[n]["g"].buffer(OPEN_R).intersection(q).area)
    regs[n]["g"] = unary_union([regs[n]["g"], q.buffer(0.05)])
    grooves.setdefault(n, []).append(q.buffer(max(0, (GROOVE_W - 0.45) / 2), join_style=1))
    print(f"STROKE -> {n:28s} area {q.area:5.2f} at {[round(v, 1) for v in q.representative_point().coords[0]]}")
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
    g = regs[n]["g"].buffer(0); regs[n]["g"] = unary_union([q for q in parts(g) if q.area > (0.05 if n not in INL else 0.02)])
for n, gs in grooves.items(): grooves[n] = unary_union(gs).intersection(regs[n]["g"].buffer(-0.2))
# user 2026-12-09: smoother red (hat trim + bow): (outline open r, close r, top blur sigma mm); groove: min area, keep if inside at 0.6 mm from the edge
SOFT = {"hat-trim": (0.3, 0.6, 0.5), "bow-upper-loop": (0.3, 0.6, 0.5), "bow-lower-loop": (0.3, 0.6, 0.5), "bow-knot": (0.3, 0.6, 0.5)}
SOFT_GROOVE = (0.4, 0.6, 2.0)                    # + min length mm (short stubs read as dots)
for n in [n for n in regs if regs[n]["base"] in SOFT]:
    ro, rc = SOFT[regs[n]["base"]][:2]; g = regs[n]["g"]
    gs = g.buffer(-ro, join_style=1).buffer(ro + rc, join_style=1).buffer(-rc, join_style=1)      # open (blips / hooks) + close (notches)
    gs = gs.intersection(sil).buffer(0)
    lost = g.difference(gs); won = gs.difference(g)
    for q in parts(lost):                                                     # trimmed bits -> neighbour sharing most edge (none if bg)
        if q.area < 1e-4: continue
        ring = q.buffer(0.15).difference(g)
        cand = [m for m in regs if m != n and m not in INL]
        m = max(cand, key=lambda m: regs[m]["g"].intersection(ring).area)
        if regs[m]["g"].intersection(ring).area > 0.3 * max(ring.difference(bg).area, 1e-9): regs[m]["g"] = regs[m]["g"].union(q.buffer(0.005)).buffer(0)
    for m in regs:                                                            # filled corners taken from the neighbours
        if m != n and regs[m]["g"].intersects(won): regs[m]["g"] = regs[m]["g"].difference(won).buffer(0)
    regs[n]["g"] = unary_union([q for q in parts(gs) if q.area > 0.05])
    if n in grooves:                                                          # only real fold lines, smooth outline + round tips
        inner = regs[n]["g"].buffer(-SOFT_GROOVE[1])
        keep = [q for q in parts(grooves[n]) if q.area >= SOFT_GROOVE[0] and q.intersection(inner).area > 0.5 * q.area
                and max(np.hypot(*np.diff(np.asarray(q.minimum_rotated_rectangle.exterior.coords)[:3], axis=0).T)) >= SOFT_GROOVE[2]]
        gg = unary_union(keep).buffer(0.15, join_style=1).buffer(-0.3, join_style=1).buffer(0.15, join_style=1) if keep else Polygon()
        print(f"SOFT {n}: grooves {len(parts(grooves[n]))} -> {len(keep)}")
        if gg.is_empty: del grooves[n]
        else: grooves[n] = gg.intersection(regs[n]["g"].buffer(-0.2))
ROUND = {"hat-bell": 0.6}                          # user 2026-12-09: bell = clean circle (no nubs from the outline it took): clip to circle around the SVG bell, r = this quantile of the free-edge distances
for n, qt in ROUND.items():
    g = regs[n]["g"]; ctr = shapely.minimum_bounding_circle(regs[n]["g0"]).centroid
    xy = np.asarray(shapely.segmentize(max(parts(g), key=lambda q: q.area).exterior, 0.1).coords); fr = [Point(p_).distance(bg) < 0.2 for p_ in xy]
    rr = float(np.quantile(np.hypot(*(xy[fr] - [ctr.x, ctr.y]).T), qt)); circ = ctr.buffer(rr, 256)
    lost = g.difference(circ); regs[n]["g"] = unary_union([q for q in parts(g.intersection(circ)) if q.area > 0.05])
    for q in parts(lost):                                                     # nub between parts -> the part next to it; on the outer edge -> dropped
        if q.area < 1e-4: continue
        ring = q.buffer(0.15).difference(g); cand = [m for m in regs if m != n and m not in INL]
        m = max(cand, key=lambda m: regs[m]["g"].intersection(ring).area)
        if regs[m]["g"].intersection(ring).area > 0.3 * max(ring.difference(bg).area, 1e-9): regs[m]["g"] = regs[m]["g"].union(q.buffer(0.005)).buffer(0)
    print(f"ROUND {n}: r {rr:.2f} at ({ctr.x:.1f}, {ctr.y:.1f}), cut {lost.area:.2f} mm2")
for n in regs: regs[n]["g"] = unary_union([q for q in parts(regs[n]["g"].buffer(0)) if q.area > (0.05 if n not in INL else 0.02)])
full = unary_union([r["g"] for r in regs.values()])
if os.environ.get("ELF_DBG"):
    import pickle; pickle.dump({"regs": {n: r["g"] for n, r in regs.items()}, "grooves": grooves}, open(P + "/Work/_elf_dbg.pkl", "wb"))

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
DOMED = [n for n in regs if n not in INL]
ORDER = sorted(DOMED, key=lambda n: regs[n]["h"]) + INL                     # back to front; front owns shared edge pixels
own = np.full((Hp, Wp), -1)
for k, n in enumerate(ORDER): own[rast(regs[n]["g"])] = k
M = {n: own == k for k, n in enumerate(ORDER)}
def lap(dom, rhs_of):
    ys, xs = np.nonzero(dom); n = len(ys); idx = -np.ones(dom.shape, int); idx[ys, xs] = np.arange(n)
    rows, cols, vals, outs = [np.arange(n)], [np.arange(n)], [np.full(n, 4.0)], []
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yy, xx = np.clip(ys + dy, 0, Hp - 1), np.clip(xs + dx, 0, Wp - 1); j = idx[yy, xx]; k = j >= 0
        rows.append(np.arange(n)[k]); cols.append(j[k]); vals.append(-np.ones(k.sum())); outs.append((yy, xx, ~k))
    A = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    out = np.zeros(dom.shape); out[ys, xs] = spsolve(A.tocsc(), rhs_of(n, outs)); return out
def poisson(dom, pw=0.5):                          # inflation profile 0 (edge) .. 1 (middle) per connected piece, round edge
    u = lap(dom, lambda n, outs: np.ones(n)); lab, nl = nd.label(dom)
    mx = nd.maximum(u, lab, range(1, nl + 1)); mxp = np.r_[1.0, np.maximum(mx, 1e-9)]
    return np.clip(u / mxp[lab], 0, 1) ** pw
def harmonic(dom, bval):                           # smooth base that meets bval on the pixels around dom
    return lap(dom, lambda n, outs: sum(np.where(o, bval[yy, xx], 0.0) for yy, xx, o in outs))
def near(mask, px=2): return nd.binary_dilation(mask, iterations=px)
H = np.full((Hp, Wp), np.nan)
for n in sorted(DOMED, key=lambda n: regs[n]["h"]):                         # back to front
    e, D = RB(n)
    dom = M[n].copy()
    for c in AMODAL.get(regs[n]["base"], []): dom |= M[c] if c in M else False
    for c in INL:
        if (near(M[c], 2) & M[n]).any(): dom |= M[c]
    dom = nd.binary_fill_holes(dom)
    bval = np.where(np.isnan(H), e, np.maximum(e, np.nan_to_num(H) + GAP))   # rise only where a part behind is taller
    base = harmonic(dom, bval); hd = base + D * poisson(dom)
    if regs[n]["base"] in SOFT:                                             # masked blur: no lumps where the rim meets parts of other heights
        sg = SOFT[regs[n]["base"]][2] / RES; w_ = nd.gaussian_filter(dom.astype(float), sg)
        hd = np.where(dom, nd.gaussian_filter(np.where(dom, hd, 0.0), sg) / np.maximum(w_, 1e-6), hd)
    H[M[n]] = hd[M[n]]; regs[n]["H"] = hd; regs[n]["base_h"] = base
    print(f"DOME {n:28s} rim {base[M[n]].min():4.1f}..{base[M[n]].max():4.1f} top {hd[M[n]].max():4.1f}")
HAND_T1 = {"left-hand": 0.55, "right-hand": 0.55}     # user 2026-12-09: hands borrowed from Trophy1 girl: region -> height scale (fit in Work/t1_ear_fit.json)
HAND_TAPER, HAND_SIG, HAND_CUFF, HAND_PIT = 1.2, 0.15, 1.5, 3.5                    # mm: blend from our dome at the outline to T1 relief inside; blur
def t1_src():
    t1 = np.load(P + "/Work/t1girl_depth.npz"); h1 = -t1["Y"]
    h1 = h1[tuple(nd.distance_transform_edt(~np.isfinite(h1), return_distances=False, return_indices=True))]
    return h1, float(t1["x0"]), float(t1["z0"]), float(t1["G"]), json.load(open(P + "/Work/t1_ear_fit.json"))
def t1_sample(h1, tx0, tz0, TG, A, ys, xs, pt=None):
    if pt is None: pt = np.c_[X0 + (xs + 0.5) * RES, Y1 - (ys + 0.5) * RES]
    w = pt @ A[:, :2].T + A[:, 2]; v = np.full((Hp, Wp), np.nan)
    v[ys, xs] = nd.map_coordinates(h1, [(w[:, 1] - tz0) / TG, (w[:, 0] - tx0) / TG], order=1); return v
_t1 = t1_src()
for n, k_ in HAND_T1.items():
    h1, tx0, tz0, TG, fit_ = _t1; dom = M[n]; ys, xs = np.nonzero(near(dom, 3))
    v = t1_sample(h1, tx0, tz0, TG, np.array(fit_[n]), ys, xs)
    er = nd.binary_erosion(dom, iterations=3); det = np.where(er, v - harmonic(er, np.nan_to_num(v)), 0.0)   # T1 hand minus its smooth base
    c_ = np.percentile(det[er], 95); det = np.where(det > c_, c_ + 0.2 * (det - c_), det)   # soft cap: T1 spikes (neighbour parts) at the wrist
    det = nd.gaussian_filter(np.maximum(det, 0.0), HAND_SIG / RES)                  # no dips below the base (T1 neighbour steps leak in as pits)
    ys2, xs2 = np.nonzero(dom); dd = shapely.distance(shapely.points(X0 + (xs2 + 0.5) * RES, Y1 - (ys2 + 0.5) * RES), regs[n]["g"].boundary)
    cuff = regs[n.replace("hand", "cuff")]["g"]; dc = shapely.distance(shapely.points(X0 + (xs2 + 0.5) * RES, Y1 - (ys2 + 0.5) * RES), cuff)
    dcm = np.full((Hp, Wp), 99.0); dcm[ys2, xs2] = dc
    wgt = np.zeros((Hp, Wp)); wgt[ys2, xs2] = np.clip(dd / HAND_TAPER, 0, 1) * np.clip(dc / HAND_CUFF, 0, 1); wgt = wgt * wgt * (3 - 2 * wgt)   # fade at outline + wrist (T1 cuff step)
    old = regs[n]["H"]; b_ = regs[n]["base_h"]; kd = k_ * det
    zc = np.clip((HAND_PIT - dcm) / 1.0, 0, 1); zc = zc * zc * (3 - 2 * zc)    # near the wrist T1's hand ends before ours: never below our dome (no valley)
    kd = nd.gaussian_filter(kd + zc * np.maximum((old - b_) - kd, 0), 0.3 / RES) * zc + kd * (1 - zc)
    new = b_ + wgt * kd + (1 - wgt) * (old - b_)
    H[dom] = new[dom]; regs[n]["H"] = np.where(dom, new, old)
    if os.environ.get("ELF_DBG"): np.save(P + f"/Work/_dbg_{n}.npy", np.where(dom, det, np.nan)); np.save(P + f"/Work/_dbgH_{n}.npy", np.where(near(dom, 8), H, np.nan))
    print(f"HAND_T1 {n:12s} T1 relief {det[er].min():+.2f}..{det[er].max():+.2f}  our dome max {(old - b_)[dom].max():.2f}")
CREASE = ("finger-creases", 0.9, 0.7, 0.3)          # user 2026-12-09: jagged finger lines -> smooth rounded creases: layer, shoulder radius, depth, tip fade share (exact distance, no pixel steps)
def crease_poly(g, par):
    ys, xs = np.nonzero(M[par] & rast(g.buffer(CREASE[1] + 0.2)))
    px, py = X0 + (xs + 0.5) * RES, Y1 - (ys + 0.5) * RES
    d = shapely.distance(shapely.points(px, py), g)                          # exact distance to the crease shape
    t_ = 1 - np.minimum(d, CREASE[1]) / CREASE[1]
    rect = np.asarray(g.minimum_rotated_rectangle.exterior.coords)[:4]; e1, e2 = rect[1] - rect[0], rect[2] - rect[1]
    ax_, a0 = (e1, rect[0]) if np.hypot(*e1) >= np.hypot(*e2) else (e2, rect[1]); L_ = np.hypot(*ax_)
    s = np.clip(((np.c_[px, py] - a0) @ ax_) / L_ ** 2, 0, 1); f = np.clip(np.minimum(s, 1 - s) / CREASE[3], 0, 1); f = f * f * (3 - 2 * f)   # fades to 0 at both tips
    out = np.zeros((Hp, Wp)); out[ys, xs] = -CREASE[2] * f * (1 - np.sqrt(np.clip(1 - t_ ** 2, 0, 1)))
    return nd.gaussian_filter(out, 0.6)
BUMP = ("nose", 0.3, 1.0)                           # user 2026-12-09: stair-stepped nose rim -> soft foot: layer, foot outside edge, ramp inside edge (mm, exact distance)
def bump_poly(g, par, dz):
    F, W = BUMP[1], BUMP[2]
    ys, xs = np.nonzero(M[par] & rast(g.buffer(F + 0.2)))
    px, py = X0 + (xs + 0.5) * RES, Y1 - (ys + 0.5) * RES; pts = shapely.points(px, py)
    d = shapely.distance(pts, g.boundary) * np.where(shapely.contains(g, pts), 1, -1)   # signed, + inside
    e = np.clip((d + F) / (W + F), 0, 1); e = e * e * (3 - 2 * e)
    P = poisson(nd.binary_dilation(rast(g), iterations=int(round(F / RES))), pw=0.8)
    out = np.zeros((Hp, Wp)); out[ys, xs] = dz * P[ys, xs] * e
    return nd.gaussian_filter(out, 0.6)
EAR_T1 = {"left-ear-bowl": "left", "right-ear-bowl": "left"}   # user 2026-12-09: ear insides borrowed from Trophy1 girl (Work/t1girl_depth.npz).
EAR_K, EAR_BAND, EAR_TAPER, EAR_SIG = 1.0, 1.2, 0.6, 0.2         # height scale, zone = bowl + band (mm) inside the rim, fade at zone edge (mm)
# Fit: Scripts/t1_ear_fit.py -> Work/t1_ear_fit.json (SVG mm -> T1 world). T1 right ear is cut off, so the right bowl is warped onto the
# left one (thin-plate spline on mirrored bowl outlines, tips matched) and uses the left-ear relief.
def ear_t1(g, par, src):
    from scipy.interpolate import RBFInterpolator
    t1 = np.load(P + "/Work/t1girl_depth.npz"); h1 = -t1["Y"]; tx0, tz0, TG = float(t1["x0"]), float(t1["z0"]), float(t1["G"])
    h1 = h1[tuple(nd.distance_transform_edt(~np.isfinite(h1), return_distances=False, return_indices=True))]
    A = np.array(json.load(open(P + "/Work/t1_ear_fit.json"))[src])
    zone = g.buffer(EAR_BAND).intersection(regs[par]["g"]); zone = max(parts(zone), key=lambda q: q.area)
    dom = rast(zone); ys, xs = np.nonzero(near(dom, 3)); px, py = X0 + (xs + 0.5) * RES, Y1 - (ys + 0.5) * RES; pt = np.c_[px, py]
    sb = [b for b, s in EAR_T1.items() if s == src and b.startswith(src)][0]
    if not n.startswith(src):                                               # warp this bowl onto the source-side bowl
        fc = np.asarray(regs["face"]["g0"].centroid.coords[0])
        def ring(q, flip):
            q = shapely.geometry.polygon.orient(q, 1.0); c = np.asarray(q.exterior.coords)[:-1]
            k = np.argmax(np.hypot(*(c - fc).T)); c = np.roll(c, -k, 0); c = c[::-1] if flip else c
            lr = shapely.LinearRing(c); return np.array([lr.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, 120, endpoint=False)])
        a_, b_ = ring(g, True), ring(mods[sb][1], False)
        pt = RBFInterpolator(a_, b_, kernel="thin_plate_spline", smoothing=1e-3)(pt)
    w = pt @ A[:, :2].T + A[:, 2]
    v = np.full((Hp, Wp), np.nan); v[ys, xs] = nd.map_coordinates(h1, [(w[:, 1] - tz0) / TG, (w[:, 0] - tx0) / TG], order=1)
    det = harmonic(dom, np.nan_to_num(v)) ; det = np.where(dom, v - det, 0.0)                 # T1 relief minus its smooth base
    ys2, xs2 = np.nonzero(dom); dd = shapely.distance(shapely.points(X0 + (xs2 + 0.5) * RES, Y1 - (ys2 + 0.5) * RES), zone.boundary)
    f = np.zeros((Hp, Wp)); f[ys2, xs2] = np.clip(dd / EAR_TAPER, 0, 1); f = f * f * (3 - 2 * f)
    return nd.gaussian_filter(EAR_K * det * f, EAR_SIG / RES), zone
EAR_ZONES = {}
for n, (par, g, dz) in mods.items():                                        # nose bump / ear bowls / finger creases
    if n in EAR_T1:
        prof, EAR_ZONES[par] = ear_t1(g, par, EAR_T1[n]); m = M[par]
        H[m] += prof[m]; regs[par]["H"] = np.where(m, regs[par]["H"] + prof, regs[par]["H"]); print(f"EAR_T1 {n:16s} on {par:14s} {prof[m].min():+.2f}..{prof[m].max():+.2f}"); continue
    if n.split("_")[0] == BUMP[0]:
        prof = bump_poly(g, par, dz); m = M[par]
        H[m] += prof[m]; regs[par]["H"] = np.where(m, regs[par]["H"] + prof, regs[par]["H"]); print(f"BUMP {n:16s} on {par:14s} max {prof.max():+.2f}"); continue
    if n.split("_")[0] == CREASE[0]:
        if par in HAND_T1: continue                                         # T1 hands carry their own finger gaps
        prof = crease_poly(g, par); m = M[par]
        H[m] += prof[m]; regs[par]["H"] = np.where(m, regs[par]["H"] + prof, regs[par]["H"]); print(f"CREASE {n:16s} on {par:14s} min {prof.min():+.2f}"); continue
    gm = rast(g); m = gm & M[par]; prof = nd.gaussian_filter(dz * poisson(gm, pw=0.8 if dz > 0 else 0.45), 1.0)
    H[m] += prof[m]; regs[par]["H"] = np.where(m, regs[par]["H"] + prof, regs[par]["H"])
    print(f"MOD {n:16s} on {par:14s} {dz:+.1f}")
for n in INL:
    off, D, par = INLAY[regs[n]["base"]]
    if par is None: par = max((m for m in regs if m != n and "H" in regs[m]), key=lambda m: (near(M[n], 2) & M[m]).sum())
    dom = M[n].copy()
    for c in INL:                                                           # inlays sitting on this one run under it
        if c != n and "H" not in regs[c] and (near(M[c], 2) & M[n]).any() and INLAY[regs[c]["base"]][2] in (None, n): dom |= M[c]
    hd = regs[par]["H"] + off + D * poisson(nd.binary_fill_holes(dom)); regs[n]["H"] = hd; H[M[n]] = hd[M[n]]; regs[n]["parent"] = par
    print(f"INLAY {n:22s} on {par:22s} {off:+.2f}")
for n, gm in grooves.items():                                              # rounded grooves follow the surface
    if n in EAR_ZONES: gm = gm.difference(EAR_ZONES[n])                          # T1 ear relief has its own groove
    if gm.is_empty: continue
    soft = nd.gaussian_filter(rast(gm).astype(float), 0.25 / RES); soft = np.clip(soft / max(soft.max(), 1e-6), 0, 1)
    m = M[n]; H[m] -= GROOVE_D * soft[m]
bgm = ~np.any(list(M.values()), axis=0)
_lab, _n = nd.label(bgm); _sz = nd.sum(bgm, _lab, range(1, _n + 1))
bgm = np.isin(_lab, 1 + np.nonzero(_sz >= 50)[0])                           # raster specks between regions are not background
for n, r in regs.items():
    ring = near(M[n]) & ~M[n]; nb = list(H[ring & ~bgm & ~np.isnan(H)])
    lo = min(nb) if nb else 99
    if (ring & bgm).any(): lo = min(lo, POCKET)
    r["d0"] = round(max(0.0, min(lo, np.nanmin(H[M[n]])) - 0.3), 2)
for n, r in sorted(regs.items(), key=lambda kv: np.nanmax(H[M[kv[0]]])):
    print(f"  {n:28s} {r['color']:9s} d0 {r['d0']:4.1f} top {np.nanmax(H[M[n]]):4.1f} area {r['g'].area:6.1f}" + (f" grooves {grooves[n].area:.1f}" if n in grooves else ""))
print("SIZE", [round(v, 1) for v in full.bounds], "max height", round(float(np.nanmax(H)), 2))

# ---------- per-region height fields (filled outward so Blender's prism cut gives exact walls) + JSON ----------
npz = {"RES": RES, "X0": X0, "Y1": Y1}
for n in regs:
    m = M[n] if M[n].any() else ~np.isnan(H)
    _, (iy, ix) = nd.distance_transform_edt(~m, return_indices=True)
    Hn = np.nan_to_num(np.where(m, H, H[iy, ix]), nan=POCKET)
    ys, xs = np.nonzero(near(rast(regs[n]["g"]), 4)); i0, i1, j0, j1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    npz[n] = Hn[i0:i1, j0:j1].astype(np.float32); npz[n + "_ij"] = np.array([i0, j0])
np.savez_compressed(P + "/Work/elf_dome.npz", **npz)
def tri(g):
    res = []
    g = g.buffer(-0.005, join_style=2).buffer(0.005, join_style=2).simplify(0.005)                  # rings touching at a point -> separate (else non-manifold prism, boolean fails)
    for p in parts(g):
        p = Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > 0.02])
        if p.is_empty or p.area < 0.02: continue
        p = shapely.segmentize(p, 0.6); t = shapely.constrained_delaunay_triangles(p)
        res.append({"tris": [list(q.exterior.coords)[:3] for q in t.geoms], "rings": [list(p.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in p.interiors]})
    return res
cols = sorted({r["color"] for r in regs.values()})
J = {"source": "ElfGirl_v2", "size": [round(v, 3) for v in full.bounds], "hex": {c: HEXF[c] for c in cols}, "regions": [
     {"name": n, "color": r["color"], "d0": r["d0"], "top": round(float(np.nanmax(H[M[n]])), 3), "polys": tri(r["g"].simplify(0.01))} for n, r in regs.items() if M[n].any()]}
json.dump(J, open(P + "/Work/elf_dome.json", "w"))
open(P + "/Work/elf_silhouette.wkt", "w").write(full.wkt)

# ---------- 2D shaded preview ----------
Cm = np.zeros((Hp, Wp, 3))
for n, r in regs.items(): Cm[M[n]] = tuple(int(HEXF[r["color"]][i:i + 2], 16) for i in (1, 3, 5))
Hs = np.nan_to_num(H, nan=0.0); gy, gx = np.gradient(Hs, RES); nrm = np.dstack([-gx, gy, np.ones_like(gx)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
L_ = np.array([-0.5, 0.6, 0.62]); L_ /= np.linalg.norm(L_); sh = np.clip(nrm @ L_, 0, 1) * 0.75 + 0.3
img = np.clip(Cm * sh[..., None], 0, 255); img[np.isnan(H)] = 45
Image.fromarray(img.astype(np.uint8)).resize((Wp * 2, Hp * 2), Image.LANCZOS).save(OUT + "/elf_v2_preview.png")
print("PREVIEW", OUT + "/elf_v2_preview.png")
