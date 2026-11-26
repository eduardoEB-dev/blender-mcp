# Clean Grinch layers so they tile exactly, lay out Grinch + "Santa Hates You" text in
# cup-surface mm (u = arc from front, z = height), triangulate, write json for grinch_decal.py.
# Run: python -I grinch_tile.py <scripts_dir> <out.json>
import json, sys, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.affinity import affine_transform, rotate
from shapely.geometry import box
import numpy as np
sys.path.insert(0, sys.argv[1]); from grinch_svg2d import L, load_file

TEXT_SVG = r"G:/gimp-mcp/Projects/SVG/SVGs Drafts/SantaHatesYou_v4.svg"
WIDTH = 56.0                  # grinch arc width (mm)
Z_TOP = 116.84 - 3.592        # grinch top: 3.592mm below cup top (z 116.84)
TEXT_W = 35.19                # text width (mm); None = largest that clears grinch
TEXT_GAP = 0.3                # min clearance text <-> grinch (mm)
Z_MIN = 35.9 + 0.44           # auto-fit (TEXT_W None): text bottom limit
Z_RECESS = 31.5               # spigot recess edge (wall leaves R below this)

def to_mm(g, s, cx, y0, ztop):  # svg px (y down) -> (u, z)
    return affine_transform(g, [s, 0, 0, -s, -cx * s, ztop + y0 * s])

def clean(g, r=1.5):  # drop slivers / specks
    g = g.buffer(-r).buffer(r)
    return unary_union([p for p in getattr(g, 'geoms', [g]) if p.area > 200])

allu = unary_union(list(L.values()))
sil = unary_union([Polygon(p.exterior) for p in getattr(allu, "geoms", [allu])]).buffer(2).buffer(-2)
cols = {}
for n in ("Green", "Red", "White"): cols[n] = clean(L[n].difference(L["Black"]))
cols["Black"] = clean(sil.difference(unary_union([cols[n] for n in ("Green", "Red", "White")])), 0.5)
# level: art is drawn tilted -> fit line to bottom edge of ledge under face, rotate it flat
x0, y0, x1, y1 = sil.bounds
xs = np.linspace(x0 + (x1 - x0) * 0.29, x1 - (x1 - x0) * 0.29, 41)
ys = [sil.intersection(box(x - 1, y0 + (y1 - y0) * 0.76, x + 1, y0 + (y1 - y0) * 0.92)).bounds[3] for x in xs]
tilt = np.degrees(np.arctan(np.polyfit(xs, ys, 1)[0]))
print(f"grinch art tilt {tilt:.2f} deg -> leveled")
c = sil.centroid
sil = rotate(sil, -tilt, origin=c)
cols = {n: rotate(g, -tilt, origin=c) for n, g in cols.items()}
x0, y0, x1, y1 = sil.bounds
s = WIDTH / (x1 - x0)
cols = {n: to_mm(g, s, (x0 + x1) / 2, y0, Z_TOP) for n, g in cols.items()}
grinch = to_mm(sil, s, (x0 + x1) / 2, y0, Z_TOP)

# text: largest width that fits under the grinch (between hands) with clearance, above recess
txt = clean(load_file(TEXT_SVG), 0.5)
tx0, ty0, tx1, ty1 = txt.bounds
def place(w):
    ts = w / (tx1 - tx0); h = (ty1 - ty0) * ts
    zt = grinch.bounds[3]
    while zt - h >= Z_MIN:  # slide down until clear of grinch
        g = to_mm(txt, ts, (tx0 + tx1) / 2, ty0, zt)
        if g.distance(grinch) >= TEXT_GAP: return g
        zt -= 0.1
lo, hi = 10.0, WIDTH
while hi - lo > 0.05:
    m = (lo + hi) / 2
    lo, hi = (m, hi) if place(m) else (lo, m)
if TEXT_W:  # fixed size: slide down from ledge until clear of grinch (no trimming)
    ts = TEXT_W / (tx1 - tx0); zt = grinch.bounds[3]
    while (g := to_mm(txt, ts, (tx0 + tx1) / 2, ty0, zt)).distance(grinch) < TEXT_GAP: zt -= 0.05
    assert g.bounds[1] >= Z_RECESS + 1.0, f"text bottom {g.bounds[1]:.2f} too close to recess"
    cols["Text"] = g
else:
    cols["Text"] = place(lo)
b = cols["Text"].bounds
print(f"grinch {grinch.bounds[2]-grinch.bounds[0]:.2f} x {grinch.bounds[3]-grinch.bounds[1]:.2f} mm, z {grinch.bounds[1]:.2f}..{grinch.bounds[3]:.2f}")
print(f"text {b[2]-b[0]:.2f} x {b[3]-b[1]:.2f} mm, z {b[1]:.2f}..{b[3]:.2f}, gap {cols['Text'].distance(grinch):.2f}")

out = {}
for n, g in cols.items():
    g = shapely.segmentize(g.simplify(0.012), 0.35)   # dense boundary for bending
    tris = shapely.constrained_delaunay_triangles(g)
    out[n] = [list(t.exterior.coords)[:3] for t in tris.geoms]
    print(n, f"{g.area:.0f}mm2", len(getattr(g, 'geoms', [g])), "tris", len(out[n]))
json.dump(out, open(sys.argv[2], "w"))
