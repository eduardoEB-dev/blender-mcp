import bpy, numpy as np, sys
a = sys.argv[sys.argv.index("--") + 1:]; src, out, ratio = a[0], a[1], float(a[2])
bpy.ops.wm.read_factory_settings(use_empty=True)
d = np.load(src); V, F, pin = d["V"], d["F"], d["pin"].astype(bool)
me = bpy.data.meshes.new("E"); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
o = bpy.data.objects.new("E", me); bpy.context.scene.collection.objects.link(o)
g = o.vertex_groups.new(name="free"); g.add(np.where(~pin)[0].tolist(), 1.0, "REPLACE")
m = o.modifiers.new("d", "DECIMATE"); m.decimate_type = "COLLAPSE"; m.ratio = ratio
m.vertex_group = "free"; m.vertex_group_factor = 1000.0; m.use_collapse_triangulate = True
bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d")
me = o.data; n = len(me.vertices)
Vn = np.empty(n * 3); me.vertices.foreach_get("co", Vn); Vn = Vn.reshape(-1, 3)
me.calc_loop_triangles(); Fn = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("vertices", Fn)
Fn = Fn.reshape(-1, 3)
from mathutils.kdtree import KDTree
kd = KDTree(len(V))
for i, p in enumerate(V):
    if pin[i]: kd.insert(p, i)
kd.balance()
pn = np.array([kd.find(p)[2] < 1e-5 for p in Vn])
print("tris", len(F), "->", len(Fn), "verts", len(V), "->", n, "pinned found", pn.sum(), "of", pin.sum())
np.savez(out, V=Vn, F=Fn, pin=pn)
