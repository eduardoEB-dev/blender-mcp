import bpy, sys, numpy as np
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
o = bpy.data.objects["_TMP_Head_V5_EarLSealed"]; bm = C.world_bm(o)
sd = C.signed_dist_faces(bm, bpy.data.objects["V5_PlushArmL"], 20)
F = [f for f, d in sd.items() if 0.3 < d < 20]
V = list({v for f in F for v in f.verts})
b = C.bump(V); thr = 0.08
Q = np.array([list(v.co) for v, x in zip(V, b) if x > thr]); bv = b[b > thr]
print("BUMP verts>%.2f: %d of %d (p95 %.4f)" % (thr, len(Q), len(V), np.percentile(b, 95)))
if len(Q):
    K = np.floor(Q / 5).astype(int); u, inv, cnt = np.unique(K, axis=0, return_inverse=True, return_counts=True)
    for t in np.argsort(-cnt)[:8]:
        m = inv.ravel() == t; print("  at (%.1f,%.1f,%.1f) n%d max %.3f" % (*Q[m].mean(0), cnt[t], bv[m].max()))
