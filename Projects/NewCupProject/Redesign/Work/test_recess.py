import sys, os
sys.path.insert(0, r"G:/Blender/blender-mcp/Projects/NewCupProject/Redesign/Scripts")
import bpy
import cup_v3_features as F
ob = F.recess()
xs = [v.co for v in ob.data.vertices]
print("TEST ok", len(xs), "minz", min(c.z for c in xs))
import bmesh
bm = bmesh.new(); bm.from_mesh(ob.data)
for e in bm.edges:
    if not e.is_manifold:
        print("NM", [tuple(round(c, 3) for c in v.co) for v in e.verts], len(e.link_faces))
