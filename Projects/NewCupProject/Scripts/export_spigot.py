import bpy, bmesh, mathutils, sys
D = sys.argv[-1]
src = bpy.data.objects["Spigot"]
Rw = mathutils.Matrix(((0, 1, 0), (0, 0, -1), (-1, 0, 0))).to_4x4()
T = mathutils.Matrix.Translation((0, 5.45, 13.97)) @ Rw @ mathutils.Matrix.Translation((-7.148, -7.147, -2.408))
me = src.data.copy(); me.transform(src.matrix_world); me.transform(T.inverted())   # back to print frame (base down)
vs = [v.co for v in me.vertices]
mn = [min(v[i] for v in vs) for i in range(3)]
me.transform(mathutils.Matrix.Translation((0, 0, -mn[2])))
ob = bpy.data.objects.new("exp_spigot", me); bpy.context.scene.collection.objects.link(ob)
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.wm.stl_export(filepath=f"{D}/spigot.stl", export_selected_objects=True, ascii_format=False)
bpy.data.objects.remove(ob)
bpy.ops.wm.stl_import(filepath=f"{D}/spigot.stl"); o = bpy.context.selected_objects[0]
bm = bmesh.new(); bm.from_mesh(o.data)
print(f"EXP spigot.stl faces {len(o.data.polygons)} dims {tuple(round(x, 2) for x in o.dimensions)} "
      f"zmin {min(v.co.z for v in o.data.vertices):.3f} nonmanifold {sum(not e.is_manifold for e in bm.edges)} vol {bm.calc_volume():.0f}")
