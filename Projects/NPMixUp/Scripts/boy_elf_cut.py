"""Tripo elf -> relief copy NP6_Elf (2026-12-09). Source Tripo_ElfBoy_Src stays untouched. Run via bx.py.
Cut at local y = CUT (flat back), x/z scale K, depth squashed to DEPTH (total, incl. 2 mm sunk into the backing), placed like the old elf (left XL, bottom ZB).
Also writes Work/boy_elf_world.npz (verts world mm, tris) for boy_elf_outline.py."""
import bpy, bmesh, numpy as np
from mathutils import Matrix
CUT, DEPTH, HGT, XL, ZB, BACK = 6.0, 17.0, 90.5, 38.0, 88.0, -69.0
if "Tripo_ElfBoy_Src" not in bpy.data.objects:      # removed from the blend to save ~220 MB -> re-import from the GLB (delete it again after)
    exec(compile(open("G:/Blender/blender-mcp/Projects/NPMixUp/Scripts/boy_import_tripo_elf.py", encoding="utf-8").read(), "boy_import_tripo_elf", "exec"), {})
src = bpy.data.objects["Tripo_ElfBoy_Src"]; col = bpy.data.collections["Tripo_ElfBoy"]
for n in ("NP6_Elf", "_t_box"):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
o = src.copy(); o.data = src.data.copy(); o.name = o.data.name = "NP6_Elf"; col.objects.link(o); o.matrix_world = Matrix.Identity(4)
# Right ear sits behind the cut plane (front y 4..16, back rim 20..31) -> whole ear forward 14 (at the cheek) .. 25 (outer rim) before cutting = even tilt, keeps the model's own relief (2026-12-10; the old 28 with ramps across the ear creased it).
# Only the ear moves: y > -3 (hand + cheek are in front of that), right of the cheek / hair contour e_ = 0, fade below z 66 is hidden behind the hand
def ss(v, a, b): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
c_ = np.empty(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("co", c_); c_ = c_.reshape(-1, 3); x_, y_, z_ = c_.T
e_ = x_ - np.interp(z_, [60, 72, 79, 84, 89, 90.5, 92.7, 95], [54, 53.8, 52.8, 51.4, 50.2, 51.3, 52.5, 52.7])
m_ = ss(y_, -3, 4) * ss(e_ / np.interp(z_, [88, 90.5], [1.6, .5]), -1, 0) * ss(z_, 55, 66); EAR = 14 + 10 * np.clip((x_ - 52.3 - (95 - z_) * .117) / 16, -.3, 1.1)
r_ = ss(y_, 19.5, 24)      # ramps start just in front of Tripo's front / back seam ridge (ear y 20-24, ball + tail y 5-9) -> ridge ends up hidden in the pocket
# Hat tail + pom-pom (left) and hat / hair edge (right) were lower than the backing face (2 mm pocket) -> shear them forward (depends on x, z only = no collisions); their backs are pushed through the cut -> solid to the bed
TAIL, RIGHT, PUSH = 14.0, 10.0, 24.0
l_ = (1 - ss(x_, -56, -30)) * ss(z_, 45, 62); q_ = ss(x_, 34, 52) * ss(z_, 78, 96)
off = (40.0 * ss(y_, 4, 9) - TAIL) * l_ + (PUSH * ss(y_, 8, 14) - RIGHT) * q_
c_[:, 1] += off * (1 - m_) + m_ * (30.0 * r_ - EAR * (1 - r_))      # ear back pushed 30 the other way = always through the cut, no holes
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
np.savez("G:/Blender/blender-mcp/Projects/NPMixUp/Work/boy_elf_world.npz", V=W, T=T.reshape(-1, 3))
print("NP6_Elf tris", len(T) // 3, "world", W.min(0).round(1), W.max(0).round(1), "k", round(k, 4), "ky", round(ky, 4))
