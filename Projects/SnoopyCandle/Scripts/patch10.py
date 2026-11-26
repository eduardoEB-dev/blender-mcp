# Remix step 9b (after arm25.py): groove ring round new mitten bottom (deeper old-mitten cut) + faint vertical lines from collar
# down body sides (edges of old arm cut strip, y ~-17 / ~+8). Weighted Laplacian, both sides; finger grooves + thumb masked.
import numpy as np
exec(open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\arm25.py", encoding="utf-8").read().split("o = bpy.data")[0])  # params/helpers
o = bpy.data.objects["Remix"]
me = o.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
ax, y, z = np.abs(co[:, 0]), co[:, 1], co[:, 2]
xb = np.interp(z, bz_, bx_) + 0.5
zb, rb = ARM_R[-1]; cxb = cx_new(zb, rb) if "cx_new" in globals() else None
D = SINK * 2 * FLAT * rb; cxb = belly(zb) + ARM_OUT - D
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)


def box_w(xr, yr, zr, fade):
    p = np.stack([ax, y, z], 1); lo = np.array([xr[0], yr[0], zr[0]]); hi = np.array([xr[1], yr[1], zr[1]])
    d = np.maximum(np.maximum(lo - p, p - hi), 0).max(1); t = np.clip(1 - d / fade, 0, 1); return t * t * (3 - 2 * t)


# mitten-bottom ring: shell around mitten ellipsoid (dist from mitten surface -0.6..2.5), below mitten widest
dm = np.sqrt(((ax - cxb) / FLAT) ** 2 + (y - ARM_Y) ** 2 + np.minimum(z - zb, 0) ** 2) - rb
w1 = ((dm > -0.6) & (dm < 2.5) & (z < zb) & (z > zb - rb - 3)).astype(float)
# strip edges: from collar down to arm emergence, front + back of arm footprint, near body side plane
w2 = np.maximum(box_w((xb.min() - 99, 99), (-23, -11), (58, Z_BOT - 0.6), 2.5), box_w((xb.min() - 99, 99), (2, 12), (58, Z_BOT - 0.6), 2.5))
w2 *= (np.abs(ax - xb) < 4)
w = np.maximum(w1, w2)
w[(ax > cxb) & (np.abs(y - ARM_Y) < FINGER_DY + 2.5) & (z < zb - rb * 0.55 + FINGER_L + 1.5) & (dm < 1.0)] = 0
w[np.sqrt((ax - cxb) ** 2 + (y - (ARM_Y + rb * 0.9)) ** 2 + (z - THUMB_Z) ** 2) < THUMB_R + 0.8] = 0
w[z > Z_BOT - 0.4] = 0
act = np.nonzero(w > 0)[0]; e2 = ed[(w[ed[:, 0]] > 0) | (w[ed[:, 1]] > 0)]; deg = np.bincount(e2.ravel(), minlength=n).astype(float)
for _ in range(60):
    s = np.zeros_like(co); np.add.at(s, e2[:, 0], co[e2[:, 1]]); np.add.at(s, e2[:, 1], co[e2[:, 0]])
    co[act] += (0.5 * w[act])[:, None] * (s[act] / np.maximum(deg[act], 1)[:, None] - co[act])
me.vertices.foreach_set("co", co.ravel()); me.update()
print("smoothed", len(act), "stats", stats(o))
