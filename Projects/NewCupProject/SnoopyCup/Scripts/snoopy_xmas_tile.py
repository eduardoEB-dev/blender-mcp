# Snoopy + one-line "MERRY X-MAS" (variant of snoopy_tile.py): letters reused from the Merry Christmas
# svg (MERRY + M,A,S of CHRISTMAS, same fixes), X and hyphen drawn to match; letter size = Merry Christmas cup.
# Clean Snoopy layers so they tile exactly, lay out Snoopy + text in
# cup-surface mm (u = arc from front, z = height), triangulate, write json for snoopy_decal.py.
# Run: python -I snoopy_xmas_tile.py <scripts_dir> <out.json>
import json, sys, shapely
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from shapely.affinity import affine_transform, rotate
import numpy as np
sys.path.insert(0, sys.argv[1]); from snoopy_svg2d import L, T

WIDTH = None                  # snoopy arc width (mm); None = largest that leaves room for text
W_MAX = 60.0                  # auto-fit cap (grip panels start ~50deg = +-36.6mm arc)
Z_TOP = 116.84 - 3.592        # art top: 3.592mm below cup top (z 116.84)
TEXT_PX_MM = 1.2 * 40.35      # letter scale = Merry Christmas cup (text 1.2 x 40.35mm art over svg text width)
TEXT_BOLD = 0.175             # thicken solid letters per side (mm): ~0.85 -> ~1.2mm strokes
TEXT_GAP = 0.3                # min clearance text <-> art (mm)
Z_RECESS = 31.5               # spigot recess edge (wall leaves R below this)
Z_MIN = Z_RECESS + 1.0        # text bottom limit
TILT = 0.0                    # art drawn upright (deg, ccw positive)

def to_mm(g, s, cx, y0, ztop):  # svg px (y down) -> (u, z)
    return affine_transform(g, [s, 0, 0, -s, -cx * s, ztop + y0 * s])

def clean(g, r=1.5):  # drop slivers / specks
    g = g.buffer(-r).buffer(r)
    return unary_union([p for p in getattr(g, 'geoms', [g]) if p.area > 200])

def silhouette(layers):  # union of all colors, holes + hairline gaps filled
    u = unary_union(list(layers.values()))
    return unary_union([Polygon(p.exterior) for p in getattr(u, "geoms", [u])]).buffer(2).buffer(-2)

# art: black outline wins, colors fill the rest, every gap -> black
sil = silhouette(L)
art = {n: clean(L[n].difference(L["Black"])) for n in L if n != "Black"}
art["Black"] = clean(sil.difference(unary_union(list(art.values()))), 0.5)
if TILT:
    c = sil.centroid; sil = rotate(sil, -TILT, origin=c); art = {n: rotate(g, -TILT, origin=c) for n, g in art.items()}
# text: one solid part = inner letter shape (outline dropped), cracks where outline cut it healed
R_LETTERS = (2, 3, 7)  # letter index in reading order (MERRY CHRISTMAS): R, R, R -> rebuilt
def smooth(p, r): return p.buffer(r).buffer(-r).buffer(-25).buffer(25)
def fix_r(p):  # svg R reads as a P with a jumbled leg -> even bowl ring around counter + straight leg
    x0, y0, x1, y1 = p.bounds
    hole = Polygon(max(p.interiors, key=lambda h: Polygon(h).area)); hx0, hy0, hx1, hy1 = hole.bounds
    st = p.intersection(box(x0 - 5, (hy0 + hy1) / 2 - 5, hx0, (hy0 + hy1) / 2 + 5)).bounds; sw = st[2] - st[0]
    stem = p.intersection(box(x0 - 5, y0 - 5, hx0 + 1, y1 + 5))
    ring = hole.buffer(sw).difference(hole).intersection(box(hx0 - sw * 0.5, y0 - 5, x1 + 50, y1))
    bowl = unary_union([stem, ring]).intersection(p.buffer(5).union(hole.buffer(sw)))
    leg = LineString([((hx0 + hx1) / 2, hy1 + sw * 0.5), (x1 - sw * 0.55, y1 + sw)]).buffer(sw / 2, cap_style="flat")
    return smooth(unary_union([bowl, leg.intersection(box(x0, y0, x1 + sw, y1))]), 40)
Y_LETTERS = (4,)  # Y: left arm ends in a stepped foot with a crease -> straight arm into stem
def sl(p, y): return p.intersection(box(p.bounds[0] - 5, y - 3, p.bounds[2] + 5, y + 3))
def fix_y(p):
    x0, y0, x1, y1 = p.bounds
    sb = sl(p, y1 - (y1 - y0) * 0.15).bounds; sw = sb[2] - sb[0]       # stem slice
    crotch = max(cy for cy in range(int(y0), int(y1), 4) if len(getattr(sl(p, cy), 'geoms', [0])) > 1)
    gap = sorted(sl(p, crotch - 4).geoms, key=lambda q: q.bounds[0]); cx = (gap[0].bounds[2] + gap[1].bounds[0]) / 2
    body = p.difference(Polygon([(x0 - 5, y0 - 5), (cx, y0 - 5), (cx, crotch), (sb[0], crotch + sw), (sb[0], y1 + 5), (x0 - 5, y1 + 5)]))  # right stroke only
    left = lambda y: sorted(getattr(sl(p, y), 'geoms', [sl(p, y)]), key=lambda q: q.bounds[0])[0].bounds
    l1, l2 = left(y0 + 15), left(crotch - 10)
    c1 = ((l1[0] + l1[2]) / 2, y0 + 15); end = ((sb[0] + sb[2]) / 2, crotch + sw * 0.8)  # arm meets stem centerline
    d = (end[0] - c1[0], end[1] - c1[1]); n = (d[0] ** 2 + d[1] ** 2) ** 0.5
    arm = LineString([(c1[0] - d[0] / n * 60, c1[1] - d[1] / n * 60), end]).buffer(((l1[2] - l1[0]) + (l2[2] - l2[0])) / 4)
    return smooth(unary_union([body, arm.intersection(box(x0 - 50, y0, sb[2], y1))]), 40)
letters = sorted(clean(T["White"].difference(T["Red"]), 0.5).geoms, key=lambda q: (q.centroid.y > (T["Red"].bounds[1] + T["Red"].bounds[3]) / 2, q.bounds[0]))
fixed = [fix_r(q) if k in R_LETTERS else fix_y(q) if k in Y_LETTERS else smooth(q, 25) for k, q in enumerate(letters)]
merry, mas = fixed[:5], fixed[11:14]
from shapely.affinity import translate
cap0, cap1 = min(q.bounds[1] for q in merry), max(q.bounds[3] for q in merry)  # MERRY cap height (px)
mas = [translate(q, 0, cap1 - max(m.bounds[3] for m in mas)) for q in mas]      # CHRISTMAS baseline -> MERRY's
sw = 97.0                                   # stroke width (px), = R stem
kern = merry[1].bounds[0] - merry[0].bounds[2]  # letter gap in MERRY
space = 3.5 * kern                          # word gap
xw = 0.9 * (mas[0].bounds[2] - mas[0].bounds[0])  # X width ~ M
def stroke(a, b): return LineString([a, b]).buffer(sw / 2, cap_style="flat")
x0_ = merry[-1].bounds[2] + space
X = unary_union([stroke((x0_ + sw * 0.45, cap0 - 60), (x0_ + xw - sw * 0.45, cap1 + 60)),
                 stroke((x0_ + xw - sw * 0.45, cap0 - 60), (x0_ + sw * 0.45, cap1 + 60))]).intersection(box(x0_, cap0, x0_ + xw, cap1))
X = smooth(X, 40)
hm = (cap0 + cap1) / 2; hx0 = X.bounds[2] + kern
hyph = smooth(box(hx0, hm - sw * 0.45, hx0 + 2.6 * sw, hm + sw * 0.45), 25)
dx = hyph.bounds[2] + kern - mas[0].bounds[0]
mas = [translate(q, dx, 0) for q in mas]
fill = unary_union(merry + [X, hyph] + mas)
tx0, ty0, tx1, ty1 = silhouette(T).bounds  # svg text extent: sets letter scale
cx_ = (fill.bounds[0] + fill.bounds[2]) / 2  # center the new line

def layout(w):  # -> (art mm dict, art sil mm, text mm dict, text sil mm)
    x0, y0, x1, y1 = sil.bounds; s = w / (x1 - x0)
    a = {n: to_mm(g, s, (x0 + x1) / 2, y0, Z_TOP) for n, g in art.items()}
    asil = to_mm(sil, s, (x0 + x1) / 2, y0, Z_TOP)
    ts = TEXT_PX_MM / (tx1 - tx0)
    t0 = to_mm(fill, ts, cx_, ty0, 0).buffer(TEXT_BOLD, join_style="round")
    m = lambda zt: affine_transform(t0, [1, 0, 0, 1, 0, zt])
    zt = asil.bounds[1] - t0.bounds[3]  # text top at art bottom
    while m(zt).distance(asil) < TEXT_GAP: zt -= 0.05  # slide down, no trim
    while zt < asil.bounds[3] and m(zt + 0.05).distance(asil) >= TEXT_GAP + 0.05: zt += 0.05  # nestle up if room
    return a, asil, {"Text": m(zt)}, m(zt)

if WIDTH is None:
    lo, hi = 20.0, W_MAX
    while hi - lo > 0.05:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if layout(mid)[3].bounds[1] >= Z_MIN else (lo, mid)
    WIDTH = lo
a, asil, t, ts_ = layout(WIDTH)
assert ts_.bounds[1] >= Z_MIN, f"text bottom {ts_.bounds[1]:.2f} too close to recess"
b, tb = asil.bounds, ts_.bounds
print(f"snoopy {b[2]-b[0]:.2f} x {b[3]-b[1]:.2f} mm, z {b[1]:.2f}..{b[3]:.2f}")
print(f"text {tb[2]-tb[0]:.2f} x {tb[3]-tb[1]:.2f} mm, z {tb[1]:.2f}..{tb[3]:.2f}, gap {ts_.distance(asil):.2f}")

cols = dict(a); cols.update(t)
out = {}
for n, g in cols.items():
    g = shapely.segmentize(g.simplify(0.012), 0.35)   # dense boundary for bending
    tris = shapely.constrained_delaunay_triangles(g)
    out[n] = [list(tr.exterior.coords)[:3] for tr in tris.geoms]
    print(n, f"{g.area:.0f}mm2", len(getattr(g, 'geoms', [g])), "tris", len(out[n]))
json.dump(out, open(sys.argv[2], "w"))
