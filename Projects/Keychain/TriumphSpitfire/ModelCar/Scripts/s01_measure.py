"""Spitfire baseline measurements, standalone (system python + numpy/scipy, no Blender).
Reads the immutable GLB read-only, maps it to the MASTER frame, writes Data/baseline_measurements.json.
MASTER frame (same as Blender/Spitfire_Source.blend MASTER_Spitfire_240): 1 unit = 1 mm, Z up, ground z=0,
centerline x=0, length along Y, car FRONT = -Y, +X = car LEFT side (driver side, LHD).
Mapping glTF(x,y,z) -> master(240x, -240z, 240y)  (glTF Y-up, length on glTF Z, already centred).
Usage: python -I s01_measure.py <ModelCar dir>
All values are mesh-derived; 'method' fields say how. Wheel fits assume a round tire.
"""
import sys, os, json, struct, hashlib
import numpy as np
from scipy.spatial import cKDTree

ROOT = sys.argv[1]
GLB = os.path.join(ROOT, "GLB", "Spitfire v1.glb")
OUT = os.path.join(ROOT, "Data", "baseline_measurements.json")
S = 240.0


def load():
    b = open(GLB, "rb").read()
    jl = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + jl])
    bin0 = 20 + jl + 8
    prim = j["meshes"][0]["primitives"][0]

    def acc(i, dt, n):
        a = j["accessors"][i]; bv = j["bufferViews"][a["bufferView"]]
        off = bin0 + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(b, dtype=dt, count=a["count"] * n, offset=off).reshape(-1, n) if n > 1 else \
            np.frombuffer(b, dtype=dt, count=a["count"], offset=off)
    p = acc(prim["attributes"]["POSITION"], "<f4", 3).astype(np.float64)
    ia = j["accessors"][prim["indices"]]
    dt = {5125: "<u4", 5123: "<u2"}[ia["componentType"]]
    f = acc(prim["indices"], dt, 1).reshape(-1, 3)
    v = np.column_stack([S * p[:, 0], -S * p[:, 2], S * p[:, 1]])
    return v, f, hashlib.sha256(b).hexdigest()


def r3(x):
    return None if x is None else (round(float(x), 3) if np.isscalar(x) else [round(float(y), 3) for y in x])


v, f, sha = load()
mn, mx = v.min(0), v.max(0)
res = {"source": {"glb": "GLB/Spitfire v1.glb", "sha256": sha, "verts": len(v), "tris": len(f)},
       "frame": "mm; Z up; ground z=0 = mesh min z; x=0 centerline; FRONT=-Y; +X = car left (LHD driver side)",
       "bounds_min": r3(mn), "bounds_max": r3(mx), "dims_LxWxH": r3([mx[1] - mn[1], mx[0] - mn[0], mx[2] - mn[2]])}

# extreme points: what defines front/rear/side extents
for name, ax, fn in [("front_most(-Y)", 1, np.argmin), ("rear_most(+Y)", 1, np.argmax),
                     ("left_most(+X)", 0, np.argmax), ("right_most(-X)", 0, np.argmin), ("top(+Z)", 2, np.argmax)]:
    res.setdefault("extreme_points", {})[name] = r3(v[fn(v[:, ax])])

# bilateral symmetry: mirror x, nearest-vertex distance
tree = cKDTree(v)
d, _ = tree.query(v[::20] * np.array([-1, 1, 1]))
res["symmetry_mirrorX_vertex_dist"] = {"p50": r3(np.percentile(d, 50)), "p95": r3(np.percentile(d, 95)),
                                       "p99": r3(np.percentile(d, 99)), "max": r3(d.max()),
                                       "method": "every 20th vertex mirrored in X, NN distance to mesh vertices"}

# wheels
wheels = {}
for wy, yname in [(-1, "front"), (1, "rear")]:
    for wx, xname in [(1, "left"), (-1, "right")]:
        q = v[(np.sign(v[:, 0]) == wx) & (np.sign(v[:, 1]) == wy)]
        # lowest vertex of this quadrant within 25..95 mm of the car middle in |y| = tire bottom
        qq = q[(np.abs(q[:, 1]) > 25) & (np.abs(q[:, 1]) < 95)]
        zb = qq[:, 2].min()
        c = qq[qq[:, 2] < zb + 0.4]
        y0, x0 = np.median(c[:, 1]), np.median(c[:, 0])
        cxs = (c[:, 0].min() - 4, c[:, 0].max() + 4)
        loc = q[(np.abs(q[:, 1] - y0) < 30) & (q[:, 0] > cxs[0]) & (q[:, 0] < cxs[1])]
        # chord fit on low slices (only tire below the body): w^2 = 2Rz - z^2
        zs, hw, cy = [], [], []
        for z in zb + np.arange(0.6, 7.01, 0.4):
            sl = loc[np.abs(loc[:, 2] - z) < 0.15]
            if len(sl) < 6: continue
            zs.append(z - zb); hw.append((sl[:, 1].max() - sl[:, 1].min()) / 2); cy.append((sl[:, 1].max() + sl[:, 1].min()) / 2)
        zs, hw = np.array(zs), np.array(hw)
        R_each = (hw ** 2 + zs ** 2) / (2 * zs)
        R = float(np.median(R_each[zs > 2.0])) if (zs > 2.0).any() else float(np.median(R_each))
        yc = float(np.median(cy)); zc = zb + R
        dyz = np.hypot(loc[:, 1] - yc, loc[:, 2] - zc)
        low = loc[(loc[:, 2] < zc)]
        dl = np.hypot(low[:, 1] - yc, low[:, 2] - zc)
        tread = low[(dl > 0.85 * R) & (dl < R + 0.3)]
        tx = (tread[:, 0].min(), tread[:, 0].max()) if len(tread) else (None, None)
        # outer face profile: max outward |x| vs radius (lower half, inside tire radius)
        prof = []
        for r0 in np.arange(0, R + 0.01, 0.5):
            m = (dl >= r0) & (dl < r0 + 0.5)
            prof.append([round(float(r0), 2), r3(np.max(wx * low[m, 0])) if m.any() else None])
        # arch clearance: upper half, within tire x span, first vertices beyond the tire radius
        up = loc[(loc[:, 2] > zc)]
        if tx[0] is not None:
            up = up[(up[:, 0] > tx[0]) & (up[:, 0] < tx[1])]
        du = np.hypot(up[:, 1] - yc, up[:, 2] - zc)
        beyond = du[du > R + 0.3]
        # largest radial air gap above the axle between R-1 and R+12 (tire top -> arch underside)
        ds = np.sort(du[(du > R - 1) & (du < R + 12)])
        if len(ds) > 2:
            k = int(np.argmax(np.diff(ds))); arch = {"tire_outer_r_above_axle": r3(ds[k]), "arch_inner_r": r3(ds[k + 1]),
                                                     "radial_air_gap": r3(ds[k + 1] - ds[k]), "method": "largest gap in sorted YZ radii of verts above axle within tire x span"}
        else:
            arch = None
        outer = tx[1] if wx > 0 else -tx[0]
        lipv = q[(np.abs(q[:, 1] - yc) < R + 15) & (q[:, 2] > zc) & (wx * q[:, 0] > outer + 0.2)]
        dlip = np.hypot(lipv[:, 1] - yc, lipv[:, 2] - zc)
        lip = {"outer_arch_lip_min_r": r3(dlip.min()) if len(dlip) else None,
               "lip_gap_to_tire_R": r3(dlip.min() - R) if len(dlip) else None,
               "method": "verts above axle, outboard of tire outer face +0.2 mm (body arch lip), min YZ radius from axle"}
        wheels[f"{yname}_{xname}"] = {
            "center_xyz": r3([(tx[0] + tx[1]) / 2 if tx[0] is not None else x0, yc, zc]),
            "tire_radius": r3(R), "tire_bottom_z": r3(zb), "tire_diameter": r3(2 * R),
            "chord_fit_R_spread": r3([R_each.min(), R_each.max()]),
            "tread_x_span": r3(tx), "tire_width": r3(tx[1] - tx[0]) if tx[0] is not None else None,
            "contact_patch": {"n": int(len(c)), "y_span": r3([c[:, 1].min(), c[:, 1].max()]), "x_span": r3([c[:, 0].min(), c[:, 0].max()])},
            "arch": arch, "arch_lip": lip,
            "outer_face_profile_r_vs_maxOutwardX": prof,
            "method": "R from low-slice chord fit (z 0.6-7 mm, assumes round tire, contact=ground); center z = R; width = x span of lower-half tread band; arch gap = nearest vertex above axle beyond R+0.3 within tire x span (ESTIMATE, single mesh: may hit inner tire/fender geometry)"}
res["wheels"] = wheels
W = wheels
try:
    res["wheelbase_left"] = r3(W["rear_left"]["center_xyz"][1] - W["front_left"]["center_xyz"][1])
    res["wheelbase_right"] = r3(W["rear_right"]["center_xyz"][1] - W["front_right"]["center_xyz"][1])
    res["track_front_tire_centers"] = r3(W["front_left"]["center_xyz"][0] - W["front_right"]["center_xyz"][0])
    res["track_rear_tire_centers"] = r3(W["rear_left"]["center_xyz"][0] - W["rear_right"]["center_xyz"][0])
except Exception as e:
    res["wheelbase_error"] = str(e)

# ride height: lowest body vertex outside wheel zones
mask = np.ones(len(v), bool)
for w in W.values():
    if "center_xyz" in w:
        cx, cy_, cz = w["center_xyz"]
        mask &= ~((np.abs(v[:, 1] - cy_) < w["tire_radius"] + 3) & (np.sign(v[:, 0]) == np.sign(cx)) & (np.abs(v[:, 0]) > abs(w["tread_x_span"][0] if cx > 0 else w["tread_x_span"][1]) - 3))
body = v[mask]
res["body_lowest_outside_wheels"] = r3(body[np.argmin(body[:, 2])])
mid = body[np.abs(body[:, 1]) < 10]
res["sill_lowest_z_at_mid_length(|y|<10)"] = r3(mid[:, 2].min()) if len(mid) else None

os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(res, open(OUT, "w"), indent=1)
summ = {k: res[k] for k in res if k not in ("wheels",)}
summ["wheels"] = {k: {kk: w.get(kk) for kk in ("center_xyz", "tire_bottom_z", "tire_diameter", "tire_width", "arch_lip", "chord_fit_R_spread")} for k, w in W.items()}
print(json.dumps(summ, indent=1))
