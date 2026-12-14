"""Spitfire section/profile data for component-boundary work (standalone: numpy + matplotlib, no Blender).
Same MASTER frame as s01_measure.py (mm, Z up, ground 0, x=0 centerline, FRONT=-Y, +X = car left).
Outputs (Data/ = tracked JSON, Renders/<folder>/ = local PNG):
  Data/profiles.json            max-z and min-z vs y (1 mm bins) on strips x=0, +-12, +-22 (seats), +-40 (body side);
                                symmetry hotspots (mirror-X distance > 2 mm, 5 mm grid cells, top 30)
  <render folder>/heightmap_top.png      top view, colour = max z, 0.5 mm cells, axes in mm
  <render folder>/profiles_side.png      max-z vs y for each strip
  <render folder>/section_y<Y>.png       XZ vertex slices (|y-Y|<0.4) every 10 mm, y=-115..115
Usage: python -I s02_sections.py <ModelCar dir> <render folder name, e.g. 2026-12-14_qwen-baseline>
"""
import sys, os, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial import cKDTree

ROOT, RF = sys.argv[1], sys.argv[2]
REN = os.path.join(ROOT, "Renders", RF); os.makedirs(REN, exist_ok=True)
# GLB loader (same mapping as s01_measure.py)
import struct, hashlib
GLB = os.path.join(ROOT, "GLB", "Spitfire v1.glb")
b = open(GLB, "rb").read(); jl = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + jl]); bin0 = 20 + jl + 8
a = j["accessors"][j["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]; bv = j["bufferViews"][a["bufferView"]]
p = np.frombuffer(b, "<f4", a["count"] * 3, bin0 + bv.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3).astype(float)
v = np.column_stack([240 * p[:, 0], -240 * p[:, 2], 240 * p[:, 1]])

ys = np.arange(-120, 120.01, 1.0)
strips = {"x0": (-1.5, 1.5), "xL12": (10.5, 13.5), "xR12": (-13.5, -10.5), "xL22": (20.5, 23.5), "xR22": (-23.5, -20.5),
          "xL40": (38.5, 41.5), "xR40": (-41.5, -38.5)}
prof = {}
fig, ax = plt.subplots(figsize=(16, 6))
for k, (x0, x1) in strips.items():
    s = v[(v[:, 0] >= x0) & (v[:, 0] <= x1)]
    idx = np.clip(np.round(s[:, 1] - ys[0]).astype(int), 0, len(ys) - 1)
    zmax = np.full(len(ys), np.nan); zmin = np.full(len(ys), np.nan)
    np.fmax.at(zmax, idx, s[:, 2]); np.fmin.at(zmin, idx, s[:, 2])
    prof[k] = {"x_range": [x0, x1], "zmax": [None if np.isnan(z) else round(float(z), 2) for z in zmax],
               "zmin": [None if np.isnan(z) else round(float(z), 2) for z in zmin]}
    ax.plot(ys, zmax, label=k, lw=1)
ax.set_xlabel("y mm (FRONT = -Y)"); ax.set_ylabel("max z mm"); ax.grid(alpha=.3); ax.legend(); ax.set_aspect("equal")
fig.savefig(os.path.join(REN, "profiles_side.png"), dpi=110, bbox_inches="tight"); plt.close(fig)

# top heightmap
H = np.full((int(96 / 0.5) + 1, int(240 / 0.5) + 1), np.nan)
ix = np.round((v[:, 0] + 48) / 0.5).astype(int); iy = np.round((v[:, 1] + 120) / 0.5).astype(int)
np.fmax.at(H, (ix, iy), v[:, 2])
fig, ax = plt.subplots(figsize=(18, 8))
im = ax.imshow(H, origin="lower", extent=[-120, 120, -48, 48], cmap="viridis"); fig.colorbar(im, label="max z mm")
ax.set_xlabel("y mm (FRONT = -Y, left of image)"); ax.set_ylabel("x mm (+X = car left)"); ax.set_xticks(range(-120, 121, 10)); ax.grid(alpha=.25)
fig.savefig(os.path.join(REN, "heightmap_top.png"), dpi=100, bbox_inches="tight"); plt.close(fig)

# Y-station sections
for Y in range(-115, 116, 10):
    s = v[np.abs(v[:, 1] - Y) < 0.4]
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.scatter(s[:, 0], s[:, 2], s=0.3, c="k"); ax.set_aspect("equal"); ax.set_xlim(-50, 50); ax.set_ylim(-2, 80)
    ax.set_title(f"section y={Y} mm (|dy|<0.4), x right = car left"); ax.grid(alpha=.3)
    fig.savefig(os.path.join(REN, f"section_y{Y:+04d}.png"), dpi=90, bbox_inches="tight"); plt.close(fig)

# symmetry hotspots
t = cKDTree(v); sub = v[::5]; d, _ = t.query(sub * np.array([-1, 1, 1]))
bad = sub[d > 2.0]; cells = {}
for q in bad:
    key = tuple((np.floor(q / 5) * 5).astype(int)); cells[key] = cells.get(key, 0) + 1
hot = sorted(cells.items(), key=lambda kv: -kv[1])[:30]
res = {"frame": "mm, FRONT=-Y, +X car left, ground z=0", "y_bins": [float(ys[0]), float(ys[-1]), 1.0], "strips": prof,
       "symmetry_hotspots_5mm_cells": [{"cell_min_xyz": list(map(int, k)), "n_verts_dist_gt2mm": n} for k, n in hot]}
json.dump(res, open(os.path.join(ROOT, "Data", "profiles.json"), "w"))
print(json.dumps({"ok": True, "renders": REN, "n_sections": 24, "hotspots_top5": res["symmetry_hotspots_5mm_cells"][:5]}))
