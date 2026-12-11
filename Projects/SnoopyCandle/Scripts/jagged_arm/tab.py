import bpy, sys, numpy as np
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
h = bpy.data.objects["_TMP_Head_V5_EarLSealed"]; bm = C.world_bm(h)
sd = C.signed_dist_faces(bm, bpy.data.objects["V5_PlushArmL"], 8)
for a, b in [(-99, -3), (-3, -0.5), (-0.5, -0.05), (0.05, 0.5), (0.5, 3)]:
    F = [f for f, d in sd.items() if a < d <= b]
    if not F: continue
    Q = np.array([list(f.calc_center_median()) for f in F]); K = np.floor(Q / 8).astype(int)
    u, inv, cnt = np.unique(K, axis=0, return_inverse=True, return_counts=True)
    top = np.argsort(-cnt)[:3]
    print("D %g..%g faces %d top: %s" % (a, b, len(F), "; ".join("(%.0f,%.0f,%.0f) n%d" % (*Q[inv.ravel() == t].mean(0), cnt[t]) for t in top)))
