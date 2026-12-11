import bpy, os
from mathutils import Matrix
OUT = r"G:\Blender\blender-mcp\Projects\NPMixUp\STL\Base"; os.makedirs(OUT, exist_ok=True)
for n in [o.name for o in bpy.data.objects if o.name.startswith("_fit")]: bpy.data.objects.remove(bpy.data.objects[n])
def exp(name, fn):
    o = bpy.data.objects[name]; tmp = o.copy(); tmp.data = o.data.copy(); bpy.context.scene.collection.objects.link(tmp)
    tmp.data.transform(o.matrix_world); tmp.matrix_world = Matrix.Identity(4)
    zmin = min(v.co.z for v in tmp.data.vertices); tmp.data.transform(Matrix.Translation((0, 0, -zmin)))
    bpy.ops.object.select_all(action="DESELECT"); tmp.select_set(True); bpy.context.view_layer.objects.active = tmp
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, fn), export_selected_objects=True, ascii_format=False)
    d = tmp.dimensions; print(fn, tuple(round(x, 1) for x in d)); bpy.data.objects.remove(tmp)
exp("NP_Base", "NPMixUp_Base.stl"); exp("NP_Body", "NPMixUp_Body_full.stl"); exp("NP_Pin", "NPMixUp_Pin_x2.stl")
bpy.ops.wm.save_mainfile(); print("saved")
