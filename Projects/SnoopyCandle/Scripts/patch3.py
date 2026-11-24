# Patch 3: smooth patched zones (-X side): weighted Laplacian, falloff outside hole boxes; mitten/arm masked (keeps grooves + thumb).
import bmesh
import numpy as np
ZONES = [((-44.2, -46.8, 29.4), (-23.4, -31.4, 47.4)),     # leg top hole box (patch1)
         ((-41.1, -31.7, 30.2), (-21.0, 6.0, 60.6))]       # belly / under mitten hole box (patch2)
PAD, FADE, ITER, LAM = 1.5, 3.0, 60, 0.5
MIT_C, MIT_R, MIT_FADE = (-34.0, -5.0), 11.5 * 0.85 + 1.5, 2.0   # arm/mitten axis (x, y) + radius: not smoothed
o = bpy.data.objects["Remix"]
me = o.data
n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
w = np.zeros(n)
for lo, hi in ZONES:
    lo = np.array(lo) - PAD; hi = np.array(hi) + PAD
    d = np.maximum(np.maximum(lo - co, co - hi), 0).max(1)                  # distance outside box
    w = np.maximum(w, np.clip(1 - d / FADE, 0, 1))
dm = np.hypot((co[:, 0] - MIT_C[0]) / 0.85, co[:, 1] - MIT_C[1])                # mitten/arm column
w *= np.where(co[:, 2] > 36, np.clip((dm - MIT_R) / MIT_FADE, 0, 1), 1.0)
w = w * w * (3 - 2 * w)
act = np.nonzero(w > 0)[0]
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
keep = (w[ed[:, 0]] > 0) | (w[ed[:, 1]] > 0); ed = ed[keep]
deg = np.bincount(ed.ravel(), minlength=n).astype(float)
for it in range(ITER):
    for f in (LAM,):
        s = np.zeros_like(co)
        np.add.at(s, ed[:, 0], co[ed[:, 1]]); np.add.at(s, ed[:, 1], co[ed[:, 0]])
        avg = s / np.maximum(deg, 1)[:, None]
        co[act] += (f * w[act])[:, None] * (avg[act] - co[act])
me.vertices.foreach_set("co", co.ravel()); me.update()
print("smoothed verts", len(act))
