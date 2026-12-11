"""Fit Elf Girl v2 SVG (mm) onto the Trophy1 girl depth map (Work/t1girl_depth.npz, world x/z) -> Work/t1_ear_fit.json (2026-12-09).
Global similarity (landmarks + chamfer on slope edges), then a per-ear affine refine on the ear outlines. Overlays -> scratch dir arg."""
import sys, json, numpy as np, scipy.ndimage as nd
from scipy.optimize import minimize
from PIL import Image, ImageDraw
from shapely.ops import unary_union
sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from elf_v2_layers import layers
P = "G:/Blender/blender-mcp/Projects/NPMixUp"; OUT = sys.argv[1] if len(sys.argv) > 1 else P + "/Work"
d = np.load(P + "/Work/t1girl_depth.npz"); Y = d["Y"]; x0, z0, G = float(d["x0"]), float(d["z0"]), float(d["G"])
h = -Y; m = np.isfinite(h); gy, gx = np.gradient(np.nan_to_num(h, nan=np.nanmin(h)), G); edge = (np.hypot(gx, gy) > 2.0) & m
DT = nd.distance_transform_edt(~edge) * G; DT[~nd.binary_erosion(m, iterations=3)] = 99   # mm to nearest T1 edge; off the model = max cost
def samp(A, xz):                                                              # bilinear sample of a T1 grid at world x/z
    c, r = (xz[:, 0] - x0) / G, (xz[:, 1] - z0) / G
    return nd.map_coordinates(A, [r, c], order=1, mode="constant", cval=99)
L = {i: g for i, _, _, g in layers()}
def bpts(g, step=0.2):
    out = []
    for q in getattr(g, "geoms", [g]):
        for ring in [q.exterior, *q.interiors]:
            n = max(int(ring.length / step), 8); out.append(np.array([ring.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n, endpoint=False)]))
    return np.vstack(out)
ALL = np.vstack([bpts(g) for g in L.values()])
def sim(p): s, t, tx, ty = p; c, sn = np.cos(t), np.sin(t); return np.array([[s * c, -s * sn, tx], [s * sn, s * c, ty]])
def app(A, pts): return pts @ A[:, :2].T + A[:, 2]
def cost(A, pts, clip=1.5): return np.mean(np.minimum(samp(DT, app(A, pts)), clip) ** 2)
src = np.array([L["left-ear-bowl"].centroid.coords[0], L["right-ear-bowl"].centroid.coords[0], L["nose"].centroid.coords[0]])
dst = np.array([[335.66, 43.39], [369.16, 57.89], [358.46, 52.09]])        # picked on the T1 hillshade
zs, zd = src @ [1, 1j], dst @ [1, 1j]; a = np.sum((zd - zd.mean()) * np.conj(zs - zs.mean())) / np.sum(abs(zs - zs.mean()) ** 2)   # complex LSQ similarity
s0, t0 = abs(a), np.angle(a); b = zd.mean() - a * zs.mean(); tr = [b.real, b.imag]
print("INIT s %.4f rot %.2f deg cost %.3f" % (s0, np.degrees(t0), cost(sim([s0, t0, *tr]), ALL, 1.5)))
best = None
for dt in np.radians([-4, -2, 0, 2, 4]):
    for clip in (3.0, 1.5, 0.8):
        p0 = r.x if clip < 3.0 else [s0, t0 + dt, *tr]
        r = minimize(lambda p: cost(sim(p), ALL, clip) + 50 * max(abs(p[1] - t0) - np.radians(8), 0) ** 2 + 50 * max(abs(np.log(max(p[0], 1e-3) / s0)) - 0.1, 0) ** 2, p0, method="Powell", options={"xtol": 1e-4, "ftol": 1e-6})
    if best is None or r.fun < best.fun: best = r
Ag = sim(best.x); print("GLOBAL s %.4f rot %.2f deg" % (best.x[0], np.degrees(best.x[1])), "mean edge dist %.3f mm" % np.mean(np.minimum(samp(DT, app(Ag, ALL)), 3)))
fit = {"global": Ag.tolist(), "src": "Work/t1girl_depth.npz"}
from elf_v2_layers import parts
CR = parts(L["finger-creases"])
GROUPS = {"left": [L["left-ear-rim"], L["left-ear-bowl"]], "right": [L["right-ear-rim"], L["right-ear-bowl"]],
          "left-hand": [L["left-hand"]] + [q for q in CR if q.intersects(L["left-hand"].buffer(0.5))],
          "right-hand": [L["right-hand"]] + [q for q in CR if q.intersects(L["right-hand"].buffer(0.5))]}   # 2026-12-09: hands too
SIMFIRST = {"right-hand"}
for ear, gs in GROUPS.items():
    pts = np.vstack([bpts(g, 0.1) for g in gs])
    if ear in SIMFIRST:                                                     # per-group similarity first, stiffer affine (right hand diverged otherwise)
        As = sim(minimize(lambda q: cost(sim(q), pts, 1.5), best.x, method="Powell").x); wl, wt = 0.5, 0.01
    else: As, wl, wt = Ag, 0.02, 0.0                                         # ears + left hand: loose affine from the global fit
    A = As.copy()
    for clip in (1.5, 0.8, 0.5):
        r = minimize(lambda p: cost(p.reshape(2, 3), pts, clip) + wl * np.sum((p.reshape(2, 3)[:, :2] - As[:, :2]) ** 2) + wt * np.sum((p.reshape(2, 3)[:, 2] - As[:, 2]) ** 2), A.ravel(), method="Powell", options={"xtol": 1e-5, "ftol": 1e-7})
        A = r.x.reshape(2, 3)
    print(ear.upper(), "edge dist before %.3f after %.3f mm" % (np.mean(np.minimum(samp(DT, app(Ag, pts)), 3)), np.mean(np.minimum(samp(DT, app(A, pts)), 3))))
    fit[ear] = A.tolist()
json.dump(fit, open(P + "/Work/t1_ear_fit.json", "w"), indent=1)
# overlays: T1 hillshade + fitted SVG outlines (yellow global, cyan per-ear)
hs = np.clip((-gx * 0.5 + gy * 0.6 + 1) / np.sqrt(gx ** 2 + gy ** 2 + 1) * 0.8, 0, 1); hs[~m] = 0
K = 4
for ear, gs in GROUPS.items():
    box = unary_union(gs).bounds
    A = np.array(fit[ear]); bb = app(A, np.array([[box[0] - 2, box[1] - 2], [box[2] + 2, box[3] + 2], [box[0] - 2, box[3] + 2], [box[2] + 2, box[1] - 2]]))
    c0, c1 = int((bb[:, 0].min() - x0) / G), int((bb[:, 0].max() - x0) / G); r0, r1 = int((bb[:, 1].min() - z0) / G), int((bb[:, 1].max() - z0) / G)
    im = Image.fromarray((hs[r0:r1, c0:c1][::-1] * 255).astype(np.uint8)).resize(((c1 - c0) * K, (r1 - r0) * K), Image.LANCZOS).convert("RGB"); dr = ImageDraw.Draw(im)
    tp = lambda xz: [((x - x0) / G - c0) * K for x in xz[:, :1].ravel()]
    for A_, col in ((Ag, (255, 220, 0)), (A, (0, 230, 255))):
        for g in gs:
            for q in getattr(g, "geoms", [g]):
                xy = app(A_, np.asarray(q.exterior.coords)); px = [(((x - x0) / G - c0) * K, (r1 - (z - z0) / G) * K) for x, z in xy]; dr.line(px, fill=col, width=2)
    im.save(f"{OUT}/t1fit_{ear}.png")
print("WROTE", P + "/Work/t1_ear_fit.json")
