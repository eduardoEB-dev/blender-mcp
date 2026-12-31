# Bed footing: find parts that barely touch the bed, and a better resting pose for them.
#   python -I pose_tools.py report <src.3mf>              read-only: WEAK / POSE lines
#   python -I pose_tools.py apply  <src.3mf> <dst.3mf>    lay every part that has a POSE line on its better side
# Why (2026-12-15, GB Girl White): 88 bent icing strips stood on 2 tips (0.4-1.6 mm2, one tip 0.1-0.3 mm in the air) and
# still got PASS. Turned over (arch top on the bed) they have 5-7 mm2, nothing floating, no supports.
import sys, os, re, math, subprocess, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, tmf_common as tc

FOOT_MIN = 2.0        # mm2 of underside within 0.2 mm of the bed; less = weak (a flat-bottomed small part is never weak)
POSE_FOOT = 3.0       # a better pose must reach this ...
MAX_TRIS = 60000      # ... and is only searched on small meshes

def foot(tri):
    """(underside area within 0.2 mm of the bed projected on it, XY box area) of one object's triangles (n,3,3)."""
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); z0 = tri[:, :, 2].min()
    low = (tri[:, :, 2].max(1) < z0 + 0.2) & (n[:, 2] < 0)
    return float(-n[low, 2].sum() / 2), float(np.prod(np.ptp(tri[:, :, :2].reshape(-1, 2), axis=0)))

def is_weak(tri):
    f, box = foot(tri); return f < FOOT_MIN and f < 0.25 * box, f

def obj_tris(parts, cfg_parts):
    sub = {p["id"]: p["subtype"] for p in cfg_parts}
    t = [p[1][p[2]] for p in parts if len(p[2]) and sub.get(p[0], "normal_part") == "normal_part"]
    return np.concatenate(t) if t else None

def _down(n):         # rotation that points unit vector n at the bed
    c = -n[2]
    if c > 1 - 1e-9: return np.eye(3)
    if c < -1 + 1e-9: return np.diag([1.0, -1, -1])
    v = np.cross(n, [0, 0, -1.0]); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)

def floating(v, F, nb):
    """Heights where a piece starts in mid-air (local low points more than 0.1 mm up)."""
    z = v[:, 2]; low = z.copy()
    for a, b in ((0, 1), (1, 2), (2, 0)): np.minimum.at(low, F[:, a], z[F[:, b]]); np.minimum.at(low, F[:, b], z[F[:, a]])
    z0 = z.min(); done, out = set(), []
    for i in np.where((low >= z - 1e-4) & (z > z0 + 0.1))[0]:
        if i in done: continue
        flat, st, ok = {i}, [i], True
        while st:
            for j in nb[st.pop()]:
                if z[j] < z[i] - 1e-4: ok = False
                elif abs(z[j] - z[i]) <= 1e-4 and j not in flat: flat.add(j); st.append(j)
        done |= flat
        if ok: out.append(round(float(z[i] - z0), 2))
    return sorted(out)

def measure(v, F, nb):
    t = v[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(n, axis=1) / 2
    nz = n[:, 2] / np.maximum(2 * a, 1e-12); z0 = v[:, 2].min()
    ov = a[(nz < -math.cos(math.radians(40))) & (t[:, :, 2].mean(1) > z0 + 0.3)].sum()
    return dict(foot=foot(t)[0], ov=float(ov), air=floating(v, F, nb), h=float(np.ptp(v[:, 2])))

def best_pose(tri):
    """(now, better or None, direction to point down). Better = enough footing, nothing floating, less overhang, not much taller."""
    from scipy.spatial import ConvexHull
    v, inv = np.unique(tri.reshape(-1, 3).round(4), axis=0, return_inverse=True); F = inv.reshape(-1, 3)
    nb = [set() for _ in v]
    for a, b, c in F: nb[a] |= {b, c}; nb[b] |= {a, c}; nb[c] |= {a, b}
    now = measure(v, F, nb); dirs = []
    for e in ConvexHull(v).equations:
        if not any(e[:3] @ d > 0.9995 for d in dirs): dirs.append(e[:3])
    best = None
    for d in dirs:
        w = v @ _down(d).T
        if np.ptp(w[:, 2]) > 1.5 * now["h"]: continue
        if foot(w[F])[0] < max(POSE_FOOT, 2 * now["foot"]): continue
        m = measure(w, F, nb)
        if m["air"] or m["ov"] > now["ov"]: continue
        if best is None or m["ov"] - 3 * m["foot"] < best[0]["ov"] - 3 * best[0]["foot"]: best = (m, d)
    return (now,) + (best if best else (None, None))

def survey(path):
    """[(object id, name, now foot, best_pose result or None)] for weak parts only. Copies are solved once."""
    z = zipfile.ZipFile(path); objs = tc.objects_cfg(z.read("Metadata/model_settings.config").decode("utf-8"))
    out, cache = [], {}
    for oid, parts in tc.world_parts(z).items():
        if oid not in objs: continue
        tri = obj_tris(parts, objs[oid]["parts"])
        if tri is None: continue
        weak, f = is_weak(tri)
        if not weak: continue
        single = len(parts) == 1 and not any(parts[0][3].values()) and len(tri) <= MAX_TRIS   # colours / paint: never turned over
        r = None
        if single:
            key = (len(tri), (tri - tri.reshape(-1, 3).min(0)).round(2).tobytes())
            if key not in cache: cache[key] = best_pose(tri)
            r = cache[key]
        out.append((oid, objs[oid]["meta"].get("name", oid), f, r))
    return out

if __name__ == "__main__":
    mode, src = sys.argv[1], sys.argv[2]; S = survey(src); grp, spec = {}, []
    for oid, name, f, r in S:
        good = r and r[1]
        grp.setdefault((re.sub(r"[ _]\d+$", "", name), bool(good)), []).append((oid, f, r))
        if good: spec.append("%s:%.6f,%.6f,%.6f" % ((oid,) + tuple(r[2])))
    for (nm, good), L in grp.items():
        oid, f, r = L[0]
        if good: print("POSE %d x '%s': %.1f mm2 on the bed%s -> turned %.0f deg: %.1f mm2, nothing floating, overhang %.0f -> %.0f mm2" % (
            len(L), nm, f, " + floating spots" if r[0]["air"] else "", math.degrees(math.acos(max(-1, min(1, -r[2][2])))),
            r[1]["foot"], r[0]["ov"], r[1]["ov"]))
        else: print("WEAK %d x '%s': %.1f mm2 on the bed, no better pose found -> supports ON" % (len(L), nm, f))
    print("pose: %d weak part(s), %d with a better pose" % (len(S), len(spec)))
    if mode == "apply":
        if not spec: sys.exit("FAIL no part has a better pose")
        p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "orient_objects.py"), src, sys.argv[3], ";".join(spec)], capture_output=True, text=True)
        if p.returncode: sys.exit("FAIL orient_objects: " + p.stderr[-500:])
        print("turned %d part(s) -> %s" % (len(spec), sys.argv[3]))
