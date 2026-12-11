"""Tripo elf -> relief copy NP5_Elf (2026-12-09). Source Tripo_ElfGirl_Src stays untouched. Run via bx.py.
Cut at local y = CUT (flat back), x/z scale K, depth squashed to DEPTH (total, incl. 2 mm sunk into the backing), placed like the old elf (left XL, bottom ZB).
Also writes Work/tripo_elf_world.npz (verts world mm, tris) for tripo_elf_outline.py."""
import bpy, bmesh, numpy as np
from mathutils import Matrix
CUT, DEPTH, HGT, XL, ZB, BACK = 6.0, 17.0, 90.5, 38.0, 88.0, -69.0
if "Tripo_ElfGirl_Src" not in bpy.data.objects:      # removed from the blend to save ~220 MB -> re-import from the GLB (delete it again after)
    exec(compile(open("G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/import_tripo_elf.py", encoding="utf-8").read(), "import_tripo_elf", "exec"), {})
src = bpy.data.objects["Tripo_ElfGirl_Src"]; col = bpy.data.collections["Tripo_ElfGirl"]
for n in ("NP5_Elf", "_t_box"):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
o = src.copy(); o.data = src.data.copy(); o.name = o.data.name = "NP5_Elf"; col.objects.link(o); o.matrix_world = Matrix.Identity(4)
# Right ear sits behind the cut plane -> bend it forward before cutting (smooth, monotonic in y = no folds; ear back stays put so it still reaches the cut)
EAR = 12.0
def ss(v, a, b): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
c_ = np.empty(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("co", c_); c_ = c_.reshape(-1, 3); x_, y_, z_ = c_.T
c_[:, 1] -= EAR * ss(x_, 51, 62) * ss(z_, 66, 73) * (1 - ss(z_, 100, 106)) * ss(y_, -26, 0) * (1 - ss(y_, 11, 15))
# Tripo speck on the right temple: relax it to a membrane between its surroundings
near = np.where(np.sqrt(((x_ - 52.2) * .6033) ** 2 + ((y_ + 9.5) * .3384) ** 2 + ((z_ - 90.7) * .6033) ** 2) < 0.6)[0]   # 0.6 mm at trophy scale
print("speck verts", len(near), "y", y_[near].min().round(2), y_[near].max().round(2))
ids = set(near.tolist()); nb = {i: [] for i in ids}; ed = np.empty(len(o.data.edges) * 2, "i4"); o.data.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2)
for a_, b_ in ed[np.isin(ed, near).any(1)].tolist():
    if a_ in ids: nb[a_].append(b_)
    if b_ in ids: nb[b_].append(a_)
for _ in range(600):
    new = {i: c_[v].mean(0) for i, v in nb.items()}
    for i, v in new.items(): c_[i] = v
o.data.vertices.foreach_set("co", c_.ravel()); o.data.update()
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = bpy.data.meshes.new("_t_box"); bm.to_mesh(me); bm.free(); me.materials.append(src.data.materials[0])
box = bpy.data.objects.new("_t_box", me); col.objects.link(box); box.matrix_world = Matrix.Translation((0, CUT + 50, 75)) @ Matrix.Diagonal((300, 100, 300, 1))
bpy.context.view_layer.update()
m = o.modifiers.new("cut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = box; m.solver = "MANIFOLD"
bpy.ops.object.select_all(action="DESELECT"); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.modifier_apply(modifier="cut"); bpy.data.objects.remove(box)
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
for g in isl[1:]:
    c = [[f(v.co[i] for v in g) for f in (min, max)] for i in range(3)]; print("loose piece", len(g), [[round(q, 1) for q in r] for r in c])
    bmesh.ops.delete(bm, geom=g, context="VERTS")
print("nonmanifold", sum(1 for e in bm.edges if not e.is_manifold)); bm.to_mesh(o.data); bm.free()
co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); lo, hi = co.min(0), co.max(0)
k = HGT / 150.0; ky = DEPTH / (CUT - lo[1])
M = Matrix.Translation((XL, BACK, ZB)) @ Matrix.Diagonal((k, ky, k, 1)) @ Matrix.Translation((-lo[0], -CUT, -lo[2]))
o.matrix_world = M; bpy.context.view_layer.update()
W = co @ np.diag([k, ky, k]) + np.array(M.translation); o.data.calc_loop_triangles()
T = np.empty(len(o.data.loop_triangles) * 3, "i4"); o.data.loop_triangles.foreach_get("vertices", T)
np.savez("G:/Blender/blender-mcp/Projects/NPMixUp/Work/tripo_elf_world.npz", V=W, T=T.reshape(-1, 3))
print("NP5_Elf tris", len(T) // 3, "world", W.min(0).round(1), W.max(0).round(1), "k", round(k, 4), "ky", round(ky, 4))
