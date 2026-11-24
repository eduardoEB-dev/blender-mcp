# Collar-rim kink front corner (user coords x -19..-16, y -12.7..-10.2, z 86.6..87.35): top outline kinks + crease below.
# Weighted Laplacian (xyz, top not pinned so rim rounds, no sawtooth) box |x| 13-24, y -16..-6.5, z 80-87.4 fade 2.5, both sides; then clamp z <= top.
import numpy as np
o = bpy.data.objects["Remix"]; assert o.mode == 'OBJECT'
me = o.data; n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); co0 = co.copy()
ZT = co[:, 2].max()
ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)


def outline(c, side):
    t = c[(np.abs(c[:, 2] - ZT) < 1e-3) & (np.sign(c[:, 0]) == side) & (c[:, 1] < -4)]
    a = np.degrees(np.arctan2(t[:, 1], t[:, 0])); r = np.hypot(t[:, 0], t[:, 1]); out = []
    for a0 in range(-150 if side < 0 else -60, -120 if side < 0 else -30, 3):
        m = np.abs(a - a0) < 1.5; out.append(round(r[m].max(), 2) if m.any() else None)
    return out


print("before L", outline(co, -1)); print("before R", outline(co, 1))
p = np.stack([np.abs(co[:, 0]), co[:, 1], co[:, 2]], 1)
lo = np.array([13, -16, 80.0]); hi = np.array([24, -6.5, ZT + 1])
d = np.maximum(np.maximum(lo - p, p - hi), 0).max(1); t = np.clip(1 - d / 2.5, 0, 1); w = t * t * (3 - 2 * t)
top = np.abs(co[:, 2] - ZT) < 1e-3
act = np.nonzero(w > 0)[0]; e2 = ed[(w[ed[:, 0]] > 0) | (w[ed[:, 1]] > 0)]; deg = np.bincount(e2.ravel(), minlength=n).astype(float)
for _ in range(ITERS):
    s = np.zeros_like(co); np.add.at(s, e2[:, 0], co[e2[:, 1]]); np.add.at(s, e2[:, 1], co[e2[:, 0]])
    dlt = (0.5 * w[act])[:, None] * (s[act] / np.maximum(deg[act], 1)[:, None] - co[act])
    pass
    co[act] += dlt
me.vertices.foreach_set("co", co.ravel()); me.update()
mv = np.linalg.norm(co - co0, axis=1)
print("after  L", outline(co, -1)); print("after  R", outline(co, 1))
print("smoothed", len(act), "max move", round(mv.max(), 2), "zmax", co[:, 2].max())
