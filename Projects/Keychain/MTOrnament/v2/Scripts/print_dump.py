"""Dump print objects (world mm) -> Work/print_<Obj>.npz (V, T, M, names). Full res; then flat_reduce.py (system python). Blend not changed.
Run: python -I hl.py <blend> print_dump.py <Obj1,Obj2>"""
import bpy, sys, os, math, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; W = r"G:\Blender\blender-mcp\Projects\Keychain\MTOrnament\v2\Work"
for n in a[1].split(","):
    o = bpy.data.objects[n]
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles()
    V = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3).astype(float)
    Mw = np.array(o.matrix_world); V = V @ Mw[:3, :3].T + Mw[:3, 3]
    k = len(me.loop_triangles); T = np.empty(k * 3, "i4"); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3)
    mi = np.empty(k, "i4"); me.loop_triangles.foreach_get("material_index", mi)
    nm = [m.name if m else "" for m in me.materials]
    e.to_mesh_clear()
    E = np.sort(T[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2), 1); _, c = np.unique(E[:, 0].astype("i8") * len(V) + E[:, 1], return_counts=True)
    np.savez(os.path.join(W, f"print_{n}.npz"), V=V, T=T, M=mi, names=np.array(nm))
    print(f"@@ {n}: {len(o.data.polygons)} -> {k} tris, nonmanifold edges {int((c != 2).sum())}, size {np.round(V.max(0) - V.min(0), 2)}, "
          + ", ".join(f"{nm[i]} {int((mi == i).sum())}" for i in range(len(nm))))
