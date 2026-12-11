# Fit cap text SVGs onto the layout placed in Bambu (painted text in Grinch Cup_Cooler.3mf), shrink
# to clear the new straw hole, triangulate -> json for grinch_caps.py. Coordinates: cap print frame
# (cap face on bed at z=0, viewed from above the bed = text mirrored, like the painted source).
# Run: python -I grinch_caps_2d.py <scripts_dir> <out.json>
import json, re, sys, zipfile, struct
import numpy as np, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely.affinity import affine_transform, scale
from scipy.optimize import minimize
sys.path.insert(0, sys.argv[1]); from grinch_svg2d import load_file

ROOT = r"G:/Blender/blender-mcp/Projects/NewCupProject"
SRC = f"{ROOT}/GrinchCup/Grinch Cup_Cooler.3mf"
CAP = f"{ROOT}/NewSTL/cap.stl"
SVG = r"G:/gimp-mcp/Projects/SVG/SVGs Drafts"
LIDS = {  # lid -> {color: (svg, bambu paint code)}
    "Merry Grinchmas": {"Red": (f"{SVG}/MerryGrinchmas_v1/MerryGrinchmas_Red.svg", "8"),
                        "Green": (f"{SVG}/Grinchmas_v3/Grinchmas_Green.svg", "0C")},
    "Mean One": {"Red": (f"{SVG}/MeanOneMrGrinch_v1.svg", "8")},
}
TEXT_SCALE = 0.90     # new straw hole is 4mm closer to center
HOLE_GAP = 0.5        # min text clearance to straw hole / face edge (mm)

def union_tris(tri):
    return unary_union([Polygon(t[:, :2]).buffer(1e-4) for t in tri if Polygon(t[:, :2]).area > 1e-9]).buffer(-1e-4)

# targets: painted text footprints of the two merged caps
z = zipfile.ZipFile(SRC)
ms = z.read("Metadata/model_settings.config").decode(); root = z.read("3D/3dmodel.model").decode()
target = {}
for oid, body in re.findall(r'<object id="(\d+)">(.*?)</object>', ms, re.S):
    if "Merged Parts" not in body: continue
    path = re.search(rf'<object id="{oid}"[^>]*>\s*<components>\s*<component p:path="([^"]+)"', root).group(1)
    t = z.read(path.lstrip("/")).decode()
    V = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', t), float)
    tl = re.findall(r'<triangle ([^/]*)/>', t)
    T = np.array([[int(x) for x in re.findall(r'v[123]="(\d+)"', s)] for s in tl])
    P = np.array([(re.search(r'paint_color="([^"]*)"', s) or [0, ""])[1] for s in tl])
    lid = "Merry Grinchmas" if len(set(P) - {""}) == 2 else "Mean One"
    target[lid] = {c: union_tris(V[T[P == c]]) for c in set(P) - {""}}

# new cap face (z=0) -> straw hole + edge
b = open(CAP, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
cv = np.frombuffer(b[84:84 + n * 50], dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])["v"].astype(float)
face = union_tris(cv[np.all(np.abs(cv[:, :, 2]) < 2e-3, axis=1)])

def fit(src, tgt):
    """similarity (+ optional mirror) mapping src -> tgt, maximizing overlap"""
    sc0 = np.sqrt(tgt.area / src.area); cs = np.array(src.centroid.coords[0]); ct = np.array(tgt.centroid.coords[0])
    def place(p, m):
        th, s, dx, dy = p; c, si = np.cos(th) * s, np.sin(th) * s
        a, bb, d, e = c, -si * m, si, c * m          # m=-1 mirrors y
        return affine_transform(src, [a, bb, d, e, ct[0] + dx - (a * cs[0] + bb * cs[1]), ct[1] + dy - (d * cs[0] + e * cs[1])])
    cost = lambda p, m: 1 - place(p, m).intersection(tgt).area / place(p, m).union(tgt).area
    best = None
    for m in (1, -1):
        for th in np.radians(np.arange(0, 360, 4)):
            c = cost((th, sc0, 0, 0), m)
            if best is None or c < best[0]: best = (c, th, m)
    _, th, m = best
    r = minimize(lambda p: cost(p, m), (th, sc0, 0, 0), method="Nelder-Mead",
                 options={"xatol": 1e-5, "fatol": 1e-6, "maxiter": 2000, "initial_simplex": None})
    g = place(r.x, m)
    print(f"   fit IoU {1 - r.fun:.4f}  rot {np.degrees(r.x[0]) % 360:.2f}deg  scale {r.x[2 - 1]:.5f}mm/px  mirror {m == -1}")
    return g

out = {}
for lid, cols in LIDS.items():
    print(lid)
    g = {}
    for col, (svg, code) in cols.items():
        print(f"  {col}: {svg.split('/')[-1]}")
        g[col] = fit(load_file(svg), target[lid][code])
    allg = unary_union(list(g.values())); x0, y0, x1, y1 = allg.bounds; c = ((x0 + x1) / 2, (y0 + y1) / 2)
    g = {k: scale(v, TEXT_SCALE, TEXT_SCALE, origin=c) for k, v in g.items()}
    allg = unary_union(list(g.values()))
    hole = Polygon(face.interiors[0]); edge = Polygon(face.exterior).exterior
    print(f"  after {TEXT_SCALE:.0%}: gap to straw hole {allg.distance(hole):.2f}mm, to face edge {allg.distance(edge):.2f}mm")
    keep = face.buffer(-HOLE_GAP)
    lo = {}
    for k, v in g.items():
        clipped = v.intersection(keep)
        if v.area - clipped.area > 1e-3: print(f"  WARNING {k}: {v.area - clipped.area:.3f}mm2 clipped at hole/edge")
        lo[k] = clipped
    if len(lo) == 2:
        ov = lo["Red"].intersection(lo["Green"]).area
        if ov > 1e-6: print(f"  red/green overlap {ov:.3f}mm2 -> green trimmed"); lo["Green"] = lo["Green"].difference(lo["Red"])
    out[lid] = {}
    for k, v in lo.items():
        v = shapely.segmentize(v.simplify(0.01), 0.5)
        tris = shapely.constrained_delaunay_triangles(v)
        out[lid][k] = [list(t.exterior.coords)[:3] for t in tris.geoms]
        print(f"  {k}: {v.area:.1f}mm2, {len(getattr(v, 'geoms', [v]))} pieces, {len(out[lid][k])} tris")
json.dump(out, open(sys.argv[2], "w"))
