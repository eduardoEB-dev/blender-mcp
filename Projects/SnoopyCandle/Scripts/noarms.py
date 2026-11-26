# Remix step 10: arms removed, body round all round (user: reset arms, recover body roundness; arms re-added later where user
# marks). User's front line (where round front ends, x -19..-12, y -28..-16, z 54.6-85.5) = front edge of rebuilt side.
# Unknown region per side (mirrored): side band (front line angle -> y < BACK_Y, z SIDE_Z0..top-0.5) ∪ arm/mitten footprint
# (arm25 arm + pad, z 36-80) -> ONE biharmonic fair (2 outer rings fixed) = smooth, tangent-continuous, round side.
# Then voxel remesh (any folds from collapsed arm layers), collar pockets re-cut.
import bmesh, math, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
exec(open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\patch4.py", encoding="utf-8").read().split("o = bpy.data")[0])  # fair(), _cg
_cg0 = _cg
def _cg(H, b, x0): return _cg0(H, b, x0, iters=80000, tol=1e-6)
MAIN = r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Blender\SnoopyCandle.blend"
assert os.path.normcase(bpy.data.filepath) == os.path.normcase(MAIN)
LINE = [(-19.41, -28.21, 54.62), (-18.73, -27.95, 57.4), (-18.68, -27.11, 59.8), (-17.90, -26.73, 61.8), (-17.41, -26.12, 63.79),
        (-17.41, -25.33, 65.39), (-17.10, -24.73, 67.0), (-16.59, -24.27, 68.60), (-15.89, -23.93, 70.2), (-15.50, -23.13, 72.2),
        (-15.11, -22.74, 73.4), (-14.70, -22.33, 74.6), (-14.31, -21.11, 77.0), (-14.21, -19.44, 79.43), (-13.37, -18.89, 80.91),
        (-12.55, -18.47, 82.09), (-11.93, -17.93, 83.17), (-11.81, -17.39, 83.84), (-11.79, -15.78, 85.51)]
SIDE_Z0, BACK_Y, SIDE_XMIN = 52.0, 14.0, 8.0
Z_BOT = 87.4
BELLY = [(38, 36.0), (50, 33.0), (62, 28.0), (74, 24.0), (86, 20.0), (95, 18.0)]
ARM_R = [(86, 9.0), (72, 10.0), (60, 11.0), (50, 11.5)]
ARM_OUT, ARM_Y, FLAT, SINK = 1.0, -5.0, 0.85, 0.25
TAPER_Z0, TAPER_Z1 = 66.0, 78.0
FOOT_PAD, THUMB_R, THUMB_Z = 3.0, 4.2, 49.0
POCKET, POCKET_D, POCKET_X = 6.0, 3.0, 9.0
bz_, bx_ = np.array([b[0] for b in BELLY]), np.array([b[1] for b in BELLY])
az_, ar_ = np.array([a[0] for a in ARM_R[::-1]]), np.array([a[1] for a in ARM_R[::-1]])
s01 = lambda t: (lambda c: c * c * (3 - 2 * c))(np.clip(t, 0, 1))

o = bpy.data.objects["Remix"]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=MAIN.replace(".blend", "_prenoarms.blend"), copy=True)
bm = bmesh.new(); bm.from_mesh(o.data); bvh = BVHTree.FromBMesh(bm)

# body center line yc(z) from front/back hits at x 0
def yc_at(z):
    f = bvh.ray_cast(Vector((0, -200, z)), Vector((0, 1, 0)))[0]; b = bvh.ray_cast(Vector((0, 200, z)), Vector((0, -1, 0)))[0]
    return (f.y + b.y) / 2
zl = np.arange(SIDE_Z0 - 2, Z_BOT + 0.1, 1.0); ycl = np.array([yc_at(min(z, Z_BOT - 0.2)) for z in zl])
L = np.array(LINE)
phi_line = np.arctan2(L[:, 1] - np.interp(L[:, 2], zl, ycl), -L[:, 0])          # -X side angle (front negative)

def arm_cx(z, r):
    D = SINK * 2 * FLAT * r; bury = FLAT * r + 1.0 - D
    return np.interp(z, bz_, bx_) + ARM_OUT - D - bury * s01((z - TAPER_Z0) / (TAPER_Z1 - TAPER_Z0))

unk = set(); counts = []
for sx in (-1, 1):
    side = []; foot = []
    for v in bm.verts:
        x, y, z = v.co; ax = sx * x
        if ax < SIDE_XMIN or z > Z_BOT - 0.5 or z < 35: continue
        if z >= SIDE_Z0 and y < BACK_Y:
            phi = math.atan2(y - float(np.interp(z, zl, ycl)), ax)
            if phi > float(np.interp(z, L[:, 2], phi_line)): side.append(v); continue
        if z < 80:
            r = float(np.interp(z, az_, ar_)); zb, rb = ARM_R[-1]
            r_eff = r if z >= zb else rb * math.sqrt(max(0.0, 1 - ((zb - z) / rb) ** 2))
            cx = float(arm_cx(max(z, zb), r)) if z >= zb else float(arm_cx(zb, rb))
            dcol = math.hypot((ax - cx) / FLAT, y - ARM_Y)
            dth = math.sqrt((ax - cx) ** 2 + (y - (ARM_Y + rb * 0.9)) ** 2 + (z - THUMB_Z) ** 2)
            if dcol < r_eff + FOOT_PAD or dth < THUMB_R + FOOT_PAD: foot.append(v)
    counts.append((len(side), len(foot))); unk |= set(side) | set(foot)
print("unknowns side/foot per side", counts, "total", len(unk))
mv = fair(bm, list(unk))
print("fair max move", round(mv, 2))
bm.normal_update(); bm.to_mesh(o.data); bm.free()

m = o.modifiers.new("rm", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.4
bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
def boolean(target, cutter):
    mm = target.modifiers.new("b", 'BOOLEAN'); mm.operation = 'DIFFERENCE'; mm.object = cutter; mm.solver = 'MANIFOLD'
    bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier=mm.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
for sx in (-1, 1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * POCKET_X, 0, Z_BOT - POCKET_D / 2 + 0.5))
    c = bpy.context.active_object; c.scale = (POCKET, POCKET, POCKET_D + 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); boolean(o, c)
b = bmesh.new(); b.from_mesh(o.data)
print("final faces", len(b.faces), "nm", sum(1 for e in b.edges if not e.is_manifold), "vol", round(b.calc_volume(signed=True))); b.free()
