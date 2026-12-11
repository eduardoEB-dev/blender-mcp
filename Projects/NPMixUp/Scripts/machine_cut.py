"""Step 1: Tripo machine -> NP7_Machine (world mm baked in the verts). Source Tripo_Machine_Src untouched (re-imported when missing). Run via bx.py.
Cut at local y = CUT (flat back), x / z scale K, placed at CX / Z0 (Scripts/placement.json, user pick 3 of mock_2, 2026-12-10). Depth map: navy ledge (front local y -0.5..0.5) -> 2.6..2.8 mm = 0.6..0.8 proud of the backing face,
everything in front of it 2.8..DEPTH with a bit more height for the low parts (bolts, loop pipe). -> Work/machine_raw.npz for machine_outline.py trim."""
import bpy, bmesh, numpy as np
from mathutils import Matrix
R = "G:/Blender/blender-mcp/Projects/NPMixUp/"; import json; J = json.load(open(R + "Scripts/placement.json"))
CUT, DEPTH, K, CX, Z0, BACK = 2.0, 17.0, J["machine_k"], J["machine_cx"], J["machine_z0"], -69.0
if "Tripo_Machine_Src" not in bpy.data.objects: exec(compile(open(R + "Scripts/machine_import.py", encoding="utf-8").read(), "machine_import", "exec"), {})
src = bpy.data.objects["Tripo_Machine_Src"]; col = bpy.data.collections["Tripo_Machine"]
for n in ("NP7_Machine", "_t_box"):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
o = src.copy(); o.data = src.data.copy(); o.name = o.data.name = "NP7_Machine"; col.objects.link(o); o.matrix_world = Matrix.Identity(4)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = bpy.data.meshes.new("_t_box"); bm.to_mesh(me); bm.free(); me.materials.append(src.data.materials[0])
box = bpy.data.objects.new("_t_box", me); col.objects.link(box); box.matrix_world = Matrix.Translation((0, CUT + 50, 75)) @ Matrix.Diagonal((300, 100, 300, 1)); bpy.context.view_layer.update()
m = o.modifiers.new("cut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = box; m.solver = "MANIFOLD"
bpy.ops.object.select_all(action="DESELECT"); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.modifier_apply(modifier="cut"); bpy.data.objects.remove(box)
c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); y0 = c[:, 1].min()
ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
# loop pipe like the NB picture: collar at the end of the bend, so the elf's ear stays below it (user 2026-12-10). Whole hook up hook_up, left limb + collar another collar_up (source mm); fades out in the red pipe below, in the right limb and in the ledge under the cloud
x_, z_ = c[:, 0].copy(), c[:, 2].copy(); left = ss((-35 - x_) / 4); low = ss((z_ - 48) / 24); hook = left * low + (1 - left) * ss((z_ - 80) / 8)
arch = 86.8 + np.sqrt(np.clip(12.9 ** 2 - (x_ + 37) ** 2, 0, None)); cloud = np.interp(x_, [-50, -40, -34, -28, -25, -22.5], [106.5, 104.8, 103, 101.5, 101, 99.6]); over = 1 - ss((z_ - arch) / np.maximum(cloud - arch, .5))
c[:, 2] += J["hook_up"] * hook * ss((-22 - x_) / 2) * over + J["collar_up"] * left * low * ss((90 - z_) / 6.2)
u = np.linspace(0, 1, 200); ys = np.r_[CUT, 1.0, .5, -.3, (-.5 + (y0 + .5) * u)[1:]]; ds = np.r_[0, 2.45, 2.6, 2.75, (2.8 + (DEPTH - 2.8) * (u + .25 * u * (1 - u)))[1:]]
d = np.interp(-c[:, 1], -ys, ds); w = np.c_[CX + K * c[:, 0], BACK - d, Z0 + K * c[:, 2]]
o.data.vertices.foreach_set("co", w.astype("f4").ravel()); o.data.update(); o.data.calc_loop_triangles()
T = np.empty(len(o.data.loop_triangles) * 3, "i4"); o.data.loop_triangles.foreach_get("vertices", T); np.savez(R + "Work/machine_raw.npz", V=w, T=T.reshape(-1, 3))
bm = bmesh.new(); bm.from_mesh(o.data); print("NP7_Machine raw tris", len(T) // 3, "nonmanifold", sum(1 for e in bm.edges if not e.is_manifold), w.min(0).round(1), w.max(0).round(1)); bm.free()
