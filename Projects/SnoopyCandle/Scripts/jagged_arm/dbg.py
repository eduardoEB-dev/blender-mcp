import bpy, sys, numpy as np
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
o = bpy.data.objects["_TMP_Head_V5_EarLSealed"]; bm = C.world_bm(o)
spec = sys.argv[sys.argv.index("--")+1]
P, prot = C.select_patch(bm, o, spec, 1)
V = {v for f in P for v in f.verts}; E = {e for f in P for e in f.edges}
print("EULER", len(V) - len(E) + len(P), "faces", len(P))
loops = C.boundary_loops(P)
arm = bpy.data.objects["V5_PlushArmL"]; ab = C.world_bm(arm)
from mathutils.bvhtree import BVHTree
t = BVHTree.FromBMesh(ab)
for L in loops:
    d = np.array([t.find_nearest(v.co)[3] for v in L]); co = np.array([list(v.co) for v in L])
    print("LOOP n %d crease %s dist-to-arm p5 %.2f p50 %.2f p95 %.2f  z %.1f..%.1f x %.1f..%.1f y %.1f..%.1f" % (len(L), C.loop_crease(L), *np.percentile(d, [5, 50, 95]), co[:, 2].min(), co[:, 2].max(), co[:, 0].min(), co[:, 0].max(), co[:, 1].min(), co[:, 1].max()))
pc = np.array([list(f.calc_center_median()) for f in prot])
print("PROT n %d z %.1f..%.1f x %.1f..%.1f y %.1f..%.1f" % (len(prot), pc[:, 2].min(), pc[:, 2].max(), pc[:, 0].min(), pc[:, 0].max(), pc[:, 1].min(), pc[:, 1].max()))
# seat-boundary: edges between prot and P
sb = {e for f in prot for e in f.edges if any(g in P for g in e.link_faces)}
print("seat-patch shared edges", len(sb), "seat comps", len(C.comps(prot)), [len(c) for c in C.comps(prot)][:6])
