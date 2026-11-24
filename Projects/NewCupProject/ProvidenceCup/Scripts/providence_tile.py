# Clean Providence "P" layers so they tile exactly, lay out in cup-surface mm
# (u = arc from front, z = height), triangulate, write json for providence_decal.py.
# Run: python -I providence_tile.py <scripts_dir> <out.json>
import json, sys, shapely
from shapely.ops import unary_union
from shapely.affinity import affine_transform
sys.path.insert(0, sys.argv[1]); from svg2d import load_file

SVG = r"D:/gimp-mcp/Projects/SVG/Providence/Drafts/Providence_v1/Providence"  # <SVG>_<Color>.svg
COLORS = ("Pink", "White", "Navy")
HEIGHT = 70.0                 # logo height (mm), width follows svg aspect
Z_RECESS = 31.5               # spigot recess edge (wall leaves R below this)
Z_MIN = Z_RECESS + 1.0        # logo bottom limit
Z_TOP_MAX = 116.84 - 3.592    # logo top limit: 3.592mm below cup top (z 116.84)

def to_mm(g, s, cx, y0, ztop):  # svg px (y down) -> (u, z)
    return affine_transform(g, [s, 0, 0, -s, -cx * s, ztop + y0 * s])

def clean(g, r=1.5):  # drop slivers / specks
    g = g.buffer(-r).buffer(r)
    return unary_union([p for p in getattr(g, 'geoms', [g]) if p.area > 200])

L = {n: load_file(f"{SVG}_{n}.svg") for n in COLORS}
# white separator wins, navy fills inside, pink outside; hairline gaps -> white. P counter stays open.
sil = unary_union(list(L.values())).buffer(2).buffer(-2)
art = {"Navy": clean(L["Navy"].difference(L["White"]))}
art["Pink"] = clean(L["Pink"].difference(L["White"]).difference(art["Navy"]))
art["White"] = clean(sil.difference(unary_union([art["Navy"], art["Pink"]])), 0.5)

x0, y0, x1, y1 = sil.bounds; s = HEIGHT / (y1 - y0)
ztop = (Z_MIN + Z_TOP_MAX + HEIGHT) / 2  # centered in free band above spigot
assert ztop <= Z_TOP_MAX and ztop - HEIGHT >= Z_MIN
out = {}
for n, g in art.items():
    g = to_mm(g, s, (x0 + x1) / 2, y0, ztop)
    if n == "Pink": b = g.bounds; print(f"logo {b[2]-b[0]:.2f} x {b[3]-b[1]:.2f} mm, z {b[1]:.2f}..{b[3]:.2f}")
    g = shapely.segmentize(g.simplify(0.012), 0.35)   # dense boundary for bending
    tris = shapely.constrained_delaunay_triangles(g)
    out[n] = [list(tr.exterior.coords)[:3] for tr in tris.geoms]
    print(n, f"{g.area:.0f}mm2", len(getattr(g, 'geoms', [g])), "tris", len(out[n]))
json.dump(out, open(sys.argv[2], "w"))
