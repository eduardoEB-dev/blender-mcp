# Survey head around nose socket in nose frame. z = n.p - d0 (>0 = into head, behind nose back plane)
import bpy, numpy as np, bmesh
from mathutils.bvhtree import BVHTree
WD = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\nose_smooth_work"
pl = np.load(WD + r"\plane.npy"); n = pl[:3]; d0 = pl[3]
cen = np.array([462.955, -73.308, 221.626]); cen = cen - (cen @ n - d0) * n
u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u); w = np.cross(n, u)
H = bpy.data.objects["_TMP_Head_V5SmoothEyes_EyesMirrorClean"]
M = H.matrix_world; print("head matrix identity", M == M.Identity(4))
V = np.array([M @ v.co for v in H.data.vertices]); F = [tuple(p.vertices) for p in H.data.polygons]
P = V - cen; x, y, z = P @ u, P @ w, P @ n
near = (np.hypot(x, y) < 22) & (np.abs(z) < 12)
print("head verts near", near.sum(), "faces", len(F))
print("all tris", all(len(f) == 3 for f in F))
C = np.array([np.array(M @ p.center) for p in H.data.polygons]) - cen; cx, cy, cz = C @ u, C @ w, C @ n
N = np.array([np.array(H.data.polygons[i].normal) for i in range(len(F))]) @ np.array(M.to_3x3()).T
nn = N @ n
m = (np.hypot(cx, cy) < 20) & (np.abs(cz) < 12)
print("local faces", m.sum())
# faces facing -n (toward nose) = socket floor candidates
for lab, mm in [("face -n", m & (nn < -0.99)), ("face +n", m & (nn > 0.99))]:
    vals, cnt = np.unique(cz[mm].round(2), return_counts=True)
    print(lab, list(zip(vals, cnt))[:30])
# nose / key objects z ranges
for k in ["_TMP_V5_PlushNose_BackSmooth", "V5_GlueKey12", "V5_GlueKey13", "V5_GlueKey14", "V5_GlueKey15"]:
    o = bpy.data.objects[k]; Q = np.array([o.matrix_world @ v.co for v in o.data.vertices]) - cen
    print(k, "z", (Q @ n).min().round(3), (Q @ n).max().round(3), "x", (Q @ u).min().round(2), (Q @ u).max().round(2), "y", (Q @ w).min().round(2), (Q @ w).max().round(2), "hidden", o.hide_get())
# head surface radial profile: for angles, rim position: outer skin z (min z along ray direction -n?) sample head by rays along -n from z=+15 at (x,y)
T = BVHTree.FromPolygons([tuple(v) for v in V], F)
from mathutils import Vector
print("ray down -n from behind (z=+20) hits: first hit z per (x,y)")
for r in [0, 4, 8, 10, 12, 13, 14, 15, 16, 18]:
    row = []
    for t in range(0, 360, 45):
        a = np.radians(t); o = cen + r * np.cos(a) * u + r * np.sin(a) * w - 30 * n
        hits = []; org = Vector(o)
        for _ in range(8):
            h = T.ray_cast(org, Vector(n), 60)
            if h[0] is None: break
            hits.append(round(float((np.array(h[0]) - cen) @ n), 2)); org = h[0] + Vector(n) * 1e-4
        row.append(f"{t}:{hits[:3]}")
    print("r", r, " ".join(row))
