# Remix step 6e: dent line on thigh side under mitten (user sel x -36.7, y -6.2..1.8, z 33.3-37.8). Weighted Laplacian in box,
# both sides; mitten (ellipsoid around mitten-bottom sphere, x flat 0.85) masked so mitten shape kept.
import numpy as np
o = bpy.data.objects["Remix"]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='OBJECT')
BOX_X, BOX_Y, BOX_Z = (33.0, 40.0), (-9.0, 4.5), (30.0, 40.0)   # |x|
FADE, ITER, LAM = 3.0, 150, 0.5
MIT_C, MIT_R, MIT_FLAT, MIT_PAD = (34.0, -5.0, 50.0), 11.5, 0.85, 1.0   # (|x|, y, z) mitten bottom sphere
me = o.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
ax = np.abs(co[:, 0])
lo = np.array([BOX_X[0], BOX_Y[0], BOX_Z[0]]); hi = np.array([BOX_X[1], BOX_Y[1], BOX_Z[1]])
p = np.stack([ax, co[:, 1], co[:, 2]], 1)
d = np.maximum(np.maximum(lo - p, p - hi), 0).max(1); w = np.clip(1 - d / FADE, 0, 1)
dm = np.sqrt(((ax - MIT_C[0]) / MIT_FLAT) ** 2 + (co[:, 1] - MIT_C[1]) ** 2 + np.maximum(MIT_C[2] - co[:, 2], 0) ** 2)
w *= np.clip((dm - MIT_R - MIT_PAD) / 1.5, 0, 1)
w = w * w * (3 - 2 * w)
act = np.nonzero(w > 0)[0]
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
ed = ed[(w[ed[:, 0]] > 0) | (w[ed[:, 1]] > 0)]
deg = np.bincount(ed.ravel(), minlength=n).astype(float)
for it in range(ITER):
    s = np.zeros_like(co)
    np.add.at(s, ed[:, 0], co[ed[:, 1]]); np.add.at(s, ed[:, 1], co[ed[:, 0]])
    co[act] += (LAM * w[act])[:, None] * (s[act] / np.maximum(deg[act], 1)[:, None] - co[act])
me.vertices.foreach_set("co", co.ravel()); me.update()
print("smoothed", len(act))
