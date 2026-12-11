"""Step A: copy Trophy2 -> NP_Split; flatten plaque protrusions, cut name-plate pocket (face is vertical in source),
then rotate -8.39 deg about X so underside is flat, drop to z=0. Originals untouched."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
SRC = "MixUpTrophy2 - Ind"
CX, CZ = 148.8, 23.1           # pocket center (world, source frame)
FACE_Y = -31.4                 # base front face
PW, PH, PCH, PD = 96.3, 18.9, 4.0, 1.2   # pocket (plate 96 x 18.6 + 0.15/side), depth
FW, FH = 99.0, 19.4            # flatten old frame down to face
TILT = -math.degrees(math.atan(0.1475))
for n in ("NP_Split",):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
src = bpy.data.objects[SRC]
o = src.copy(); o.data = src.data.copy(); o.name = "NP_Split"; o.data.name = "NP_Split"
bpy.context.scene.collection.objects.link(o)
o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)

def octo_cutter(name, w, h, c, y0, y1):
    x, z = w / 2, h / 2
    pts = [(-x + c, -z), (x - c, -z), (x, -z + c), (x, z - c), (x - c, z), (-x + c, z), (-x, z - c), (-x, -z + c)]
    bm = bmesh.new()
    f = [bm.verts.new((CX + px, y0, CZ + pz)) for px, pz in pts]
    b = [bm.verts.new((CX + px, y1, CZ + pz)) for px, pz in pts]
    bm.faces.new(f); bm.faces.new(list(reversed(b)))
    for i in range(8):
        j = (i + 1) % 8; bm.faces.new((f[j], f[i], b[i], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def diff(target, cutter):
    m = target.modifiers.new("b", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = cutter; m.solver = "MANIFOLD"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter)

diff(o, octo_cutter("flat", FW, FH, PCH + 0.5, -45, FACE_Y))
diff(o, octo_cutter("pocket", PW, PH, PCH, -45, FACE_Y + PD))
o.data.transform(Matrix.Rotation(math.radians(TILT), 4, "X"))
zmin = min(v.co.z for v in o.data.vertices)
o.data.transform(Matrix.Translation((0, 0, -zmin)))
o.data.update()
# base top heights
from mathutils.bvhtree import BVHTree
bvh = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
ys = [v.co.y for v in o.data.vertices]; print("y range", round(min(ys), 1), round(max(ys), 1), "tilt", round(TILT, 2))
for y in range(-36, 0, 2):
    row = []
    for x in [92, 100, 120, 149, 180, 200, 206]:
        h = bvh.ray_cast(Vector((x, y, 300)), Vector((0, 0, -1)))
        row.append(f"{h[0].z:5.1f}" if h[0] else "  -  ")
    print(f"top y{y}: " + " ".join(row))
print("faces", len(o.data.polygons))
