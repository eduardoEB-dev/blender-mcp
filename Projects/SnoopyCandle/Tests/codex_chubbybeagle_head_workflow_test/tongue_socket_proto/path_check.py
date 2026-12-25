"""Read-only (never saves): withdrawal-direction check. For theta (deg below horizontal, toward front -Y),
core surface samples swept by the tongue moving 0..30 mm along the path = material a socket must remove.
Split: inside seated tongue+CLR envelope (expected pocket) vs outside (relief). Relief that is visible from
outside with the tongue seated = visible chin change."""
import bpy, json, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here = Path(__file__).parent
core = bpy.data.objects["S0_Core_original"]; tg = bpy.data.objects["V5_PlushTongue"]
def arrays(ob):
    me = ob.data; M = np.array(ob.matrix_world); me.calc_loop_triangles()
    v = np.array([M[:3, :3] @ np.array(x.co) + M[:3, 3] for x in me.vertices])
    return v, np.array([t.vertices[:] for t in me.loop_triangles])
cv, ct = arrays(core); tv, tt = arrays(tg)
AX = np.array([462.9, -8.35, 0])
c = cv[ct].mean(1); zone = (((c - AX) > [-26, -70, 155]) & ((c - AX) < [26, -24, 196])).all(1)
rng = np.random.default_rng(0)
T = cv[ct[zone]]; w = rng.dirichlet([1, 1, 1], size=(len(T), 3))
S = np.einsum('tnk,tkd->tnd', w, T).reshape(-1, 3)
nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(nrm, axis=1) / 2
nrm = np.repeat(nrm / np.where(ar[:, None] > 0, 2 * ar[:, None], 1), 3, 0); sa = np.repeat(ar / 3, 3)
bt = BVHTree.FromPolygons([tuple(x) for x in tv], tt.tolist(), all_triangles=True)
both = BVHTree.FromPolygons([tuple(x) for x in np.vstack([cv, tv])], np.vstack([ct, tt + len(cv)]).tolist(), all_triangles=True)
def inside_t(p):  # tongue is clean: parity of 2 rays agree
    r = []
    for dv in (Vector((0, 0, 1)), Vector((0.31, 0.57, -0.76))):
        o, k = Vector(p), 0
        for _ in range(60):
            h = bt.ray_cast(o, dv, 500)
            if h[0] is None: break
            k += 1; o = h[0] + dv * 1e-5
        r.append(k & 1)
    return r[0] == 1 and r[1] == 1
# signed distance of each sample to seated tongue
sd = np.empty(len(S))
for i, p in enumerate(S):
    loc, n, _, d = bt.find_nearest(Vector(p)); sd[i] = d if (Vector(p) - loc).dot(n) >= 0 else -d
CLR = 0.15
cand = np.flatnonzero(sd < 32)
DIRS = [Vector((x, y, z)) for x, y, z in np.random.default_rng(3).normal(size=(24, 3)) / 1]
def visible(p, n):
    for dv in DIRS:
        dv = dv.normalized()
        for s in (1, -1):
            if both.ray_cast(Vector((p + s * 0.03 * n).tolist()), dv, 1000)[0] is None: return True
    return False
res = {}
for th in (0, 15, 25, 35, 45):
    d = np.array([0, -math.cos(math.radians(th)), -math.sin(math.radians(th))])
    swept = np.zeros(len(S), bool)
    for i in cand:
        if sd[i] <= CLR: swept[i] = True; continue  # seated envelope
        for s in np.arange(0.25, 30.01, 0.25):  # sample p - s*d inside seated tongue <=> tongue moved by s covers p
            if inside_t(S[i] - s * d): swept[i] = True; break
    relief = swept & (sd > CLR)
    vis = np.array([visible(S[i], nrm[i]) for i in np.flatnonzero(relief)], bool)
    rv = np.flatnonzero(relief)[vis]
    res[th] = dict(relief_area_mm2=round(float(sa[relief].sum()), 2), relief_max_offset_mm=round(float(sd[relief].max()), 2) if relief.any() else 0,
                   visible_relief_area_mm2=round(float(sa[rv].sum()), 2),
                   visible_relief_offset_p50_max_mm=[round(float(np.median(sd[rv])), 2), round(float(sd[rv].max()), 2)] if len(rv) else [0, 0],
                   visible_relief_bbox_local=[(S[rv] - AX).min(0).round(1).tolist(), (S[rv] - AX).max(0).round(1).tolist()] if len(rv) else None)
    print(th, res[th], flush=True)
(here / "path_check.json").write_text(json.dumps(res, indent=1))
print("@@DONE@@")
