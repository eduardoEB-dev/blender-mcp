# Split each snake into head + tail halves for printing (2026-10-29: full snake on 2 mm tail tip -> spaghetti).
# Level cut at a crossing where that snake is behind the other (+y = back): seam hidden from the front.
# Head half prints as is (cut face on bed); tail half flipped 180° about X (cut face on bed, tail up).
# Alignment: 2 Ø1.75 filament pins (10 long), holes Ø2.0 x 6 along the body direction, ±2.2 from spine.
# Originals Snake_Left/Right kept (hidden) as source; run after snakes.py.
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
exec(open(os.path.join(r"D:\Blender\blender-mcp\Projects\Staff\Scripts", "staff_lib.py")).read())

c = coll("Staff")
CUT = {"Left": 134.0, "Right": 78.0}       # cut height above tail tip (crossings; snake at +y there)
PIN_D, PIN_DEPTH, PIN_OFF = 2.0, 6.0, 2.2

def world_bm(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); return bm

for side, zr in CUT.items():
    src = bpy.data.objects[f"Snake_{side}"]
    V = np.array([src.matrix_world @ v.co for v in src.data.vertices])
    zc = V[:, 2].min() + zr
    def cen(z): s = V[np.abs(V[:, 2] - z) < 0.15]; return np.array([*s[:, :2].mean(0), z])
    p0 = cen(zc); T = cen(zc + 2) - cen(zc - 2); T /= np.linalg.norm(T)          # spine point + direction at cut
    u = np.cross(T, [0, 0, 1.0]); u /= np.linalg.norm(u)                           # pin offset: across the body, horizontal
    pins = bmesh.new()
    rot = Vector((0, 0, 1)).rotation_difference(Vector(T)).to_matrix().to_4x4()
    for k in (1, -1):
        bmesh.ops.create_cone(pins, cap_ends=True, segments=32, radius1=PIN_D / 2, radius2=PIN_D / 2, depth=2 * PIN_DEPTH,
                              matrix=Matrix.Translation(Vector(p0 + k * PIN_OFF * u)) @ rot)
    print(side, "cut z", round(zc, 2), "spine", p0.round(2), "tilt", round(math.degrees(math.acos(T[2])), 1))
    for half, keep_up in (("Head", True), ("Tail", False)):
        bm = world_bm(src)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, zc), plane_no=(0, 0, 1),
                               clear_inner=keep_up, clear_outer=not keep_up)
        bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=[e for e in bm.edges if e.is_boundary])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = link(f"Snake_{side}_{half}", bm, c)
        pc = pins.copy(); t = link("_pins", pc, c); boolean(o, t); wipe("_pins")
        print(check(o))
    pins.free()
    src.hide_set(True); src.hide_render = True
