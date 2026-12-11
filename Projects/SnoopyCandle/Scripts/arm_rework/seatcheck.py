import bpy, sys, numpy as np
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
h = bpy.data.objects["_TMP_Head_V5_EarLSealed"]; bm = C.world_bm(h)
for arm in ("V5_PlushArmL", "V5_PlushArmR"):
    sd = C.signed_dist_faces(bm, bpy.data.objects[arm], 25)
    d = np.array(list(sd.values()))
    print("SEAT %s body faces by distance to NEW arm: <0 %d | 0-3 %d | 3-8 %d | 8-12 %d | 12-25 %d" % (arm, (d < 0).sum(), ((d >= 0) & (d < 3)).sum(), ((d >= 3) & (d < 8)).sum(), ((d >= 8) & (d < 12)).sum(), ((d >= 12) & (d < 25)).sum()))
