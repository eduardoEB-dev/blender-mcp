"""BOY icing step 2 (system python): all-round icing outlines (v2, user option a: white all the way round).
Run: python -I G:/Blender/blender-mcp/Projects/GingerbreadTrophy/Scripts/gb_ice_prep.py [out_root]
In : Work/gb_ice_scan.npz (gb_ice_scan.py). Out: Work/gb_ice.json (for gb_boy.py), SVG/Boy_White.svg (unwrapped strips, doc),
     Renders/2026-12-14_review/ice_unwrapped.png.
Found (2026-12-14): the old icing is NOT one ring: each limb has a FRONT and a BACK wavy strip with short gaps at the sides
-> 2 white pieces per limb, 8 per boy. Each strip is traced in the unwrapped limb surface (u = theta x median radius, t = along the
axis): ridge = radius above a 2D smooth (sigma SIG) > LV, + GROW = piece, + GAP = slot. S = surface with the old ridge removed
(Laplace re-fill of slot + 0.6 mm); gb_boy cuts the groove S - DEPTH and builds the piece S - DEPTH .. S + ICE_PROUD.
Leftover = ridge detector (radius over the 2D smooth) within 1 mm outside the slot, must be <= 0.15."""
import sys, json, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from scipy import ndimage as nd
from shapely.geometry import Polygon
P = "G:/Blender/blender-mcp/Projects/GingerbreadTrophy/"
OUT = (sys.argv[1].rstrip("/\\") + "/") if len(sys.argv) > 1 else P
SIG, LV, GROW, GAP, MIN_CELLS = 0.8, 0.05, 0.2, 0.15, 300
Z = np.load(OUT + "Work/gb_ice_scan.npz"); res = {}; fig, axs = plt.subplots(4, 1, figsize=(14, 16))
def laplace(R, M, iters=4000):                       # theta (axis 0) wraps
    S = R.copy()
    for _ in range(iters):
        nb = (np.roll(S, 1, 0) + np.roll(S, -1, 0) + np.pad(S, ((0, 0), (1, 1)), mode="edge")[:, :-2] + np.pad(S, ((0, 0), (1, 1)), mode="edge")[:, 2:]) / 4
        S[M] = nb[M]
    return S
def raster(poly, U, T):
    m = np.zeros(U.shape, bool)
    for g in getattr(poly, "geoms", [poly]): m |= MPath(np.array(g.exterior.coords)).contains_points(np.c_[U.ravel(), T.ravel()]).reshape(U.shape)
    return m
for k, limb in enumerate([str(s) for s in Z["limbs"]]):
    R, ts, th = Z[limb + "_R"], Z[limb + "_ts"], Z[limb + "_th"]; rm = float(np.median(R)); dth = th[1] - th[0]; du = rm * dth; dt = ts[1] - ts[0]
    rel = R - nd.gaussian_filter(R, (SIG / du, SIG / dt), mode=("wrap", "nearest"))
    mk = nd.binary_opening(rel > LV, iterations=1)
    cnt = mk[:, np.abs(ts) < 3.0].sum(1); cand = np.where(cnt == cnt.min())[0]   # seam on an empty theta row at a SIDE gap (not front / back)
    roll = -int(cand[np.argmax(np.abs(np.sin(th[cand])))])
    R, rel, mk = np.roll(R, roll, 0), np.roll(rel, roll, 0), np.roll(mk, roll, 0); th0 = float(th[(-roll) % len(th)])
    thu = th0 + np.arange(len(th)) * dth             # continuous theta of each row
    lab, n = nd.label(mk); comps = []
    for l in range(1, n + 1):
        c = lab == l; ii, jj = np.where(c)
        if c.sum() < MIN_CELLS or jj.min() == 0 or jj.max() == len(ts) - 1 or rel[c].mean() < 0.1 or abs(ts[jj].mean()) > 3.0: continue   # strips sit mid-window (foot / hand bulges don't)
        ang = np.angle(np.exp(1j * thu[ii]).mean()); comps.append((c, ang, int(c.sum()), float(rel[c].max())))
    comps.sort(key=lambda q: -q[2]); comps = comps[:2]
    assert len(comps) == 2, (limb, "want front + back strip, got", [(round(np.degrees(a)), s) for _, a, s, _ in comps])
    U, T = np.meshgrid(thu * rm, ts, indexing="ij"); pieces = []; slots = []; plt.sca(axs[k])
    for c, ang, size, pk in comps:
        side = "front" if np.cos(ang) > 0 else "back"
        tf = plt.figure(); cs = plt.contour(thu * rm, ts, nd.gaussian_filter(c.astype(float), 1.0).T, levels=[0.5]).allsegs[0]; plt.close(tf)
        g = max([Polygon(q).buffer(0) for q in cs if len(q) > 20], key=lambda q: q.area)
        pc = g.buffer(GROW, join_style=1).simplify(0.02); sl = pc.buffer(GAP, join_style=1).simplify(0.02)
        pieces.append(dict(name=f"icing_{limb}_{side}", side=side, insert="+y" if side == "front" else "-y",
                           piece=[[round(a, 4), round(b, 4)] for a, b in pc.exterior.coords[:-1]],
                           slot=[[round(a, 4), round(b, 4)] for a, b in sl.exterior.coords[:-1]],
                           theta_deg=[round(float(np.degrees(thu[np.where(c)[0]].min())), 1), round(float(np.degrees(thu[np.where(c)[0]].max())), 1)],
                           ridge_peak=round(pk, 2), area=round(pc.area, 2)))
        slots.append(sl)
    slot_m = np.zeros(U.shape, bool); big1 = np.zeros(U.shape, bool); fill = np.zeros(U.shape, bool)
    for sl in slots: slot_m |= raster(sl, U, T); fill |= raster(sl.buffer(0.6), U, T); big1 |= raster(sl.buffer(1.0), U, T)
    S = laplace(R, fill); ring = big1 & ~slot_m
    for p in pieces: p["leftover_mm"] = round(float(rel[ring].max()), 3)       # ridge detector beside the slot (taper-proof)
    res[limb] = dict(c0=Z[limb + "_c0"].tolist(), d=Z[limb + "_d"].tolist(), e1=Z[limb + "_e1"].tolist(), e2=Z[limb + "_e2"].tolist(),
                     rm=rm, th0=th0, dth=float(dth), ts=ts.tolist(), S=np.round(S, 4).tolist(), pieces=pieces)
    for p in pieces:
        print(f"{p['name']:22s} theta {p['theta_deg'][0]:6.1f}..{p['theta_deg'][1]:6.1f} ridge {p['ridge_peak']:.2f} area {p['area']:6.2f} leftover {p['leftover_mm']:.2f}")
    a = axs[k]; a.imshow(rel.T, origin="lower", extent=[U[0, 0], U[-1, 0], ts[0], ts[-1]], cmap="RdBu_r", vmin=-.3, vmax=.3, aspect="equal")
    for p in pieces:
        for key, col in (("piece", "k"), ("slot", "g")):
            q = np.array(p[key] + p[key][:1]); a.plot(q[:, 0], q[:, 1], col, lw=1)
    a.set_title(f"{limb}: unwrapped (u = theta x {rm:.1f} mm, t along limb); black piece, green slot")
plt.tight_layout(); plt.savefig(OUT + "Renders/2026-12-14_review/ice_unwrapped.png", dpi=60); plt.close()
json.dump(res, open(OUT + "Work/gb_ice.json", "w"))
# doc SVG: unwrapped strips (print mm), one row per limb
rows, y = [], 0
for limb, r in res.items():
    for p in r["pieces"]:
        q = np.array(p["piece"]); q = q - [q[:, 0].min(), q[:, 1].min()]
        rows.append(f'<path id="{p["name"]}" d="M ' + " L ".join(f"{a + 2:.3f},{y + 2 + b:.3f}" for a, b in q) + ' Z" fill="#F5F5F5" stroke="#000" stroke-width="0.05"/>')
        y += float(np.ptp(q[:, 1])) + 3
open(OUT + "SVG/Boy_White.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="80mm" height="{y + 4:.1f}mm" viewBox="0 0 80 {y + 4:.1f}">\n'
    '<!-- Gingerbread BOY white icing strips v2, UNWRAPPED limb surface, PRINT mm (doc only: the 3D pieces come from gb_boy.py) -->\n'
    + "\n".join(rows) + "\n</svg>\n")
lmax = max(p["leftover_mm"] for r in res.values() for p in r["pieces"])
print(f"ICE pieces {sum(len(r['pieces']) for r in res.values())} leftover_max {lmax:.2f} {'OK' if lmax <= 0.15 else 'FAIL'}")
