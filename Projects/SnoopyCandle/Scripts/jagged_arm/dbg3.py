import bpy, sys, numpy as np
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
o = bpy.data.objects["_TMP_Head_V5_EarLSealed"]; bm = C.world_bm(o)
P, prot = C.select_patch(bm, o, "near:V5_PlushArmL:0.05:4", 1)
loops = C.boundary_loops(P); allb = {v for L in loops for v in L}
inner = {v for f in P for v in f.verts} - allb
leak = [v for v in inner if any(f not in P for f in v.link_faces)]
print("inner verts", len(inner), "leak verts (faces outside P)", len(leak), "outside faces touching", len({f for v in leak for f in v.link_faces if f not in P}))
bv = [v for v in bm.verts if not v.is_manifold]
print("nonmanifold verts in head", len(bv), "in patch", len([v for v in bv if v in inner or v in allb]))
