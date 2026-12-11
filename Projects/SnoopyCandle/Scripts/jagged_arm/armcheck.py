import bpy, bmesh, numpy as np, math, sys
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
from mathutils.bvhtree import BVHTree
a = bpy.data.objects["V5_PlushArmL"]; ab = C.world_bm(a)
print("ARM faces", len(ab.faces), "nonmanifold", sum(1 for e in ab.edges if not e.is_manifold), "euler", len(ab.verts) - len(ab.edges) + len(ab.faces), "vol", round(ab.calc_volume(signed=True), 1))
print("ARM selfhits", C.self_hits(ab, list(ab.faces)))
h = bpy.data.objects["_TMP_Head_V5_EarLSealed"]; hb = C.world_bm(h); t = BVHTree.FromBMesh(hb)
# arm faces inside body (signed distance to body < 0) = part that goes into the body
ins = []; outs = []
for f in ab.faces:
    c = f.calc_center_median(); loc, n, i, d = t.find_nearest(c)
    (ins if (c - loc).dot(n) < 0 else outs).append((f, d))
print("ARM faces inside body", len(ins), "depth max %.2f p50 %.2f" % (max(d for f, d in ins), np.median([d for f, d in ins])) if ins else "")
def dstats(F):
    E = {e for f in F for e in f.edges if len(e.link_faces) == 2}
    d = np.array([C.dihedral(e) for e in E]); L = np.array([e.calc_length() for e in E])
    return "edges %d len p50 %.2f dih p50 %.1f p95 %.1f max %.1f" % (len(E), np.median(L), *np.percentile(d, [50, 95]), d.max())
print("ARM inside-part", dstats([f for f, d in ins]))
print("ARM outside-part", dstats([f for f, d in outs]))
