# Runs INSIDE Blender, headless or through the live BlenderMCP socket. Driven by reduce_verts.py. See Project.md.
# Params: RV_PARAMS global (socket) or a JSON path after "--" (headless).
# Live rule: never sys.exit here. The addon only catches Exception, so SystemExit would quit the user's Blender.
import bpy, json, os, sys, time
import numpy as np
from mathutils.bvhtree import BVHTree

SAMPLES = 50000


def emit(*a):
    print("RV", *a)


def coords(me):
    a = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def tri_index(me):
    me.calc_loop_triangles()
    a = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", a)
    return a.reshape(-1, 3)


def world_matrix(o):
    """From basis + parents: a saved matrix_world is stale on objects that were never evaluated (hidden backups)."""
    m = o.matrix_basis.copy()
    if o.parent:
        m = world_matrix(o.parent) @ o.matrix_parent_inverse @ m
    return m


def to_world(matrix, V):
    M = np.array(matrix)
    return V @ M[:3, :3].T + M[:3, 3]


def open_edges(me):
    """(open, non-manifold) edge counts."""
    e = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("edge_index", e)
    c = np.bincount(e, minlength=len(me.edges))
    return int((c == 1).sum()), int((c > 2).sum())


STL_REC = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])


def write_stl(path, V, F):
    t = V[F]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    l = np.linalg.norm(n, axis=1, keepdims=True)
    l[l == 0] = 1
    r = np.zeros(len(F), STL_REC)
    r["n"] = n / l
    r["v"] = t
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(b"reduce_verts".ljust(80, b"\0"))
        np.array([len(F)], "<u4").tofile(f)
        r.tofile(f)
    if os.path.getsize(tmp) != 84 + 50 * len(F):
        raise ValueError("short STL write: " + tmp)
    os.replace(tmp, path)


def same_shape(V, F, stl):
    """STL holds this exact mesh, not just the same tri count: same proportions and same tri center of mass."""
    v = np.fromfile(stl, STL_REC, offset=84)["v"].reshape(-1, 3).astype(float)
    def sig(p):
        lo, hi = p.min(0), p.max(0)
        return (hi - lo) / (hi - lo).max(), (p.mean(0) - lo) / (hi - lo).max()
    a, b = sig(V[F.ravel()]), sig(v)
    return bool(np.abs(a[0] - b[0]).max() < 1e-3 and np.abs(a[1] - b[1]).max() < 1e-4)


def find_source(V, F, stls):
    for path, n in stls:
        if n == len(F) and same_shape(V, F, path):
            return path
    return None


def decimate(me, ratio):
    """Temp object in the scene collection, so hidden or excluded targets still evaluate. Returns a new mesh."""
    t = bpy.data.objects.new("_rv_tmp", me)
    bpy.context.scene.collection.objects.link(t)
    try:
        m = t.modifiers.new("rv", "DECIMATE")
        m.decimate_type = "COLLAPSE"
        m.ratio = ratio
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        return bpy.data.meshes.new_from_object(t.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    finally:
        bpy.data.objects.remove(t)


def deviation(Wold, Wnew, Fnew):
    """World-unit distance from old verts to the new surface: mean, p99, max of a random sample."""
    bvh = BVHTree.FromPolygons(Wnew.tolist(), Fnew.tolist(), all_triangles=True)
    pick = np.random.default_rng(0).choice(len(Wold), min(SAMPLES, len(Wold)), replace=False)
    d = np.array([bvh.find_nearest(p)[3] for p in Wold[pick].tolist()])
    return round(float(d.mean()), 4), round(float(np.percentile(d, 99)), 4), round(float(d.max()), 4)


def choose_ratio(n, P):
    return P["target_tris"] / n if P.get("target_tris") else P.get("ratio", 0.1)


def reduce_mesh(me, matrix, P, label):
    """Returns (result dict, new mesh or None). The caller swaps the mesh in."""
    V, F = coords(me), tri_index(me)
    res = {"object": label, "verts_before": len(V), "tris_before": len(F), "open_before": open_edges(me)}
    r = choose_ratio(len(F), P)
    res["ratio"] = round(r, 5)
    if not 0 < r < 1:
        res["skipped"] = "already at or under target"
        return res, None
    t0 = time.time()
    new = decimate(me, r)
    if not 0 < len(new.polygons) < len(F):
        bpy.data.meshes.remove(new)
        raise ValueError("decimate had no effect on " + label)
    Fn = tri_index(new)
    Wo, Wn = to_world(matrix, V), to_world(matrix, coords(new))
    size = lambda w: (w.max(0) - w.min(0)).round(3).tolist()
    res.update(verts_after=len(new.vertices), tris_after=len(Fn), open_after=open_edges(new),
               dev_mean_p99_max=deviation(Wo, Wn, Fn), size_before=size(Wo), size_after=size(Wn),
               secs=round(time.time() - t0, 1))
    return res, new


def protect(o, V, F, P):
    """Full res must exist outside the .blend before it's reduced."""
    src = find_source(V, F, P.get("stls", []))
    if src:
        return "source", src
    base = os.path.join(P["fullres_dir"], bpy.path.clean_name(o.name) + "_fullres")
    path, i = base + ".stl", 2
    while os.path.exists(path):
        path, i = f"{base}_{i}.stl", i + 1
    write_stl(path, to_world(world_matrix(o), V), F)
    return "exported", path


def run_reduce(P):
    if not P.get("objects"):
        names = [o.name for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)]
        if len(names) != 1:
            raise ValueError(f"{len(names)} meshes in file: name the objects to reduce")
        P["objects"] = names
    targets = []
    for n in P["objects"]:
        o = bpy.data.objects.get(n)
        if o is None or o.type != "MESH":
            raise ValueError("no mesh object named " + n)
        if o.data.shape_keys:
            raise ValueError(n + " has shape keys: decimating would drop them")
        if o.library or o.data.library:
            raise ValueError(n + " is linked from another file")
        targets.append(o)
    if len({o.data.name for o in targets}) != len(targets):
        raise ValueError("two of the named objects share one mesh: name only one of them")
    if any(o.mode != "OBJECT" for o in targets):
        bpy.ops.object.mode_set(mode="OBJECT")
        emit("left", "Edit/other mode on", [o.name for o in targets])
    for o in targets:
        if o.mode != "OBJECT":
            raise ValueError(o.name + " still in " + o.mode)
    out = []
    for o in targets:
        me = o.data
        sharing = [u.name for u in bpy.data.objects if u.data == me and u != o]
        if not 0 < choose_ratio(len(tri_index(me)), P) < 1:
            res, _ = reduce_mesh(me, world_matrix(o), P, o.name)
            out.append(res)
            continue
        kind, path = protect(o, coords(me), tri_index(me), P)
        res, new = reduce_mesh(me, world_matrix(o), P, o.name)
        res.update(fullres=kind, fullres_path=path, sharing=sharing)
        name = me.name
        me.user_remap(new)
        bpy.data.meshes.remove(me)
        new.name = name
        if o.data != new or len(o.data.vertices) != res["verts_after"]:
            raise ValueError("mesh swap failed on " + o.name)
        out.append(res)
    if P.get("save_as"):
        bpy.ops.wm.save_as_mainfile(filepath=P["save_as"])
    elif P.get("save", True):
        bpy.ops.wm.save_mainfile()
    emit("RESULT", json.dumps(out))


def run_stl(P):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    bpy.ops.wm.stl_import(filepath=P["src"])
    o = bpy.context.active_object or bpy.data.objects[0]
    res, new = reduce_mesh(o.data, world_matrix(o), P, os.path.basename(P["src"]))
    if new:
        write_stl(P["out"], to_world(world_matrix(o), coords(new)), tri_index(new))
        res.update(fullres="source", fullres_path=P["src"])
    emit("RESULT", json.dumps([res]))


def run_analyze(P):
    rows = []
    for o in bpy.data.objects:
        if o.type != "MESH" or not len(o.data.polygons):
            continue
        m = o.data
        rows.append(dict(name=o.name, verts=len(m.vertices), faces=len(m.polygons),
                         tris=sum(p.loop_total - 2 for p in m.polygons), hidden=o.hide_get() or o.hide_viewport,
                         mode=o.mode, users=m.users, mods=[x.type for x in o.modifiers],
                         shape_keys=bool(m.shape_keys), collections=[c.name for c in o.users_collection]))
    for r in rows:
        if r["name"] in P.get("objects", []):
            o = bpy.data.objects[r["name"]]
            r["source"] = find_source(coords(o.data), tri_index(o.data), P.get("stls", []))
    emit("RESULT", json.dumps(dict(meshes=rows, dirty=bpy.data.is_dirty, file=bpy.data.filepath)))


def run_counts(P):
    emit("RESULT", json.dumps({n: [len(bpy.data.objects[n].data.vertices), len(bpy.data.objects[n].data.polygons)]
                               for n in P["objects"]}))


def main():
    P = globals().get("RV_PARAMS")
    if P is None:
        with open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8") as f:
            P = json.load(f)
    dict(analyze=run_analyze, reduce=run_reduce, stl=run_stl, counts=run_counts)[P["task"]](P)


main()
