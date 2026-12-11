"""55 % name plate STLs from the full-size ones, for the 0.2 nozzle. Heights = whole 0.12 layers. Names 12 % bigger than plain 55 % (Mini Toddler less),
all strokes + snowflakes thickened to ~2 lines (0.44). python -I  -> STL/Size55/NamePlates + Work/s55_nameplates.png"""
import numpy as np, glob, os, shapely
from shapely import affinity as A
from shapely.geometry import box
from shapely.ops import unary_union
from PIL import Image, ImageDraw
R = "G:/Blender/blender-mcp/Projects/NPMixUp/"; D = R + "STL/"; O = D + "Size55/NamePlates/"; dt = np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]); K = .55
Z = {"Plate": {0: 0, 1.2: .82}, "Frame": {0: 0, 2.4: 1.54}}; Z0, Z1 = .81, 1.42; S = 24
rd = lambda p: np.frombuffer(open(p, "rb").read()[84:], dt).copy()
def wr(p, t):
    r = np.zeros(len(t), dt); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); r["n"] = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12); r["v"] = t.reshape(-1, 9); open(p, "wb").write(b"\0" * 80 + np.uint32(len(r)).tobytes() + r.tobytes())
for k, m in Z.items():
    t = rd(D + f"NamePlates/NamePlate_{k}.stl")["v"].reshape(-1, 3, 3).copy(); z = t[:, :, 2].copy(); t[:, :, :2] *= K
    for a, b in m.items(): t[:, :, 2][np.abs(z - a) < .01] = b
    wr(O + f"NamePlate55_{k}.stl", t)
def extrude(G):
    out = []
    for g in getattr(G, "geoms", [G]):
        g = shapely.geometry.polygon.orient(g); tr = [np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms]
        for t in tr:
            if (t[1] - t[0])[0] * (t[2] - t[0])[1] - (t[1] - t[0])[1] * (t[2] - t[0])[0] < 0: t = t[::-1]
            out += [np.c_[t, [Z1] * 3], np.c_[t[::-1], [Z0] * 3]]
        for ring in [g.exterior, *g.interiors]:
            c = np.array(ring.coords)
            for p, q in zip(c, c[1:]): a, b, e, f = (*p, Z0), (*q, Z0), (*q, Z1), (*p, Z1); out += [np.array([a, b, e]), np.array([a, e, f])]
    return np.array(out)
def opened(g, w): return g.buffer(-w / 2).buffer(w / 2 * 1.02)
sheet = []
for p in sorted(glob.glob(D + "NamePlates/NamePlate_Text_*.stl")):
    nm = os.path.basename(p)[15:-4]; t = rd(p)["v"].reshape(-1, 3, 3); t = t[(t[:, :, 2] > 2.19).all(1)]; G = unary_union([shapely.Polygon(x[:, :2]).buffer(1e-4) for x in t]); G = A.scale(G, K, K, origin=(0, 0))
    fl = G.intersection(shapely.union(box(-30, -9, -18.6, 9), box(18.6, -9, 30, 9))); N = G.difference(shapely.union(box(-30, -9, -18.6, 9), box(18.6, -9, 30, 9)))
    b = N.bounds; s = min(1.12, 36.4 / (b[2] - b[0])); N = A.scale(N, s, s, origin=(0, 0)).buffer(.065); fl = fl.buffer(.085); G = shapely.set_precision(unary_union([N, fl]).simplify(.004), 1e-4)
    tr = extrude(G); wr(O + f"NamePlate55_Text_{nm}.stl", tr)
    e = np.sort(np.unique(tr.round(4).reshape(-1, 3), axis=0, return_inverse=True)[1].reshape(-1, 3)[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), axis=1); bad = (np.unique(e, axis=0, return_counts=True)[1] % 2).sum()
    b = N.bounds; gap = box(*b).difference(N); tiny = [h for g in N.geoms for h in g.interiors] if hasattr(N, "geoms") else []
    print(f"{nm:12s} x{s:.2f} name {b[2]-b[0]:.1f} x {b[3]-b[1]:.1f}, y {b[1]:.2f}..{b[3]:.2f}, area thinner than 0.35: {100*(N.difference(opened(N,.35)).area/N.area):.1f} %, 0.35-0.44: {100*(opened(N,.35).difference(opened(N,.44)).area/N.area):.1f} %, smallest hole {min([2*shapely.Polygon(h).area**.5/1.772 for h in tiny] or [9]):.2f}, open edges {bad}")
    I = Image.new("RGB", (int(52.8 * S), int(10.23 * S)), (228, 189, 104)); d = ImageDraw.Draw(I); X = lambda c: [((x + 26.4) * S, (5.115 - y) * S) for x, y in c]
    d.rectangle(X([(-25.08, 3.795)]) [0] + X([(25.08, -3.795)])[0], fill=(247, 230, 222))
    for g in G.geoms:
        d.polygon(X(g.exterior.coords), fill=(27, 42, 94)); [d.polygon(X(h.coords), fill=(247, 230, 222)) for h in g.interiors]
    sheet.append(I)
w, h = sheet[0].size; M = Image.new("RGB", (3 * w + 80, 5 * h + 120), "white"); [M.paste(I, (20 + i % 3 * (w + 20), 20 + i // 3 * (h + 20))) for i, I in enumerate(sheet)]; M.resize((M.width // 2, M.height // 2)).save(O + "Work/nameplates_check.png")
