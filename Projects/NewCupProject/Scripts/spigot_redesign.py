"""Spigot restyle: thicker neck with a short flare + arch-shaped front plate (round top, straight
sides, flat bottom toward the spout, rounded edges) for a finger grip. Built onto
PrevSTL/spigot.stl with unions. Interface (plug, ridges, flange: STL z <= 3.5) and the spout
(cup pocket fits it) are untouched. Replaces object "Spigot" (placed like spigot_fit.py).

STL frame: spigot axis = +Z through (CX, CY), plug at z 0, flange face z 2.408, spout +X (= down).
Run: blender -b <file.blend> --python spigot_redesign.py   (saves in place)
"""
import bpy, bmesh, math, mathutils, os

STL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "PrevSTL", "spigot.stl")
CX, CY, ZF = 7.148, 7.147, 2.408
NECK_R = 5.45                     # was 4.85
FLARE_Z0, FLARE_R = 9.3, 6.3      # neck flares from FLARE_Z0 up into the back of the plate
PLATE_HW, PLATE_BOT, PLATE_RC = 7.0, 6.6, 2.0   # arch half-width (= top radius), flat bottom offset, bottom corner radius
PLATE_Z0, FACE_Z = 11.3, 13.6
BEV_FRONT, BEV_BACK = 0.7, 0.4
BTN_RECESS_R, BTN_RECESS_Z = 3.75, 13.4
SEG = 192
Y_SEAT, HOLE_Z = 5.45, 13.97      # placement on cup (spigot_fit.py)


def link(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    ob = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(ob)
    return ob


def boolean(target, tool, op):
    md = target.modifiers.new("b", 'BOOLEAN'); md.operation = op; md.solver = 'EXACT'; md.object = tool
    nm = bpy.data.meshes.new_from_object(target.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    old = target.data; target.modifiers.clear(); target.data = nm; bpy.data.meshes.remove(old)
    tm = tool.data; bpy.data.objects.remove(tool); bpy.data.meshes.remove(tm)


# --- neck + flare (revolved); z <= 3.5 stays inside the original flange
P = [(0.0, 3.4), (NECK_R, 3.4), (NECK_R, FLARE_Z0)]
for i in range(1, 13):
    t = i / 12
    P.append((NECK_R + (FLARE_R - NECK_R) * t ** 1.5, FLARE_Z0 + (PLATE_Z0 + 0.3 - FLARE_Z0) * t))
P.append((0.0, PLATE_Z0 + 0.3))
bm = bmesh.new(); rings = []
for r, z in P:
    if r < 1e-6: rings.append([bm.verts.new((CX, CY, z))])
    else: rings.append([bm.verts.new((CX + r * math.cos(2 * math.pi * k / SEG), CY + r * math.sin(2 * math.pi * k / SEG), z)) for k in range(SEG)])
for i in range(len(rings)):
    A, B = rings[i], rings[(i + 1) % len(rings)]
    if len(A) == 1 and len(B) == 1: continue
    for k in range(SEG):
        k1 = (k + 1) % SEG
        if len(A) == 1: bm.faces.new((A[0], B[k1], B[k]))
        elif len(B) == 1: bm.faces.new((A[k], A[k1], B[0]))
        else: bm.faces.new((A[k], A[k1], B[k1], B[k]))
neck = link("SpigotNeck", bm)

# --- arch plate: semicircle top (away from spout), straight sides, flat rounded-corner bottom
R, XB, RC = PLATE_HW, PLATE_BOT, PLATE_RC
O = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in range(90, 271, 5)]
O += [(XB - RC + RC * math.cos(math.radians(a)), -R + RC + RC * math.sin(math.radians(a))) for a in range(-90, 1, 10)]
O += [(XB - RC + RC * math.cos(math.radians(a)), R - RC + RC * math.sin(math.radians(a))) for a in range(0, 91, 10)]
bm = bmesh.new()
f = bm.faces.new([bm.verts.new((CX + x, CY + y, PLATE_Z0)) for x, y in O])
ext = bmesh.ops.extrude_face_region(bm, geom=[f])
for v in ext["geom"]:
    if isinstance(v, bmesh.types.BMVert): v.co.z = FACE_Z
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
back = [e for e in bm.edges if all(abs(v.co.z - PLATE_Z0) < 1e-6 for v in e.verts)]
bmesh.ops.bevel(bm, geom=back, offset=BEV_BACK, segments=3, profile=0.5, affect='EDGES')
front = [e for e in bm.edges if all(abs(v.co.z - FACE_Z) < 1e-6 for v in e.verts)]
bmesh.ops.bevel(bm, geom=front, offset=BEV_FRONT, segments=5, profile=0.5, affect='EDGES')
bmesh.ops.triangulate(bm, faces=bm.faces)
plate = link("SpigotPlate", bm)
bm = bmesh.new()
g = bmesh.ops.create_cone(bm, cap_ends=True, segments=96, radius1=BTN_RECESS_R, radius2=BTN_RECESS_R, depth=2.0)
bmesh.ops.translate(bm, verts=g["verts"], vec=(CX, CY, BTN_RECESS_Z + 1.0))
boolean(plate, link("BtnRecess", bm), 'DIFFERENCE')

for ob in list(bpy.data.objects):
    if ob.name.startswith("Spigot") and ob not in (neck, plate): bpy.data.objects.remove(ob)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.stl_import(filepath=os.path.normpath(STL))
sp = bpy.context.selected_objects[0]
boolean(sp, neck, 'UNION')
boolean(sp, plate, 'UNION')
sp.name = "Spigot"; sp.data.name = "Spigot"

# interface check: verts below the flange top must be identical to the original
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.stl_import(filepath=os.path.normpath(STL)); orig = bpy.context.selected_objects[0]
key = lambda c: (round(c.x, 4), round(c.y, 4), round(c.z, 4))
a = {key(v.co) for v in orig.data.vertices if v.co.z < 3.3}
b = {key(v.co) for v in sp.data.vertices if v.co.z < 3.3}
print(f"SPR interface verts orig {len(a)} new {len(b)} identical {a == b}")
om = orig.data; bpy.data.objects.remove(orig); bpy.data.meshes.remove(om)

bm = bmesh.new(); bm.from_mesh(sp.data)
print(f"SPR nonmanifold {sum(not e.is_manifold for e in bm.edges)} vol {bm.calc_volume():.0f} "
      f"dims {tuple(round(x, 2) for x in sp.dimensions)}")
bm.free()

# place on cup (same transform as spigot_fit.py)
Rw = mathutils.Matrix(((0, 1, 0), (0, 0, -1), (-1, 0, 0))).to_4x4()
sp.data.transform(mathutils.Matrix.Translation((0, Y_SEAT, HOLE_Z)) @ Rw @ mathutils.Matrix.Translation((-CX, -CY, -ZF)))
sp.data.update(); sp.matrix_world = mathutils.Matrix.Identity(4)

from mathutils.bvhtree import BVHTree
dg = bpy.context.evaluated_depsgraph_get()
cup = bpy.data.objects["New_Cup_NoFloats_Half"]
ov = BVHTree.FromObject(sp, dg).overlap(BVHTree.FromObject(cup, dg))
ys = sorted({round(sp.data.polygons[i].center.y, 1) for i, _ in ov})
print(f"SPR spigot/cup face overlaps {len(ov)} at spigot y {ys[:12]}")
bpy.ops.wm.save_mainfile()
print("SPR saved", bpy.data.filepath)
