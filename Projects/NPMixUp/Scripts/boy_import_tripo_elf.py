"""Tripo Boy glb -> collection 'Tripo_ElfBoy', object 'Tripo_ElfBoy_Src' (mm, upright, front -y, feet z=0), left of the trophies. Run via bx.py."""
import bpy, math
from mathutils import Matrix
X0 = -340.0
assert "Tripo_ElfBoy_Src" not in bpy.data.objects, "already imported"
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath="G:/Blender/blender-mcp/Projects/NPMixUp/TripoExports/Boy/elf boy character 3d model.glb", merge_vertices=True)
new = [o for o in bpy.data.objects if o not in before]; o = next(o for o in new if o.type == "MESH")
col = bpy.data.collections.get("Tripo_ElfBoy")
if col is None: col = bpy.data.collections.new("Tripo_ElfBoy"); bpy.context.scene.collection.children.link(col)
for c in list(o.users_collection): c.objects.unlink(o)
col.objects.link(o)
mw = o.matrix_world.copy(); o.parent = None
o.data.transform(mw); o.data.transform(Matrix.Scale(150.0 / max(v.co.z for v in o.data.vertices), 4))  # GLB is 1000 mm high -> 150 like the girl
o.matrix_world = Matrix.Translation((X0, 0, 0))
o.name = o.data.name = "Tripo_ElfBoy_Src"; bpy.context.view_layer.update()
for e in new:
    if e != o: print("extra removed", e.name); bpy.data.objects.remove(e)
print(o.name, [round(v, 1) for v in o.dimensions], len(o.data.polygons), len(o.data.vertices), o.data.materials[:], [tuple(round(x, 1) for x in o.matrix_world @ __import__("mathutils").Vector(c)) for c in (o.bound_box[0], o.bound_box[6])])
