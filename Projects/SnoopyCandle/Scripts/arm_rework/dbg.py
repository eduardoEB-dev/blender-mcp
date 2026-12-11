import bpy, sys, numpy as np
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
o = bpy.data.objects["V5_PlushArmL"]; bm = C.world_bm(o)
P, prot = C.select_patch(bm, o, "seal:_TMP_Head_V5_EarLSealed:3", 2)
loops = C.boundary_loops(P); allb = {v for L in loops for v in L}
inner = {v for f in P for v in f.verts} - allb
leak = [v for v in inner if any(f not in P for f in v.link_faces)]
print("patch", len(P), "loops", [len(L) for L in loops], "leak verts", len(leak))
for mode in ("plane", "circle"):
    bm2 = C.world_bm(o); P2, _ = C.select_patch(bm2, o, "seal:_TMP_Head_V5_EarLSealed:3", 2); L2 = C.boundary_loops(P2)
    try:
        pv, idx, uv, fn, sm = (C.plane_setup(P2, L2[0]) if mode == "plane" else C.circle_setup(L2[0]))
    except RuntimeError as e: print(mode, "ERR", e); continue
    nuv, n3 = C.remesh_points(fn, sm, L2, 0.5, 1.0)
    nv, nf = C.rebuild(bm2, P2, L2, pv, idx, uv, nuv, n3)
    bad = [e for e in bm2.edges if not e.is_manifold]
    print(mode, "skip", C.rebuild.stats, "nonmanifold", len(bad), "faces/edge", sorted({len(e.link_faces) for e in bad}),
          "on loop", sum(1 for e in bad if all(v in set(L2[0]) for v in e.verts)))
