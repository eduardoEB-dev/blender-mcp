import bpy, numpy as np
from mathutils import Matrix
o = bpy.data.objects["Clean_Head"]
assert len(o.data.vertices) == 71306, len(o.data.vertices)
d = np.load(r"C:/Users/eduar/AppData/Local/Temp/claude/7403c20d23d06083/84ffa047-85d5-4ece-9270-c86a4b9efece/scratchpad/head_smooth_final.npz")
V, F = d["V"], d["F"]
M = np.array(o.matrix_world); Mi = np.linalg.inv(M); Vl = V @ Mi[:3, :3].T + Mi[:3, 3]
nm = "Clean_Head_Smooth"
if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm])
me = bpy.data.meshes.new(nm); me.from_pydata(Vl.tolist(), [], F.tolist()); me.update()
me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.update()
p = bpy.data.objects.new(nm, me)
for c in o.users_collection: c.objects.link(p)
dx = float(V[:, 0].max() - V[:, 0].min())
p.matrix_world = Matrix.Translation((-(dx + 10), 0, 0)) @ o.matrix_world
import bmesh
bm = bmesh.new(); bm.from_mesh(me); bad = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
print(nm, len(me.vertices), len(me.polygons), "bad", bad, "loc", tuple(round(x, 1) for x in p.matrix_world.translation))
