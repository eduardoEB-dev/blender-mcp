"""Stage 1a (read-only on proto): classify socket-zone faces of S0_Core_original.
skin = one side in, other out (majority of 9 rays); junk = both sides same. Saves stage1_faces.npz."""
import bpy, json, math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here = Path(__file__).parent
AX = np.array([462.9, -8.35, 0.0])
core = bpy.data.objects["S0_Core_original"]; tg = bpy.data.objects["V5_PlushTongue"]
def arrays(ob):
    me = ob.data; M = np.array(ob.matrix_world)
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    me.calc_loop_triangles()
    lt = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("vertices", lt)
    lp = np.empty(len(me.loop_triangles), np.int64); me.loop_triangles.foreach_get("polygon_index", lp)
    return v, lt.reshape(-1, 3), lp
cv, ct, cp = arrays(core); tv, tt, _ = arrays(tg)
bc = BVHTree.FromPolygons([tuple(x) for x in cv], ct.tolist(), all_triangles=True)
bt = BVHTree.FromPolygons([tuple(x) for x in tv], tt.tolist(), all_triangles=True)
lo = AX + [-24, -66, 155]; hi = AX + [24, -24, 196]
cen = cv[ct].mean(1)
zone = np.flatnonzero(((cen > lo) & (cen < hi)).all(1))
n = np.cross(cv[ct[zone, 1]] - cv[ct[zone, 0]], cv[ct[zone, 2]] - cv[ct[zone, 0]])
area = np.linalg.norm(n, axis=1) / 2
nn = n / np.where(area[:, None] > 0, 2 * area[:, None], 1)
rng = np.random.default_rng(1)
D = rng.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
D = [Vector(x) for x in D]
def parity(p):
    votes = 0
    for dv in D:
        o, k = Vector(p), 0
        for _ in range(400):
            h = bc.ray_cast(o, dv, 3000)
            if h[0] is None: break
            k += 1; o = h[0] + dv * 1e-5
        votes += k & 1
    return votes  # 0..9 inside votes
EPS = 0.01
front = np.zeros(len(zone), np.int8); back = np.zeros(len(zone), np.int8)
for i, (c, m) in enumerate(zip(cen[zone], nn)):
    front[i] = parity(c + EPS * m); back[i] = parity(c - EPS * m)
# signed distance to tongue (negative inside)
td = np.zeros(len(zone))
for i, c in enumerate(cen[zone]):
    loc, nor, _, dist = bt.find_nearest(Vector(c))
    td[i] = dist if (Vector(c) - loc).dot(nor) >= 0 else -dist
np.savez_compressed(here / "stage1_faces.npz", zone=zone, poly=cp[zone], front=front, back=back, tdist=td, area=area,
                    cen=cen[zone], normal=nn)
f_out, b_in = front <= 3, back >= 6
skin = f_out & b_in
inverted = (front >= 6) & (back <= 3)
junk_in = (front >= 6) & (back >= 6); junk_out = (front <= 3) & (back <= 3)
unsure = ~(skin | inverted | junk_in | junk_out)
bands = [(-99, -0.0), (0, 0.2), (0.2, 1), (1, 3), (3, 6), (6, 99)]
rep = {"zone_tris": int(len(zone)), "skin": int(skin.sum()), "inverted": int(inverted.sum()), "junk_both_inside": int(junk_in.sum()),
       "junk_both_outside": int(junk_out.sum()), "unsure": int(unsure.sum()), "zero_area": int((area == 0).sum())}
for a, b in bands:
    m = (td > a) & (td <= b)
    rep[f"tongue_dist_{a}_{b}"] = {k: int((v & m).sum()) for k, v in
        dict(skin=skin, inverted=inverted, junk_in=junk_in, junk_out=junk_out, unsure=unsure).items()}
(here / "stage1_classify.json").write_text(json.dumps(rep, indent=1))
print("@@DONE@@", json.dumps(rep), flush=True)
