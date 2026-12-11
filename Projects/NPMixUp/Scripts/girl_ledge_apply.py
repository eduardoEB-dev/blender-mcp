"""Girl elf without sticker ledge, step 2 (bx.py): NP5_Elf home verts -> Work/girl_noledge.npz, cut with the prism of girl_noledge_trim.json, new walls + leftover navy off the back -> colour of the nearest part, then Work/tripo_elf_world.npz. Afterwards elf_shift.py.
Needs the elf WITH ledge: when the mesh is already trimmed it is taken again from the backup blend."""
import bpy, bmesh, json, numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree
R = "G:/Blender/blender-mcp/Projects/NPMixUp/"; BK = R + "Blender/Backup_2026-12-10_girl-ledge/MixupTrophy_girl-with-ledge.blend"; D = np.load(R + "Work/girl_noledge.npz"); V = D["V"]
o = bpy.data.objects["NP5_Elf"]; hid = o.hide_get(); mats = list(o.data.materials)
if len(o.data.vertices) != len(V):
    with bpy.data.libraries.load(BK) as (a, b): b.meshes = [m for m in a.meshes if m.split(".")[0] == "NP5_Elf"][:1]
    old = o.data; o.data = b.meshes[0]; bpy.data.meshes.remove(old); o.data.name = "NP5_Elf"
    for i, m in enumerate(mats): o.data.materials[i] = m
    for m in [m for m in bpy.data.materials if m.users == 0 and not m.use_fake_user]: bpy.data.materials.remove(m)
me = o.data; assert len(me.vertices) == len(V); hl = np.array(o["home_loc"]); sc = np.array(o.scale)
me.vertices.foreach_set("co", ((V - hl) / sc).astype("f4").ravel())
for n in ("home_co", "custom_normal"):
    if n in me.attributes: me.attributes.remove(me.attributes[n])
me.update(); o.matrix_world = Matrix.Translation(Vector(hl)) @ Matrix.Diagonal((*sc, 1))
J = json.load(open(R + "Work/girl_noledge_trim.json")); bm = bmesh.new(); vs = {}
def v(p, y):
    k = (round(p[0], 5), round(p[1], 5), y)
    if k not in vs: vs[k] = bm.verts.new((p[0], y, p[1]))
    return vs[k]
for t in J["tris"]:
    for y, q in ((-95., t), (-60., t[::-1])): bm.faces.new([v(p, y) for p in q])
r = J["ring"]
for a, b in zip(r, r[1:] + r[:1]): bm.faces.new((v(a, -95.), v(b, -95.), v(b, -60.), v(a, -60.)))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); print("prism nonmanifold", sum(1 for e in bm.edges if not e.is_manifold)); pm = bpy.data.meshes.new("_prism"); bm.to_mesh(pm); bm.free()
w = bpy.data.materials.get("_wall") or bpy.data.materials.new("_wall"); pm.materials.append(w); me.materials.append(w); q = bpy.data.objects.new("_prism", pm); bpy.context.scene.collection.objects.link(q)
rc = [m for m in o.modifiers if m.name == "RibbonClip"][0]; rc.show_viewport = False
m = o.modifiers.new("trim", "BOOLEAN"); m.operation = "INTERSECT"; m.object = q; m.solver = "MANIFOLD"; m.material_mode = "TRANSFER"; o.hide_set(False); bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_move_to_index(modifier="trim", index=0); bpy.ops.object.modifier_apply(modifier="trim"); bpy.data.objects.remove(q); bpy.data.meshes.remove(pm); rc.show_viewport = True
me = o.data; bm = bmesh.new(); bm.from_mesh(me); seen = set(); isl = []
for s in bm.verts:
    if s in seen: continue
    st, g = [s], []; seen.add(s)
    while st:
        a = st.pop(); g.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in seen: seen.add(b); st.append(b)
    isl.append(g)
isl.sort(key=len, reverse=True); print("pieces", [len(g) for g in isl])
for g in isl[1:]: bmesh.ops.delete(bm, geom=g, context="VERTS")
print("nonmanifold", sum(1 for e in bm.edges if not e.is_manifold), "vol", bm.calc_volume()); bm.to_mesh(me); bm.free()
n = len(me.vertices); c = np.empty(n * 3, "f4"); me.vertices.foreach_get("co", c); wv = c.reshape(-1, 3).astype(float) * sc + hl; me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles) * 3, "i4"); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3)
P = np.empty(len(T), "i4"); me.loop_triangles.foreach_get("polygon_index", P); mi = np.empty(len(me.polygons), "i4"); me.polygons.foreach_get("material_index", mi); iw = [m.name for m in me.materials].index("_wall"); print("mats", [m.name for m in me.materials], np.bincount(mi))
ymin = np.full(len(mi), 1e9); np.minimum.at(ymin, P, wv[T][:, :, 1].min(1)); ce = np.empty(len(mi) * 3, "f4"); me.polygons.foreach_get("center", ce); ce = ce.reshape(-1, 3) * sc + hl
fix = ((mi == iw) | (mi == 7)) & (ymin < -69.02); wall = mi == iw; good = np.flatnonzero((mi != iw) & (mi != 7)); kd = KDTree(len(good))      # colour of the nearest coloured face in 3D (collar behind the cuff stays red, sleeve green ...)
for k, x in enumerate(good): kd.insert(ce[x], k)
kd.balance(); mg = mi[good]; fx = np.flatnonzero(fix); mi[fx] = [np.bincount([mg[h[1]] for h in kd.find_n(ce[x], 5)]).argmax() for x in fx]; mi[mi == iw] = 7; me.polygons.foreach_set("material_index", mi); me.materials.pop(index=iw)
me.polygons.foreach_set("material_index", mi); me.shade_smooth()
le = np.empty(len(me.loops), "i4"); me.loops.foreach_get("edge_index", le); lt = np.empty(len(me.polygons), "i4"); me.polygons.foreach_get("loop_total", lt); fl = np.repeat(wall | (ymin > -69.02), lt); cnt = np.bincount(le, fl, minlength=len(me.edges)); me.edges.foreach_set("use_edge_sharp", cnt == 1); me.update()
np.savez(R + "Work/tripo_elf_world.npz", V=wv, T=T); o.hide_set(hid)
print("NP5_Elf tris", len(T), "colours", np.bincount(mi, minlength=8), "fixed", int(fix.sum()), "world", wv.min(0).round(2), wv.max(0).round(2), [m.name for m in me.materials])
