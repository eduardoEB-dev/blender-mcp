"""Step 2: NP7_Machine ∩ prism of Work/machine_trim.json (ledge width, cut behind both elves). Cut walls get material slot 1 (_wall) so the colour step knows them. -> Work/machine_world.npz. Run via bx.py."""
import bpy, bmesh, json, numpy as np
R = "G:/Blender/blender-mcp/Projects/NPMixUp/Work/"; o = bpy.data.objects["NP7_Machine"]; me = bpy.data.meshes.new("_prism"); bm = bmesh.new(); Y0, Y1 = -90.0, -60.0
for p in json.load(open(R + "machine_trim.json")):
    vs = {}
    def v(pt, y):
        k = (round(pt[0], 5), round(pt[1], 5), y)
        if k not in vs: vs[k] = bm.verts.new((pt[0], y, pt[1]))
        return vs[k]
    for t in p["tris"]:
        for y, q in ((Y0, t), (Y1, t[::-1])): bm.faces.new([v(x, y) for x in q])
    for r in p["rings"]:
        for a, b in zip(r, r[1:] + r[:1]): bm.faces.new((v(a, Y0), v(b, Y0), v(b, Y1), v(a, Y1)))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); print("prism nonmanifold", sum(1 for e in bm.edges if not e.is_manifold), "vol", round(bm.calc_volume())); bm.to_mesh(me); bm.free()
w = bpy.data.materials.get("_wall") or bpy.data.materials.new("_wall"); me.materials.append(w)
q = bpy.data.objects.new("_prism", me); bpy.context.scene.collection.objects.link(q); bpy.context.view_layer.update()
if len(o.data.materials) < 2: o.data.materials.append(w)
m = o.modifiers.new("trim", "BOOLEAN"); m.operation = "INTERSECT"; m.object = q; m.solver = "MANIFOLD"; m.material_mode = "TRANSFER"
bpy.ops.object.select_all(action="DESELECT"); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="trim"); bpy.data.objects.remove(q)
bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen = bytearray(len(bm.verts)); isl = []
for v in bm.verts:
    if seen[v.index]: continue
    st = [v]; seen[v.index] = 1; g = []
    while st:
        a = st.pop(); g.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if not seen[b.index]: seen[b.index] = 1; st.append(b)
    isl.append(g)
isl.sort(key=len, reverse=True)
for g in isl: print("piece", len(g), [[round(f(v.co[i] for v in g), 1) for f in (min, max)] for i in range(3)])
kill = [v for g in isl if len(g) < 200 for v in g]; bmesh.ops.delete(bm, geom=kill, context="VERTS")
print("nonmanifold", sum(1 for e in bm.edges if not e.is_manifold), "vol", round(bm.calc_volume())); bm.to_mesh(o.data); bm.free()
c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); o.data.calc_loop_triangles(); T = np.empty(len(o.data.loop_triangles) * 3, "i4"); o.data.loop_triangles.foreach_get("vertices", T)
np.savez(R + "machine_world.npz", V=c.reshape(-1, 3), T=T.reshape(-1, 3)); mi = np.empty(len(o.data.polygons), "i4"); o.data.polygons.foreach_get("material_index", mi); print("tris", len(T) // 3, "mats", [x.name for x in o.data.materials], np.bincount(mi))
