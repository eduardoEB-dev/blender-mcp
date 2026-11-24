# Runs INSIDE Blender, headless or through the live BlenderMCP socket. Driven by smooth_surface.py. See Project.md.
# Params: SS_PARAMS global (socket) or a JSON path after "--" (headless).
# Live rule: never sys.exit here. The addon only catches Exception, so SystemExit would quit the user's Blender.
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


def emit(*a):
    print("SS", *a)


def world_matrix(o):
    m = o.matrix_basis.copy()
    if o.parent:
        m = world_matrix(o.parent) @ o.matrix_parent_inverse @ m
    return m


def to_np(M):
    return np.array([list(r) for r in M])


def mesh_arrays(me, M=None):
    V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    me.calc_loop_triangles()
    F = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("vertices", F)
    if M is not None:
        A = to_np(M); V = V @ A[:3, :3].T + A[:3, 3]
    return V, F.reshape(-1, 3)


def stats(me):
    bm = bmesh.new(); bm.from_mesh(me)
    bad = sum(1 for e in bm.edges if not e.is_manifold)
    flip = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous)
    vol = bm.calc_volume(signed=True)
    seen, isl = set(), 0
    bm.verts.ensure_lookup_table()
    for v in bm.verts:
        if v.index in seen: continue
        isl += 1; st = [v]; seen.add(v.index)
        while st:
            x = st.pop()
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
    bm.free()
    return dict(verts=len(me.vertices), tris=sum(len(p.vertices) - 2 for p in me.polygons),
                bad_edges=bad, flipped_edges=flip, islands=isl, volume=round(vol, 2))


def temp_obj(name, V, F):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(), [], np.asarray(F).tolist()); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def drop(o):
    me = o.data; bpy.data.objects.remove(o)
    if me.users == 0: bpy.data.meshes.remove(me)


def apply_mod(o, m):
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=m.name)


def leave_edit():
    if bpy.context.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")


def find_keys(P, name):
    if P.get("keys") == "none": return []
    if P.get("keys") and P["keys"] != "auto":
        return [bpy.data.objects[k] for k in P["keys"]]
    return [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("GlueKey_" + name)]


def key_box(k):
    """World-space box of an 8-vert key: centre, axes (rows), full lengths. Axes = the 3 edges at one corner
    (PCA fails here: a near-cube has no preferred axes, extents came out ~7 mm for a 5.7 mm key)."""
    V, _ = mesh_arrays(k.data, world_matrix(k))
    if len(V) != 8: raise ValueError("key %s is not an 8-vert box" % k.name)
    d = np.linalg.norm(V - V[0], axis=1); e = V[np.argsort(d)[1:4]] - V[0]
    size = np.linalg.norm(e, axis=1); U = e / size[:, None]
    U[1] -= U[0] * (U[1] @ U[0]); U[1] /= np.linalg.norm(U[1]); U[2] = np.cross(U[0], U[1])
    return V.mean(0), U, size


def box_mesh(c, U, size):
    s = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    V = [c + (np.array(t) * size / 2) @ U for t in s]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]
    return V, F


def overlap(o_world_V, against):
    """Signed distances (mm) of part verts lying within 2 mm of `against`; negative = inside it."""
    bm = bmesh.new(); bm.from_mesh(against.data); bm.transform(world_matrix(against))
    t = BVHTree.FromBMesh(bm); d = []
    dirs = [Vector((0.31, 0.52, 0.79)).normalized(), Vector((-0.6, 0.2, -0.77)).normalized(), Vector((0.1, -0.9, 0.4)).normalized()]

    def inside(p):  # ray parity, 2 of 3 rays (nearest-normal sign gave 300+ false "inside" at seams)
        votes = 0
        for dv in dirs:
            n, q = 0, p.copy()
            while n < 200:
                hit = t.ray_cast(q + dv * 1e-4, dv)
                if hit[0] is None: break
                n += 1; q = hit[0]
            votes += n % 2
        return votes >= 2
    for p in o_world_V:
        p = Vector(p); r = t.find_nearest(p, 2.0)
        if r[0] is not None:
            d.append(-r[3] if r[3] > 0.05 and inside(p) else r[3])
    bm.free()
    d = np.array(d) if d else np.zeros(0)
    return dict(near=int(len(d)), inside=int((d < -0.05).sum()), deepest=round(float(d.min()), 3) if len(d) else 0)


# pinch-edge fix copied from SnoopyDrDoom/Scripts/knight_orig_unpinch.py: splits verts per fan, no shape change.
# Weld by distance makes pinches worse, never use it.
def edge_map(F):
    E = {}
    for i, f in enumerate(F):
        for j in range(3):
            a, b = f[j], f[(j + 1) % 3]; E.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    return E


def fix(V, F, first=0):
    E = edge_map(F); par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x

    def join(f, g, a, b):
        for v in (a, b):
            r1, r2 = find((f, v)), find((g, v))
            if r1 != r2:
                par[r1] = r2
    n4 = 0
    for (a, b), L in E.items():
        if len(L) == 2:
            join(L[0][0], L[1][0], a, b)
        else:
            assert len(L) % 2 == 0, ('odd link', len(L)); n4 += 1
            p, q = Vector(V[a]), Vector(V[b]); ax = (q - p).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); ang = []
            for fi, dirn in L:
                third = [x for x in F[fi] if x != a and x != b][0]; d = Vector(V[third]) - p; ang.append((math.atan2(d.dot(w), d.dot(u)), fi, dirn))
            ang.sort(); m = len(ang)
            for off in (first, 1 - first):
                pairs = [(ang[(off + 2 * k) % m], ang[(off + 2 * k + 1) % m]) for k in range(m // 2)]
                if all(x[2] != y[2] for x, y in pairs):
                    break
            else:
                raise ValueError(('no pairing', a, b))
            for x, y in pairs:
                join(x[1], y[1], a, b)
    ids = {}; Vn = []; Fn = []
    for i, f in enumerate(F):
        q = []
        for v in f:
            r = find((i, v))
            if r not in ids:
                ids[r] = len(Vn); Vn.append(V[v])
            q.append(ids[r])
        Fn.append(q)
    return Vn, Fn, n4


def unpinch(o):
    V, F = mesh_arrays(o.data)
    for first in (0, 1):
        try:
            Vn, Fn, n4 = fix(V.tolist(), F.tolist(), first); break
        except (ValueError, AssertionError) as e:
            err = e
    else:
        emit("FLAG unpinch failed:", err); return
    if n4:
        me = bpy.data.meshes.new("_up"); me.from_pydata(Vn, [], Fn); me.update()
        old = o.data; o.data = me; bpy.data.meshes.remove(old)
        emit("unpinched %d pinch edges" % n4)


def op_analyze(P):
    o = bpy.data.objects.get(P["object"])
    if o is None or o.type != "MESH":
        names = sorted((len(x.data.vertices), x.name) for x in bpy.data.objects if x.type == "MESH")[::-1][:25]
        emit("RESULT", json.dumps(dict(error="no mesh named %r" % P["object"], meshes=[n for _, n in names])))
        return
    M = world_matrix(o); V, F = mesh_arrays(o.data, M)
    dims = (V.max(0) - V.min(0)).round(2).tolist()
    keys = find_keys(P, o.name)
    r = dict(file=bpy.data.filepath, mode=bpy.context.mode, obj_mode=o.mode, hidden=o.hide_get(),
             dims_mm=dims, scale=[round(s, 4) for s in o.scale], modifiers=[m.type for m in o.modifiers],
             users=o.data.users, keys=[k.name for k in keys],
             preview_exists=bool(bpy.data.objects.get(o.name + "_Smooth")),
             unsaved=bpy.data.is_dirty, **stats(o.data))
    E = np.linalg.norm(V[F[:, 0]] - V[F[:, 1]], axis=1)
    r["edge_mm_median"] = round(float(np.median(E)), 4)
    r["auto_voxel"] = round(max(dims) / 150, 3)
    if P.get("fit"):
        r["fit_" + P["fit"]] = overlap(V, bpy.data.objects[P["fit"]])
    emit("RESULT", json.dumps(r))


def op_smooth(P):
    leave_edit()
    o = bpy.data.objects[P["object"]]
    M = world_matrix(o); V, F = mesh_arrays(o.data, M)
    src = stats(o.data)
    if src["bad_edges"]: emit("FLAG source has %d non-manifold edges: remesh will close them" % src["bad_edges"])
    dims = V.max(0) - V.min(0)
    vox = P.get("voxel") or round(float(max(dims)) / 150, 3)
    T = float(P.get("strength", 30))
    tmp = temp_obj("_ss_tmp", V, F)
    vol_src = stats(tmp.data)["volume"]
    m = tmp.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = vox; apply_mod(tmp, m)
    bm = bmesh.new(); bm.from_mesh(tmp.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(tmp.data); bm.free()
    me = tmp.data; n = len(me.vertices)
    X0 = np.empty(n * 3); me.vertices.foreach_get("co", X0); X0 = X0.reshape(-1, 3)
    ev = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", ev); ev = ev.reshape(-1, 2)
    deg = np.bincount(ev.ravel(), minlength=n).astype(float)

    def L(X):
        acc = np.zeros_like(X); np.add.at(acc, ev[:, 0], X[ev[:, 1]]); np.add.at(acc, ev[:, 1], X[ev[:, 0]])
        return deg[:, None] * X - acc
    # pin: verts touching the neighbour stay put, so the seam edge can't pull back off the neighbour's seam
    # (DoomSnoopy ear: unpinned, the front edge retreated 0.3-1.0 mm and showed the head's cut strip)
    fixed = np.zeros(n, bool); dpin = np.full(n, 99.0); hn = np.zeros((n, 3))
    if P.get("pin") and P.get("fit"):
        fo = bpy.data.objects[P["fit"]]; bmf = bmesh.new(); bmf.from_mesh(fo.data); bmf.transform(world_matrix(fo))
        tf = BVHTree.FromBMesh(bmf)
        for i, q in enumerate(X0):
            h = tf.find_nearest(Vector(q), 5.0)
            if h[0] is not None: dpin[i] = h[3]; hn[i] = h[1]
        bmf.free(); fixed = dpin < float(P.get("pin_dist", 0.4))
        emit("pinned %d of %d verts within %.2f mm of %s" % (fixed.sum(), n, float(P.get("pin_dist", 0.4)), fo.name))
    free = ~fixed
    # implicit smoothing: solve (I + T L) X = X0 by CG on free verts, pinned = Dirichlet (stable at any strength, unlike Taubin)
    Xc = np.where(fixed[:, None], X0, 0.0)
    b = X0 - T * L(Xc); b[fixed] = 0

    def A(Y):
        Y = np.where(free[:, None], Y, 0.0); out = Y + T * L(Y); out[fixed] = 0; return out
    X = np.where(free[:, None], X0, 0.0); r = b - A(X); p = r.copy(); rs = (r * r).sum(0); k = 0
    for k in range(8000):
        Ap = A(p); al = rs / ((p * Ap).sum(0) + 1e-30); X += al * p; r -= al * Ap; rn = (r * r).sum(0)
        if np.sqrt(rn.max()) < 1e-6: break
        p = r + (rn / rs) * p; rs = rn
    # pinned verts sink into the neighbour (along its normal) so the fit-cut lands exactly on its surface.
    # Tried: snap onto it -> crossed faces, Exact pocket cut returned empty; leave as is -> coplanar, cut did nothing.
    # Sinking folds the mesh a little, so a 2nd voxel remesh (below) cleans it before any boolean.
    X = np.where(fixed[:, None], X0 - hn * float(P.get("pin_sink", 0.3)), X)
    me.vertices.foreach_set("co", X.ravel()); me.update()
    # pocket cutters from keys (half of each key sits in the part)
    keys = find_keys(P, o.name); cut = []
    cl, dl = float(P.get("clear", 0.3)), float(P.get("depth_clear", 0.2))
    for kobj in keys:
        c, U, size = key_box(kobj)
        grow = np.full(3, cl); grow[np.argmax(size)] = dl
        cut.append((c, U, size + grow))
    vol_target = vol_src + sum(np.prod(s) / 2 for _, _, s in cut)
    bm = bmesh.new(); bm.from_mesh(me); v0 = bm.calc_volume(signed=True); bm.normal_update()
    N = np.array([v.normal for v in bm.verts]); bm.free()
    me.calc_loop_triangles(); area = sum(t.area for t in me.loop_triangles)
    wpin = np.clip((dpin - float(P.get("pin_dist", 0.4))) / 1.5, 0, 1)
    off = (vol_target - v0) / max((area * wpin.mean()), 1e-9)
    X = X + N * off * wpin[:, None]; me.vertices.foreach_set("co", X.ravel()); me.update()
    if fixed.any():
        m = tmp.modifiers.new("r2", "REMESH"); m.mode = "VOXEL"; m.voxel_size = vox; apply_mod(tmp, m)
        bm = bmesh.new(); bm.from_mesh(tmp.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(tmp.data); bm.free()
        me = tmp.data
    emit("  after smooth: vol %.1f bad %d" % (stats(tmp.data)["volume"], stats(tmp.data)["bad_edges"]))
    emit("voxel %.3f mm, strength %g, CG iters %d, volume shrink %.1f -> inflate %.3f mm" % (vox, T, k, v0, off))
    for c, U, size in cut:
        cv, cf = box_mesh(c, U, size); co = temp_obj("_ss_cut", cv, cf)
        b = tmp.modifiers.new("b", "BOOLEAN"); b.operation = "DIFFERENCE"; b.object = co; b.solver = "EXACT"
        apply_mod(tmp, b); drop(co)
        emit("  after pocket: vol %.1f bad %d" % (stats(tmp.data)["volume"], stats(tmp.data)["bad_edges"]))
    if keys: emit("pockets cut for", ", ".join(x.name for x in keys), "size", [np.round(s, 2).tolist() for _, _, s in cut])
    if P.get("fit") and (P.get("fit_cut") or P.get("pin")):
        fo = bpy.data.objects[P["fit"]]
        # Manifold: Exact left the part 1.7 mm inside the head on the DoomSnoopy ear (no error, just no cut)
        v_before = stats(tmp.data)["volume"]
        b = tmp.modifiers.new("b", "BOOLEAN"); b.operation = "DIFFERENCE"; b.object = fo; b.solver = P.get("fit_solver", "MANIFOLD")
        apply_mod(tmp, b)
        unpinch(tmp)  # first: unpinching splits off the shards that the island drop then removes
        # booleans can free slivers: keep the biggest island
        bm = bmesh.new(); bm.from_mesh(tmp.data); bm.verts.ensure_lookup_table(); seen = {}; isl = []
        for v in bm.verts:
            if v.index in seen: continue
            st = [v]; seen[v.index] = len(isl); grp = [v]
            while st:
                x = st.pop()
                for e in x.link_edges:
                    y = e.other_vert(x)
                    if y.index not in seen: seen[y.index] = len(isl); st.append(y); grp.append(y)
            isl.append(grp)
        if len(isl) > 1:
            big = max(range(len(isl)), key=lambda i: len(isl[i]))
            bmesh.ops.delete(bm, geom=[v for i, g in enumerate(isl) if i != big for v in g], context="VERTS")
            emit("dropped %d loose bits after fit cut" % (len(isl) - 1))
        bm.to_mesh(tmp.data); bm.free()
        emit("cut against %s (%s): volume %.1f -> %.1f" % (fo.name, P.get("fit_solver", "MANIFOLD"), v_before, stats(tmp.data)["volume"]))
    # move along shape: deviation from source surface
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(M)
    tsrc = BVHTree.FromBMesh(bm)
    Vn, Fn = mesh_arrays(tmp.data)
    dev = np.array([tsrc.find_nearest(Vector(q))[3] for q in Vn[:: max(1, len(Vn) // 50000)]]); bm.free()
    # result -> preview object with the source's transform, shifted -X beside it
    Minv = to_np(M.inverted()); Vl = Vn @ Minv[:3, :3].T + Minv[:3, 3]
    nm = o.name + "_Smooth"
    if bpy.data.objects.get(nm): drop(bpy.data.objects[nm])
    pm = bpy.data.meshes.new(nm); pm.from_pydata(Vl.tolist(), [], Fn.tolist()); pm.update()
    pm.polygons.foreach_set("use_smooth", [True] * len(pm.polygons)); pm.update()
    pv = bpy.data.objects.new(nm, pm)
    for col in o.users_collection: col.objects.link(pv)
    pv.matrix_world = Matrix.Translation((-(float(dims[0]) + 10), 0, 0)) @ M
    drop(tmp)
    res = stats(pm)
    r = dict(source=src, result=res, voxel=vox, strength=T, keys=[x.name for x in keys],
             dev_p95=round(float(np.percentile(dev, 95)), 3), dev_max=round(float(dev.max()), 3),
             preview=nm, offset_x=-(float(dims[0]) + 10))
    if P.get("fit"):
        r["fit"] = overlap(Vn, bpy.data.objects[P["fit"]])
    np.savez(P["dump"], V=Vn, F=Fn)
    if P.get("save"): bpy.ops.wm.save_mainfile()
    r["saved"] = bool(P.get("save"))
    emit("RESULT", json.dumps(r))


def op_apply(P):
    leave_edit()
    o = bpy.data.objects[P["object"]]; pv = bpy.data.objects.get(o.name + "_Smooth")
    if pv is None: raise ValueError("no preview %s_Smooth: run smooth first" % o.name)
    old = o.data; nv = len(pv.data.vertices)
    # safety copy of the pre-smooth mesh on disk, world coords
    if P.get("backup_stl"):
        V, F = mesh_arrays(old, world_matrix(o))
        with open(P["backup_stl"], "wb") as f:
            import struct
            f.write(b"\0" * 80 + struct.pack("<I", len(F)))
            for t in F:
                a, b, c = V[t]; nrm = np.cross(b - a, c - a); nrm = nrm / (np.linalg.norm(nrm) + 1e-12)
                f.write(struct.pack("<12fH", *nrm, *a, *b, *c, 0))
        emit("pre-smooth saved to", P["backup_stl"])
    newme = pv.data; bpy.data.objects.remove(pv)
    o.data = newme
    if o.data != newme: raise ValueError("mesh swap ignored (Edit Mode?)")
    if old.users == 0: bpy.data.meshes.remove(old)
    newme.name = o.name
    for nm in P.get("delete", []):
        x = bpy.data.objects.get(nm)
        if x is not None and x != o: drop(x); emit("deleted", nm)
    bpy.ops.wm.save_mainfile()
    emit("RESULT", json.dumps(dict(object=o.name, expected=nv, saved=bpy.data.filepath, **stats(o.data))))


def main():
    P = globals().get("SS_PARAMS")
    if P is None:
        P = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
    {"analyze": op_analyze, "smooth": op_smooth, "apply": op_apply}[P["op"]](P)


main()
