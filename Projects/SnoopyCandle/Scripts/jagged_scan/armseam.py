# READ-ONLY: torso faces vs distance to arm (signed: <0 inside arm), roughness per band, topology of near region
import bpy, bmesh, numpy as np, sys, math
from mathutils.bvhtree import BVHTree
H = bpy.data.objects["_TMP_Head_V5_EarLSealed"]; Aobj = bpy.data.objects[sys.argv[sys.argv.index("--")+1]]
ab = bmesh.new(); ab.from_mesh(Aobj.data); ab.transform(Aobj.matrix_world); ab.normal_update(); at = BVHTree.FromBMesh(ab)
amin = np.array([min(v.co[i] for v in ab.verts) for i in range(3)]) - 15; amax = np.array([max(v.co[i] for v in ab.verts) for i in range(3)]) + 15
bm = bmesh.new(); bm.from_mesh(H.data); bm.transform(H.matrix_world); bm.normal_update()
bm.faces.ensure_lookup_table()
sel = [f for f in bm.faces if np.all(np.array(f.calc_center_median()) > amin) and np.all(np.array(f.calc_center_median()) < amax)]
sd = {}
for f in sel:
    c = f.calc_center_median(); loc, n, i, d = at.find_nearest(c)
    sd[f] = d if (c - loc).dot(n) > 0 else -d
print("faces in arm box", len(sel))
bins = [(-99, -0.05), (-0.05, 0.05), (0.05, 1), (1, 2), (2, 3), (3, 5), (5, 8), (8, 12)]
for a, b in bins:
    F = [f for f in sel if a < sd[f] <= b]
    if not F: print("BAND %g..%g none" % (a, b)); continue
    E = {e for f in F for e in f.edges if len(e.link_faces) == 2}
    d = np.array([math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)) for e in E])
    L = np.array([e.calc_length() for e in E])
    print("BAND %5g..%-5g faces %6d edge p50 %.2f p95 %.2f dih p50 %.1f p95 %.1f" % (a, b, len(F), *np.percentile(L, [50, 95]), *np.percentile(d, [50, 95])))
# boundary/hole check: any open edges near arm?
op = [e for f in sel for e in f.edges if not e.is_manifold]
print("nonmanifold edges near arm", len(set(op)), "whole head nonmanifold", sum(1 for e in bm.edges if not e.is_manifold))
