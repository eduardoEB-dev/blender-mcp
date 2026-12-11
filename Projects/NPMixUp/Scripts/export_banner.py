"""Export banner parts face-up (back plane on bed) + body (with banner recess) to STL/Banner, STL/Base."""
import bpy, math, os
from mathutils import Matrix
OUT = r"G:\Blender\blender-mcp\Projects\NPMixUp\STL\Banner"; os.makedirs(OUT, exist_ok=True)
src = bpy.data.objects["MixUpTrophy2 - Ind"]
R = Matrix.Rotation(math.radians(-math.degrees(math.atan(0.1475))), 4, "X")
zmin = 11.504215   # fixed: source frame = Trophy2 at old placement (~149.25, -10.21, 7.155); src object was moved 2026-12-09, do not read its matrix
T = Matrix.Translation((0, 0, -zmin)) @ R
F = Matrix.Rotation(math.radians(-90), 4, "X") @ T.inverted()   # source frame, back (+y) -> down
parts = ["NP_Banner_Red", "NP_Banner_Cream", "NP_Banner_Yellow"]
zs = []
for n in parts:
    me = bpy.data.objects[n].data.copy(); me.transform(F); zs.append(min(v.co.z for v in me.vertices)); bpy.data.meshes.remove(me)
z0 = min(zs); cx = 149.0
for n in parts:
    o = bpy.data.objects[n]; tmp = o.copy(); tmp.data = o.data.copy(); bpy.context.scene.collection.objects.link(tmp)
    tmp.data.transform(Matrix.Translation((-cx, 0, -z0)) @ F); tmp.matrix_world = Matrix.Identity(4)
    bpy.ops.object.select_all(action="DESELECT"); tmp.select_set(True); bpy.context.view_layer.objects.active = tmp
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT, n.replace("NP_", "NPMixUp_") + ".stl"), export_selected_objects=True, ascii_format=False)
    print(n, tuple(round(d, 1) for d in tmp.dimensions), "zmin", round(min(v.co.z for v in tmp.data.vertices), 3)); bpy.data.objects.remove(tmp)
# body
o = bpy.data.objects["NP_Body"]; tmp = o.copy(); tmp.data = o.data.copy(); bpy.context.scene.collection.objects.link(tmp)
zb = min(v.co.z for v in tmp.data.vertices); tmp.data.transform(Matrix.Translation((0, 0, -zb)))
bpy.ops.object.select_all(action="DESELECT"); tmp.select_set(True); bpy.context.view_layer.objects.active = tmp
p = r"G:\Blender\blender-mcp\Projects\NPMixUp\STL\Base\NPMixUp_Body_noBanner.stl"
bpy.ops.wm.stl_export(filepath=p, export_selected_objects=True, ascii_format=False); print("body", tuple(round(d, 1) for d in tmp.dimensions))
bpy.data.objects.remove(tmp); bpy.ops.wm.save_mainfile(); print("saved")
