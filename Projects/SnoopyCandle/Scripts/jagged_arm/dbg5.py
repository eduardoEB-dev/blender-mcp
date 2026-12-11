import bpy, sys, numpy as np
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
o = bpy.data.objects["_TMP_Head_V5_EarLSealed"]; bm = C.world_bm(o)
P, prot = C.select_patch(bm, o, "near:V5_PlushArmL:0.05:4", 1)
loops = C.boundary_loops(P)
pv, idx, uv, rho, fn, sc = C.loft_setup(P, loops)
nuv, n3 = C.remesh_points(fn, sc, loops, 0.4, rho)
nv, nf = C.rebuild(bm, P, loops, pv, idx, uv, nuv, n3)
print("skip degenerate/exists", C.rebuild.stats)
bad = [e for e in bm.edges if not e.is_manifold]
allb = {v for L in loops for v in L}; nvs = set(nv)
k = {"both loop": 0, "one new": 0, "new-new": 0, "other": 0}
for e in bad:
    a, b = e.verts
    if a in allb and b in allb: k["both loop"] += 1
    elif a in nvs and b in nvs: k["new-new"] += 1
    elif a in nvs or b in nvs: k["one new"] += 1
    else: k["other"] += 1
print("nonmanifold", len(bad), k, "faces per bad edge", sorted({len(e.link_faces) for e in bad}))
li = {v: (0 if v in set(loops[0]) else 1) for v in allb}
print("bad by loop", np.bincount([li[e.verts[0]] for e in bad if e.verts[0] in allb], minlength=2))
