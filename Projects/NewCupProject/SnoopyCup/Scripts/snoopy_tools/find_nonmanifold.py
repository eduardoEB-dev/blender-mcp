import bpy, bmesh
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in (r"d:/Blender/blender-mcp/Projects/NewCupProject/NewSTL/cap.stl", r"d:/Blender/blender-mcp/Projects/NewCupProject/GrinchCup/Grinch Cap Merry Grinchmas - Cap.stl"):
    bpy.ops.wm.stl_import(filepath=f); o=bpy.context.selected_objects[0]
    bm=bmesh.new(); bm.from_mesh(o.data); bad=[e for e in bm.edges if not e.is_manifold]
    print(f.split('/')[-1], "nonmanifold", len(bad), "boundary", sum(e.is_boundary for e in bad), "wire", sum(e.is_wire for e in bad))
    for e in bad[:12]: print("   ", [tuple(round(c,2) for c in v.co) for v in e.verts], "faces", len(e.link_faces))
