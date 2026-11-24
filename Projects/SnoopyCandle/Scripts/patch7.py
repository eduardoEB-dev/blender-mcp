# Remix step 6d: wavy vertical lines on belly sides (user sel x -21.5 & x -27.4, y -29..-21, z 41-52; = edge of patch6 smooth
# fade / old patch5 side ends). Extra weighted Laplacian on that strip, both sides (symmetric), mittens masked. No remesh.
import bmesh
import numpy as np
o = bpy.data.objects["Remix"]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='OBJECT')
BOXES = [((sx * 31.0 if sx < 0 else 18.0), -32.0, 38.0, (sx * 18.0 if sx < 0 else 31.0), -17.0, 56.0) for sx in (-1, 1)]
FADE, ITER, LAM = 4.0, 200, 0.5
MIT_X, MIT_Y, MIT_R, MIT_FADE = 34.0, -5.0, 11.5 * 0.85 + 1.5, 2.0
me = o.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
w = np.zeros(n)
for b in BOXES:
    lo, hi = np.array(b[0:3]), np.array(b[3:6])
    d = np.maximum(np.maximum(lo - co, co - hi), 0).max(1); w = np.maximum(w, np.clip(1 - d / FADE, 0, 1))
dm = np.hypot((np.abs(co[:, 0]) - MIT_X) / 0.85, co[:, 1] - MIT_Y)
w *= np.where(co[:, 2] > 36, np.clip((dm - MIT_R) / MIT_FADE, 0, 1), 1.0)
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
print("smoothed", len(act), "boxes", BOXES)
