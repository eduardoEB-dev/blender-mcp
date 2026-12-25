# READ-ONLY: per visible V5 mesh, dihedral stats + clusters of rough faces (world coords)
import bpy, numpy as np
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != 'MESH' or not o.visible_get() or o.name.startswith("ChubbyBeagle_FULL"): continue
    me = o.data; nf = len(me.polygons)
    if nf < 2000: continue
    N = np.empty(nf * 3); me.polygons.foreach_get("normal", N); N = N.reshape(-1, 3)
    C = np.empty(nf * 3); me.polygons.foreach_get("center", C); C = C.reshape(-1, 3)
    M = np.array(o.matrix_world); C = C @ M[:3, :3].T + M[:3, 3]
    nl = len(me.loops); le = np.empty(nl, int); me.loops.foreach_get("edge_index", le)
    lt = np.empty(nf, int); me.polygons.foreach_get("loop_total", lt)
    lf = np.repeat(np.arange(nf), lt)
    o_ = np.argsort(le, kind="stable"); le_s = le[o_]; lf_s = lf[o_]
    same = le_s[1:] == le_s[:-1]
    f1 = lf_s[:-1][same]; f2 = lf_s[1:][same]
    d = np.degrees(np.arccos(np.clip((N[f1] * N[f2]).sum(1), -1, 1)))
    ev = np.empty(len(me.edges) * 2, int); me.edges.foreach_get("vertices", ev); ev = ev.reshape(-1, 2)
    V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    el = np.linalg.norm(V[ev[:, 0]] - V[ev[:, 1]], axis=1)
    print("OBJ %-32s f %7d edge p50 %.2f p95 %.2f | dih p50 %.1f p95 %.1f p99 %.1f n>30 %d" % (o.name, nf, *np.percentile(el, [50, 95]), *np.percentile(d, [50, 95, 99]), (d > 30).sum()))
    # rough faces: incident to edge dihedral > 20; cluster on 6 mm grid
    rough = np.zeros(nf, int); np.add.at(rough, f1[d > 20], 1); np.add.at(rough, f2[d > 20], 1)
    idx = np.where(rough > 0)[0]
    if len(idx) == 0: continue
    keys = np.floor(C[idx] / 6).astype(int)
    u, inv, cnt = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
    top = np.argsort(-cnt)[:4]
    for t in top:
        print("   CLUSTER n %4d at %s" % (cnt[t], tuple(np.round(C[idx][inv.ravel() == t].mean(0), 1))))
