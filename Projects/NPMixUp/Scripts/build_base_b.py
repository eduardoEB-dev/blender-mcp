"""Step B: split NP_Split at ZCUT -> NP_Base (below) + NP_Body (above). Report pin candidates."""
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ZCUT = 26.8
src = bpy.data.objects["NP_Split"]
for n in ("NP_Base", "NP_Body"):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
def box(name, z0, z1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation((149, 0, (z0 + z1) / 2)) @ Matrix.Diagonal((400, 400, z1 - z0, 1)), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def cut(name, op, z0, z1):
    o = src.copy(); o.data = src.data.copy(); o.name = name; o.data.name = name
    bpy.context.scene.collection.objects.link(o)
    c = box("c", z0, z1)
    m = o.modifiers.new("b", "BOOLEAN"); m.operation = op; m.object = c; m.solver = "MANIFOLD"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(c); return o
base = cut("NP_Base", "INTERSECT", -5, ZCUT)
body = cut("NP_Body", "INTERSECT", ZCUT, 400)
src.hide_set(True)
for o in (base, body):
    bm = bmesh.new(); bm.from_mesh(o.data)
    shells = len(bmesh.ops.find_adjacent_mesh_boundaries(bm, faces=bm.faces[:]) or []) if False else None
    ne = sum(1 for e in bm.edges if not e.is_manifold); print(o.name, "faces", len(bm.faces), "nonmanifold edges", ne); bm.free()
# footprint occupancy at cut (body bottom): ray up from below
bvhB = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
st = 1.0; occ = {}
for i in range(80, 220):
    for j in range(-40, 40):
        h = bvhB.ray_cast(Vector((i * st, j * st, ZCUT - 1)), Vector((0, 0, 1)))
        if h[0] and abs(h[0].z - ZCUT) < 0.05:
            # body thickness above
            occ[(i, j)] = 1
xs = [k[0] for k in occ]; ys = [k[1] for k in occ]
print("footprint x", min(xs), max(xs), "y", min(ys), max(ys), "cells", len(occ))
R = 5
good = [k for k in occ if all((k[0] + a, k[1] + b) in occ for a in range(-R, R + 1) for b in range(-R, R + 1) if a * a + b * b <= R * R)]
# body depth above candidate: ray up from cut, find first exit
def depth(x, y):
    h = bvhB.ray_cast(Vector((x, y, ZCUT + 0.05)), Vector((0, 0, 1))); return round(h[0].z - ZCUT, 1) if h[0] else None
for xr in [(95, 125), (125, 175), (175, 205)]:
    c = [k for k in good if xr[0] <= k[0] < xr[1]]
    if c:
        ys_ = sorted(set(k[1] for k in c)); print("x", xr, "good n", len(c), "y", ys_[0], ys_[-1], "samples", [(k, depth(*k)) for k in c[::max(1, len(c)//6)]])
# rows map
for j in range(-30, 15, 2):
    print(f"{j:4} " + "".join("#" if (i, j) in good else ("+" if (i, j) in occ else ".") for i in range(84, 216, 1)))
