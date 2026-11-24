# Flat-squash body underside (feet + butt) so layers start on a wide flat sole and curve up at ~45 deg (no supports).
# z' = z - E*(1 - z/H)^2 for z < H, clamped >= 0: verts below ZC land on bed (sole = old ZC slice outline), band ZC..H
# stretched vertically (steeper walls), C1 blend at H. Height/stack unchanged; xy untouched. Tail (split off later) masked.
# Rerun-safe from hidden Remix_presquash. Globals: ZC, H
import bpy, numpy as np
ZC = globals().get("ZC", 4.0); H = globals().get("H", 14.0)
E = ZC / (1 - ZC / H) ** 2
TAIL_Y = (44.0, 50.0); TAIL_X = (9.0, 14.0)      # same tail mask as tail_v3 (|x|<=7.6, root y 44)
ob = bpy.data.objects["Remix"]; assert ob.mode == 'OBJECT'; bk = bpy.data.objects.get("Remix_presquash")
if bk is None:
    bk = bpy.data.objects.new("Remix_presquash", ob.data.copy()); bpy.context.scene.collection.objects.link(bk)
    bk.matrix_world = ob.matrix_world.copy(); bk.hide_set(True); bk.hide_render = True
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
me = ob.data; n = len(me.vertices); co = np.empty(n * 3); bk.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
x, y, z = co.T
tail = ss(*TAIL_Y, y) * (1 - ss(*TAIL_X, np.abs(x)))
zs = np.where(z < H, np.maximum(z - E * (1 - np.clip(z, 0, H) / H) ** 2, 0.0), z)
co[:, 2] = z + (1 - tail) * (zs - z)
me.vertices.foreach_set("co", co.ravel()); me.update()
# report: underside overhang (deg from vertical) by height, sole area
import bmesh
b = bmesh.new(); b.from_mesh(me); A = []; NZ = []; ZC_ = []
for f in b.faces: A.append(f.calc_area()); NZ.append(f.normal.z); ZC_.append(f.calc_center_median().z)
b.free(); A, NZ, ZC_ = map(np.array, (A, NZ, ZC_)); ang = np.degrees(np.arcsin(np.clip(-NZ, 0, 1)))
print(f"E {E:.2f}  sole (flat z<0.05) {A[(ZC_ < 0.05) & (NZ < -0.99)].sum():.0f} mm2")
for lo, hi in [(0.05, 1), (1, 2), (2, 4), (4, 6), (6, 8), (8, 12), (12, 20)]:
    m = (NZ < 0) & (ZC_ >= lo) & (ZC_ < hi)
    if m.any(): print(f" z{lo}-{hi}: mean {np.average(ang[m], weights=A[m]):.0f} deg, >50deg area {A[m & (ang > 50)].sum():.0f} mm2")
