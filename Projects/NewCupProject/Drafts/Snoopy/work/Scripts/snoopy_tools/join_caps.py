import bpy, bmesh
D = r"G:/Blender/blender-mcp/Projects/NewCupProject/GrinchCup"
for lid in ("Merry Grinchmas", "Mean One"):
    bpy.ops.wm.open_mainfile(filepath=f"{D}/Grinch Cap {lid}.blend")
    obs = [o for o in bpy.data.objects if o.type == 'MESH']
    cap = bpy.data.objects["Cap"]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = cap
    bpy.ops.object.join(); cap.name = cap.data.name = f"Grinch Cap {lid}"
    bm = bmesh.new(); bm.from_mesh(cap.data)
    zs = [v.co.z for v in cap.data.vertices]
    print(lid, "objects", [o.name for o in bpy.data.objects], "tris", len(cap.data.polygons), "z", min(zs), max(zs),
          "nonmanifold", sum(not e.is_manifold for e in bm.edges), "materials", [m.name if m else None for m in cap.data.materials])
    bpy.ops.wm.stl_export(filepath=f"{D}/Grinch Cap {lid}.stl", export_selected_objects=True)
    bpy.ops.wm.save_mainfile()
