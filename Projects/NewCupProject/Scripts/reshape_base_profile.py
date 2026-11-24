"""Straighten lower cup wall: replace slow taper (bottom ~38mm) with vertical wall
that blends into a 45deg-start curve near the bed (print friendly, no foot ring).

Run: blender -b <file.blend> --python reshape_base_profile.py
Saves in place (Blender keeps previous as .blend1).
"""
import bpy, math, mathutils

OBJ = "New_Cup_NoFloats_Half"
CY = 41.91          # cup axis at (0, CY)
R_IN = 33.8         # inner wall radius (~33.78-33.79); nothing at/inside this moves
R_OUT = 41.9        # target vertical outer radius
H = 6.0             # blend height; inset at bed = H/3, starts at 45deg
R_RECESS = 35.81    # spigot recess floor radius
Z_MAX = 42.0        # only touch verts below this
FRONT_A0, FRONT_A1 = 20.0, 30.0  # deg from front (-Y): spigot sector blend

o = bpy.data.objects[OBJ]
if o.mode != 'OBJECT':  # file saved in edit mode would overwrite mesh edits
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='OBJECT')
m = o.data


def r_new(z):
    return R_OUT - (H / 3) * (1 - z / H) ** 3 if z < H else R_OUT


# sample original outer profile along -X (mesh half lives in x<=0)
step = 0.1
zs = [i * step for i in range(int(Z_MAX / step) + 2)]
prof = []
for z in zs:
    zz = max(z, 0.001)
    p = mathutils.Vector((0, CY, zz))
    ok, loc, n, i = o.ray_cast(p + mathutils.Vector((-200, 0, 0)), mathutils.Vector((1, 0, 0)))
    prof.append(abs(loc.x) if ok else R_OUT)


def r_old(z):
    t = min(max(z / step, 0), len(prof) - 1.001)
    i = int(t); f = t - i
    return prof[i] * (1 - f) + prof[i + 1] * f


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0), 1)
    return t * t * (3 - 2 * t)


moved = 0
for v in m.vertices:
    z = v.co.z
    if z >= Z_MAX:
        continue
    dx, dy = v.co.x, v.co.y - CY
    r = math.hypot(dx, dy)
    if r < 1e-6:
        continue
    ro = r_old(z)
    delta = r_new(z) - ro
    if delta <= 1e-4:
        continue
    ang = abs(math.degrees(math.atan2(dx, -dy)))  # 0 = front (spigot)
    s = smooth(FRONT_A0, FRONT_A1, ang)            # 0 in spigot sector, 1 elsewhere
    r_ref = R_RECESS * (1 - s) + ro * s
    w = min(max((r - R_IN) / (r_ref - R_IN), 0), 1)
    if w <= 0:
        continue
    k = (r + delta * w) / r
    v.co.x = dx * k
    v.co.y = CY + dy * k
    moved += 1

m.update()
print(f"RESHAPE moved {moved} verts; r_old(0)={r_old(0):.2f} r_old(6)={r_old(6):.2f} r_old(20)={r_old(20):.2f}")
bpy.ops.wm.save_mainfile()
print("RESHAPE saved", bpy.data.filepath)
