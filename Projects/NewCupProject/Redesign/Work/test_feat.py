import sys
sys.path.insert(0, r"D:/Blender/blender-mcp/Projects/NewCupProject/Redesign/Scripts")
import bpy, bmesh
import cup_v3_features as F, cup_v3_body as B, grip_build
f = F.Field(r"D:/Blender/blender-mcp/Projects/NewCupProject/Redesign/Work/recess.npz")
for ob in (F.socket(f), grip_build.build_cutter(r"D:/Blender/blender-mcp/Projects/NewCupProject/Redesign/Work/recess.npz", "_r"), B.detent("_d", 45)):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    print("TEST", ob.name, len(bm.verts), "nm", sum(1 for e in bm.edges if not e.is_manifold), "dims", [round(x, 2) for x in ob.dimensions])
print("TEST info", F.info(f)["socket"])
