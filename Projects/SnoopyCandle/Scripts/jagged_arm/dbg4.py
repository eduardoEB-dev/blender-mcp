import bpy, sys, numpy as np
sys.path.insert(0, r"G:\Blender\blender-mcp\Reusable\resurface")
import rs_core as C
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
o = bpy.data.objects["_TMP_Head_V5_EarLSealed"]; bm = C.world_bm(o)
P, prot = C.select_patch(bm, o, "near:V5_PlushArmL:0.05:4", 1)
loops = C.boundary_loops(P)
pv, idx, uv, rho, fn, sc = C.loft_setup(P, loops)
U0 = np.array([uv[idx[v]] for v in loops[0]]); U1 = np.array([uv[idx[v]] for v in loops[1]])
print("rho", rho, "loop0 r", np.hypot(*U0.T).min(), "loop1 r", np.hypot(*U1.T).max())
# monotonic angles?
a0 = np.unwrap(np.arctan2(U0[:,1],U0[:,0])); a1 = np.unwrap(np.arctan2(U1[:,1],U1[:,0]))
print("loop0 angle span", a0[-1]-a0[0], "monotonic", np.all(np.diff(a0)>0) or np.all(np.diff(a0)<0))
print("loop1 angle span", a1[-1]-a1[0], "monotonic", np.all(np.diff(a1)>0) or np.all(np.diff(a1)<0))
nuv, n3 = C.remesh_points(fn, sc, loops, 0.4, rho)
allb = [v for L in loops for v in L]; nb = len(allb)
co2 = [Vector(uv[idx[v]]) for v in allb] + [Vector(p) for p in nuv]
cons = []; off = 0
for L in loops: cons += [(off + i, off + (i + 1) % len(L)) for i in range(len(L))]; off += len(L)
vo, eo, fo, ovi, oei, ofi = delaunay_2d_cdt(co2, cons, [], 1, 1e-9, True)
print("cdt in", len(co2), "out v", len(vo), "extra verts", sum(1 for k in range(len(vo)) if not [i for i in ovi[k] if i < len(co2)]))
allbset = set(range(nb))
tri_b = [f for f in fo if all(min([i for i in ovi[k] if i < len(co2)] or [10**9]) < nb for k in f)]
print("faces all-boundary", len(tri_b))
# existing edges between boundary verts that are not loop edges (chords) -> would duplicate outside faces
