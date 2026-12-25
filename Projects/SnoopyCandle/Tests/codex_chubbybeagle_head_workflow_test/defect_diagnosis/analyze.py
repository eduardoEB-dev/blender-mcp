"""Host-side analysis of scan_data.npz (no Blender). Clusters defect pairs into regions and
measures them against the Option A seam (hybrid_feasibility/measure.py definition) and key pockets."""
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

here = Path(__file__).parent
root = here.parent
AX = np.array([462.9, -8.35, 0.0])
d = np.load(here / "scan_data.npz")
co, tri, P, inv, esc, ndirs = d["co"] - AX, d["tri"], d["pairs"], d["involved"], d["escape"], int(d["ndirs"])
tc = co[tri].mean(1)
area = np.linalg.norm(np.cross(co[tri][:, 1] - co[tri][:, 0], co[tri][:, 2] - co[tri][:, 0]), axis=1) / 2

# ---- Option A seam, copied from hybrid_feasibility/measure.py ----
profiles = next(iter(json.loads((root / "neck_profiles.json").read_text()).values()))["profiles"]
angles = np.arange(180) * 2
radial = np.array([[row[1] for row in p] for _, p in profiles], float)
zs = np.arange(145, 206)
front = np.abs((angles - 270 + 180) % 360 - 180)
expected = 172 + 14 * np.exp(-(front / 12) ** 2)
search = abs(zs[:-2] - expected[:, None]) <= 7
jumps = (radial[:, 2:] - radial[:, :-2]) / 2
rank = jumps - 0.19 * abs(zs[:-2] - expected[:, None])
picks = zs[:-2][np.argmax(np.where(search, rank, -1e9), axis=1)] + 0.5
picks = np.median([np.roll(picks, k) for k in (-2, -1, 0, 1, 2)], axis=0)
picks = (np.roll(picks, -1) + 2 * picks + np.roll(picks, 1)) / 4
def natural(x, y):
    return np.interp(np.degrees(np.arctan2(y, x)) % 360, angles, picks, period=360)
def interface(x, y):
    w = np.clip((np.hypot(x, y) - 24) / 15, 0, 1)
    return 174 + w * w * (3 - 2 * w) * (natural(x, y) - 174)
vis = np.load(root / "hybrid_feasibility" / "visual_data.npz")
seg = vis["A_cut_segments"]  # exterior seam trace, local frame
seam_pts = np.concatenate([seg[:, 0] + t * (seg[:, 1] - seg[:, 0]) for t in np.linspace(0, 1, 6)])
seam_tree = cKDTree(seam_pts)
# Key pockets: 8.3 x 8.3 section, 5.1 deep each side of the Z 174 land, at local x = +-12, y = 0
KEYS = [(-12.0, 0.0), (12.0, 0.0)]
def box_dist(p, cx, cy):
    lo = np.array([cx - 4.15, cy - 4.15, 168.9]); hi = np.array([cx + 4.15, cy + 4.15, 179.1])
    return np.linalg.norm(np.maximum(0, np.maximum(lo - p, p - hi)), axis=1)

# ---- cluster: union triangles linked by a pair or within 2 mm ----
escmap = np.full(len(tri), -1, int); escmap[inv] = esc
idx = {t: k for k, t in enumerate(inv)}
a = np.array([idx[t] for t in P[:, 0]]); b = np.array([idx[t] for t in P[:, 1]])
near = cKDTree(tc[inv]).query_pairs(2.0, output_type="ndarray")
rows = np.concatenate([a, near[:, 0]]); cols = np.concatenate([b, near[:, 1]])
g = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(inv),) * 2)
ncl, lab = connected_components(g, directed=False)
plab = lab[a]
names = ["crossing", "overlap", "ambiguous"]
degen = np.flatnonzero(area == 0)

clusters = []
for c in range(ncl):
    m = plab == c
    if not m.any():
        continue
    tris = inv[lab == c]
    p = tc[tris]
    cnt = {n: int((P[m, 2] == k).sum()) for k, n in enumerate(names)}
    dz = p[:, 2] - interface(p[:, 0], p[:, 1])
    ef = esc[lab == c] / ndirs
    r = np.hypot(p[:, 0], p[:, 1])
    ang = np.degrees(np.arctan2(p[:, 1], p[:, 0])) % 360
    clusters.append(dict(
        id=len(clusters), pairs=int(m.sum()), **cnt, triangles=int(len(tris)),
        degenerate_tris=int(np.isin(tris, degen).sum()),
        shared_vert_pairs=int((P[m, 3] > 0).sum()),
        centroid=np.round(p.mean(0), 2).tolist(), world=np.round(p.mean(0) + AX, 2).tolist(),
        bbox_lo=np.round(p.min(0), 2).tolist(), bbox_hi=np.round(p.max(0), 2).tolist(),
        extent_mm=round(float(np.ptp(p, 0).max()), 2),
        angle_deg=round(float(np.degrees(np.arctan2(p[:, 1].mean(), p[:, 0].mean())) % 360), 1),
        r_mm=[round(float(r.min()), 1), round(float(r.max()), 1)],
        dz_to_interface=[round(float(dz.min()), 2), round(float(dz.max()), 2)],
        min_abs_dz=round(float(np.abs(dz).min()), 2),
        dist_to_exterior_seam=round(float(seam_tree.query(p)[0].min()), 2),
        dist_to_key=[round(float(box_dist(p, *k).min()), 2) for k in KEYS],
        visible_tris=int((ef > 0).sum()), max_escape=round(float(ef.max()), 3),
        side="head" if dz.min() > 0 else "body" if dz.max() < 0 else "straddles",
    ))
clusters.sort(key=lambda c: -c["pairs"])
for i, c in enumerate(clusters):
    c["id"] = i
# degenerate triangles not in any pair
dz_deg = tc[degen, 2] - interface(tc[degen, 0], tc[degen, 1])
deg_info = dict(count=int(len(degen)), in_pairs=int(np.isin(degen, inv).sum()),
                within_3mm_of_interface=int((np.abs(dz_deg) <= 3).sum()),
                min_dist_exterior_seam=round(float(seam_tree.query(tc[degen])[0].min()), 2) if len(degen) else None)
summary = dict(clusters=len(clusters), pairs=int(len(P)), by_class={n: int((P[:, 2] == k).sum()) for k, n in enumerate(names)},
               degenerate=deg_info)
(here / "clusters.json").write_text(json.dumps(dict(summary=summary, clusters=clusters), indent=1))

# ---- figures ----
rng = np.random.default_rng(0)
bg = co[rng.choice(len(co), min(len(co), 60000), replace=False)]
col = {"crossing": "#d62728", "overlap": "#1f77b4", "ambiguous": "#ff7f0e"}
pm = (tc[P[:, 0]] + tc[P[:, 1]]) / 2
views = {"front (from -Y)": (0, 2), "side (from +X)": (1, 2), "top (from +Z)": (0, 1)}
def draw(ax, i, j, lim=None, keys=True, label_clusters=True):
    sel = np.ones(len(bg), bool) if lim is None else ((bg[:, i] > lim[0]) & (bg[:, i] < lim[1]) & (bg[:, j] > lim[2]) & (bg[:, j] < lim[3]))
    ax.scatter(bg[sel, i], bg[sel, j], s=.3, c="#bbbbbb", lw=0)
    for k, n in enumerate(names):
        mm = P[:, 2] == k
        ax.scatter(pm[mm, i], pm[mm, j], s=3 if lim is None else 8, c=col[n], lw=0, label=f"{n} ({mm.sum()})", alpha=.6)
    for s_ in seg:
        ax.plot(s_[:, i], s_[:, j], c="#2ca02c", lw=.8)
    if keys and (i, j) != (0, 1):
        for kx, ky in KEYS:
            ax.add_patch(Rectangle(((kx if i == 0 else ky) - 4.15, 168.9), 8.3, 10.2, fill=False, ec="purple", lw=1.2))
    if keys and (i, j) == (0, 1):
        for kx, ky in KEYS:
            ax.add_patch(Rectangle((kx - 4.15, ky - 4.15), 8.3, 8.3, fill=False, ec="purple", lw=1.2))
    if label_clusters:
        for c in clusters[:12]:
            x, y = c["centroid"][i], c["centroid"][j]
            if lim is None or (lim[0] < x < lim[1] and lim[2] < y < lim[3]):
                ax.annotate(f"R{c['id']}", (x, y), fontsize=8, weight="bold")
    if lim:
        ax.set_xlim(lim[0], lim[1]); ax.set_ylim(lim[2], lim[3])
    ax.set_aspect("equal")

fig, axs = plt.subplots(1, 3, figsize=(21, 8))
for ax, (t, (i, j)) in zip(axs, views.items()):
    draw(ax, i, j); ax.set_title(t + " · local mm, axis at world X462.9 Y-8.35")
axs[0].legend(loc="lower left", markerscale=4)
fig.suptitle("ChubbyBeagle V5 core · defect pairs (sphere r73) · green = Option A exterior seam · purple = key pockets")
fig.tight_layout(); fig.savefig(here / "01_defect_map.png", dpi=110); plt.close(fig)

# seam overlay: dz vs angle
fig, ax = plt.subplots(figsize=(16, 6))
angp = np.degrees(np.arctan2(pm[:, 1], pm[:, 0])) % 360
for k, n in enumerate(names):
    mm = P[:, 2] == k
    ax.scatter(angp[mm], pm[mm, 2], s=3, c=col[n], lw=0, alpha=.6, label=n)
ax.plot(angles, picks, c="#2ca02c", lw=2, label="Option A natural crease (exterior seam)")
ax.axhline(174, c="purple", ls="--", lw=1, label="Z174 interior land (r<24)")
ax.fill_between(angles, picks - 3, picks + 3, color="#2ca02c", alpha=.12, label="±3 mm trace uncertainty")
for a0, t in [(270, "front/chin"), (0, "+X side"), (180, "-X side"), (90, "rear")]:
    ax.axvline(a0, c="k", lw=.5); ax.text(a0 + 1, 147, t)
ax.set_xlabel("angle around neck axis (deg)"); ax.set_ylabel("Z (mm)"); ax.set_ylim(145, 250)
ax.legend(loc="upper right", markerscale=4); ax.set_title("Defect pairs vs Option A seam (unrolled)")
fig.tight_layout(); fig.savefig(here / "02_seam_overlay_unrolled.png", dpi=110); plt.close(fig)

# close-ups: chin (front) + sides, 3 panels each limited to seam band
fig, axs = plt.subplots(1, 3, figsize=(21, 7))
draw(axs[0], 0, 2, lim=(-40, 40, 160, 200)); axs[0].set_title("chin/front close-up (front view)")
draw(axs[1], 1, 2, lim=(-60, 40, 155, 195)); axs[1].set_title("side close-up (side view, both sides superposed)")
draw(axs[2], 0, 1, lim=(-75, 75, -75, 75)); axs[2].set_title("top view, all Z")
axs[0].legend(loc="lower left", markerscale=3)
fig.tight_layout(); fig.savefig(here / "03_chin_side_closeups.png", dpi=110); plt.close(fig)
print(json.dumps(summary, indent=1))
for c in clusters[:25]:
    print({k: c[k] for k in ("id", "pairs", "crossing", "overlap", "ambiguous", "triangles", "world", "extent_mm",
                             "angle_deg", "r_mm", "dz_to_interface", "dist_to_exterior_seam", "dist_to_key",
                             "visible_tris", "max_escape", "side", "shared_vert_pairs")})
