"""Rework front spigot hole for an easier fit, then place spigot.stl as a separate object.

Hole (revolved cutter around hole axis, axis along +Y at x=0, z=HOLE_Z):
  - flat spot-face seat (dia SEAT_D) at y=Y_SEAT so the flat flange sits flush
    (old face was tilted ~1.8mm across the flange)
  - bore HOLE_D (was 12.70) with CHAMFER x 45deg lead-in, through to Y_BORE_END
Spigot (PrevSTL/spigot.stl, unchanged): plug is local z 0..flange; local +Z -> world -Y
(so plug points +Y into cup, body/cap out front),
spout (local +X) -> world -Z (down). Flange face seated on Y_SEAT.

Run: blender -b <file.blend> --python spigot_fit.py   (saves in place)
"""
import bpy, bmesh, math, mathutils, os

OBJ = "New_Cup_NoFloats_Half"
SPIGOT_STL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "PrevSTL", "spigot.stl")
HOLE_Z = 13.97
HOLE_D = 13.0
CHAMFER = 0.3
SEAT_D = 15.2         # spigot flange is 14.3
Y_SEAT = 5.45         # flat seat plane (deepest point of old face around flange ~5.42)
Y_BORE_END = 8.0      # stop before inner wall (y 8.13 at x=0)
SEGMENTS = 128

o = bpy.data.objects[OBJ]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='OBJECT')

# --- hole cutter: profile (r, y), revolved around axis (0, y, HOLE_Z)
rh, rs = HOLE_D / 2, SEAT_D / 2
prof = [(0, -3.0), (rs, -3.0), (rs, Y_SEAT), (rh + CHAMFER, Y_SEAT), (rh, Y_SEAT + CHAMFER),
        (rh, Y_BORE_END), (0, Y_BORE_END)]
bm = bmesh.new()
axis_top = bm.verts.new((0, -3.0, HOLE_Z)); axis_bot = bm.verts.new((0, Y_BORE_END, HOLE_Z))
ring = []
for k in range(SEGMENTS):
    a = 2 * math.pi * k / SEGMENTS
    ring.append([bm.verts.new((r * math.cos(a), y, HOLE_Z + r * math.sin(a))) for r, y in prof[1:-1]])
m = len(prof) - 2
for k in range(SEGMENTS):
    A, B = ring[k], ring[(k + 1) % SEGMENTS]
    for i in range(m - 1):
        bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    bm.faces.new((axis_top, A[0], B[0]))
    bm.faces.new((axis_bot, B[-1], A[-1]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
cme = bpy.data.meshes.new("HoleCutter"); bm.to_mesh(cme); bm.free()
cutter = bpy.data.objects.new("HoleCutter", cme); bpy.context.scene.collection.objects.link(cutter)

mod = o.modifiers.new("Hole", 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = cutter
me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
old = o.data; o.modifiers.clear(); o.data = me; me.name = old.name; bpy.data.meshes.remove(old)
bpy.data.objects.remove(cutter); bpy.data.meshes.remove(cme)

# --- spigot
for ob in list(bpy.data.objects):
    if ob.name.startswith("Spigot"): bpy.data.objects.remove(ob)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.stl_import(filepath=os.path.normpath(SPIGOT_STL))
sp = bpy.context.selected_objects[0]; sp.name = "Spigot"; sp.data.name = "Spigot"
vs = [v.co for v in sp.data.vertices]
base = [c for c in vs if c.z < 0.3]
cx = (min(c.x for c in base) + max(c.x for c in base)) / 2
cy = (min(c.y for c in base) + max(c.y for c in base)) / 2
flange = [c.z for c in vs if 6.95 < math.hypot(c.x - cx, c.y - cy) < 7.2 and c.z < 5]
zf = min(flange)                     # flange face toward plug
spout = [c for c in vs if math.hypot(c.x - cx, c.y - cy) > 7.3]
sdir = mathutils.Vector((sum(c.x - cx for c in spout), sum(c.y - cy for c in spout), 0)).normalized()
print(f"SPIG axis ({cx:.3f},{cy:.3f}) flange face z={zf:.3f} spout dir {tuple(round(x,2) for x in sdir)}")
# local frame: z' = local +Z -> world +Y ; spout dir -> world -Z
zl = mathutils.Vector((0, 0, 1)); xl = sdir; yl = zl.cross(xl)
Rl = mathutils.Matrix((xl, yl, zl)).transposed()               # local basis columns
Rw = mathutils.Matrix(((0, 1, 0), (0, 0, -1), (-1, 0, 0)))     # columns: x->-Z, y->+X, z->-Y (plug points into cup)
R = Rw @ Rl.transposed()
T = mathutils.Matrix.Translation((0, Y_SEAT, HOLE_Z)) @ R.to_4x4() @ mathutils.Matrix.Translation((-cx, -cy, -zf))
sp.data.transform(T); sp.data.update()
sp.matrix_world = mathutils.Matrix.Identity(4)

# --- spout clearance: base reshape pushed recess floor out ~2.5mm, spout now hits it.
# pocket = convex hull of spout (parts outside flange radius, in front of seat), grown by
# SPOUT_GAP and swept forward so it opens to the front (no undercut).
SPOUT_GAP = 0.4
sv = [v.co.copy() for v in sp.data.vertices
      if v.co.y < Y_SEAT and math.hypot(v.co.x, v.co.z - HOLE_Z) > SEAT_D / 2 - 0.5]
ctr = sum(sv, mathutils.Vector()) / len(sv)
grown = [ctr + (c - ctr) * 1.0 + (c - ctr).normalized() * SPOUT_GAP for c in sv]
bm = bmesh.new()
for c in grown:
    bm.verts.new(c); bm.verts.new(c + mathutils.Vector((0, -8, 0)))
bmesh.ops.convex_hull(bm, input=bm.verts)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
pme = bpy.data.meshes.new("SpoutPocket"); bm.to_mesh(pme); bm.free()
pocket = bpy.data.objects.new("SpoutPocket", pme); bpy.context.scene.collection.objects.link(pocket)
mod = o.modifiers.new("Pocket", 'BOOLEAN'); mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = pocket
me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
old = o.data; o.modifiers.clear(); o.data = me; me.name = old.name; bpy.data.meshes.remove(old)
bpy.data.objects.remove(pocket); bpy.data.meshes.remove(pme)

# --- checks
from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
t_cup = BVHTree.FromObject(o, dg); t_sp = BVHTree.FromObject(sp, dg)
ov = t_cup.overlap(t_sp)
bm = bmesh.new(); bm.from_mesh(o.data)
print(f"SPIG cup verts {len(o.data.vertices)} nonmanifold {sum(1 for e in bm.edges if not e.is_manifold)}; "
      f"spigot bbox z {min(v.co.z for v in sp.data.vertices):.2f}..{max(v.co.z for v in sp.data.vertices):.2f} "
      f"y {min(v.co.y for v in sp.data.vertices):.2f}..{max(v.co.y for v in sp.data.vertices):.2f}; "
      f"cup/spigot face overlaps {len(ov)}")
bm.free()
bpy.ops.wm.save_mainfile()
print("SPIG saved", bpy.data.filepath)
