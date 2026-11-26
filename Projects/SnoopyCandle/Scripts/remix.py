# Remix (user decision 2026-10-31): Snoopy1.stl imported, scaled so head+ears ≈ bowl Ø135, centered on neck axis,
# head cut flat just above the eyes, bowl/paw/dowel/jar moved onto the flat top. Our own Head/Ears kept hidden.
import bmesh
from mathutils import Matrix

REMIX_S = 8.7                       # head+ears 15.5 -> ~135 (= bowl bottom Ø)
NECK_C = (-7.75, -12.8)             # Snoopy1 neck center (orig units) -> x 0 / y 0
CUT_Z = 190.0                       # flat top, just above eyes (eye tops ~186)

for _o in [o_ for o_ in bpy.data.objects if o_.name.startswith(("Remix", "Snoopy1", "ArmR", "ArmCut", "Sphere", "Cylinder", "Cube"))]:
    bpy.data.objects.remove(_o, do_unlink=True)   # also leftovers of failed runs
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.stl_import(filepath=r"G:\Blender\blender-mcp\Projects\SnoopyCandle\ExampleSTL\Snoopy1.stl")
o = bpy.context.selected_objects[0]; o.name = "Remix"; o.data.name = "Remix"
o.data.transform(Matrix.Scale(REMIX_S, 4) @ Matrix.Translation((NECK_C[0], NECK_C[1], 0)))
link(o, "Parts", "white")

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, CUT_Z + 100))
cut = bpy.context.active_object; cut.scale = (400, 400, 200)
m = o.modifiers.new("b", 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = cut; m.solver = 'EXACT'
bpy.context.view_layer.objects.active = o
bpy.ops.object.modifier_apply(modifier=m.name)
bpy.data.objects.remove(cut, do_unlink=True)

top = [v.co for v in o.data.vertices if abs(v.co.z - CUT_Z) < 0.01]
cx = (min(p.x for p in top) + max(p.x for p in top)) / 2
cy = (min(p.y for p in top) + max(p.y for p in top)) / 2
print("flat top x", round(min(p.x for p in top), 1), round(max(p.x for p in top), 1),
      "y", round(min(p.y for p in top), 1), round(max(p.y for p in top), 1), "center", round(cx, 1), round(cy, 1))

# bowl group onto flat top center (absolute: bowl.py / head.py / layout.py placed them relative to (0, BOWL_Y, BOWL_Z))
orig = {"Bowl": BOWL_Z, "Paw": BOWL_Z, "Dowel": BOWL_Z, "L_Jar": OVERALL_H - POCKET_DEPTH + JAR_H / 2}
for n, z in orig.items():
    ob = bpy.data.objects.get(n)
    if ob:
        ob.location = (cx, cy, z - BOWL_Z + CUT_Z)

show = {"Remix", "Bowl", "Paw", "L_Jar"}
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        h = ob.name not in show; ob.hide_set(h); ob.hide_render = h

bm = bmesh.new(); bm.from_mesh(o.data)
P = [v.co for v in o.data.vertices]
print("Remix bbox", [round(min(p[i] for p in P), 1) for i in range(3)], [round(max(p[i] for p in P), 1) for i in range(3)],
      "faces", len(bm.faces), "non-manifold", sum(1 for e in bm.edges if not e.is_manifold), "overall", round(CUT_Z + BOWL_H, 1))
bm.free()
