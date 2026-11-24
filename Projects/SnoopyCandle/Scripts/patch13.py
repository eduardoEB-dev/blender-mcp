# Left/right body side dent: diagonal crease x ±34, y -10.5 z 40.7 -> y 7.5 z 47 (user coords, dent_pts.py).
# + band along noarms2 fair-box seams. Target smoothness = back area x ±26-32, y 17-27, z 50-53. Weighted Laplacian in band (dist to crease < BAND, fade 2), both sides.
# Works in EDIT mode (bmesh.from_edit_mesh) or OBJECT mode.
import numpy as np, bmesh
from mathutils import kdtree
exec(open(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\dent_pts.py").read())
o = bpy.data.objects["Remix"]; me = o.data; edit = o.mode == 'EDIT'
if edit:
    bm = bmesh.from_edit_mesh(me); bm.verts.ensure_lookup_table()
    co = np.array([v.co[:] for v in bm.verts]); ed = np.array([(e.verts[0].index, e.verts[1].index) for e in bm.edges])
else:
    n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
n = len(co); co0 = co.copy()
P = np.array(DENT); P[:, 0] = np.abs(P[:, 0])
# densify polyline (sorted by y)
P = P[np.argsort(P[:, 1])]; D = np.concatenate([np.linspace(P[i], P[i + 1], 6) for i in range(len(P) - 1)])
kd = kdtree.KDTree(len(D))
for i, p in enumerate(D): kd.insert(p, i)
kd.balance()
cand = np.nonzero((np.abs(co[:, 0]) > 26) & (co[:, 1] > -20) & (co[:, 1] < 17) & (co[:, 2] > 34) & (co[:, 2] < 54))[0]
dist = np.full(n, 99.0)
for i in cand: dist[i] = kd.find((abs(co[i, 0]), co[i, 1], co[i, 2]))[2]
# + seam band round noarms2.py fair box (|x| 22-45, y -18..10, z 35..58): its edges show as a soft sunken outline
ax = np.abs(co[:, 0]); yy, zz = co[:, 1], co[:, 2]
inb = (ax > 22) & (ax < 45)
dy = np.minimum(np.abs(yy + 18), np.abs(yy - 10)) * ((zz > 35 - 2) & (zz < 58 + 2))
dz = np.minimum(np.abs(zz - 35), np.abs(zz - 58)) * ((yy > -18 - 2) & (yy < 10 + 2))
dy[~((zz > 33) & (zz < 60))] = 99; dz[~((yy > -20) & (yy < 12))] = 99
dbox = np.where(inb, np.minimum(dy, dz), 99)
dist = np.minimum(dist, dbox)
t = np.clip(1 - (dist - BAND) / 2.0, 0, 1); w = t * t * (3 - 2 * t)
act = np.nonzero(w > 0)[0]; e2 = ed[(w[ed[:, 0]] > 0) | (w[ed[:, 1]] > 0)]; deg = np.bincount(e2.ravel(), minlength=n).astype(float)
for _ in range(ITERS):
    s = np.zeros_like(co); np.add.at(s, e2[:, 0], co[e2[:, 1]]); np.add.at(s, e2[:, 1], co[e2[:, 0]])
    co[act] += (0.5 * w[act])[:, None] * (s[act] / np.maximum(deg[act], 1)[:, None] - co[act])
if edit:
    for i in act: bm.verts[i].co = co[i]
    bmesh.update_edit_mesh(me)
else:
    me.vertices.foreach_set("co", co.ravel()); me.update()
mv = np.linalg.norm(co - co0, axis=1)
print("edit", edit, "smoothed", len(act), "max move", round(mv.max(), 2), "at", co[mv.argmax()].round(1), "L/R moved", (mv[co[:, 0] < 0] > .02).sum(), (mv[co[:, 0] > 0] > .02).sum())
