# Remix step 6f: ridge on back side behind arm (user sel x -27..-20, y 11.8-13.4, z 66-87): old arm cutter left flat strip
# (y 6..12 at belly line) ending in corner at its back edge -> sticks out. Biharmonic re-fair of side-back patch (both sides),
# 2 outer rings fixed -> continuous convex curve arm -> back, corner pushed in. Arm (y < 7) and collar (z > 88) outside patch.
import bmesh
exec(open(r"G:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\patch4.py", encoding="utf-8").read().split("o = bpy.data")[0])  # fair()
Y0, Y1, Z0, Z1, XMIN = 7.0, 24.0, 60.0, 88.0, 12.0
o = bpy.data.objects["Remix"]
if o.mode != 'OBJECT':
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='OBJECT')
bm = bmesh.new(); bm.from_mesh(o.data)
for sx in (-1, 1):
    unk = [v for v in bm.verts if sx * v.co.x > XMIN and Y0 < v.co.y < Y1 and Z0 < v.co.z < Z1 and sx * v.normal.x > 0.2]
    print("side", sx, "verts", len(unk), "max move", round(fair(bm, unk), 2))
bm.normal_update(); bm.to_mesh(o.data); bm.free()
