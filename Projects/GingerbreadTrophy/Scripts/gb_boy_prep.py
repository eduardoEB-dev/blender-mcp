"""BOY step 1 (system python, shapely): SVG shapes -> print-scale outlines for gb_boy.py.
Run: python -I G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_boy_prep.py [out_root]
In : Work/gb_svg.json (gb_svg.py, RAW mm). Out: Work/gb_boy_shapes.json (PRINT mm = raw x K, x = mesh x, z = mesh z).
Per part: 'piece' outline (= SVG shape) + 'slot' outline (piece + GAP per side). Bow = bow_L + bow_R + knot unioned (one red piece),
knot kept as 'raise' (stands KNOT_UP more). Joint: recessed inlay, glue, 0.15/side, insertion = straight back (-Y -> +Y)."""
import sys, json
from shapely.geometry import Polygon
from shapely.ops import unary_union
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
OUT = (sys.argv[1].rstrip("/\\") + "/") if len(sys.argv) > 1 else P
K, GAP = 0.773, 0.15
S = json.load(open(OUT + "Work/gb_svg.json"))["shapes"]
poly = lambda n: Polygon([(x * K, z * K) for x, z in S[n]["xz"]]).buffer(0)
def ring(g):
    g = g.simplify(0.01); c = list(g.exterior.coords)[:-1]
    return [[round(x, 4), round(z, 4)] for x, z in c]
parts = {}
def add(name, colour, g, kind, raise_=None):
    assert g.geom_type == "Polygon" and g.is_valid, (name, g.geom_type)
    parts[name] = dict(colour=colour, kind=kind, piece=ring(g), slot=ring(g.buffer(GAP, join_style=1)), area=round(g.area, 2),
                       size=[round(g.bounds[2] - g.bounds[0], 2), round(g.bounds[3] - g.bounds[1], 2)])
    if raise_ is not None: parts[name]["raise"] = ring(raise_)
for n in ("eye_L", "eye_R", "mouth"): add(n, "Black", poly(n), "flat")
for n in ("button_top", "button_bot"): add(n, "Red", poly(n), "flat")
add("bow", "Red", unary_union([poly("bow_L"), poly("bow_R"), poly("bow_knot")]), "flat", raise_=poly("bow_knot").buffer(-0.05))   # -0.05: knot wall never coincides with the bow outline
# white icing v2: not here (all-round strips: gb_ice_scan.py -> gb_ice_prep.py -> gb_boy.py)
json.dump(dict(units="print mm (raw x 0.773), x = mesh x, z = mesh z", K=K, gap=GAP, parts=parts), open(OUT + "Work/gb_boy_shapes.json", "w"))
for n, p in parts.items(): print(f"{p['colour']:5s} {n:12s} {p['kind']:5s} size {p['size']} area {p['area']}")
print("parts", len(parts))
