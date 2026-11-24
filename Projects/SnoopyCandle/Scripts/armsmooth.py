# Arm fairing: per arm solve (W + T*K^2) x = W x0 (K = degree-normalised graph Laplacian, CG, numpy only) -> kills
# mid-wavelength lumps/dips (~5-12 mm) on the whole arm, keeps big shape. W = soft pin: WA on upper arm, WP on paw (z < ZP0)
# so toe creases survive. Rerun-safe: always starts from hidden <Arm>_presmooth copies.
# Globals: T (fair strength), WA, WP, ZP0, ZP1 (paw->arm ramp z), IT (CG iters)
import bpy, numpy as np
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
for name in ("ArmL", "ArmR"):
    ob = bpy.data.objects[name]; bk = bpy.data.objects.get(name + "_presmooth")
    if bk is None:
        bk = bpy.data.objects.new(name + "_presmooth", ob.data.copy()); bpy.context.scene.collection.objects.link(bk)
        bk.matrix_world = ob.matrix_world.copy(); bk.hide_set(True); bk.hide_render = True
    me = bk.data; n = len(me.vertices); x0 = np.empty(n * 3); me.vertices.foreach_get("co", x0); x0 = x0.reshape(-1, 3)
    ed = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
    deg = np.bincount(ed.ravel(), minlength=n).astype(float); dm = deg.mean(); a_, b_ = ed[:, 0], ed[:, 1]
    def K(v):  # (D - A) v / dm
        out = deg[:, None] * v
        for j in range(3): out[:, j] -= np.bincount(a_, v[b_, j], n) + np.bincount(b_, v[a_, j], n)
        return out / dm
    w = (WP + (WA - WP) * ss(ZP0, ZP1, x0[:, 2]))[:, None]
    A = lambda v: w * v + T * K(K(v))
    b = w * x0; x = x0.copy(); r = b - A(x); p = r.copy(); rr = (r * r).sum(0)
    for i in range(IT):
        Ap = A(p); al = rr / (p * Ap).sum(0); x += al * p; r -= al * Ap; rn = (r * r).sum(0)
        if np.sqrt(rn.max()) < 1e-6: break
        p = r + (rn / rr) * p; rr = rn
    d = np.linalg.norm(x - x0, axis=1)
    m = ob.data; m.vertices.foreach_set("co", x.ravel()); m.update()
    print(name, "iters", i + 1, "res", np.sqrt(rr.max()).round(6), "move max", d.max().round(3), "mean", d.mean().round(3), "p99", np.percentile(d, 99).round(3))
