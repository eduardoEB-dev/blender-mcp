import bpy, sys, numpy as np
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
o = bpy.data.objects["_TMP_Head_V5_EarLSealed"]; bm = C.world_bm(o)
print("HEAD euler", len(bm.verts) - len(bm.edges) + len(bm.faces))
for spec in sys.argv[sys.argv.index("--")+1:]:
    for g in (0, 1, 2):
        try:
            P, prot = C.select_patch(bm, o, spec, g)
            V = {v for f in P for v in f.verts}; E = {e for f in P for e in f.edges}
            try: nl = len(C.boundary_loops(P))
            except RuntimeError as e: nl = str(e)[:40]
            print("SPEC %-28s grow %d faces %6d euler %3d loops %s" % (spec, g, len(P), len(V) - len(E) + len(P), nl))
        except RuntimeError as e: print("SPEC", spec, g, "ERR", e)
