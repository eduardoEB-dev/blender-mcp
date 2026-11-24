import bpy, math
from bl_ext.blender_org.print3d_toolbox import report
ob = bpy.data.objects["Cup_v3"]
tb = bpy.context.scene.print3d_toolbox
print("THR", tb.threshold_zero)
for o in bpy.context.scene.objects: o.select_set(o == ob)
bpy.context.view_layer.objects.active = ob
bpy.ops.mesh.print3d_check_degenerate()
for it in report.get():
    if it.indices and it.select_mode == "FACE":
        for i in it.indices:
            f = ob.data.polygons[i]; c = f.center
            el = sorted((ob.data.vertices[f.vertices[(k+1)%3]].co - ob.data.vertices[f.vertices[k]].co).length for k in range(3))
            print("ZF", round(math.degrees(math.atan2(c.x, -c.y)),2), round(c.z,3), round(math.hypot(c.x,c.y),3), "area", f.area, "edges", [round(x,5) for x in el])
