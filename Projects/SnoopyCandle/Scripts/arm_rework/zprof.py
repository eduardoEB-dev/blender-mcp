import bpy, numpy as np
o = bpy.data.objects["_TMP_Head_V5_EarLSealed"]; me = o.data
C = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("center", C); C = C.reshape(-1, 3)
for z in range(150, 200, 4):
    m = (C[:, 2] > z) & (C[:, 2] < z + 4)
    if m.any(): print("Z %d-%d n %6d x %.0f..%.0f y %.0f..%.0f" % (z, z + 4, m.sum(), C[m, 0].min(), C[m, 0].max(), C[m, 1].min(), C[m, 1].max()))
