"""Gingerbread BOY: clean SVGs of the front details, fitted to the mesh relief.
Run: python -I G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_svg.py [out_root]
In : Work/gb_mesh.npz (gb_extract.py)
Out: SVG/Boy_Black.svg (2 eyes, mouth), SVG/Boy_Red.svg (bow L, bow R, knot, 2 buttons), (white icing: gb_ice_prep.py),
     Work/gb_svg.json (shapes, numbers), Renders/2026-12-14_review/svg_overlay.png (shapes on the relief map).
Units: RAW mesh mm (before the 0.773 print scale). SVG x = mesh x, SVG y = -mesh z (front view, viewer's left = -x).
Shapes = clean fits (circles, arc band, bow-tie), grown GROW past the bump edge so the slot later swallows the old bump."""
import sys, json, math, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy import ndimage as nd
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
OUT = (sys.argv[1].rstrip("/\\") + "/") if len(sys.argv) > 1 else P
GROW = 0.3            # mm past the traced bump edge
MOUTH_EDGE = float(sys.argv[2]) if len(sys.argv) > 2 else 0.25   # mouth trace level (mm over the smooth face)
LV = 0.12             # relief level (mm) = bump edge
d = np.load(OUT + "Work/gb_mesh.npz"); v, f = d["v"], d["f"]

# front relief map: min y per cell (verts + tri centroids), minus a 3 mm median = bumps
pts = np.r_[v, v[f].mean(1)]
S, X0, Z0 = 4, 37, 47; NX, NZ = 74 * S, 94 * S
xi = ((pts[:, 0] + X0) * S).astype(int); zi = ((pts[:, 2] + Z0) * S).astype(int)
g = np.full((NZ, NX), np.inf); np.minimum.at(g, (zi, xi), pts[:, 1]); ok = np.isfinite(g)
g = g[tuple(nd.distance_transform_edt(~ok, return_distances=False, return_indices=True))]
rel = nd.median_filter(g, size=13) - g; rel[~nd.binary_erosion(ok, iterations=3)] = 0
rel = nd.gaussian_filter(rel, 0.7)
xs = (np.arange(NX) + .5) / S - X0; zs = (np.arange(NZ) + .5) / S - Z0
segs = [p for p in plt.contour(xs, zs, rel, levels=[LV]).allsegs[0] if len(p) > 10]; plt.close()

def inbox(p, x0, x1, z0, z1):
    c = p.mean(0); return x0 < c[0] < x1 and z0 < c[1] < z1
def pick(x0, x1, z0, z1):
    c = [p for p in segs if inbox(p, x0, x1, z0, z1)]
    assert c, ("no contour in box", x0, x1, z0, z1)
    return max(c, key=lambda p: np.ptp(p[:, 0]) * np.ptp(p[:, 1]))
def circle(p):                       # algebraic LSQ circle fit
    A = np.c_[2 * p, np.ones(len(p))]; b = (p ** 2).sum(1); cx, cz, k = np.linalg.lstsq(A, b, rcond=None)[0]
    return np.array([cx, cz]), math.sqrt(k + cx * cx + cz * cz)
def circ_poly(c, r, n=72):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.c_[c[0] + r * np.cos(t), c[1] + r * np.sin(t)]

shapes = []                            # (colour, name, polygon xz)

# v2: every black/red slot = clean fit UNION the traced bump (+ GROW). Old fits missed bump edges (bow: template pinched at the
# knot; mouth: circular arc vs a flatter smile) and left a lip of the old bump beside the slot (user, Blender, 2026-12-14).
# Trace = height over a smooth body: dense raster (7 samples per tri, 8 cells/mm, isolated gaps filled), Laplace re-fill of the
# region (fit + 3 mm), proud = refill - surface; keep proud > EDGE within 0.75 mm of the core (proud > CORE, joined to the seed).
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from matplotlib.path import Path as MPath
T3 = v[f]; S8 = 8                                                  # samples per tri spaced <= half a cell (big chest tris too)
ne = np.ceil(np.max(np.linalg.norm(T3 - np.roll(T3, 1, 1), axis=2), 1) * S8 * 2).astype(int).clip(1, 40); qs = [v]
for n in np.unique(ne):
    i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1)); k = (i + j) <= n; Bc = np.c_[i[k], j[k], n - i[k] - j[k]] / n
    qs.append(np.einsum("bk,tkc->tbc", Bc, T3[ne == n]).reshape(-1, 3))
q = np.vstack(qs)
hx = (np.arange(74 * S8) + .5) / S8 - X0; hz = (np.arange(94 * S8) + .5) / S8 - Z0
h = np.full((94 * S8, 74 * S8), np.inf); np.minimum.at(h, (((q[:, 2] + Z0) * S8).astype(int), ((q[:, 0] + X0) * S8).astype(int)), q[:, 1])
h = h[tuple(nd.distance_transform_edt(~np.isfinite(h), return_distances=False, return_indices=True))]
md = nd.median_filter(h, size=5); h = np.where(h - md > 0.2, md, h)
HX, HZ = np.meshgrid(hx, hz)
def chaikin(p, n=3):
    for _ in range(n):
        q = np.roll(p, -1, 0); p = np.stack([.75 * p + .25 * q, .25 * p + .75 * q], 1).reshape(-1, 2)
    return p
def trace(M, seed, core_t, edge_t):
    rr, cc = np.where(M); sub = (slice(rr.min() - 2, rr.max() + 3), slice(cc.min() - 2, cc.max() + 3)); sm, mm = h[sub].copy(), M[sub]
    for _ in range(6000):
        sp = np.pad(sm, 1, mode="edge"); sm[mm] = ((sp[:-2, 1:-1] + sp[2:, 1:-1] + sp[1:-1, :-2] + sp[1:-1, 2:]) / 4)[mm]
    pr = np.zeros_like(h); pr[sub] = sm - h[sub]; si = (np.argmin(np.abs(hz - seed[1])), np.argmin(np.abs(hx - seed[0])))
    lc, _ = nd.label(pr > core_t); assert lc[si], ("seed not on the bump", seed); core = lc == lc[si]
    bm = nd.binary_fill_holes(nd.binary_closing((pr > edge_t) & M & nd.binary_dilation(core, iterations=6), iterations=2))
    lab, _ = nd.label(bm); bm = lab == lab[si]
    cs = plt.contour(hx, hz, bm.astype(float), levels=[0.5]).allsegs[0]; plt.close()
    g = unary_union([Polygon(q).buffer(0) for q in cs if len(q) > 20]); return g, float(pr[bm].max())
def with_trace(name, fit, core_t=0.25, edge_t=0.1, circ=None, only_trace=False):     # circ = (c, r): stay a circle, grown to cover the trace
    fp = Polygon(fit).buffer(0); M = MPath(fit).contains_points(np.c_[HX.ravel(), HZ.ravel()]).reshape(HX.shape)
    g, pk = trace(nd.binary_dilation(M, iterations=24), np.array(fp.representative_point().coords[0]), core_t, edge_t)
    if circ is not None:
        e = np.vstack([np.array(q.exterior.coords) for q in getattr(g, "geoms", [g])])
        rn = max(circ[1], float(np.percentile(np.hypot(*(e - circ[0]).T), 98))) + GROW; out = Polygon(circ_poly(circ[0], rn, 96))
        print(f"trace {name:10s} bump peak {pk:.2f} | circle r {circ[1] + GROW:.2f} -> {rn:.2f}"); return np.array(out.exterior.coords[:-1])
    if only_trace:                                                  # mouth v2: the arc band was wider than the real smile -> trace only
        out = g.buffer(GROW, join_style=1); out = max(getattr(out, "geoms", [out]), key=lambda q: q.area)
        W = chaikin(np.array(out.simplify(0.05).exterior.coords[:-1]), 2)
        print(f"trace {name:10s} bump peak {pk:.2f} | traced only, area {Polygon(W).area:.1f} (fit {fp.area:.1f})"); return W
    out = unary_union([fp, g.buffer(GROW, join_style=1)]); out = max(getattr(out, "geoms", [out]), key=lambda q: q.area)
    print(f"trace {name:10s} bump peak {pk:.2f} | trace past fit {out.area - fp.area:5.2f} mm2 (0 = fit already covered it)")
    return np.array(out.simplify(0.02).exterior.coords[:-1])
for name, box in [("eye_L", (-16, -5, 16, 27)), ("eye_R", (5, 16, 16, 27))]:
    c, r = circle(pick(*box)); shapes.append(("Black", name, with_trace(name, circ_poly(c, r + GROW), edge_t=0.2, circ=(c, r))))
for name, box in [("button_top", (-6, 6, -17, -7)), ("button_bot", (-6, 6, -28, -17.5))]:
    c, r = circle(pick(*box)); shapes.append(("Red", name, with_trace(name, circ_poly(c, r + GROW), edge_t=0.2, circ=(c, r))))

# mouth = arc band: circle fit of the outline -> centre; radii from the outline points; angle span from the points
ZZ, XX = np.meshgrid(zs, xs, indexing="ij")
mk = (rel > 0.06) & (np.abs(XX) < 10) & (ZZ > 7) & (ZZ < 17)
mk = nd.binary_opening(mk, iterations=1); lab, n = nd.label(mk); sz = np.bincount(lab.ravel()); mk = (lab > 0) & (sz[lab] >= 25)   # all real blobs (band middle is faint)
m = np.c_[XX[mk], ZZ[mk]]; c, _ = circle(m)           # pixels of the band -> circle through its middle
rr = np.hypot(*(m - c).T); ang = np.arctan2(m[:, 1] - c[1], m[:, 0] - c[0])
r_in, r_out = np.percentile(rr, 3), np.percentile(rr, 97); rc, w = (r_in + r_out) / 2, (r_out - r_in) / 2 + GROW
cap0, cap1 = np.percentile(ang, 1), np.percentile(ang, 99)   # cap centres; caps (radius w) reach past = old tips + GROW
t = np.linspace(cap0, cap1, 60)
outer = np.c_[c[0] + (rc + w) * np.cos(t), c[1] + (rc + w) * np.sin(t)]
inner = np.c_[c[0] + (rc - w) * np.cos(t), c[1] + (rc - w) * np.sin(t)][::-1]
e1 = np.array([c[0] + rc * math.cos(cap1), c[1] + rc * math.sin(cap1)]); e0 = np.array([c[0] + rc * math.cos(cap0), c[1] + rc * math.sin(cap0)])
def cap(e, ta, tb):
    s = np.linspace(ta, tb, 16); return np.c_[e[0] + w * np.cos(s), e[1] + w * np.sin(s)]
mouth = np.r_[outer, cap(e1, cap1, cap1 + np.pi), inner, cap(e0, cap0 + np.pi, cap0 + 2 * np.pi)]
shapes.append(("Black", "mouth", with_trace("mouth", mouth, edge_t=MOUTH_EDGE, only_trace=True)))

# bow: knot = circle fit; wings = the TRACED bump outline (v2: the old bow-tie template pinched at the knot and left a 1.3 mm
# strip of the old bow standing beside the slot). Whole bow contour + GROW, smoothed, split at the knot centre into L / R
# halves that overlap 0.5 mm (gb_boy_prep unions them again with the knot).
kn = pick(-4, 4, -6, 4); kc, kr = circle(kn)
shapes.append(("Red", "bow_knot", circ_poly(kc, kr + GROW)))
# v2 trace: the wings are wider than the 3 mm median and the vert raster has gaps on big chest tris, so: dense raster (7 samples
# per tri, 8 cells/mm), isolated gaps filled, then height over a smooth chest = Laplace re-fill of footprint + 3 mm.
# Bow = proud > 0.3 within 0.75 mm of the core (proud > 0.8); the further lobes are chest curvature, not bow.
HX, HZ = np.meshgrid(hx, hz); hb = (np.abs(HX) < 17) & (HZ > -11) & (HZ < 8)
m0 = nd.binary_opening((nd.median_filter(h, size=81) - h > 0.3) & hb, iterations=2); lab, nl = nd.label(m0)
keep = [l for l in range(1, nl + 1) if (lab == l).sum() > 200 and abs(HX[lab == l].mean()) < 13 and -8 < HZ[lab == l].mean() < 4]
gb, pk = trace(nd.binary_dilation(np.isin(lab, keep), iterations=24), kc, 0.8, 0.3); print(f"trace bow        bump peak {pk:.2f}")
bow = unary_union([gb, Polygon(circ_poly(kc, kr))]).buffer(GROW, join_style=1)
bow = max(getattr(bow, "geoms", [bow]), key=lambda g: g.area)
for name, sgn in [("bow_L", -1), ("bow_R", 1)]:
    half = bow.intersection(sbox(kc[0] - 0.5, -99, 99, 99) if sgn > 0 else sbox(-99, -99, kc[0] + 0.5, 99))
    half = max(getattr(half, "geoms", [half]), key=lambda g: g.area).simplify(0.05)
    W = chaikin(np.array(half.exterior.coords[:-1]), 2); shapes.append(("Red", name, W))
    print(f"traced {name}: x {W[:, 0].min():.2f}..{W[:, 0].max():.2f} z {W[:, 1].min():.2f}..{W[:, 1].max():.2f}")

# icing (white): v2 = all-round strips traced round each limb -> gb_ice_scan.py + gb_ice_prep.py (writes SVG/Boy_White.svg).

# write SVGs (one per colour) + json + overlay
allp = np.vstack([s[2] for s in shapes]); x0, x1 = allp[:, 0].min() - 2, allp[:, 0].max() + 2; z0, z1 = allp[:, 1].min() - 2, allp[:, 1].max() + 2
def svg(col):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{x1 - x0:.3f}mm" height="{z1 - z0:.3f}mm" viewBox="{x0:.3f} {-z1:.3f} {x1 - x0:.3f} {z1 - z0:.3f}">',
           f'<!-- Gingerbread BOY {col} pieces, RAW mesh mm (print scale 0.773 applied later). x = mesh x, y = -mesh z. GROW {GROW} -->']
    for c_, n, p in shapes:
        if c_ != col: continue
        dd = "M " + " L ".join(f"{x:.3f} {-z:.3f}" for x, z in p) + " Z"
        out.append(f'<path id="{n}" d="{dd}" fill="{ {"Black": "#000000", "Red": "#d01010", "White": "#f4f0e6"}[col] }"/>')
    open(OUT + f"SVG/Boy_{col}.svg", "w", encoding="utf-8").write("\n".join(out + ["</svg>"]) + "\n")
for col in ("Black", "Red"): svg(col)
J = {n: dict(colour=c_, centre=[round(float(x), 3) for x in p.mean(0)], size=[round(float(x), 3) for x in np.ptp(p, 0)], xz=np.round(p, 3).tolist()) for c_, n, p in shapes}
json.dump(dict(units="raw mesh mm, x = mesh x, z = mesh z", grow=GROW, level=LV, shapes=J), open(OUT + "Work/gb_svg.json", "w"))
plt.figure(figsize=(8, 10)); plt.imshow(np.clip(rel, -.3, 1.2), origin="lower", cmap="magma", extent=[xs[0], xs[-1], zs[0], zs[-1]])
for c_, n, p in shapes:
    q = np.r_[p, p[:1]]; plt.plot(q[:, 0], q[:, 1], {"Black": "c", "Red": "lime", "White": "w"}[c_], lw=1)
plt.title("Boy SVG shapes on relief (cyan black, green red, white icing)"); plt.savefig(OUT + "Renders/2026-12-14_review/svg_overlay.png", dpi=80)
for c_, n, p in shapes: print(f"{c_:5s} {n:10s} centre {p.mean(0).round(2)} size {np.ptp(p, 0).round(2)}")
print("shapes", len(shapes), "black", sum(s[0] == "Black" for s in shapes), "red", sum(s[0] == "Red" for s in shapes))
