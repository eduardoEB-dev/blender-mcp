# Fix for knight_orig_neck.py first run: BULGE was applied in local units (object scale 183.54) -> caps bowed ~5.5 mm.
# Cap verts = last 200 verts (2 caps x (3 rings x 33 + centre)), created in order ring1..3, centre per cap.
# Recovers each vert's rim point, rewrites it with bulge 0.03 mm world. Globals: APPLY, NV0 (136087).
import bpy, json, numpy as np
from mathutils import Vector
assert bpy.data.filepath.lower().endswith('doomsnoopy.blend'), bpy.data.filepath
O = bpy.data.objects['Original_DogKnight']; assert O.mode == 'OBJECT'
me = O.data; assert len(me.vertices) == NV0 == 136087, len(me.vertices)
J = json.load(open(r"D:\Blender\blender-mcp\Projects\SnoopyDrDoom\Scripts\knight_neck_seam.json"))
Mi = O.matrix_world.inverted(); s = O.scale[0]
L = np.array([tuple(Mi @ Vector(p)) for p in J['loop']])
cen = L.mean(0); n = np.linalg.svd(L - cen)[2][2]
if (O.matrix_world.to_3x3() @ Vector(n)).z < 0: n = -n
B0, K, m = 0.03, 4, 33
co = np.array([tuple(v.co) for v in me.vertices]); base = NV0 - 200
new = co.copy(); worst = 0
for cap in range(2):
    o = base + cap * (m * (K - 1) + 1)
    cv = co[o + m * (K - 1)]; sgn = 1 if (cv - cen) @ n > 0 else -1
    assert abs(abs((cv - cen) @ n) - B0) < 1e-6, (cv - cen) @ n
    new[o + m * (K - 1)] = cen + n * sgn * B0 / s
    for k in range(1, K):
        t = k / K; h = B0 * (1 - (1 - t) ** 2) * sgn
        for i in range(m):
            v = co[o + (k - 1) * m + i]
            rim = (v - cen * t - n * h) / (1 - t)
            worst = max(worst, np.min(np.linalg.norm(L - rim, axis=1)))
            new[o + (k - 1) * m + i] = rim * (1 - t) + cen * t + n * h / s
print('rim recover worst (local)', worst, 'world', worst * s)
assert worst * s < 1e-3
mv = np.linalg.norm(new - co, axis=1) * s; print('moved verts', (mv > 1e-6).sum(), 'max move mm', mv.max())
if APPLY:
    me.vertices.foreach_set('co', new.ravel()); me.update()
    bpy.ops.wm.save_mainfile(); print('saved', len(bpy.data.objects['Original_DogKnight'].data.vertices))
