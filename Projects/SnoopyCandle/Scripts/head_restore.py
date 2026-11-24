# Fix: arm_top.py mask had no upper z limit -> head lower sides (above collar, x ~17-32) were flattened (user: big dent on
# head side round neck, z ~105-109). Head (z > 98.2) never edited otherwise -> restore from _halfR backup (pre arm_top, head
# original), cut at collar top, flat cap, collar pockets re-cut. Prints max deviation old vs restored first.
import bmesh, os
import numpy as np
from mathutils.bvhtree import BVHTree
exec(open(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\collar.py", encoding="utf-8").read().split("o = bpy.data")[0])  # params
src = open(r"D:\Blender\blender-mcp\Projects\SnoopyCandle\Scripts\collar.py", encoding="utf-8").read()
exec(src[src.index("def pocket_cutters"):src.index("for ob, zf, up in")])
BACKUP = MAIN.replace(".blend", "_halfR.blend")
head = bpy.data.objects["RemixHead"]
with bpy.data.libraries.load(BACKUP) as (s_, d_):
    d_.objects = ["Remix"]
src_ob = d_.objects[0]
bm = bmesh.new(); bm.from_mesh(src_ob.data)
bpy.data.objects.remove(src_ob);
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, Z_TOP), plane_no=(0, 0, 1), clear_inner=True)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
# deviation report: current head verts vs restored surface
bvh = BVHTree.FromBMesh(bm)
P = np.array([v.co[:] for v in head.data.vertices]); d = np.array([(bvh.find_nearest(p)[0] - __import__("mathutils").Vector(p)).length for p in P[::5]])
bad = P[::5][d > 0.8]
print("current head vs backup: max dev", round(d.max(), 2), "verts >0.8mm", len(bad),
      "region", bad.min(0).round(1) if len(bad) else None, bad.max(0).round(1) if len(bad) else None)
old_me = head.data
me = bpy.data.meshes.new("RemixHead"); bm.to_mesh(me); bm.free()
for mat in old_me.materials: me.materials.append(mat)
head.data = me; bpy.data.meshes.remove(old_me); me.name = "RemixHead"
for c in pocket_cutters(Z_TOP, True): diff(head, c)
P = np.array([v.co[:] for v in head.data.vertices])
print("restored head bbox", P.min(0).round(1), P.max(0).round(1), "vol/nm", vol(head))
