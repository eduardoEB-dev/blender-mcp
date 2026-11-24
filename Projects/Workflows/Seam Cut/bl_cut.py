# Runs INSIDE Blender, headless or through the live BlenderMCP socket. Driven by seam_cut.py. See Project.md.
# Params: SC_PARAMS global (socket) or a JSON path after "--" (headless).
# Live rule: never sys.exit here. The addon only catches Exception, so SystemExit would quit the user's Blender.
import bpy, bmesh, json, sys
import numpy as np
from mathutils import Vector

TMP_CUT, TMP_PIECE, TMP_REST = "_SC_Cutter", "_SC_Piece", "_SC_Rest"


def emit(*a):
    print("SC", *a)


def params():
    if "SC_PARAMS" in globals():
        return SC_PARAMS
    return json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))


def stats(me, scale=1.0):
    bm = bmesh.new(); bm.from_mesh(me)
    bad = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    nmv = sum(1 for v in bm.verts if not v.is_manifold)
    vol = bm.calc_volume(signed=True) * scale ** 3
    bm.free()
    return dict(verts=len(me.vertices), bad_edges=bad, nonmanifold_verts=nmv, vol=round(vol, 1))


def keep_biggest(me):
    """Delete every island but the largest. Returns list of (verts, centre) removed."""
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen, isl = set(), []
    for v in bm.verts:
        if v.index in seen: continue
        st, comp = [v], []; seen.add(v.index)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        isl.append(comp)
    isl.sort(key=len, reverse=True)
    gone = [(len(c), [round(sum(v.co[i] for v in c) / len(c), 4) for i in range(3)]) for c in isl[1:]]
    for c in isl[1:]:
        bmesh.ops.delete(bm, geom=c, context="VERTS")
    bm.to_mesh(me); bm.free()
    return gone


def tri_dump(o, path):
    me = o.data; me.calc_loop_triangles()
    n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = np.array(o.matrix_world); W = co @ M[:3, :3].T + M[:3, 3]
    t = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("vertices", t)
    np.savez(path, V=W, F=t.reshape(-1, 3))


def drop(name):
    o = bpy.data.objects.get(name)
    if o is not None:
        me = o.data; bpy.data.objects.remove(o)
        if me is not None and me.users == 0: bpy.data.meshes.remove(me)


def main():
    P = params(); op = P["op"]
    if P.get("blend"):
        assert bpy.path.abspath(bpy.data.filepath).lower() == P["blend"].lower(), ("wrong file open", bpy.data.filepath)
    O = bpy.data.objects.get(P["object"])
    if O is None:
        big = sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: -len(o.data.vertices))[:12]
        emit("RESULT " + json.dumps(dict(error="no object %r" % P["object"], biggest=[(o.name, len(o.data.vertices)) for o in big])))
        return
    if O.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    scale = O.matrix_world.to_scale()[0]
    R = dict(file=bpy.data.filepath, unsaved=bpy.data.is_dirty, object=O.name)

    if op == "dump":
        me = O.data; n = len(me.vertices)
        co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        M = np.array(O.matrix_world); W = co @ M[:3, :3].T + M[:3, 3]
        lt = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_total", lt)
        vi = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", vi)
        np.savez(P["out"], V=W, loop_total=lt, vi=vi)
        R.update(stats(me, scale))
        R["islands"] = None

    elif op == "preview":
        assert len(O.data.vertices) == P["nv"], ("mesh changed since dump", len(O.data.vertices), P["nv"])
        for nm in (TMP_CUT, TMP_PIECE, TMP_REST): drop(nm)
        d = np.load(P["cutter"]); v = d["v"]; f = d["f"].astype(np.int32)
        me = bpy.data.meshes.new(TMP_CUT); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
        me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel())
        me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32))
        me.polygons.foreach_set("loop_total", np.full(len(f), 3, np.int32)); me.update(); me.validate()
        cut = bpy.data.objects.new(TMP_CUT, me); bpy.context.scene.collection.objects.link(cut); cut.hide_set(True)
        for nm, opn, key in ((TMP_PIECE, "INTERSECT", "piece"), (TMP_REST, "DIFFERENCE", "rest")):
            ob = bpy.data.objects.new(nm, O.data.copy()); ob.matrix_world = O.matrix_world
            bpy.context.scene.collection.objects.link(ob)
            md = ob.modifiers.new("b", "BOOLEAN"); md.operation = opn; md.object = cut; md.solver = "MANIFOLD"
            ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            nme = bpy.data.meshes.new_from_object(ev); old = ob.data
            ob.modifiers.clear(); ob.data = nme; assert ob.data == nme
            bpy.data.meshes.remove(old)
            gone = keep_biggest(nme)
            R[key] = stats(nme, scale); R[key]["loose_removed"] = gone
            tri_dump(ob, P[key + "_npz"])
        R["source"] = stats(O.data, scale)
        bpy.data.objects[TMP_REST].hide_set(True)
        po = bpy.data.objects[TMP_PIECE]; po.location = O.location + Vector(P["move"])
        if P.get("save"): bpy.ops.wm.save_mainfile()

    elif op == "apply":
        po, ro = bpy.data.objects.get(TMP_PIECE), bpy.data.objects.get(TMP_REST)
        assert po and ro, "no preview in this file: run preview first"
        assert len(O.data.vertices) == P["nv"], ("source changed since preview", len(O.data.vertices), P["nv"])
        assert P["piece"] not in bpy.data.objects, ("name taken", P["piece"])
        new = ro.data; old = O.data; O.data = new; assert O.data == new
        new.name = old.name; bpy.data.meshes.remove(old); bpy.data.objects.remove(ro)
        col = O.users_collection[0]
        pm = po.data; pm.name = P["piece"]
        piece = bpy.data.objects.new(P["piece"], pm); col.objects.link(piece)
        piece.matrix_world = O.matrix_world; piece.location = O.location + Vector(P["move"])
        bpy.data.objects.remove(po); drop(TMP_CUT)
        bpy.ops.wm.save_mainfile()
        R["rest"] = stats(bpy.data.objects[O.name].data, scale)
        R["piece"] = stats(bpy.data.objects[P["piece"]].data, scale)
        R["piece"]["location"] = list(piece.location); R["collection"] = col.name
        R["saved"] = True

    elif op == "discard":
        for nm in (TMP_CUT, TMP_PIECE, TMP_REST): drop(nm)
        if P.get("save"): bpy.ops.wm.save_mainfile()
        R["discarded"] = True

    emit("RESULT " + json.dumps(R))


try:
    main()
except Exception as e:  # never SystemExit: live addon would quit Blender
    emit("RESULT " + json.dumps(dict(error="%s: %s" % (type(e).__name__, e))))
